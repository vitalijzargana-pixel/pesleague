import unittest
from build_cumulative_scorer_snapshots import contiguous_complete_rounds


class CumulativeRoundCoverageTests(unittest.TestCase):
    def test_stops_at_first_incomplete_round(self):
        index = {"matches": {
            **{f"r1-{i}": {"state": "validated", "round": {"stage": "regular", "round_number": 1}} for i in range(10)},
            **{f"r2-{i}": {"state": "validated", "round": {"stage": "regular", "round_number": 2}} for i in range(10)},
            **{f"r3-{i}": {"state": "validated", "round": {"stage": "regular", "round_number": 3}} for i in range(8)},
            "r4-a": {"state": "validated", "round": {"stage": "regular", "round_number": 4}},
        }}
        rounds, counts = contiguous_complete_rounds(index, 10)
        self.assertEqual(rounds, [1, 2])
        self.assertEqual(counts[3], 8)
        self.assertEqual(counts[4], 1)

    def test_ignores_unvalidated_and_other_stages(self):
        index = {"matches": {
            **{f"r1-{i}": {"state": "validated", "round": {"stage": "regular", "round_number": 1}} for i in range(9)},
            "unvalidated": {"state": "quarantined", "round": {"stage": "regular", "round_number": 1}},
            "cup": {"state": "validated", "round": {"stage": "cup", "round_number": 1}},
        }}
        rounds, _ = contiguous_complete_rounds(index, 10)
        self.assertEqual(rounds, [])


if __name__ == "__main__":
    unittest.main()
