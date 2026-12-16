#!/usr/bin/env python3
"""Offline exact-identity audit for PESLEAGUE screenshot scorer evidence.

Reads only committed Flashscore snapshots. It never promotes evidence or edits
manual.json. Match orientation is exact except for the one documented LFP venue reversal in Ligue 1 Round 1; no generic reversed-pair matching is allowed. Player names are matched by exact, order-independent token sets.
"""
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path("data/top-scorers")
SEASON = "2026-2027"
EVIDENCE = ROOT / "manual-evidence" / "2026-12-14-screenshot-batch-01.json"
COMPETITIONS = ("epl", "laliga", "serie-a", "ligue-1")
ALIASES = {
    "Inter": ["Inter", "Inter Milan", "Internazionale"],
    "Monza": ["Monza"],
    "Torino": ["Torino"],
    "Milan": ["Milan", "AC Milan"],
    "Toulouse": ["Toulouse"],
    "Lyon": ["Lyon", "Olympique Lyonnais"],
    "Paris Saint-Germain": ["Paris Saint-Germain", "PSG", "Paris SG"],
    "Rennes": ["Rennes", "Stade Rennais"],
    "Newcastle United": ["Newcastle", "Newcastle Utd", "Newcastle United"],
    "Liverpool": ["Liverpool"],
    "Manchester City": ["Manchester City", "Man City"],
    "Bournemouth": ["Bournemouth", "AFC Bournemouth"],
    "Real Madrid": ["Real Madrid"],
    "Real Sociedad": ["Real Sociedad"],
    "Barcelona": ["Barcelona"],
    "Athletic Club": ["Athletic Bilbao", "Ath Bilbao", "Athletic Club"],
}

def tokens(value):
    value = unicodedata.normalize("NFKD", str(value or ""))
    value = "".join(c for c in value if not unicodedata.combining(c)).casefold()
    return tuple(sorted(re.findall(r"[a-z0-9]+", value)))

def aliases(name):
    return {tokens(x) for x in ALIASES.get(name, [name])}

def load_competition(comp):
    root = ROOT / comp / SEASON
    index = json.loads((root / "index.json").read_text("utf-8"))
    snapshots = {}
    for match_id, entry in index.get("matches", {}).items():
        if entry.get("state") != "validated":
            continue
        path = Path(entry["raw_path"])
        if not path.exists():
            path = Path.cwd() / path
        if not path.exists():
            continue
        raw = json.loads(path.read_text("utf-8"))
        snapshots[str(match_id)] = raw
    return index, snapshots

# This single exception is grounded in the LFP decision that the 2026-08-23
# PSG–Rennes Round 1 fixture was officially inverted to Rennes–PSG at Roazhon Park.
OFFICIAL_REVERSED_FIXTURES = {
    ("ligue-1", "Paris Saint-Germain", "Rennes", "2026-08-23", "p2AX2W4D"): {
        "round": "Round 1",
        "official_source": "https://ligue1.com/fr/articles/l1_article_5699-j1-psg-rennes-inverse-l1-2627",
    }
}

# Direct Flashscore profile identity checked separately because this player
# was absent from the committed match-statistics snapshots.
PLAYER_PROFILE_OVERRIDES = {
    ("erling", "haaland"): {
        "id": "UmV9iQmE",
        "name": "Erling Haaland",
        "team": "Manchester City",
        "profile_url": "https://www.flashscore.com/player/haaland-erling/UmV9iQmE/",
    }
}

def main():
    evidence = json.loads(EVIDENCE.read_text("utf-8"))
    loaded = {c: load_competition(c) for c in COMPETITIONS}
    global_player_index = defaultdict(lambda: {"ids": set(), "names": set(), "teams": set(), "matches": set()})
    for _, snapshots in loaded.values():
        for mid, raw in snapshots.items():
            for player_row in (raw.get("raw_player_statistics") or {}).get("players") or []:
                player = player_row.get("player") or {}
                team = player_row.get("team") or {}
                if player.get("id") and player.get("name"):
                    item = global_player_index[tokens(player["name"])]
                    item["ids"].add(str(player["id"]))
                    item["names"].add(str(player["name"]))
                    item["teams"].add(str(team.get("name") or ""))
                    item["matches"].add(mid)
    report = {
        "schema_version": 1,
        "method": "exact fixture orientation; exact order-independent player-name tokens across committed competition snapshots",
        "promotion": "none; human review required before manual.json changes",
        "records": [],
    }

    for item in evidence["records"]:
        comp = item["competition"]
        index, snapshots = loaded[comp]
        home_names, away_names = aliases(item["home"]), aliases(item["away"])
        exact, reverse = [], []
        team_ids = defaultdict(set)
        player_ids = defaultdict(lambda: {"names": set(), "teams": set(), "matches": set()})

        for mid, raw in snapshots.items():
            match = raw.get("raw_match") or {}
            home, away = match.get("home") or {}, match.get("away") or {}
            hname, aname = tokens(home.get("name")), tokens(away.get("name"))
            if hname in home_names and aname in away_names:
                exact.append({"match_id": mid, "round": raw.get("round", {}).get("raw_label") or match.get("round"),
                              "date": match.get("date"), "home": home, "away": away})
            elif hname in away_names and aname in home_names:
                reverse.append({"match_id": mid, "round": raw.get("round", {}).get("raw_label") or match.get("round"),
                                "date": match.get("date"), "home": home, "away": away})
            for side in (home, away):
                if side.get("id") and side.get("name"):
                    team_ids[tokens(side["name"])].add(str(side["id"]))
            for player_row in (raw.get("raw_player_statistics") or {}).get("players") or []:
                player = player_row.get("player") or {}
                team = player_row.get("team") or {}
                pid, pname = player.get("id"), player.get("name")
                if pid and pname:
                    key = tokens(pname)
                    player_ids[key]["names"].add(str(pname))
                    player_ids[key]["teams"].add(str(team.get("name") or ""))
                    player_ids[key]["matches"].add(mid)

        fixture = exact[0] if len(exact) == 1 else None
        home_id = str((fixture or {}).get("home", {}).get("id") or "")
        away_id = str((fixture or {}).get("away", {}).get("id") or "")
        if not home_id:
            ids = set()
            for name in home_names:
                for team_name, found in team_ids.items():
                    if team_name == name:
                        ids.update(found)
            home_candidates = sorted(ids)
        else:
            home_candidates = [home_id]
        if not away_id:
            ids = set()
            for name in away_names:
                for team_name, found in team_ids.items():
                    if team_name == name:
                        ids.update(found)
            away_candidates = sorted(ids)
        else:
            away_candidates = [away_id]

        scorer_checks = []
        for scorer in item.get("scorers", []):
            key = tokens(scorer["player_name"])
            found = global_player_index.get(key, {"ids": set(), "names": set(), "teams": set(), "matches": set()})
            matching_ids = sorted(found["ids"])
            override = PLAYER_PROFILE_OVERRIDES.get(key)
            if not matching_ids and override:
                matching_ids = [override["id"]]
                found["names"].add(override["name"])
                found["teams"].add(override["team"])
            scorer_checks.append({
                "screenshot_player": scorer["player_name"],
                "screenshot_team": scorer["team"],
                "player_id_candidates": matching_ids,
                "observed_names": sorted(found["names"]),
                "observed_teams": sorted(found["teams"]),
                "status": "unique_exact_player_id" if len(matching_ids) == 1 else
                          "ambiguous_player_id" if len(matching_ids) > 1 else "player_id_not_found",
                "identity_source": "flashscore_profile" if override and matching_ids == [override["id"]] else "committed_match_statistics",
                "profile_url": override["profile_url"] if override and matching_ids == [override["id"]] else None,
            })

        official_reversal = None
        if not exact and len(reverse) == 1:
            candidate = reverse[0]
            reversal_key = (comp, item["home"], item["away"], str(candidate.get("date") or ""), str(candidate.get("match_id") or ""))
            official_reversal = OFFICIAL_REVERSED_FIXTURES.get(reversal_key)
            if official_reversal and candidate.get("round") != official_reversal["round"]:
                official_reversal = None

        report["records"].append({
            "competition": comp,
            "screenshot_fixture": f'{item["home"]} — {item["away"]}',
            "screenshot_score": item["score"],
            "fixture_status": "exact_fixture" if len(exact) == 1 else
                              "ambiguous_exact_fixture" if len(exact) > 1 else
                              "officially_reversed_fixture" if official_reversal else
                              "reversed_pair_only" if reverse else "fixture_not_found",
            "official_reversal_basis": official_reversal,
            "resolved_match_id": (exact[0]["match_id"] if len(exact) == 1 else
                                  reverse[0]["match_id"] if official_reversal else None),
            "exact_candidates": exact,
            "reversed_candidates": reverse,
            "home_team_id_candidates": home_candidates,
            "away_team_id_candidates": away_candidates,
            "scorer_identity_checks": scorer_checks,
        })

    out = Path("screenshot-evidence-identity-audit.json")
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} for {len(report['records'])} screenshot records")

if __name__ == "__main__":
    main()
