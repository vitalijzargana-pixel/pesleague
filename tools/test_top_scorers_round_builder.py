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
            raw_snapshots=raws,screenshot_records=manual)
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
                goal("played","Played","H"),
                goal("unknown","Unknown","A")],appearances=appearances)})
        rows={row["player_id"]:row for row in out["scorers"]}
        self.assertEqual(rows["played"]["matches_played"],1)
        self.assertNotIn("bench",rows)
        self.assertEqual(rows["unknown"]["matches_played"],1)

    def test_same_match_goal_counts_full_appearance_even_with_zero_minutes(self):
        idx=index([("m1",1,"validated","regular")])
        snapshot=raw("m1",1,[goal("scorer","Scorer","H")],appearances=[
            {"player_id":"scorer","minutes":0},
        ])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":snapshot})
        self.assertEqual(out["scorers"][0]["matches_played"],1)

    def test_screenshot_visible_participation_without_goal_counts_match(self):
        idx=index([("m1",1,"validated","regular"),("m2",2,"validated","regular")])
        first=raw("m1",1,[goal("p1","Scorer","H")])
        second=raw("m2",2,[goal("opponent","Opponent","A")])
        def verified(mid, rnd, goals, appearances):
            return {"competition":"epl","season":"2026-2027","match_id":mid,
                "status":"manual_verified","covered_team_ids":["H","A"],
                "home_team_id":"H","away_team_id":"A","home_score":1,"away_score":0,
                "round_number":rnd,"player_goals":goals,
                "home_score":0 if rnd==2 else 1,"away_score":1 if rnd==2 else 0,
                "player_appearances":appearances}
        manual={
            "m1":verified("m1",1,[goal("p1","Scorer","H")],[]),
            "m2":verified("m2",2,[goal("opponent","Opponent","A")],[
                {"player_id":"p1","player_name":"Scorer","team_id":"H"}]),
        }
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":2},index=idx,
            raw_snapshots={"m1":first,"m2":second},screenshot_records=manual)
        scorer=next(row for row in out["scorers"] if row["player_id"]=="p1")
        self.assertEqual(scorer["goals"],1)
        self.assertEqual(scorer["matches_played"],2)
        self.assertEqual(scorer["screenshot_match_appearances"],2)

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

    def test_goal_evidence_never_leaves_appearance_blank(self):
        idx=index([("m1",1,"validated","regular")])
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":raw("m1",1,[goal("p1","Alpha","H")])})
        self.assertEqual(out["scorers"][0]["matches_played"],1)


    def test_complete_roster_absence_means_no_appearance(self):
        idx=index([("m1",1,"validated","regular")])
        snapshot=raw("m1",1,[goal("scorer","Scorer","H")],appearances=[
            {"player_id":"scorer","minutes":90},
            {"player_id":"keeper","minutes":90},
        ])
        snapshot["raw_player_statistics"]={"player_count":2,"players":[
            {"player":{"id":"scorer"},"team":{"id":"H"}},
            {"player":{"id":"keeper"},"team":{"id":"A"}},
        ]}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":snapshot})
        self.assertEqual(out["scorers"][0]["matches_played"],1)

    def test_goal_evidence_counts_even_when_another_roster_is_incomplete(self):
        idx=index([("m1",1,"validated","regular"),("m2",2,"validated","regular")])
        first=raw("m1",1,[],appearances=[
            {"player_id":"other","minutes":90},
            {"player_id":"away","minutes":90},
        ])
        first["raw_player_statistics"]={"player_count":3,"players":[
            {"player":{"id":"other"},"team":{"id":"H"}},
            {"player":{"id":"away"},"team":{"id":"A"}},
        ]}
        second=raw("m2",2,[goal("scorer","Scorer","H")],appearances=[
            {"player_id":"scorer","minutes":90},
            {"player_id":"away2","minutes":90},
        ])
        second["raw_player_statistics"]={"player_count":2,"players":[
            {"player":{"id":"scorer"},"team":{"id":"H"}},
            {"player":{"id":"away2"},"team":{"id":"A"}},
        ]}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":2},index=idx,
            raw_snapshots={"m1":first,"m2":second})
        self.assertEqual(out["scorers"][0]["matches_played"],1)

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


    def test_excluded_owned_fixture_does_not_use_flashscore(self):
        idx=index([("m1",1,"validated","regular"),("m2",2,"validated","regular")])
        first=raw("m1",1,[goal("p1","Scorer","H")],appearances=[
            {"player_id":"p1","minutes":90},
        ])
        first["raw_match"]={"home":{"id":"H","name":"Everton"},"away":{"id":"A","name":"Watford"}}
        excluded=raw("m2",2,[])
        excluded["normalized"]["home_team_id"]="OWNED"
        excluded["normalized"]["away_team_id"]="H"
        excluded["raw_match"]={"home":{"id":"OWNED","name":"Manchester City"},"away":{"id":"H","name":"Everton"}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":2},index=idx,
            raw_snapshots={"m1":first,"m2":excluded})
        scorer=out["scorers"][0]
        self.assertEqual(scorer["matches_played"],1)

    def test_flashscore_fixture_involving_owned_team_is_excluded(self):
        idx=index([("m1",1,"validated","regular")])
        fixture=raw("m1",1,[{"player_id":"star","player_name":"Erling Haaland","team_id":"H","team_name":"Manchester City","goals":2},
                            {"player_id":"rival","player_name":"Rival","team_id":"A","team_name":"Bournemouth","goals":1}])
        fixture["raw_match"]={"home":{"name":"Manchester City"},"away":{"name":"Bournemouth"}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,raw_snapshots={"m1":fixture})
        self.assertEqual(out["completed_matches_in_scope"],0)
        self.assertEqual(out["goals_total"],0)
        self.assertEqual(out["scorers"],[])
        self.assertEqual(out["match_sources"],[])

    def test_ac_milan_alias_is_screenshot_only(self):
        idx=index([("m1",1,"validated","regular")],comp="serie-a")
        fixture=raw("m1",1,[{"player_id":"ramos","player_name":"Goncalo Ramos",
            "team_id":"H","team_name":"AC Milan","goals":1}],comp="serie-a")
        fixture["raw_match"]={"home":{"name":"AC Milan"},"away":{"name":"Bologna"}}
        out=build_round_snapshot(competition="serie-a",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,raw_snapshots={"m1":fixture})
        self.assertEqual(out["completed_matches_in_scope"],0)
        self.assertEqual(out["goals_total"],0)
        self.assertEqual(out["scorers"],[])
        self.assertEqual(out["match_sources"],[])

    def test_manual_screenshot_keeps_controlled_fixture_for_both_teams(self):
        idx=index([("m1",1,"validated","regular")])
        fixture=raw("m1",1,[goal("old-h","Old H","H",2),goal("old-a","Old A","A")])
        fixture["raw_match"]={"home":{"name":"Manchester City"},"away":{"name":"Bournemouth"}}
        manual={"m1":{"competition":"epl","season":"2026-2027","match_id":"m1",
            "status":"manual_verified","covered_team_ids":["H","A"],"home_team_id":"H","away_team_id":"A",
            "home_score":1,"away_score":1,
            "player_goals":[
                {"player_id":"manual-city","player_name":"Manual City","team_id":"H","team_name":"Manchester City","goals":1},
                {"player_id":"manual-rival","player_name":"Manual Rival","team_id":"A","team_name":"Bournemouth","goals":1}]}}
        out=build_round_snapshot(competition="epl",season="2026-2027",
            selected_round={"stage":"regular","round_number":1},index=idx,
            raw_snapshots={"m1":fixture},screenshot_records=manual)
        self.assertEqual(out["completed_matches_in_scope"],1)
        self.assertEqual(out["goals_total"],2)
        self.assertEqual({x["player_id"] for x in out["scorers"]},{"manual-city","manual-rival"})
        self.assertEqual(out["match_sources"][0]["source"],"screenshot")

if __name__ == "__main__":
    unittest.main()
