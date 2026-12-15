#!/usr/bin/env python3
"""Run one bounded, resumable Flashscore scorer backfill batch for all competitions."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import requests
from top_scorers_snapshot_collector import Collector, TOURNAMENTS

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

        collector = Collector(BASE, args.data_root, args.season,
                              max_new_matches=args.max_new_matches)
        summaries = []
        for competition, tournament in TOURNAMENTS.items():
            # UCL awaits the reviewed PESLEAGUE-specific 26-club / five-round mapping.
            if competition == "ucl":
                continue
            summary = collector.collect_competition(competition, tournament)
            summaries.append(summary)
            print(json.dumps(summary, ensure_ascii=False))
        report = {
            "mode": "resumable_incremental_backfill",
            "season": args.season,
            "max_new_matches_per_competition": args.max_new_matches,
            "competitions": summaries,
            "excluded_competitions": {"ucl": "awaiting reviewed 26-club / five-round PESLEAGUE fixture mapping"},
            "processed_total": sum(x.get("processed", 0) for x in summaries),
            "remaining_candidates_total": sum(x.get("remaining_candidates", 0) for x in summaries),
            "quarantined_total": sum(x.get("quarantined", 0) for x in summaries),
        }
        Path("top-scorers-backfill-batch-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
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
