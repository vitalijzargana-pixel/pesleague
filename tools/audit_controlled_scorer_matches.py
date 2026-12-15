#!/usr/bin/env python3
"""Read-only audit of Flashscore player-goal stats for owner-controlled league fixtures.

This is deliberately diagnostic: it never changes the published scorer feed.
It downloads season results, selects fixtures involving PESLEAGUE owner teams,
then inspects the per-match player-statistics response to discover whether
player goal totals are exposed reliably enough for exact aggregate subtraction.
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000"
ROOT = Path(__file__).resolve().parents[1]
SCRAPER_DIR = Path("/tmp/flashscore-scraper")
TOURNAMENTS = {
    "EPL": {
        "url": "https://www.flashscore.com/football/england/premier-league/",
        "aliases": ["Premier League"],
        "controlled": ["Liverpool", "Manchester City"],
    },
    "La Liga": {
        "url": "https://www.flashscore.com/football/spain/laliga/",
        "aliases": ["LaLiga", "La Liga"],
        "controlled": ["Real Madrid", "Barcelona"],
    },
    "Serie A": {
        "url": "https://www.flashscore.com/football/italy/serie-a/",
        "aliases": ["Serie A"],
        "controlled": ["Milan", "Inter"],
    },
    "Ligue 1": {
        "url": "https://www.flashscore.com/football/france/ligue-1/",
        "aliases": ["Ligue 1"],
        "controlled": ["Paris Saint-Germain", "PSG", "Lyon"],
    },
}
GOAL_LABELS = {"goal", "goals", "scored goals", "goals scored"}
MINUTE_LABELS = {"minutes played", "playing time", "minutes"}

def norm(value):
    return " ".join(str(value or "").casefold().replace(".", " ").split())

def get_json(path, **params):
    response = requests.get(BASE + path, params=params, timeout=90)
    response.raise_for_status()
    payload = response.json()
    if payload.get("error"):
        raise RuntimeError(f"{path}: {payload['error']}")
    return payload

def tournament_results(url):
    first = get_json("/tournaments/results", tournament=url, page=1)
    matches = list(first.get("matches") or [])
    pagination = first.get("pagination") or {}
    pages = pagination.get("total_pages") or pagination.get("totalPages") or 1
    for page in range(2, int(pages) + 1):
        payload = get_json("/tournaments/results", tournament=url, page=page)
        matches.extend(payload.get("matches") or [])
    return matches

def match_sides(match):
    home = match.get("home") or {}
    away = match.get("away") or {}
    return (home.get("name") if isinstance(home, dict) else home,
            away.get("name") if isinstance(away, dict) else away)

def player_goal_values(payload):
    players = payload.get("players") or []
    extracted, labels = [], set()
    for player in players:
        stats = player.get("statistics") or []
        for stat in stats:
            label = norm(stat.get("name"))
            if label:
                labels.add(label)
            if label in GOAL_LABELS or label == "own goals":
                raw = stat.get("numeric_value")
                if raw is None:
                    raw = stat.get("value")
                try:
                    goals = int(float(str(raw).replace(",", ".")))
                except (TypeError, ValueError):
                    continue
                p = player.get("player") or {}
                team = player.get("team") or {}
                extracted.append({
                    "player_id": p.get("id"), "player": p.get("name"),
                    "team_id": team.get("id"), "team": team.get("name"),
                    "side": player.get("side"), "stat": label, "goals": goals,
                })
    return extracted, sorted(labels)

def inspect_fixture(league, match):
    match_id = match.get("id")
    if not match_id:
        return {"league": league, "status": "missing_match_id"}
    payload = get_json("/matches/player-statistics", match=match_id)
    goals, labels = player_goal_values(payload)
    home, away = match_sides(match)
    home_goals = int(match.get("home_score") or 0)
    away_goals = int(match.get("away_score") or 0)
    home_player_goals = sum(x["goals"] for x in goals if x.get("side") == "home" and x.get("stat") == "goals")
    away_player_goals = sum(x["goals"] for x in goals if x.get("side") == "away" and x.get("stat") == "goals")
    home_own_goals = sum(x["goals"] for x in goals if x.get("side") == "home" and x.get("stat") == "own goals")
    away_own_goals = sum(x["goals"] for x in goals if x.get("side") == "away" and x.get("stat") == "own goals")
    own_goals = home_own_goals + away_own_goals
    # An own goal is credited to the opposing team's score, not to the player.
    home_score_from_player_events = home_player_goals + away_own_goals
    away_score_from_player_events = away_player_goals + home_own_goals
    score_match = (home_score_from_player_events == home_goals and away_score_from_player_events == away_goals)
    zero_zero_without_goal_rows = home_goals == 0 and away_goals == 0 and home_player_goals == 0 and away_player_goals == 0
    return {
        "league": league, "match_id": match_id, "date": match.get("date"),
        "home": home, "away": away,
        "home_score": home_goals, "away_score": away_goals,
        "player_count": payload.get("player_count"),
        "available_tabs": payload.get("available_tabs"),
        "home_player_goals": home_player_goals, "away_player_goals": away_player_goals,
        "home_own_goals": home_own_goals, "away_own_goals": away_own_goals,
        "home_score_from_player_events": home_score_from_player_events,
        "away_score_from_player_events": away_score_from_player_events,
        "own_goals_stat_total": own_goals, "score_reconciles_to_player_goals": score_match,
        "zero_zero_fixture": zero_zero_without_goal_rows,
        "goal_stat_rows": goals, "stat_labels": labels,
        "status": "score_reconciled" if score_match else "score_mismatch",
    }

def main():
    subprocess.run(["git", "clone", "--depth", "1",
        "https://github.com/omkarcloud/flashscore-scraper.git", str(SCRAPER_DIR)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r",
        str(SCRAPER_DIR / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=SCRAPER_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    audits, errors = {}, []
    try:
        for _ in range(60):
            try:
                if requests.get(BASE + "/health", timeout=5).ok:
                    break
            except requests.RequestException:
                time.sleep(2)
        else:
            raise RuntimeError("Flashscore scraper did not become healthy")

        selected = []
        for league, config in TOURNAMENTS.items():
            results = tournament_results(config["url"])
            aliases = {norm(x) for x in config["aliases"]}
            candidates = []
            for match in results:
                comp = match.get("competition") or {}
                comp_name = comp.get("name") if isinstance(comp, dict) else comp
                if comp_name and norm(comp_name) not in aliases:
                    continue
                home, away = match_sides(match)
                controlled = {norm(x) for x in config["controlled"]}
                if norm(home) in controlled or norm(away) in controlled:
                    candidates.append(match)
            selected.extend((league, m) for m in candidates)
            audits[league] = {"results_count": len(results), "controlled_fixture_count": len(candidates)}

        rows = []
        with ThreadPoolExecutor(max_workers=5) as pool:
            futures = {pool.submit(inspect_fixture, league, match): (league, match)
                       for league, match in selected}
            for future in as_completed(futures):
                league, match = futures[future]
                try:
                    rows.append(future.result())
                except Exception as exc:
                    home, away = match_sides(match)
                    errors.append({"league": league, "match_id": match.get("id"),
                                   "home": home, "away": away, "error": str(exc)})
        rows.sort(key=lambda r: (r["league"], str(r.get("date") or ""), str(r.get("match_id") or "")))
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    by_league = {}
    for league in TOURNAMENTS:
        league_rows = [r for r in rows if r["league"] == league]
        found = sum(bool(r.get("goal_stat_rows")) or r.get("zero_zero_fixture") for r in league_rows)
        reconciled = sum(bool(r.get("score_reconciles_to_player_goals")) for r in league_rows)
        by_league[league] = {
            **audits.get(league, {}),
            "inspected_fixture_count": len(league_rows),
            "goal_stat_fixture_count": found,
            "score_reconciled_fixture_count": reconciled,
            "score_mismatch_fixture_count": len(league_rows) - reconciled,
        }
    output = {
        "schema_version": 1, "season": "2026/2027",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "purpose": "read-only feasibility audit; not a scorer feed",
        "summary": by_league, "fixtures": rows, "errors": errors,
    }
    out = ROOT / "artifacts" / "controlled-scorer-match-audit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"summary": by_league, "errors": len(errors), "artifact": str(out)}, ensure_ascii=False, indent=2))
    if errors or not rows:
        raise SystemExit("Audit incomplete: at least one fixture request failed or no controlled fixtures were found.")

if __name__ == "__main__":
    main()
