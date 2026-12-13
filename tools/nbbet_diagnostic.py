import json
import os
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

LEAGUES = {
    "EPL": "https://nb-bet.com/Tournaments/5-Angliya-Premer-Liga-statistika-turnira",
    "LaLiga": "https://nb-bet.com/Tournaments/2-Ispaniya-Primera-statistika-turnira",
    "Serie A": "https://nb-bet.com/Tournaments/4-Italiya-Seriya-A-statistika-turnira",
    "Ligue 1": "https://nb-bet.com/Tournaments/10-Frantsiya-Liga-1-statistika-turnira",
    "Champions League": "https://nb-bet.com/Tournaments/45-Evropa-Liga-Chempionov-statistika-turnira",
}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PESLEAGUE-HUB-test/1.0)",
    "Accept-Language": "ru,en;q=0.8",
    "Accept": "application/json, text/plain, */*",
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)

def snippets(text, needles, radius=1800, limit=10):
    found = []
    for needle in needles:
        start = 0
        count = 0
        while count < limit:
            pos = text.find(needle, start)
            if pos < 0:
                break
            item = {"needle": needle, "offset": pos,
                    "text": text[max(0, pos-radius):min(len(text), pos+radius)]}
            if item["text"] not in [x["text"] for x in found]:
                found.append(item)
            start = pos + len(needle)
            count += 1
    return found

def safe_diagnostic_value(value, depth=0):
    """Keep server diagnostics useful while removing secret-like fields."""
    if depth > 5:
        return "<max-depth>"
    sensitive = ("token", "authorization", "cookie", "secret", "password", "credential", "session")
    if isinstance(value, dict):
        safe = {}
        for key, item in list(value.items())[:40]:
            key_text = str(key)
            if any(word in key_text.lower() for word in sensitive):
                safe[key_text] = "<redacted>"
            else:
                safe[key_text] = safe_diagnostic_value(item, depth + 1)
        return safe
    if isinstance(value, list):
        return [safe_diagnostic_value(item, depth + 1) for item in value[:30]]
    if isinstance(value, str):
        return value[:1200]
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return str(value)[:500]


def compact_match_record(item):
    if not isinstance(item, dict):
        return None
    slug = str(item.get("3", ""))
    return {
        "event_id": slug.split("-", 1)[0] if slug else None,
        "event_slug": slug,
        "date_unix_ms": item.get("4"),
        "home_team": item.get("7"),
        "home_score": item.get("10"),
        "away_team": item.get("15"),
        "away_score": item.get("18"),
    }


def find_round_metadata(value, path="$", depth=0, found=None):
    """Collect round/tour/stage-like fields without storing unrelated event payloads."""
    if found is None:
        found = []
    if depth > 7 or len(found) >= 80:
        return found
    key_pattern = re.compile(
        r"(round|tour|game.?week|match.?day|stage|phase|leg|group|season.?part|"
        r"competition.?part|play.?off|qualif|round.?number|number.?of.?round)", re.I
    )
    if isinstance(value, dict):
        for key, item in value.items():
            key_text = str(key)
            child_path = f"{path}.{key_text}"
            if key_pattern.search(key_text):
                found.append({
                    "path": child_path,
                    "value": safe_diagnostic_value(item),
                    "value_type": type(item).__name__,
                })
                if len(found) >= 80:
                    break
            if isinstance(item, (dict, list)):
                find_round_metadata(item, child_path, depth + 1, found)
    elif isinstance(value, list):
        for index, item in enumerate(value[:100]):
            if isinstance(item, (dict, list)):
                find_round_metadata(item, f"{path}[{index}]", depth + 1, found)
    return found


def inspect_league(name, url):
    response = SESSION.get(url, timeout=40)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    next_data_tag = soup.find("script", id="__NEXT_DATA__")
    if not next_data_tag or not next_data_tag.string:
        raise RuntimeError(f"{name}: __NEXT_DATA__ not found")
    next_data = json.loads(next_data_tag.string)
    page_props = next_data.get("props", {}).get("pageProps", {})
    state = next_data.get("props", {}).get("initialState", {})
    # Browser header factory module 33957 reads user.token and Accept-Language.
    # Record only whether a token exists; never persist the token value.
    page_user = page_props.get("user") or state.get("user") or {}
    page_token = page_user.get("token", "") if isinstance(page_user, dict) else ""
    if not isinstance(page_token, str):
        page_token = ""
    # Prefer a freshly rotated token supplied as a GitHub Actions secret.
    # Never print or persist the token value in the diagnostic artifact.
    secret_token = os.environ.get("NB_BET_AUTHORIZATION", "").strip()
    api_token = secret_token or page_token
    token_source = "github_actions_secret" if secret_token else (
        "page_state" if page_token else "none"
    )
    league = state.get("pageSoccerLeague", {}).get("league", {})
    results = league.get("19", []) if isinstance(league, dict) else []
    fixtures = league.get("20", []) if isinstance(league, dict) else []

    all_script_urls = list(dict.fromkeys(
        urljoin(url, tag.get("src"))
        for tag in soup.find_all("script")
        if tag.get("src") and urlparse(urljoin(url, tag.get("src"))).netloc == urlparse(url).netloc
    ))
    # Next.js page chunks for event details are not loaded on tournament pages.
    # Read the public build manifest and add event-route chunks to the inspection set.
    build_id = next_data.get("buildId")
    build_manifest = {"build_id": build_id, "status_code": None, "event_routes": [], "error": None}
    if build_id:
        manifest_url = urljoin(url, f"/_next/static/{build_id}/_buildManifest.js")
        try:
            manifest_response = SESSION.get(manifest_url, timeout=35)
            build_manifest["status_code"] = manifest_response.status_code
            manifest_text = manifest_response.text
            build_manifest["manifest_prefix"] = manifest_text[:60000]
            route_match = re.search(r'"([^"]*(?:soccer|event)[^"]*)":\s*\[([^]]*)\]', manifest_text, re.I)
            if route_match:
                route = route_match.group(1)
                chunk_paths = re.findall(r'"([^"]+\.js)"', route_match.group(2))
                build_manifest["event_routes"].append({"route": route, "chunks": chunk_paths})
                all_script_urls.extend(urljoin(url, "/_next/" + path.lstrip("/")) for path in chunk_paths)
            # Include any manifest route with event/soccer in its key, preserving exact paths.
            # Extract event page chunk paths independently: route keys and filenames contain square brackets.
            direct_event_chunks = re.findall(r'"(static/chunks/[^"]*(?:Events|events)[^"]+\.js)"', manifest_text, re.I)
            if direct_event_chunks:
                build_manifest["event_routes"].append({"route": "direct_event_chunk_paths", "chunks": direct_event_chunks})
                all_script_urls.extend(urljoin(url, "/_next/" + path.lstrip("/")) for path in direct_event_chunks)
            for route, body in re.findall(r'"([^"]*(?:soccer|event)[^"]*)":\s*\[([^]]*)\]', manifest_text, re.I):
                chunk_paths = re.findall(r'"([^"]+\.js)"', body)
                entry = {"route": route, "chunks": chunk_paths}
                if entry not in build_manifest["event_routes"]:
                    build_manifest["event_routes"].append(entry)
                all_script_urls.extend(urljoin(url, "/_next/" + path.lstrip("/")) for path in chunk_paths)
        except Exception as exc:
            build_manifest["error"] = f"{type(exc).__name__}: {exc}"
    all_script_urls = list(dict.fromkeys(all_script_urls))
    js_chunks = []
    for script_url in all_script_urls:
        try:
            js_response = SESSION.get(script_url, timeout=35)
            js_response.raise_for_status()
            js = js_response.text
            if not script_url.endswith(".js"):
                continue
            if any(token in js for token in (
                "lastMatchId", "LAST_MATCH_ID_RESULTS", "LAST_MATCH_ID_FIXTURES",
                "typeOfMatches", "seasonId", "pageSoccerLeague", "soccer-league-matches",
                "pageSoccerEvent", "soccer/events/page", "47706:", "47513:",
                "pageSoccerLiveEvent", "29216:", "LiveEvents", "soccer/events-live",
                "roundNumber", "round_number", "gameweek", "gameWeek", "matchday",
                "matchDay", "tournamentRound", "stageName", "phaseName", "currentRound"
            )):
                is_app = "/_app-" in script_url
                js_chunks.append({
                    "url": script_url,
                    "bytes": len(js_response.content),
                    "page_prefix": js[:10000] if not is_app else None,
                    "full_event_page_js": js if "/pages/Events/" in script_url or "/pages/LiveEvents/" in script_url else None,
                    "full_app_js": js if is_app else None,
                    "pagination_contexts": snippets(
                        js,
                        ["soccer-league-matches", "GET_SOCCER_LEAGUE_MATCHES", "lastMatchId",
                         "LAST_MATCH_ID_RESULTS", "LAST_MATCH_ID_FIXTURES",
                         "40782:", "36848:", "YC:", "GZ:", "w.YC", "w.GZ",
                         "78407:", "interceptors.request.use", "interceptors.response.use",
                         "transformRequest", "transformResponse", "paramsSerializer",
                         "withCredentials", "baseURL", "payload.request",
                         '"Window"', '"Timezone-Offset"', '"Sec-CH-UA"', "window.innerWidth",
                         "window.outerWidth", "screen.width", "devicePixelRatio",
                         '["9"]', "['9']", '["17"]', "['17']", '["10"]', "['10']",
                         '["18"]', "['18']", ".get(9)", ".get(17)", ".get(10)", ".get(18)",
                         "homeTeam", "awayTeam", "homeScore", "awayScore",
                         "isHome", "isAway", "isLive", "isFinished", "matchStatus",
                         "statusId", "eventStatus", "teamStatus", "scoreStatus",
                         "pageSoccerEvent", "soccer/events/page", "47706:", "47513:", "80667:",
                         "STATUS", "LIVE_STATE", "MATCH_STATUS", "EVENT_STATUS",
                         "pageSoccerLiveEvent", "29216:", "soccer/events-live",
                         "LIVE_STATUS", "LiveEvents"],
                        radius=18000 if any(x in js for x in ("36848:", "47706:", "47513:")) else 4200, limit=30
                    ),
                    "transport_contexts": snippets(
                        js,
                        ["axios.create", "baseURL", "payload.request", "withCredentials",
                         "Authorization", "Content-Type", "fetch(", "app.nb-bet.com",
                         "15952:", "83763:", "y0:", "XV:", "78407:",
                         "interceptors.request.use", "interceptors.response.use",
                         "transformRequest", "transformResponse", "paramsSerializer",
                         "withCredentials", '"Window"', '"Timezone-Offset"', '"Sec-CH-UA"',
                         "window.innerWidth", "window.outerWidth", "screen.width",
                         "devicePixelRatio"],
                        radius=2400, limit=12
                    ) if is_app else [],
                    # The page calls a shared header factory before dispatching the
                    # pagination action. Capture its call site and nearby imports.
                    "header_helper_contexts": snippets(
                        js,
                        ["33957:", "Authorization:s||", "Accept-Language", "countryCode", "getHeaders",
                         "Authorization", "headers:", "78407:", "interceptors.request.use",
                         "interceptors.response.use", "withCredentials", "baseURL"],
                        radius=5200, limit=20
                    ),
                })
        except Exception as exc:
            js_chunks.append({"url": script_url, "error": f"{type(exc).__name__}: {exc}"})

    # Capture API base URL and locale-prefix constants from the shared webpack bundle.
    transport_config = []
    for chunk in js_chunks:
        if "/_app-" in chunk.get("url", ""):
            for ctx in chunk.get("transport_contexts", []):
                if ctx.get("needle") in ("15952:", "83763:", "app.nb-bet.com", "y0:", "XV:"):
                    transport_config.append(ctx)

    # Browser axios configuration selects the API origin from Accept-Language:
    # ru -> app.nb-bet.com/v1; ru-kz -> app.nb-bet-kz.com/v1.
    # Probe both supported combinations using the exact browser header factory
    # (Authorization is the raw token, not a Bearer-prefixed value).
    route_match = re.search(r"/Tournaments/(\d+)-", url)
    league_id = route_match.group(1) if route_match else None
    api_origins = [
        {"origin": "https://app.nb-bet.com/v1/", "language": "ru", "label": "ru_main"},
        {"origin": "https://app.nb-bet-kz.com/v1/", "language": "ru-kz", "label": "ru_kz"},
    ]
    page_route_probes = []
    if league_id and isinstance(league, dict):
        page_path = f"/page-soccer-league/{league_id}/{league.get('26')}/0/48/1/1/1"
        for origin in api_origins:
            page_url = urljoin(origin["origin"], page_path.lstrip("/"))
            headers = {
                "Accept": "application/json, text/plain, */*",
                "Accept-Language": origin["language"],
                "Authorization": api_token,
                "Timezone-Offset": "-120",
                "Origin": "https://nb-bet.com",
                "Referer": response.url,
            }
            try:
                page_response = SESSION.get(page_url, headers=headers, timeout=35)
                try:
                    page_body = page_response.json()
                except Exception:
                    page_body = None
                page_data_root = page_body.get("data", {}) if isinstance(page_body, dict) else {}
                page_data = page_data_root.get("league", {}) if isinstance(page_data_root, dict) else {}
                page_results = page_data.get("19", []) if isinstance(page_data, dict) else []
                page_fixtures = page_data.get("20", []) if isinstance(page_data, dict) else []
                page_route_probes.append({
                    "origin_variant": origin["label"],
                    "request_url": page_url,
                    "status_code": page_response.status_code,
                    "response_bytes": len(page_response.content),
                    "json": page_body is not None,
                    "top_level_keys": list(page_body.keys()) if isinstance(page_body, dict) else None,
                    "extra_data": safe_diagnostic_value(page_body.get("extraData")) if isinstance(page_body, dict) and "extraData" in page_body else None,
                    "response_summary": safe_diagnostic_value(page_body) if isinstance(page_body, (dict, list)) else (page_response.text[:1000] if page_response.text else None),
                    "results_count": len(page_results) if isinstance(page_results, list) else None,
                    "fixtures_count": len(page_fixtures) if isinstance(page_fixtures, list) else None,
                })
            except Exception as exc:
                page_route_probes.append({"origin_variant": origin["label"], "error": f"{type(exc).__name__}: {exc}"})

    probes = {}
    for match_type, cursor, label in (
        (19, league.get("27"), "results"),
        (20, league.get("28"), "fixtures"),
    ):
        if cursor is None:
            probes[label] = {"skipped": "No cursor available in initial state"}
            continue
        variant_reports = []
        for origin in api_origins:
            current_cursor = str(cursor)
            pages = []
            seen_cursors = set()
            seen_match_ids = set()
            duplicate_match_ids = []
            total_matches = 0
            terminal_cursor = None
            stop_reason = "max_pages_reached"
            for page_number in range(1, 21):
                if current_cursor in seen_cursors:
                    stop_reason = "repeated_cursor"
                    break
                seen_cursors.add(current_cursor)
                path = f"/soccer-league-matches/{match_type}/{league.get('26')}/0/{current_cursor}"
                api_url = urljoin(origin["origin"], path.lstrip("/"))
                api_headers = {
                    "Accept": "application/json, text/plain, */*",
                    "Accept-Language": origin["language"],
                    "Authorization": api_token,
                    "Timezone-Offset": "-120",
                    "Origin": "https://nb-bet.com",
                    "Referer": response.url,
                }
                try:
                    api_response = SESSION.get(api_url, headers=api_headers, timeout=35)
                    try:
                        body = api_response.json()
                    except Exception:
                        body = None
                    data = body.get("data") if isinstance(body, dict) else None
                    matches = data.get("matches", []) if isinstance(data, dict) else []
                    next_cursor = data.get("lastMatchId") if isinstance(data, dict) else None
                    page_ids = []
                    if isinstance(matches, list):
                        for item in matches:
                            if not isinstance(item, dict):
                                continue
                            event_slug = str(item.get("3", ""))
                            match_id = event_slug.split("-", 1)[0] if event_slug else ""
                            if match_id:
                                page_ids.append(match_id)
                                if match_id in seen_match_ids:
                                    duplicate_match_ids.append(match_id)
                                seen_match_ids.add(match_id)
                    total_matches += len(matches) if isinstance(matches, list) else 0
                    pages.append({
                        "page": page_number,
                        "request_url": api_url,
                        "status_code": api_response.status_code,
                        "response_bytes": len(api_response.content),
                        "json": body is not None,
                        "match_count": len(matches) if isinstance(matches, list) else None,
                        "match_ids": page_ids,
                        "match_records": [compact_match_record(x) for x in matches[:150] if isinstance(x, dict)] if isinstance(matches, list) else [],
                        "next_last_match_id": next_cursor,
                        "first_match_id": page_ids[0] if page_ids else None,
                        "last_match_id": page_ids[-1] if page_ids else None,
                    })
                    if api_response.status_code != 200:
                        stop_reason = "http_error"
                        break
                    if not matches:
                        stop_reason = "empty_page"
                        terminal_cursor = next_cursor
                        break
                    if next_cursor is None:
                        stop_reason = "server_end_of_list"
                        terminal_cursor = None
                        break
                    current_cursor = str(next_cursor)
                except Exception as exc:
                    pages.append({"page": page_number, "error": f"{type(exc).__name__}: {exc}"})
                    stop_reason = "request_error"
                    break
            variant_reports.append({
                "origin_variant": origin["label"],
                "initial_state_cursor": cursor,
                "pages": pages,
                "pages_fetched": len(pages),
                "total_matches_across_pages": total_matches,
                "unique_match_ids": len(seen_match_ids),
                "duplicate_match_ids": sorted(set(duplicate_match_ids)),
                "terminal_cursor": terminal_cursor,
                "stop_reason": stop_reason,
            })
        probes[label] = {"initial_state_cursor": cursor, "variants": variant_reports}

    def match_sample(item):
        return {
            "event_slug": item.get("3"), "date_unix_ms": item.get("4"),
            "home_team": item.get("7"), "home_score": item.get("10"),
            "away_team": item.get("15"), "away_score": item.get("18"),
            "field_keys": sorted(item.keys(), key=lambda value: int(value) if str(value).isdigit() else str(value)),
        }

    def html_list_audit(items):
        if not isinstance(items, list):
            return {"is_list": False, "count": None}
        field_value_counts = {key: {} for key in ("5", "9", "17")}
        for item in items:
            if isinstance(item, dict):
                for key in field_value_counts:
                    value = item.get(key, "<missing>")
                    label = json.dumps(value, ensure_ascii=False, sort_keys=True)
                    field_value_counts[key][label] = field_value_counts[key].get(label, 0) + 1
        ids = []
        for item in items:
            if isinstance(item, dict):
                slug = str(item.get("3", ""))
                event_id = slug.split("-", 1)[0] if slug else ""
                if event_id:
                    ids.append(event_id)
        return {
            "is_list": True,
            "count": len(items),
            "match_ids": ids,
            "match_records": [compact_match_record(x) for x in items if isinstance(x, dict)],
            "unique_field_key_sets": len({
                tuple(sorted(x.keys(), key=str)) for x in items if isinstance(x, dict)
            }),
            "field_value_counts_5_9_17": field_value_counts,
            "first_record": items[0] if items else None,
            "last_record": items[-1] if items else None,
        }

    # Reconcile initial HTML IDs against every API continuation page by event ID.
    reconciliation = {}
    for label in ("results", "fixtures"):
        html_audit = html_list_audit(results if label == "results" else fixtures)
        html_ids = set(html_audit.get("match_ids", []))
        api_variants = probes.get(label, {}).get("variants", [])
        variant_audits = []
        for variant in api_variants:
            api_ids = set()
            for page in variant.get("pages", []):
                api_ids.update(page.get("match_ids", []))
            variant_audits.append({
                "origin_variant": variant.get("origin_variant"),
                "html_count": len(html_ids),
                "api_count": len(api_ids),
                "overlap_count": len(html_ids & api_ids),
                "html_only_count": len(html_ids - api_ids),
                "api_only_count": len(api_ids - html_ids),
                "union_unique_count": len(html_ids | api_ids),
                "html_only_sample": sorted(html_ids - api_ids)[:12],
                "api_only_sample": sorted(api_ids - html_ids)[:12],
                "api_duplicate_ids": variant.get("duplicate_match_ids", []),
            })
        reconciliation[label] = {
            "html_count": len(html_ids),
            "api_variants": variant_audits,
            "status": "reconciled_by_event_id" if variant_audits else "api_continuation_unavailable",
        }

    record_validation = {}
    for label in ("results", "fixtures"):
        html_items = results if label == "results" else fixtures
        records = [compact_match_record(x) for x in html_items if isinstance(x, dict)]
        for variant in probes.get(label, {}).get("variants", [])[:1]:
            for page in variant.get("pages", []):
                records.extend(page.get("match_records", []))
        records = [x for x in records if x and x.get("event_id")]
        ids = [x["event_id"] for x in records]
        timestamps = [x["date_unix_ms"] for x in records if isinstance(x.get("date_unix_ms"), (int, float))]
        teams = sorted({str(x.get(k)) for x in records for k in ("home_team", "away_team") if x.get(k)})
        missing_teams = sum(1 for x in records if not x.get("home_team") or not x.get("away_team"))
        complete_scores = sum(1 for x in records if x.get("home_score") is not None and x.get("away_score") is not None)
        partial_scores = sum(1 for x in records if (x.get("home_score") is None) != (x.get("away_score") is None))
        record_validation[label] = {
            "record_count": len(records),
            "unique_event_ids": len(set(ids)),
            "duplicate_event_ids": sorted({x for x in ids if ids.count(x) > 1}),
            "date_min_utc": min(timestamps) if timestamps else None,
            "date_max_utc": max(timestamps) if timestamps else None,
            "records_with_both_teams": len(records) - missing_teams,
            "records_missing_team_name": missing_teams,
            "records_with_both_scores": complete_scores,
            "records_with_partial_score": partial_scores,
            "records_with_no_score": len(records) - complete_scores - partial_scores,
            "distinct_team_names": teams,
        }

    # Probe the frontend's live-soccer league directory (leagueType=4).
    live_directory_probe = {"request_url": None, "status_code": None, "top_level_keys": None, "payload_keys": None, "sample": None}
    live_event_probes = []
    try:
        live_headers = {
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "ru",
            "Authorization": api_token,
            "Timezone-Offset": "-120",
            "Origin": "https://nb-bet.com",
            "Referer": response.url,
        }
        live_url = urljoin("https://app.nb-bet.com/v1/", "page-soccer-leagues/1/100/true/12/4/true/1/true")
        live_response = SESSION.get(live_url, headers=live_headers, timeout=35)
        live_directory_probe["request_url"] = live_url
        live_directory_probe["status_code"] = live_response.status_code
        try:
            live_body = live_response.json()
        except Exception:
            live_body = None
        live_root = live_body.get("data", {}) if isinstance(live_body, dict) else {}
        live_payload = live_root.get("data", live_root) if isinstance(live_root, dict) else {}
        live_directory_probe["top_level_keys"] = list(live_body.keys()) if isinstance(live_body, dict) else None
        live_directory_probe["payload_keys"] = list(live_payload.keys()) if isinstance(live_payload, dict) else None
        live_directory_probe["sample"] = safe_diagnostic_value(live_payload) if isinstance(live_payload, dict) else safe_diagnostic_value(live_body)
        popular = live_payload.get("popularMatches", []) if isinstance(live_payload, dict) else []
        for item in popular[:10]:
            # Live directory records use named fields, unlike compact league records.
            slug = str(item.get("link", "")) if isinstance(item, dict) else ""
            if slug:
                live_event_probes.append({"source_list": "live_directory", "event_slug": slug,
                                          "directory_is_live": item.get("is_live")})
    except Exception as exc:
        live_directory_probe["error"] = f"{type(exc).__name__}: {exc}"

    # Event detail route, as built by frontend module 47706.
    event_detail_probes = []
    sample_event_slugs = []
    for source_name, source_items in (("result", results), ("fixture", fixtures)):
        if isinstance(source_items, list):
            for item in source_items[:3]:
                slug = str(item.get("3", "")) if isinstance(item, dict) else ""
                if slug and slug not in sample_event_slugs:
                    sample_event_slugs.append(slug)
                    event_detail_probes.append({"source_list": source_name, "event_slug": slug})
    # Check a broader fixture sample for exceptional statuses such as moved/canceled.
    for item in (fixtures if isinstance(fixtures, list) else [])[:20]:
        slug = str(item.get("3", "")) if isinstance(item, dict) else ""
        if slug and slug not in sample_event_slugs:
            sample_event_slugs.append(slug)
            event_detail_probes.append({"source_list": "fixture_extended", "event_slug": slug})
    for probe in live_event_probes:
        if probe["event_slug"] not in sample_event_slugs:
            sample_event_slugs.append(probe["event_slug"])
            event_detail_probes.append(probe)
    event_headers = {
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ru",
        "Authorization": api_token,
        "Timezone-Offset": "-120",
        "Origin": "https://nb-bet.com",
        "Referer": response.url,
    }
    for probe in event_detail_probes:
        params = [probe["event_slug"], "50", "12", "true", "false", "true", "false", "true", "true"]
        is_live_probe = probe.get("source_list") == "live_directory" and probe.get("directory_is_live") is True
        event_url = urljoin("https://app.nb-bet.com/v1/", "soccer/events/page/" + "/".join(params))
        try:
            if is_live_probe:
                live_query = "countOfMatches=50&countOfMonths=12&isInit=true&isCurrentCompetitor=false&isCurrentGameSeason=true&isExcludeFriendlies=true&isSaveHomeAwayStatus=false"
                live_candidates = [
                    urljoin("https://app.nb-bet.com/v1/", "soccer/events-live/page/" + probe["event_slug"] + "?" + live_query),
                    urljoin("https://app.nb-bet.com/v1/", "soccer/events-live/matches/" + probe["event_slug"] + "?" + live_query),
                ]
                probe["live_endpoint_candidates"] = []
                for candidate in live_candidates:
                    lr = SESSION.get(candidate, headers=event_headers, timeout=35)
                    try:
                        lb = lr.json()
                    except Exception:
                        lb = None
                    lr_data = lb.get("data", {}) if isinstance(lb, dict) else {}
                    lr_payload = lr_data.get("data", lr_data) if isinstance(lr_data, dict) else {}
                    lm = lr_payload.get("match") if isinstance(lr_payload, dict) else None
                    probe["live_endpoint_candidates"].append({
                        "request_url": candidate, "status_code": lr.status_code,
                        "top_level_keys": list(lb.keys()) if isinstance(lb, dict) else None,
                        "payload_keys": list(lr_payload.keys()) if isinstance(lr_payload, dict) else None,
                        "match_field_keys": sorted(lm.keys(), key=str) if isinstance(lm, dict) else None,
                        "status_field_11": lm.get("11") if isinstance(lm, dict) else None,
                        "live_status_field_12": lm.get("12") if isinstance(lm, dict) else None,
                        "sample": safe_diagnostic_value(lm if isinstance(lm, dict) else lr_payload),
                    })
            event_response = SESSION.get(event_url, headers=event_headers, timeout=35)
            try:
                event_body = event_response.json()
            except Exception:
                event_body = None
            root = event_body.get("data", {}) if isinstance(event_body, dict) else {}
            payload = root.get("data", root) if isinstance(root, dict) else {}
            match = payload.get("match") if isinstance(payload, dict) else None
            probe.update({
                "request_url": event_url,
                "status_code": event_response.status_code,
                "json": event_body is not None,
                "top_level_keys": list(event_body.keys()) if isinstance(event_body, dict) else None,
                "payload_keys": list(payload.keys()) if isinstance(payload, dict) else None,
                "match_field_keys": sorted(match.keys(), key=str) if isinstance(match, dict) else None,
                "match_status_field_11": match.get("11") if isinstance(match, dict) else None,
                "match_live_status_field_12": match.get("12") if isinstance(match, dict) else None,
                "match_sample": safe_diagnostic_value(match) if isinstance(match, dict) else None,
                "round_metadata_candidates": find_round_metadata({
                    "match": match,
                    "payload": payload,
                    "root": root,
                }),
                "response_sample": safe_diagnostic_value(event_body) if not isinstance(match, dict) else None,
            })
        except Exception as exc:
            probe["error"] = f"{type(exc).__name__}: {exc}"

    return {
        "name": name, "requested_url": url, "final_url": response.url,
        "status_code": response.status_code, "html_bytes": len(response.content),
        "league_name": league.get("1") if isinstance(league, dict) else None,
        "match_count_reported": league.get("4") if isinstance(league, dict) else None,
        "selected_season_id": league.get("26") if isinstance(league, dict) else None,
        "league_state_keys": sorted(league.keys(), key=str) if isinstance(league, dict) else [],
        "league_round_metadata_candidates": find_round_metadata(league),
        "league_state_cursor_fields": {
            key: league.get(key) for key in ("27", "28", "29", "30", "31", "32", "33", "34")
        } if isinstance(league, dict) else {},
        "results_count_in_initial_html": len(results),
        "fixtures_count_in_initial_html": len(fixtures),
        "html_embedded_data_audit": {
            "results": html_list_audit(results),
            "fixtures": html_list_audit(fixtures),
        },
        "last_result_id": league.get("27") if isinstance(league, dict) else None,
        "last_fixture_id": league.get("28") if isinstance(league, dict) else None,
        "results_samples": [match_sample(x) for x in results[:2]],
        "fixtures_samples": [match_sample(x) for x in fixtures[:2]],
        "page_soccer_league_probes": page_route_probes,
        "event_detail_probes": event_detail_probes,
        "live_directory_probe": live_directory_probe,
        "next_build_manifest_event_routes": build_manifest,
        "api_probes": probes,
        "cross_source_reconciliation": reconciliation,
        "record_validation": record_validation,
        "browser_header_factory": {
            "webpack_module": "33957",
            "header_keys_for_client_pagination": ["Authorization", "Accept-Language"],
            "authorization_token_present": bool(api_token),
            "authorization_token_source": token_source,
            "accept_language": "ru",
            "token_value_recorded": False,
            "request_headers_match_browser_factory": True,
        },
        "transport_config_contexts": transport_config,
        "pagination_script_chunks": js_chunks,
    }

reports = []
for league_name, league_url in LEAGUES.items():
    try:
        reports.append(inspect_league(league_name, league_url))
    except Exception as exc:
        reports.append({"name": league_name, "requested_url": league_url,
                        "error": f"{type(exc).__name__}: {exc}"})

report = {
    "source": "NB-Bet", "season_target": "2026/2027",
    "purpose": "Read-only investigation of NB-Bet pagination, event-detail fields and round/tour/stage metadata. No writes to PESLEAGUE.",
    "round_metadata_probe": {
        "searches": ["round", "tour", "gameweek", "matchday", "stage", "phase", "leg", "group"],
        "source_objects": ["league initial state", "event detail match", "event detail payload", "frontend JavaScript chunks"],
        "round_assignment_enabled": False,
        "dates_used_for_round_assignment": False,
    },
    "leagues": reports,
}
Path("nbbet-multi-league-diagnostic.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
