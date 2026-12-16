#!/usr/bin/env python3
"""Build and validate Round 1 cumulative scorer snapshots with verified screenshot replacements."""
import json
from pathlib import Path
from top_scorers_round_builder import build_from_directory

ROOT = Path("data/top-scorers")
SEASON = "2026-2027"
COMPETITIONS = ("epl", "laliga", "serie-a", "ligue-1")


def main():
    summaries = []
    for competition in COMPETITIONS:
        root = ROOT / competition / SEASON
        manual_path = root / "manual.json"
        if not manual_path.exists():
            raise SystemExit(f"Missing verified screenshot ledger: {manual_path}")
        manual = json.loads(manual_path.read_text("utf-8"))
        if manual.get("competition") != competition or manual.get("season") != SEASON:
            raise SystemExit(f"Manual ledger identity mismatch: {manual_path}")
        expected = {
            str(mid) for mid, row in (manual.get("matches") or {}).items()
            if row.get("status") == "manual_verified"
        }
        if not expected:
            raise SystemExit(f"No verified screenshot replacements in {manual_path}")

        output = build_from_directory(ROOT, competition, SEASON, 1)
        snapshot = json.loads(output.read_text("utf-8"))
        actual = set(snapshot.get("screenshot_replaced_match_ids") or [])
        if actual != expected:
            raise SystemExit(
                f"{competition}: screenshot replacements mismatch; "
                f"expected={sorted(expected)} actual={sorted(actual)}"
            )
        match_ids = [row["match_id"] for row in snapshot.get("match_sources", [])]
        if len(match_ids) != len(set(match_ids)):
            raise SystemExit(f"{competition}: duplicate match IDs in cumulative snapshot")
        screenshot_sources = {
            row["match_id"] for row in snapshot.get("match_sources", [])
            if row.get("source") == "screenshot"
        }
        if screenshot_sources != expected:
            raise SystemExit(f"{competition}: screenshot source attribution mismatch")
        if snapshot.get("goals_total") != sum(row["goals"] for row in snapshot.get("scorers", [])):
            raise SystemExit(f"{competition}: aggregate goal reconciliation failed")

        summaries.append({
            "competition": competition,
            "output": str(output),
            "matches": len(match_ids),
            "screenshot_replacements": len(actual),
            "screenshot_match_ids": sorted(actual),
            "scorers": len(snapshot.get("scorers", [])),
            "goals_total": snapshot.get("goals_total"),
        })

    print(json.dumps({"status": "validated", "round": 1, "competitions": summaries},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

# Trigger validation after the Round 1 build workflow was added.

# Rebuild after adding verified appearance counts to scorer snapshots.
