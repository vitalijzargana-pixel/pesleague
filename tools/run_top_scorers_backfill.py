#!/usr/bin/env python3
"""Run one bounded, resumable Flashscore scorer backfill batch for all competitions."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import requests
from top_scorers_snapshot_collector import Collector, TOURNAMENTS, fixture_key

BASE = "http://127.0.0.1:8000"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("data/top-scorers"))
    parser.add_argument("--season", default="2026-2027")
    parser.add_argument("--max-new-matches", type=int, default=25,
                        help="Maximum newly processed matches per competition in this run")
    args = parser.parse_args()
    if not 1 <= args.max_new_matches <= 100:
        raise SystemExit("--max-new-matches must be between 1 and 100")

    scraper = Path("/tmp/flashscore-scraper")
    if not scraper.exists():
        subprocess.run(["git", "clone", "--depth", "1",
                        "https://github.com/omkarcloud/flashscore-scraper.git",
                        str(scraper)], check=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "-r",
                        str(scraper / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=scraper,
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    try:
        for _ in range(60):
            try:
                if requests.get(BASE + "/health", timeout=5).ok:
                    break
            except requests.RequestException:
                pass
            time.sleep(2)
        else:
            raise RuntimeError("Flashscore scraper did not become healthy")

        summaries = []
        ucl_scope_path = args.data_root / "ucl" / args.season / "allowed-fixtures.json"
        ucl_scope = json.loads(ucl_scope_path.read_text("utf-8"))
        if ucl_scope.get("season") != args.season or not isinstance(ucl_scope.get("fixtures"), list):
            raise RuntimeError("UCL fixture allowlist is missing, malformed, or for another season")
        ucl_pairs = {fixture_key(pair[0], pair[1]) for pair in ucl_scope["fixtures"]
                     if isinstance(pair, list) and len(pair) == 2}
        if len(ucl_pairs) != len(ucl_scope["fixtures"]) or len(ucl_pairs) != 32:
            raise RuntimeError(f"Expected 32 unique neutral UCL fixtures, got {len(ucl_pairs)}")

        for competition, tournament in TOURNAMENTS.items():
            collector = Collector(BASE, args.data_root, args.season,
                                  max_new_matches=args.max_new_matches,
                                  allowed_team_pairs=ucl_pairs if competition == "ucl" else None)
            summary = collector.collect_competition(competition, tournament)
            summaries.append(summary)
            print(json.dumps(summary, ensure_ascii=False))
        # Fixture coverage diagnostics are informational: they never expand the allowlist.
        ucl_summary = next(x for x in summaries if x["competition"] == "ucl")
        observed_pairs = {fixture_key(x["home"], x["away"]) for x in ucl_summary["eligible_fixture_pairs"]}
        unmatched_allowed_pairs = sorted([list(pair) for pair in (ucl_pairs - observed_pairs)])
        report = {
            "mode": "resumable_incremental_backfill",
            "season": args.season,
            "max_new_matches_per_competition": args.max_new_matches,
            "competitions": summaries,
            "ucl_scope": {
                "fixture_allowlist": str(ucl_scope_path),
                "allowed_neutral_fixture_pairs": len(ucl_pairs),
                "controlled_teams_excluded": ucl_scope.get("teams_excluded", []),
                "only_completed_flashscore_fixtures_collected": True,
                "eligible_unique_fixture_pairs": len(observed_pairs),
                "unmatched_allowed_fixture_pairs": unmatched_allowed_pairs,
                "duplicate_result_rows": ucl_summary["duplicate_result_rows"],
                "duplicate_result_ids": ucl_summary["duplicate_result_ids"],
                "eligible_flashscore_fixture_pairs": ucl_summary["eligible_fixture_pairs"]
            },
            "processed_total": sum(x.get("processed", 0) for x in summaries),
            "remaining_candidates_total": sum(x.get("remaining_candidates", 0) for x in summaries),
            "quarantined_total": sum(x.get("quarantined", 0) for x in summaries),
        }
        Path("top-scorers-backfill-batch-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if report["quarantined_total"]:
            raise SystemExit("Batch contains quarantined matches; inspect report before continuing")
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

if __name__ == "__main__":
    main()
