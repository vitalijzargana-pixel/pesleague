#!/usr/bin/env python3
"""Build a conservative NB-Bet JSON feed for the PESLEAGUE browser client.

Input is the isolated simulator report. Only accepted, round-mapped, finished
non-owner national-league results are emitted. This script never edits site data.
"""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

EXPECTED_SOURCE_MODE = "READ_ONLY_ROUND_MAP_PREVIEW"
EXPECTED_REPORT_MODE = "ISOLATED_TEST_IMPORT_SIMULATION"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="nbbet-test-import-report.json")
    parser.add_argument("--output", default="data/nbbet-results-2026-27.json")
    args = parser.parse_args()

    report = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if report.get("mode") != EXPECTED_REPORT_MODE:
        raise SystemExit("Unexpected simulator report mode")
    if report.get("source_mode") != EXPECTED_SOURCE_MODE:
        raise SystemExit("Unexpected source preview mode")
    safety = report.get("safety", {})
    if safety.get("writes_to_live_site") is not False or safety.get("import_enabled") is not False:
        raise SystemExit("Simulator report does not satisfy read-only safety contract")

    matches = report.get("test_backup_shape", {}).get("matches")
    if not isinstance(matches, list):
        raise SystemExit("Simulator matches array missing")
    seen_ids, seen_keys = set(), set()
    feed_matches = []
    for row in matches:
        if row.get("source") != "NB-Bet":
            raise SystemExit("Refusing non-NB-Bet provenance")
        event_id = str(row.get("sourceEventId") or "")
        if not event_id or event_id in seen_ids:
            raise SystemExit("Missing or duplicate NB-Bet event ID")
        seen_ids.add(event_id)
        league, rnd, home, away = row.get("league"), row.get("round"), row.get("home"), row.get("away")
        key = (league, rnd, home, away)
        if key in seen_keys:
            raise SystemExit("Duplicate league/round/match identity")
        seen_keys.add(key)
        hg, ag = row.get("homeGoals"), row.get("awayGoals")
        if not isinstance(rnd, int) or rnd < 1 or not isinstance(hg, int) or not isinstance(ag, int) or min(hg, ag) < 0:
            raise SystemExit("Invalid round or score")
        if not all(isinstance(x, str) and x for x in (league, home, away)) or home == away:
            raise SystemExit("Invalid league or team names")
        feed_matches.append({
            "id": "NB-" + event_id,
            "league": league,
            "round": rnd,
            "home": home,
            "away": away,
            "homeGoals": hg,
            "awayGoals": ag,
            "source": "NB-Bet",
            "sourceEventId": event_id,
        })

    output = {
        "schema": "pesleague-nbbet-feed-v1",
        "season": "2026/2027",
        "source": "NB-Bet",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "AUTOMATED_FEED_PENDING_BROWSER_MERGE",
        "safety": {
            "only_finished_status_3": True,
            "round_mapping_required": True,
            "owner_matches_excluded": True,
            "marseille_matches_excluded": True,
            "ucl_excluded_until_custom_schedule_mapping": True,
            "manual_site_records_must_never_be_overwritten": True,
        },
        "count": len(feed_matches),
        "matches": feed_matches,
    }
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"feed": str(target), "matches": len(feed_matches), "source": "NB-Bet"}, ensure_ascii=False))

if __name__ == "__main__":
    main()
