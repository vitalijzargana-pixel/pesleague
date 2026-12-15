import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'tools' / 'update_flashscore_top_scorers.py'
SPEC = importlib.util.spec_from_file_location('flashscore_scorer_builder', SCRIPT)
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)
squad_roster_players = BUILDER.squad_roster_players
career_competition_row = BUILDER.career_competition_row
validate_rows = BUILDER.validate_rows

class ScorerFeedTests(unittest.TestCase):
    def test_total_squad_is_only_roster_discovery(self):
        payload = {"groups": [{"name": "Forwards", "players": [
            {"player": {"id": "p1", "name": "Player One"}, "matches_played": 30, "goals": 10}
        ]}]}
        rows = squad_roster_players(payload)
        self.assertEqual(rows[0]["player"]["id"], "p1")
        self.assertEqual(rows[0]["goals"], 10)

    def test_uses_exact_season_competition_and_club_career_row(self):
        payload = {"career": [
            {"name": "League", "seasons": [
                {"season": "2026/2027", "team": {"id": "club1"},
                 "competition": {"name": "Serie A"}, "matches_played": 12, "goals": 5},
                {"season": "2026/2027", "team": {"id": "club1"},
                 "competition": {"name": "Coppa Italia"}, "matches_played": 2, "goals": 1},
                {"season": "2025/2026", "team": {"id": "club1"},
                 "competition": {"name": "Serie A"}, "matches_played": 30, "goals": 10}
            ]}
        ]}
        row = career_competition_row(payload, ["Serie A"], "2026/2027", "club1")
        self.assertEqual(row["matches_played"], 12)
        self.assertEqual(row["goals"], 5)

    def test_does_not_fallback_to_total_or_other_club(self):
        payload = {"career": [
            {"name": "League", "seasons": [
                {"season": "2026/2027", "team": {"id": "club2"},
                 "competition": {"name": "Serie A"}, "matches_played": 12, "goals": 5},
                {"season": "2026/2027", "team": {"id": "club1"},
                 "competition": {"name": "Coppa Italia"}, "matches_played": 2, "goals": 1}
            ]}
        ]}
        self.assertIsNone(career_competition_row(payload, ["Serie A"], "2026/2027", "club1"))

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
