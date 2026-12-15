#!/usr/bin/env python3
"""Build a validated 2026/2027 Flashscore scorer feed from team squad season stats.

The tournament scorer chart is used only to discover participating team IDs.
Goals, appearances, club names and crests are taken from each team's squad
statistics for the selected competition. Invalid/incomplete data is rejected
and the previous JSON file is left untouched.
"""
import json
import re
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SCRAPER_DIR = Path("/tmp/flashscore-scraper")
BASE = "http://127.0.0.1:8000"
TOURNAMENTS = {
    "EPL": ("Premier League", ["Premier League"], "https://www.flashscore.com/football/england/premier-league/"),
    "La Liga": ("LaLiga", ["LaLiga", "La Liga"], "https://www.flashscore.com/football/spain/laliga/"),
    "Serie A": ("Serie A", ["Serie A"], "https://www.flashscore.com/football/italy/serie-a/"),
    "Ligue 1": ("Ligue 1", ["Ligue 1"], "https://www.flashscore.com/football/france/ligue-1/"),
    "UEFA Champions League": ("UEFA Champions League", ["UEFA Champions League", "Champions League"], "https://www.flashscore.com/football/europe/champions-league/"),
}

def normalize(value):
    return re.sub(r"[^a-z0-9]+", "", str(value or "").casefold())

def is_english_display_name(value):
    if not isinstance(value, str) or not value.strip():
        return False
    for char in value.strip():
        if char.isalpha():
            if "LATIN" not in unicodedata.name(char, ""):
                return False
        elif char not in " .'-’":
            return False
    return True

def competition_squad_rows(squad_payload, aliases, team_hint):
    """Select only the exact competition table, never the squad's all-comps total."""
    entries = squad_payload.get("by_competition") or []
    wanted = {normalize(x) for x in aliases}
    match = next((entry for entry in entries
                  if normalize(entry.get("competition")) in wanted), None)
    if match is None:
        available = [x.get("competition") for x in entries]
        raise RuntimeError(f"{team_hint}: no exact competition squad table for {aliases}; available={available}")
    return [player for group in (match.get("groups") or [])
            for player in (group.get("players") or [])]

def validate_rows(competition, rows):
    if not rows:
        raise RuntimeError(f"{competition}: no scorer rows")
    if len(rows) < 5:
        raise RuntimeError(f"{competition}: suspiciously few scorer rows: {len(rows)}")
    goals = [row["goals"] for row in rows]
    distinct = set(goals)
    if len(distinct) < 2:
        raise RuntimeError(f"{competition}: all scorer goal totals are identical ({next(iter(distinct))}); refusing to publish")
    if not any(value > 0 for value in goals):
        raise RuntimeError(f"{competition}: no positive goal totals")
    for row in rows:
        if not is_english_display_name(row.get("player")):
            raise RuntimeError(f"{competition}: invalid player name {row.get('player')!r}")
        for key in ("appearances", "goals"):
            if not isinstance(row.get(key), int) or row[key] < 0:
                raise RuntimeError(f"{competition}: invalid {key} for {row.get('player')!r}")
        if not row.get("team") or not row.get("team_logo"):
            raise RuntimeError(f"{competition}: missing club name/logo for {row.get('player')!r}")
        if row["goals"] > 0 and row["appearances"] == 0:
            raise RuntimeError(f"{competition}: goals without appearances for {row.get('player')!r}")
    return True

def build_competition_rows(top_payload, aliases, competition):
    scorer_rows = top_payload.get("top_scorers")
    if not isinstance(scorer_rows, list) or not scorer_rows:
        raise RuntimeError(f"{competition}: top-scorer chart is empty")
    teams = {}
    for row in scorer_rows:
        team = row.get("team") or {}
        team_id = team.get("id") if isinstance(team, dict) else None
        if not team_id:
            raise RuntimeError(f"{competition}: top-scorer chart row is missing team ID")
        teams[str(team_id)] = {
            "id": str(team_id),
            "name": team.get("name"),
            "logo": team.get("logo"),
            "link": team.get("link") or team.get("id"),
        }
    if len(teams) < 8:
        raise RuntimeError(f"{competition}: suspiciously few clubs in scorer chart: {len(teams)}")

    def fetch_team_squad(hint):
        response = requests.get(BASE + "/teams/squad",
            params={"team": hint["link"] or hint["id"]}, timeout=60)
        response.raise_for_status()
        return hint, response.json()

    # Keep concurrency bounded: the source is a public scraper, not a bulk API.
    with ThreadPoolExecutor(max_workers=6) as pool:
        squad_results = list(pool.map(fetch_team_squad, teams.values()))

    output = []
    seen = set()
    for hint, squad in squad_results:
        team_id = hint["id"]
        if squad.get("error"):
            raise RuntimeError(f"{competition}: squad request failed for {hint.get('name')}: {squad['error']}")
        club = squad.get("name") or hint.get("name")
        logo = squad.get("logo") or hint.get("logo")
        if not club or not logo:
            raise RuntimeError(f"{competition}: missing club identity/crest for team {team_id}")
        players = competition_squad_rows(squad, aliases, club)
        for item in players:
            player = item.get("player") or {}
            name = player.get("name") if isinstance(player, dict) else player
            player_id = player.get("id") if isinstance(player, dict) else None
            appearances = item.get("matches_played")
            goals = item.get("goals")
            # Squad pages may include a coach row without a player ID or stats.
            if not player_id and appearances is None and goals is None:
                continue
            if not is_english_display_name(name):
                raise RuntimeError(f"{competition}: invalid squad player name {name!r} at {club}")
            if not isinstance(appearances, int) or not isinstance(goals, int):
                raise RuntimeError(f"{competition}: missing numeric appearances/goals for {name!r} at {club}")
            if goals <= 0:
                continue
            key = (str(player_id or normalize(name)), team_id)
            if key in seen:
                continue
            seen.add(key)
            output.append({
                "player": name.strip(),
                "player_id": player_id,
                "team": club,
                "team_id": team_id,
                "team_logo": logo,
                "appearances": appearances,
                "goals": goals,
            })
    output.sort(key=lambda item: (-item["goals"], item["player"].casefold(), item["team"].casefold()))
    validate_rows(competition, output)
    return output, len(teams)

def main():
    subprocess.run(["git", "clone", "--depth", "1",
        "https://github.com/omkarcloud/flashscore-scraper.git", str(SCRAPER_DIR)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r",
        str(SCRAPER_DIR / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=SCRAPER_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    competitions = {}
    try:
        for _ in range(45):
            try:
                if requests.get(BASE + "/health", timeout=5).ok:
                    break
            except requests.RequestException:
                time.sleep(2)
        else:
            raise RuntimeError("Local Flashscore scraper did not become healthy")

        for key, (expected_name, aliases, url) in TOURNAMENTS.items():
            response = requests.get(BASE + "/tournaments/top-scorers",
                params={"tournament": url}, timeout=60)
            response.raise_for_status()
            payload = response.json()
            if payload.get("error"):
                raise RuntimeError(f"{key}: {payload['error']}")
            season = str(payload.get("season", "")).strip()
            if season != "2026/2027":
                raise RuntimeError(f"{key}: expected season 2026/2027, got {season!r}")
            rows, team_count = build_competition_rows(payload, aliases, key)
            competitions[key] = {
                "competition": expected_name,
                "season": season,
                "team_count": team_count,
                "scorer_count": len(rows),
                "scorers": rows,
            }
            print(f"{key}: {len(rows)} verified scorers across {team_count} clubs")

    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    output = {
        "schema_version": 2,
        "validated": True,
        "season": "2026/2027",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "source": "Flashscore team squad season statistics",
        "competitions": competitions,
    }
    path = ROOT / "data" / "top-scorers-2026-27.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    # Atomic replacement: an interrupted/failed run never truncates the previous file.
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)
    print(f"Wrote validated feed with {sum(x['scorer_count'] for x in competitions.values())} scorer rows")

if __name__ == "__main__":
    main()
