#!/usr/bin/env python3
"""Regression checks for the generated NB-Bet browser feed."""
import json
from pathlib import Path

PATH = Path("data/nbbet-results-2026-27.json")
OWNERS = {
    "EPL": {"Liverpool", "Manchester City"},
    "La Liga": {"Barcelona", "Real Madrid"},
    "Serie A": {"Inter", "Milan"},
    "Ligue 1": {"Lyon", "Paris Saint-Germain", "Marseille"},
}
feed = json.loads(PATH.read_text(encoding="utf-8"))
assert feed.get("schema") == "pesleague-nbbet-feed-v1"
assert feed.get("season") == "2026/2027"
assert feed.get("source") == "NB-Bet"
assert feed.get("safety", {}).get("only_finished_status_3") is True
assert feed.get("safety", {}).get("round_mapping_required") is True
assert feed.get("safety", {}).get("owner_matches_excluded") is True
assert feed.get("safety", {}).get("marseille_matches_excluded") is True
rows = feed.get("matches")
assert isinstance(rows, list) and feed.get("count") == len(rows)
event_ids, identities, slots = set(), set(), set()
for m in rows:
    assert m.get("source") == "NB-Bet"
    assert m.get("league") in OWNERS
    eid = str(m.get("sourceEventId") or "")
    assert eid and eid not in event_ids
    event_ids.add(eid)
    assert m.get("id") == "NB-" + eid
    assert isinstance(m.get("round"), int) and m["round"] >= 1
    assert isinstance(m.get("homeGoals"), int) and isinstance(m.get("awayGoals"), int)
    assert min(m["homeGoals"], m["awayGoals"]) >= 0
    assert m.get("home") != m.get("away")
    assert not ({m["home"], m["away"]} & OWNERS[m["league"]])
    identity = (m["league"], m["round"], m["home"], m["away"])
    assert identity not in identities
    identities.add(identity)
    for team in (m["home"], m["away"]):
        slot = (m["league"], m["round"], team)
        assert slot not in slots
        slots.add(slot)
print(json.dumps({"status":"PASS","feed_rows":len(rows),"event_ids_unique":True,
                  "round_slots_unique":True,"owner_and_marseille_matches_excluded":True},
                 ensure_ascii=False))
