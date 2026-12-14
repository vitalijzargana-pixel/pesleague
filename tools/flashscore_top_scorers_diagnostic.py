#!/usr/bin/env python3
"""Read-only Flashscore top-scorers diagnostic; no production data is changed."""
import json
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
SCRAPER_DIR = Path("/tmp/flashscore-scraper")
BASE = "http://127.0.0.1:8000"
TOURNAMENTS = {
    "Premier League": "https://www.flashscore.com/football/england/premier-league/",
    "LaLiga": "https://www.flashscore.com/football/spain/laliga/",
    "Serie A": "https://www.flashscore.com/football/italy/serie-a/",
    "Ligue 1": "https://www.flashscore.com/football/france/ligue-1/",
    "UEFA Champions League": "https://www.flashscore.com/football/europe/champions-league/",
}

def main():
    subprocess.run(["git", "clone", "--depth", "1",
        "https://github.com/omkarcloud/flashscore-scraper.git", str(SCRAPER_DIR)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-r",
        str(SCRAPER_DIR / "requirements.txt")], check=True)
    server = subprocess.Popen([sys.executable, "run.py"], cwd=SCRAPER_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    results = {}
    try:
        for _ in range(45):
            try:
                if requests.get(BASE + "/health", timeout=5).ok:
                    break
            except requests.RequestException:
                time.sleep(2)
        else:
            raise RuntimeError("Local Flashscore scraper did not become healthy")

        for name, url in TOURNAMENTS.items():
            item = {"url": url, "http_status": None, "request_ok": False}
            try:
                response = requests.get(BASE + "/tournaments/top-scorers",
                    params={"tournament": url}, timeout=45)
                item["http_status"] = response.status_code
                payload = response.json()
                item["response_keys"] = list(payload) if isinstance(payload, dict) else []
                item["error"] = payload.get("error") if isinstance(payload, dict) else None
                if isinstance(payload, dict):
                    item["competition_name"] = payload.get("name")
                    item["season_raw"] = payload.get("season")
                    item["count"] = payload.get("count")
                    scorers = payload.get("top_scorers") or []
                    item["scorer_rows"] = len(scorers) if isinstance(scorers, list) else None
                    item["sample_scorers"] = [
                        {k: row.get(k) for k in ("rank", "player", "team", "goals")}
                        for row in scorers[:5] if isinstance(row, dict)
                    ] if isinstance(scorers, list) else []
                    season_text = json.dumps(item["season_raw"], ensure_ascii=False).lower()
                    item["season_2026_27_confirmed"] = (
                        "2026" in season_text and "2027" in season_text
                    )
                    item["english_names_observed"] = bool(item["sample_scorers"]) and all(
                        isinstance(row.get("player"), dict)
                        and isinstance(row["player"].get("name"), str)
                        and row["player"]["name"].strip()
                        and row["player"]["name"].isascii()
                        for row in item["sample_scorers"]
                    )
                item["request_ok"] = response.ok and not item["error"]
            except Exception as exc:
                item["error"] = f"{type(exc).__name__}: {exc}"
            results[name] = item
            print(f"{name}: HTTP {item['http_status']} | request_ok={item['request_ok']} | "
                  f"season_2026_27={item.get('season_2026_27_confirmed')} | "
                  f"english_names={item.get('english_names_observed')}")

    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    out = ROOT / "artifacts" / "flashscore-top-scorers-diagnostic.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    all_requests = all(x.get("request_ok") for x in results.values())
    all_seasons = all(x.get("season_2026_27_confirmed") for x in results.values())
    all_english = all(x.get("english_names_observed") for x in results.values())
    report = {
        "source": "Flashscore via omkarcloud/flashscore-scraper (local self-hosted mode)",
        "season_target": "2026/2027",
        "language_requirement": "English player and competition names",
        "coverage_all_five": all_requests,
        "season_verified_all_five": all_seasons,
        "english_names_verified_all_five": all_english,
        "production_ready": all_requests and all_seasons and all_english,
        "note": "HTTP success alone is not proof of correct season or English output.",
        "results": results,
    }
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not all_requests:
        raise SystemExit("One or more competitions failed to return scorer data.")
    if not all_seasons or not all_english:
        raise SystemExit("Data endpoint responds, but season and/or English-name checks are not verified.")

if __name__ == "__main__":
    main()
