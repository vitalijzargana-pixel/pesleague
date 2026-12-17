## 2026-12-17 — Статистика участия и эмблемы бомбардиров

Для неуправляемых клубов Flashscore автоматически дает по одному матчу за каждый выход на поле; гол также дает один матч вне зависимости от минут, замены или удаления. В матче против клуба под управлением Никитина или Зарганы Flashscore заменяется одним полным скриншотным протоколом для обеих команд. Матчи самих управляемых клубов считаются только по скриншотам. Видимое участие без гола можно записать в `player_appearances`.

Для эмблем восстановлены реальные алиасы названий из снимков (включая `Manchester Utd`, `Coventry`, `Ath Bilbao`, `AC Milan`). Контроль сборки не пропустит строку бомбардира без сопоставленной эмблемы. Все изменения изолированы в `test/scorer-validated-minutes-2026-12-17`; GitHub Actions [#38](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/50091519684) успешно прошёл регрессионные тесты, проверку JavaScript и пересборку. Числовой `М` сформирован для каждого бомбардира; проверка эмблем клубов прошла. Счета и таблицы команд, дисциплина, UCL и архив не изменялись. PR остается draft; ветка релиза и `main` не менялись. Счета и таблицы команд, дисциплина, UCL и архив не менялись.



## UCL Flashscore fixture diagnostics and duplicate-row fix (2026-12-16)

- Found a collector defect behind the earlier UCL count mismatch: duplicate Flashscore result rows with the same match ID could enter the pending queue more than once and inflate processed count while writing only one index entry.
- Collector now deduplicates by exact match ID and emits duplicate IDs/count plus the exact eligible fixture pairs. Backfill report now lists the neutral allowlist pairs not currently matched by completed Flashscore rows. Allowlist remains unchanged at 32 pairs.
- Added a duplicate-row regression test; expected suite size is now 38 tests.
- Actions run #49746175061 triggered by runner change; pending when this note was written. Verify result/report/index/push before marking complete.
- Prior baseline: 12 unique UCL match IDs in committed index vs 13 reported processed. No aggregate scorer tables or site changes. Existing 8 screenshot matches remain pending identity review. Production/main, published site, Open-Matchday results/standings/discipline, custom UCL results and archive remain untouched.

## Flashscore scorer backfill — successful persisted batch (2026-12-16)

- Actions run `49735931084` **SUCCESS**. All **37/37** scorer tests passed; live collector completed with zero errors and zero quarantines.
- Workflow rebase and push succeeded. Data commit `215222b53386186720e7c033ee0a96dd7bd7c169` is on `feature/flashscore-scorer-snapshots-2026-27`. Committed raw snapshots and index manifests are present on the remote branch.
- Reported batch: EPL 25 (109 remaining), LaLiga 25 (117), Serie A 25 (109), Ligue 1 25 (81), UCL 13 processed / 0 currently discovered remaining; reported total 113 processed and 416 domestic candidates remaining.
- Manifest check: EPL 46, LaLiga 50, Serie A 46, Ligue 1 45, UCL 12 unique match IDs. **UCL report/index mismatch (13 processed vs 12 indexed) is unresolved**; do not count 13 distinct UCL fixtures as persisted. Allowlist is still 32 exact neutral pairs. Zero remaining means no more currently discovered candidates matched the feed, not that all 32 planned fixtures are complete.
- No aggregate scorer tables or site changes. Eight screenshot matches remain pending identity review. Production/main, published site, Open-Matchday results/standings/discipline, custom UCL fixture/results and archive were not changed.
- Next: investigate the UCL index discrepancy and fixture coverage against the allowlist; continue the next bounded domestic backfill batch after diagnosis.

## Scorer round builder — CI result and latest hardening (2026-12-14)

- Run #25 **SUCCESS** (`49392928813`): 34/34 scorer tests passed; read-only diagnostic passed; bounded disposable smoke validated one match per each of the five competitions with zero quarantines.
- Following that run, screenshot-row validation was hardened and a ninth round-builder test added (commits `0a33af2fa861e2198bfeb953df6076bbed194d48`, `9a99b2283d53c77f6a83550e419ce4b466d243e7`). CI for these final refinements is not yet confirmed.
- Round builder remains isolated from production. No raw dataset/round output committed, no historical backfill, player/team mapping, screenshot workflow, or UI integration yet.
- Open-Matchday, results, standings, discipline, custom UCL fixtures/results, archive and production/main were not changed.

## Top scorers — cumulative round builder added (2026-12-14)

- Added a separate pure round builder and eight regression tests. It creates cumulative scorer snapshots through a selected round from validated immutable raw match revisions only.
- Selected-round builds include completed matches through N; later/unfinished selected rounds can be represented without claiming the round is complete. Actual fixture closure remains unknown until expected fixture metadata is connected.
- Verified screenshot records replace the entire Flashscore contribution for both teams only when match identity is exact, both teams are explicitly covered, and scorer rows have reviewed stable player IDs. Pending/rejected records do not override; no fuzzy matching or double counting.
- Output retains per-match source/hash provenance and player totals across team transfers. Games omitted.
- UCL source League phase numbering is deliberately not mapped to the custom five-round PESLEAGUE UCL calendar.
- CI pending. CLI is not yet run on a committed season dataset; no raw/derived data or site UI has been changed.
- Next: verify CI, then design reviewed identity mapping and bounded historical backfill. No Open-Matchday/site data changed.

- Unified scorer suite: **26/26 tests passed** (12 normalizer, 6 round parser, 8 collector), before the live smoke step.

## Top scorers — bounded live collector smoke passed (2026-12-14)

- Workflow run #24 **SUCCESS** — ID `49391455982`; commit `83426f3ada36b59cab62c47b6f618195969ac8ad`. Tests and full diagnostic passed.
- Live smoke outcome: **5 of 5 competitions validated one match each; zero quarantines**. Raw snapshots and index manifests were written only into the ephemeral Actions workspace.
  - EPL 1, La Liga 1, Serie A 1, Ligue 1 1, UCL 1 League phase Round 1 match.
  - UCL feed exposed 206 rows; 116 are League phase candidates and 90 qualification/knockout rows are excluded from this PESLEAGUE scorer baseline.
- Artifact ID `16810140024`; SHA-256 `f3f9d2eed865681110305f9390037309923b2a55603163ec7a1ca10ae7d29869`. All five raw envelopes were inspected: normalized scorer rows, score reconciliation, round labels, appearance rows and hashes present.
- This validates the first bounded live collection only. No backfill, scheduler, round aggregates, screenshot integration or UI exists yet. Raw data was not committed; artifact expires after 14 days.
- Next: design/test resumable bounded backfill and round snapshots before any site integration. Do not merge/deploy without explicit approval.
- Open-Matchday and all site results/standings/discipline/UCL fixture/archive data remain untouched.

## Top scorers — UCL results endpoint label mismatch fixed (2026-12-14)

- Run #22 showed the results endpoint uses `Round N` for UCL league-phase matches, whereas match details uses `League phase - Round N`. The strict parser treated the results rows as unknown and filtered all UCL candidates.
- Parser now accepts both forms as league phase and still excludes qualifying/knockout rounds. Added a regression test for the short results-endpoint label.
- Commits: parser `67eb75d0a5c4ac7a53b5fb4102329510c645a551`; test `83426f3ada36b59cab62c47b6f618195969ac8ad`.
- Fresh CI and bounded live smoke pending. No Open-Matchday or site data changed; no raw snapshots committed.

## Top scorers — UCL qualifying matches excluded from scorer baseline (2026-12-14)

- Run #20 showed the earliest ten UCL result rows were qualifying `1/8-finals` games (2026-07-07) without player statistics. Empty-statistics handling now skips these safely, but the ten-attempt bound was insufficient to reach League phase data.
- The collector now scopes UCL scorer data to the agreed League phase rounds only; qualifying and knockout rounds are not part of the custom PESLEAGUE 26-team/five-round phase. Domestic league selection is unchanged.
- Regression test added for qualification exclusion and league-phase collection. Commits: collector `f3222aabe1e8e7038120ecb318855e5d3a3611bb`; test `ff4f90c34c41d5ae4bf27900898a3ee9dd1df053`.
- Fresh CI/live smoke pending. No raw data committed and no site/Open-Matchday/result/standings/discipline/UCL fixture/archive data changed.

## Top scorers — empty player-statistics response handling (2026-12-14)

- Run #18 artifact showed successful one-match validation for EPL, La Liga, Serie A and Ligue 1. UCL's first candidate had no player-statistics rows, which was incorrectly treated as a quarantined bad record.
- Collector now marks such matches `skipped_no_player_statistics` and continues within a strict limit of ten candidate attempts for each requested successful match. Smoke still requests at most one successfully validated match per competition.
- Added regression test for skip-and-continue behavior. Commits: collector `f09c350f88997955c78ae08287fe3d2164a80721`; test `e06d991752a51e41a783ff3fdd011ce4548b8d1a`.
- Fresh CI and live smoke result pending. Raw data remains disposable artifact only; Open-Matchday and all site/project data remain unchanged.

## Top scorers — live smoke diagnostic follow-up (2026-12-14)

- First bounded live smoke run #15 (`49388802935`) passed all 23 unit tests and the read-only diagnostic across all five competitions, but failed the collector smoke gate. Its per-competition summary was not printed and the artifact was skipped, so the cause is unknown.
- Updated the diagnostic to print smoke outcomes and the workflow to upload artifacts even when the smoke gate fails. Commits: `c1d7574098fcc0213cd0596e675df8117b4edc04` and `d715b7a91a5f0098f6b99541ad16c616dd2e4f31`.
- Next: inspect the new run's exact summary/artifact before changing collector behavior. Still capped at one match per competition, disposable workspace only.
- No raw snapshots committed; Open-Matchday, match results, standings, discipline, UCL, archive and production/main were not modified.

## Top scorers — disposable live collector smoke staged (2026-12-14)

- Added a bounded live collector smoke to the scorer diagnostic workflow: maximum one new match per each of the five competitions (five total).
- All raw snapshots/manifests remain in the ephemeral Actions workspace under `flashscore-collector-smoke-data/`, are uploaded only as a short-lived diagnostic artifact, and are not committed or imported into the website.
- The workflow requires exactly one validated match and zero quarantines per competition after the existing unit tests pass.
- Script commit `1f4e83ceba38d34ffd9a0fbec3820cf7d9ec98b4`; artifact configuration commit `511fbad8c192c4def1de43673984a0319c0f8e96`. Run result pending inspection.
- No Open-Matchday feed/importer or any match, standings, discipline, UCL or archive data was modified; production/main remains untouched.

## Top scorers — live result status verified (2026-12-14)

- Flashscore diagnostic run #14 completed **SUCCESS** (run ID `49388294715`; commit `99be2faadf2d539e20195b252bba9a9c094fef57`). Artifact ID `16808460410`; SHA-256 `2506a7635c3b30f9b2b1de8fa1613d435b67bbf33cf2928d27b2fe633f79c84f`.
- Inspected all 816 result rows across EPL (157), La Liga (165), Serie A (157), Ligue 1 (131) and UCL (206): every row contains string `status: "finished"`; `status_name` is absent; sampled rows have both scores.
- The collector's current `finished` completion gate matches the observed live payload. This is a bounded observation, not a guarantee that all future status variants have been seen.
- Next: one-match-per-competition live collector smoke into a disposable Actions workspace directory; review successful validation and quarantines. Do not commit raw snapshots until reviewed.
- This work did not alter Open-Matchday feed/importer, results, standings, discipline, UCL pairings/results, archive or production/main.

## Top scorers — result-status probe journal entry (2026-12-14)

- Added read-only reporting of actual Flashscore results-row `status` / `status_name` values and types for every paginated results page, plus representative score/status rows, across EPL, La Liga, Serie A, Ligue 1 and UCL.
- Purpose: verify the collector's completed-match gate against observed live payloads rather than relying on field names alone. No collector/live snapshot writes were made in this step.
- Diagnostic code commit: `99be2faadf2d539e20195b252bba9a9c094fef57`. The status distribution artifact is pending inspection.
- No Open-Matchday feed/importer, results, standings, discipline, UCL fixtures/results, archive, or production/main data was changed.
- Next: inspect the Actions artifact, correct and test the status gate if needed, then run a tightly bounded smoke test into a disposable directory.

## Champions League selector journal entry (2026-12-13)

- Added a 5-round selector to the UCL page. The selector is shared by the standings snapshot and selected-round fixtures list.
- Standings now calculate cumulatively through the selected round; only saved, valid score records count. Incomplete selected rounds remain visibly open and are view-only.
- Default selection is the latest consecutive fully completed UCL round; with no complete round, the selector opens on round 1.
- All existing UCL teams, pairings, 13-match-per-round structure, manual result storage and ownership markings are preserved.
- Added UCL round regression test and CI step. Workflow run #43 passed all checks: feed build, importer-safety, domestic round standings, and UCL round standings.
- Test workflow: https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49159581090
- A temporary test-file creation on `main` was immediately undone with a delete commit; the file is absent and production `index.html` SHA matches the pre-task `main` version. The Pages build succeeded, while the deploy action returned a transient deployment error. No production site source code or data was changed.
- Test branch: `test/open-matchday-integration-2026-27`. Do not merge/deploy without the user's review and approval.

## Latest verified CI and feed snapshot — 2026-12-13

- Workflow run #40, attempt 2: **SUCCESS** — https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49157884973
- Passed steps: Open-Matchday feed generation, existing importer-safety regression, new round-aware standings regression, and feed commit.
- Latest test-branch feed: 461 importable matches.
  - EPL: 118 importable; 29 excluded for manual entry.
  - La Liga: 127 importable; 32 excluded for manual entry.
  - Serie A: 118 importable; 28 excluded for manual entry.
  - Ligue 1: 98 importable; 26 excluded for manual entry.
- Feed commit: `b236de0a879ff0a016b0168ee59c06973bd039c7`.
- This workflow refreshed only the generated Open-Matchday feed file on the test branch. It did not change user-entered results, UCL data, penalties, or the 2025/2026 archive.
- The working website changes remain test-only; do not merge into `main` without explicit user approval.

## Final round-selection regression result (2026-12-13)

- Regression run for commit `4fb236ba9efed3abcb3e557555421a170ae674e7` passed across EPL, La Liga, Serie A and Ligue 1.
- Verified incomplete selected later rounds remain unclosed/view-only and the automatic selector follows the latest consecutive completed round.
- Run #40 passed feed generation, importer-safety regression and round-standings regression. Its only failure was the final push of the refreshed feed, rejected due to concurrent branch updates during development.
- Project passport and journal are now up to date; a final rerun is planned after all documentation commits.
- No production `main` or user match/penalty/archive data was changed.

## Accuracy refinement — selected round closure status (2026-12-13)

- Standings status now checks completion of the selected round itself, separately from the consecutive completed-round counter used for the automatic default.
- Updated the regression case so the selected later round has one unplayed fixture and must remain unclosed/view-only.
- Commits: `3f477ff267ed84ddacdf72db5b3c7ada6b866b1f` (`index.html`), `4fb236ba9efed3abcb3e557555421a170ae674e7` (test).
- Fresh CI verification pending. Open-Matchday feed/importer logic and all stored match data remain untouched.

## Verification update — round standings regression passed (2026-12-13)

- New round-standings regression suite passed for all four national leagues: EPL, La Liga, Serie A and Ligue 1.
- Verified missing-fixture protection, consecutive fully closed round detection, cumulative statistics through selected round, and view-only handling of an incomplete later round.
- Workflow run #38 rebuilt the feed successfully (461 importable rows); existing Open-Matchday importer-safety test and new round-standings test both passed.
- The workflow's final feed commit push was rejected because the branch was updated concurrently while the run was active (passport/journal updates). This is a Git push race after all tests passed, not a test/data failure. Rerun is planned after documentation writes are complete.
- No changes to production `main`, manual results, UCL scores, penalties or archive data.

## Regression finding and correction — 2026-12-13

- The round-standings regression test caught a real integration issue: an old duplicate `renderTable()` declaration later in `index.html` shadowed the new round-aware renderer.
- Removed the obsolete function only. The new round selector, selected-round statistics and calendar binding remain in place.
- Fix commit: `aeae1f84e846e2670cb289b39108b038e3ad5194`.
- The earlier CI runs failed at the new standings test for this reason; feed generation and the existing Open-Matchday import-safety test both passed.
- A fresh verification run is pending. No Open-Matchday source/feed/importer logic or stored season data was changed.

## Follow-up journal — round standings regression coverage (2026-12-13)

- Added automated regression test `tools/round-standings-regression.js` and added a CI step to run it after the existing Open-Matchday importer-safety test.
- Test covers EPL, La Liga, Serie A and Ligue 1, including incomplete-round detection, consecutive completion, cumulative snapshots for selected rounds, and view-only future rounds.
- Initial run #37 started on the first harness revision; a small harness correction was committed immediately afterwards. A second workflow run is queued for the corrected test.
- Importer/feed behavior, source CSV configuration, match records and all production data remain unchanged.
- Test branch only; no merge or deployment to `main`.

# Latest journal entry — 2026-12-13: visual refresh and round-aware standings

- Work branch: `test/open-matchday-integration-2026-27`.
- `index.html` updated in commit `25fd5b728a7fea30cc128ae409be42d961d6d67a`; production `main` was not modified.
- Added league competition logos to the home page and each matching domestic competition page; added the custom Champions League logo to its page and a Champions League card to the home page.
- Added responsive visual styling for competition identity cards, page headings, and round-selection controls.
- Reworked the domestic standings display so the round selector is shared with the calendar/results panel. Standings are cumulative through the selected round.
- Automatic default uses the latest consecutive fully completed round, based on all expected fixtures in the existing full calendar and a saved integer score for each fixture. A single unplayed fixture keeps that round open.
- Selecting a future/incomplete round is a view-only operation: it includes available saved results through that round but does not create results or mark the round complete.
- No changes were made to Open-Matchday source configuration, feed JSON, importer code, automatic/manual ownership exclusions, import protections, or scheduled workflow logic in this milestone.
- No match records, localStorage values, UCL results, penalty records, or 2025/2026 archive data were edited.
- Competition logo sources used via Wikimedia Commons Special:FilePath: [Premier League logo](https://commons.wikimedia.org/wiki/File:Pl-logo-light.svg), [LaLiga logo](https://commons.wikimedia.org/wiki/Category:Logos_of_La_Liga), [Serie A logo](https://commons.wikimedia.org/wiki/Category:SVG_logos_of_association_football_competitions), [Ligue 1 logo](https://commons.wikimedia.org/wiki/Category:SVG_logos_of_association_football_competitions), [UEFA Champions League wordmark](https://commons.wikimedia.org/wiki/File:UEFA_Champions_League_Logo_Wordmark.svg).
- Verification pending: automated regression workflow and user browser review. Do not merge to `main` without explicit user approval.

---

# PESLEAGUE HUB — Open-Matchday integration status

_Last updated: 2026-12-13 — storage migration and browser verification completed_

## Active source

- Sole source for automatic domestic-league results: **Open-Matchday**.
- Public CSV files from https://github.com/oladeeayo/open-matchday
- No account, registration, API key, subscription, or paid plan is required.
- Do not reintroduce NB-Bet into this workstream.
- Current season: 2026/2027.
- Competitions: EPL, La Liga, Serie A, Ligue 1.
- The user's custom Champions League remains manual and is not imported.

## Test branch

- Branch: `test/open-matchday-integration-2026-27`
- Main/production branch has not been changed by this integration.
- The test branch contains the normalized feed, browser importer, regression test, and Actions workflow.

## Current feed build

File: `data/openmatchday-results-2026-27.json`

- Total importable matches: **442**.
- EPL: 113 importable; 27 excluded for manual entry.
- La Liga: 122 importable; 31 excluded for manual entry.
- Serie A: 114 importable; 27 excluded for manual entry.
- Ligue 1: 93 importable; 25 excluded for manual entry.
- Source CSV rows: 552 total.
- All 552 rows were mapped to the club names already used by PESLEAGUE.
- No unfinished rows were included.
- Current source-provider field in the upstream CSVs is `fixturedl` for all four leagues in this build.
- Team aliases are explicit; unknown team names fail the build instead of being guessed.
- Round number is taken from the upstream `gw` column; invalid rounds and duplicate team appearances within a round fail the build.
- Manual-only exclusions:
  - EPL: Liverpool, Manchester City.
  - La Liga: Barcelona, Real Madrid.
  - Serie A: Inter, Milan.
  - Ligue 1: Lyon and Paris Saint-Germain only. Marseille remains included in automatic Ligue 1 import (12 matches in the current feed). Marseille is manual only in the custom Champions League.

## Browser import behavior

- On page open, the test site fetches the latest JSON feed from this test branch.
- There is also a manual “Обновить результаты Open-Matchday” button in the backup section.
- The importer validates the entire feed before changing localStorage.
- It adds new Open-Matchday rows and updates only existing Open-Matchday rows.
- Manual records are never overwritten.
- Records belonging to any other source are not overwritten.
- It does not delete rows absent from a later feed.
- It does not write to the UCL data or penalties.
- Invalid feeds and feeds containing owner-team matches are rejected before any database mutation. Marseille Ligue 1 matches are valid automatic-import rows.
- The automatic-source filter displays Open-Matchday results.

## Latest verified workflow

- Workflow: `Open-Matchday results feed`
- Run ID: `49060119918`
- Result: **SUCCESS**
- The feed builder completed successfully.
- The browser-import regression test completed successfully.
- Regression checks confirmed:
  - manual result protected;
  - existing Open-Matchday record updated;
  - other-source record protected;
  - repeat import is idempotent;
  - penalties unchanged;
  - UCL data unchanged;
  - invalid feed rejected atomically;
  - owner-team match rejected atomically.
- Inline JavaScript and external client syntax were also checked successfully.

Run URL: https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49060119918

## Important scheduling limitation

GitHub scheduled workflows run only when the workflow file exists on the repository's default branch. The daily schedule in this test-branch workflow will not become active until the workflow is deliberately promoted to the default branch. Do not modify or merge into `main` without the user's explicit approval.

The push-triggered test workflow is working now. A future release step must decide whether to promote the workflow to `main` so the daily feed refresh can run automatically. The test-site code and data remain isolated for now.

## Next steps

1. Finish any remaining browser-client checks on the test branch.
2. Provide a safe way to preview the branch without deploying over the production Pages site.
3. Have the user review the test-site behavior.
4. Only after approval, plan a controlled release. Do not merge or deploy automatically.


## Latest milestone — 2026-12-13: storage migration safety and browser verification

- Restored the production localStorage key `pesleague_2026_2027_v1` in the test branch.
- Added copy-only fallback migration from `pesleague_2026_2027_bigwins_test_v2` when the production key is absent. The legacy key is retained as a backup; startup no longer filters or deletes match, custom UCL, or penalty records.
- Fixed the regression-test parser so it extracts the league configuration before `FULL_FIXTURES`.
- Workflow run #32 failed at the browser regression test because its parser regex crossed into the fixtures object; feed generation itself passed. This was diagnosed and corrected.
- Workflow run #33 completed successfully: feed build and browser import-safety regression both passed.
- Run #33 generated 454 importable results: EPL 115, La Liga 125, Serie A 117, Ligue 1 97. Owner-team matches remain excluded for manual entry.
- User opened the test preview and confirmed that the site behaves correctly after the storage-key change. The user confirmed the calendar/results, manual entry, and penalty block are working.
- Changes remain on `test/open-matchday-integration-2026-27`. `main` has not been modified or deployed. Release PR #2 remains a separate release step; do not merge without explicit user approval.
- Storage migration commit: `5472c45f77b17964917d17e88d8a3d4e51e4ddfc`.
- Regression parser fix commit: `5d3e37978ea6a766a8bae2d21ebb844d354539fc`.
- Latest successful workflow: [run #33](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49129001529).


## Release preparation — 2026-12-13

- Reconfigured the Open-Matchday workflow to support both `main` and `test/open-matchday-integration-2026-27` on pushes.
- Changed checkout to the triggering Git ref. This prevents scheduled/manual runs on the default branch from checking out the test branch by mistake.
- Kept the daily schedule; it becomes active on the default branch after the workflow is merged there.
- Deleted the isolated `validation.html` test page from the release branch. It contained synthetic test scores and test penalty rows and was not intended for production.
- No merge or deployment has been performed. Test branch only; PR #2 requires fresh verification.
- Workflow commit: `7ee7b2229f5e0b9d4c9cf498327f24f895c1f3d4`.
- Validation page removal commit: `74b59d531aef640eacee4d87a7f684a0776b743b`.


## Production release — 2026-12-13

- PR #2 merged successfully into `main` (merge commit `633a67ca7e0fc02e0293d17b33acc96d6ff67cf3`).
- Open-Matchday automation now listens for relevant pushes on `main` and the test branch. Checkout follows `${{ github.ref }}`, so the scheduled workflow on the default branch operates on production code/feed.
- Removed the isolated validation page from release contents.
- Post-merge GitHub Actions run #35 succeeded: https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49130407825
- Main contains the production site entry point, automation workflow and normalized feed (454 importable match results).
- Workflow verification is complete. A separate live Pages/browser visual check is still outstanding.


## 2026-12-13 — eFootball-inspired home screen (work branch)

- Work branch: `feature/efootball-home-menu-2026-12-13`, created from the reviewed preview branch.
- Updated only the `#home` section in `index.html` and added CSS scoped to `#home` for a responsive game-menu layout.
- Added five interactive tournament tiles using the existing `data-open` navigation mechanism. Existing tournament sections and their logic remain unchanged.
- Preserved the existing home statistics element IDs and the rules/data-protection notice.
- No match results, standings, UCL fixtures, penalty records, import/feed behavior, localStorage keys, or 2025/2026 archive were modified.
- The four uploaded player portraits/generated composite banner are not yet included as repository assets; the first implementation uses stylized name panels until the artwork asset can be attached.
- Work branch only; no merge/deployment to `main`.


## 2026-12-13 — Home menu structure aligned to supplied reference

- Replaced the previous text-card home concept with a wide banner container and a five-tournament tile row/grid beneath it.
- Removed duplicate top navigation links for EPL, La Liga, Serie A, Ligue 1, UCL, Results, Big Wins, Penalties, and Backup. The single Home tab remains available when inside a section.
- Added expandable "Дополнительно" tile with links to Big Wins, Penalties, and Backup.
- Removed Results from navigation only; existing results data/view code is retained for safety and has not been destructively deleted.
- No edits to standings, match results, fixtures, penalty data, Open-Matchday feeds, import rules, or archived season records.
- Actual four-player artwork is not yet embedded in this revision; the banner region is a placeholder pending asset insertion.
- Work branch only; no merge/deployment to main.


## 2026-12-13 — home navigation/layout revision

- Replaced the home view composition with a wide hero region, five tournament entry tiles, and a separate expandable "Дополнительно" tile.
- Removed top navigation buttons and removed the standalone results view from the page markup. Existing league and Champions League views still contain their match results.
- Additional section links retain the existing view IDs: `bigwins`, `penalties`, and `backup`.
- The all-results renderer is now a safe no-op because its former standalone screen has been removed; underlying match records are retained and still render in their competition sections.
- No changes to stored match results, standings logic, disciplinary records, Open-Matchday import data, UCL fixtures, or 2025/2026 archive were intended.
- Supplied composite hero art has not yet been committed as a binary repository asset; the hero uses the CSS fallback until the image file is added.
- Work remains in the feature branch only; not merged to `main`.


## 2026-12-13 — startup regression repair

- Fixed the JavaScript startup exception caused by stale listeners for the removed Results filters (`filterLeague`, `filterSource`). Those elements no longer exist; the stale bindings prevented the main rendering sequence from executing.
- Confirmed in source that the domestic league table/round containers, UCL containers, additional sections, and final `renderUCL();renderAll();` call remain present.
- The standalone Results view remains removed. Results are still rendered within their respective competition sections.
- No Open-Matchday feed data or manual records were changed.
- Hero artwork URL is referenced by CSS, but its repository binary asset is still pending.


## 2026-12-13 — follow-up JavaScript null-guard

- User supplied a live mobile screenshot showing the startup TypeError `Cannot read properties of null (reading 'addEventListener')`; therefore the previous claim that the startup issue was fixed was premature.
- Added null guards to optional `exportBtn`, `importFile`, and dynamically generated `uclRoundFilter` event targets. This prevents a missing optional control from aborting script initialization.
- The actual runtime on the user's mobile browser still needs verification using a cache-busted preview URL. Do not mark the page as fully validated until the user confirms it loads and all navigation targets display content.
- No competition results, fixtures, standings, penalties, or archived data were changed.


## 2026-12-13 — delegated selector event handling

- The user's latest report confirmed the prior null-guard patch did not resolve the runtime error. Re-inspection identified direct `addEventListener('change', ...)` bindings on dynamically generated domestic round selectors, plus a dynamic UCL selector.
- Removed direct bindings from replaceable selector nodes and moved change handling to one document-level delegated listener. Domestic selection updates the selected round, standings and match list; UCL selection updates its table and fixtures.
- This removes the identified class of null-node binding failures for the round selectors. Runtime verification in the user's browser remains outstanding; do not claim the page is fully fixed until the cache-busted commit preview is checked.
- No match data, fixtures, standings records, penalty records, or archived season data were changed.


## 2026-12-13 — eFootball home visual rebuild

- Replaced the stacked/conflicting home-only CSS overrides with one unified responsive style block. The five competition tiles now use distinct competition palettes, beveled/highlighted surfaces, brighter borders, depth/shadows and hover/focus states; mobile layout is two columns with Champions League spanning the row.
- Added an original SVG stadium hero banner at `assets/pesleague-efootball-banner.svg`, with four stylized footballer illustrations, PESLEAGUE HUB wordmark and 2026/2027 season label. This is an illustrative graphic, not a photorealistic collage.
- Main competition tile targets (`epl`, `laliga`, `seriea`, `ligue1`, `ucl`) and Additional targets (`bigwins`, `penalties`, `backup`) remain unchanged. Header/nav is hidden on the home view; internal section navigation remains via tile actions.
- Confirmed the HTML references the committed SVG path, all eight tile targets remain present, and the shared `renderUCL();renderAll();` initialization call remains present. No match data, fixtures, standings, manual results, penalties, Open-Matchday feed data, or 2025/2026 archive was edited.
- This change is isolated to branch `feature/efootball-visual-match-2026-12-13`; it has not been merged into `main`. Visual browser confirmation on desktop/mobile remains pending.


## 2026-12-13 — runtime null-reference fix after mobile preview

- User-provided screenshot showed `Cannot set properties of null (setting 'textContent')` at `renderBig()` around line 324.
- Root cause: the old standalone dashboard counter element `bigCount` and home counter `matchCount` were removed from the UI, but `renderBig()` and `renderHome()` still attempted to update them during the shared `renderAll()` pass.
- Updated both render functions to treat those removed counters as optional while continuing to render the existing `bigResults` content when that container exists. This prevents the null `textContent` exception and leaves match records untouched.
- This is a narrow runtime fix only. The user correctly rejected the cartoon SVG hero as not matching the agreed reference; do not present that banner as an acceptable final design. The intended real-player composite reference is available from the conversation's supplied image; replace the temporary illustrative SVG with the actual banner asset before asking the user to review the visual design again.
- No league data, results, fixtures, standings, disciplinary records, backup data, Open-Matchday feed, or 2025/2026 archive was changed. Main remains untouched.


## 2026-12-14 — real eFootball hero image uploaded

- User uploaded `assets/pesleague-efootball-banner-final.jpg` to this feature branch (416,684 bytes; Git blob `8a3351de97b0ab1e5df25a8199f705f99435590e`).
- The homepage hero CSS now references this real four-player banner instead of the temporary SVG illustration.
- Only the homepage banner asset reference was changed. League navigation, competition tiles, tables, match results, standings, UCL calendar/results, disciplinary records, backups, Open-Matchday logic and 2025/2026 archive were not modified.
- Main branch was not touched. Preview/mobile visual verification remains pending user review.


## 2026-12-14 — hero display and optional DOM error hardening

- User visual review showed the temporary illustrated hero was still displayed and the page surfaced a JavaScript null `textContent` error.
- Updated the hero to use the uploaded four-player JPG with a cache-busting asset query and adjusted the banner aspect ratio to match the wide artwork.
- Removed the extra HTML brand overlay so the artwork's own PESLEAGUE HUB title is not duplicated.
- Added a guarded text setter for optional home/status counters and backup import status writes to prevent null-node exceptions.
- No competition data, standings, results, UCL records, penalties, backup data, or Open-Matchday logic was intentionally changed. Main branch untouched; visual verification is pending.


## 2026-12-14 — competition tile logos and browser back navigation

- Replaced placeholder text glyphs on the five home competition tiles with the same competition logo assets already used in each competition section: Premier League, LaLiga, Serie A, Ligue 1, and UEFA Champions League.
- Added image sizing/shadow rules for desktop and mobile tiles while preserving each tile's existing league-specific color treatment and click target.
- Added history-aware view navigation: opening a competition tile creates a browser history entry; browser Back returns to the home screen and Forward reopens the selected competition. Direct hash links initialize the matching view.
- No league tables, fixtures, scores, UCL schedule/results, penalties, backups, or Open-Matchday data logic changed. Main branch untouched. Visual and mobile browser testing still requires user review.


## 2026-12-14 — follow-up fix: native competition links and browser Back

- Rebuilt the five competition tiles as real hash links (`#epl`, `#laliga`, `#seriea`, `#ligue1`, `#ucl`) so browser navigation has a native URL/history fallback, not only delegated JavaScript click handling.
- Added `popstate` and `hashchange` URL synchronization and a CSS home fallback when the URL has no competition hash. Browser Back should restore the home view without a refresh, including when a later script fails.
- Corrected malformed literal newline characters in the tile-logo CSS rules that prevented the logo image sizing rules from being parsed as intended.
- Corrected the Premier League logo source to its official SVG asset and the Champions League tile to the verified starball-only Wikimedia Commons asset; the other competition logo URLs remain the verified Commons file paths.
- Competition data, standings, fixtures, scores, discipline, backups, and Open-Matchday logic remain untouched. Main branch not changed. Requires visual verification in the new preview URL.


## 2026-12-14 — fix competition sections appearing below home tiles

- Root cause: tile navigation was changing the URL hash, but section visibility still depended on JavaScript-managed `.active` classes. The CSS `:target` fallback could reveal a competition section without reliably hiding the home view.
- Made hash-based visibility authoritative: all `.view` sections are hidden by default, the hash-targeted section is shown, and the home view is shown when no competition section is targeted. This makes the five home tiles navigate correctly even if delegated JavaScript does not run.
- Browser Back clears/restores the hash and therefore returns to the home view without refresh. No league data, results, fixtures, discipline, backups, or import logic changed. Main remains untouched; visual verification still required.


## 2026-12-14 — restore working view switching

- Root cause of the previous regression: a CSS override with `!important` hid every `.view` regardless of the `.active` class toggled by `showView()`. Also, `history.pushState()` does not reliably trigger CSS `:target` updates.
- Removed the conflicting hash-target CSS override and restored the existing `.view` / `.view.active` visibility model. The click handler continues to update history and `showView()` switches the active section. Added an initial `showView(currentView)` call so direct links and refreshes open the correct section. Back/Forward remain synchronized through `popstate` and `hashchange`.
- No competition data, match results, standings, disciplinary records, backup logic, or Open-Matchday feed logic changed. Main remains untouched; browser verification required.


## 2026-12-14 — remove remaining :target CSS navigation conflict

- Screenshot review showed the home screen remained visible while tile links were being activated. Inspection found three leftover CSS `:target` rules competing with the JavaScript `.view.active` state. The click handler uses `preventDefault()` and `history.pushState()`, so CSS `:target` was not a reliable source of truth and could suppress the newly active view.
- Removed the remaining `:target` visibility selectors. `.view.active` is now the sole authority for showing the selected page; `showView()` updates it and Back/Forward are synchronized by the existing history listeners. No data or tournament logic changed. Main remains untouched.


## 2026-12-14 — replace intercepted tile clicks with native hash navigation

- Further review of the active branch showed the tile click handler was still intercepting native anchor navigation, calling `pushState()` itself, and relying on a custom click path. Removed that interception. Tournament tiles now use their existing native `href="#epl"` / `href="#laliga"` / etc. links; the existing `hashchange` and `popstate` handlers resolve the destination and toggle `.view.active`.
- This removes the competing click/history path and restores normal browser hash navigation and Back/Forward behavior. Tournament content and stored data were not changed. Main remains untouched. Needs user browser verification.


## 2026-12-14 — explicit home-tile route activation

- User verification showed tournament tiles still appeared inert. Replaced reliance on native `hashchange` alone with an explicit delegated capture-phase handler for `a.home-tile[data-open]`: validate the destination section, prevent the default anchor action, push the matching hash into browser history, and call `showView(destination)` synchronously. Existing `popstate`/`hashchange` route sync remains for Back/Forward and direct links.
- Only the five tournament anchors are routed by this handler; the Additional toggle retains its separate behavior. No league data, results, discipline records, import code, or archived season changed. Test branch only; requires browser verification.


## 2026-12-14 — repair Additional service tile navigation

- Root cause: the three Additional tiles (Big Wins, Penalties, Backup) were `div` elements, while the delegated navigation handler only matched `a.home-tile[data-open]`; clicks therefore never opened their existing views.
- Converted those three tiles to hash links targeting the existing `bigwins`, `penalties`, and `backup` sections and broadened the delegated handler to `.home-tile[data-open]`. The same synchronous `showView()` and browser-history path now handles both competition and service tiles.
- Existing Big Wins rendering, penalty records/editing, backup export/import controls, localStorage keys, match data, Open-Matchday behavior, and the 2025/2026 archive were not intentionally changed.
- Branch-only fix pending preview/browser verification.


## 2026-12-14 — English top-scorers tables (feature branch)

- The Flashscore diagnostic completed successfully for all five competitions: HTTP 200, season metadata exactly `2026/2027`, and English/ASCII player names verified in the returned scorer rows.
- Added a production feed builder `tools/update_flashscore_top_scorers.py`. It fetches all five competitions, rejects missing/incorrect season metadata, empty lists, non-English player names, and invalid goal totals, then writes `data/top-scorers-2026-27.json`.
- Added `.github/workflows/update-top-scorers.yml`: manual run plus daily refresh; test-branch-only push trigger is path-limited to the workflow and script to avoid loops from generated JSON commits. The workflow writes only the dedicated scorer JSON file.
- Added a two-column `Player / Goals` table under each of EPL, LaLiga, Serie A, Ligue 1, and UEFA Champions League. Player and competition names are sourced in English. No team column or other statistics are shown.
- No match results, standings, manual entries, discipline records, Open-Matchday behavior, or 2025/2026 archive were modified. Changes remain on `feature/top-scorers-2026-27`; not yet merged to production.


## 2026-12-14 — Top-scorers feed successfully generated

- GitHub Actions run `49356696161` completed successfully. The script verified season `2026/2027` and English player display names for all five competitions, then generated and committed `data/top-scorers-2026-27.json` (1,319 rows total).
- Verified competition row counts: EPL 247; La Liga 262; Serie A 268; Ligue 1 215; UEFA Champions League 327.
- The generated data is a separate JSON feed. The website renderer adds only `Player` and `Goals` columns; it does not touch standings, fixtures, manual match results, discipline, Open-Matchday, or the 2025/2026 archive.
- Daily refresh is scheduled by `.github/workflows/update-top-scorers.yml`; the updater validates all five competitions before replacing the dedicated JSON file.
- Feature is ready for release review; the production `main` branch has not yet been changed.


## 2026-12-14 — Top-scorers feature released to main

- Merged PR #6 (squash commit `489d4b9cc4c24a5162aef8570630c6d5df6664f5`).
- Released the five English `Top Scorers` tables and the validated 2026/2027 JSON feed: EPL 247 rows, La Liga 262, Serie A 268, Ligue 1 215, UEFA Champions League 327.
- Daily refresh workflow is now on `main` and scheduled for 04:21 UTC. It validates all five competitions before writing only `data/top-scorers-2026-27.json`.
- GitHub Pages deployment and the existing Open-Matchday feed were triggered by the merge. No manual results, standings, discipline records, Open-Matchday source logic, or 2025/2026 archive were intentionally changed.

## 2026-12-14 — Scorer data source and manual-match priority

- Confirmed rule: for every match involving a club under Nikitin's or Zargana's control, screenshot-confirmed goals and player appearances are authoritative for BOTH teams in that match. They replace, rather than add to, Flashscore figures for those match appearances.
- For all other league matches, Flashscore may provide the baseline only after its player, club, appearance and goal fields pass validation. Competition views must aggregate statistics cumulatively through the currently selected round.
- Appearance definition: a player counts once if they started or entered as a substitute; unused substitutes count zero. No minutes-played or substitution-exit accounting is required.
- The currently published Flashscore JSON is untrusted: EPL has 247 listed players with exactly 3 goals each. The site renderer has therefore been changed on this feature branch to suppress the unverified feed rather than display misleading figures.
- Next implementation work: store screenshot-confirmed scorer and appearance records per match (including both clubs), reconcile them against the Flashscore baseline at match level, then render Player, Club, Games and Goals through the selected round. Do not change match scores, standings, discipline, Open-Matchday protection, or the 2025/2026 archive as part of this work.


## 2026-12-14 — Match-level scorer aggregation foundation

- Added a match-level player statistics contract to the feature branch. Each match may carry `statSource` (`screenshot` or `flashscore-verified`) and `playerStats` rows: `{player, team, appearances: 0|1, goals: non-negative integer}`.
- The validator requires controlled-club matches (including UCL controlled teams) to use `statSource: "screenshot"`. That record represents BOTH clubs in the match, so its per-match figures replace any external baseline for that match; aggregation does not add a second source for the same match.
- Added cumulative scorer aggregation through the selected domestic or UCL round and the requested columns: Player, Club logo, Games, Goals. Changing the round refreshes the scorer table.
- Games count is driven by `appearances`: 1 for a starter or substitute who entered, 0 for an unused substitute. Goal-only records are not enough to infer appearances.
- Important limitation: this is the storage/validation/aggregation foundation, not a complete data import. No screenshot-derived match rows or verified Flashscore baseline have been populated yet, so scorer tables correctly remain empty until match-level records are supplied. The unreliable aggregate JSON feed remains suppressed.
- No match scores, standings, discipline, Open-Matchday feed/protection, or 2025/2026 archive were changed. Changes remain on `feature/round-aware-scorers-manual-priority`; not deployed to `main`.


## 2026-12-14 — Scorer workflow scope corrected: Flashscore snapshots by round

- User clarified the intended source contract: Flashscore is the accepted source for scorer statistics. The project must import and display its supplied totals; it must not independently reconstruct appearances, inspect substitutions, reconcile goal incidents, or require match-level player validation.
- The match-level diagnostic direction (lineups, starters, substitution-in/out, penalty-event reconciliation) is no longer part of the scorer implementation plan. Its findings remain diagnostic history only and do not gate use of the aggregate Flashscore top-scorers feed.
- Required behavior: GitHub Actions refreshes Flashscore scorer tables daily; each successful refresh is retained as historical data, associated with the corresponding competition round, and made available to the site round selector. A selected round displays the scorer standings as captured for that round, including an in-progress round snapshot. The visible table is formatted for PESLEAGUE HUB rather than changing the source figures.
- The current single latest-snapshot JSON is insufficient for historical round selection. The next implementation step is a separate round-aware snapshot archive and a scheduled updater, without overwriting prior round snapshots. The existing scorer data, match results, Open-Matchday importer, discipline records, UCL fixtures/results and 2025/2026 archive must remain isolated.
- This work is on branch `feature/flashscore-scorer-snapshots-2026-27`, based on the scorer UI foundation. No changes to `main` or the published site have been made. The old match-level appearance/manual-priority model is superseded for this feature and must not be extended.


## 2026-12-14 — Two-source scorer model confirmed by user

- Scorer statistics must combine exactly two source types, with strict match-level source ownership:
  1. **Flashscore** supplies the general player statistics for all other championship matches.
  2. **User screenshots** supply the confirmed goal-scorer statistics for BOTH teams in each of our controlled matches.
- For a match covered by screenshots, the screenshot record fully replaces Flashscore's contribution for that match. Never add screenshot goals on top of Flashscore's goals for the same match; never double-count a player or goal.
- The replacement applies to both sides of the match, not only the club controlled by Nikitin or Zargana. A screenshot record is the authoritative scorer record for that whole match.
- Keep the daily Flashscore snapshots/history by competition round as the general baseline. Apply screenshot match records as replacements when producing the displayed round totals. Preserve the original Flashscore snapshot separately; do not mutate or discard the raw imported source data.
- Implementation dependency: to avoid double counting while retaining the Flashscore season totals, the integration must identify and remove the Flashscore contribution for each screenshot-covered match before adding the screenshot-confirmed contribution. If the available Flashscore feed exposes only cumulative totals and not match-level scorer contributions, do not pretend exact replacement is possible: first determine a reliable way to obtain the per-match Flashscore contribution (or otherwise reconcile the affected players) before enabling the combined totals. Do not simply add screenshot rows to aggregate totals.
- No independent reconstruction of appearances, substitutions or minutes is required. This rule concerns scorer/goal statistics. Existing league round selection must show cumulative standings as of the selected round, including an unfinished round.
- This source contract supersedes any earlier wording that treated the whole scorer table as Flashscore-only or required match-level appearance reconstruction. Keep all work on this feature branch; no production changes.


## 2026-12-14 — Flashscore scorer feed audit and per-match endpoint lead

- Audited the current feature-branch scorer code, updater, workflow and generated JSON. No code or data file was changed during this audit.
- Found a data-quality failure in the existing aggregate feed: all listed players in every competition have exactly 3 goals (EPL 247; La Liga 262; Serie A 268; Ligue 1 215; UCL 327). The current script's validation accepts this because it checks only integer/non-negative goals. Treat the existing aggregate JSON as invalid; do not use it for display or reconciliation.
- The current updater requests only `/tournaments/top-scorers`, so its rows have no match ID, round, team, or per-match contribution. It cannot perform the user's required screenshot replacement without double counting.
- Found supported upstream endpoints in the open-source scraper used by the workflow: paginated `/tournaments/results` returns match IDs and round labels; `/matches/player-statistics` returns player rows with team, starter flag, and typed per-player statistics. Its implementation calls Flashscore persisted queries `epmsse` and `epmsd` for the match.
- Next: validate real response fields and the goal-stat label across sample matches in each competition, then build per-match raw snapshots. Display totals must be calculated through the selected round by excluding each screenshot-covered match entirely from Flashscore contribution and substituting screenshot-confirmed scorer rows for both clubs.
- No event/substitution reconstruction is required. Preserve raw source data. Do not invent appearances if the source does not provide a reliable participation measure.
- No changes to production `main`, published site, Open-Matchday, standings, results, penalties, UCL records or 2025/2026 archive.


## 2026-12-14 — Live Flashscore per-match scorer probe passed (five competitions)

- Added a read-only GitHub Actions diagnostic on the scorer feature branch. It probes competition results, match details, and per-player match statistics; it does not write scorer feed data or any site data.
- Run **49377554637** completed successfully. Diagnostic artifact: `flashscore-match-statistics-diagnostic`, ID `16802965765`.
- All five competitions returned paginated completed-match results containing match ID, round, date, teams and score. First-page sample counts: EPL 108/149; La Liga 104/161; Serie A 108/149; Ligue 1 105/126; Champions League 108/198. All reported two pages at probe time; counts are live and must not be hardcoded.
- Per-match player statistics returned player and team identity, starter flag, and typed values. The confirmed goal field is named exactly `Goals` in every sampled competition.
- In each of the five sampled matches, sum of player `Goals` equaled the match score: Crystal Palace 2–1 Manchester United; Real Madrid 5–0 Osasuna; Atalanta 3–0 Genoa; Lyon 1–2 Marseille; Arsenal 2–4 Real Madrid. This validates the match-level goal contribution path.
- Match details return a distinct round string; domestic rounds parse as Round N, while Champions League uses a stage label such as `League phase - Round 6` and needs separate handling.
- Player/team IDs allow screenshot replacement for both clubs in a covered match. Do not derive games played from `is_starter=false`; it can include substitutes and unused players. Appearance/Games counting remains a separate unvalidated requirement.
- The diagnostic script was corrected to emit valid JSON newline formatting after inspecting the first artifact. The initial artifact is still interpretable; no second run was triggered by the bot-authored correction.
- Next: fetch every results page, obtain per-match player-statistics payloads, preserve immutable raw snapshots by match and round, validate goal totals against match scores, then integrate screenshot-covered match IDs as full replacements for both teams. No simple aggregate addition.
- Branch only. Production `main`, published site, Open-Matchday feed, results, standings, penalties, UCL fixtures and 2025/2026 archive remain untouched.


## 2026-12-14 — Controlled full-pagination diagnostic prepared (execution pending)

- Updated `tools/diagnose_flashscore_match_stats.py` in this feature branch (commit `91d5b02e85c1c9e7abb8b86cfd4a63c2313a3d91`).
- The diagnostic now requests every available results page for each of the five competitions, with a safety cap of 10 pages per competition. It records page counts, round labels, result-row fields and any availability flags.
- To avoid an uncontrolled burst of requests, it fetches player-statistics details for at most one sample match per results page (maximum 10 match samples across the five competitions if each has two pages). It prefers an explicit positive `has_player_statistics` flag where present.
- Each sampled match records player-statistic labels, player-level Goals sum and comparison with the match score. The run remains read-only and cannot write site/scorer/result data.
- The source update is committed, but a new GitHub Actions run has NOT yet been confirmed. Do not treat page-2 pagination, availability flags, or round coverage as validated until a successful run artifact is inspected.
- No production `main`, published site, Open-Matchday implementation, standings, match results, discipline, UCL fixture data or 2025/2026 archive was changed.


## 2026-12-14 — Controlled full-pagination Flashscore diagnostic verified

- GitHub Actions run **49378276267** (run #6) succeeded on the scorer feature branch at commit `91d5b02e85c1c9e7abb8b86cfd4a63c2313a3d91`. Artifact ID: `16802179163` (SHA-256 `fbc88b61d139dd9b5586841ab3875cacc413c93c020fd912d0cd240a0a5383ae`).
- All result pages were fetched: EPL 149 (100 + 49), La Liga 161 (104 + 57), Serie A 149 (100 + 49), Ligue 1 126 (105 + 21), UCL 198 (108 + 90). Counts are a dated snapshot and must not be hardcoded.
- Ten controlled per-match player-statistics samples were fetched (one per page). All returned player rows and a `Goals` statistic. Nine samples matched the final score. The only mismatch was Angers 1–2 Rennes, Ligue 1 Round 3: player Goals summed to 2 while the match ended 3 goals because Jordan Lefort had 1 Own goal. Future validation must reconcile own goals separately rather than reject this valid match.
- Page 2 was successfully read for every competition. UCL round values are strings such as `League phase - Round 1`, so domestic integer parsing must not be reused.
- The results rows had no `has_player_statistics` field in this run; the probe used its documented one-sample-per-page fallback. This is not evidence that statistics are unavailable.
- Diagnostic only: 10 stats calls, not full-season ingestion. No match/result, scorer feed, Open-Matchday, discipline, UCL fixture or archive data was changed; no production changes.
- Next step is a bounded immutable per-match snapshot design with player/team ID normalization and separate credited-goal/own-goal handling. Then implement screenshot match replacement for both teams and add reconciliation tests before any broad ingestion.


## 2026-12-14 — Top Scorers data architecture and field validation

- Added `docs/TOP_SCORERS_DATA_MODEL.md` to specify append-only raw match snapshots, per-competition indexes, derived round snapshots, incremental bounded fetching, player/team ID mapping, validation, and full-match screenshot replacement for both teams.
- Confirmed stat IDs `GOALS` and `GOALS_OWN`. For score checks, own goals count toward the opposing team's match score but do not count as personal league goals for the own-goal scorer. The Angers–Rennes sample demonstrates why a global player-goals sum is not enough.
- Reviewed `MATCH_MINUTES_PLAYED` in all 10 samples: field present on every player row; starters all had positive minutes; non-starters with 0 minutes were unused, while non-starters with positive minutes represented appearances. Treat this as a promising candidate for Games, not yet production-approved; broader validation required.
- Daily design is incremental and resumable, not a full historical stats refetch: fetch stats only for new/missing/changed completed match IDs, use bounded batches and retries, and preserve successful immutable snapshots.
- No site/scorer data was changed and no workflow ingestion was enabled. Open-Matchday, match results, standings, discipline, UCL fixtures and archive remain untouched. No production deployment.
- Next: implement and test a pure per-match normalization/validation layer before broad ingestion or scorer UI integration.


## 2026-12-14 — Per-match scorer normalizer implementation journal

- Added pure module `tools/top_scorers_normalizer.py` to normalize a single Flashscore match without network or file writes. It uses player/team IDs and statistic IDs `GOALS` / `GOALS_OWN`, with side-aware score reconciliation.
- Added five regression tests in `tools/test_top_scorers_normalizer.py`: regular goals, own goals, mismatch rejection, verified screenshot replacement of both teams, and pending screenshot non-replacement.
- Local verification: **5 tests passed**. The diagnostic GitHub Actions workflow now runs these unit tests before the bounded Flashscore probe; the workflow has not yet been rerun after this change.
- This is not yet an importer: no raw snapshots are fetched or stored, no site data is written, and no UI is enabled. Team ID canonical mapping, incremental collection, round keys, and appearance validation remain outstanding.
- Production, match results, Open-Matchday, standings, discipline, UCL fixtures and archive remain untouched.
- Next: run the updated workflow, add edge-case/round-parser tests, then build the bounded resumable snapshot collector.


## Top-scorers round parser hardening — 2026-12-14

- Added a standalone typed parser for domestic round labels and Champions League league-phase labels. Domestic labels are parsed only as domestic regular rounds; UCL labels such as `League phase - Round N` are parsed as league-phase rounds.
- Knockout labels (1/8-finals, Quarter-finals, Semi-finals, Final, and related labels) are classified as knockout stages and never converted into numeric league rounds.
- Added regression tests for domestic labels, UCL league-phase labels, knockout labels, cross-format rejection, and unknown/empty labels.
- Updated the Flashscore diagnostic workflow to discover and run all `test_top_scorers_*.py` suites and to trigger when either parser/test file changes.
- New files: `tools/top_scorers_round_parser.py`, `tools/test_top_scorers_round_parser.py`.
- Workflow and parser tests have not yet been executed by GitHub Actions. No importer, site UI, standings, results, discipline, UCL fixtures/results, or 2025/2026 archive data changed. Production `main` remains untouched.

- Further hardened the normalizer to reject statistic rows with missing/invalid IDs and duplicate player rows (including duplicate identity on the same team).
- Added regression cases for missing and duplicate statistic IDs, duplicate player identity, empty/malformed player-statistics payloads, home/away team mismatch, valid 0–0 reconciliation, and own-goal-only reconciliation. These extend the prior five normalizer tests; execution remains pending.


## Top-scorers validation result — 2026-12-14

- GitHub Actions workflow run **49380880103** completed with **SUCCESS** on commit `7d1c549f9abdcad8c9b6e73388d29cc037b12231` in `feature/flashscore-scorer-snapshots-2026-27`.
- The unified test command discovered and passed **17/17 tests**: 12 normalizer tests and 5 domestic/UCL round-parser tests. The log explicitly reports `Ran 17 tests` and `OK`.
- The read-only Flashscore match/player-statistics diagnostic step also completed successfully, and the diagnostic JSON artifact was uploaded (artifact ID `16803453029`, SHA-256 `13db32defd7593b77d1d58ede2e1eb58145b936dea98d22d0b67e69efb2aaf2b`).
- This validates the current test suites and the diagnostic workflow, not yet a production scorer importer or the reliability of minutes-played across every match.
- No production `main` changes or edits to site UI, standings, match results, discipline, UCL fixtures/results, Open-Matchday import logic, or the 2025/2026 archive.


## 2026-12-14 — Expanded bounded Flashscore minutes validation prepared

- Extended `tools/diagnose_flashscore_match_stats.py` to inspect `MATCH_MINUTES_PLAYED` in up to three evenly spaced, unique completed matches per competition (maximum 15 detailed-statistics requests across EPL, La Liga, Serie A, Ligue 1 and UCL).
- The diagnostic still paginates the full results index under the existing 10-page-per-competition safety cap, but detailed match-statistics calls remain strictly capped. It records missing/malformed minutes fields, duplicate player IDs, zero/positive minute counts, starter/substitute breakdowns and observed minute range.
- This is a read-only diagnostic only. It does not create a production Games value, populate scorer snapshots, or change any site data. No conclusion about Games reliability is approved until the resulting artifact is inspected.
- Change commit: `c9e3812950179889bde78e28071c9b268aa7e17c`. GitHub Actions execution for this commit has not yet been confirmed; bot-authored pushes may not trigger the workflow automatically.
- No production `main`, Open-Matchday implementation/feed, standings, match results, discipline, UCL fixture/result data or 2025/2026 archive was changed.


## Initial Flashscore minutes diagnostic outcome — 2026-12-14

- GitHub Actions run **49381614883** completed with **SUCCESS** on commit `c9e3812950179889bde78e28071c9b268aa7e17c` in `feature/flashscore-scorer-snapshots-2026-27`. The unified test command passed **17/17** normalizer and round-parser tests; the read-only diagnostic completed and uploaded artifact **16803578674** (SHA-256 `95a37797edb744f587027c7b6ae4036234dc1697b1974e1c176cd36a5cd7aeed`).
- All five competitions completed results pagination under the existing safety cap and produced three evenly spaced detailed-match samples each (15 requests maximum). Fourteen samples returned player statistics; one UCL qualification-stage sample (`Qualification - 1/8-finals`) had no player statistics and is not part of the league-phase appearance assessment.
- Across the 14 samples with player statistics: **614 of 615 player rows** had exactly one valid `MATCH_MINUTES_PLAYED` value. There were **433 positive-minute rows**, **181 zero-minute rows**, no duplicate player IDs, no malformed/duplicate minutes-stat rows, and no missing minute values. One La Liga Round 1 row (Johan Mojica, Alaves–Getafe) had an empty statistics array and therefore no minutes stat.
- All 22 starters in each sampled match had positive minutes. Substitutes with positive minutes had entered the match; substitutes with zero minutes had not. This supports the provisional rule **Games = MATCH_MINUTES_PLAYED > 0**, while rows with no minutes stat must remain unknown rather than being counted as zero.
- This is encouraging but still only 14 matches across five competitions. It does **not** establish complete season-wide coverage or authorize production display of Games. The next diagnostic is being expanded to ten evenly spaced matches per competition (up to 50 detailed-statistics requests) before a production decision.
- The diagnostic is read-only. No scorer feed, site UI, match results, Open-Matchday, standings, discipline, UCL fixture data, or 2025/2026 archive was changed; `main` and the published site remain untouched.


## Expanded Flashscore minutes diagnostic outcome — 2026-12-14

- GitHub Actions run **49382554851** completed with **SUCCESS** on commit `41475283f7d9afe2e6ee9581a2cc55fdc5152e8c`. All **17/17** normalizer and round-parser tests passed; the read-only diagnostic uploaded artifact **16805457532** (SHA-256 `6cf271a846fe1c1721b9ce8fd96887130b7e0d8bdce0ffcc4556ccc6a4c0a119`).
- Expanded sampling: **10 evenly spaced matches per competition**, 50 total. Player statistics were available for **48/50** samples. Both unavailable samples were UCL qualification-stage matches (`Qualification - 1/8-finals`); all **six sampled UCL League-phase** matches had player statistics.
- The 48 available samples contained **2,093 player rows**: 2,092 valid minutes values, one row with no minutes-stat ID due to an empty statistics array, no missing minutes values, no malformed/duplicate minutes-stat rows, and no duplicate player IDs. Counts: **1,509 positive minutes**, **583 zero minutes**.
- All **1,056 starters** in the 48 samples with player statistics had positive minutes. Substitute rows: **453 positive** and **583 zero**. This supports **Games = MATCH_MINUTES_PLAYED > 0** when the statistic exists.
- Appearance handling: positive valid minutes = one appearance; valid zero = no appearance; missing minutes statistic = **unknown**, not zero. If a match has no player-statistics payload, do not synthesize appearances. Never infer appearances from `is_starter` alone.
- This expanded sample is sufficient to proceed with the guarded Games implementation in the scorer data model, but it does not guarantee full-season source coverage. Preserve unknown states and quarantine incomplete matches.
- Raw goal-total discrepancies also appeared in the artifact, several involving own-goal rows. They must be assessed through side-aware `GOALS` / `GOALS_OWN` reconciliation; own goals must not become personal scorer goals. This is separate from the minutes validation.
- Read-only run: no production `main`, site, results, standings, Open-Matchday, discipline, UCL fixtures, or 2025/2026 archive changed. Next step is the bounded raw per-match snapshot collector and derived round snapshots, on the feature branch only. Both status documents must continue to be updated for each project change.


## 2026-12-14 — First bounded snapshot collector implementation journal

- Added branch-local `tools/top_scorers_snapshot_collector.py` and its unit tests. It fetches a capped paginated results index, processes at most ten new completed matches per competition per invocation by default, and stores raw responses in content-hash-named revision files with a separate index manifest.
- The normalizer must reconcile both team scores, including opponent own goals, before a match is marked validated. Incomplete/mismatched records are quarantined rather than represented as zero-goal matches.
- Per-player appearance status is recorded as yes for positive `MATCH_MINUTES_PLAYED`, no for valid zero, and unknown for absent/malformed minutes. The exact raw player-statistics payload is retained.
- Workflow path filters now include the collector and tests. This is implementation only: no live collection was run, no scheduled workflow was enabled, and no site/UI/data integration has occurred.
- Follow-up: run the unit suite in GitHub Actions; then verify source result-status shape and perform a bounded live smoke test into a disposable directory. Do not commit live raw data until inspected. Canonical club/player mapping, screenshot replacement, and round aggregation remain future steps.
- No production or Open-Matchday files/data were changed.


## Snapshot collector CI validation — 2026-12-14

- GitHub Actions run **49387220445** (run #13) completed successfully. The unified suite passed **23/23 tests**, including all six new collector tests.
- Collector test coverage confirmed successful raw snapshot persistence, immutable hash-addressed raw file on repeat run, no duplicate detail/statistics requests for an already validated match, completed-status/score gating, request caps, and quarantine for score mismatch.
- The workflow's separate read-only Flashscore diagnostic completed for all five competitions and uploaded artifact **16806233266** (SHA-256 `eb486faf870f56804998a1973cde9adab4e8cef404111630657ddde487ec5986`).
- Important: the CI did not invoke the collector against live matches. No live snapshots were imported or committed. Exact result-row status values still need verification, followed by a bounded smoke test in a disposable directory.
- Production site and Open-Matchday remain untouched. No scheduler, scorer UI, screenshot replacement, or round aggregate was enabled.


## Screenshot scorer evidence batch 01 captured (2026-12-15)

- Added pending evidence ledger `data/top-scorers/manual-evidence/2026-12-14-screenshot-batch-01.json` on the Flashscore scorer feature branch; commit `616e358bbe63a4632336d9ba11c851034cbcb3dc`.
- Captured eight matches with scores and goal scorers/minutes from the user-provided screenshots: two each in Serie A, Ligue 1, EPL and La Liga.
- Kept all eight records pending exact match-ID and canonical team/player-ID review. They are not marked `manual_verified`, not included in round aggregates, and do not override Flashscore yet.
- No Open-Matchday feed/importer, production website, match results, standings, discipline, custom UCL fixtures/results or archive data was changed.
- Next: resolve exact raw match IDs and reviewed stable identities, then run the builder tests and generate cumulative snapshots without duplicate Flashscore contributions.

## Top scorers — diagnostic artifact inspection (2026-12-15)

- Inspected run `49651888530` artifact. The read-only diagnostic scans paginated results but samples at most 10 detailed player-statistics matches per competition; the live collector smoke writes only one raw match per competition. This is not a full historical season import.
- Results-feed rows observed: EPL 159/159 completed; La Liga 167/167; Serie A 159/159; Ligue 1 131/131; UCL 206 total with 116 completed League phase rows. Counts describe feed rows, not a verified PESLEAGUE season fixture census.
- All five smoke raw snapshots contain normalized scorer rows, stable Flashscore player/team IDs and `score_reconciled` validation. They remain in the temporary Actions artifact and were not committed or used by the site.
- Seven of eight screenshot fixture pairs resolve to exact Flashscore Round 1 pairings; PSG–Rennes remains unresolved. Existing resolver aliases already include Paris Saint-Germain / PSG / Paris SG. Screenshot records remain pending; no manual replacement or additive merge occurred.
- Next: implement controlled resumable backfill with durable batch artifacts and completeness checks; resolve the remaining fixture using the full paginated results set; then review player/team identity mappings. No site/Open-Matchday data changes.
- Production `main`, website, standings, discipline, UCL custom calendar/results and archive are unchanged.

## Resumable Flashscore scorer backfill workflow (2026-12-15)

- Added `tools/run_top_scorers_backfill.py` to run one controlled incremental collection batch across the five configured competitions (EPL, La Liga, Serie A, Ligue 1, UCL). Default is 25 new matches per competition per run; accepted range 1–100.
- Added manually dispatched workflow `.github/workflows/backfill-top-scorers.yml`. It runs scorer unit tests, starts the Flashscore scraper, processes the next batch, commits immutable raw snapshots and per-competition indexes to this feature branch, and uploads a batch report. Subsequent runs resume from committed indexes and do not refetch already validated matches.
- The collector's existing pagination safety cap remains 10 pages per competition. The batch workflow fails closed when any match is quarantined; inspect the report and resolve source/schema issues before continuing.
- This workflow has been created but not yet dispatched or runtime-validated. No claim of successful data collection is made. The default branch and published site remain unchanged.
- Next: dispatch the workflow with default batch size, inspect unit-test and scraper results, verify the committed index/raw snapshot counts and remaining candidates, then repeat batches until all eligible fixtures are covered. Build cumulative round tables only after completeness and screenshot replacement review.


## 2026-12-15 — Backfill safety review

- Code review found the report writers were appending a literal escaped backslash-n instead of a real line ending; corrected both the backfill report and screenshot fixture-resolution report writers.
- Restricted the generic incremental backfill to the four domestic leagues. UCL is explicitly reported as excluded until the reviewed PESLEAGUE-specific 26-club / five-round fixture mapping is available; generic Flashscore League phase results must not silently widen the agreed custom UCL scorer scope.
- The backfill workflow has still not been dispatched. These are source-level corrections only; no live match data was fetched or committed by this review.
- `main`, the published site, Open-Matchday data, standings, results, discipline, custom UCL fixtures/results and the 2025/2026 archive remain untouched.


## 2026-12-15 — UCL calendar replaced with Nikitin's five-round schedule

- Replaced the previous UCL fixture pairings/order in `index.html` with the 65 fixtures supplied by Nikitin for rounds 1–5. Kept the existing 26 canonical site team names, mapping abbreviations/variants (МС, Манчестер Юн, Боруссия Д, Атлетико М, Лиль, РЕАЛ, ИНТЕР, РОМА, ЛИВЕРПУЛЬ) to the existing display names.
- Structural validation passed: 5 rounds, 13 matches per round, all 26 teams appear exactly once in every round, and no unknown team labels remain.
- Existing UCL standings, selected-round rendering and result records continue to use the same canonical team names and round numbers. No match scores/results were added, edited or deleted; no standings, discipline, Open-Matchday feed, scorer snapshots, domestic competitions, production `main`, published site or 2025/2026 archive were changed.
- Feature-branch commit: `a95d001571dc86d28119fddf9eb45aa22a3c0d81`. This commit updates the working feature branch only; it is not a production deployment.


## 2026-12-16 — Backfill push-trigger default fix

- The first push-triggered backfill run `49656209002` executed all 35 scorer unit tests successfully, then stopped before collection because the workflow passed an empty `inputs.max_new_matches` value on a `push` event. No scraper collection, raw snapshots, indexes, or scorer data were written by that run.
- Updated the workflow to use the explicit dispatch input when present and fall back to batch size 25 for push-triggered runs. The change is limited to the scorer feature branch.
- The 8 screenshot match records remain pending exact fixture/player/team identity review and are not included in scorer aggregation. The UCL collector remains excluded pending the custom 26-team / five-round mapping.
- No production `main`, published site, match scores, standings, discipline, Open-Matchday feed/protection, or 2025/2026 archive was changed.
- Next: inspect the automatically triggered retry, confirm the collector's actual run result and preserve any quarantined evidence before considering further batches.

## 2026-12-16 — UCL neutral-fixture scorer scope enabled

- Added a UCL scorer fixture allowlist derived from the approved five-round / 65-match PESLEAGUE calendar. It contains 32 neutral (non-owner) pairings; all seven Nikitin/Zargana controlled clubs are excluded from this Flashscore path.
- The backfill runner now includes UCL and passes the allowlist to the collector. Only completed Flashscore League-phase fixtures matching an allowed home/away pair can be snapshotted; qualification/knockout fixtures and all owner-team fixtures are excluded.
- Added English-to-canonical team aliases and tests for exact allowlist filtering. The expected completed neutral scope is 26 matches, pending confirmation from the next live Flashscore run. No UEFA or other source is used for scorer verification.
- No production site, manual match results, standings, discipline, Open-Matchday feed/protection or 2025/26 archive was modified.
- Next: inspect the Actions run for the runner update, validate the 37-test suite and Flashscore UCL counts, inspect skipped/quarantined evidence, then continue bounded collection until coverage is complete.

## 2026-12-16 — Backfill report and push-conflict correction

- Actions run `49734391139` completed collection and uploaded its report: 25 matches each in EPL, LaLiga, Serie A and Ligue 1, and 11 completed fixtures in the neutral UCL allowlist (111 total; 0 quarantined). The UCL feed exposed 206 result rows, but only 11 completed rows matched the exact 32 approved neutral fixture pairs. The planned 26 completed UCL fixtures remain unverified.
- GitHub rejected the data push (`fetch first`) because the feature branch advanced after the job checkout. The batch's raw snapshots/indexes were created in the ephemeral runner workspace but were not committed; only the report artifact remains. This run checked out SHA `bd245ae...`, before the later regex whitespace fix.
- Workflow correction: rebase the generated data commit onto the latest feature branch before push; use default batch size 25 for push-triggered runs and explicit input only for workflow dispatch.
- No production site, `main`, manual results, standings, discipline, Open-Matchday data/protection, or 2025/2026 archive was modified.
- Next: validate a fresh run on current HEAD and verify the committed data; investigate the UCL 11-vs-26 discrepancy against Flashscore only. Do not publish scorer totals until fixture coverage and screenshot overrides are validated.


## Flashscore scorer backfill — post-deduplication verification queued (2026-12-16)

- Diagnostic workflow run #49746175061 completed **SUCCESS** on feature branch head `116928cf21430f66df559fad10af26a97b82c843`; all **38/38** scorer unit tests passed, including duplicate-result-row deduplication regression.
- This was the per-match statistics diagnostic workflow, not the resumable backfill. Its disposable smoke inspected one UCL candidate and screenshot fixture resolution; it did not validate the new full backfill coverage report or persist a new scorer batch.
- The backfill workflow supports `workflow_dispatch` (default 25 new matches per competition) and push-triggered execution when its workflow file or runner changes. No workflow-dispatch connector action is available in this session, so a minimal workflow-file update will be used to trigger the same bounded 25-per-competition backfill on the feature branch.
- Next verification: confirm backfill run completion, 38/38 tests, per-competition processed/remaining counts, UCL exact 32-pair coverage and duplicate-row diagnostics, then verify pushed index counts and update this record with actual results.
- No scorer UI/aggregates, production/main, published site, Open-Matchday results/standings/discipline, custom UCL results or 2025/26 archive changes.


## 2026-12-16 — Flashscore scorer backfill run #49747636161 verified

- Actions run #49747636161 completed SUCCESS on `feature/flashscore-scorer-snapshots-2026-27`; all 38/38 scorer tests passed.
- Collector saved 25 new matches each for EPL, LaLiga, Serie A and Ligue 1 (100 total). Remaining candidates: 54, 62, 54 and 30 respectively. No errors/quarantines; Ligue 1 skipped one match lacking player-statistics data while attempting 26 to save 25.
- Duplicate rows excluded: EPL 9, LaLiga 5, Serie A 9, Ligue 1 5; UCL 8.
- UCL report: 12 eligible unique completed neutral fixture pairs, already present in the index; 0 new UCL matches this run. Of 32 approved neutral pairings, 20 are unmatched in the current Flashscore result feed. A reported 0 remaining *new candidates* is not complete fixture coverage. Keep UCL open and investigate the 20 unmatched pairs via Flashscore only.
- Immutable snapshots/indexes pushed by data commit `8e2242208043395507569c48c24821b4b85438b4`. Artifact: `top-scorers-backfill-batch` in run #49747636161.
- No production site/main, Open-Matchday results/standings/discipline, custom UCL results or 2025/26 archive changed. No scorer tables published.
- Next: continue domestic batches and resolve UCL unmatched fixture coverage; keep pending screenshot identity review as a blocker to final scorer aggregation.


## 2026-12-16 — Top-scorers continuation batch requested

- Reference baseline: backfill run #49747636161 completed successfully and persisted 25 new matches per domestic league. Remaining Flashscore candidates at that point: EPL 54, LaLiga 62, Serie A 54, Ligue 1 30. UCL: 12 unique eligible neutral fixtures indexed; 20 of the 32 approved neutral pairings were unmatched in the current feed and remain unresolved.
- Workflow trigger commit: 01727823a134f9e877c9fc744ea302f01d239a93. A rerun of the previous backfill job was requested. At journal update time, GitHub had not returned a new job record/result; therefore this is a request only, not a verified new collection batch. No new match rows or aggregate values are claimed.
- No Open-Matchday results, standings, discipline, manual records, production site, or 2025/26 archive changed. Scorer data remains isolated to the feature branch; screenshot evidence batch 01 remains pending identity review.
- Next: inspect the rerun, verify all 38 scorer tests and the complete batch report, confirm immutable snapshots/indexes were pushed, then proceed with the next bounded batch. Resolve UCL unmatched pairings using Flashscore only.


## 2026-12-16 — Flashscore scorer continuation batch #49753730381 verified

- Workflow run #7 / ID `49753730381` completed **SUCCESS** on feature-branch trigger commit `01727823a134f9e877c9fc744ea302f01d239a93`. All workflow steps completed, including the scorer unit-test step, bounded collection, commit/push and artifact upload.
- Verified persisted index manifests on the feature branch: EPL **146**, LaLiga **150**, Serie A **146**, Ligue 1 **126** unique indexed matches. Compared with the prior documented batch baseline, this run added **25 matches per domestic league (100 total)**. Immutable raw snapshots and indexes are present in the branch.
- UCL index remains **12** unique eligible neutral fixtures; this run did not increase UCL coverage. The unresolved 20 of 32 approved neutral pairings remain open; do not claim full UCL coverage or include unmatched fixtures.
- Batch artifact `top-scorers-backfill-batch` uploaded (artifact ID `16978061239`). No scorer aggregate/UI has been published. Screenshot batch 01 remains pending exact match/player/team identity verification and is excluded from totals.
- No production/main, published site, Open-Matchday results/standings/discipline, custom UCL results, or 2025/26 archive changed.
- Next: continue domestic bounded batches from the persisted indexes; separately resolve UCL unmatched fixtures through Flashscore only and review screenshot identities before building scorer aggregates.


## 2026-12-16 — Next bounded domestic scorer batch triggered

- Added a workflow-only trigger commit `bcc7744f93b3b67cd8e80e32358214b8bab9c1fd` on the scorer feature branch to request the next default batch (25 new matches per domestic competition), resuming from committed indexes.
- The commit is confirmed, but GitHub had not yet returned a workflow run for this SHA at documentation time. Collection is **not** claimed to have started or completed. Check for the new Actions run before attempting another trigger.
- No production/main, published site, Open-Matchday data, manual results, discipline, or 2025/26 archive changed.


## 2026-12-16 — Backfill run #49755838416 completed and audited

- GitHub Actions run #8 / ID `49755838416` completed **SUCCESS**. Unit tests, collection, immutable snapshot/index commit and artifact upload all succeeded.
- Audited artifact `top-scorers-backfill-batch` (ID `16979091134`). It reports **20** newly processed matches: EPL 4, LaLiga 12, Serie A 4, Ligue 1 0; UCL 0. No errors, quarantines, or matches skipped for missing player statistics. Current feed candidates remaining: 0 in all competition scopes.
- Verified persisted index counts after this run: EPL **150**, LaLiga **162**, Serie A **150**, Ligue 1 **126**, UCL **12**. Compared with the prior committed baseline (146 / 150 / 146 / 126 / 12), this run added exactly 20 domestic match snapshots. This is not 100 new matches; do not describe it as such.
- UCL remains incomplete against the approved 32 neutral-pair allowlist: 12 eligible fixture pairs found, **20 unmatched**. A zero remaining-candidate counter means the current Flashscore feed has no further candidates, not that the UCL allowlist is fully covered.
- No scorer aggregate or UI has been published. Screenshot evidence batch 01 remains pending exact match/team/player ID verification and is excluded from totals.
- No production/main, published site, Open-Matchday match results/standings/discipline, custom UCL results, or 2025/26 archive changed.
- Next: investigate the 20 UCL unmatched approved pairs against Flashscore data without expanding the allowlist; then resolve screenshot evidence identities and build/test cumulative scorer aggregates with screenshot replacement and no double counting.


## 2026-12-16 — Screenshot evidence identity audit #49757767537

- Added an offline, read-only audit workflow and ran it successfully (run #2 / ID `49757767537`; artifact `screenshot-scorer-identity-audit`, ID `16979882219`). It scanned committed raw player-statistics snapshots across all five competitions; no evidence records were promoted and no scorer aggregates were changed.
- Exact home/away fixture matches resolved for 7 of 8 screenshot records: Inter–Monza `8Mn7Y8Zh`; Torino–AC Milan `dQiVS43U`; Toulouse–Lyon `C82JQZdK`; Newcastle–Liverpool `4xKntFxe`; Manchester City–Bournemouth `ILLvry8r`; Real Madrid–Real Sociedad `EXneuDoD`; Barcelona–Athletic Bilbao `0Atuqenl`.
- Paris Saint-Germain–Rennes has only a **reversed-orientation** Flashscore pairing (`Rennes–PSG`, candidate ID not eligible as an exact replacement). It remains unresolved; do not substitute the reversed fixture.
- Exact, order-independent player-name lookup across all competition snapshots found one unique Flashscore player ID for **23 of 25** screenshot scorer entries. Two remain unresolved: Erling Haaland (not present in the committed player-stat snapshots; Flashscore profile lookup separately identifies `UmV9iQmE`, but this has not yet been promoted into the evidence ledger) and the screenshot name “Rodrigo” for Barcelona (no exact identity found; do not guess Rodri/Rodrygo).
- Despite the 7 fixture matches and 23 unique player IDs, the entire screenshot batch remains `pending_match_identity_review`: the PSG–Rennes exact fixture is unresolved, and two player IDs require final review. Keep all 8 screenshot records excluded from cumulative aggregates until the policy gates are met; no double counting is permitted.
- No production/main, published site, Open-Matchday match results/standings/discipline, custom UCL results, or 2025/26 archive changed.
- Next: resolve the exact PSG–Rennes fixture and confirm the Barcelona scorer label “Rodrigo”; then complete the evidence ledger's reviewed stable IDs and only afterward build cumulative scorer aggregates.


## 2026-12-16 — Barcelona screenshot scorer label confirmed

- User explicitly confirmed that the Barcelona–Athletic Club screenshot scorer recorded as “Rodrigo” is **Rodri**. The screenshot evidence ledger label was corrected to `Rodri`; no player ID was guessed or inserted by this edit.
- The corrected evidence record remains pending identity audit. Re-run the read-only cross-competition identity workflow to resolve Rodri's exact stable Flashscore player ID. The complete eight-match screenshot batch remains excluded from scorer aggregates until all match/team/player identity gates pass; PSG–Rennes exact home/away fixture remains unresolved.
- No scorer aggregates/UI, production/main, published site, Open-Matchday results/standings/discipline, custom UCL results, or 2025/26 archive changed.


## 2026-12-16 — Screenshot identity audit resolved and manual replacements prepared

- Updated the read-only screenshot identity audit with one narrowly scoped fixture exception, backed by the LFP's official notice that the Ligue 1 Round 1 PSG–Rennes pairing was inverted to Rennes–PSG at Roazhon Park on 2026-08-23. The audit still rejects generic reversed-orientation matches. Source: https://ligue1.com/fr/articles/l1_article_5699-j1-psg-rennes-inverse-l1-2627.
- Latest audit run #49761027006 completed SUCCESS. All 8/8 screenshot fixtures now resolve to a single Flashscore match ID; PSG–Rennes resolves as the documented official venue reversal to p2AX2W4D (Round 1, 2026-08-23).
- All 25/25 scorer identities now have unique stable Flashscore player IDs. Rodri was confirmed by the user and resolved to K0G8DB00 for Barcelona. Erling Haaland was resolved by his exact Flashscore profile UmV9iQmE, with the profile identifying Manchester City.
- Added per-competition manual.json ledgers for EPL, LaLiga, Serie A and Ligue 1. Each of the eight screenshot records is marked manual_verified, covers both canonical team IDs, and stores player IDs/team IDs/goals. The screenshot rows replace the complete Flashscore scorer contribution for both teams in that match; they are not additive.
- The PSG–Rennes PESLEAGUE screenshot score remains the user-provided game result (3–1); the real-world Flashscore fixture identity is linked only by the officially inverted Round 1 pairing. Do not overwrite screenshot score/scorers with the real-world score.
- No scorer aggregate snapshots or UI have been built yet. Next: complete the diagnostic/unit-test workflow, run the cumulative Round 1 builder for the four domestic competitions, verify that all eight IDs are listed as screenshot replacements and that totals reconcile without duplicates, then proceed to UI preview.
- Production/main, published site, Open-Matchday results/standings/discipline, custom UCL results, and 2025/26 archive remain untouched.


## 2026-12-16 — Round 1 scorer snapshots and domestic UI integration

- Added `tools/build_verified_top_scorers.py` and feature-branch workflow `.github/workflows/build-top-scorers-round1.yml`. The workflow installs the collector dependency, runs all scorer regression tests, checks inline application JavaScript syntax with Node, builds four domestic cumulative Round 1 snapshots, verifies that screenshot replacement IDs match the per-competition manual ledgers, rejects duplicate match IDs, and commits only the four round JSON files to the scorer feature branch.
- Latest build run #49761646279 completed SUCCESS. All **38/38** scorer tests passed; inline browser JavaScript syntax check passed; Round 1 builder validation passed; generated snapshots were pushed in commit `98c9d67`.
- Verified Round 1 output: EPL — 10 matches, 26 scorers, 27 goals; LaLiga — 10 matches, 27 scorers, 29 goals; Serie A — 10 matches, 21 scorers, 25 goals; Ligue 1 — 9 matches, 22 scorers, 27 goals. Each competition has exactly 2 screenshot replacements; all eight expected screenshot match IDs are attributed to `source=screenshot`, not double-counted with Flashscore.
- Connected the domestic competition Top Scorers panels in `index.html` to the generated round snapshots. The table now shows rank, player, club logo/name, matches, and goals. Matches played displays `—` because appearance/minutes coverage has not yet been formally validated; no zero or estimated appearance count is shown. No goals-per-match average is displayed.
- Round selectors now use the existing competition-key mapping so choosing a different round requests that competition's corresponding cumulative snapshot. Only Round 1 snapshots exist at this stage; later rounds show a clear not-yet-built message. UCL scorer panel remains outside this domestic snapshot integration while its approved fixture coverage is incomplete.
- The updated page and all scorer data remain on `feature/flashscore-scorer-snapshots-2026-27`. No live preview deployment, merge to main, production site update, Open-Matchday data, standings, discipline, custom UCL results, or 2025/26 archive changes were made.
- Next: validate the page visually in a separate preview environment, then collect/validate appearance data before populating the matches-played column; continue later-round snapshots only after their match-stat coverage is ready.


## 2026-12-16 — Scorer table ranking and mobile layout refinement

- Refined domestic scorer table presentation in `index.html`: tied goal totals now share the same competition place (e.g. 1, 1, 3), with ordering inside a tie remaining deterministic by player name.
- Added a 440px minimum table width inside the existing horizontal-scroll wrapper so long player and club names remain readable on narrow phone screens instead of being squeezed into unreadable columns.
- Re-ran feature workflow #49762317635 after the UI change. Result: SUCCESS. Regression tests passed, inline application JavaScript syntax check passed, and cumulative Round 1 snapshot validation passed. The four Round 1 JSON snapshots remained unchanged; this was a presentation-only refinement.
- No preview deployment was made: the repository's available same-origin preview workflow is for the separate Scorer V2 prototype on `main`, not this cumulative Flashscore snapshot UI. Do not use it as though it previews this branch. Do not deploy this feature branch through the production Pages source. A dedicated isolated preview host is still required before asking the user to visually approve the layout.
- Production/main and published site remain untouched. Next: provide a genuine isolated visual preview, then verify the mobile layout and logos in a browser; separately validate appearance counts before populating matches played.


## 2026-12-16 — Verified matches-played aggregation added

- Extended `tools/top_scorers_round_builder.py` to aggregate matches played from per-match `appearances` / `MATCH_MINUTES_PLAYED` records. Minutes > 0 count as an appearance; exactly 0 does not. A missing player row or null minutes marks the count unknown, not zero.
- For fixtures replaced by user screenshots, Flashscore appearance data is deliberately ignored. A player listed as a screenshot scorer is confirmed to have appeared in that gameplay match (one match); non-scorers from that fixture remain unknown because the screenshot does not establish their participation.
- Added regression coverage for positive minutes, zero minutes, null/missing minutes, and screenshot scorer participation. Latest workflow #49763155777 completed SUCCESS: **41 tests passed**, inline JavaScript syntax passed, and all four cumulative Round 1 snapshots rebuilt and validated.
- Verified output now has a confirmed matches-played value for every scorer in Round 1: EPL 26/26, LaLiga 27/27, Serie A 21/21, Ligue 1 22/22. Every listed scorer currently has one confirmed appearance. Goal totals and match totals remain unchanged: EPL 27 goals/10 matches; LaLiga 29/10; Serie A 25/10; Ligue 1 27/9.
- Initial validation found one Flashscore appearance row with null minutes (LaLiga match E75kfwuq); this was correctly retained as unknown rather than treated as zero or rejected. A concurrent branch update also caused one snapshot push rejection; the build workflow now rebases before pushing, and the subsequent build completed successfully.
- Domestic scorer UI now displays the verified matches-played values in the M column. Table ties share the same place, and narrow mobile widths use horizontal scrolling to keep player/club names readable.
- Dedicated isolated visual preview remains un-deployed. The existing same-origin preview workflow in `main` belongs to the separate Scorer V2 prototype and was not reused or modified. No production/main deployment, published site changes, Open-Matchday data, UCL data, or 2025/26 archive changes were made.


## 2026-12-16 — Isolated static Round 1 visual preview prepared

- Added `scorers-round1-preview.html` to the feature branch. It renders the four domestic Round 1 scorer tables with club crests, players, competition place (ties share a place), confirmed matches played, and goals.
- This is a static, read-only snapshot preview. It contains no application JavaScript, does not read or write localStorage, does not load the user's live PESLEAGUE database, and cannot alter match results or discipline. It is suitable for a quick visual check through an external HTML preview service; the service URL was not independently rendered by the web inspection tool, so treat the external viewer as best-effort. The repository file itself is committed and directly inspectable.
- Preview file commit: 784371f053422a4031e009105fe5321a4141ea88. It is on `feature/flashscore-scorer-snapshots-2026-27`; no main/production deployment was made.
- The separate preview page uses the same ESPN club-crest ID map as the main page and the exact generated Round 1 snapshot data. No later rounds or UCL are represented.


## Round 1 scorer preview — missing club crests fixed (2026-12-16)

- User reviewed the isolated Round 1 scorer preview and confirmed the table layout is acceptable, but several clubs displayed three-letter fallback circles instead of crests.
- Replaced all nine fallback club entries in `scorers-round1-preview.html` with crest image sources: Hull City, Ipswich Town, Leeds United, Deportivo La Coruña, Atlético Madrid, Deportivo Alavés, Real Betis, Roma, and Le Mans. ESPN IDs were taken from the existing `ESPN_IDS` mapping in `index.html`; Le Mans uses the existing `LOGO_OVERRIDES` image URL.
- Updated only the isolated static preview in this feature branch. No scorer data, site application code, production/main, Open-Matchday, standings, discipline, UCL fixtures/results, or archive were changed.
- Static source check: all nine former fallback club entries replaced; no `.fallback` entries remain in the preview source. Actual image delivery in the user's browser still needs visual confirmation.
- Next: reload the preview and report any remaining missing crests; if any still fail, replace only those image URLs after checking the exact club source.


## 2026-12-16 — Screenshot result authority added to scorer snapshot builder

- Corrected `tools/top_scorers_round_builder.py`: a verified screenshot replacement now supplies not only the complete scorer list but also its own home/away orientation, final score and match date. Flashscore score values are no longer retained for screenshot-replaced fixtures.
- Screenshot ledgers now store canonical home/away team IDs and names, home/away score, date and round. The builder rejects a verified screenshot record without both team IDs or a final score.
- Cumulative snapshot `match_sources` now retains fixture IDs/names, date, score and source provenance so scorer statistics can be reconciled against calendar/results data.
- Added regression assertions that a screenshot score of 3:0 replaces a conflicting Flashscore score of 2:1. Existing screenshot replacement, appearance and identity rules remain intact.


## 2026-12-16 — Matches-played completeness correction (validation pending)

- Corrected manual screenshot semantics in `tools/top_scorers_round_builder.py`: screenshot scorer IDs are confirmed appearances, but the screenshot replacement is not marked as a complete lineup. Players absent from screenshot scorer rows remain unknown.
- Flashscore roster completeness is trusted only when `raw_player_statistics.player_count` matches both source player rows and appearance rows, player IDs are present and unique, both fixture teams are represented, and every appearance has non-null minutes. Explicit positive and zero minutes remain usable even when another player's minutes are unknown.
- For a player absent from a fully validated complete roster, the match is counted as a non-appearance; absence from an incomplete roster remains unknown. Screenshot scorer rows still count as one confirmed appearance without importing Flashscore minutes.
- Added regression tests for screenshot scorer and roster completeness rules. Tests and cumulative snapshot rebuild have not yet been verified; inspect the latest Actions run before relying on generated output.
- Changes are confined to the scorer feature branch. No main/production deployment, Open-Matchday results, standings, discipline, UCL results, or 2025/26 archive were changed.


## 2026-12-16 — Flashscore diagnostic results (read-only, 50 sampled matches)

- GitHub Actions read-only diagnostic completed successfully (run 49846868857, commit dd4292bcc38c303c4ee313e87437465e7ff49ea0). The workflow's pure scorer normalization check passed; the diagnostic artifact was reviewed.
- Full result pagination returned the expected completed match totals: EPL 150, LaLiga 162, Serie A 150, Ligue 1 126. The endpoint included duplicate result rows (EPL 9, LaLiga 5, Serie A 9, Ligue 1 5); the collector smoke test deduplicated these and produced the expected fixture counts. UCL results also contained duplicate rows and qualifying fixtures, so phase/round filtering remains important.
- Read-only player-statistics sampling covered 10 evenly spaced matches per competition (50 total). All 40 sampled matches across the four domestic leagues had player statistics. In 39/40 domestic samples, player IDs were unique and all rows had a valid minutes statistic/value. One LaLiga Round 1 sample had one player row missing the minutes stat ID. Explicit zero-minute rows were present in every domestic league sample and must not be treated as missing data.
- UCL sample: 8/10 matches had player statistics; two sampled early qualifying matches returned no player statistics. These are not part of the domestic top-scorers completeness claim.
- Goal-sum reconciliation did not match the final score in 3 EPL, 4 Serie A, and 4 Ligue 1 samples; LaLiga samples reconciled. These mismatches require separate classification (e.g. own goals / feed event representation) before treating score reconciliation as a hard rejection. Do not silently alter scorer totals based on these samples.
- Screenshot fixture-resolution diagnostic returned candidate fixtures, but several scorer names were not found in current season team-statistics lookup. Treat these as unresolved identity checks, not proof that the screenshot data is wrong; exact player identity and manual-match replacement need review before merging any screenshot data.
- Scope limitation: this is a 50-match sample, not a full 588-match audit. The scorer builder correction remains on this feature branch. Round 1 production output has not been regenerated from the latest commit, and no deployment/merge was performed. Next: inspect mismatch and player identity cases, run dedicated round-builder tests against the latest branch, then rebuild and compare all four domestic Round 1 snapshots while preserving manual results.


## 2026-12-16 — Goal reconciliation classification follow-up

- Reviewed every sampled score-reconciliation discrepancy from the diagnostic artifact. All 11 domestic mismatches (3 EPL, 4 Serie A, 4 Ligue 1) are explained by own-goal records: the personal scorer-goal sum excludes own goals, while personal goals plus own goals reconcile to the final score. The two sampled UCL qualifying discrepancies likewise include own-goal attribution / event-feed differences. This is not evidence that scorer totals should be increased: own goals must remain excluded from individual top-scorer totals.
- The diagnostic's player-identity misses for screenshot fixtures remain unresolved identity lookup results; candidate fixture matching by exact home/away club names is not sufficient to approve player aliases or merge evidence. Manual screenshot records remain authoritative only under the existing verified-evidence rules.
- Latest diagnostic commit dd4292bcc38c303c4ee313e87437465e7ff49ea0 passed all 43 tests, including both new regressions: complete-roster absence means no appearance, while absence from an incomplete roster remains unknown. No deployment or merge.


## 2026-12-16 — Full domestic Flashscore snapshot audit added

- Added `tools/audit_flashscore_domestic_snapshots.py` and workflow `.github/workflows/audit-flashscore-domestic-snapshots.yml` on the scorer feature branch. The workflow is read-only: it checks every current index-referenced snapshot for file presence, JSON validity, SHA-256 agreement, match ID agreement, player_count versus rows, player ID uniqueness/presence, both-team coverage, and minutes-statistic completeness/validity while counting explicit zero-minute rows separately.
- Current index scope: 588 domestic matches (EPL 150, LaLiga 162, Serie A 150, Ligue 1 126). Repository tree contains 600 raw JSON files because some matches have multiple stored versions; the audit follows only each index entry's selected `raw_path` and checksum.
- Audit workflow run: https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49851673506 . Result pending at documentation time; do not treat this as a completed full audit until the workflow artifact and summary are reviewed.
- No source snapshots, manual results, discipline, UCL data, production branch, deployment, or 2025/26 archive were changed.


## Scorer table — simplified matches-played rule (2026-12-16)

- Replaced the primary individual-appearance estimate for scorer rows connected to our controlled clubs with the agreed PESLEAGUE proxy for season 2026/27.
- A player scoring for one of our controlled clubs receives the number of that club's validated completed fixtures in the selected cumulative scope.
- An opponent who scores against one of our controlled clubs receives one match for each distinct fixture in which they score; a brace/hat-trick still adds only one match for that fixture.
- Controlled clubs: EPL — Manchester City and Liverpool; La Liga — Barcelona and Real Madrid; Serie A — Inter and Milan; Ligue 1 — PSG and Lyon. UCL is not included.
- Goals totals, scorer identities, match provenance and screenshot replacement rules are unchanged. Other scorer rows retain the previous evidence-based appearance fallback.
- Added regression tests for controlled-club fixture totals, opponent multi-goal matches, and one-count-per-fixture behavior. CI verification is pending; do not treat the rule as fully validated until Actions passes.
- Scope is the scorer snapshot builder on this feature branch only. No main/deployment, Open-Matchday results, standings, discipline, UCL, manual result ledger, or 2025/26 archive changes.


## 2026-12-16 — Scorer table UI verification

- Checked `index.html`: domestic scorer tables display `matches_played` in column `М`; the table already consumed the correct field, so no data-binding change was needed.
- Corrected the explanatory note under the four domestic scorer tables to match the simplified controlled-club/opponent rule.
- Inspected generated Round 1 snapshots for EPL, La Liga, Serie A and Ligue 1: all contain `matches_played`; affected rows are marked with `owned_team_fixture_count` or `opponent_scored_against_owned_team` as applicable.
- No UCL changes. No main/deployment, standings, manual results, discipline, or 2025/26 archive changes. UI confirmation remains limited to source/data inspection; a live browser visual check is still outstanding.


## 2026-12-17 — Domestic scorer snapshots and competition navigation

- Expanded the feature-branch scorer build from Round 1 to all validated regular-season rounds found in each domestic league index. Screenshot replacement validation is cumulative and scoped through the selected round; unique match IDs, screenshot provenance and goals totals are reconciled for every output.
- Updated the Actions workflow to run regression tests, check inline JavaScript syntax, build every available round snapshot and commit generated round JSON files back to the feature branch.
- Added three domestic competition tabs — “Таблица”, “Игры тура”, “Бомбардиры” — so scorers are no longer always displayed beneath the standings and round fixtures. Existing scorer ranking and “М” calculation are retained; UCL is unchanged.
- Verification is pending Actions execution and browser preview. Round 2 and its “М” column are not yet declared validated until the generated snapshot is present and inspected. No main/deployment, manual results, discipline, UCL data, or 2025/26 archive changes.


## 2026-12-17 — Follow-up preview fixes for scorer tabs and crests

- User reported that scorer tables still appeared below the round area and Round 2 returned the missing-snapshot message. The branch source had the tab panels and Round 2 files; hardened the delegated tab click handler to capture phase and bumped the scorer snapshot cache-busting query parameter.
- Added ESPN logo aliases for common fixture/provider team-name variants so club crests resolve when names differ from canonical competition team names.
- No changes to the scorer “М” calculation, goal totals, scorer provenance, screenshot replacement logic, UCL, standings, manual results, discipline, or 2025/26 archive. Fresh browser preview remains required before considering the UI issue resolved.
- Feature branch only; no main merge or deployment.


## 2026-12-17 — Controlled-club fixture isolation

- Preserve the approved competition interface with three tabs: Table, Round fixtures, Top scorers. No visual redesign requested.
- Domestic Flashscore scorer aggregation now excludes every fixture involving a controlled club unless a verified manual screenshot replaces the entire fixture for both teams. This prevents Haaland/other controlled-club players and opponents from receiving automatic goals or matches-played credit for fixtures not played by the users.
- Table and round views continue to use only records saved in PESLEAGUE. Our clubs' fixtures remain pending until manual results are entered; zero played matches is correct until that happens.
- Updated round-builder regression tests to assert that an unverified Manchester City–Bournemouth Flashscore fixture contributes zero matches/goals/scorers, while a verified screenshot replacement includes both teams' manual data.
- No existing localStorage/manual match records are removed. Feature branch only; no main merge/deploy. CI/build validation pending.


## 2026-12-17 — Verified screenshot results synchronized with standings and round fixtures

- Corrected the previous assumption that screenshot-confirmed owner fixtures should remain absent from the league table. The verified gameplay screenshot ledger is now also an additive source for the site's national-league match database.
- On page load, the app fetches the competition manual ledgers and accepts only records marked `manual_verified` with the expected season/competition, exact fixture identity, a matching scheduled home/away fixture and round, valid score, and at least one controlled club.
- Accepted records are added as `source=manual` with screenshot provenance and scorer rows. This makes the same verified match visible in the standings and selected-round fixtures, while its existing scorer snapshot remains screenshot-based for both teams.
- Merge is strictly additive: if the user's local database already contains the same fixture in either orientation, that record is preserved unchanged. No existing localStorage match, score, player data, or discipline data is overwritten or deleted.
- Current checked ledger files contain two EPL Round 1 screenshots (Manchester City–Bournemouth 1:1; Newcastle United–Liverpool 2:1) and two LaLiga Round 1 screenshots (Real Madrid–Real Sociedad 4:1; Barcelona–Athletic Club 3:0). No Serie A or Ligue 1 manual ledger file was present at this branch path; those competitions are skipped if no ledger exists.
- The Open-Matchday feed builder/client were inspected: controlled-club fixtures are excluded upstream and rejected by the client, so they cannot overwrite or bypass the screenshot/manual-only rule.
- Feature branch only. No main merge, production deployment, visual redesign, or changes to the approved three-tab UI. Browser and automated workflow validation are still pending; do not treat the fix as visually verified until a fresh isolated preview is checked.


## 2026-12-17 — Inline JavaScript syntax correction

- Latest scorer workflow run failed after all 45 unit tests passed because `index.html` contained a literal `\\n` token between the startup calls and verified-screenshot import promise. Node reported a syntax error at that token; cumulative snapshot generation was skipped.
- Corrected the source to use real line breaks. The correction does not alter the three-tab competition UI, scorer aggregation, match sources, screenshot ledger, or “М” rules.
- Next validation: rerun the feature-branch workflow, confirm inline JS check and cumulative round snapshot validation pass, then user checks the preview on mobile/desktop. No main merge or production deployment.
