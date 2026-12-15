#!/usr/bin/env python3
"""Resolve screenshot match fixtures against Flashscore by exact home/away clubs.

This is a read-only resolver. PES screenshot scores are NOT compared with
Flashscore scores because they are simulated match results. No fuzzy player
matching is performed and no manual record is promoted automatically.
"""
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
TOURNAMENTS = {
    "epl": "https://www.flashscore.com/football/england/premier-league/",
    "laliga": "https://www.flashscore.com/football/spain/laliga/",
    "serie-a": "https://www.flashscore.com/football/italy/serie-a/",
    "ligue-1": "https://www.flashscore.com/football/france/ligue-1/",
}
ALIASES = {
    "Manchester City": ["Manchester City", "Man City"],
    "Bournemouth": ["Bournemouth", "AFC Bournemouth"],
    "Newcastle United": ["Newcastle", "Newcastle Utd", "Newcastle United"],
    "Liverpool": ["Liverpool"],
    "Real Madrid": ["Real Madrid"],
    "Real Sociedad": ["Real Sociedad"],
    "Barcelona": ["Barcelona"],
    "Athletic Club": ["Athletic Bilbao", "Ath Bilbao", "Athletic Club"],
    "Inter": ["Inter", "Inter Milan", "Internazionale"],
    "Monza": ["Monza"],
    "Torino": ["Torino"],
    "Milan": ["AC Milan", "Milan"],
    "Toulouse": ["Toulouse"],
    "Lyon": ["Lyon", "Olympique Lyonnais"],
    "Paris Saint-Germain": ["Paris Saint-Germain", "PSG", "Paris SG"],
    "Rennes": ["Rennes", "Stade Rennais"],
}

def norm(value):
    value = unicodedata.normalize("NFKD", str(value or ""))
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", value.casefold())

def team_matches(actual, canonical):
    accepted = {norm(x) for x in ALIASES[canonical]}
    return norm(actual) in accepted

def get(path, **params):
    response = requests.get(BASE + path, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("error"):
        raise RuntimeError(f"Bad response from {path}: {payload!r}")
    return payload

def main():
    evidence_path = Path("data/top-scorers/manual-evidence/2026-12-14-screenshot-batch-01.json")
    evidence = json.loads(evidence_path.read_text("utf-8"))
    scraper = Path("/tmp/flashscore-scraper")
    if not scraper.exists():
        subprocess.run(["git", "clone", "--depth", "1",
                        "https://github.com/omkarcloud/flashscore-scraper.git",
                        str(scraper)], check=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "-r",
                        str(scraper / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=scraper,
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    output = {"source": "Flashscore results fixture lookup",
              "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "method": "exact home/away club alias match; PES screenshot scores intentionally not compared",
              "records": []}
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

        results_cache = {}\n        stats_cache = {}
        for item in evidence["records"]:
            comp = item["competition"]
            if comp not in TOURNAMENTS:
                continue
            if comp not in results_cache:
                first = get("/tournaments/results", tournament=TOURNAMENTS[comp], page=1)
                pages = int(first.get("total_pages") or 1)
                if pages < 1 or pages > 10:
                    raise RuntimeError(f"{comp}: unsafe pagination count {pages}")
                all_rows = []
                for page_no in range(1, pages + 1):
                    page = first if page_no == 1 else get(
                        "/tournaments/results", tournament=TOURNAMENTS[comp], page=page_no)
                    all_rows.extend(page.get("matches") or [])
                results_cache[comp] = all_rows

            matches = []
            for row in results_cache[comp]:
                home = row.get("home") or {}
                away = row.get("away") or {}
                if (team_matches(home.get("name"), item["home"])
                        and team_matches(away.get("name"), item["away"])):
                    matches.append(row)

            record = {
                "competition": comp,
                "screenshot_fixture": f'{item["home"]} — {item["away"]}',
                "screenshot_score": item["score"],
                "status": "not_found" if not matches else "ambiguous" if len(matches) != 1 else "candidate",
                "candidates": [],
            }
            for row in matches:
                candidate = {
                    "match_id": row.get("id"),
                    "round": row.get("round") or row.get("round_name"),
                    "date": row.get("date"),
                    "flashscore_home": row.get("home"),
                    "flashscore_away": row.get("away"),
                    "flashscore_score": [row.get("home_score"), row.get("away_score")],
                    "flashscore_status": row.get("status") or row.get("status_name"),
                }
                if row.get("id"):
                    try:
                        details = get("/matches/details", match=row["id"])
                        candidate["details"] = {
                            "home": details.get("home"),
                            "away": details.get("away"),
                            "round": details.get("round"),
                            "date": details.get("date"),
                        }
                        stats = get("/matches/player-statistics", match=row["id"])
                        players = stats.get("players") or []
                        team_ids = {
                            item["home"]: (details.get("home") or {}).get("id"),
                            item["away"]: (details.get("away") or {}).get("id"),
                        }
                        identity_rows = []
                        for scorer in item.get("scorers", []):
                            expected_team_id = team_ids.get(scorer.get("team"))
                            found = []
                            for player_row in players:
                                player = player_row.get("player") or {}
                                team = player_row.get("team") or {}
                                if (norm(player.get("name")) == norm(scorer.get("player_name"))
                                        and team.get("id") == expected_team_id):
                                    found.append({"player_id": player.get("id"),
                                                  "player_name": player.get("name"),
                                                  "team_id": team.get("id"),
                                                  "team_name": team.get("name")})
                            # If a scorer did not feature in this exact real-world fixture,
                            # search other season match-stat rows for the same exact club ID.
                            if not found and expected_team_id:
                                for season_row in results_cache[comp]:
                                    season_home = season_row.get("home") or {}
                                    season_away = season_row.get("away") or {}
                                    if (str((season_home.get("id"))) != str(expected_team_id)
                                            and str((season_away.get("id"))) != str(expected_team_id)):
                                        continue
                                    season_mid = str(season_row.get("id") or "")
                                    if not season_mid:
                                        continue
                                    if season_mid not in stats_cache:
                                        try:
                                            stats_cache[season_mid] = get(
                                                "/matches/player-statistics", match=season_mid).get("players") or []
                                        except Exception:
                                            stats_cache[season_mid] = []
                                    for player_row in stats_cache[season_mid]:
                                        player = player_row.get("player") or {}
                                        team = player_row.get("team") or {}
                                        if (norm(player.get("name")) == norm(scorer.get("player_name"))
                                                and str(team.get("id")) == str(expected_team_id)):
                                            found.append({"player_id": player.get("id"),
                                                          "player_name": player.get("name"),
                                                          "team_id": team.get("id"),
                                                          "team_name": team.get("name")})
                                    if found:
                                        break
                            identity_rows.append({
                                "screenshot_player": scorer.get("player_name"),
                                "screenshot_team": scorer.get("team"),
                                "status": "exact_match" if len(found) == 1 else "ambiguous" if len(found) > 1 else "not_found_in_season_team_stats",
                                "matches": found,
                            })
                        candidate["player_identity_checks"] = identity_rows
                    except Exception as exc:
                        candidate["details_error"] = f"{type(exc).__name__}: {exc}"
                record["candidates"].append(candidate)
            output["records"].append(record)
            print(f'{comp}: {record["screenshot_fixture"]}: {record["status"]} ({len(matches)} candidates)')
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    Path("flashscore-screenshot-fixture-resolution.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print("Wrote flashscore-screenshot-fixture-resolution.json")

if __name__ == "__main__":
    main()
