#!/usr/bin/env python3
"""Isolated NB-Bet -> PESLEAGUE dry-run. Never writes site data or localStorage."""
import argparse, json
from pathlib import Path
from collections import Counter

LEAGUES = {
 "EPL": ("EPL",38,{"Arsenal","Aston Villa","Bournemouth","Brentford","Brighton","Chelsea","Coventry City","Crystal Palace","Everton","Fulham","Hull City","Ipswich Town","Leeds United","Liverpool","Manchester City","Manchester United","Newcastle United","Nottingham Forest","Sunderland","Tottenham Hotspur"},{"Liverpool","Manchester City"}),
 "LaLiga": ("La Liga",38,{"Athletic Club","Atlético Madrid","Osasuna","Celta Vigo","Deportivo Alavés","Elche","Barcelona","Getafe","Levante","Málaga","Racing Santander","Rayo Vallecano","Deportivo La Coruña","Espanyol","Real Betis","Real Madrid","Real Sociedad","Sevilla","Valencia","Villarreal"},{"Barcelona","Real Madrid"}),
 "Serie A": ("Serie A",38,{"Atalanta","Bologna","Cagliari","Como","Fiorentina","Frosinone","Genoa","Inter","Juventus","Lazio","Lecce","Milan","Monza","Napoli","Parma","Roma","Sassuolo","Torino","Udinese","Venezia"},{"Inter","Milan"}),
 "Ligue 1": ("Ligue 1",34,{"Angers","Auxerre","Brest","Le Havre","Le Mans","Lens","Lille","Lorient","Lyon","Marseille","Monaco","Nice","Paris FC","Paris Saint-Germain","Rennes","Strasbourg","Toulouse","Troyes"},{"Lyon","Paris Saint-Germain","Marseille"}),
}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True); ap.add_argument("--output",required=True)
    args=ap.parse_args()
    src=json.loads(Path(args.input).read_text(encoding="utf-8"))
    if src.get("mode")!="READ_ONLY_ROUND_MAP_PREVIEW": raise SystemExit("Unexpected source mode")
    accepted=[]; rejected=[]; seen_ids=set(); match_keys=set(); round_slots=set()
    for comp in src.get("competitions",[]):
        key=comp.get("competition")
        if key not in LEAGUES: continue
        app,rounds,teams,owners=LEAGUES[key]
        for m in comp.get("mapped",[]):
            if not m.get("candidate_after_round_mapping"): continue
            eid=str(m.get("event_id") or ""); reason=None
            if not eid: reason="missing_event_id"
            elif eid in seen_ids: reason="duplicate_event_id"
            else: seen_ids.add(eid)
            if reason:
                rejected.append({"competition":key,"event_id":eid,"reason":reason}); continue
            if m.get("import_eligible") is not False: reason="source_import_flag_not_disabled"
            elif not m.get("round_mapping_valid") or not isinstance(m.get("round"),int) or not 1<=m["round"]<=rounds: reason="invalid_round"
            elif m.get("source_list")!="results" or m.get("source_status")!="finished_verified": reason="unverified_result"
            elif not isinstance(m.get("home_goals"),int) or not isinstance(m.get("away_goals"),int) or min(m["home_goals"],m["away_goals"])<0: reason="invalid_score"
            elif m.get("home")==m.get("away") or m.get("home") not in teams or m.get("away") not in teams: reason="invalid_teams"
            elif {m["home"],m["away"]}&owners: reason="owner_manual_protection"
            elif (app,m["round"],m["home"],m["away"]) in match_keys: reason="duplicate_match"
            elif any((app,m["round"],t) in round_slots for t in (m["home"],m["away"])): reason="team_twice_in_round"
            if reason:
                rejected.append({"competition":key,"event_id":eid,"reason":reason}); continue
            match_keys.add((app,m["round"],m["home"],m["away"]))
            round_slots.update({(app,m["round"],m["home"]),(app,m["round"],m["away"])})
            accepted.append({"id":"NB-"+eid,"league":app,"round":m["round"],"home":m["home"],"away":m["away"],"homeGoals":m["home_goals"],"awayGoals":m["away_goals"],"source":"NB-Bet","sourceEventId":eid})
    standings={}
    for source_key,(app,rounds,teams,owners) in LEAGUES.items():
        rows={t:{"team":t,"p":0,"w":0,"d":0,"l":0,"gf":0,"ga":0,"pts":0} for t in teams}
        for m in accepted:
            if m["league"]!=app: continue
            h,a=rows[m["home"]],rows[m["away"]]; hg,ag=m["homeGoals"],m["awayGoals"]
            h["p"]+=1; a["p"]+=1; h["gf"]+=hg; h["ga"]+=ag; a["gf"]+=ag; a["ga"]+=hg
            if hg>ag: h["w"]+=1; h["pts"]+=3; a["l"]+=1
            elif hg<ag: a["w"]+=1; a["pts"]+=3; h["l"]+=1
            else: h["d"]+=1; a["d"]+=1; h["pts"]+=1; a["pts"]+=1
        standings[app]={"matches_in_test_db":sum(x["p"] for x in rows.values())//2,"teams":sorted(rows.values(),key=lambda r:(-r["pts"],-(r["gf"]-r["ga"]),-r["gf"],r["team"]))}
    counts=Counter(x["league"] for x in accepted)
    report={"mode":"ISOLATED_TEST_IMPORT_SIMULATION","source_mode":src["mode"],
      "safety":{"writes_to_live_site":False,"writes_to_github_pages":False,"writes_to_browser_localstorage":False,"main_branch_modified":False,"owner_matches_imported":False,"import_enabled":False,"existing_backup_compared":False,"manual_existing_records_overwritten":False,"source_verified_against_sofascore":False},
      "summary":{"accepted_for_isolated_simulation":len(accepted),"rejected":len(rejected),"by_league":dict(counts),"existing_backup_compared":False},
      "rejections":rejected,"test_backup_shape":{"season":"2026/2027","matches":accepted},"simulated_standings":standings}
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"accepted":len(accepted),"rejected":len(rejected),"by_league":dict(counts),"safety":report["safety"]},ensure_ascii=False,indent=2))
    if rejected: raise SystemExit(2)

if __name__=="__main__": main()
