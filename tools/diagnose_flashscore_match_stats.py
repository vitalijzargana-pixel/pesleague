#!/usr/bin/env python3
"""Read-only probe of Flashscore completed-match and per-player-statistics endpoints.

This diagnostic never updates the site's scorer feed or any match/result data.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
TOURNAMENTS = {
    "EPL": "https://www.flashscore.com/football/england/premier-league/",
    "La Liga": "https://www.flashscore.com/football/spain/laliga/",
    "Serie A": "https://www.flashscore.com/football/italy/serie-a/",
    "Ligue 1": "https://www.flashscore.com/football/france/ligue-1/",
    "UEFA Champions League": "https://www.flashscore.com/football/europe/champions-league/",
}

def get(path, **params):
    response = requests.get(BASE + path, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if payload.get("error"):
        raise RuntimeError(payload["error"])
    return payload

def main():
    scraper = Path("/tmp/flashscore-scraper")
    subprocess.run(["git", "clone", "--depth", "1",
                    "https://github.com/omkarcloud/flashscore-scraper.git",
                    str(scraper)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r",
                    str(scraper / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=scraper,
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "read-only diagnostic; no production/site JSON writes",
        "competitions": {},
    }
    try:
        for attempt in range(60):
            try:
                if requests.get(BASE + "/health", timeout=5).ok:
                    break
            except requests.RequestException:
                pass
            time.sleep(2)
        else:
            raise RuntimeError("Flashscore scraper did not become healthy")

        for name, tournament in TOURNAMENTS.items():
            entry = {"tournament": tournament}
            try:
                page = get("/tournaments/results", tournament=tournament, page=1)
                matches = page.get("matches") or []
                entry["results_page"] = {
                    "count": page.get("count"),
                    "current_page": page.get("current_page"),
                    "total_pages": page.get("total_pages"),
                    "match_count": len(matches),
                    "sample_match_fields": sorted(matches[0].keys()) if matches else [],
                }
                if not matches:
                    raise RuntimeError("No completed matches returned on results page 1")
                match = matches[0]
                match_id = match.get("id")
                if not match_id:
                    raise RuntimeError("Results row has no match id")
                details = get("/matches/details", match=match_id)
                stats = get("/matches/player-statistics", match=match_id)
                players = stats.get("players") or []
                labels = {}
                for player in players:
                    for stat in player.get("statistics") or []:
                        label = stat.get("name") or ""
                        labels.setdefault(label, set()).add(str(stat.get("numeric_value")))
                entry["sample"] = {
                    "match_id": match_id,
                    "result_row": match,
                    "details": {
                        "round": details.get("round"),
                        "date": details.get("date"),
                        "status": details.get("status"),
                        "competition": details.get("competition"),
                        "home": details.get("home"),
                        "away": details.get("away"),
                        "home_score": details.get("home_score"),
                        "away_score": details.get("away_score"),
                        "has_player_statistics": details.get("has_player_statistics"),
                        "available_tabs": details.get("available_tabs"),
                    },
                    "player_statistics": {
                        "player_count": len(players),
                        "categories": stats.get("categories"),
                        "players": players,
                        "stat_labels_and_sample_values": {
                            key: sorted(values)[:8] for key, values in sorted(labels.items())
                        },
                    },
                }
                entry["status"] = "ok"
                print(f"{name}: {len(matches)} results in first page; match {match_id}; "
                      f"round={details.get('round')}; players={len(players)}")
            except Exception as exc:
                entry["status"] = "error"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                print(f"{name}: ERROR {entry['error']}")
            result["competitions"][name] = entry
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    out = Path("flashscore-match-statistics-diagnostic.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    ok = sum(1 for item in result["competitions"].values() if item.get("status") == "ok")
    print(f"Diagnostic complete: {ok}/{len(TOURNAMENTS)} competitions passed; wrote {out}")
    if ok != len(TOURNAMENTS):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
