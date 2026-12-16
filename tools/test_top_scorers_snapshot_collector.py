import json, tempfile, unittest
from pathlib import Path
from top_scorers_snapshot_collector import Collector, is_completed, sha256_json, fixture_key

class Response:
    def __init__(self, payload): self.payload = payload
    def raise_for_status(self): pass
    def json(self): return self.payload

class Session:
    def __init__(self, mapping): self.mapping, self.calls = mapping, []
    def get(self, url, params=None, timeout=None):
        path = url.split("http://local", 1)[-1]
        params = params or {}
        self.calls.append((path, dict(params)))
        key = (path, tuple(sorted(params.items())))
        if key not in self.mapping: raise AssertionError(f"Unexpected request: {key}")
        return Response(self.mapping[key])

def fixtures():
    match = {"id":"m-1","status":"Finished","home_score":1,"away_score":0,
             "home":{"id":"H","name":"Home"},"away":{"id":"A","name":"Away"},
             "round":"Round 1","date":"2026-09-01"}
    stats = {"players":[
        {"player":{"id":"p1","name":"Scorer"},"team":{"id":"H","name":"Home"},"is_starter":True,
         "statistics":[{"id":"GOALS","numeric_value":1},{"id":"GOALS_OWN","numeric_value":0},
                       {"id":"MATCH_MINUTES_PLAYED","numeric_value":90}]},
        {"player":{"id":"p2","name":"Keeper"},"team":{"id":"A","name":"Away"},"is_starter":True,
         "statistics":[{"id":"GOALS","numeric_value":0},{"id":"GOALS_OWN","numeric_value":0},
                       {"id":"MATCH_MINUTES_PLAYED","numeric_value":90}]}]}
    return match, stats

class SnapshotCollectorTests(unittest.TestCase):
    def test_completed_requires_finished_status_and_score(self):
        self.assertTrue(is_completed({"status":"Finished","home_score":1,"away_score":0}))
        self.assertFalse(is_completed({"status":"Live","home_score":1,"away_score":0}))
        self.assertFalse(is_completed({"status":"Finished","home_score":None,"away_score":0}))

    def test_hash_is_stable(self):
        self.assertEqual(sha256_json({"a":1,"b":2}), sha256_json({"b":2,"a":1}))

    def test_request_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError): Collector("http://local",Path(tmp),"2026-2027",max_new_matches=0)
            with self.assertRaises(ValueError): Collector("http://local",Path(tmp),"2026-2027",page_cap=11)

    def test_page_cap(self):
        class TooMany:
            def get(self,url,params=None,timeout=None): return Response({"total_pages":11,"matches":[]})
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError): Collector("http://local",Path(tmp),"2026-2027",session=TooMany()).results("x")

    def test_append_only_snapshot_and_incremental_repeat(self):
        match, stats = fixtures()
        mapping = {
            ("/tournaments/results",(("page",1),("tournament","league"))): {"total_pages":1,"matches":[match]},
            ("/matches/details",(("match","m-1"),)): match,
            ("/matches/player-statistics",(("match","m-1"),)): stats}
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(mapping); c=Collector("http://local",Path(tmp),"2026-2027",session=session)
            first=c.collect_competition("epl","league")
            self.assertEqual((first["processed"],first["quarantined"]),(1,0))
            idx=json.loads(Path(first["index_path"]).read_text())
            rec=idx["matches"]["m-1"]; raw=Path(rec["raw_path"])
            envelope=json.loads(raw.read_text())
            self.assertEqual(envelope["normalized"]["player_goals"][0]["player_id"],"p1")
            self.assertEqual(envelope["appearances"][0]["appearance"],"yes")
            original=raw.read_bytes()
            second=c.collect_competition("epl","league")
            self.assertEqual(second["processed"],0)
            self.assertEqual(raw.read_bytes(),original)
            self.assertEqual(len([x for x in session.calls if x[0]!="/tournaments/results"]),2)

    def test_empty_player_statistics_are_skipped_and_next_match_is_collected(self):
        first = {"id":"m-empty","status":"finished","home_score":0,"away_score":0,
                 "home":{"id":"H","name":"Home"},"away":{"id":"A","name":"Away"},
                 "round":"Round 1","date":"2026-08-01"}
        second, stats = fixtures()
        second["id"] = "m-valid"
        second["date"] = "2026-08-02"
        mapping = {
            ("/tournaments/results",(("page",1),("tournament","league"))): {
                "total_pages":1,"matches":[first,second]},
            ("/matches/details",(("match","m-empty"),)): first,
            ("/matches/player-statistics",(("match","m-empty"),)): {"players":[]},
            ("/matches/details",(("match","m-valid"),)): second,
            ("/matches/player-statistics",(("match","m-valid"),)): stats,
        }
        with tempfile.TemporaryDirectory() as tmp:
            session=Session(mapping)
            result=Collector("http://local",Path(tmp),"2026-2027",
                             max_new_matches=1,session=session).collect_competition("epl","league")
            self.assertEqual(result["processed"],1)
            self.assertEqual(result["quarantined"],0)
            self.assertEqual(result["skipped_no_player_statistics"],1)
            idx=json.loads(Path(result["index_path"]).read_text())
            self.assertEqual(idx["matches"]["m-empty"]["state"],"skipped_no_player_statistics")
            self.assertEqual(idx["matches"]["m-valid"]["state"],"validated")

    def test_ucl_collector_uses_league_phase_only(self):
        qualifier = {"id":"qualifier","status":"finished","home_score":1,"away_score":0,
                     "home":{"id":"H","name":"Home"},"away":{"id":"A","name":"Away"},
                     "round":"1/8-finals","date":"2026-07-07"}
        league, stats = fixtures()
        league["id"] = "ucl-league"
        league["round"] = "League phase - Round 1"
        mapping = {
            ("/tournaments/results",(("page",1),("tournament","ucl"))): {
                "total_pages":1,"matches":[qualifier,league]},
            ("/matches/details",(("match","ucl-league"),)): league,
            ("/matches/player-statistics",(("match","ucl-league"),)): stats,
        }
        with tempfile.TemporaryDirectory() as tmp:
            result=Collector("http://local",Path(tmp),"2026-2027",
                             max_new_matches=1,session=Session(mapping)).collect_competition("ucl","ucl")
            self.assertEqual(result["completed_rows_seen"],1)
            self.assertEqual(result["processed"],1)
            self.assertEqual(result["quarantined"],0)
            self.assertEqual(result["skipped_no_player_statistics"],0)

    def test_ucl_allowlist_excludes_controlled_and_unlisted_fixtures(self):
        allowed, stats = fixtures()
        allowed["id"] = "neutral-allowed"
        allowed["round"] = "League phase - Round 1"
        excluded = {**allowed, "id": "neutral-not-allowed",
                    "home": {"id": "X", "name": "Other"}}
        mapping = {
            ("/tournaments/results",(("page",1),("tournament","ucl"))):
                {"total_pages":1,"matches":[allowed,excluded]},
            ("/matches/details",(("match","neutral-allowed"),)): allowed,
            ("/matches/player-statistics",(("match","neutral-allowed"),)): stats,
        }
        with tempfile.TemporaryDirectory() as tmp:
            session = Session(mapping)
            result = Collector("http://local",Path(tmp),"2026-2027",
                allowed_team_pairs={fixture_key("Home","Away")}, session=session).collect_competition("ucl","ucl")
            self.assertEqual(result["completed_rows_seen"],1)
            self.assertEqual(result["processed"],1)
            self.assertEqual(result["quarantined"],0)
            self.assertNotIn("neutral-not-allowed", json.loads(Path(result["index_path"]).read_text())["matches"])

    def test_duplicate_result_rows_are_deduplicated_before_processing(self):
        match, stats = fixtures()
        mapping = {
            ("/tournaments/results", (("page",1),("tournament","league"))):
                {"total_pages":1,"matches":[match,dict(match)]},
            ("/matches/details", (("match","m-1"),)): match,
            ("/matches/player-statistics", (("match","m-1"),)): stats,
        }
        with tempfile.TemporaryDirectory() as tmp:
            result=Collector("http://local",Path(tmp),"2026-2027",session=Session(mapping)).collect_competition("epl","league")
            self.assertEqual(result["processed"],1)
            self.assertEqual(result["duplicate_result_rows"],1)
            self.assertEqual(result["duplicate_result_ids"],["m-1"])

    def test_flashscore_club_aliases_match_pesleague_fixture_names(self):
        self.assertEqual(fixture_key("Lille", "Real Betis"), fixture_key("Лилль", "Бетис"))
        self.assertEqual(fixture_key("Borussia Dortmund", "Villarreal"), fixture_key("Боруссия Дортмунд", "Вильярреал"))
        self.assertEqual(fixture_key("PSV Eindhoven", "Club Brugge"), fixture_key("ПСВ Эйндховен", "Брюгге"))
    def test_score_mismatch_is_quarantined(self):
        match, stats=fixtures(); stats["players"][0]["statistics"][0]["numeric_value"]=0
        mapping={
            ("/tournaments/results",(("page",1),("tournament","league"))):{"total_pages":1,"matches":[match]},
            ("/matches/details",(("match","m-1"),)):match,
            ("/matches/player-statistics",(("match","m-1"),)):stats}
        with tempfile.TemporaryDirectory() as tmp:
            result=Collector("http://local",Path(tmp),"2026-2027",session=Session(mapping)).collect_competition("epl","league")
            self.assertEqual(result["quarantined"],1)
            idx=json.loads(Path(result["index_path"]).read_text())
            self.assertEqual(idx["matches"]["m-1"]["state"],"quarantined")
            self.assertFalse((Path(tmp)/"epl"/"2026-2027"/"raw").exists())

if __name__=="__main__": unittest.main()
