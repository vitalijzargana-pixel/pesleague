#!/usr/bin/env python3
"""Bounded, append-only Flashscore per-match snapshot collector.

Writes only under data/top-scorers on the selected branch. It never edits
site results, standings, discipline, or Open-Matchday data.
"""
from __future__ import annotations
import argparse, hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import requests
from top_scorers_normalizer import MatchValidationError, normalize_match
from top_scorers_round_parser import parse_round_label

TOURNAMENTS = {
    "epl": "https://www.flashscore.com/football/england/premier-league/",
    "laliga": "https://www.flashscore.com/football/spain/laliga/",
    "serie-a": "https://www.flashscore.com/football/italy/serie-a/",
    "ligue-1": "https://www.flashscore.com/football/france/ligue-1/",
    "ucl": "https://www.flashscore.com/football/europe/champions-league/",
}
MAX_PAGES_PER_COMPETITION = 10
DEFAULT_MAX_NEW_MATCHES = 10

TEAM_ALIASES = {
    "lille": "лиль", "losc lille": "лиль", "real betis": "бетис",
    "borussia dortmund": "боруссия дортмунд", "dortmund": "боруссия дортмунд",
    "villarreal": "вильярреал", "napoli": "наполи", "arsenal": "арсенал",
    "sporting cp": "спортинг", "sporting lisbon": "спортинг",
    "galatasaray": "галатасарай", "feyenoord": "фейеноорд", "como": "комо",
    "atletico madrid": "атлетико мадрид", "atlético madrid": "атлетико мадрид",
    "manchester united": "манчестер юнайтед", "psv": "псв эйндховен",
    "psv eindhoven": "псв эйндховен", "club brugge": "брюгге",
    "brugge": "брюгге", "aston villa": "астон вилла", "lens": "ланс",
    "porto": "порту", "fenerbahce": "фенербахче", "fenerbahçe": "фенербахче",
    "лиль": "лиль", "лилль": "лиль", "лille": "лиль",
}

def canonical_team_name(value: Any) -> str:
    if isinstance(value, dict):
        value = value.get("name") or value.get("short_name")
    name = re.sub(r"\s+", " ", str(value or "").strip().lower())
    return TEAM_ALIASES.get(name, name)

def fixture_key(home: Any, away: Any) -> tuple[str, str]:
    return tuple(sorted((canonical_team_name(home), canonical_team_name(away))))
FINISHED = {"finished", "ended", "ft", "full time", "after penalties", "after extra time"}

def sha256_json(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()

def is_completed(match: dict[str, Any]) -> bool:
    status = str(match.get("status") or match.get("status_name") or "").strip().lower()
    score = match.get("score") or {}
    home = match.get("home_score", score.get("home") if isinstance(score, dict) else None)
    away = match.get("away_score", score.get("away") if isinstance(score, dict) else None)
    return status in FINISHED and home is not None and away is not None

def safe_key(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-") or "unknown"

class Collector:
    def __init__(self, base_url: str, data_root: Path, season: str,
                 max_new_matches: int = DEFAULT_MAX_NEW_MATCHES,
                 page_cap: int = MAX_PAGES_PER_COMPETITION, session=None,
                 allowed_team_pairs: set[tuple[str, str]] | None = None):
        if max_new_matches < 1 or page_cap < 1 or page_cap > MAX_PAGES_PER_COMPETITION:
            raise ValueError("Request limits are outside configured safety bounds")
        self.base_url, self.root, self.season = base_url.rstrip("/"), Path(data_root), season
        self.max_new, self.page_cap = max_new_matches, page_cap
        self.allowed_team_pairs = allowed_team_pairs
        self.session = session or requests.Session()

    def get(self, path: str, **params):
        response = self.session.get(self.base_url + path, params=params, timeout=90)
        response.raise_for_status()
        payload = response.json()
        if not isinstance(payload, dict) or payload.get("error"):
            raise RuntimeError(f"Invalid source response for {path}: {payload!r}")
        return payload

    def results(self, tournament: str):
        first = self.get("/tournaments/results", tournament=tournament, page=1)
        pages = int(first.get("total_pages") or 1)
        if pages < 1 or pages > self.page_cap:
            raise RuntimeError(f"Results pagination {pages} exceeds safety cap {self.page_cap}")
        rows = []
        for page_no in range(1, pages + 1):
            page = first if page_no == 1 else self.get(
                "/tournaments/results", tournament=tournament, page=page_no)
            rows.extend(page.get("matches") or [])
        return rows

    def collect_competition(self, competition: str, tournament: str):
        comp_root = self.root / safe_key(competition) / self.season
        raw_root, index_path = comp_root / "raw", comp_root / "index.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        old = json.loads(index_path.read_text("utf-8")) if index_path.exists() else {"matches": {}}
        manifest = old.get("matches", {})
        matches = self.results(tournament)
        seen_ids, duplicate_result_ids, unique_matches = set(), [], []
        for row in matches:
            match_id = str(row.get("id") or "")
            if not match_id:
                continue
            if match_id in seen_ids:
                duplicate_result_ids.append(match_id)
                continue
            seen_ids.add(match_id)
            unique_matches.append(row)
        eligible = [m for m in unique_matches if is_completed(m)
                    and (self.allowed_team_pairs is None or fixture_key(m.get("home"), m.get("away")) in self.allowed_team_pairs)
                    and (competition != "ucl" or parse_round_label(
                        m.get("round") or m.get("round_name"), competition).get("stage") == "league_phase")]
        eligible.sort(key=lambda m: (str(m.get("date") or ""), str(m.get("id"))))
        pending = [m for m in eligible if str(m["id"]) not in manifest
                   or manifest[str(m["id"])].get("state") not in {"validated", "quarantined", "skipped_no_player_statistics"}]
        processed, errors, skipped_no_stats = 0, [], 0
        attempts = 0
        attempt_limit = min(len(pending), self.max_new * 10)
        for listed in pending:
            if processed >= self.max_new or attempts >= attempt_limit:
                break
            attempts += 1
            match_id = str(listed["id"])
            try:
                details = self.get("/matches/details", match=match_id)
                stats = self.get("/matches/player-statistics", match=match_id)
                players = stats.get("players")
                if not isinstance(players, list) or not players:
                    manifest[match_id] = {
                        "state": "skipped_no_player_statistics",
                        "reason": "Flashscore returned no player-statistics rows for this match",
                        "source_match": listed,
                        "last_checked_at": datetime.now(timezone.utc).isoformat(),
                    }
                    skipped_no_stats += 1
                    continue
                source_match = {
                    **details, "id": details.get("id") or match_id,
                    "home": details.get("home") or listed.get("home"),
                    "away": details.get("away") or listed.get("away"),
                    "home_score": details.get("home_score", listed.get("home_score")),
                    "away_score": details.get("away_score", listed.get("away_score")),
                    "round": details.get("round") or listed.get("round"),
                    "date": details.get("date") or listed.get("date"),
                }
                normalized = normalize_match(competition=competition, season=self.season,
                                             match=source_match, players=players)
                appearances = []
                for row in players:
                    player = row.get("player") or {}
                    found = [s for s in (row.get("statistics") or [])
                             if isinstance(s, dict) and s.get("id") == "MATCH_MINUTES_PLAYED"]
                    minutes, appearance = None, "unknown"
                    if len(found) == 1:
                        value = found[0].get("numeric_value")
                        if value is None: value = found[0].get("value")
                        try:
                            number = float(value)
                            if not number.is_integer() or number < 0: raise ValueError()
                            minutes = int(number)
                            appearance = "yes" if minutes > 0 else "no"
                        except (TypeError, ValueError):
                            pass
                    appearances.append({"player_id": player.get("id"),
                                         "minutes": minutes, "appearance": appearance})
                round_info = parse_round_label(normalized.get("round_label"), competition)
                fetched_at = datetime.now(timezone.utc).isoformat()
                envelope = {
                    "schema_version": 1, "source": "flashscore",
                    "competition": competition, "season": self.season,
                    "match_id": match_id, "fetched_at": fetched_at,
                    "raw_match": source_match, "raw_player_statistics": stats,
                    "normalized": normalized, "round": round_info,
                    "appearances": appearances,
                    "source_payload_sha256": sha256_json({"match": source_match, "statistics": stats}),
                }
                revision = sha256_json(envelope)
                envelope["snapshot_sha256"] = revision
                raw_path = raw_root / safe_key(match_id) / f"{revision}.json"
                raw_path.parent.mkdir(parents=True, exist_ok=True)
                if not raw_path.exists():
                    raw_path.write_text(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n", "utf-8")
                manifest[match_id] = {
                    "state": "validated", "round": round_info, "date": normalized.get("date"),
                    "raw_path": str(raw_path), "snapshot_sha256": revision, "fetched_at": fetched_at,
                    "home_team_id": normalized["home_team_id"], "away_team_id": normalized["away_team_id"],
                    "score": [normalized["home_score"], normalized["away_score"]],
                }
                processed += 1
            except (MatchValidationError, requests.RequestException, RuntimeError, ValueError, KeyError) as exc:
                manifest[match_id] = {
                    "state": "quarantined", "error": f"{type(exc).__name__}: {exc}",
                    "source_match": listed, "last_attempt_at": datetime.now(timezone.utc).isoformat(),
                }
                errors.append({"match_id": match_id, "error": str(exc)})
        payload = {
            "schema_version": 1, "competition": competition, "season": self.season,
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "results_rows_seen": len(matches), "completed_rows_seen": len(eligible),
            "matches": manifest,
        }
        temp = index_path.with_suffix(".json.tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", "utf-8")
        temp.replace(index_path)
        return {"competition": competition, "results_rows_seen": len(matches),
                "duplicate_result_rows": len(duplicate_result_ids),
                "duplicate_result_ids": sorted(set(duplicate_result_ids)),
                "completed_rows_seen": len(eligible),
                "eligible_fixture_pairs": [{"home": m.get("home"), "away": m.get("away"),
                                            "round": m.get("round") or m.get("round_name"),
                                            "match_id": str(m.get("id"))} for m in eligible],
                "new_candidates": len(pending),
                "processed": processed, "quarantined": len(errors),
                "skipped_no_player_statistics": skipped_no_stats, "attempted": attempts, "errors": errors,
                "remaining_candidates": max(0, len(pending) - attempts),
                "index_path": str(index_path)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--data-root", type=Path, default=Path("data/top-scorers"))
    parser.add_argument("--season", default="2026-2027")
    parser.add_argument("--competition", choices=[*TOURNAMENTS, "all"], default="all")
    parser.add_argument("--max-new-matches", type=int, default=DEFAULT_MAX_NEW_MATCHES)
    args = parser.parse_args()
    collector = Collector(args.base_url, args.data_root, args.season, args.max_new_matches)
    selected = TOURNAMENTS if args.competition == "all" else {args.competition: TOURNAMENTS[args.competition]}
    print(json.dumps({"mode": "bounded_incremental",
                      "summary": [collector.collect_competition(k, v) for k, v in selected.items()]},
                     ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
