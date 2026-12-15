import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'tools' / 'update_flashscore_top_scorers.py'
SPEC = importlib.util.spec_from_file_location('flashscore_scorer_builder', SCRIPT)
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)
competition_squad_rows = BUILDER.competition_squad_rows
validate_rows = BUILDER.validate_rows

class ScorerFeedTests(unittest.TestCase):
    def test_selects_competition_specific_squad_table(self):
        payload = {
            "by_competition": [
                {"competition": "Total", "groups": [{"players": [{"matches_played": 30, "goals": 10}]}]},
                {"competition": "Premier League", "groups": [{"players": [
                    {"player": {"id": "p1", "name": "Player One"}, "matches_played": 12, "goals": 5}
                ]}]}
            ]
        }
        rows = competition_squad_rows(payload, ["Premier League"], "Club")
        self.assertEqual(rows[0]["goals"], 5)
        self.assertEqual(rows[0]["matches_played"], 12)

    def test_rejects_all_identical_goal_totals(self):
        rows = [
            {"player": f"Player {chr(65 + i)}", "team": "Club", "team_logo": "https://x/logo.png",
             "appearances": 1, "goals": 3}
            for i in range(6)
        ]
        with self.assertRaisesRegex(RuntimeError, "identical"):
            validate_rows("EPL", rows)

    def test_rejects_missing_crest(self):
        rows = [
            {"player": f"Player {chr(65 + i)}", "team": "Club", "team_logo": "",
             "appearances": i + 1, "goals": i}
            for i in range(6)
        ]
        with self.assertRaisesRegex(RuntimeError, "logo"):
            validate_rows("EPL", rows)

    def test_rejects_missing_appearances(self):
        rows = [
            {"player": f"Player {chr(65 + i)}", "team": "Club", "team_logo": "https://x/logo.png",
             "appearances": None, "goals": i}
            for i in range(6)
        ]
        with self.assertRaisesRegex(RuntimeError, "appearances"):
            validate_rows("EPL", rows)

if __name__ == "__main__":
    unittest.main()
