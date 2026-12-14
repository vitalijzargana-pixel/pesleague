"""Pure Flashscore per-match scorer normalization; no I/O or site writes."""
from __future__ import annotations

from typing import Any


class MatchValidationError(ValueError):
    """Raised when a source match cannot be safely normalized."""


def _integer(value: Any, label: str) -> int:
    if isinstance(value, bool) or value is None:
        raise MatchValidationError(f"{label} is missing or not numeric")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise MatchValidationError(f"{label} is not numeric: {value!r}") from exc
    if not number.is_integer() or number < 0:
        raise MatchValidationError(f"{label} must be a non-negative integer: {value!r}")
    return int(number)


def _stat_value(player_row: dict[str, Any], stat_id: str) -> int:
    stats = player_row.get("statistics")
    if not isinstance(stats, list):
        raise MatchValidationError("player statistics are missing or malformed")
    if any(not isinstance(item, dict) or not item.get("id") for item in stats):
        raise MatchValidationError("statistic row has a missing or invalid ID")
    found = [item for item in stats if item.get("id") == stat_id]
    if len(found) > 1:
        raise MatchValidationError(f"duplicate statistic {stat_id} for one player")
    if not found:
        return 0
    item = found[0]
    value = item.get("numeric_value")
    if value is None:
        value = item.get("value")
    return _integer(value, stat_id)


def normalize_match(
    *, competition: str, season: str, match: dict[str, Any], players: list[dict[str, Any]]
) -> dict[str, Any]:
    """Normalize one completed match and reconcile both team scores.

    GOALS are credited to the player. GOALS_OWN are recorded against the
    player's team but contribute to the opposing team's match score.
    """
    match_id = match.get("id")
    if not match_id:
        raise MatchValidationError("match ID is required")
    home = match.get("home") or {}
    away = match.get("away") or {}
    home_id, away_id = home.get("id"), away.get("id")
    if not home_id or not away_id or home_id == away_id:
        raise MatchValidationError("distinct home and away team IDs are required")
    home_score = _integer(match.get("home_score"), "home_score")
    away_score = _integer(match.get("away_score"), "away_score")

    credited = {home_id: 0, away_id: 0}
    own = {home_id: 0, away_id: 0}
    player_goals: list[dict[str, Any]] = []
    seen_player_team: dict[str, str] = {}

    if not isinstance(players, list) or not players:
        raise MatchValidationError("player statistics response is empty")

    for row in players:
        player = row.get("player") or {}
        team = row.get("team") or {}
        player_id, team_id = player.get("id"), team.get("id")
        if not player_id or team_id not in (home_id, away_id):
            raise MatchValidationError("player/team identity is missing or outside the match")
        if player_id in seen_player_team:
            previous_team = seen_player_team[player_id]
            if previous_team != team_id:
                raise MatchValidationError(f"player {player_id} appears for multiple teams")
            raise MatchValidationError(f"duplicate player row for {player_id}")
        seen_player_team[player_id] = team_id

        goals = _stat_value(row, "GOALS")
        own_goals = _stat_value(row, "GOALS_OWN")
        credited[team_id] += goals
        own[team_id] += own_goals
        if goals:
            player_goals.append({
                "player_id": player_id,
                "player_name": player.get("name"),
                "team_id": team_id,
                "team_name": team.get("name"),
                "goals": goals,
            })

    # Own goals recorded for a defending team add to the opponent's score.
    calculated_home = credited[home_id] + own[away_id]
    calculated_away = credited[away_id] + own[home_id]
    if calculated_home != home_score or calculated_away != away_score:
        raise MatchValidationError(
            "score mismatch: "
            f"home {calculated_home}/{home_score}, away {calculated_away}/{away_score}"
        )

    return {
        "competition": competition,
        "season": season,
        "match_id": str(match_id),
        "round_label": match.get("round"),
        "date": match.get("date"),
        "home_team_id": home_id,
        "away_team_id": away_id,
        "home_score": home_score,
        "away_score": away_score,
        "player_goals": sorted(player_goals, key=lambda item: item["player_id"]),
        "credited_goals_by_team": credited,
        "own_goals_by_defending_team": own,
        "validation": "score_reconciled",
        "source": "flashscore",
    }


def choose_match_contribution(
    flashscore: dict[str, Any] | None, screenshot: dict[str, Any] | None
) -> dict[str, Any]:
    """Choose one complete match contribution; never merge the two sources."""
    if screenshot and screenshot.get("status") == "manual_verified":
        if not screenshot.get("match_id") or not isinstance(screenshot.get("player_goals"), list):
            raise MatchValidationError("verified screenshot record is incomplete")
        return {**screenshot, "source": "screenshot"}
    if flashscore is None:
        raise MatchValidationError("no validated Flashscore or verified screenshot contribution")
    return flashscore
