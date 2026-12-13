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
