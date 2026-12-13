#!/usr/bin/env python3
"""Synthetic safety regression tests for the read-only NB-Bet import simulator."""
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIMULATOR = ROOT / "nbbet_test_import.py"

def row(event_id, round_no, home, away, hg=1, ag=0):
    return {
        "candidate_after_round_mapping": True, "event_id": event_id,
        "import_eligible": False, "round_mapping_valid": True, "round": round_no,
        "source_list": "results", "source_status": "finished_verified",
        "home_goals": hg, "away_goals": ag, "home": home, "away": away,
    }

def main():
    records = [
        row("valid-1", 1, "Arsenal", "Chelsea", 2, 0),
        row("duplicate-id", 1, "Everton", "Fulham"),
        row("duplicate-id", 2, "Everton", "Fulham"),
        row("owner-match", 3, "Arsenal", "Liverpool"),
        row("negative-score", 4, "Everton", "Fulham", -1, 0),
        row("duplicate-match", 1, "Arsenal", "Chelsea"),
        row("round-slot-a", 2, "Everton", "Fulham"),
        row("round-slot-b", 2, "Everton", "West Ham"),
    ]
    # West Ham is not in this season's EPL team set; use Newcastle for a valid
    # second fixture that still attempts to place Everton twice in one round.
    records[-1] = row("round-slot-b", 2, "Everton", "Newcastle United")
    source = {"mode": "READ_ONLY_ROUND_MAP_PREVIEW",
              "competitions": [{"competition": "EPL", "mapped": records}]}
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "input.json"
        out = Path(tmp) / "report.json"
        src.write_text(json.dumps(source), encoding="utf-8")
        run = subprocess.run(
            [sys.executable, str(SIMULATOR), "--input", str(src), "--output", str(out)],
            capture_output=True, text=True,
        )
        report = json.loads(out.read_text(encoding="utf-8"))
    reasons = Counter(x["reason"] for x in report["rejections"])
    expected = {
        "duplicate_event_id": 1,
        "owner_manual_protection": 1,
        "invalid_score": 1,
        "duplicate_match": 1,
        "team_twice_in_round": 1,
    }
    if run.returncode != 2 or report["summary"]["accepted_for_isolated_simulation"] != 3 or dict(reasons) != expected or any(x.get("source") != "NB-Bet" for x in report["test_backup_shape"]["matches"]):
        print(run.stdout)
        print(run.stderr)
        raise SystemExit(f"Regression failed: accepted={report['summary']['accepted_for_isolated_simulation']}, rejected={dict(reasons)}")
    print(json.dumps({"regression": "PASS", "accepted": 3, "rejections": dict(reasons)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
