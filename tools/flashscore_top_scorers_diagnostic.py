#!/usr/bin/env python3
"""Read-only Flashscore top-scorers coverage diagnostic.

Runs against the local, open-source Flashscore scraper. No account, API key,
or paid service is used. This script only writes a diagnostic JSON artifact.
"""
import json
import os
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
    subprocess.run(
        ["git", "clone", "--depth", "1", "https://github.com/omkarcloud/flashscore-scraper.git", str(SCRAPER_DIR)],
        check=True,
    )
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(SCRAPER_DIR / "requirements.txt")],
        check=True,
    )
    server = subprocess.Popen(
        [sys.executable, "run.py"], cwd=SCRAPER_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT,
    )
    results = {}
    try:
        for _ in range(45):
            try:
                health = requests.get(BASE + "/health", timeout=5)
                if health.ok:
                    break
            except requests.RequestException:
                time.sleep(2)
        else:
            raise RuntimeError("Local Flashscore scraper did not become healthy")

        for name, url in TOURNAMENTS.items():
            item = {"url": url, "http_status": None, "ok": False}
            try:
                response = requests.get(
                    BASE + "/tournaments/top-scorers",
                    params={"tournament": url},
                    timeout=45,
                )
                item["http_status"] = response.status_code
                payload = response.json()
                item["response_keys"] = list(payload) if isinstance(payload, dict) else []
                item["error"] = payload.get("error") if isinstance(payload, dict) else None
                # Keep only a small sample for diagnosis; do not publish full payloads.
                candidates = []
                def walk(value, path="$"):
                    if isinstance(value, dict):
                        if any(k.lower() in {"goals", "goal", "scorer", "top_scorers", "topscorers"} for k in value):
                            candidates.append({"path": path, "keys": list(value)[:30]})
                        for k, v in value.items():
                            if isinstance(v, (dict, list)):
                                walk(v, path + "." + str(k))
                    elif isinstance(value, list):
                        for i, v in enumerate(value[:5]):
                            walk(v, path + f"[{i}]")
                walk(payload)
                item["goal_data_shapes"] = candidates[:15]
                item["sample"] = payload if len(json.dumps(payload, ensure_ascii=False)) < 6000 else {"truncated": True}
                item["ok"] = response.ok and not item["error"]
            except Exception as exc:
                item["error"] = f"{type(exc).__name__}: {exc}"
            results[name] = item
            print(f"{name}: HTTP {item['http_status']} | ok={item['ok']} | error={item.get('error')}")
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()

    out = ROOT / "artifacts" / "flashscore-top-scorers-diagnostic.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "source": "Flashscore via omkarcloud/flashscore-scraper (local self-hosted mode)",
        "season_target": "2026/2027",
        "language_requirement": "English competition and player names",
        "note": "Diagnostic only. Verify season selection and player-name language before production use.",
        "results": results,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    if not any(x["ok"] for x in results.values()):
        raise SystemExit("No competition returned usable top-scorer data; inspect the artifact.")
    if not all(x["ok"] for x in results.values()):
        raise SystemExit("Partial coverage only; inspect the artifact before implementation.")

if __name__ == "__main__":
    main()
