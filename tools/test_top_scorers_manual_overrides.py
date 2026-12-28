import copy
import unittest

from merge_manual_top_scorer_overrides import merge_manual_overrides


def match(match_id, round_number, home, away, home_score, away_score):
    return {
        "match_id": match_id,
        "round_number": round_number,
        "home_team_id": home.lower(),
        "away_team_id": away.lower(),
        "home_team_name": home,
        "away_team_name": away,
        "home_score": home_score,
        "away_score": away_score,
        "source": "screenshot",
    }


def scorer(player_id, name, team, goals, match_ids):
    return {
        "player_id": player_id,
        "player_name": name,
        "team_name": team,
        "goals": goals,
        "matches_played_match_ids": match_ids,
        "teams": [{"team_id": team.lower(), "team_name": team, "goals": goals}],
    }


def generated_snapshot(round_number=4):
    return {
        "competition": "laliga",
        "season": "2026-2027",
        "round": {"stage": "regular", "round_number": round_number},
        "completed_matches_in_scope": 38,
        "selected_round_completed_matches": 8 if round_number == 4 else 0,
        "goals_total": 103,
        "screenshot_replaced_match_ids": [],
        "match_sources": [],
        "scorers": [
            {
                "player_id": "mbappe",
                "player_name": "Kylian Mbappé",
                "goals": 2,
                "matches_played_match_ids": ["flashscore-m1", "flashscore-m2"],
                "teams": [{"team_id": "real", "team_name": "Real Madrid", "goals": 2}],
            }
        ],
    }


def prior_snapshot():
    betis_id = "user-round-4-laliga-real-betis-real-madrid"
    valencia_id = "user-round-4-laliga-valencia-barcelona"
    return {
        "competition": "laliga",
        "season": "2026-2027",
        "round": {"stage": "regular", "round_number": 4},
        "completed_matches_in_scope": 40,
        "selected_round_completed_matches": 10,
        "goals_total": 112,
        "screenshot_replaced_match_ids": [betis_id, valencia_id],
        "match_sources": [
            match(betis_id, 4, "Real Betis", "Real Madrid", 4, 5),
            match(valencia_id, 4, "Valencia", "Barcelona", 0, 0),
        ],
        "manual_user_round4": {
            "games": [
                {"home": "Real Betis", "away": "Real Madrid"},
                {"home": "Valencia", "away": "Barcelona"},
            ]
        },
        "manual_user_round4_scorers": [
            scorer("65KF7LTO", "Cucho Hernández", "Betis", 1, [betis_id]),
            scorer("K6H9Uptn", "Troy Parrott", "Betis", 3, [betis_id]),
            scorer("manual-r2-kylian-mbapp-", "Kylian Mbappé", "Real Madrid", 2, [betis_id]),
            scorer("CbwQ4Mws", "Vinícius Júnior", "Real Madrid", 2, [betis_id]),
            scorer("manual-r4-laliga-yan-diomande", "Yan Diomande", "Real Madrid", 1, [betis_id]),
        ],
    }


class ManualTopScorerOverrideTests(unittest.TestCase):
    def test_preserves_screenshot_data_without_replacing_generated_base(self):
        generated = generated_snapshot()
        merged = merge_manual_overrides(generated, prior_snapshot())

        self.assertEqual(merged["completed_matches_in_scope"], 40)
        self.assertEqual(merged["selected_round_completed_matches"], 10)
        self.assertEqual(merged["goals_total"], 112)
        self.assertEqual(merged["scorers"][0]["goals"], 2)
        self.assertEqual(len(merged["match_sources"]), 2)
        self.assertEqual(len(merged["manual_user_round4_scorers"]), 5)
        self.assertIn("manual_user_round4", merged)

    def test_merge_is_idempotent(self):
        prior = prior_snapshot()
        merged = merge_manual_overrides(generated_snapshot(), prior)
        self.assertEqual(merge_manual_overrides(merged, prior), merged)

    def test_conflicting_manual_result_fails_instead_of_overwriting(self):
        generated = generated_snapshot()
        existing = prior_snapshot()
        generated["match_sources"] = [
            match(
                "user-round-4-laliga-real-betis-real-madrid",
                4,
                "Real Betis",
                "Real Madrid",
                3,
                5,
            )
        ]
        with self.assertRaisesRegex(ValueError, "Conflicting generated and screenshot result"):
            merge_manual_overrides(generated, existing)

    def test_later_round_keeps_manual_cumulative_records_without_closing_it(self):
        generated = generated_snapshot(round_number=5)
        generated["completed_matches_in_scope"] = 48
        generated["selected_round_completed_matches"] = 0
        prior = prior_snapshot()
        prior["round"] = {"stage": "regular", "round_number": 5}

        merged = merge_manual_overrides(generated, prior)

        self.assertEqual(merged["completed_matches_in_scope"], 50)
        self.assertEqual(merged["selected_round_completed_matches"], 0)
        self.assertEqual(merged["goals_total"], 112)
        self.assertEqual(len(merged["match_sources"]), 2)


if __name__ == "__main__":
    unittest.main()
