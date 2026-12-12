import json
import re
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
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PESLEAGUE-HUB-test/1.0)",
    "Accept-Language": "ru,en;q=0.8",
}
SESSION = requests.Session()
SESSION.headers.update(HEADERS)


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

    bundle_urls = [
        urljoin(url, tag.get("src"))
        for tag in soup.find_all("script")
        if tag.get("src") and "pages/Tournaments/" in tag.get("src")
    ]
    bundle_diagnostics = []
    for bundle_url in bundle_urls:
        try:
            js_response = SESSION.get(bundle_url, timeout=40)
            js_response.raise_for_status()
            js = js_response.text
            candidates = sorted(set(
                re.findall(r"""['"]([^'"]*(?:/api/|api/|seasonId|leagueId|matches|events|tournament)[^'"]*)['"]""", js, re.I)
            ))
            bundle_diagnostics.append({
                "url": bundle_url,
                "status_code": js_response.status_code,
                "bytes": len(js_response.content),
                "candidate_endpoint_strings": candidates[:250],
            })
        except Exception as exc:
            bundle_diagnostics.append({
                "url": bundle_url,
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
        "page_bundle_diagnostics": bundle_diagnostics,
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
    "purpose": "Inspect underlying data shape, pagination hints, and API endpoint strings; no PESLEAGUE data is changed.",
    "leagues": reports,
}
Path("nbbet-multi-league-diagnostic.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(report, ensure_ascii=False, indent=2))
