#!/usr/bin/env python3
"""Read-only match-level Flashscore diagnostic for lineups and goal events."""
import json
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SCRAPER_DIR = Path("/tmp/flashscore-scraper")
BASE = "http://127.0.0.1:8000"
TARGET_TEAMS = {
    "Liverpool": "premier league",
    "Real Madrid": "laliga",
    "Arsenal": "premier league",
    "Osasuna": "laliga",
    "Napoli": "serie a",
    "Marseille": "ligue 1",
    "Bayern Munich": "champions league",
}
MAX_MATCH_SAMPLES_PER_TEAM = 2  # bounded read-only diagnostic
SEASON_PREFIXES = ("2026-", "2027-")

def get(path, **params):
    response = requests.get(BASE + path, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if isinstance(payload, dict) and payload.get("error"):
        raise RuntimeError(payload["error"])
    return payload

def flatten_matches(payload):
    found = []
    for group in payload.get("competitions", []) if isinstance(payload, dict) else []:
        competition = group.get("competition", {})
        for match in group.get("matches", []):
            row = dict(match)
            row["competition_name"] = competition.get("name")
            row["competition_link"] = competition.get("link")
            found.append(row)
    return found

def summarize_players(payload):
    out = {}
    for side in ("home", "away"):
        block = payload.get(side, {}) or {}
        groups = block.get("groups", []) or []
        group_counts = {}
        for group in groups:
            name = group.get("name", "unknown")
            players = group.get("players", []) or []
            group_counts[name] = len(players)
        out[side] = {
            "formation": block.get("formation"),
            "groups": group_counts,
            "starters": group_counts.get("Starting Lineups", 0),
            "bench": group_counts.get("Substitutes", 0),
        }
    return out

def summarize_events(payload):
    goals, substitutions, incidents = [], [], []
    for period in payload.get("periods", []) or []:
        for event in period.get("incidents", []) or []:
            item = {
                "minute": event.get("minute"),
                "type": event.get("type"),
                "team": event.get("team"),
                "player": (event.get("player") or {}).get("name"),
                "player_id": (event.get("player") or {}).get("id"),
                "assist": (event.get("assist_player") or {}).get("name"),
            }
            # Keep every source incident verbatim for event-type discovery.
            incidents.append({**item, "raw": event})
            if event.get("type") == "Goal" or "goal" in str(event.get("type", "")).casefold():
                goals.append(item)
            if "substitution" in str(event.get("type", "")).casefold():
                substitutions.append(item)
    return goals, substitutions, incidents


def _stat_value(stats, stat_id):
    for stat in stats:
        if str(stat.get("id", "")).upper() == stat_id:
            value = stat.get("numeric_value")
            if value is None:
                try:
                    value = float(str(stat.get("value", "0")).replace(",", "."))
                except (TypeError, ValueError):
                    value = 0
            return value or 0
    return 0


def summarize_player_statistics(payload):
    """Reconcile per-player GOALS/GOALS_OWN against the match score."""
    sides = {
        "home": {"goals": 0, "own_goals": 0, "goal_rows": [], "own_goal_rows": [], "appearance_candidates": 0},
        "away": {"goals": 0, "own_goals": 0, "goal_rows": [], "own_goal_rows": [], "appearance_candidates": 0},
    }
    players = payload.get("players", []) or []
    minutes_fields = 0
    player_rows = []
    for row in players:
        side = row.get("side")
        if side not in sides:
            continue
        stats = row.get("statistics", []) or []
        goals = _stat_value(stats, "GOALS")
        own_goals = _stat_value(stats, "GOALS_OWN")
        sides[side]["goals"] += goals
        sides[side]["own_goals"] += own_goals
        if goals > 0:
            sides[side]["goal_rows"].append({
                "player_id": (row.get("player") or {}).get("id"),
                "player": (row.get("player") or {}).get("name"),
                "team": (row.get("team") or {}).get("name"),
                "goals": goals,
            })
        if own_goals > 0:
            sides[side]["own_goal_rows"].append({
                "player_id": (row.get("player") or {}).get("id"),
                "player": (row.get("player") or {}).get("name"),
                "team": (row.get("team") or {}).get("name"),
                "own_goals": own_goals,
            })
        minute_stat = next((x for x in stats
            if "minute" in (str(x.get("id", "")) + " " + str(x.get("name", ""))).casefold()), None)
        minutes = None
        if minute_stat is not None:
            minutes_fields += 1
            minutes = minute_stat.get("numeric_value")
            if minutes is None:
                try:
                    minutes = float(str(minute_stat.get("value", "0")).replace(",", "."))
                except (TypeError, ValueError):
                    minutes = None
        appearance = 1 if row.get("is_starter") or (minutes is not None and minutes > 0) else (
            0 if minutes is not None else None
        )
        if appearance == 1:
            sides[side]["appearance_candidates"] += 1
        player_ref = row.get("player") or {}
        team_ref = row.get("team") or {}
        player_rows.append({
            "player_id": player_ref.get("id"),
            "player": player_ref.get("name"),
            "team_id": team_ref.get("id"),
            "team": team_ref.get("name"),
            "side": side,
            "goals": int(goals) if float(goals).is_integer() else goals,
            "own_goals": int(own_goals) if float(own_goals).is_integer() else own_goals,
            "appearances": appearance,
        })

    home_credit = sides["home"]["goals"] + sides["away"]["own_goals"]
    away_credit = sides["away"]["goals"] + sides["home"]["own_goals"]
    score = [payload.get("home_score"), payload.get("away_score")]
    return {
        "player_count": len(players),
        "minutes_fields_found": minutes_fields,
        "player_rows": player_rows,
        "home": sides["home"],
        "away": sides["away"],
        "credited_score_from_player_stats": [home_credit, away_credit],
        "match_score": score,
        "score_reconciles": score == [home_credit, away_credit],
    }


def relevant_commentary(payload):
    """Keep only penalty/spot-kick comments for matches needing investigation."""
    rows = []
    for comment in payload.get("comments", []) or []:
        body = str(comment.get("text", "")).casefold()
        icon = str(comment.get("icon", "")).casefold()
        if ("penalt" in body or "spot kick" in body or "spot-kick" in body
                or icon == "soccer-ball" or comment.get("is_key_moment")
                or comment.get("home_score") is not None or comment.get("away_score") is not None):
            rows.append(comment)
    return rows

def main():
    subprocess.run(["git", "clone", "--depth", "1",
        "https://github.com/omkarcloud/flashscore-scraper.git", str(SCRAPER_DIR)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r",
        str(SCRAPER_DIR / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=SCRAPER_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    report = {
        "source": "Flashscore via omkarcloud/flashscore-scraper (local self-hosted mode)",
        "season_target": "2026/2027",
        "read_only": True,
        "teams": {},
        "production_ready": False,
    }
    try:
        for _ in range(45):
            try:
                if requests.get(BASE + "/health", timeout=5).ok:
                    break
            except requests.RequestException:
                time.sleep(2)
        else:
            raise RuntimeError("Local Flashscore scraper did not become healthy")

        selected_matches = []
        for team_name, expected_competition in TARGET_TEAMS.items():
            search = get("/search", query=team_name, type="team", sport="football", limit=20)
            candidates = [x for x in search.get("results", [])
                if x.get("type") == "team" and x.get("name", "").casefold() == team_name.casefold()]
            if not candidates:
                raise RuntimeError(f"Could not resolve senior team: {team_name}")
            team = candidates[0]
            results = get("/teams/results", team=team["id"], page=1)
            matches = flatten_matches(results)
            season_matches = [m for m in matches
                if str(m.get("date", "")).startswith(SEASON_PREFIXES)
                and m.get("status") == "finished"]
            chosen = [m for m in season_matches
                if expected_competition in str(m.get("competition_name", "")).casefold()
            ][:MAX_MATCH_SAMPLES_PER_TEAM]
            if not chosen:
                raise RuntimeError(
                    f"No 2026/2027 finished {expected_competition} sample found for {team_name}"
                )
            report["teams"][team_name] = {
                "expected_competition": expected_competition,
                "team_id": team.get("id"),
                "matches_returned_page_1": len(matches),
                "season_matches_found": len(season_matches),
                "selected_match_ids": [m.get("id") for m in chosen],
            }
            for match in chosen:
                selected_matches.append((team_name, match))

        # A fixture may be selected from both clubs' team-result lists.
        # Query and count each unique match only once while retaining all selectors.
        unique_matches = {}
        for selected_for_team, selected_match in selected_matches:
            selected_id = selected_match.get("id")
            if selected_id not in unique_matches:
                unique_matches[selected_id] = {
                    "match": selected_match,
                    "owner_team_samples": [selected_for_team],
                }
            elif selected_for_team not in unique_matches[selected_id]["owner_team_samples"]:
                unique_matches[selected_id]["owner_team_samples"].append(selected_for_team)

        for selection in unique_matches.values():
            match = selection["match"]
            owner_team_samples = selection["owner_team_samples"]
            owner_team = owner_team_samples[0]
            mid = match.get("id")
            detail = get("/matches/details", match=mid)
            lineups = get("/matches/lineups", match=mid)
            summary = get("/matches/summary", match=mid)
            goals, substitutions, incidents = summarize_events(summary)
            players = summarize_players(lineups)
            player_stats_payload = get("/matches/player-statistics", match=mid)
            player_stats = summarize_player_statistics(player_stats_payload)
            substitution_out_counts = {
                side: sum(1 for event in substitutions if event.get("team") == side)
                for side in ("home", "away")
            }
            appearance_counts_match_substitutions = all(
                player_stats[side]["appearance_candidates"] == 11 + substitution_out_counts[side]
                for side in ("home", "away")
            )
            commentary_penalties = []
            if not player_stats["score_reconciles"] or len(goals) != ((match.get("home_score") or 0) + (match.get("away_score") or 0)):
                commentary_penalties = relevant_commentary(get("/matches/commentary", match=mid))
            starters_ok = all(players[s]["starters"] == 11 for s in ("home", "away"))
            event_goal_count = len(goals)
            score_goal_count = (match.get("home_score") or 0) + (match.get("away_score") or 0)
            item = {
                "owner_team_sample": owner_team,
                "owner_team_samples": owner_team_samples,
                "match_id": mid,
                "match_url": match.get("link"),
                "date": match.get("date"),
                "competition": match.get("competition_name"),
                "round": detail.get("round") or match.get("round"),
                "round_from_details": detail.get("round"),
                "teams": {
                    "home": (match.get("home") or {}).get("name"),
                    "away": (match.get("away") or {}).get("name"),
                },
                "score": [match.get("home_score"), match.get("away_score")],
                "available_tabs": detail.get("available_tabs", []),
                "lineups_present": bool(lineups.get("home") and lineups.get("away")),
                "players": players,
                "goals": goals,
                "substitutions": substitutions,
                "raw_incidents": incidents,
                "incident_types": sorted({str(x.get("type")) for x in incidents}),
                "substitution_in_events": [x for x in substitutions if "in" in str(x.get("type", "")).casefold()],
                "substitution_out_events": [x for x in substitutions if "out" in str(x.get("type", "")).casefold()],
                "goal_event_count": event_goal_count,
                "score_goal_count": score_goal_count,
                "goal_count_matches_score": event_goal_count == score_goal_count,
                "eleven_starters_each_side": starters_ok,
                "lineup_keys": list(lineups.keys()),
                "summary_keys": list(summary.keys()),
                "player_statistics": player_stats,
                "substitution_out_counts": substitution_out_counts,
                "appearance_counts_match_substitutions": appearance_counts_match_substitutions,
                "commentary_penalty_mentions": commentary_penalties,
            }
            report.setdefault("matches", []).append(item)
            print(f"{owner_team}: {mid} {item['date']} {item['competition']} | "
                  f"lineups={item['lineups_present']} starters11={starters_ok} "
                  f"goals={event_goal_count}/{score_goal_count} "
                  f"player_stats={player_stats['credited_score_from_player_stats']} "
                  f"stats_ok={player_stats['score_reconciles']} subs={len(substitutions)}")

    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    samples = report.get("matches", [])
    report["checks"] = {
        "at_least_one_match_per_target_team": all(
            any(t in x.get("owner_team_samples", [x["owner_team_sample"]]) for x in samples)
            for t in TARGET_TEAMS),
        "all_five_competitions_sampled": all(
            any(expected in str(x.get("competition", "")).casefold() for x in samples)
            for expected in ("premier league", "laliga", "serie a", "ligue 1", "champions league")),
        "ucl_sample_present": any(
            "champions league" in str(x.get("competition", "")).casefold() for x in samples),
        "own_goal_case_observed": any(
            side.get("own_goals", 0) > 0
            for x in samples
            for side in (x.get("player_statistics", {}).get("home", {}),
                         x.get("player_statistics", {}).get("away", {}))),
        "lineups_present_all": bool(samples) and all(x["lineups_present"] for x in samples),
        "eleven_starters_each_side_all": bool(samples) and all(x["eleven_starters_each_side"] for x in samples),
        "goal_events_match_score_all": bool(samples) and all(x["goal_count_matches_score"] for x in samples),
        "substitution_events_observed": any(x["substitutions"] for x in samples),
        "neutral_team_sample_present": any(
            "Arsenal" in x.get("owner_team_samples", [x["owner_team_sample"]]) for x in samples),
        "raw_incidents_saved_all": all("raw_incidents" in x for x in samples),
        "goal_scorer_ids_observed": any(
            any(g.get("player_id") for g in x["goals"]) for x in samples),
    }
    report["checks"]["player_statistics_available_all"] = bool(samples) and all(
        x.get("player_statistics", {}).get("player_count", 0) > 0 for x in samples)
    report["checks"]["player_statistics_score_reconciles_all"] = bool(samples) and all(
        x.get("player_statistics", {}).get("score_reconciles") for x in samples)
    report["checks"]["player_statistics_minutes_field_present_all"] = bool(samples) and all(
        x.get("player_statistics", {}).get("minutes_fields_found", 0) > 0 for x in samples)
    report["checks"]["appearance_candidates_match_substitution_counts_all"] = bool(samples) and all(
        x.get("appearance_counts_match_substitutions") for x in samples)
    report["player_statistics_candidate_ready"] = all(
        report["checks"].get(key, False) for key in (
            "all_five_competitions_sampled",
            "ucl_sample_present",
            "own_goal_case_observed",
            "player_statistics_available_all",
            "player_statistics_score_reconciles_all",
            "player_statistics_minutes_field_present_all",
            "appearance_candidates_match_substitution_counts_all",
        )
    )
    # Keep the old event-completeness gate fail-closed; candidate validation
    # is not approval for unattended production ingestion.
    report["production_ready"] = all(report["checks"].values())
    out = ROOT / "artifacts" / "flashscore-match-level-diagnostic.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not report["production_ready"]:
        raise SystemExit("Match-level data did not pass all completeness/consistency checks.")

if __name__ == "__main__":
    main()
