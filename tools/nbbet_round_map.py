#!/usr/bin/env python3
"""Read-only NB-Bet collector for PESLEAGUE HUB 2026/27.

This script only creates nbbet-import-preview.json. It never edits index.html,
season data, or any remote PESLEAGUE records.
"""
import json
import os
import re
import time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

LEAGUES = {
    "EPL": "https://nb-bet.com/Tournaments/5-Angliya-Premer-Liga-statistika-turnira",
    "LaLiga": "https://nb-bet.com/Tournaments/2-Ispaniya-Primera-statistika-turnira",
    "Serie A": "https://nb-bet.com/Tournaments/4-Italiya-Seriya-A-statistika-turnira",
    "Ligue 1": "https://nb-bet.com/Tournaments/10-Frantsiya-Liga-1-statistika-turnira",
    "Champions League": "https://nb-bet.com/Tournaments/45-Evropa-Liga-Chempionov-statistika-turnira",
}
API_BASE = "https://app.nb-bet.com/v1/"
MAX_PAGES = 30
TIMEOUT = 40
SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "Mozilla/5.0 (compatible; PESLEAGUE-HUB-readonly-import/1.0)",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ru",
})

def event_id(item):
    slug = str(item.get("3") or "")
    match = re.match(r"^(\d+)", slug)
    return match.group(1) if match else None

def compact(item, competition, list_type):
    slug = str(item.get("3") or "")
    stamp = item.get("4")
    date_utc = None
    if isinstance(stamp, (int, float)):
        date_utc = datetime.fromtimestamp(stamp / 1000, tz=timezone.utc).isoformat()
    return {
        "event_id": event_id(item),
        "event_slug": slug,
        "competition": competition,
        "source_list": list_type,
        "date_unix_ms": stamp,
        "date_utc": date_utc,
        "home_team": item.get("7"),
        "home_score": item.get("10"),
        "away_team": item.get("15"),
        "away_score": item.get("18"),
        "source_status": "pending_detail_check",
        "event_status": None,
        "detail_http_status": None,
        "detail_error": None,
        "import_eligible": False,
    }

def fetch_json(url, referer, api_token):
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ru",
        "Authorization": api_token,
        "Timezone-Offset": "-120",
        "Origin": "https://nb-bet.com",
        "Referer": referer,
    }
    response = SESSION.get(url, headers=headers, timeout=TIMEOUT)
    response.raise_for_status()
    body = response.json()
    if not isinstance(body, dict):
        raise RuntimeError(f"Unexpected JSON root at {url}")
    return body

def fetch_list(competition, kind, season_id, cursor, referer, api_token):
    # Frontend-confirmed list selectors: 19=RESULTS, 20=FIXTURES.
    if cursor in (None, "", 0, "0"):
        return [], {"complete": False, "reason": "initial_cursor_missing", "pages": 0}
    seen_cursors, seen_ids = set(), set()
    records, pages = [], []
    current = str(cursor)
    complete, reason = False, "max_pages_reached"
    for page_no in range(1, MAX_PAGES + 1):
        if current in seen_cursors:
            reason = "repeated_cursor"
            break
        seen_cursors.add(current)
        path = f"soccer-league-matches/{kind}/{season_id}/0/{current}"
        url = urljoin(API_BASE, path)
        body = fetch_json(url, referer, api_token)
        data = body.get("data") if isinstance(body.get("data"), dict) else {}
        matches = data.get("matches")
        next_cursor = data.get("lastMatchId")
        if not isinstance(matches, list):
            raise RuntimeError(f"Missing data.matches for {competition} type={kind}")
        page_ids = []
        before_count = len(seen_ids)
        for item in matches:
            if not isinstance(item, dict):
                continue
            row = compact(item, competition, "results" if kind == 19 else "fixtures")
            if not row["event_id"]:
                continue
            page_ids.append(row["event_id"])
            if row["event_id"] not in seen_ids:
                seen_ids.add(row["event_id"])
                records.append(row)
        pages.append({
            "page": page_no, "http_status": 200,
            "record_count": len(matches),
            "unique_ids_added": len(seen_ids) - before_count,
            "next_last_match_id": next_cursor,
        })
        if next_cursor in (None, "", 0, "0"):
            complete, reason = True, "server_end_of_list"
            break
        if not matches:
            complete, reason = False, "empty_page_with_cursor"
            break
        current = str(next_cursor)
    return records, {
        "complete": complete, "reason": reason, "pages": len(pages),
        "unique_records": len(records), "page_log": pages,
    }

def verify_event(row, referer, api_token):
    """Fetch event detail and read authoritative match STATUS (field 11)."""
    params = [row["event_slug"], "50", "12", "true", "false", "true", "false", "true", "true"]
    url = urljoin(API_BASE, "soccer/events/page/" + "/".join(params))
    headers = {
        "Accept": "application/json, text/plain, */*", "Accept-Language": "ru",
        "Authorization": api_token, "Timezone-Offset": "-120",
        "Origin": "https://nb-bet.com", "Referer": referer,
    }
    try:
        response = None
        for attempt in range(5):
            response = requests.get(url, headers=headers, timeout=TIMEOUT)
            row["detail_http_status"] = response.status_code
            if response.status_code not in (429, 503) or attempt == 4:
                break
            time.sleep(1.5 * (attempt + 1))
        response.raise_for_status()
        body = response.json()
        time.sleep(0.25)
        root = body.get("data", {}) if isinstance(body, dict) else {}
        payload = root.get("data", root) if isinstance(root, dict) else {}
        match = payload.get("match") if isinstance(payload, dict) else None
        status = match.get("11") if isinstance(match, dict) else None
        row["event_status"] = status
        if status == 3: row["source_status"] = "finished_verified"
        elif status == 1: row["source_status"] = "scheduled_verified"
        elif status is not None: row["source_status"] = "non_finished_status_" + str(status)
        else:
            row["source_status"] = "detail_status_missing"
            row["detail_error"] = "match_status_field_11_missing"
    except Exception as exc:
        row["source_status"] = "detail_check_failed"
        row["detail_error"] = type(exc).__name__ + ": " + str(exc)[:240]
    # Eligibility stays disabled until mapping and manual-protection review.
    row["import_eligible"] = False
    return row

def verify_competition_records(competition, referer, api_token):
    rows = list(competition.get("results", []))
    for row in competition.get("fixtures", []):
        row["source_status"] = "schedule_only_not_checked"
    if not rows:
        competition["detail_verification"] = {"checked_results": 0, "finished": 0, "scheduled": 0, "failed": 0}
        return
    finished = scheduled = failed = 0
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(verify_event, row, referer, api_token) for row in rows]
        for future in as_completed(futures):
            row = future.result()
            if row["event_status"] == 3: finished += 1
            elif row["event_status"] == 1: scheduled += 1
            if row["detail_error"] or row["detail_http_status"] != 200: failed += 1
    competition["detail_verification"] = {
        "checked_results": len(rows), "finished": finished, "scheduled": scheduled,
        "failed": failed, "all_checked": failed == 0, "eligibility_enabled": False,
        "status_field": "event detail match.11",
    }
def inspect_competition(name, page_url):
    response = SESSION.get(page_url, timeout=TIMEOUT)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    tag = soup.find("script", id="__NEXT_DATA__")
    if not tag or not tag.string:
        raise RuntimeError(f"{name}: __NEXT_DATA__ missing")
    next_data = json.loads(tag.string)
    state = next_data.get("props", {}).get("initialState", {})
    league = state.get("pageSoccerLeague", {}).get("league", {})
    season_id = league.get("26")
    page_props = next_data.get("props", {}).get("pageProps", {})
    page_user = page_props.get("user") or state.get("user") or {}
    page_token = page_user.get("token", "") if isinstance(page_user, dict) else ""
    if not isinstance(page_token, str):
        page_token = ""
    # Match the validated frontend/diagnostic auth flow; never emit the token.
    api_token = os.environ.get("NB_BET_AUTHORIZATION", "").strip() or page_token
    if not api_token:
        raise RuntimeError(f"{name}: NB-Bet authorization token is unavailable")
    if not season_id:
        raise RuntimeError(f"{name}: season ID missing")
    initial_results = league.get("19") if isinstance(league.get("19"), list) else []
    initial_fixtures = league.get("20") if isinstance(league.get("20"), list) else []
    all_records = {"results": {}, "fixtures": {}}
    for list_name, kind, initial, cursor_key in (
        ("results", 19, initial_results, "27"),
        ("fixtures", 20, initial_fixtures, "28"),
    ):
        for item in initial:
            if isinstance(item, dict):
                row = compact(item, name, list_name)
                if row["event_id"]:
                    all_records[list_name][row["event_id"]] = row
        extra, pagination = fetch_list(name, kind, season_id, league.get(cursor_key), response.url, api_token)
        for row in extra:
            all_records[list_name].setdefault(row["event_id"], row)
        pagination["initial_html_records"] = len(initial)
        pagination["combined_unique_records"] = len(all_records[list_name])
        pagination["season_id"] = season_id
        if list_name == "results" and isinstance(league.get("4"), int):
            pagination["reported_match_count"] = league.get("4")
            if len(all_records[list_name]) != league.get("4"):
                pagination["complete"] = False
                pagination["reason"] = "reported_count_mismatch"
        all_records[list_name + "_pagination"] = pagination

    # Do not infer completion from score presence or from list membership.
    # Event detail STATUS=3 must be checked before a later write integration.
    return {
        "competition": name,
        "season_id": season_id,
        "page_http_status": response.status_code,
        "reported_match_count": league.get("4"),
        "results_pagination": all_records.pop("results_pagination"),
        "fixtures_pagination": all_records.pop("fixtures_pagination"),
        "results": list(all_records["results"].values()),
        "fixtures": list(all_records["fixtures"].values()),
        "_referer": response.url,
        "_api_token": api_token,
    }

def main():
    report = {
        "source": "NB-Bet",
        "target_season": "2026/2027",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": "READ_ONLY_PREVIEW",
        "safety": {
            "writes_to_pesleague": False,
            "manual_results_overwritten": False,
            "automatic_import_enabled": False,
            "completion_rule": "Do not import until event-detail STATUS=3 is verified.",
            "manual_protection_rule": "Any existing record marked manual or verified is immutable to automated updates.",
        },
        "competitions": [],
        "errors": [],
    }
    for name, url in LEAGUES.items():
        try:
            report["competitions"].append(inspect_competition(name, url))
        except Exception as exc:
            report["errors"].append({"competition": name, "error": f"{type(exc).__name__}: {exc}"})
    # Check every event against the detail endpoint. Credentials stay in memory.
    for competition in report["competitions"]:
        referer = competition.pop("_referer", "")
        api_token = competition.pop("_api_token", "")
        verify_competition_records(competition, referer, api_token)

    output = Path("nbbet-import-preview.json")
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    totals = {
        "competitions_ok": len(report["competitions"]),
        "errors": len(report["errors"]),
        "results": sum(len(x["results"]) for x in report["competitions"]),
        "fixtures": sum(len(x["fixtures"]) for x in report["competitions"]),
        "detail_checked_results": sum(x.get("detail_verification", {}).get("checked_results", 0) for x in report["competitions"]),
        "detail_failed": sum(x.get("detail_verification", {}).get("failed", 0) for x in report["competitions"]),
        "complete_fixture_lists": sum(bool(x["fixtures_pagination"]["complete"]) for x in report["competitions"]),
    }
    print(json.dumps(totals, ensure_ascii=False))
    if report["errors"] or len(report["competitions"]) != len(LEAGUES):
        raise SystemExit("Preview is partial; inspect errors in artifact before proceeding.")

if __name__ == "__main__":
    main()
