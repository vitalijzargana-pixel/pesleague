#!/usr/bin/env python3
"""Build cumulative scorer snapshots for every round with validated fixtures."""
import json
import re
from pathlib import Path
from top_scorers_round_builder import build_from_directory

ROOT = Path("data/top-scorers")
SEASON = "2026-2027"
COMPETITIONS = ("epl", "laliga", "serie-a", "ligue-1")


def main(data_root=ROOT):
    data_root = Path(data_root)
    summaries = []
    scorer_team_names = set()
    for competition in COMPETITIONS:
        root = data_root / competition / SEASON
        manual_path = root / "manual.json"
        if not manual_path.exists():
            raise SystemExit(f"Missing verified screenshot ledger: {manual_path}")
        manual = json.loads(manual_path.read_text("utf-8"))
        if manual.get("competition") != competition or manual.get("season") != SEASON:
            raise SystemExit(f"Manual ledger identity mismatch: {manual_path}")
        index = json.loads((root / "index.json").read_text("utf-8"))
        rounds = sorted({
            entry["round"]["round_number"]
            for entry in (index.get("matches") or {}).values()
            if entry.get("state") == "validated"
            and entry.get("round", {}).get("stage") == "regular"
            and isinstance(entry.get("round", {}).get("round_number"), int)
        })
        if not rounds:
            raise SystemExit(f"No validated rounds in {root / 'index.json'}")

        league_summary = []
        for round_number in rounds:
            output = build_from_directory(data_root, competition, SEASON, round_number)
            snapshot = json.loads(output.read_text("utf-8"))
            expected = {
                str(mid) for mid, row in (manual.get("matches") or {}).items()
                if row.get("status") == "manual_verified"
                and (index.get("matches", {}).get(str(mid), {}).get("round") or {}).get("round_number", 0) <= round_number
            }
            actual = set(snapshot.get("screenshot_replaced_match_ids") or [])
            if actual != expected:
                raise SystemExit(
                    f"{competition} round {round_number}: screenshot replacements mismatch; "
                    f"expected={sorted(expected)} actual={sorted(actual)}"
                )
            for scorer in snapshot.get("scorers", []):
                scorer_team_names.update(
                    str(team.get("team_name") or "")
                    for team in scorer.get("teams", []) if isinstance(team, dict)
                )
                if "matches_played_rule" in scorer:
                    raise SystemExit(f"{competition} round {round_number}: legacy appearance proxy remains")
                count = scorer.get("matches_played")
                ids = scorer.get("matches_played_match_ids")
                scored = scorer.get("scored_match_minimum")
                if (not isinstance(count, int) or isinstance(count, bool) or count < 1
                        or not isinstance(ids, list) or len(ids) != count or len(set(ids)) != count
                        or not isinstance(scored, int) or isinstance(scored, bool)
                        or count < scored):
                    raise SystemExit(f"{competition} round {round_number}: distinct-match appearance count failed")
            match_ids = [row["match_id"] for row in snapshot.get("match_sources", [])]
            if len(match_ids) != len(set(match_ids)):
                raise SystemExit(f"{competition} round {round_number}: duplicate match IDs")
            screenshot_sources = {
                row["match_id"] for row in snapshot.get("match_sources", [])
                if row.get("source") == "screenshot"
            }
            if screenshot_sources != expected:
                raise SystemExit(f"{competition} round {round_number}: screenshot attribution mismatch")
            if snapshot.get("goals_total") != sum(row["goals"] for row in snapshot.get("scorers", [])):
                raise SystemExit(f"{competition} round {round_number}: goal reconciliation failed")
            league_summary.append({
                "round": round_number, "matches": len(match_ids),
                "screenshot_replacements": len(actual),
                "scorers": len(snapshot.get("scorers", [])),
                "goals_total": snapshot.get("goals_total"),
            })
        summaries.append({"competition": competition, "rounds": league_summary})

    html = Path("index.html").read_text("utf-8")
    def object_body(name):
        match = re.search(rf"const {re.escape(name)}=\{{([\s\S]*?)\n\}};", html)
        if not match:
            raise SystemExit(f"Missing logo map {name} in index.html")
        return match.group(1)
    logo_keys = set(re.findall(r"['\"]([^'\"]+)['\"]\s*:", object_body("ESPN_IDS")))
    override_keys = set(re.findall(r"['\"]([^'\"]+)['\"]\s*:", object_body("LOGO_OVERRIDES")))
    aliases = dict(re.findall(r"['\"]([^'\"]+)['\"]\s*:\s*['\"]([^'\"]+)['\"]", object_body("TEAM_NAME_ALIASES")))
    missing_logos = sorted(
        name for name in scorer_team_names
        if name and name not in logo_keys and name not in override_keys
        and aliases.get(name) not in logo_keys | override_keys
    )
    if missing_logos:
        raise SystemExit(f"Scorer team crest mapping is missing: {', '.join(missing_logos)}")

    print(json.dumps({"status": "validated", "competitions": summaries},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=ROOT,
                        help="Directory containing competition/season/index.json data")
    args = parser.parse_args()
    main(args.data_root)
