import argparse
import copy
import json
from pathlib import Path


def _round_number(snapshot):
    round_data = snapshot.get("round") or {}
    return int(round_data.get("round_number") or snapshot.get("round_number") or 0)


def _normalized_name(value):
    return "".join(char for char in str(value or "").casefold() if char.isalnum())


def _match_core(source):
    return tuple(source.get(key) for key in (
        "match_id", "round_number", "home_team_id", "away_team_id",
        "home_team_name", "away_team_name", "home_score", "away_score",
    ))


def _scorer_key(row):
    team_keys = tuple(sorted(
        str(team.get("team_id") or team.get("team_name") or "")
        for team in row.get("teams", [])
    ))
    player = str(row.get("player_id") or _normalized_name(row.get("player_name")))
    match_ids = tuple(sorted(map(str, row.get("matches_played_match_ids") or [])))
    return player, team_keys, match_ids


def _game_key(game):
    return tuple(sorted((
        _normalized_name(game.get("home")),
        _normalized_name(game.get("away")),
    )))


def _merge_manual_block(target, previous, name):
    if not isinstance(previous, dict):
        if name in target and target[name] != previous:
            raise ValueError(f"Conflicting manual override block: {name}")
        target.setdefault(name, copy.deepcopy(previous))
        return

    block = target.setdefault(name, {})
    if not isinstance(block, dict):
        raise ValueError(f"Invalid manual override block: {name}")
    for key, value in previous.items():
        if key != "games":
            if key in block and block[key] != value:
                raise ValueError(f"Conflicting manual override value: {name}.{key}")
            block.setdefault(key, copy.deepcopy(value))
            continue

        games = block.setdefault("games", [])
        if not isinstance(games, list) or not isinstance(value, list):
            raise ValueError(f"Invalid manual games list: {name}")
        known_games = {_game_key(game) for game in games}
        for game in value:
            key = _game_key(game)
            if key not in known_games:
                games.append(copy.deepcopy(game))
                known_games.add(key)


def merge_manual_overrides(generated, previous, selected_round=None):
    """Keep confirmed screenshot overlays while retaining freshly generated base statistics."""
    merged = copy.deepcopy(generated)
    if not previous:
        return merged

    for key in ("competition", "season"):
        if generated.get(key) != previous.get(key):
            raise ValueError(f"Snapshot {key} mismatch")
    snapshot_round = selected_round or _round_number(generated) or _round_number(previous)
    if _round_number(generated) and _round_number(previous) \
            and _round_number(generated) != _round_number(previous):
        raise ValueError("Snapshot round mismatch")

    sources = merged.setdefault("match_sources", [])
    if not isinstance(sources, list):
        raise ValueError("Invalid generated match_sources")
    source_positions = {
        str(source.get("match_id")): index
        for index, source in enumerate(sources)
        if source.get("match_id")
    }
    preexisting_generated_source_ids = set(source_positions)
    previous_screenshots = [
        source for source in previous.get("match_sources", [])
        if source.get("source") == "screenshot"
    ]
    previous_screenshot_ids = set()
    newly_added_sources = []

    for source in previous_screenshots:
        match_id = str(source.get("match_id") or "")
        if not match_id:
            raise ValueError("Screenshot match source has no match_id")
        if match_id in previous_screenshot_ids:
            raise ValueError(f"Duplicate prior screenshot match source: {match_id}")
        previous_screenshot_ids.add(match_id)
        if match_id in source_positions:
            index = source_positions[match_id]
            current = sources[index]
            if _match_core(current) != _match_core(source):
                raise ValueError(f"Conflicting generated and screenshot result: {match_id}")
            sources[index] = copy.deepcopy(source)
        else:
            source_positions[match_id] = len(sources)
            sources.append(copy.deepcopy(source))
            newly_added_sources.append(source)

    scorer_ids_by_player_team = {}
    for row in merged.get("scorers", []):
        identity = (
            str(row.get("player_id") or _normalized_name(row.get("player_name"))),
            tuple(sorted(
                _normalized_name(team.get("team_name"))
                for team in row.get("teams", [])
            )),
        )
        scorer_ids_by_player_team.setdefault(identity, set()).update(
            map(str, row.get("matches_played_match_ids") or [])
        )

    manual_goals_to_add = 0
    for name, value in previous.items():
        if not name.startswith("manual_user_round"):
            continue
        if not name.endswith("_scorers"):
            _merge_manual_block(merged, value, name)
            continue

        if not isinstance(value, list):
            raise ValueError(f"Invalid manual scorer rows: {name}")
        rows = merged.setdefault(name, [])
        if not isinstance(rows, list):
            raise ValueError(f"Invalid generated manual scorer rows: {name}")
        row_positions = {_scorer_key(row): index for index, row in enumerate(rows)}
        for row in value:
            key = _scorer_key(row)
            match_ids = set(map(str, row.get("matches_played_match_ids") or []))
            existing_index = row_positions.get(key)
            if existing_index is not None:
                if rows[existing_index] != row:
                    raise ValueError(f"Conflicting manual scorer row in {name}")
                continue

            if match_ids:
                team_names = tuple(sorted(
                    _normalized_name(team.get("team_name"))
                    for team in row.get("teams", [])
                ))
                player = str(row.get("player_id") or _normalized_name(row.get("player_name")))
                applied_ids = scorer_ids_by_player_team.get((player, team_names), set())
                overlap = match_ids & preexisting_generated_source_ids
                if overlap and not match_ids.issubset(applied_ids):
                    raise ValueError(
                        "Manual scorer match is present in generated sources but not "
                        f"fully represented in scorer statistics: {sorted(overlap)}"
                    )
                if not overlap:
                    manual_goals_to_add += int(row.get("goals") or 0)

            row_positions[key] = len(rows)
            rows.append(copy.deepcopy(row))

    old_replaced_ids = list(merged.get("screenshot_replaced_match_ids") or [])
    prior_replaced_ids = list(previous.get("screenshot_replaced_match_ids") or [])
    merged["screenshot_replaced_match_ids"] = list(dict.fromkeys(
        list(map(str, old_replaced_ids))
        + list(map(str, prior_replaced_ids))
        + sorted(previous_screenshot_ids)
    ))

    applicable_new_sources = [
        source for source in newly_added_sources
        if int(source.get("round_number") or 0) <= snapshot_round
    ]
    merged["completed_matches_in_scope"] = (
        int(merged.get("completed_matches_in_scope") or 0)
        + len(applicable_new_sources)
    )
    merged["selected_round_completed_matches"] = (
        int(merged.get("selected_round_completed_matches") or 0)
        + sum(1 for source in applicable_new_sources
              if int(source.get("round_number") or 0) == snapshot_round)
    )
    merged["goals_total"] = int(merged.get("goals_total") or 0) + manual_goals_to_add
    return merged


def merge_snapshot_tree(generated_root, target_root):
    generated_root = Path(generated_root)
    target_root = Path(target_root)
    snapshots = sorted(generated_root.glob("*/2026-2027/rounds/round-*.json"))
    if not snapshots:
        raise ValueError(f"No generated snapshots found under {generated_root}")

    for generated_path in snapshots:
        relative = generated_path.relative_to(generated_root)
        target_path = target_root / relative
        generated = json.loads(generated_path.read_text(encoding="utf-8"))
        previous = (
            json.loads(target_path.read_text(encoding="utf-8"))
            if target_path.exists() else None
        )
        selected_round = int(generated_path.stem.rsplit("-", 1)[1])
        merged = merge_manual_overrides(generated, previous, selected_round)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(
            json.dumps(merged, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )


def main():
    parser = argparse.ArgumentParser(
        description="Preserve screenshot-confirmed manual scorer entries in generated snapshots."
    )
    parser.add_argument("--generated-root", required=True)
    parser.add_argument("--target-root", required=True)
    args = parser.parse_args()
    merge_snapshot_tree(args.generated_root, args.target_root)


if __name__ == "__main__":
    main()
