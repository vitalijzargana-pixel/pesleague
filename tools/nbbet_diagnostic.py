import json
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
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)
PAGE_BUNDLE_RE = re.compile(r"pages/Tournaments/\\[leagueId\\]")


def inspect_league(name, url):
    response = SESSION.get(url, timeout=40)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    next_data_tag = soup.find("script", id="__NEXT_DATA__")
    if not next_data_tag or not next_data_tag.string:
        raise RuntimeError(f"{name}: __NEXT_DATA__ not found")

    next_data = json.loads(next_data_tag.string)
    state = next_data.get("props", {}).get("initialState", {})
    league_state = state.get("pageSoccerLeague", {})
    league = league_state.get("league", {})

    season_options = []
    for select in soup.find_all("select"):
        if select.get("name") == "seasonId":
            season_options = [
                {"label": option.get_text(" ", strip=True), "id": option.get("value")}
                for option in select.find_all("option")
            ]

    results = league.get("19", []) if isinstance(league, dict) else []
    fixtures = league.get("20", []) if isinstance(league, dict) else []
    standings = league.get("21", []) if isinstance(league, dict) else []

    def match_sample(item):
        return {
            "event_slug": item.get("3"),
            "date_unix_ms": item.get("4"),
            "home_team": item.get("7"),
            "home_score": item.get("10"),
            "away_team": item.get("15"),
            "away_score": item.get("18"),
        }

    all_script_urls = list(dict.fromkeys(
        urljoin(url, tag.get("src"))
        for tag in soup.find_all("script")
        if tag.get("src") and urlparse(urljoin(url, tag.get("src"))).netloc == urlparse(url).netloc
    ))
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
                "typeOfMatches", "seasonId", "pageSoccerLeague"
            )):
                excerpts = []
                needles = (
                    "lastMatchId", "LAST_MATCH_ID_RESULTS", "LAST_MATCH_ID_FIXTURES",
                    "typeOfMatches", "seasonId"
                )
                for needle in needles:
                    start = 0
                    found_for_needle = 0
                    while found_for_needle < 8:
                        pos = js.find(needle, start)
                        if pos < 0:
                            break
                        left, right = max(0, pos - 1400), min(len(js), pos + 2200)
                        excerpt = js[left:right]
                        if excerpt not in excerpts:
                            excerpts.append(excerpt)
                        start = pos + len(needle)
                        found_for_needle += 1
                js_chunks.append({
                    "url": script_url,
                    "status_code": js_response.status_code,
                    "bytes": len(js_response.content),
                    "contains_pagination_terms": True,
                    "excerpts": excerpts[:24],
                })
        except Exception as exc:
            js_chunks.append({
                "url": script_url,
                "error": f"{type(exc).__name__}: {exc}",
            })

    def structure(value):
        if isinstance(value, list):
            first = value[0] if value else None
            return {
                "type": "list",
                "length": len(value),
                "first_item_type": type(first).__name__ if first is not None else None,
                "first_item_keys": list(first.keys()) if isinstance(first, dict) else None,
                "first_item_sample": first if isinstance(first, dict) else None,
            }
        return {"type": type(value).__name__}

    return {
        "name": name,
        "requested_url": url,
        "final_url": response.url,
        "status_code": response.status_code,
        "html_bytes": len(response.content),
        "page_title": soup.title.get_text(strip=True) if soup.title else None,
        "league_name": league.get("1") if isinstance(league, dict) else None,
        "country_name": league.get("11") if isinstance(league, dict) else None,
        "match_count_reported": league.get("4") if isinstance(league, dict) else None,
        "season_options": season_options,
        "selected_season_id": league.get("26") if isinstance(league, dict) else None,
        "data_structure": {
            "league_keys": list(league.keys()) if isinstance(league, dict) else None,
            "key_19": structure(results),
            "key_20": structure(fixtures),
            "key_21": structure(standings),
        },
        "results_count_in_initial_html": len(results),
        "fixtures_count_in_initial_html": len(fixtures),
        "standings_rows_in_initial_html": len(standings),
        "last_result_id": league.get("27") if isinstance(league, dict) else None,
        "last_fixture_id": league.get("28") if isinstance(league, dict) else None,
        "results_samples": [match_sample(item) for item in results[:3]],
        "fixtures_samples": [match_sample(item) for item in fixtures[:3]],
        "pagination_script_chunks": js_chunks,
    }


reports = []
for league_name, league_url in LEAGUES.items():
    try:
        reports.append(inspect_league(league_name, league_url))
    except Exception as exc:
        reports.append({
            "name": league_name,
            "requested_url": league_url,
            "error": f"{type(exc).__name__}: {exc}",
        })

report = {
    "source": "NB-Bet",
    "season_target": "2026/2027",
    "purpose": "Inspect all page JavaScript chunks for the exact result/fixture pagination implementation. Read-only; no PESLEAGUE data is changed.",
    "leagues": reports,
}
Path("nbbet-multi-league-diagnostic.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
