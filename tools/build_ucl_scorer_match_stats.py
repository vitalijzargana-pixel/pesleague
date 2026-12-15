#!/usr/bin/env python3
"""Build match-level UCL scorer records for the custom PESLEAGUE five-round calendar.

This module is CI-tested; live collection is performed only by the test-branch workflow.

The script is deliberately fail-closed: only completed Flashscore UEFA Champions
League league-phase fixtures that exactly match one of the supplied custom
calendar pairings are considered. It does not use season scorer totals.
"""
from __future__ import annotations
import ast
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any
import requests

API = os.environ.get("FLASHSCORE_API", "http://127.0.0.1:8000/flashscore")
TOURNAMENT = "https://www.flashscore.com/football/europe/champions-league/"
SEASON = "2026/2027"
ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
OUTPUT = ROOT / "data" / "ucl-scorer-match-stats-2026-27.json"

# Canonical labels are the exact Russian team names used by UCL_FIXTURES.
TEAM_ALIASES = {
    "real madrid": "Реал", "real": "Реал",
    "paris saint germain": "ПСЖ", "paris saint-germain": "ПСЖ", "psg": "ПСЖ",
    "liverpool": "Ливерпуль", "barcelona": "Барселона",
    "manchester city": "Манчестер Сити", "inter": "Интер", "internazionale": "Интер",
    "roma": "Рома", "lille": "Лилль", "arsenal": "Арсенал",
    "aston villa": "Астон Вилла", "manchester united": "Манчестер Юнайтед",
    "real betis": "Бетис", "betis": "Бетис", "villarreal": "Вильярреал",
    "atletico madrid": "Атлетико Мадрид", "atlético madrid": "Атлетико Мадрид",
    "como": "Комо", "napoli": "Наполи", "borussia dortmund": "Боруссия Дортмунд",
    "dortmund": "Боруссия Дортмунд", "lens": "Ланс", "porto": "Порту",
    "sporting cp": "Спортинг", "sporting": "Спортинг",
    "galatasaray": "Галатасарай", "fenerbahce": "Фенербахче",
    "fenerbahçe": "Фенербахче", "feyenoord": "Фейеноорд",
    "psv": "ПСВ Эйндховен", "psv eindhoven": "ПСВ Эйндховен",
    "club brugge": "Брюгге", "brugge": "Брюгге",
    "marseille": "Марсель",
}
CONTROLLED = {"Барселона", "Манчестер Сити", "Интер", "Рома", "Реал", "Ливерпуль", "ПСЖ"}

def norm(value: Any) -> str:
    value = unicodedata.normalize("NFKD", str(value or "")).casefold()
    return re.sub(r"[^a-z0-9а-яё]+", "", value)

def canonical_team(value: Any) -> str | None:
    raw = str(value or "").strip()
    return TEAM_ALIASES.get(raw.casefold()) or TEAM_ALIASES.get(norm(raw)) or raw if raw else None

def label(value: Any) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(value or "")).strip()).casefold()

def fixture_key(round_no: int, home: str, away: str) -> tuple[int, str, str]:
    return round_no, *sorted((label(home), label(away)))

def extract_round(value: Any) -> int | None:
    match = re.search(r"(?:round|matchday|match day)\s*(\d+)", str(value or ""), re.I)
    return int(match.group(1)) if match else None

def fetch_all_results(session: requests.Session) -> tuple[dict, list[dict]]:
    first = session.get(API + "/tournaments/results",
                        params={"tournament": TOURNAMENT, "page": 1}, timeout=60)
    first.raise_for_status()
    payload = first.json()
    if payload.get("error"):
        raise RuntimeError("Flashscore results request failed: " + str(payload["error"]))
    if str(payload.get("season") or "") != SEASON:
        raise RuntimeError(f"Wrong Flashscore season: {payload.get('season')!r}")
    matches = list(payload.get("matches") or [])
    pages = int((payload.get("pagination") or {}).get("total_pages") or 1)
    for page in range(2, pages + 1):
        response = session.get(API + "/tournaments/results",
                               params={"tournament": TOURNAMENT, "page": page}, timeout=60)
        response.raise_for_status()
        part = response.json()
        if part.get("error") or str(part.get("season") or "") != SEASON:
            raise RuntimeError(f"Invalid Flashscore results page {page}")
        matches.extend(part.get("matches") or [])
    return payload, matches

def read_custom_fixtures() -> list[list[list[str]]]:
    html = INDEX.read_text(encoding="utf-8")
    marker = "const UCL_FIXTURES="
    start = html.index(marker) + len(marker)
    end = html.index("];", start) + 1
    fixtures = ast.literal_eval(html[start:end])
    if len(fixtures) != 5 or any(len(round_rows) != 13 for round_rows in fixtures):
        raise RuntimeError("Expected exactly 5 rounds × 13 custom fixtures")
    return fixtures

def match_details(session: requests.Session, match_id: str) -> dict:
    response = session.get(API + "/matches/details", params={"match": match_id}, timeout=60)
    response.raise_for_status()
    data = response.json()
    if data.get("error"):
        raise RuntimeError(str(data["error"]))
    return data

def player_statistics(session: requests.Session, match_id: str) -> dict:
    response = session.get(API + "/matches/player-statistics",
                           params={"match": match_id}, timeout=60)
    response.raise_for_status()
    data = response.json()
    if data.get("error"):
        raise RuntimeError(str(data["error"]))
    return data

def parse_player_rows(payload: dict, home: str, away: str, score_home: int, score_away: int) -> list[dict]:
    rows = []
    goals_sum = {home: 0, away: 0}
    for player in payload.get("players") or []:
        name = (player.get("player") or {}).get("name")
        team_name = canonical_team((player.get("team") or {}).get("name"))
        if not name or team_name not in (home, away):
            continue
        stats = {norm(item.get("name")): item.get("numeric_value")
                 for item in (player.get("statistics") or [])}
        # Minutes and goals must be explicitly available; never guess appearances.
        minutes = stats.get("minutesplayed")
        goals = stats.get("goals")
        if minutes is None or goals is None:
            raise RuntimeError(f"Missing minutes/goals stat for {name} ({team_name})")
        minutes, goals = int(minutes), int(goals)
        if minutes < 0 or goals < 0:
            raise RuntimeError(f"Negative player stat for {name}")
        if minutes == 0:
            continue
        rows.append({
            "playerId": (player.get("player") or {}).get("id"),
            "player": name,
            "team": team_name,
            "teamId": "team|ucl|" + label(team_name),
            "appearances": 1,
            "goals": goals,
            "ownGoals": 0,
        })
        goals_sum[team_name] += goals
    # Own-goal matches are excluded until their attribution can be independently
    # reconciled; do not publish an internally inconsistent scorer sheet.
    if goals_sum[home] != score_home or goals_sum[away] != score_away:
        raise RuntimeError(
            f"Player-goal totals do not reconcile with final score "
            f"({home} {goals_sum[home]}:{goals_sum[away]} {away}; "
            f"official {score_home}:{score_away}); likely own-goal or incomplete data"
        )
    return rows

def build_feed(session: requests.Session) -> dict:
    fixtures = read_custom_fixtures()
    allowed = {}
    for round_no, round_rows in enumerate(fixtures, 1):
        for home, away in round_rows:
            h, a = canonical_team(home), canonical_team(away)
            allowed[fixture_key(round_no, h, a)] = (h, a)
    tournament, results = fetch_all_results(session)
    candidates: dict[tuple[int, str, str], list[dict]] = defaultdict(list)
    for match in results:
        if match.get("status") != "finished":
            continue
        home = canonical_team((match.get("home") or {}).get("name"))
        away = canonical_team((match.get("away") or {}).get("name"))
        if not home or not away:
            continue
        round_no = extract_round(match.get("round"))
        if not round_no or not 1 <= round_no <= 5:
            continue
        key = fixture_key(round_no, home, away)
        if key in allowed:
            candidates[key].append(match)

    output = []
    skipped = []
    for key, (expected_home, expected_away) in allowed.items():
        found = candidates.get(key, [])
        if len(found) != 1:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "no exact Flashscore fixture" if not found else "ambiguous duplicate fixtures"})
            continue
        fixture = found[0]
        match_id = fixture.get("id")
        if not match_id:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "missing Flashscore match id"})
            continue
        details = match_details(session, match_id)
        comp = norm((details.get("competition") or {}).get("name"))
        if comp not in {"uefachampionsleague", "championsleague"}:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "wrong competition"})
            continue
        detail_round = extract_round(details.get("round"))
        if detail_round != key[0]:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "round mismatch"})
            continue
        actual_home = canonical_team((details.get("home") or {}).get("name"))
        actual_away = canonical_team((details.get("away") or {}).get("name"))
        if fixture_key(key[0], actual_home, actual_away) != key:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "detail teams mismatch"})
            continue
        score_home, score_away = details.get("home_score"), details.get("away_score")
        if not isinstance(score_home, int) or not isinstance(score_away, int):
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "missing final score"})
            continue
        if expected_home in CONTROLLED or expected_away in CONTROLLED:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "controlled-team fixture requires screenshot source"})
            continue
        stats = player_statistics(session, match_id)
        if not stats.get("players"):
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "no player statistics"})
            continue
        try:
            players = parse_player_rows(stats, actual_home, actual_away, score_home, score_away)
        except RuntimeError as exc:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": str(exc)})
            continue
        if not players:
            skipped.append({"round": key[0], "home": expected_home, "away": expected_away,
                            "reason": "no eligible player rows"})
            continue
        output.append({
            "round": key[0], "home": actual_home, "away": actual_away,
            "homeGoals": score_home, "awayGoals": score_away,
            "scorerV2": {
                "schemaVersion": 2,
                "fixtureId": "|".join([SEASON, "ucl", str(key[0]), *sorted([label(actual_home), label(actual_away)])]),
                "source": "flashscore-verified",
                "verificationStatus": "verified",
                "coverage": "full-match",
                "flashscoreMatchId": str(match_id),
                "players": players,
            },
        })
    return {
        "schema_version": 1, "season": SEASON,
        "competition": "UEFA Champions League",
        "custom_team_count": 26, "custom_fixture_count": 65,
        "source": "Flashscore exact-match player statistics; custom calendar intersection",
        "generated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "matches": output, "skipped": skipped,
        "summary": {"verified_flashscore_matches": len(output), "skipped_fixtures": len(skipped),\n                    "flashscore_results_pages": int((tournament.get("pagination") or {}).get("total_pages") or 1),\n                    "flashscore_results_total": (tournament.get("pagination") or {}).get("total_count")},
    }

def start_flashscore_api() -> subprocess.Popen:
    scraper_dir = Path("/tmp/pesleague-flashscore-scraper")
    subprocess.run(["git", "clone", "--depth", "1",
                    "https://github.com/omkarcloud/flashscore-scraper.git",
                    str(scraper_dir)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r",
                    str(scraper_dir / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=scraper_dir,
                              stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    for _ in range(45):
        try:
            response = requests.get(API + "/health", timeout=5)
            if response.ok:
                return server
        except requests.RequestException:
            pass
        time.sleep(2)
    server.terminate()
    raise RuntimeError("Flashscore scraper API did not become healthy")

def main() -> None:
    server = start_flashscore_api()
    try:
        session = requests.Session()
        feed = build_feed(session)
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUTPUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUTPUT)
    print(json.dumps(feed["summary"], ensure_ascii=False))

if __name__ == "__main__":
    main()
