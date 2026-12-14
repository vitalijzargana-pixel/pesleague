"""Typed parser for domestic and Champions League round labels."""
import re

DOMESTIC = re.compile(r"^\s*(?:Round|Matchday|Jornada|Giornata)\s+(\d+)\s*$", re.I)
UCL = re.compile(r"^\s*(?:League\s+phase\s*[-–—]\s*)?Round\s+(\d+)\s*$", re.I)
KNOCKOUT = re.compile(r"^\s*(?:Play[- ]?off|Knockout|Round of\s+\d+|1/\d+[- ]finals?|Quarter[- ]finals?|Semi[- ]finals?|Final)\s*$", re.I)

def parse_round_label(label, competition):
    if not isinstance(label, str) or not label.strip():
        return {"stage": "unknown", "round_number": None, "raw_label": label}
    value = label.strip()
    match = UCL.fullmatch(value) if competition.lower() in {"ucl", "champions-league", "champions_league"} else DOMESTIC.fullmatch(value)
    if match:
        return {"stage": "league_phase" if competition.lower() in {"ucl", "champions-league", "champions_league"} else "regular", "round_number": int(match.group(1)), "raw_label": label}
    if KNOCKOUT.fullmatch(value):
        return {"stage": "knockout", "round_number": None, "raw_label": label}
    return {"stage": "unknown", "round_number": None, "raw_label": label}
