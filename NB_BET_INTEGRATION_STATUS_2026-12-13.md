# NB-Bet → PESLEAGUE integration checkpoint — 2026-12-13

## Verified source snapshot
- Source artifact: NB-Bet read-only preview run #5, generated 2026-12-12T23:12:49Z.
- All 763 listed result records across five source competitions were checked against the NB-Bet event-detail endpoint.
- All 763 returned event status 3 (finished); 0 detail failures.
- This is a source snapshot, not a claim that every result belongs to the custom PESLEAGUE schedule.

## Domestic league normalization
The source names are Russian-language labels; the test preview maps them to the existing PESLEAGUE team keys.
- EPL: 143 source results; 115 non-owner matches staged; 28 matches involving owner teams withheld for manual entry.
- LaLiga: 155 source results; 124 staged; 31 involving owner teams withheld.
- Serie A: 144 source results; 117 staged; 27 involving owner teams withheld.
- Ligue 1: 123 source results; 85 staged; 38 involving owner teams or Marseille withheld.
- Total: 441 normalized non-owner candidate results; 124 owner/manual matches withheld.

## Import blockers (must be resolved before any write)
1. NB-Bet result records do not expose a PESLEAGUE round number. The normalized preview deliberately keeps round=null and import_eligible=false. Do not infer rounds from timestamps alone.
2. The Champions League feed contains 198 results and a broad UEFA competition set. It does not directly match the custom PESLEAGUE format (26 teams, five rounds). Keep all UCL records out until reconciled against the approved 26-team/5-round fixture list.
3. Existing site validation requires matches involving owner teams to be entered manually. Preserve this rule: EPL Manchester City/Nikitin and Liverpool/Zargana; LaLiga Barcelona/Nikitin and Real Madrid/Zargana; Serie A Inter/Nikitin and Milan/Zargana; Ligue 1 Lyon/Nikitin and PSG/Zargana. Marseille also remains manual per current site code.
4. Never enable import until round assignment, date/season validation, duplicate handling, and a dry-run against a disposable copy all pass.

## Current safety state
- No writes to main or the live GitHub Pages site.
- No live season data changed.
- Automatic import remains disabled.
- This checkpoint is on the test branch only.


## Round mapping development — 2026-12-13

- Added `tools/nbbet_round_map.py` and wired it into `.github/workflows/nbbet-import-preview.yml` after the read-only collector.
- The script consumes the complete NB-Bet result + fixture snapshot, normalizes source team names to PESLEAGUE team keys, and orders each team's matches by source timestamp. A match receives a round only when both clubs independently produce the same match sequence number. Dates are used internally only for ordering; no dates are emitted as site display data.
- The script requires complete league schedules: EPL 20 teams × 38 matches; LaLiga 20 × 38; Serie A 20 × 38; Ligue 1 18 × 34. It fails closed if teams, counts, timestamps, or aliases do not validate.
- Test against run #5 snapshot: EPL 380/380 mapped (10 matches in each of 38 rounds); Serie A 380/380 mapped (10 per round); Ligue 1 306/306 mapped (9 per round).
- LaLiga: 326/380 mapped; 54 events held because the two clubs' chronological sequence numbers disagree. The held matches are not guessed or assigned. A constraint-solver attempt to force 10 matches per round from those two sequence candidates was infeasible, so do not use a speculative repair.
- On the test snapshot, candidate verified non-owner results after round mapping: EPL 115, LaLiga 98, Serie A 117, Ligue 1 85. Owner-team matches remain manual. All rows keep `import_eligible=false`; this is still a read-only preview, not a live import.
- Champions League remains excluded because the NB-Bet feed does not match the custom 26-team / 5-round schedule.
- Workflow now uploads both `nbbet-import-preview.json` and `nbbet-round-map-preview.json` in one artifact. The new step runs only on the test branch; no live HTML or season data was changed.
