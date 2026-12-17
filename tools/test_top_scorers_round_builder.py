import unittest
from top_scorers_round_builder import RoundBuildError, build_round_snapshot


def goal(pid, name, team, goals=1):
    return {"player_id":pid, "player_name":name, "team_id":team,
            "team_name":"Home" if team=="H" else "Away", "goals":goals}


def raw(mid, rnd, goals, comp="epl", stage="regular", appearances=None):
    result = {"competition":comp, "season":"2026-2027", "match_id":mid,
              "snapshot_sha256":"sha-"+mid, "normalized":{
                  "validation":"score_reconciled", "home_team_id":"H", "away_team_id":"A",
                  "home_score":2, "away_score":1, "date":f"2026-08-{rnd:02d}",
                  "player_goals":goals},
              "round":{"stage":stage,"round_number":rnd}}
    if appearances is not None:
        result["appearances"] = appearances
    return result


def index(rows, comp="epl"):
    return {"competition":comp,"season":"2026-2027","matches":{
        mid:{"state":state,"round":{"stage":stage,"round_number":rnd},
             "snapshot_sha256":"sha-"+mid}
        for mid,rnd,state,stage in rows}}


class RoundBuilderTests(unittest.TestCase):
    def test_cumulative_through_selected_round(self):
        raws={"m1":raw("m1",1,[goal("p1","Alpha","H",2)]),
              "m2":raw("m2",2,[goal("p1","Alpha","H"),goal("p2","Beta","A")]),
              "m3":raw("m3",3,[goal("p3","Gamma","H",3)])}
        idx=index([("m1",1,"validated","regular"),("m2",2,"validated","regular"),
                   ("m3",3,"validated","regular")])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":2},index=idx,raw_snapshots=raws)
        self.assertEqual(out["completed_matches_in_scope"],2)
        self.assertEqual(out["goals_total"],4)
        self.assertEqual([(x["player_id"],x["goals"]) for x in out["scorers"]],[("p1",3),("p2",1)])

    def test_verified_screenshot_replaces_both_teams_whole_match(self):
        raws={"m1":raw("m1",1,[goal("old-h","Old H","H",2),goal("old-a","Old A","A")])}
        idx=index([("m1",1,"validated","regular")])
        manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
            "status":"manual_verified","covered_team_ids":["H","A"],"home_team_id":"H","away_team_id":"A","home_score":3,"away_score":0,
            "player_goals":[goal("new-h","New H","H"),goal("new-a","New A","A",2)]}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots=raws,screenshot_records=manual,controlled_team_ids={"H"})
        self.assertEqual(out["goals_total"],3)
        self.assertEqual({x["player_id"] for x in out["scorers"]},{"new-h","new-a"})
        self.assertEqual(out["screenshot_replaced_match_ids"],["m1"])
        self.assertEqual(out["match_sources"][0]["home_score"],3)
        self.assertEqual(out["match_sources"][0]["away_score"],0)
        self.assertEqual(out["match_sources"][0]["source"],"screenshot")

    def test_matches_played_uses_positive_minutes_zero_and_unknown_correctly(self):
        idx=index([("m1",1,"validated","regular")])
        appearances=[
            {"player_id":"played","minutes":90,"appearance":"yes"},
            {"player_id":"bench","minutes":0,"appearance":"no"},
            {"player_id":"unknown","minutes":None,"appearance":"unknown"},
        ]
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":raw("m1",1,[
                goal("played","Played","H"),goal("bench","Bench","H"),
                goal("unknown","Unknown","A")],appearances=appearances)})
        rows={row["player_id"]:row for row in out["scorers"]}
        self.assertEqual(rows["played"]["matches_played"],1)
        self.assertTrue(rows["played"]["matches_played_complete"])
        self.assertEqual(rows["bench"]["matches_played"],1)
        self.assertFalse(rows["bench"]["matches_played_complete"])
        self.assertEqual(rows["bench"]["matches_played_rule"],"scored_match_minimum")
        self.assertEqual(rows["unknown"]["matches_played"],1)
        self.assertFalse(rows["unknown"]["matches_played_complete"])
        self.assertEqual(rows["unknown"]["matches_played_rule"],"scored_match_minimum")

    def test_screenshot_scorers_count_as_played_without_flashscore_minutes(self):
        idx=index([("m1",1,"validated","regular")])
        manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
            "status":"manual_verified","covered_team_ids":["H","A"],"home_team_id":"H","away_team_id":"A","home_score":3,"away_score":0,
            "player_goals":[goal("new-h","New H","H"),goal("new-a","New A","A")]}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":raw("m1",1,[goal("old-h","Old H","H")],
                appearances=[{"player_id":"new-h","minutes":90}])},
            screenshot_records=manual)
        rows={row["player_id"]:row for row in out["scorers"]}
        self.assertEqual(rows["new-h"]["matches_played"],1)
        self.assertEqual(rows["new-a"]["matches_played"],1)
        self.assertNotIn("old-h",rows)

    def test_missing_appearance_data_is_not_treated_as_zero(self):
        idx=index([("m1",1,"validated","regular")])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":raw("m1",1,[goal("p1","Alpha","H")])})
        self.assertEqual(out["scorers"][0]["matches_played"],1)
        self.assertFalse(out["scorers"][0]["matches_played_complete"])
        self.assertEqual(out["scorers"][0]["matches_played_rule"],"scored_match_minimum")

    def test_unverified_controlled_fixture_excludes_both_teams(self):
        idx=index([("m1",1,"validated","regular")])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":raw("m1",1,[
                goal("owner","Owner player","H",2),
                goal("opponent","Opponent player","A",1)])},
            controlled_team_ids={"H"})
        self.assertEqual(out["completed_matches_in_scope"],0)
        self.assertEqual(out["selected_round_completed_matches"],0)
        self.assertEqual(out["goals_total"],0)
        self.assertEqual(out["scorers"],[])

    def test_pending_screenshot_does_not_replace(self):
        idx=index([("m1",1,"validated","regular")])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":raw("m1",1,[goal("p1","Alpha","H",2)])},
            screenshot_records={"m1":{"status":"pending_review","player_goals":[]}})
        self.assertEqual(out["scorers"][0]["player_id"],"p1")
        self.assertEqual(out["match_sources"][0]["source"],"flashscore")

    def test_screenshot_requires_both_teams(self):
        idx=index([("m1",1,"validated","regular")])
        manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
            "status":"manual_verified","covered_team_ids":["H"],"player_goals":[]}}
        with self.assertRaises(RoundBuildError):
            build_round_snapshot(competition="epl",season="2026-2027",
                selected_round={"stage":"regular","round_number":1},index=idx,
                raw_snapshots={"m1":raw("m1",1,[])},screenshot_records=manual)

    def test_verified_screenshot_rejects_invalid_scorer_rows_and_fractional_goals(self):
        idx=index([("m1",1,"validated","regular")])
        for bad_row in (None, goal("p1","Alpha","H",1.5), goal("", "No ID", "H", 1)):
            manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
                "status":"manual_verified","covered_team_ids":["H","A"],"home_team_id":"H","away_team_id":"A","home_score":3,"away_score":0,"player_goals":[bad_row]}}
            with self.subTest(row=bad_row), self.assertRaises(RoundBuildError):
                build_round_snapshot(competition="epl",season="2026-2027",
                    selected_round={"stage":"regular","round_number":1},index=idx,
                    raw_snapshots={"m1":raw("m1",1,[])},screenshot_records=manual)

    def test_raw_hash_must_match_index(self):
        idx=index([("m1",1,"validated","regular")])
        bad=raw("m1",1,[goal("p1","Alpha","H")]); bad["snapshot_sha256"]="wrong"
        with self.assertRaises(RoundBuildError):
            build_round_snapshot(competition="epl",season="2026-2027",
                selected_round={"stage":"regular","round_number":1},index=idx,raw_snapshots={"m1":bad})

    def test_ucl_is_stage_scoped(self):
        idx=index([("m1",1,"validated","league_phase"),("m2",2,"validated","league_phase")],"ucl")
        raws={"m1":raw("m1",1,[goal("p1","Alpha","H")],"ucl","league_phase"),
              "m2":raw("m2",2,[goal("p2","Beta","A")],"ucl","league_phase")}
        out=build_round_snapshot(competition="ucl",season="2026-2027",
            selected_round={"stage":"league_phase","round_number":1},index=idx,raw_snapshots=raws)
        self.assertEqual([m["match_id"] for m in out["match_sources"]],["m1"])
        with self.assertRaises(RoundBuildError):
            build_round_snapshot(competition="ucl",season="2026-2027",
                selected_round={"stage":"regular","round_number":1},index=idx,raw_snapshots=raws)

    def test_transfer_tracks_multiple_clubs_without_splitting_player(self):
        idx=index([("m1",1,"validated","regular"),("m2",2,"validated","regular")])
        raws={"m1":raw("m1",1,[goal("p1","Alpha","H")]),
              "m2":raw("m2",2,[goal("p1","Alpha","A",2)])}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":2},index=idx,raw_snapshots=raws)
        self.assertEqual(out["scorers"][0]["goals"],3)
        self.assertEqual(set(out["scorers"][0]["team_ids"]),{"H","A"})
        self.assertEqual(out["scorers"][0]["team_name"],"Multiple teams")

    def test_future_or_unfinished_selected_round_is_viewable(self):
        idx=index([("m1",1,"validated","regular")])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":38},index=idx,
            raw_snapshots={"m1":raw("m1",1,[goal("p1","Alpha","H")])})
        self.assertEqual(out["selected_round_completed_matches"],0)
        self.assertEqual(out["scorers"][0]["goals"],1)



    def test_controlled_club_scorer_counts_distinct_verified_gameplay_matches(self):
        idx=index([("m1",1,"validated","regular")])
        fixture=raw("m1",1,[])
        manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
            "status":"manual_verified","covered_team_ids":["H","A"],"home_team_id":"H","away_team_id":"A",
            "home_score":2,"away_score":1,
            "player_goals":[goal("owned","Owned scorer","H",2)]}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":5},index=idx,
            raw_snapshots={"m1":fixture},screenshot_records=manual,controlled_team_ids={"H"})
        row=next(x for x in out["scorers"] if x["player_id"]=="owned")
        self.assertEqual(row["goals"],2)
        self.assertEqual(row["matches_played"],1)
        self.assertTrue(row["matches_played_complete"])
        self.assertEqual(row["matches_played_rule"],"validated_match_minutes")

    def test_incomplete_minutes_fall_back_to_distinct_scoring_matches_not_goal_count(self):
        idx=index([("m1",1,"validated","regular"),("m2",2,"validated","regular")])
        raws={"m1":raw("m1",1,[goal("p1","Alpha","H",3)]),
              "m2":raw("m2",2,[goal("p1","Alpha","H",2)])}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":2},index=idx,raw_snapshots=raws)
        row=out["scorers"][0]
        self.assertEqual(row["goals"],5)
        self.assertEqual(row["matches_played"],2)
        self.assertFalse(row["matches_played_complete"])
        self.assertEqual(row["matches_played_rule"],"scored_match_minimum")

    def test_opponent_hat_trick_against_controlled_club_counts_one_appearance(self):
        idx=index([("m1",1,"validated","regular")])
        fixture=raw("m1",1,[])
        manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
            "status":"manual_verified","covered_team_ids":["H","A"],"home_team_id":"H","away_team_id":"A",
            "home_score":0,"away_score":3,
            "player_goals":[goal("opponent","Opponent scorer","A",3)]}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":5},index=idx,
            raw_snapshots={"m1":fixture},screenshot_records=manual,controlled_team_ids={"H"})
        row=next(x for x in out["scorers"] if x["player_id"]=="opponent")
        self.assertEqual(row["goals"],3)
        self.assertEqual(row["matches_played"],1)
        self.assertTrue(row["matches_played_complete"])
        self.assertEqual(row["matches_played_rule"],"validated_match_minutes")

if __name__ == "__main__":
    unittest.main()
