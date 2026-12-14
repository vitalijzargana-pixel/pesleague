#!/usr/bin/env python3
"""Fetch 2026/2027 Flashscore top scorers and publish a small English JSON feed."""
import json
import subprocess
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SCRAPER_DIR = Path("/tmp/flashscore-scraper")
BASE = "http://127.0.0.1:8000"
TOURNAMENTS = {
    "EPL": ("Premier League", "https://www.flashscore.com/football/england/premier-league/"),
    "La Liga": ("LaLiga", "https://www.flashscore.com/football/spain/laliga/"),
    "Serie A": ("Serie A", "https://www.flashscore.com/football/italy/serie-a/"),
    "Ligue 1": ("Ligue 1", "https://www.flashscore.com/football/france/ligue-1/"),
    "UEFA Champions League": ("UEFA Champions League", "https://www.flashscore.com/football/europe/champions-league/"),
}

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

        for output_key, (expected_name, url) in TOURNAMENTS.items():
            response = requests.get(BASE + "/tournaments/top-scorers",
                params={"tournament": url}, timeout=60)
            response.raise_for_status()
            payload = response.json()
            if payload.get("error"):
                raise RuntimeError(f"{output_key}: {payload['error']}")
            season = str(payload.get("season", "")).strip()
            if season != "2026/2027":
                raise RuntimeError(f"{output_key}: expected season 2026/2027, got {season!r}")
            rows = payload.get("top_scorers")
            if not isinstance(rows, list) or not rows:
                raise RuntimeError(f"{output_key}: scorer list is empty or malformed")
            scorers = []
            for row in rows:
                player = row.get("player")
                name = player.get("name") if isinstance(player, dict) else player
                goals = row.get("goals")
                if not is_english_display_name(name):
                    raise RuntimeError(f"{output_key}: non-English or missing player name: {name!r}")
                if not isinstance(goals, int) or goals < 0:
                    raise RuntimeError(f"{output_key}: invalid goal total for {name!r}: {goals!r}")
                scorers.append({"player": name.strip(), "goals": goals})
            scorers.sort(key=lambda item: (-item["goals"], item["player"].casefold()))
            competitions[output_key] = {
                "competition": expected_name,
                "season": season,
                "scorers": scorers,
            }
            print(f"{output_key}: {len(scorers)} scorers, season {season}, English names verified")

    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    output = {
        "season": "2026/2027",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "source": "Flashscore (via local open-source scraper)",
        "competitions": competitions,
    }
    path = ROOT / "data" / "top-scorers-2026-27.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path} with {sum(len(x['scorers']) for x in competitions.values())} scorer rows")

if __name__ == "__main__":
    main()
