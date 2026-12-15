import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "tools" / "build_ucl_scorer_match_stats.py"
SPEC = importlib.util.spec_from_file_location("ucl_match_stats", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class UCLMatchStatsTests(unittest.TestCase):
    def test_fixture_identity_matches_browser_scoring_module_format(self):
        self.assertEqual(
            MODULE.fixture_key(2, "Реал", "Ливерпуль"),
            MODULE.fixture_key(2, "Ливерпуль", "Реал"),
        )
        self.assertEqual(
            "|".join([MODULE.SEASON, "ucl", "2", *sorted([
                MODULE.label("Реал"), MODULE.label("Ливерпуль")
            ])]),
            "2026/2027|ucl|2|ливерпуль|реал",
        )

    def test_maps_flashscore_aliases_to_custom_calendar_labels(self):
        self.assertEqual(MODULE.canonical_team("Paris Saint-Germain"), "ПСЖ")
        self.assertEqual(MODULE.canonical_team("Club Brugge"), "Брюгге")
        self.assertEqual(MODULE.canonical_team("PSV Eindhoven"), "ПСВ Эйндховен")

    def test_only_counts_players_with_positive_minutes(self):
        payload = {"players": [
            {"player": {"id": "p1", "name": "Player One"}, "team": {"name": "Arsenal"},
             "statistics": [{"name": "Minutes played", "numeric_value": 90},
                            {"name": "Goals", "numeric_value": 1}]},
            {"player": {"id": "p2", "name": "Unused Sub"}, "team": {"name": "Napoli"},
             "statistics": [{"name": "Minutes played", "numeric_value": 0},
                            {"name": "Goals", "numeric_value": 0}]},
            {"player": {"id": "p3", "name": "Player Three"}, "team": {"name": "Napoli"},
             "statistics": [{"name": "Minutes played", "numeric_value": 90},
                            {"name": "Goals", "numeric_value": 0}]},
        ]}
        rows = MODULE.parse_player_rows(payload, "Арсенал", "Наполи", 1, 0)
        self.assertEqual([r["player"] for r in rows], ["Player One", "Player Three"])
        self.assertEqual(sum(r["goals"] for r in rows if r["team"] == "Арсенал"), 1)

    def test_rejects_missing_minutes_or_goals_instead_of_guessing(self):
        payload = {"players": [
            {"player": {"id": "p1", "name": "Player One"}, "team": {"name": "Arsenal"},
             "statistics": [{"name": "Goals", "numeric_value": 1}]}
        ]}
        with self.assertRaisesRegex(RuntimeError, "Missing minutes/goals"):
            MODULE.parse_player_rows(payload, "Арсенал", "Наполи", 1, 0)

    def test_rejects_unreconciled_score_own_goal_or_incomplete_stats(self):
        payload = {"players": [
            {"player": {"id": "p1", "name": "Player One"}, "team": {"name": "Arsenal"},
             "statistics": [{"name": "Minutes played", "numeric_value": 90},
                            {"name": "Goals", "numeric_value": 0}]}
        ]}
        with self.assertRaisesRegex(RuntimeError, "do not reconcile"):
            MODULE.parse_player_rows(payload, "Арсенал", "Наполи", 1, 0)

if __name__ == "__main__":
    unittest.main()
