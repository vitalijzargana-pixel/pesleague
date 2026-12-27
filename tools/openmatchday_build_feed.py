#!/usr/bin/env python3
"""Build the PESLEAGUE 2026/27 feed from public Open-Matchday CSV files.

No API key, account, paid service, or NB-Bet dependency. This script only reads
public CSVs and writes a normalized JSON feed in the test branch.
"""
from __future__ import annotations

import csv
import io
import json
import re
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

BASE = "https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data"
OUTPUT = Path("data/openmatchday-results-2026-27.json")

LEAGUES = {
    "EPL": {
        "folder": "ENG_1_premier-league",
        "rounds": 38,
        "teams": {
            "Arsenal", "Aston Villa", "Bournemouth", "Brentford", "Brighton",
            "Chelsea", "Coventry City", "Crystal Palace", "Everton", "Fulham",
            "Hull City", "Ipswich Town", "Leeds United", "Liverpool",
            "Manchester City", "Manchester United", "Newcastle United",
            "Nottingham Forest", "Sunderland", "Tottenham Hotspur",
        },
        "aliases": {
            "Coventry": "Coventry City", "Hull": "Hull City",
            "Ipswich": "Ipswich Town", "Leeds": "Leeds United",
            "Man City": "Manchester City", "Man Utd": "Manchester United",
            "Newcastle": "Newcastle United", "Nott'm Forest": "Nottingham Forest",
            "Spurs": "Tottenham Hotspur",
        },
    },
    "La Liga": {
        "folder": "ESP_1_la-liga",
        "rounds": 38,
        "teams": {
            "Athletic Club", "Atlético Madrid", "Osasuna", "Celta Vigo",
            "Deportivo Alavés", "Elche", "Barcelona", "Getafe", "Levante",
            "Málaga", "Racing Santander", "Rayo Vallecano", "Deportivo La Coruña",
            "Espanyol", "Real Betis", "Real Madrid", "Real Sociedad", "Sevilla",
            "Valencia", "Villarreal",
        },
        "aliases": {
            "Atlético de Madrid": "Atlético Madrid", "CA Osasuna": "Osasuna",
            "Celta": "Celta Vigo", "Elche CF": "Elche", "FC Barcelona": "Barcelona",
            "Getafe CF": "Getafe", "Levante UD": "Levante", "Málaga CF": "Málaga",
            "R. Racing Club": "Racing Santander", "RC Deportivo": "Deportivo La Coruña",
            "RCD Espanyol de Barcelona": "Espanyol", "Sevilla FC": "Sevilla",
            "Valencia CF": "Valencia", "Villarreal CF": "Villarreal",
        },
    },
    "Serie A": {
        "folder": "ITA_1_serie-a",
        "rounds": 38,
        "teams": {
            "Atalanta", "Bologna", "Cagliari", "Como", "Fiorentina", "Frosinone",
            "Genoa", "Inter", "Juventus", "Lazio", "Lecce", "Milan", "Monza",
            "Napoli", "Parma", "Roma", "Sassuolo", "Torino", "Udinese", "Venezia",
        },
        "aliases": {"Internazionale": "Inter"},
    },
    "Ligue 1": {
        "folder": "FRA_1_ligue-1",
        "rounds": 34,
        "teams": {
            "Angers", "Auxerre", "Brest", "Le Havre", "Le Mans", "Lens", "Lille",
            "Lorient", "Lyon", "Marseille", "Monaco", "Nice", "Paris FC",
            "Paris Saint-Germain", "Rennes", "Strasbourg", "Toulouse", "Troyes",
        },
        "aliases": {
            "AJ Auxerre": "Auxerre", "AS Monaco": "Monaco", "Angers SCO": "Angers",
            "ESTAC Troyes": "Troyes", "FC Lorient": "Lorient",
            "Havre Athletic Club": "Le Havre", "LOSC Lille": "Lille",
            "Le Mans FC": "Le Mans", "OGC Nice": "Nice",
            "Olympique Lyonnais": "Lyon", "Olympique de Marseille": "Marseille",
            "RC Lens": "Lens", "RC Strasbourg Alsace": "Strasbourg",
            "Stade Brestois 29": "Brest", "Stade Rennais FC": "Rennes",
            "Toulouse FC": "Toulouse",
        },
    },
}

# Matches involving these clubs are deliberately left for manual entry.
MANUAL_TEAMS = {
    "EPL": {"Liverpool", "Manchester City"},
    "La Liga": {"Barcelona", "Real Madrid"},
    "Serie A": {"Inter", "Milan"},
    "Ligue 1": {"Lyon", "Paris Saint-Germain"},
}

REQUIRED = {"gw", "date", "home", "away", "ft_home", "ft_away", "source"}


def fetch_rows(league: str, cfg: dict) -> list[dict[str, str]]:
    url = f"{BASE}/{cfg['folder']}/results_2627.csv"
    request = urllib.request.Request(
        url, headers={"User-Agent": "PESLEAGUE-HUB-Open-Matchday/1.0"}
    )
    payload = None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                if response.status != 200:
                    raise RuntimeError(f"{league}: upstream HTTP {response.status}")
                payload = response.read().decode("utf-8-sig")
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in {429, 500, 502, 503, 504} or attempt == 4:
                raise
            retry_after = exc.headers.get("Retry-After")
            try:
                delay = min(30, max(1, int(retry_after))) if retry_after else 2 ** (attempt + 1)
            except ValueError:
                delay = 2 ** (attempt + 1)
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError):
            if attempt == 4:
                raise
            time.sleep(2 ** (attempt + 1))
    if payload is None:
        raise RuntimeError(f"{league}: upstream CSV unavailable after retries")
    reader = csv.DictReader(io.StringIO(payload))
    missing = REQUIRED - set(reader.fieldnames or [])
    if missing:
        raise RuntimeError(f"{league}: missing CSV columns {sorted(missing)}")
    return list(reader)

def normalize_team(league: str, name: str) -> str:
    cfg = LEAGUES[league]
    normalized = cfg["aliases"].get(name.strip(), name.strip())
    if normalized not in cfg["teams"]:
        raise RuntimeError(f"{league}: unknown team name from source: {name!r}")
    return normalized


def match_id(league: str, match_date: str, home: str, away: str) -> str:
    slug = lambda value: re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return f"OM-{slug(league)}-{match_date}-{slug(home)}-{slug(away)}"


def main() -> None:
    matches: list[dict[str, object]] = []
    league_summary: dict[str, dict[str, object]] = {}

    for league, cfg in LEAGUES.items():
        rows = fetch_rows(league, cfg)
        seen_matches: set[tuple[str, str, str]] = set()
        seen_team_round: set[tuple[int, str]] = set()
        provider_counts: Counter[str] = Counter()
        excluded_manual = 0
        unfinished = 0
        mapped_rows = 0

        for row in rows:
            raw_home, raw_away = row["home"].strip(), row["away"].strip()
            home = normalize_team(league, raw_home)
            away = normalize_team(league, raw_away)
            if home == away:
                raise RuntimeError(f"{league}: same team on both sides: {row}")
            try:
                round_no = int(row["gw"])
                match_date = date.fromisoformat(row["date"]).isoformat()
            except (ValueError, TypeError) as exc:
                raise RuntimeError(f"{league}: invalid date/round row: {row}") from exc
            if not 1 <= round_no <= cfg["rounds"]:
                raise RuntimeError(f"{league}: round {round_no} outside 1..{cfg['rounds']}")
            if not row["ft_home"].strip() or not row["ft_away"].strip():
                unfinished += 1
                continue
            try:
                home_goals, away_goals = int(row["ft_home"]), int(row["ft_away"])
            except ValueError as exc:
                raise RuntimeError(f"{league}: non-integer final score: {row}") from exc
            if home_goals < 0 or away_goals < 0:
                raise RuntimeError(f"{league}: negative score: {row}")

            key = (match_date, home.casefold(), away.casefold())
            reverse_key = (match_date, away.casefold(), home.casefold())
            if key in seen_matches or reverse_key in seen_matches:
                raise RuntimeError(f"{league}: duplicate match after team normalization: {key}")
            seen_matches.add(key)

            for team in (home, away):
                team_round = (round_no, team.casefold())
                if team_round in seen_team_round:
                    raise RuntimeError(
                        f"{league}: team appears twice in round {round_no}: {team}"
                    )
                seen_team_round.add(team_round)

            mapped_rows += 1
            provider_counts[row.get("source", "unknown")] += 1
            if home in MANUAL_TEAMS[league] or away in MANUAL_TEAMS[league]:
                excluded_manual += 1
                continue

            matches.append({
                "id": match_id(league, match_date, home, away),
                "league": league,
                "round": round_no,
                "date": match_date,
                "home": home,
                "away": away,
                "homeGoals": home_goals,
                "awayGoals": away_goals,
                "source": "Open-Matchday",
                "sourceProvider": row.get("source", ""),
            })

        league_summary[league] = {
            "source_rows": len(rows),
            "mapped_completed_matches": mapped_rows,
            "importable_matches": mapped_rows - excluded_manual,
            "excluded_for_manual_entry": excluded_manual,
            "unfinished_rows_skipped": unfinished,
            "provider_breakdown": dict(provider_counts),
        }

    ids = [m["id"] for m in matches]
    if len(ids) != len(set(ids)):
        raise RuntimeError("Feed contains duplicate generated match IDs")

    matches.sort(key=lambda m: (str(m["league"]), int(m["round"]), str(m["date"]), str(m["home"])))
    feed = {
        "schema": "pesleague-open-matchday-feed-v1",
        "season": "2026/2027",
        "source": "Open-Matchday",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "AUTOMATED_FEED_PENDING_SITE_IMPORT",
        "safety": {
            "only_finished_matches": True,
            "official_round_number_required": True,
            "owner_matches_excluded": True,
            "ucl_excluded": True,
            "manual_site_records_must_never_be_overwritten": True,
            "unknown_teams_rejected": True,
            "duplicate_matches_rejected": True,
        },
        "summary": league_summary,
        "count": len(matches),
        "matches": matches,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "PASS",
        "source": "Open-Matchday",
        "season": feed["season"],
        "count": feed["count"],
        "summary": league_summary,
        "output": str(OUTPUT),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
