#!/usr/bin/env python3
"""Build a conservative, read-only PESLEAGUE round map from NB-Bet full-season lists.

Round is assigned from each club's chronological match sequence, not copied from
NB-Bet (which exposes no explicit round field). A match is mapped only when both
clubs independently identify the same sequence number. Any disagreement is held.
No site files or live season data are modified.
"""
from __future__ import annotations
import argparse, json
from collections import defaultdict, Counter
from datetime import datetime, timezone
from pathlib import Path

ALIASES = {
    "EPL": {
        "Арсенал":"Arsenal", "Астон Вилла":"Aston Villa", "Борнмут":"Bournemouth", "Брайтон":"Brighton", "Брентфорд":"Brentford",
        "Ипсвич Таун":"Ipswich Town", "Ковентри Сити":"Coventry City", "Кристал Пэлас":"Crystal Palace", "Ливерпуль":"Liverpool",
        "Лидс Юнайтед":"Leeds United", "Манчестер Сити":"Manchester City", "Манчестер Юнайтед":"Manchester United",
        "Ноттингем Форест":"Nottingham Forest", "Ньюкасл Юнайтед":"Newcastle United", "Сандерленд":"Sunderland",
        "Тоттенхэм Хотспур":"Tottenham Hotspur", "Фулхэм":"Fulham", "Халл Сити":"Hull City", "Челси":"Chelsea", "Эвертон":"Everton",
    },
    "LaLiga": {
        "Алавес":"Deportivo Alavés", "Атлетик Бильбао":"Athletic Club", "Атлетико Мадрид":"Atlético Madrid", "Барселона":"Barcelona",
        "Бетис":"Real Betis", "Валенсия":"Valencia", "Вильярреал":"Villarreal", "Депортиво":"Deportivo La Coruña",
        "Леванте":"Levante", "Малага":"Málaga", "Осасуна":"Osasuna", "Райо Вальекано":"Rayo Vallecano", "Расинг":"Racing Santander",
        "Реал Мадрид":"Real Madrid", "Реал Сосьедад":"Real Sociedad", "Севилья":"Sevilla", "Сельта":"Celta Vigo",
        "Хетафе":"Getafe", "Эльче":"Elche", "Эспаньол":"Espanyol",
    },
    "Serie A": {
        "Аталанта":"Atalanta", "Болонья":"Bologna", "Венеция":"Venezia", "Дженоа":"Genoa", "Интер Милан":"Inter",
        "Кальяри":"Cagliari", "Комо":"Como", "Лацио":"Lazio", "Лечче":"Lecce", "Милан":"Milan", "Монца":"Monza",
        "Наполи":"Napoli", "Парма":"Parma", "Рома":"Roma", "Сассуоло":"Sassuolo", "Торино":"Torino", "Удинезе":"Udinese",
        "Фиорентина":"Fiorentina", "Фрозиноне":"Frosinone", "Ювентус":"Juventus",
    },
    "Ligue 1": {
        "Анже":"Angers", "Брест":"Brest", "Гавр":"Le Havre", "Ланс":"Lens", "Ле-Ман":"Le Mans", "Лилль":"Lille",
        "Лион":"Lyon", "Лорьян":"Lorient", "Марсель":"Marseille", "Монако":"Monaco", "Ницца":"Nice", "Осер":"Auxerre",
        "ПСЖ":"Paris Saint-Germain", "Париж":"Paris FC", "Ренн":"Rennes", "Страсбург":"Strasbourg", "Труа":"Troyes", "Тулуза":"Toulouse",
    },
}
EXPECTED = {"EPL": (20, 38), "LaLiga": (20, 38), "Serie A": (20, 38), "Ligue 1": (18, 34)}
OWNER_TEAMS = {
    "EPL": {"Manchester City", "Liverpool"},
    "LaLiga": {"Barcelona", "Real Madrid"},
    "Serie A": {"Inter", "Milan"},
    "Ligue 1": {"Lyon", "Paris Saint-Germain", "Marseille"},
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="nbbet-import-preview.json")
    ap.add_argument("--output", default="nbbet-round-map-preview.json")
    args = ap.parse_args()
    source = json.loads(Path(args.input).read_text(encoding="utf-8"))
    output = {
        "source": "NB-Bet results + fixtures; chronological per-team sequence cross-check",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "READ_ONLY_ROUND_MAP_PREVIEW",
        "safety": {"writes_to_pesleague": False, "automatic_import_enabled": False,
                    "manual_owner_matches_protected": True, "dates_displayed_on_site": False},
        "method": "For each club, sort all season matches by source timestamp. A match gets a round only if home and away team sequence numbers agree. Dates are used internally only to order a club's matches; they are not emitted as site display data.",
        "competitions": [],
    }
    for comp in source.get("competitions", []):
        name = comp.get("competition")
        if name not in EXPECTED:
            continue
        aliases = ALIASES[name]
        raw = comp.get("results", []) + comp.get("fixtures", [])
        unique = {}
        for m in raw:
            eid = str(m.get("event_id") or "")
            if not eid:
                continue
            if eid not in unique or m.get("source_list") == "results":
                unique[eid] = m
        matches = list(unique.values())
        unknown = sorted({t for m in matches for t in (m.get("home_team"), m.get("away_team")) if t not in aliases})
        if unknown:
            raise SystemExit(f"{name}: unmapped source team names: {unknown}")
        by_team = defaultdict(list)
        for m in matches:
            h, a = aliases[m["home_team"]], aliases[m["away_team"]]
            stamp = m.get("date_unix_ms")
            if not isinstance(stamp, (int, float)):
                raise SystemExit(f"{name}: missing source timestamp for event {m['event_id']}")
            by_team[h].append((stamp, str(m["event_id"]), m))
            by_team[a].append((stamp, str(m["event_id"]), m))
        expected_teams, expected_games = EXPECTED[name]
        counts = {team: len(rows) for team, rows in by_team.items()}
        if len(counts) != expected_teams or any(v != expected_games for v in counts.values()):
            raise SystemExit(f"{name}: season completeness check failed; teams={len(counts)}, games_per_team={dict(Counter(counts.values()))}")
        sequence = {}
        for team, rows in by_team.items():
            rows.sort(key=lambda x: (x[0], x[1]))
            for ordinal, (_, eid, _) in enumerate(rows, 1):
                sequence[(eid, team)] = ordinal
        mapped, held = [], []
        round_counts = Counter()
        for m in sorted(matches, key=lambda x: (x.get("date_unix_ms", 0), str(x.get("event_id")))):
            eid = str(m["event_id"])
            home, away = aliases[m["home_team"]], aliases[m["away_team"]]
            hr, ar = sequence[(eid, home)], sequence[(eid, away)]
            item = {
                "event_id": eid, "competition": name, "home": home, "away": away,
                "source_list": m.get("source_list"), "source_status": m.get("source_status"),
                "home_goals": m.get("home_score"), "away_goals": m.get("away_score"),
                "round": hr if hr == ar else None,
                "team_sequence_home": hr, "team_sequence_away": ar,
                "manual_only": bool({home, away} & OWNER_TEAMS[name]),
                "round_mapping_valid": hr == ar,
                "candidate_after_round_mapping": bool(hr == ar and m.get("source_list") == "results" and m.get("source_status") == "finished_verified" and not ({home, away} & OWNER_TEAMS[name])),
                "import_eligible": False,
                "hold_reason": "team_sequence_disagreement" if hr != ar else ("manual_owner_match" if {home, away} & OWNER_TEAMS[name] else (None if m.get("source_list") == "results" and m.get("source_status") == "finished_verified" else "fixture_not_verified_result")),
            }
            if hr == ar:
                mapped.append(item); round_counts[hr] += 1
            else:
                held.append(item)
        output["competitions"].append({
            "competition": name, "source_events": len(matches), "teams": len(counts),
            "expected_matches_per_team": expected_games, "mapped_events": len(mapped), "held_events": len(held),
            "round_match_counts": {str(k): round_counts[k] for k in sorted(round_counts)},
            "team_match_counts": dict(sorted(counts.items())), "mapped": mapped, "held": held,
        })
    Path(args.output).write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({c['competition']: {k:c[k] for k in ('source_events','mapped_events','held_events','round_match_counts')} for c in output['competitions']}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
