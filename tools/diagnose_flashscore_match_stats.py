#!/usr/bin/env python3
"""Controlled, read-only pagination and per-match Flashscore statistics probe.

Fetches every results page for five competitions, but only requests detailed
player statistics for at most one eligible match per page (10 samples max).
Never updates scorer feeds, match results, or website data.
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
MAX_PAGES_PER_TOURNAMENT = 10

def get(path, **params):
    response = requests.get(BASE + path, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if payload.get("error"):
        raise RuntimeError(payload["error"])
    return payload

def player_goal_sum(players):
    total = 0
    found = False
    for player in players:
        for stat in player.get("statistics") or []:
            if stat.get("name") == "Goals":
                value = stat.get("numeric_value")
                if value is not None:
                    total += int(float(value))
                    found = True
    return total if found else None

def probe_match(match, page_number):
    match_id = match.get("id")
    if not match_id:
        return {"status": "error", "error": "Results row has no match id"}
    details = get("/matches/details", match=match_id)
    if details.get("has_player_statistics") is False:
        return {
            "status": "no_player_statistics",
            "match_id": match_id,
            "round": details.get("round"),
            "home": details.get("home"),
            "away": details.get("away"),
            "score": [details.get("home_score"), details.get("away_score")],
        }
    stats = get("/matches/player-statistics", match=match_id)
    players = stats.get("players") or []
    labels = sorted({
        stat.get("name")
        for player in players
        for stat in (player.get("statistics") or [])
        if stat.get("name")
    })
    goal_sum = player_goal_sum(players)
    home_score, away_score = details.get("home_score"), details.get("away_score")
    score_sum = None
    try:
        score_sum = int(home_score) + int(away_score)
    except (TypeError, ValueError):
        pass
    return {
        "status": "ok",
        "page": page_number,
        "match_id": match_id,
        "round": details.get("round"),
        "date": details.get("date"),
        "home": details.get("home"),
        "away": details.get("away"),
        "score": [home_score, away_score],
        "has_player_statistics": details.get("has_player_statistics"),
        "player_count": len(players),
        "stat_labels": labels,
        "player_goals_sum": goal_sum,
        "score_goals_sum": score_sum,
        "goal_sum_matches_score": (goal_sum == score_sum) if goal_sum is not None and score_sum is not None else None,
        "players": players,
    }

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
        "mode": "read-only controlled pagination; max one player-statistics sample per page",
        "competitions": {},
    }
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

        for name, tournament in TOURNAMENTS.items():
            entry = {"tournament": tournament, "pages": {}, "samples": []}
            try:
                first = get("/tournaments/results", tournament=tournament, page=1)
                total_pages = int(first.get("total_pages") or 1)
                if total_pages > MAX_PAGES_PER_TOURNAMENT:
                    raise RuntimeError(f"Unexpected page count {total_pages}; safety cap is {MAX_PAGES_PER_TOURNAMENT}")
                for page_number in range(1, total_pages + 1):
                    page = first if page_number == 1 else get(
                        "/tournaments/results", tournament=tournament, page=page_number
                    )
                    matches = page.get("matches") or []
                    entry["pages"][str(page_number)] = {
                        "count": page.get("count"),
                        "current_page": page.get("current_page"),
                        "total_pages": page.get("total_pages"),
                        "match_count": len(matches),
                        "round_labels": sorted({
                            str(m.get("round") or m.get("round_name") or "")
                            for m in matches
                            if m.get("round") or m.get("round_name")
                        }),
                        "match_fields": sorted(matches[0].keys()) if matches else [],
                        "has_player_statistics_values": sorted({
                            str(m.get("has_player_statistics"))
                            for m in matches
                            if "has_player_statistics" in m
                        }),
                    }
                    if not matches:
                        continue
                    # One controlled sample per page. Prefer an explicit positive
                    # availability flag; otherwise inspect the first result only.
                    candidates = [
                        m for m in matches
                        if m.get("has_player_statistics") is True
                    ]
                    candidate = candidates[0] if candidates else matches[0]
                    sample = probe_match(candidate, page_number)
                    entry["samples"].append(sample)
                    print(f"{name} page {page_number}: {len(matches)} matches; "
                          f"sample={sample.get('match_id')} status={sample.get('status')} "
                          f"round={sample.get('round')}")
                entry["status"] = "ok"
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
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ok = sum(1 for item in result["competitions"].values() if item.get("status") == "ok")
    print(f"Diagnostic complete: {ok}/{len(TOURNAMENTS)} competitions passed; wrote {out}")
    if ok != len(TOURNAMENTS):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
