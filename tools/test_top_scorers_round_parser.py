import unittest
from top_scorers_round_parser import parse_round_label

class RoundParserTests(unittest.TestCase):
    def test_domestic(self):
        self.assertEqual(parse_round_label("Round 12", "epl")["round_number"], 12)
        self.assertEqual(parse_round_label("Jornada 3", "la-liga")["round_number"], 3)
    def test_ucl_league_phase(self):
        result = parse_round_label("League phase - Round 6", "ucl")
        self.assertEqual((result["stage"], result["round_number"]), ("league_phase", 6))
    def test_ucl_results_endpoint_short_round_label(self):
        result = parse_round_label("Round 3", "ucl")
        self.assertEqual((result["stage"], result["round_number"]), ("league_phase", 3))

    def test_knockout_labels_are_non_numeric(self):
        for label in ("1/8-finals", "Quarter-finals", "Semi-finals", "Final"):
            result = parse_round_label(label, "ucl")
            self.assertEqual(result["stage"], "knockout")
            self.assertIsNone(result["round_number"])
    def test_ucl_label_not_domestic_round(self):
        self.assertIsNone(parse_round_label("League phase - Round 2", "epl")["round_number"])
    def test_unknown_and_empty(self):
        self.assertEqual(parse_round_label(None, "ucl")["stage"], "unknown")
        self.assertEqual(parse_round_label("Group A", "ucl")["stage"], "unknown")

if __name__ == "__main__":
    unittest.main()
