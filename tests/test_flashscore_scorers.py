import unittest
from tools.update_flashscore_top_scorers import competition_squad_rows, validate_rows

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
            {"player": f"Player {i}", "team": "Club", "team_logo": "https://x/logo.png",
             "appearances": 1, "goals": 3}
            for i in range(6)
        ]
        with self.assertRaisesRegex(RuntimeError, "identical"):
            validate_rows("EPL", rows)

    def test_rejects_missing_crest(self):
        rows = [
            {"player": f"Player {i}", "team": "Club", "team_logo": "",
             "appearances": i + 1, "goals": i}
            for i in range(6)
        ]
        with self.assertRaisesRegex(RuntimeError, "logo"):
            validate_rows("EPL", rows)

    def test_rejects_missing_appearances(self):
        rows = [
            {"player": f"Player {i}", "team": "Club", "team_logo": "https://x/logo.png",
             "appearances": None, "goals": i}
            for i in range(6)
        ]
        with self.assertRaisesRegex(RuntimeError, "appearances"):
            validate_rows("EPL", rows)

if __name__ == "__main__":
    unittest.main()
