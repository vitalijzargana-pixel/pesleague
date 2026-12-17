"""Build cumulative, provenance-preserving scorer snapshots for one selected round."""
import argparse, json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import re


OWNED_TEAMS = {
    "epl": {"Manchester City", "Liverpool"},
    "laliga": {"Barcelona", "Real Madrid"},
    "serie-a": {"Inter", "Inter Milan", "Milan"},
    "ligue-1": {"Paris Saint-Germain", "Paris SG", "PSG", "Lyon", "Olympique Lyonnais"},
}


def _team_key(value):
    return re.sub(r"[^a-z0-9]", "", str(value or "").casefold())


class RoundBuildError(ValueError):
    pass


def _goals(value):
    if isinstance(value, bool) or value is None:
        raise RoundBuildError("goal count must be a non-negative integer")
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise RoundBuildError(f"invalid goal count: {value!r}") from exc
    if not numeric.is_integer() or numeric < 0:
        raise RoundBuildError(f"invalid goal count: {value!r}")
    return int(numeric)


def _screenshot_rows(record, competition, season, match_id, home_id, away_id):
    if (record.get("status") != "manual_verified"
            or record.get("competition") != competition
            or record.get("season") != season
            or str(record.get("match_id")) != match_id):
        raise RoundBuildError("verified screenshot identity/status mismatch")
    if {str(x) for x in record.get("covered_team_ids", [])} != {home_id, away_id}:
        raise RoundBuildError("screenshot must explicitly cover both teams")
    rows = record.get("player_goals")
    if not isinstance(rows, list):
        raise RoundBuildError("screenshot player_goals must be a list")
    result = []
    for row in rows:
        if not isinstance(row, dict):
            raise RoundBuildError("screenshot scorer row must be an object")
        pid, name, team = row.get("player_id"), row.get("player_name"), str(row.get("team_id") or "")
        count = _goals(row.get("goals"))
        if not pid or not name or team not in {home_id, away_id} or count < 1:
            raise RoundBuildError("screenshot scorers require reviewed player_id, name, team_id and positive goals")
        result.append({"player_id": str(pid), "player_name": str(name),
                       "team_id": team, "team_name": str(row.get("team_name") or ""),
                       "goals": count})
    return result


def build_round_snapshot(*, competition, season, selected_round, index,
                         raw_snapshots, screenshot_records=None):
    if index.get("competition") != competition or index.get("season") != season:
        raise RoundBuildError("index competition/season mismatch")
    stage, number = selected_round.get("stage"), selected_round.get("round_number")
    if stage not in ({"league_phase"} if competition == "ucl" else {"regular"}):
        raise RoundBuildError("selected round has an invalid competition stage")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise RoundBuildError("selected round must be a positive integer")
    screenshots = screenshot_records or {}
    matches, scorers = [], {}
    for mid, entry in (index.get("matches") or {}).items():
        ri = entry.get("round") or {}
        if entry.get("state") != "validated" or ri.get("stage") != stage:
            continue
        rn = ri.get("round_number")
        if not isinstance(rn, int) or rn > number:
            continue
        raw = raw_snapshots.get(str(mid))
        if not isinstance(raw, dict):
            raise RoundBuildError(f"missing raw snapshot for {mid}")
        raw_round = raw.get("round") or {}
        if (raw.get("competition") != competition or raw.get("season") != season
                or str(raw.get("match_id")) != str(mid)
                or raw.get("snapshot_sha256") != entry.get("snapshot_sha256")
                or raw_round.get("stage") != stage
                or raw_round.get("round_number") != rn):
            raise RoundBuildError(f"raw snapshot identity/hash/round mismatch for {mid}")
        norm = raw.get("normalized") or {}
        if norm.get("validation") != "score_reconciled":
            raise RoundBuildError(f"match {mid} is not score-reconciled")
        home, away = str(norm.get("home_team_id")), str(norm.get("away_team_id"))
        manual = screenshots.get(str(mid))
        home_score, away_score = norm.get("home_score"), norm.get("away_score")
        raw_match = raw.get("raw_match") or {}
        home_name = str((raw_match.get("home") or {}).get("name") or "")
        away_name = str((raw_match.get("away") or {}).get("name") or "")
        match_date = norm.get("date") or entry.get("date")
        # Fixtures involving a user-controlled club are not public-data fixtures.
        # Keep them out of Flashscore scorer totals until a verified manual
        # screenshot replaces the complete match for both teams.
        owned_names = {_team_key(x) for x in OWNED_TEAMS.get(competition, set())}
        fixture_has_owned_team = (
            _team_key(home_name) in owned_names or _team_key(away_name) in owned_names
        )
        if fixture_has_owned_team and not (manual and manual.get("status") == "manual_verified"):
            continue
        if manual and manual.get("status") == "manual_verified":
            manual_home, manual_away = str(manual.get("home_team_id") or ""), str(manual.get("away_team_id") or "")
            if not manual_home or not manual_away or {manual_home, manual_away} != {home, away}:
                raise RoundBuildError(f"screenshot home/away team IDs mismatch for {mid}")
            if manual.get("home_score") is None or manual.get("away_score") is None:
                raise RoundBuildError(f"verified screenshot is missing its final score for {mid}")
            home, away = manual_home, manual_away
            home_score, away_score = _goals(manual.get("home_score")), _goals(manual.get("away_score"))
            home_name = str(manual.get("home") or home_name)
            away_name = str(manual.get("away") or away_name)
            match_date = str(manual.get("date") or match_date)
            goals, source = _screenshot_rows(manual, competition, season, str(mid), home, away), "screenshot"
            appearance_minutes = {str(goal["player_id"]): 1 for goal in goals}
            appearance_data_complete = False
        else:
            goals, source = norm.get("player_goals"), "flashscore"
            raw_appearances = raw.get("appearances")
            appearance_minutes = {}
            appearance_data_complete = False
            if isinstance(raw_appearances, list):
                for appearance in raw_appearances:
                    if not isinstance(appearance, dict) or not appearance.get("player_id"):
                        raise RoundBuildError(f"malformed appearance row for {mid}")
                    minutes = appearance.get("minutes")
                    if minutes is not None and (isinstance(minutes, bool) or not isinstance(minutes, int) or minutes < 0):
                        raise RoundBuildError(f"invalid MATCH_MINUTES_PLAYED for {mid}")
                    pid = str(appearance["player_id"])
                    if pid in appearance_minutes:
                        raise RoundBuildError(f"duplicate appearance row for {pid} in {mid}")
                    appearance_minutes[pid] = minutes
                stats = raw.get("raw_player_statistics") or {}
                source_players = stats.get("players") or []
                player_ids = [str(((p.get("player") or {}).get("id") or "")) for p in source_players if isinstance(p, dict)]
                source_team_ids = {str(((p.get("team") or {}).get("id") or "")) for p in source_players if isinstance(p, dict)}
                expected_count = stats.get("player_count")
                home_id, away_id = str(norm.get("home_team_id")), str(norm.get("away_team_id"))
                appearance_data_complete = (
                    isinstance(expected_count, int) and not isinstance(expected_count, bool)
                    and expected_count == len(source_players) == len(appearance_minutes)
                    and len(player_ids) == len(source_players)
                    and all(player_ids) and len(set(player_ids)) == len(player_ids)
                    and source_team_ids == {home_id, away_id}
                    and all(minutes is not None for minutes in appearance_minutes.values())
                )
        if not isinstance(goals, list):
            raise RoundBuildError(f"scorer rows malformed for {mid}")
        matches.append({"match_id": str(mid), "round_number": rn,
                        "date": match_date, "source": source,
                        "snapshot_sha256": entry.get("snapshot_sha256"),
                        "home_team_id": home, "away_team_id": away,
                        "home_team_name": home_name, "away_team_name": away_name,
                        "home_score": home_score, "away_score": away_score,
                        "player_goals": goals, "appearance_minutes": appearance_minutes,
                        "appearance_data_complete": appearance_data_complete})
    matches.sort(key=lambda m: (m["round_number"], str(m.get("date") or ""), m["match_id"]))
    for match in matches:
        for goal in match["player_goals"]:
            pid, team, name = str(goal.get("player_id") or ""), str(goal.get("team_id") or ""), str(goal.get("player_name") or "")
            count = _goals(goal.get("goals"))
            if not pid or not team or not name or count < 1:
                raise RoundBuildError(f"invalid scorer row in {match['match_id']}")
            item = scorers.setdefault(pid, {"player_id": pid, "player_name": name,
                                            "goals": 0, "team_totals": {}})
            item["player_name"], item["goals"] = name, item["goals"] + count
            club = item["team_totals"].setdefault(team, {"team_id": team,
                            "team_name": str(goal.get("team_name") or ""), "goals": 0})
            club["goals"] += count
            if goal.get("team_name"):
                club["team_name"] = str(goal["team_name"])
    rows = []
    for item in scorers.values():
        clubs = sorted(item["team_totals"].values(), key=lambda x: x["team_id"])
        rows.append({"player_id": item["player_id"], "player_name": item["player_name"],
                     "goals": item["goals"], "team_ids": [x["team_id"] for x in clubs],
                     "teams": clubs, "team_name": clubs[0]["team_name"] if len(clubs) == 1 else "Multiple teams"})
    # PESLEAGUE proxy: owned-club scorers get that club's completed fixture
    # count; opponents scoring against an owned club get one per distinct match.
    owned_names = {_team_key(x) for x in OWNED_TEAMS.get(competition, set())}
    owned_ids = set()
    for match in matches:
        for goal in match["player_goals"]:
            if _team_key(goal.get("team_name")) in owned_names:
                owned_ids.add(str(goal.get("team_id")))
        if _team_key(match.get("home_team_name")) in owned_names:
            owned_ids.add(match["home_team_id"])
        if _team_key(match.get("away_team_name")) in owned_names:
            owned_ids.add(match["away_team_id"])
    owned_fixture_counts = {
        team_id: sum(team_id in {m["home_team_id"], m["away_team_id"]} for m in matches)
        for team_id in owned_ids
    }
    for row in rows:
        player_id = row["player_id"]
        owned_scoring_teams = {
            str(goal.get("team_id")) for match in matches for goal in match["player_goals"]
            if str(goal.get("player_id")) == player_id and str(goal.get("team_id")) in owned_ids
        }
        if owned_scoring_teams:
            row["matches_played"] = max(owned_fixture_counts.get(team_id, 0) for team_id in owned_scoring_teams)
            row["matches_played_complete"] = True
            row["matches_played_rule"] = "owned_team_fixture_count"
            continue
        opponent_fixture_ids = {
            match["match_id"] for match in matches
            if owned_ids.intersection({match["home_team_id"], match["away_team_id"]})
            and any(str(goal.get("player_id")) == player_id
                    and str(goal.get("team_id")) not in owned_ids
                    for goal in match["player_goals"])
        }
        if opponent_fixture_ids:
            row["matches_played"] = len(opponent_fixture_ids)
            row["matches_played_complete"] = True
            row["matches_played_rule"] = "opponent_scored_against_owned_team"
        else:
            # Retain evidence-based fallback for other scorer rows.
            player_teams = set(row["team_ids"])
            games, complete, relevant = 0, True, 0
            for match in matches:
                if not player_teams.intersection({match["home_team_id"], match["away_team_id"]}):
                    continue
                relevant += 1
                minutes_by_player = match.get("appearance_minutes")
                if player_id in minutes_by_player:
                    minutes = minutes_by_player[player_id]
                    if minutes is None:
                        complete = False
                    elif minutes > 0:
                        games += 1
                elif match.get("appearance_data_complete"):
                    continue
                else:
                    complete = False
            row["matches_played"] = games if complete and relevant else None
            row["matches_played_complete"] = bool(complete and relevant)
    rows.sort(key=lambda x: (-x["goals"], x["player_name"].casefold(), x["player_id"]))
    return {
        "schema_version": 1, "competition": competition, "season": season,
        "selected_round": {"stage": stage, "round_number": number},
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "aggregation": "cumulative_through_selected_round",
        "completed_matches_in_scope": len(matches),
        "selected_round_completed_matches": sum(m["round_number"] == number for m in matches),
        "goals_total": sum(x["goals"] for x in rows), "scorers": rows,
        "screenshot_replaced_match_ids": [m["match_id"] for m in matches if m["source"] == "screenshot"],
        "match_sources": [{k: m[k] for k in ("match_id", "round_number", "date", "source", "snapshot_sha256", "home_team_id", "away_team_id", "home_team_name", "away_team_name", "home_score", "away_score")} for m in matches],
        "games": None, "games_note": "Omitted until appearance validation is formally approved.",
    }


def build_from_directory(data_root, competition, season, selected_round):
    root = Path(data_root) / competition / season
    index = json.loads((root / "index.json").read_text("utf-8"))
    raw = {}
    stage = "league_phase" if competition == "ucl" else "regular"
    for mid, entry in index.get("matches", {}).items():
        ri = entry.get("round") or {}
        if (entry.get("state") == "validated" and ri.get("stage") == stage
                and isinstance(ri.get("round_number"), int) and ri["round_number"] <= selected_round):
            path = Path(entry["raw_path"])
            if not path.exists():
                path = Path.cwd() / path
            raw[str(mid)] = json.loads(path.read_text("utf-8"))
    manual_path = root / "manual.json"
    manual = json.loads(manual_path.read_text("utf-8")).get("matches", {}) if manual_path.exists() else {}
    stage = "league_phase" if competition == "ucl" else "regular"
    snapshot = build_round_snapshot(competition=competition, season=season,
        selected_round={"stage": stage, "round_number": selected_round},
        index=index, raw_snapshots=raw, screenshot_records=manual)
    key = f"league-phase-round-{selected_round}" if competition == "ucl" else f"round-{selected_round}"
    out = root / "rounds" / f"{key}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = out.with_suffix(".json.tmp")
    temp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", "utf-8")
    temp.replace(out)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=Path("data/top-scorers"))
    parser.add_argument("--competition", required=True, choices=("epl", "laliga", "serie-a", "ligue-1", "ucl"))
    parser.add_argument("--season", default="2026-2027")
    parser.add_argument("--round", type=int, required=True)
    args = parser.parse_args()
    path = build_from_directory(args.data_root, args.competition, args.season, args.round)
    print(json.dumps({"status": "built", "output": str(path)}, ensure_ascii=False))
