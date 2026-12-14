#!/usr/bin/env python3
"""Controlled, read-only Flashscore goals and minutes validation probe.

Fetches every results page and at most ten detailed match samples per
competition (50 total). Never writes scorer feeds, match results, or site data.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from top_scorers_snapshot_collector import Collector, TOURNAMENTS as COLLECTOR_TOURNAMENTS

BASE = "http://127.0.0.1:8000"
TOURNAMENTS = {
    "EPL": "https://www.flashscore.com/football/england/premier-league/",
    "La Liga": "https://www.flashscore.com/football/spain/laliga/",
    "Serie A": "https://www.flashscore.com/football/italy/serie-a/",
    "Ligue 1": "https://www.flashscore.com/football/france/ligue-1/",
    "UEFA Champions League": "https://www.flashscore.com/football/europe/champions-league/",
}
MAX_PAGES_PER_TOURNAMENT = 10
MAX_SAMPLES_PER_TOURNAMENT = 10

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

def minute_diagnostic(players):
    """Summarize MATCH_MINUTES_PLAYED coverage and row consistency."""
    seen = set()
    duplicate_ids = []
    missing_id = 0
    missing_value = 0
    malformed_value = 0
    positive = 0
    zero = 0
    starters = {"positive": 0, "zero": 0, "unknown": 0}
    substitutes = {"positive": 0, "zero": 0, "unknown": 0}
    values = []
    for row in players:
        player = row.get("player") or {}
        player_id = player.get("id")
        if player_id:
            if player_id in seen:
                duplicate_ids.append(str(player_id))
            seen.add(player_id)
        stat_rows = [s for s in (row.get("statistics") or [])
                     if isinstance(s, dict) and s.get("id") == "MATCH_MINUTES_PLAYED"]
        if len(stat_rows) != 1:
            missing_id += int(len(stat_rows) == 0)
            if len(stat_rows) > 1:
                malformed_value += 1
            continue
        value = stat_rows[0].get("numeric_value")
        if value is None:
            value = stat_rows[0].get("value")
        try:
            number = float(value)
            if not number.is_integer() or number < 0:
                raise ValueError()
        except (TypeError, ValueError):
            if value is None:
                missing_value += 1
            else:
                malformed_value += 1
            continue
        minutes = int(number)
        values.append(minutes)
        starter = row.get("is_starter")
        group = starters if starter is True else substitutes if starter is False else None
        if minutes > 0:
            positive += 1
            if group is not None:
                group["positive"] += 1
        else:
            zero += 1
            if group is not None:
                group["zero"] += 1
        if group is None:
            if minutes > 0:
                starters["unknown"] += 1
            else:
                starters["unknown"] += 1
    return {
        "player_rows": len(players),
        "unique_player_ids": len(seen),
        "duplicate_player_ids": sorted(set(duplicate_ids)),
        "rows_missing_minutes_stat_id": missing_id,
        "rows_missing_minutes_value": missing_value,
        "rows_with_malformed_or_duplicate_minutes_stat": malformed_value,
        "positive_minutes_rows": positive,
        "zero_minutes_rows": zero,
        "starter_rows": starters,
        "substitute_rows": substitutes,
        "valid_minutes_values": len(values),
        "minutes_min": min(values) if values else None,
        "minutes_max": max(values) if values else None,
        "minutes_total": sum(values),
    }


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
        "minutes_diagnostic": minute_diagnostic(players),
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
        "mode": "read-only full pagination; max ten evenly spaced player-statistics samples per competition (50 total)",
        "competitions": {},
        "collector_smoke": {"status": "not_run", "data_root": "flashscore-collector-smoke-data", "summary": []},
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
                all_matches = []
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
                        "status_field_present_count": sum(1 for m in matches if "status" in m),
                        "status_name_field_present_count": sum(1 for m in matches if "status_name" in m),
                        "status_types": sorted({
                            type(m.get("status")).__name__
                            for m in matches if "status" in m
                        }),
                        "status_values": sorted({
                            json.dumps(m.get("status"), ensure_ascii=False, sort_keys=True)
                            for m in matches if "status" in m
                        }),
                        "status_name_values": sorted({
                            json.dumps(m.get("status_name"), ensure_ascii=False, sort_keys=True)
                            for m in matches if "status_name" in m
                        }),
                        "status_samples": [{
                            "id": m.get("id"),
                            "status": m.get("status"),
                            "status_name": m.get("status_name"),
                            "home_score": m.get("home_score"),
                            "away_score": m.get("away_score"),
                        } for m in matches[:5]],
                    }
                    all_matches.extend((page_number, m) for m in matches)

                # Select at most ten evenly spaced, unique completed matches
                # across the competition's complete paginated result set.
                unique = []
                seen_match_ids = set()
                for page_number, match in all_matches:
                    match_id = match.get("id")
                    if match_id and match_id not in seen_match_ids:
                        seen_match_ids.add(match_id)
                        unique.append((page_number, match))
                if unique:
                    sample_count = min(MAX_SAMPLES_PER_TOURNAMENT, len(unique))
                    if sample_count == 1:
                        indexes = [0]
                    else:
                        indexes = sorted(set(
                            round(i * (len(unique) - 1) / (sample_count - 1))
                            for i in range(sample_count)
                        ))
                    for index in indexes:
                        page_number, candidate = unique[index]
                        sample = probe_match(candidate, page_number)
                        entry["samples"].append(sample)
                        print(f"{name}: {len(unique)} unique matches; "
                              f"sample={sample.get('match_id')} status={sample.get('status')} "
                              f"round={sample.get('round')} minutes={sample.get('minutes_diagnostic')}")

                entry["status"] = "ok"
            except Exception as exc:
                entry["status"] = "error"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                print(f"{name}: ERROR {entry['error']}")
            result["competitions"][name] = entry

        # Live collector smoke: at most one new match per competition.
        # All raw snapshots stay in this disposable workflow workspace.
        smoke_root = Path("flashscore-collector-smoke-data")
        smoke = Collector(BASE, smoke_root, "2026-2027", max_new_matches=1)
        smoke_ok = True
        for competition, tournament in COLLECTOR_TOURNAMENTS.items():
            try:
                summary = smoke.collect_competition(competition, tournament)
                result["collector_smoke"]["summary"].append(summary)
                if summary.get("processed") != 1 or summary.get("quarantined") != 0:
                    smoke_ok = False
            except Exception as exc:
                smoke_ok = False
                result["collector_smoke"]["summary"].append({
                    "competition": competition,
                    "error": f"{type(exc).__name__}: {exc}",
                })
        result["collector_smoke"]["status"] = "ok" if smoke_ok else "error"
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
    print("Collector smoke summary: " + json.dumps(result["collector_smoke"], ensure_ascii=False))
    if ok != len(TOURNAMENTS) or result["collector_smoke"]["status"] != "ok":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
