#!/usr/bin/env python3
"""Read-only audit of every indexed 2026/27 domestic Flashscore player-statistics snapshot."""
import hashlib, json
from collections import Counter
from pathlib import Path

ROOT = Path("data/top-scorers")
COMPS = ("epl", "laliga", "serie-a", "ligue-1")
report = {"season":"2026-2027","scope":"all indexed domestic matches","competitions":{},"totals":{},"issues":[]}
totals = Counter()

def issue(comp, match_id, kind, detail):
    report["issues"].append({"competition":comp,"match_id":match_id,"kind":kind,"detail":detail})

for comp in COMPS:
    base = ROOT / comp / "2026-2027"
    idx_path = base / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    matches = idx.get("matches", {})
    c = Counter()
    for match_id, entry in matches.items():
        c["indexed_matches"] += 1
        rel = entry.get("raw_path")
        if not rel:
            c["missing_raw_path"] += 1
            issue(comp, match_id, "missing_raw_path", "index entry has no raw_path")
            continue
        path = Path(rel)
        if not path.is_file():
            c["missing_snapshot_file"] += 1
            issue(comp, match_id, "missing_snapshot_file", rel)
            continue
        raw_bytes = path.read_bytes()
        expected = entry.get("snapshot_sha256")
        actual = hashlib.sha256(raw_bytes).hexdigest()
        if expected and actual != expected:
            c["sha256_mismatch"] += 1
            issue(comp, match_id, "sha256_mismatch", {"expected":expected,"actual":actual})
        try:
            raw = json.loads(raw_bytes)
        except Exception as exc:
            c["invalid_json"] += 1
            issue(comp, match_id, "invalid_json", str(exc))
            continue
        if raw.get("match_id") != match_id:
            c["match_id_mismatch"] += 1
            issue(comp, match_id, "match_id_mismatch", raw.get("match_id"))
        stats = raw.get("raw_player_statistics") or {}
        players = stats.get("players")
        declared = stats.get("player_count")
        if not isinstance(players, list):
            c["no_player_statistics"] += 1
            issue(comp, match_id, "no_player_statistics", "raw_player_statistics.players is absent or not a list")
            continue
        c["matches_with_player_rows"] += 1
        c["player_rows"] += len(players)
        if not isinstance(declared, int) or isinstance(declared, bool):
            c["missing_or_invalid_player_count"] += 1
            issue(comp, match_id, "invalid_player_count", declared)
        elif declared != len(players):
            c["player_count_mismatch"] += 1
            issue(comp, match_id, "player_count_mismatch", {"declared":declared,"rows":len(players)})
        ids, team_ids = [], set()
        missing_id = duplicate_id = missing_minutes = malformed_minutes = zero_minutes = positive_minutes = 0
        for row in players:
            player = row.get("player") or {}
            pid = player.get("id")
            if not pid:
                missing_id += 1
            else:
                ids.append(pid)
            team = row.get("team") or {}
            if team.get("id"):
                team_ids.add(team["id"])
            minute_stats = [s for s in (row.get("statistics") or []) if s.get("id") == "MATCH_MINUTES_PLAYED"]
            if len(minute_stats) != 1 or minute_stats[0].get("value") is None:
                missing_minutes += 1
                continue
            value = minute_stats[0].get("numeric_value")
            if value is None:
                try:
                    value = float(str(minute_stats[0].get("value")).replace(",", "."))
                except (TypeError, ValueError):
                    malformed_minutes += 1
                    continue
            if isinstance(value, bool) or not isinstance(value, (int,float)) or value < 0:
                malformed_minutes += 1
            elif value == 0:
                zero_minutes += 1
            else:
                positive_minutes += 1
        duplicate_id = len(ids) - len(set(ids))
        c["rows_missing_player_id"] += missing_id
        c["duplicate_player_ids"] += duplicate_id
        c["rows_missing_or_ambiguous_minutes"] += missing_minutes
        c["rows_malformed_minutes"] += malformed_minutes
        c["rows_zero_minutes"] += zero_minutes
        c["rows_positive_minutes"] += positive_minutes
        expected_teams = {((raw.get("raw_match") or {}).get("home") or {}).get("id"),
                          ((raw.get("raw_match") or {}).get("away") or {}).get("id")}
        expected_teams.discard(None)
        if len(expected_teams) == 2 and not expected_teams.issubset(team_ids):
            c["team_coverage_incomplete"] += 1
            issue(comp, match_id, "team_coverage_incomplete", {"expected":sorted(expected_teams),"found":sorted(team_ids)})
        if missing_id:
            issue(comp, match_id, "rows_missing_player_id", missing_id)
        if duplicate_id:
            issue(comp, match_id, "duplicate_player_ids", duplicate_id)
        if missing_minutes:
            issue(comp, match_id, "missing_or_ambiguous_minutes_rows", missing_minutes)
        if malformed_minutes:
            issue(comp, match_id, "malformed_minutes_rows", malformed_minutes)
    report["competitions"][comp] = dict(c)
    totals.update(c)

report["totals"] = dict(totals)
report["issue_count"] = len(report["issues"])
out = Path("flashscore-full-domestic-snapshot-audit.json")
out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"output":str(out),"totals":report["totals"],"competitions":report["competitions"],"issue_count":report["issue_count"]}, ensure_ascii=False, indent=2))
