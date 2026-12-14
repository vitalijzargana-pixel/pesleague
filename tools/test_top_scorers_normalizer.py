import unittest
from top_scorers_normalizer import MatchValidationError, choose_match_contribution, normalize_match

HOME = {"id": "H", "name": "Home FC"}
AWAY = {"id": "A", "name": "Away FC"}


def row(pid, name, team, goals=0, own=0):
    return {
        "player": {"id": pid, "name": name},
        "team": {"id": team, "name": "Home FC" if team == "H" else "Away FC"},
        "statistics": [
            {"id": "GOALS", "numeric_value": float(goals)},
            {"id": "GOALS_OWN", "numeric_value": float(own)},
        ],
    }


class NormalizerTests(unittest.TestCase):
    def match(self, home_score, away_score):
        return {
            "id": "match-1", "home": HOME, "away": AWAY,
            "home_score": home_score, "away_score": away_score,
            "round": "Round 1", "date": "2026-09-01",
        }

    def test_regular_goals_reconcile(self):
        out = normalize_match(
            competition="epl", season="2026-2027", match=self.match(2, 1),
            players=[row("p1", "One", "H", 2), row("p2", "Two", "A", 1)],
        )
        self.assertEqual(out["validation"], "score_reconciled")
        self.assertEqual(sum(x["goals"] for x in out["player_goals"]), 3)

    def test_own_goal_reconciles_but_is_not_personal_scorer_goal(self):
        out = normalize_match(
            competition="ligue-1", season="2026-2027", match=self.match(1, 2),
            players=[
                row("home-scorer", "Home scorer", "H", 1),
                row("own-goal", "Own goal player", "H", 0, 1),
                row("away-scorer", "Away scorer", "A", 1),
            ],
        )
        self.assertEqual(out["credited_goals_by_team"], {"H": 1, "A": 1})
        self.assertEqual(out["own_goals_by_defending_team"], {"H": 1, "A": 0})
        self.assertEqual(
            {x["player_id"] for x in out["player_goals"]},
            {"home-scorer", "away-scorer"},
        )

    def test_bad_score_is_quarantined(self):
        with self.assertRaises(MatchValidationError):
            normalize_match(
                competition="epl", season="2026-2027", match=self.match(2, 1),
                players=[row("p1", "One", "H", 1)],
            )

    def test_verified_screenshot_replaces_entire_match(self):
        flashscore = {
            "match_id": "match-1",
            "player_goals": [{"player_id": "old-home"}, {"player_id": "old-away"}],
            "source": "flashscore",
        }
        screenshot = {
            "match_id": "match-1", "status": "manual_verified",
            "player_goals": [{"player_id": "new-home"}, {"player_id": "new-away"}],
        }
        chosen = choose_match_contribution(flashscore, screenshot)
        self.assertEqual(chosen["source"], "screenshot")
        self.assertEqual(
            {x["player_id"] for x in chosen["player_goals"]},
            {"new-home", "new-away"},
        )


    def test_missing_statistic_id_is_rejected(self):
        bad = row("p1", "One", "H", 1)
        bad["statistics"][0].pop("id")
        with self.assertRaises(MatchValidationError):
            normalize_match(competition="epl", season="2026-2027", match=self.match(1, 0), players=[bad])

    def test_duplicate_statistic_id_is_rejected(self):
        bad = row("p1", "One", "H", 1)
        bad["statistics"].append({"id": "GOALS", "numeric_value": 1})
        with self.assertRaises(MatchValidationError):
            normalize_match(competition="epl", season="2026-2027", match=self.match(1, 0), players=[bad])

    def test_duplicate_player_identity_is_rejected(self):
        with self.assertRaises(MatchValidationError):
            normalize_match(competition="epl", season="2026-2027", match=self.match(1, 0),
                            players=[row("p1", "One", "H", 1), row("p1", "One", "H")])

    def test_empty_or_malformed_player_statistics_are_rejected(self):
        cases = [[], [{"player": {"id": "p1"}, "team": {"id": "H"}, "statistics": "bad"}]]
        for players in cases:
            with self.subTest(players=players), self.assertRaises(MatchValidationError):
                normalize_match(competition="epl", season="2026-2027", match=self.match(0, 0), players=players)

    def test_home_away_team_mismatch_is_rejected(self):
        with self.assertRaises(MatchValidationError):
            normalize_match(competition="epl", season="2026-2027", match=self.match(1, 0),
                            players=[row("p1", "One", "A", 1)])

    def test_valid_zero_zero_match_reconciles(self):
        out = normalize_match(competition="epl", season="2026-2027", match=self.match(0, 0),
                              players=[row("p1", "One", "H"), row("p2", "Two", "A")])
        self.assertEqual(out["validation"], "score_reconciled")
        self.assertEqual(out["player_goals"], [])

    def test_own_goal_only_match_reconciles(self):
        out = normalize_match(competition="epl", season="2026-2027", match=self.match(1, 0),
                              players=[row("p1", "Defender", "A", own=1), row("p2", "Home player", "H")])
        self.assertEqual(out["player_goals"], [])
        self.assertEqual(out["own_goals_by_defending_team"], {"H": 0, "A": 1})

    def test_unverified_screenshot_does_not_override(self):
        flashscore = {"match_id": "match-1", "source": "flashscore"}
        screenshot = {
            "match_id": "match-1", "status": "pending_review", "player_goals": [],
        }
        self.assertIs(choose_match_contribution(flashscore, screenshot), flashscore)


if __name__ == "__main__":
    unittest.main()
