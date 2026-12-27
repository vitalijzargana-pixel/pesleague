#!/usr/bin/env python3
"""Build every contiguous, fully covered cumulative domestic scorer round."""
import argparse
import json
from collections import Counter
from pathlib import Path

from top_scorers_round_builder import OWNED_TEAMS, build_from_directory


EXPECTED_MATCHES_PER_ROUND = {
    "epl": 10,
    "laliga": 10,
    "serie-a": 10,
    "ligue-1": 9,
}


def contiguous_complete_rounds(index, expected_matches):
    counts = Counter()
    for match in (index.get("matches") or {}).values():
        round_info = match.get("round") or {}
        number = round_info.get("round_number")
        if match.get("state") == "validated" and round_info.get("stage") == "regular" and isinstance(number, int):
            counts[number] += 1
    rounds = []
    number = 1
    while counts[number] == expected_matches:
        rounds.append(number)
        number += 1
    return rounds, dict(sorted(counts.items()))


def build_all(data_root, season="2026-2027"):
    summaries = []
    for competition, expected in EXPECTED_MATCHES_PER_ROUND.items():
        root = Path(data_root) / competition / season
        index = json.loads((root / "index.json").read_text("utf-8"))
        if index.get("competition") != competition or index.get("season") != season:
            raise RuntimeError(f"{competition}: index season/competition mismatch")
        rounds, counts = contiguous_complete_rounds(index, expected)
        if not rounds:
            raise RuntimeError(f"{competition}: no fully covered Round 1")
        manual_path = root / "manual.json"
        manual = json.loads(manual_path.read_text("utf-8")).get("matches", {}) if manual_path.exists() else {}
        for number in rounds:
            output = build_from_directory(data_root, competition, season, number)
            snapshot = json.loads(output.read_text("utf-8"))
            verified_manual_ids = {
                str(mid) for mid, record in manual.items()
                if record.get("status") == "manual_verified"
                and isinstance(record.get("round_number"), int)
                and record["round_number"] <= number
            }
            expected_matches = 0
            expected_round_matches = 0
            for mid, entry in (index.get("matches") or {}).items():
                round_info = entry.get("round") or {}
                rn = round_info.get("round_number")
                if entry.get("state") != "validated" or round_info.get("stage") != "regular" or not isinstance(rn, int) or rn > number:
                    continue
                fixture_names = {
                    str(entry.get("home_team_name") or ""),
                    str(entry.get("away_team_name") or ""),
                }
                raw_path = entry.get("raw_path")
                if raw_path:
                    raw_file = Path(data_root) / competition / season / raw_path.split("/" + competition + "/" + season + "/", 1)[-1]
                    if raw_file.exists():
                        raw = json.loads(raw_file.read_text("utf-8"))
                        raw_match = raw.get("raw_match") or {}
                        fixture_names.update({
                            str((raw_match.get("home") or {}).get("name") or ""),
                            str((raw_match.get("away") or {}).get("name") or ""),
                        })
                controlled_fixture = bool(fixture_names & OWNED_TEAMS.get(competition, set()))
                if controlled_fixture and str(mid) not in verified_manual_ids:
                    continue
                expected_matches += 1
                if rn == number:
                    expected_round_matches += 1
            if snapshot.get("aggregation") != "cumulative_through_selected_round":
                raise RuntimeError(f"{competition} R{number}: aggregation mode mismatch")
            if snapshot.get("completed_matches_in_scope") != expected_matches:
                raise RuntimeError(f"{competition} R{number}: expected {expected_matches} eligible cumulative matches, got {snapshot.get('completed_matches_in_scope')}")
            if snapshot.get("selected_round_completed_matches") != expected_round_matches:
                raise RuntimeError(f"{competition} R{number}: expected {expected_round_matches} eligible matches in selected round, got {snapshot.get('selected_round_completed_matches')}")
            expected_screenshots = {
                str(mid) for mid, record in manual.items()
                if record.get("status") == "manual_verified"
                and isinstance(record.get("round_number"), int)
                and record["round_number"] <= number
            }
            actual_screenshots = set(snapshot.get("screenshot_replaced_match_ids") or [])
            if not expected_screenshots.issubset(actual_screenshots):
                raise RuntimeError(f"{competition} R{number}: verified screenshot replacements missing: {sorted(expected_screenshots - actual_screenshots)}")
        summaries.append({
            "competition": competition,
            "built_rounds": rounds,
            "expected_matches_per_round": expected,
            "indexed_match_counts": counts,
            "last_complete_round": rounds[-1],
            "snapshots": [{
                "round": n,
                "path": str(root / "rounds" / f"round-{n}.json")
            } for n in rounds]
        })
    return summaries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("data/top-scorers"))
    parser.add_argument("--season", default="2026-2027")
    args = parser.parse_args()
    result = build_all(args.data_root, args.season)
    print(json.dumps(result, ensure_ascii=False, indent=2))
