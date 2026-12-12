import json
import re
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://nb-bet.com/Tournaments/5-Angliya-Premer-Liga-statistika-turnira"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; PESLEAGUE-HUB-test/1.0)",
    "Accept-Language": "ru,en;q=0.8",
}

response = requests.get(URL, headers=HEADERS, timeout=40)
response.raise_for_status()
html = response.text
soup = BeautifulSoup(html, "html.parser")

selects = []
for select in soup.find_all("select"):
    selects.append({
        "name": select.get("name"),
        "id": select.get("id"),
        "options": [
            {"text": option.get_text(" ", strip=True), "value": option.get("value")}
            for option in select.find_all("option")
        ],
    })

scripts = [
    urljoin(URL, tag.get("src"))
    for tag in soup.find_all("script")
    if tag.get("src")
]

forms = []
for form in soup.find_all("form"):
    forms.append({
        "action": urljoin(URL, form.get("action") or URL),
        "method": (form.get("method") or "get").upper(),
        "inputs": [
            {"name": item.get("name"), "value": item.get("value"), "type": item.get("type")}
            for item in form.find_all(["input", "select"])
        ],
    })

links = []
for link in soup.find_all("a", href=True):
    label = link.get_text(" ", strip=True)
    href = urljoin(URL, link["href"])
    if label or "Event" in href or "Match" in href:
        links.append({"text": label[:160], "url": href})

text = soup.get_text(" ", strip=True)
report = {
    "requested_url": URL,
    "final_url": response.url,
    "status_code": response.status_code,
    "page_title": soup.title.get_text(strip=True) if soup.title else None,
    "html_bytes": len(response.content),
    "season_selects": selects,
    "forms": forms,
    "scripts": scripts,
    "links_sample": links[:100],
    "page_text_sample": text[:12000],
    "contains_match_tab": "Матчи" in text,
    "contains_show_all_matches": "Показать все матчи" in text,
    "possible_api_urls_in_html": sorted(set(re.findall(
        r"""(?:(?:https?:)?//[^\s"'<>]+|/[A-Za-z0-9_?&=./%-]*(?:api|match|event|tournament)[A-Za-z0-9_?&=./%-]*)""",
        html,
        flags=re.IGNORECASE,
    )))[:200],
}

Path("nbbet-page.html").write_text(html, encoding="utf-8")
Path("nbbet-diagnostic.json").write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
)

print(json.dumps({
    "status_code": report["status_code"],
    "final_url": report["final_url"],
    "page_title": report["page_title"],
    "html_bytes": report["html_bytes"],
    "season_selects": report["season_selects"],
    "forms": report["forms"],
    "scripts": report["scripts"],
    "contains_match_tab": report["contains_match_tab"],
    "contains_show_all_matches": report["contains_show_all_matches"],
    "possible_api_urls_in_html": report["possible_api_urls_in_html"],
}, ensure_ascii=False, indent=2))
