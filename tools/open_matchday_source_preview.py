#!/usr/bin/env python3
"""Read-only validation of the public open-matchday 2026/27 CSV feeds.

This script does not write to PESLEAGUE data or browser storage.
"""
from __future__ import annotations

import csv
import io
import json
import urllib.request
from collections import Counter
from datetime import date, datetime, timezone

BASE = "https://raw.githubusercontent.com/oladeeayo/open-matchday/master/data"
LEAGUES = {
    "Premier League": "ENG_1_premier-league",
    "La Liga": "ESP_1_la-liga",
    "Serie A": "ITA_1_serie-a",
    "Ligue 1": "FRA_1_ligue-1",
}
REQUIRED = {"gw", "date", "home", "away", "ft_home", "ft_away", "source"}

# Spot checks cross-checked against independent match reports / league pages.
ANCHORS = [
    ("Premier League", "2026-12-06", "Spurs", "Arsenal", 1, 1, 14),
    ("La Liga", "2026-12-11", "Elche CF", "Sevilla FC", 0, 0, 16),
    ("Serie A", "2026-12-11", "Udinese", "Frosinone", 2, 3, 15),
    ("Ligue 1", "2026-12-11", "AJ Auxerre", "Toulouse FC", 1, 1, 14),
]


def fetch_csv(league: str, folder: str) -> list[dict[str, str]]:
    url = f"{BASE}/{folder}/results_2627.csv"
    request = urllib.request.Request(
        url, headers={"User-Agent": "PESLEAGUE-HUB-read-only-source-check/1.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"{league}: HTTP {response.status}")
        payload = response.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(payload))
    fields = set(reader.fieldnames or [])
    missing = REQUIRED - fields
    if missing:
        raise RuntimeError(f"{league}: missing columns {sorted(missing)}")
    rows = list(reader)
    if not rows:
        raise RuntimeError(f"{league}: CSV is empty")
    return rows


def main() -> None:
    results: dict[str, list[dict[str, str]]] = {}
    report: list[dict[str, object]] = []
    today = datetime.now(timezone.utc).date()

    for league, folder in LEAGUES.items():
        rows = fetch_csv(league, folder)
        seen: set[tuple[str, str, str]] = set()
        rounds: set[int] = set()
        dates: list[date] = []
        sources: Counter[str] = Counter()

        for row in rows:
            if not row["ft_home"].strip() or not row["ft_away"].strip():
                raise RuntimeError(f"{league}: unfinished/blank score row found")
            try:
                home_goals = int(row["ft_home"])
                away_goals = int(row["ft_away"])
                round_no = int(row["gw"])
                match_date = date.fromisoformat(row["date"])
            except (ValueError, TypeError) as exc:
                raise RuntimeError(f"{league}: invalid score/date/round row: {row}") from exc
            if home_goals < 0 or away_goals < 0 or round_no < 1:
                raise RuntimeError(f"{league}: invalid negative score or round")
            key = (row["date"], row["home"].strip().casefold(), row["away"].strip().casefold())
            reverse_key = (row["date"], row["away"].strip().casefold(), row["home"].strip().casefold())
            if key in seen or reverse_key in seen:
                raise RuntimeError(f"{league}: duplicate or reversed duplicate: {key}")
            seen.add(key)
            rounds.add(round_no)
            dates.append(match_date)
            sources[row["source"]] += 1

        latest = max(dates)
        age_days = (today - latest).days
        if age_days < 0 or age_days > 7:
            raise RuntimeError(f"{league}: latest result is stale/future ({latest}, age {age_days} days)")
        results[league] = rows
        report.append({
            "league": league,
            "finished_matches": len(rows),
            "rounds_present": len(rounds),
            "first_result": min(dates).isoformat(),
            "latest_result": latest.isoformat(),
            "source_breakdown": dict(sources),
        })

    for league, match_date, home, away, hg, ag, expected_round in ANCHORS:
        matches = [
            row for row in results[league]
            if row["date"] == match_date
            and row["home"].casefold() == home.casefold()
            and row["away"].casefold() == away.casefold()
        ]
        if len(matches) != 1:
            raise RuntimeError(f"Anchor missing/ambiguous: {league} {home} - {away} ({match_date})")
        row = matches[0]
        actual = (int(row["ft_home"]), int(row["ft_away"]), int(row["gw"]))
        expected = (hg, ag, expected_round)
        if actual != expected:
            raise RuntimeError(
                f"Anchor mismatch: {league} {home}-{away}; got {actual}, expected {expected}"
            )

    print(json.dumps({
        "status": "PASS",
        "source": "open-matchday",
        "season": "2026/2027",
        "read_only": True,
        "leagues": report,
        "independent_anchor_checks": len(ANCHORS),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
