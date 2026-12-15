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

def squad_roster_players(squad_payload):
    """Return the complete roster. Total is used only to discover player IDs."""
    return [player for group in (squad_payload.get("groups") or [])
            for player in (group.get("players") or [])]


def career_competition_row(career_payload, aliases, season, team_id):
    """Find one exact season + competition + club row in the player's career."""
    wanted = {normalize(x) for x in aliases}
    for section in career_payload.get("career") or []:
        for row in section.get("seasons") or []:
            comp = (row.get("competition") or {}).get("name")
            team = row.get("team") or {}
            if (str(row.get("season") or "").strip() == season
                    and normalize(comp) in wanted
                    and str(team.get("id") or "") == str(team_id)):
                return row
    return None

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
    season = str(top_payload.get("season", "")).strip()
    if season != "2026/2027":
        raise RuntimeError(f"{competition}: expected season 2026/2027, got {season!r}")

    # The tournament chart discovers participating clubs and their crests.
    # Player numbers come from exact season/competition rows on player pages.
    teams = {}
    for row in scorer_rows:
        team = row.get("team") or {}
        team_id = team.get("id") if isinstance(team, dict) else None
        if not team_id:
            raise RuntimeError(f"{competition}: top-scorer chart row is missing team ID")
        teams[str(team_id)] = {
            "id": str(team_id), "name": team.get("name"),
            "logo": team.get("logo"), "link": team.get("link") or team.get("id"),
        }
    if len(teams) < 8:
        raise RuntimeError(f"{competition}: suspiciously few clubs in scorer chart: {len(teams)}")

    def fetch_team_squad(hint):
        response = requests.get(BASE + "/teams/squad",
            params={"team": hint["link"] or hint["id"]}, timeout=60)
        response.raise_for_status()
        return hint, response.json()

    with ThreadPoolExecutor(max_workers=6) as pool:
        squad_results = list(pool.map(fetch_team_squad, teams.values()))

    candidates = []
    for hint, squad in squad_results:
        if squad.get("error"):
            raise RuntimeError(f"{competition}: squad request failed for {hint.get('name')}: {squad['error']}")
        club = squad.get("name") or hint.get("name")
        logo = squad.get("logo") or hint.get("logo")
        if not club or not logo:
            raise RuntimeError(f"{competition}: missing club identity/crest for team {hint['id']}")
        for item in squad_roster_players(squad):
            player = item.get("player") or {}
            if not isinstance(player, dict):
                continue
            name, link, player_id = player.get("name"), player.get("link"), player.get("id")
            total_goals = item.get("goals")
            # Total goals only prunes players with zero goals across all events;
            # the combined number is never copied into the competition feed.
            if total_goals is None or total_goals <= 0:
                continue
            if not link or not player_id:
                raise RuntimeError(f"{competition}: scorer {name!r} at {club} has no Flashscore player URL")
            candidates.append({
                "id": str(player_id), "link": link, "name": name,
                "team": club, "team_id": hint["id"], "team_logo": logo,
            })

    unique = {(p["id"], p["team_id"]): p for p in candidates}
    def fetch_career(candidate):
        response = requests.get(BASE + "/players/career",
            params={"player": candidate["link"]}, timeout=60)
        response.raise_for_status()
        payload = response.json()
        if payload.get("error"):
            raise RuntimeError(f"player career failed for {candidate['name']}: {payload['error']}")
        return candidate, payload

    with ThreadPoolExecutor(max_workers=10) as pool:
        careers = list(pool.map(fetch_career, unique.values()))

    output = []
    for candidate, career in careers:
        row = career_competition_row(career, aliases, season, candidate["team_id"])
        if row is None:
            continue
        appearances, goals = row.get("matches_played"), row.get("goals")
        if not isinstance(appearances, int) or not isinstance(goals, int):
            raise RuntimeError(
                f"{competition}: missing exact competition appearances/goals for "
                f"{candidate['name']!r} at {candidate['team']}"
            )
        if goals <= 0:
            continue
        output.append({
            "player": candidate["name"], "player_id": candidate["id"],
            "team": candidate["team"], "team_id": candidate["team_id"],
            "team_logo": candidate["team_logo"],
            "appearances": appearances, "goals": goals,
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
        "source": "Flashscore player career rows by exact season and competition; team squad for club crests",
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
