## 2026-12-17 — Правило участия в матчах и исправление эмблем

Подсчет «М» теперь идет по разным ID матчей: выход на поле из подтвержденной статистики Flashscore или гол дают один матч, независимо от минут, замены или удаления. Гол остается подтверждением участия даже при нулевых или отсутствующих минутах. Игрок учитывается один раз в одном матче.

Команды Никитина и Зарганы учитываются только по скриншотам. В матче с такой командой полный скриншотный протокол заменяет Flashscore для обеих сторон. В ручной записи можно сохранить `player_appearances` для видимых на скриншоте участников без голов; гол автоматически подтверждает участие. Для остальных команд Flashscore подставляется автоматически.

В снимках были названия клубов без сопоставленной эмблемы (`Manchester Utd`, `Coventry`, `Ath Bilbao`, `AC Milan` и др.). Восстановлена нормализация сокращений, а quality gate проверяет, что у клубов в таблицах бомбардиров есть эмблема или подтвержденный алиас. Таблица всегда показывает числовое `М` у бомбардира с голом.

Работа и пересборка — только в `test/scorer-validated-minutes-2026-12-17`. Workflow checkout/pull/push идет в ветку запуска. PR остается draft; релизная ветка и `main` не менялись. GitHub Actions [#38](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/50091519684) успешно выполнил тесты, проверку JavaScript и пересобрал доступные туры. В последних снимках нет бомбардиров без числового `М`, а quality gate проверил сопоставление эмблем всех клубов. Сводки: EPL — тур 15 (163 игрока), La Liga — тур 23 (169), Serie A — тур 15 (180), Ligue 1 — тур 14 (135). У игроков управляемых клубов нет участия из Flashscore. PR остается draft; `main` и ветка релиза не менялись.


## UCL Flashscore coverage diagnostics and duplicate-row fix (2026-12-16)

- Investigation found a concrete cause for the prior UCL processed/index discrepancy: the collector built its pending queue directly from result rows without deduplicating repeated match IDs. Duplicate rows could be counted as multiple processed candidates while overwriting one manifest key.
- Updated `tools/top_scorers_snapshot_collector.py` to deduplicate result rows by exact Flashscore match ID before eligibility and processing. It now reports duplicate row count/IDs and the eligible fixture pairs with round and match ID.
- Updated `tools/run_top_scorers_backfill.py` to report coverage against the existing exact 32-pair neutral UCL allowlist: unique eligible pairs, unmatched allowed pairs, duplicate IDs and the eligible Flashscore fixture list. This diagnostic does not expand or alter the allowlist.
- Added a regression test proving duplicate result rows are processed only once. New test suite expected 38 tests (previously 37).
- Triggered workflow run #49746175061 from the runner update; pending at documentation time. Must verify all tests, diagnostic report, persisted UCL manifest and push before accepting this fix.
- Prior confirmed baseline before this fix: UCL index 12 unique match IDs; previous run report claimed 13 processed. The 32 allowed pairs are an intended PESLEAGUE scope, not a claim that Flashscore currently reports all 32 as completed.
- No scorer aggregates or UI changes. Production/main, published site, Open-Matchday results/standings/discipline, user-supplied custom UCL results, and 2025/26 archive remain untouched.

## Flashscore scorer backfill — successful persisted batch (2026-12-16)

- Workflow run #49735931084 **SUCCESS**; head `a6a3cd2d6cd30bd5bfce3dc834d75b2f7a4c6a4b`; resulting data commit `215222b53386186720e7c033ee0a96dd7bd7c169` on `feature/flashscore-scorer-snapshots-2026-27`.
- All **37/37** unit tests passed. Collector completed with zero errors and zero quarantines. The workflow's fetch/rebase/push sequence succeeded; the data commit is present on the remote feature branch.
- Run report: EPL 25 processed (109 remaining); LaLiga 25 (117 remaining); Serie A 25 (109 remaining); Ligue 1 25 (81 remaining); UCL 13 processed, 0 remaining among currently matched candidates. Total reported processed 113; domestic remaining 416.
- Verified committed index manifest counts after push: EPL 46, LaLiga 50, Serie A 46, Ligue 1 45, UCL 12. **UCL discrepancy requires investigation:** report says 13 processed, but the committed UCL index contains 12 unique match IDs. Do not treat this as 13 distinct persisted fixtures until reconciled.
- UCL allowlist remains 32 exact neutral fixture pairs; only completed Flashscore matches matching this allowlist were eligible. Current UCL index spans League phase Rounds 1–5, but only 12 unique entries are persisted. The report's `remaining_candidates: 0` applies to currently discovered candidates, not proof all 32 planned pairs have been completed or covered.
- Immutable raw snapshots and indexes are committed under `data/top-scorers/*/2026-2027/`. No scorer aggregate or website/UI integration has been performed.
- Next: investigate the UCL 13-vs-12 discrepancy and compare persisted fixture identities against the exact 32-pair allowlist; then continue bounded domestic batches. Preserve exact identity matching and Flashscore-only verification.
- Screenshot batch of eight PESLEAGUE matches remains pending match-identity review; do not include in scorer totals. Production/main, published site, Open-Matchday match results/standings/discipline, custom UCL fixtures/results and 2025/26 archive remain untouched.

## Scorer round builder CI verification and hardening (2026-12-14)

- Workflow run #25: **SUCCESS** — run ID `49392928813`, commit `94bcb21994e4f45ce668424ba8f7c5313a2d5624`.
- At that run, the unified suite passed **34/34 tests** (12 normalizer, 6 round parser, 8 collector, 8 round builder). The five-competition read-only diagnostic passed and the disposable live smoke again validated one match per competition with zero quarantines.
- After that run, hardened screenshot scorer validation to reject malformed row objects, missing player IDs, and fractional goal counts; added a ninth round-builder regression test. Latest code/test commits: `0a33af2fa861e2198bfeb953df6076bbed194d48` and `9a99b2283d53c77f6a83550e419ce4b466d243e7`. A fresh Actions run for these last two commits has not yet been observed; do not treat the additional test as passed until CI confirms it.
- The builder remains a feature-branch component only. No committed raw match dataset, no generated round aggregate, no player/team canonical mapping, no full historical backfill, no site UI or production display.
- Both project passport and journal updated; production/main, Open-Matchday, match data, discipline, UCL fixture data and archive remain untouched.

## Top scorers — cumulative round builder implemented (2026-12-14)

- Added `tools/top_scorers_round_builder.py` and `tools/test_top_scorers_round_builder.py`. The builder creates a cumulative snapshot through a selected domestic round or UCL source League phase round, using only validated immutable match revisions.
- Enforces index/raw identity, revision hash and round consistency. Missing/mismatched raw data stops the build rather than silently omitting a match.
- Supports exact-match screenshot replacement from a separate `manual.json`: only `manual_verified`, exact competition/season/match ID, explicit coverage of both teams, and complete scorer rows with reviewed stable player IDs. Pending/rejected records retain Flashscore. No fuzzy matching or additive double counting.
- Aggregates by player ID and retains team-level goal totals (including transfers); provenance identifies the source and raw revision for each included match. Games remains omitted.
- UCL source League phase rounds remain separate from the custom five-round PESLEAGUE UCL calendar. No automatic calendar mapping.
- Added eight regression tests. Workflow path filters updated to run the complete scorer test suite, including the builder. CI result pending.
- CLI exists but has not been run against a committed season dataset; no raw snapshots or round aggregates have been committed, and no website/UI integration has been made.
- Next: inspect CI, correct any test failures, then design explicit reviewed player/team identity maps and a controlled historical backfill. Do not merge/deploy without approval.
- Production/main, site, Open-Matchday, match results, standings, discipline, custom UCL fixtures/results and archive untouched.

- Unified scorer suite: **26/26 tests passed** (12 normalizer, 6 round parser, 8 collector), before the live smoke step.

## Top scorers — first successful live collector smoke (2026-12-14)

- Workflow run #24: **SUCCESS** — run ID `49391455982`, commit `83426f3ada36b59cab62c47b6f618195969ac8ad`. Unit tests and the full read-only diagnostic passed.
- Disposable live collector smoke: **5/5 competitions validated one match each; 0 quarantines**. Each competition created one immutable raw snapshot and an index entry in the Actions workspace only.
  - EPL: 1 validated; 0 skipped; 0 quarantined.
  - La Liga: 1 validated; 0 skipped; 0 quarantined.
  - Serie A: 1 validated; 0 skipped; 0 quarantined.
  - Ligue 1: 1 validated; 0 skipped; 0 quarantined.
  - UCL: 1 validated League phase Round 1 match; 90 of 206 results rows excluded from this scorer baseline because they are qualification/knockout rounds; 0 skipped; 0 quarantined.
- Artifact ID `16810140024`; SHA-256 `f3f9d2eed865681110305f9390037309923b2a55603163ec7a1ca10ae7d29869`. Inspected all five raw envelopes: each includes source match and player-statistics payload, normalized scorers, round metadata, appearance rows, and snapshot hash. Scores reconcile under the normalizer.
- This is a successful bounded smoke, not yet a full historical backfill, scheduled collector, round-snapshot builder, screenshot replacement integration, or UI. Raw snapshots were not committed and are retained only in the expiring Actions artifact.
- Next: implement and test a resumable bounded backfill/round aggregation plan, preserving raw immutability and screenshot replacement for both teams; only then plan UI integration. Do not merge/deploy without explicit approval.
- Production/main, website, Open-Matchday, domestic results, standings, discipline, custom UCL fixtures/results and archive remain unchanged.

## Top scorers — UCL result-round label normalization corrected (2026-12-14)

- Run #22 confirmed all four domestic competitions still validate one match each. UCL candidates were zero because the results endpoint labels league-phase rows as `Round N`, while the details endpoint expands the same phase as `League phase - Round N`.
- Updated the UCL round parser to accept both observed labels as `league_phase`, while continuing to classify `1/8-finals`, quarter-finals, semi-finals and final as knockout. The collector's UCL league-phase-only filter now uses the actual results-row format.
- Added parser regression test for `Round 3` in UCL. Commits: parser `67eb75d0a5c4ac7a53b5fb4102329510c645a551`; test `83426f3ada36b59cab62c47b6f618195969ac8ad`.
- Next: rerun all scorer tests and the bounded live smoke; expect one validated UCL League phase match, with qualifying rows excluded.
- No raw snapshots committed; production/main, website, Open-Matchday, domestic results, standings, discipline, custom UCL fixtures/results and archive untouched.

## Top scorers — UCL feed scoped to the agreed league phase (2026-12-14)

- Run #20 artifact showed that the first ten chronological UCL results were all qualifying-round `1/8-finals` matches dated 2026-07-07, with no player statistics. The new skip behavior correctly avoided quarantining them, but the bounded ten-attempt smoke could not reach the league phase.
- Because the PESLEAGUE UCL scorer table is based on the agreed 26-team, five-round league phase, the collector now includes only UCL rows parsed as `league_phase`; qualifying and knockout rows are excluded from this scorer feed. Domestic competitions remain unchanged.
- Added regression coverage proving qualification rows are ignored and a League phase Round 1 match is collected. Collector commit `f3222aabe1e8e7038120ecb318855e5d3a3611bb`; test commit `ff4f90c34c41d5ae4bf27900898a3ee9dd1df053`.
- Next: rerun all tests and the five-competition bounded smoke. Target: one validated match per competition, zero quarantines; UCL qualifying rows must not count as candidates.
- No raw data committed; no production/main, website, Open-Matchday, domestic results, standings, discipline, custom UCL fixtures/results or archive changes.

## Top scorers — no-statistics matches handled explicitly (2026-12-14)

- Run #18's disposable smoke artifact showed four competitions each validated one match with zero quarantines. UCL's first candidate returned an empty player-statistics response, causing a quarantine and the smoke gate to fail. This was a source-coverage condition, not a score-reconciliation failure.
- Collector now records empty player-statistics responses as terminal `skipped_no_player_statistics` states, not quarantines, and continues through a bounded maximum of ten candidate attempts per requested successful match. The successful-match cap remains one per competition in the smoke run.
- Added a regression test proving an empty-statistics match is skipped and the next valid match is collected. Collector change commit `f09c350f88997955c78ae08287fe3d2164a80721`; test commit `e06d991752a51e41a783ff3fdd011ce4548b8d1a`.
- Next: rerun the full test suite and bounded live smoke; inspect artifact for five validated matches, skip counts, and zero quarantines.
- No raw data committed; production/main, site, Open-Matchday, standings, discipline, UCL pairings/results, and archive remain untouched.

## Top scorers — first live smoke attempt needs inspection (2026-12-14)

- Run #15 (ID `49388802935`) passed the complete 23-test unit suite and the five-competition read-only Flashscore diagnostic, but the job failed at the new live collector smoke gate.
- The first version did not print the per-competition smoke summary, and artifact upload was skipped on failure; therefore the exact failing condition is not yet evidenced. No claim is made that any match was successfully collected.
- Follow-up change prints the complete smoke summary and uploads the diagnostic artifact even on failure: script commit `c1d7574098fcc0213cd0596e675df8117b4edc04`; workflow commit `d715b7a91a5f0098f6b99541ad16c616dd2e4f31`.
- Next: inspect run #16's smoke summary/artifact, identify whether the candidate match, source payload or normalization caused the failure, then correct only the demonstrated issue. Keep the cap at one new match per competition and retain disposable-only storage.
- No raw data was committed; production/main, site, Open-Matchday, standings, discipline, UCL and archive remain untouched.

## Top scorers — bounded live collector smoke added (2026-12-14)

- Extended the existing read-only diagnostic job with a live collector smoke, capped at **one new match per competition** (maximum five matches total) across EPL, La Liga, Serie A, Ligue 1 and UCL.
- Raw snapshots and per-competition index manifests are written only to `flashscore-collector-smoke-data/` in the ephemeral GitHub Actions workspace and included in the expiring workflow artifact. They are not committed to the repository or used by the site.
- The workflow fails if any competition does not validate exactly one match or quarantines a record. Existing unit tests run before the live probe.
- Script commit: `1f4e83ceba38d34ffd9a0fbec3820cf7d9ec98b4`; workflow artifact-path commit: `511fbad8c192c4def1de43673984a0319c0f8e96`.
- Live smoke outcome is pending; do not describe the collector as operational until the Actions run and artifact are inspected.
- No production/main, website, Open-Matchday, standings, discipline, UCL calendar/results, or archive data is changed.

## Top scorers — observed Flashscore result status verified (2026-12-14)

- Diagnostic workflow run #14: **SUCCESS** — run ID `49388294715`, commit `99be2faadf2d539e20195b252bba9a9c094fef57`.
- Artifact `16808460410`, SHA-256 `2506a7635c3b30f9b2b1de8fa1613d435b67bbf33cf2928d27b2fe633f79c84f`.
- Inspected all paginated results rows in the artifact: EPL 157, La Liga 165, Serie A 157, Ligue 1 131, UCL 206 (816 total). Every row had a string `status` field with value `finished`; no `status_name` field was present. All sampled rows included home/away scores.
- The collector's existing `finished` status allowlist is therefore consistent with the observed live results feed for all five competitions. This validates the observed feed shape, not every possible future status value.
- Next: perform a live collector smoke test capped at one new match per competition, writing only to a disposable Actions workspace directory; inspect validated/quarantined outcomes before any raw data is considered for persistence.
- No collector raw snapshots were committed. No production/main, site, Open-Matchday, standings, discipline, UCL fixture/result, or archive data was changed.

## Top scorers — live result-status field probe (2026-12-14)

- Extended the read-only Flashscore diagnostic to record, for every results page in all five competitions, whether `status` and `status_name` fields are present, their JSON value distributions and types, and up to five representative rows with scores.
- This closes a specific evidence gap: the previous diagnostic captured field names but not actual status values. The collector's completed-match allowlist remains provisional until the new artifact is inspected.
- Diagnostic commit: `99be2faadf2d539e20195b252bba9a9c094fef57`. The existing workflow is configured to run on this script path.
- No live collector run, raw snapshot write, match-result change, Open-Matchday change, standings change, discipline change, UCL calendar/result change, archive change, or production/main change was performed by this diagnostic-code update.
- Next: inspect status distributions in the Actions artifact; only then adjust the collector's completion gate if evidence requires it, rerun tests, and perform a bounded smoke test in a disposable data directory.

## Champions League round selector — implementation and verification (2026-12-13)

- Added a 5-round selector to the Champions League page, using the same visual toolbar style as the domestic competition pages.
- The selector controls both the UCL standings snapshot and the fixtures panel; the fixtures panel shows only the selected round.
- UCL standings are cumulative from round 1 through the selected round and include only saved results with valid integer scores. Viewing a later/incomplete round does not create results or mark the round closed.
- On initial load, the selector defaults to the latest consecutive fully completed round, based on all 13 fixtures in each round; if no round is complete, it defaults to round 1.
- Existing 26-team list, all 65 approved fixtures/pairings, team ownership, result source labels, database schema and manual-result handling remain unchanged.
- Added `tools/ucl-round-standings-regression.js` and a CI step. The test verifies 13 fixtures per round, default-round detection, cumulative stats through selected round, incomplete-round status, and synchronized switching of standings and fixtures.
- CI workflow run #43: **SUCCESS** — https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49159581090. Feed generation, importer-safety, domestic standings regression and UCL standings regression all passed.
- Production `index.html` on `main` is byte-for-byte unchanged from its pre-task version. A test file was briefly created on `main` by an omitted branch argument and immediately deleted in the next commit; the file is absent from `main`. The resulting Pages build succeeded but the deploy step returned GitHub's transient "Deployment failed, try again later" response. No production site code was changed by that event.
- Test branch only for the UCL selector. No match results, UCL pairings, penalties, or archive records were modified.

## Final verification — 2026-12-13

- Latest CI workflow run #40, attempt 2: **SUCCESS** — https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49157884973
- All steps passed: feed generation, existing Open-Matchday importer-safety regression, new round-aware standings regression, and feed commit.
- Round-aware standings regression passed for all four domestic competitions.
- Test-branch Open-Matchday feed refreshed to 461 importable results: EPL 118, La Liga 127, Serie A 118, Ligue 1 98. The generated feed remains automatic-source data only; no user-entered match result, UCL result, penalty row, or archive data was edited.
- Latest feed commit: `b236de0a879ff0a016b0168ee59c06973bd039c7`.
- Latest test branch head after feed refresh: `b236de0a879ff0a016b0168ee59c06973bd039c7`.
- Main/production remains unchanged. Visual/browser review by the user is still required before a PR or release.

## Final round-selection regression result (2026-12-13)

- The updated regression suite on commit `4fb236ba9efed3abcb3e557555421a170ae674e7` passed for all four domestic leagues.
- It verifies that an incomplete selected later round is not reported as closed, while the latest consecutive completed round remains the automatic default.
- Run #40's feed build and both regression suites passed. The workflow failed only during the final push of the newly rebuilt feed because additional commits landed on the branch while the run was active.
- All project-documentation updates for this milestone are now committed. A final workflow rerun can proceed without concurrent project edits.
- Production `main` remains untouched; this is still a test-only candidate awaiting visual review and user approval.

## Accuracy refinement — selected-round closure status (2026-12-13)

- Refined the standings status message to test whether the currently selected round itself is complete, separately from the latest consecutive completed round used for automatic default selection.
- This avoids incorrectly describing a later selected round as open merely because an earlier round is still incomplete.
- Updated regression fixtures so the selected future round deliberately has one missing match; the test verifies that it remains view-only and is not marked closed.
- Commits: `3f477ff267ed84ddacdf72db5b3c7ada6b866b1f` (`index.html`), `4fb236ba9efed3abcb3e557555421a170ae674e7` (regression test).
- Fresh verification run pending. Production `main` remains unchanged.

## Verification update — round standings regression passed (2026-12-13)

- The corrected round-standings regression suite completed successfully for EPL, La Liga, Serie A and Ligue 1.
- Confirmed: a missing fixture keeps a round open; completing all fixtures advances the latest consecutive closed round; round-1 and round-8 snapshots are cumulative and round-limited; an incomplete/future round remains view-only.
- Workflow run #38: feed generation succeeded with 461 current importable rows; existing Open-Matchday importer-safety regression passed; new round-standings regression passed.
- The overall job then failed only at the workflow's final attempt to push its regenerated feed because GitHub rejected the push while the project passport/journal were being updated concurrently. This was a branch-update race, not a test failure or data corruption. Rerun after documentation updates is planned.
- No production `main` changes. The site remains unmerged and unpublished pending user review.

## Regression fix — legacy standings renderer override (2026-12-13)

- The new regression test exposed that the legacy `renderTable()` declaration remained later in the script and overrode the new round-aware renderer.
- Removed only that obsolete duplicate renderer from `index.html`; the new selector/standings renderer remains the sole `renderTable()` implementation.
- Fix commit: `aeae1f84e846e2670cb289b39108b038e3ad5194`.
- Earlier failed CI runs were test-driven findings, not production failures: Open-Matchday feed generation and importer-safety regression passed in those runs; the new standings test correctly stopped the workflow when it found the override.
- A fresh CI run for the fix is pending. No manual/automatic match data, UCL data, penalty records, or archive data were modified.

## Follow-up — round standings regression coverage (2026-12-13)

- Added `tools/round-standings-regression.js` and wired it into `.github/workflows/openmatchday-feed.yml`.
- Regression coverage exercises all four national competitions using their actual `LEAGUES`, `OWNERS`, and `FULL_FIXTURES` configuration.
- Checks include: one missing fixture keeps a round open; completing every fixture advances the latest consecutive completed round; a selected round-1 snapshot excludes later matches; a round-8 snapshot includes only saved results through round 8; and viewing a future/incomplete round does not mark it closed.
- Workflow run #37 was triggered for the first test-harness revision; a corrected harness commit followed and a fresh run is queued. Final test result must be recorded after completion.
- Production `main` remains untouched. No season results or stored data were changed.

# Latest milestone — 2026-12-13: visual refresh and round-aware domestic standings

- Active production remains `main`; all work in this milestone is isolated to `test/open-matchday-integration-2026-27`.
- The test branch was fast-forwarded from its previous ancestor to the current released `main` commit before development; no production branch files or data were changed.
- Updated `index.html` on the test branch (commit `25fd5b728a7fea30cc128ae409be42d961d6d67a`).
- Added competition identity logos to the home page and the matching domestic-league / Champions League pages. Added a European competitions card on the home page for the custom Champions League.
- Added responsive visual styling for competition cards, competition headings, logos and standings round controls. Existing club crest logic and team ownership colours remain in place.
- Domestic standings now have a round selector. The same selector controls the calendar/results panel and the standings snapshot.
- Round completion is calculated against every fixture in the existing `FULL_FIXTURES` calendar: EPL 10 fixtures per round, La Liga 10, Serie A 10, Ligue 1 9. A fixture counts only when a matching saved result exists (either home/away orientation) with integer scores.
- The automatically selected round is the latest consecutive fully completed round, defaulting to round 1 when no round is fully closed. When the user selects any round manually, standings show cumulative results from rounds 1 through the selected round, including only results actually saved; an incomplete selected round is not falsely marked complete.
- Automatic/manual result records, localStorage schema/key, team lists, fixture pairings, points rules, Open-Matchday client, UCL match data and penalties calculations were not intentionally changed.
- The user's explicit test-branch review is still required. Do not merge or deploy to `main` until the user approves.
- Verification still pending at the time of this note: GitHub Actions regression run and live browser review, including mobile layout and logo loading.
- Next: inspect the Actions result; add/fix regression coverage if needed; ask the user to review the test preview. After any further site change, update both `PROJECT_STATUS.md` and `OPENMATCHDAY_STATUS.md`.

---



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
# CURRENT PROJECT STATE — READ THIS FIRST

_Last updated: 2026-12-13 — storage migration and browser verification completed_

## Active results-import source

The only active source for automatic domestic-league results is **Open-Matchday** (public CSV files; no registration, API key, subscription, or paid tariff).

- Active integration branch: `test/open-matchday-integration-2026-27`
- Current feed: `data/openmatchday-results-2026-27.json`
- Latest verified feed: 454 importable matches across EPL, La Liga, Serie A, Ligue 1 (EPL 115, La Liga 125, Serie A 117, Ligue 1 97).
- Only owner-club matches are excluded for manual entry. In Ligue 1 these are Lyon (Nikitin) and PSG (Zargana); Marseille remains automatic (12 Ligue 1 matches in the current feed). Marseille is manual only in the custom Champions League.
- The custom PESLEAGUE Champions League and penalties are not part of the import.
- The test-site client fetches the feed on page open and has a manual refresh button.
- Import updates only Open-Matchday records. Manual records and records from any other source are protected.
- Regression tests verify atomic rejection of invalid/unsafe feeds and preservation of synthetic manual/UCL/penalty test data.
- Latest verified run: [Open-Matchday results feed #49060119918](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49060119918) — SUCCESS.
- Do not resume the archived NB-Bet investigation or run NB-Bet comparisons. That workstream is closed.
- Do not merge or deploy to `main` without the user's explicit approval.

The detailed current notes are in `OPENMATCHDAY_STATUS.md`. The historical NB-Bet entries below are retained only as an archive and are not current instructions.

---

# PESLEAGUE HUB — PROJECT STATUS

_Last updated: 2026-12-12 (page initialization endpoint probe added for run #19)_

## Purpose of this file

This is the project's recovery point for continuing work across ChatGPT chats. Update it after every meaningful development or testing milestone. Before changing code, inspect the current repository state; this file is a handover note, not a substitute for checking the actual files and workflow runs.

## Repository

- GitHub repository: https://github.com/vitalijzargana-pixel/pesleague
- Main branch: `main`
- Current development branch: `test/nb-bet-import-2026-27`
- Current workflow: `NB-Bet EPL diagnostic`
- Workflow file: `.github/workflows/nbbet-diagnostic.yml`
- Diagnostic script: `tools/nbbet_diagnostic.py`

## Project-wide working rules

1. Preserve existing PESLEAGUE HUB data and working functionality.
2. Develop and test changes in the test branch first.
3. Do not merge into or modify `main` unless the change is ready and the user has agreed to that release step.
4. Never overwrite results entered manually by the user. The future importer must explicitly detect and protect manual entries.
5. Do not replace, reset, or regenerate existing season data without a verified backup and a clear migration plan.
6. Keep a clear record of changed files, commits, tests, outcomes, and the next action.
7. The long-term goal is to finish development first; afterwards, use a separate lightweight chat for routine operation and maintenance of the live site.

## Current workstream: NB-Bet results import

### Goal

Investigate NB-Bet as a source for automatically importing match results into PESLEAGUE HUB for the 2026/2027 season. Competitions in scope:

- English Premier League (EPL)
- LaLiga
- Serie A
- Ligue 1
- UEFA Champions League

The import must eventually distinguish completed matches from fixtures, map teams and dates reliably, avoid duplicates, and protect manually entered results.

### Completed and verified

- A GitHub Actions workflow named `NB-Bet EPL diagnostic` was added and can be manually dispatched.
- The workflow was run successfully on `test/nb-bet-import-2026-27`.
- NB-Bet pages for all five competitions returned HTTP 200 in the diagnostic run.
- The HTML contains a Next.js `__NEXT_DATA__` payload with structured league data.
- The tournament page JavaScript bundle was downloaded and inspected.
- The bundle shows separate result/fixture loading paths. Its “show more” handler passes a `seasonId`, `teamId`, and `lastMatchId` to separate result and fixture actions. The exact underlying network/API request still needs to be identified and tested.
- A diagnostic JSON artifact was generated by the workflow. The latest inspected artifact in this handover is from the successful run shown as run #4 in the mobile GitHub Actions list.

### Findings from the inspected diagnostic JSON

All five tournament pages returned HTTP 200. The initial embedded state contained these counts and season identifiers:

| Competition | NB-Bet reported match count | Results in initial state | Fixtures in initial state | Selected season ID |
|---|---:|---:|---:|---:|
| EPL | 143 | 100 | 100 | 9532 |
| LaLiga | 155 | 100 | 100 | 9612 |
| Serie A | 141 | 100 | 100 | 9466 |
| Ligue 1 | 118 | 100 | 100 | 9485 |
| Champions League | 198 | 100 | 36 | 9503 |

NB-Bet's season dropdown labels the selected entries as `2026`. Do not assume this alone proves the exact intended 2026/2027 season mapping; confirm the site's season semantics and match dates before importing.

The initial state includes match fields such as event slug, Unix timestamp in milliseconds, home team, home score, away team, and away score. Result and fixture records have slightly different field sets. Preserve raw source values in diagnostics while the mapping is being validated.

### Important technical lead: pagination

The tournament page bundle contains a handler that loads more data using:

- the match category (results or fixtures),
- selected `seasonId`,
- selected `teamId`,
- a `lastMatchId` cursor.

The code routes results and fixtures through separate action functions. This strongly suggests cursor-based pagination. The next engineering task is to inspect the imported action/API modules or capture the exact browser network request, then reproduce the request safely in the diagnostic script.

Do not hardcode guessed API endpoints or cursor rules. Verify them against actual responses and ensure repeated pagination terminates without duplicates.

## Next steps

1. Run the expanded diagnostic workflow on `test/nb-bet-import-2026-27` and inspect the JavaScript chunk excerpts. Identify the exact request used by the result-loading action and fixture-loading action.
2. Confirm the request parameters, headers/cookies if required, response schema, and cursor progression.
3. Test pagination on one competition first (EPL): fetch the first page and subsequent pages until the source indicates there are no more records.
4. Verify that pages do not overlap or skip matches; deduplicate using a stable event/match identifier.
5. Repeat the validated method for LaLiga, Serie A, Ligue 1, and Champions League.
6. Confirm the season IDs and the actual 2026/2027 date range for every competition.
7. Build a normalized, read-only import preview before writing anything into PESLEAGUE HUB.
8. Design manual-result protection and duplicate detection; test these on copies/test data.
9. Only after successful tests, plan a controlled integration into the site.

## Recovery instructions for a new ChatGPT chat

Start the new chat with:

> Continue development of PESLEAGUE HUB from the repository's `PROJECT_STATUS.md`. First inspect the current GitHub repository and the latest Actions run/artifacts. Continue the NB-Bet pagination investigation from the current test branch. Do not ask me to resend old screenshots unless a specific new screen is required. Work in the test branch first, preserve all existing data, and never overwrite manually entered results.

Repository URL: https://github.com/vitalijzargana-pixel/pesleague

## Update log

### 2026-12-12
- Created the NB-Bet diagnostic workflow and script on the test branch.
- Verified HTTP access to five competition pages.
- Inspected the embedded Next.js state and found the initial result/fixture limits.
- Inspected the tournament page bundle and identified a cursor-based “load more” lead using `seasonId`, `teamId`, and `lastMatchId`.
- Next: identify and validate the exact request used for pagination.
- Latest diagnostic workflow run #5 (run ID `48993471813`) completed successfully on the test branch; all six job steps succeeded and artifact `nbbet-multi-league-diagnostic` was produced.
- The latest diagnostic artifact was downloaded and inspected. It confirms the EPL initial embedded state contains 100 result records and 100 fixture records, with a reported match count of 143 at the time of that run; the source's live match count changes over time, so these are diagnostic snapshots, not fixed totals.
- Updated `tools/nbbet_diagnostic.py` to inspect all same-origin JavaScript chunks referenced by the tournament page and save excerpts around `lastMatchId`, `LAST_MATCH_ID_RESULTS`, `LAST_MATCH_ID_FIXTURES`, `typeOfMatches`, and `seasonId`. This is the next diagnostic run to execute.

- Continued development: inspected the latest successful run #5 and downloaded its JSON artifact; expanded the diagnostic script to inspect all same-origin JavaScript chunks for pagination action implementations. The expanded workflow has not yet been run.


### 2026-12-12 — expanded diagnostic run #7

- Run #7 completed successfully on `test/nb-bet-import-2026-27` (run ID `48999039403`, commit `a7ccb6639e87df6766b8d00485f59e4315c5afa9`).
- All six workflow job steps completed successfully; artifact `nbbet-multi-league-diagnostic` was produced and inspected.
- All five tournament pages returned HTTP 200. Initial embedded-state snapshot:
  - EPL: 100 results, 100 fixtures, reported count 143, season ID 9532.
  - LaLiga: 100 results, 100 fixtures, reported count 155, season ID 9612.
  - Serie A: 100 results, 100 fixtures, reported count 141, season ID 9466.
  - Ligue 1: 100 results, 100 fixtures, reported count 118, season ID 9485.
  - Champions League: 100 results, 36 fixtures, reported count 198, season ID 9503.
- The expanded scan confirms the tournament page invokes two separate pagination actions:
  - Results: `w.YC(..., {typeOfMatches, seasonId, teamId, lastMatchId})`
  - Fixtures: `w.GZ(..., {typeOfMatches, seasonId, teamId, lastMatchId})`
- The page bundle obtains the active season ID from the embedded league state and selects the last-match cursor from separate result/fixture cursor state. The actual action implementations and HTTP endpoint are not yet identified; do not treat the function aliases as the endpoint.
- Next: inspect the webpack chunk/module that implements `w.YC` and `w.GZ` (including Next build manifests and dynamically referenced chunks), extract the exact request URL/method/body/headers and response cursor fields, then make a read-only one-competition pagination test.

### 2026-12-12 — pagination endpoint identified

- Inspected the exact NB-Bet tournament page JavaScript chunk and shared application chunk from diagnostic artifact #7.
- Confirmed both the results and fixtures "load more" actions call the same GET route:
  `/soccer-league-matches/{typeOfMatches}/{seasonId}/{teamId}/{lastMatchId}`
- Confirmed type values from the site's own enum: `1 = RESULTS`, `2 = FIXTURES`.
- The page passes a headers object into the request action; its exact construction and any API response requirements still need confirmation.
- Updated `tools/nbbet_diagnostic.py` to:
  1. probe the route read-only for each league's current result and fixture cursor;
  2. record response status, JSON shape, match count, and next cursor;
  3. capture page-bundle import context and shared transport/header implementation clues.
- Next: run the updated diagnostic workflow (#8), inspect the live probe results, then implement a read-only paginator with cursor-progress and duplicate checks. No PESLEAGUE match data or production branch has been changed.

### 2026-12-12 — diagnostic run #8: direct route probe

- Run #8 completed successfully on `test/nb-bet-import-2026-27` (run ID `48999626407`, commit `009e631cd22468a0a64bf6a23b01c22c2faa7645`); artifact `nbbet-multi-league-diagnostic` was downloaded and inspected.
- The five tournament pages still load successfully and expose season IDs/cursors, but the first direct API probes to the *page origin* `https://nb-bet.com` returned HTTP 404 for both match types. This is a wrong-origin/base-path probe, not evidence that the endpoint itself is unavailable.
- The shared application bundle shows the API client is configured with `baseURL = s.y0 + "/" + s.XV`; when `Accept-Language` is present, a request interceptor can switch the base host using a locale resolver. The previous diagnostic omitted these base URL constants and therefore did not reproduce the browser request correctly.
- Updated `tools/nbbet_diagnostic.py` to capture the webpack modules/constants that define `y0`, `XV`, locale routing, and the API base host.
- Next: run diagnostic #9, identify the exact base URL/prefix, then repeat read-only GET probes for both results and fixtures. Do not implement bulk pagination until a real 200 JSON response and next cursor are verified.

### 2026-12-12 — diagnostic run #9: API base URL confirmed

- Run #9 completed successfully (run ID `48999955043`); artifact inspected.
- The shared NB-Bet application bundle explicitly defines the Axios base URL as `https://app.nb-bet.com/v1` (module 78407 uses `s.y0 + "/" + s.XV`; module 15952 defines `y0 = https://app.nb-bet.com` and `XV = v1`).
- Locale resolver confirms Russian requests use `https://app.nb-bet.com`; the previous diagnostic incorrectly joined the route to the public tournament-page origin, explaining the HTML 404.
- The page's own Redux action confirms the exact route `/soccer-league-matches/{type}/{seasonId}/{teamId}/{lastMatchId}`; page code obtains headers from its header helper and sends `Accept-Language` for the current language.
- Updated the diagnostic to probe `https://app.nb-bet.com/v1/soccer-league-matches/...` with `Accept-Language: ru`, Origin, and Referer headers. This remains read-only and reports the full request URL/status/JSON shape/cursor.
- Next: run #10; inspect whether the corrected endpoint returns JSON/200. If it does not, inspect the page's header helper and reproduce its exact headers before implementing pagination.

### 2026-12-12 — diagnostic run #10: API responds, pagination still unresolved

- Run #10 completed successfully on `test/nb-bet-import-2026-27` (run ID `49000991577`, commit `105fedaf392e6b0e128856d39b55e45149db83ac`); artifact inspected directly.
- Correct API origin/path is confirmed: `https://app.nb-bet.com/v1/soccer-league-matches/{type}/{seasonId}/{teamId}/{lastMatchId}`.
- Both EPL probes returned HTTP 200 and JSON, but `data.matches` was empty. The response also included `extraData.countryCode = US`, consistent with the GitHub-hosted runner's network location; this is a clue to investigate, not yet proof of geo-blocking.
- Found a diagnostic parsing defect: the code looked for `body.data.data`, while the actual response is `body.data.matches` and `body.data.lastMatchId`. Corrected it so match counts and cursors are now read from the real response shape.
- Expanded the report to compare the page-provided cursor with a zero/start cursor for results and fixtures, and to capture the returned country code. Added an explicit empty Authorization header as used by the unauthenticated browser helper.
- Next: run #11. Compare the two cursor variants and response country codes. If still empty, inspect the exact request construction and regional behavior before considering any import implementation.

### 2026-12-12 — diagnostic run #11: endpoint response and header gap

- Run #11 completed successfully on `test/nb-bet-import-2026-27` (run ID `49001484897`, commit `d90c340d1d717eea95746b0683c278707afa44e7`); artifact downloaded and inspected directly.
- All five league pages returned HTTP 200 and valid embedded match data. Initial HTML currently contains 100 results per league; fixtures are 100 for EPL, LaLiga, Serie A and Ligue 1, and 36 for Champions League. These are page snapshot values, not guaranteed season totals.
- Verified season IDs: EPL 9532, LaLiga 9612, Serie A 9466, Ligue 1 9485, Champions League 9503.
- Pagination endpoint path is now confirmed from the site bundle:
  `GET /soccer-league-matches/{typeOfMatches}/{seasonId}/{teamId}/{lastMatchId}`, with type 1 results and type 2 fixtures. The tournament UI initializes filters as `{seasonId:0, teamId:0}` and passes `teamId=0` for the unfiltered league view; therefore the diagnostic's teamId=0 is correct.
- Run #11 API probes to `https://app.nb-bet.com/v1` returned HTTP 200 JSON for cursor-based requests, but `data.matches` was empty for all five leagues. A zero cursor returned HTTP 404. Country code in API responses was US, reflecting the GitHub runner context; geo-based filtering is a possibility but is not proven.
- Crucial unresolved point: the browser does not send only generic Accept/Origin/Referer headers. The tournament page calls a shared header-builder helper `x.A(null, user, false, lang)` before dispatching pagination. Need identify this helper's webpack module and reproduce its exact headers (and any locale/user context) before concluding the endpoint is empty or geo-restricted.
- No import/write operation has been implemented; existing season data and main branch remain untouched.
- Next: inspect the shared header-builder implementation and its dependencies in the app bundle, add a diagnostic that records the generated header names/values safely (redacting any credentials), then retry the same EPL cursor request. Do not add guessed auth tokens or hardcode secrets.

### 2026-12-12 — diagnostic run #12 prepared

- Updated `tools/nbbet_diagnostic.py` on the test branch to capture the NB-Bet browser header-helper call site (including `A(null,...)`), nearby import context, and related locale/user/header clues from every relevant JavaScript chunk.
- This is a read-only diagnostic change only. It does not call any write endpoints, modify PESLEAGUE match data, or touch `main`.
- Next: manually dispatch `NB-Bet EPL diagnostic` on `test/nb-bet-import-2026-27`; inspect the new artifact to identify the imported webpack module behind the header helper. Then extract that exact module from the shared app bundle and reproduce only the necessary public request context in a follow-up diagnostic.

### 2026-12-12 — diagnostic run #12 inspected: browser header factory identified

- Run #12 completed successfully on `test/nb-bet-import-2026-27` (run ID `49001923084`); artifact downloaded and inspected.
- The previous capture successfully exposed the shared webpack module `33957`. Its exact header builder is:
  `Authorization: user.token || ""` and `Accept-Language: locale`.
- When invoked with a server request context, it additionally forwards client context headers (Client-Url, Client-IP, Client-User-Agent, Client-Cookie, Client-HTTP-Version, Client-Referer) only when a user and request are present. These server-only forwarding headers should not be fabricated by the GitHub runner.
- The existing diagnostic already sent `Authorization: ""` and `Accept-Language: "ru"`, so it matched the anonymous browser header factory. This means the header-helper discovery alone does not explain the empty API result.
- Next read-only test updated the diagnostic to detect whether the public page's serialized page user contains a token, pass that token only in the request when present, and report only a boolean (never the token value). It also explicitly records the module 33957 header contract. No credentials will be written to artifacts.
- Run #13 should compare this browser-faithful request against current responses across all five leagues and inspect country/response metadata. No match data is written or changed; `main` remains untouched.

### 2026-12-12 — diagnostic run #13 inspected

- Run #13 completed successfully on test branch (run ID `49002341937`, commit `70fb41d85b98503fda4118d7bccc815d421b9763`). Artifact downloaded and JSON inspected.
- Browser header helper module `33957` is now fully understood: for an anonymous client request it sends exactly `Authorization: ""` and `Accept-Language: "ru"`; it adds `Timezone-Offset` only when a token exists. The page's serialized user has no token (`authorization_token_present=false`). Thus the current probe reproduces the anonymous browser header contract.
- Correct API host and path are confirmed. For EPL, results request with cursor `1608106` returns HTTP 200 JSON but zero matches and null next cursor; fixtures request with cursor `1607908` returns HTTP 200 JSON, zero matches, and next cursor `1607809`. A zero cursor returns 404.
- Response metadata reports `extraData.countryCode = US` on the GitHub Actions runner. The initial tournament HTML itself contains match records (100 results and 100 fixtures in this snapshot), so the source page is usable while the server-side pagination endpoint behaves differently from the embedded initial state.
- Important correction: do not assume the missing token is the cause; anonymous browser headers are correctly reproduced. Country/IP-dependent behavior is a hypothesis only, not confirmed.
- Next investigation: inspect the page's exact Redux action and API transport/interceptor around the pagination request, including any required query/body fields and headers beyond the helper; compare the route's server implementation contract with the actual request dispatch. If the endpoint is intentionally region-dependent, test from the user's own browser context rather than inventing client IP headers.
- No import writes or production changes. Main branch and season data remain untouched.

### 2026-12-12 — run #13 deeper code inspection and run #14 prepared

- Independently reopened and inspected the exact run #13 artifact. All five leagues reproduce the same pattern: embedded HTML contains match records, while cursor API calls return HTTP 200 with empty `data.matches`; the zero cursor returns 404.
- Inspected the actual minified page bundle around webpack module `40782`. This module defines both pagination actions:
  - `YC` (results) and `GZ` (fixtures);
  - both construct a request with URL `/soccer-league-matches/{typeOfMatches}/{seasonId}/{teamId}/{lastMatchId}`;
  - request method defaults to GET in the shared request client; no `data` or body is supplied in the action.
- The page component calls the shared header helper and dispatches these actions with the active season ID, selected team filter (0 for all teams), and current last-match cursor. Thus the URL parameters and page action are now directly confirmed from source, not inferred.
- Remaining unknown is the shared network/request module (webpack module `92237`): Axios instance setup, request/response interceptors, default method/headers, URL normalization, and any request transformation. Updated the diagnostic scan to capture module `92237` and nearby strings for interceptors, credentials, transforms, params serialization, and baseURL.
- Run #14 is ready to execute. It remains read-only and only downloads public page scripts / makes GET requests. No write operations, no changes to PESLEAGUE match data, and no changes to `main`.
- Next: dispatch diagnostic #14 on this test branch; inspect module `92237` excerpts and compare the browser transport contract against the Python request. If the client config is still not enough to explain empty responses, the next step is a user-browser DevTools Network capture of the actual successful pagination request, rather than inventing headers or spoofing client IP data.

### 2026-12-12 — diagnostic run #14 inspected

- Run #14 completed successfully on the test branch (run ID `49002706649`, commit `9c3b68fdcba10d3f6444d20dfa3a01107ccb7d9b`). Artifact `nbbet-multi-league-diagnostic` downloaded and inspected.
- Correction to the previous investigation: webpack module `92237` is Immer (state immutability library), not the network client. The search term matched a module ID in the large application bundle but did not identify the Axios transport.
- The actual configured Axios client is webpack module `78407`. It imports Axios from module `39989`, creates an instance with:
  - `baseURL = https://app.nb-bet.com/v1`
  - `responseType = json`
  - timeout 15 seconds in the browser (or 0 in the server-rendering environment).
- Module `78407` installs one request interceptor: if `Accept-Language` exists, it resolves the API host for that locale and sets `baseURL` to that host plus `/v1`. No response interceptor is installed in this client module. The action itself uses a plain GET URL; no request body is supplied.
- This confirms the Python probe already uses the correct API base host and GET semantics. The remaining difference is likely not an omitted JSON body or an obvious client interceptor. It is not yet established whether cookies, session context, IP/region, or a server-side condition affects the API response.
- Updated the diagnostic scan to target actual module `78407` and Axios implementation module `39989`, replacing the incorrect `92237` target.
- Next recommended step: capture one real successful pagination request in the user's browser DevTools Network panel while clicking the NB-Bet "show more" control. Compare exact Request URL, method, request headers, cookies (do not share cookie values or authorization secrets), response status, response body, and Initiator. A screenshot with sensitive values hidden or a HAR with cookies/authorization redacted is sufficient. This is now more reliable than further guessing at headers.
- No importer or match-data writes were performed. All work remains on `test/nb-bet-import-2026-27`; `main` and existing season data are untouched.

### 2026-12-12 — browser Authorization difference and secret support

- User captured the real browser pagination request for EPL season ID 9532. Request URL was `/v1/soccer-league-matches/1/9532/0/1608106`, method GET, status 200. Response contained a non-empty `data.matches` array (visible first record Brighton–Arsenal), proving the API endpoint and cursor work in the browser.
- The browser Request Headers included `Authorization` with a JWT-shaped value, while earlier GitHub Actions diagnostics had no token in serialized page state. This is a strong candidate for the empty API responses, but still requires a controlled test.
- The screenshot exposed the authorization value. Treat it as compromised: user should invalidate/log out existing sessions if NB-Bet supports it, sign in again to obtain a fresh token, and must not send the token value in chat or commit it to the repository.
- Updated `tools/nbbet_diagnostic.py` to prefer environment variable `NB_BET_AUTHORIZATION` over any token found in public page state. Reports only whether a token was present and its source; never records the token itself.
- Updated `.github/workflows/nbbet-diagnostic.yml` to pass GitHub Actions secret `NB_BET_AUTHORIZATION` into the diagnostic process.
- User action required: add a repository Actions secret named `NB_BET_AUTHORIZATION` containing the fresh Authorization header value exactly as shown in their own browser, without sharing it. Then run the diagnostic workflow on this test branch.
- All changes remain on `test/nb-bet-import-2026-27`. No token values, cookies, or credentials were added to source, reports, or commit history; no match data was modified.

### 2026-12-12 — run #15 authenticated probe

- Run #15 completed successfully on test branch (run ID `49008050877`, commit `9ccd4962ca0423d61bcd29c4bc375aa64388e91e`). Artifact was downloaded and inspected.
- The diagnostic report confirms `authorization_token_present=true` and `authorization_token_source=github_actions_secret`. The secret was passed into the process; its value was not recorded in the artifact.
- Despite authenticated request, EPL results cursor `1608106` still returned HTTP 200 with 0 matches; fixtures cursor `1607908` also returned 0 matches. Therefore Authorization alone does NOT explain the difference.
- Comparing the user's browser Headers screenshot against the Python request revealed another exact header: browser sends `Timezone-Offset: -120` when Authorization is present. The previous Python probe omitted it.
- Added `Timezone-Offset: -120` to the diagnostic API request to match the user's browser (Ukraine winter offset shown in their screenshot). This is the only newly introduced request-header difference in this test.
- Next: run #16 on the test branch. If it still returns empty arrays, investigate remaining browser request context/cookies and compare the exact browser request via Copy as cURL with all credential values redacted before sharing. Do not guess or fabricate client IP headers.
- Token value remains only in the GitHub Actions secret and is never logged. No match data or main branch changed.

### 2026-12-12 — run #16 inspected

- Run #16 completed successfully on test branch (run ID `49008349756`, commit `71b8c341a19ebd4064c799af5250fb24a6e1db27`). Artifact downloaded and inspected.
- The report confirms `authorization_token_present=true` and `authorization_token_source=github_actions_secret`; token value was not recorded.
- The Python API request now includes `Timezone-Offset: -120`, verified directly in the committed script. Results and fixtures still return HTTP 200 with empty `data.matches`. Thus Authorization plus timezone header are still insufficient to reproduce the browser response.
- Browser Headers screenshot also visibly included a `Window` request header (a numeric value) in addition to Authorization, Accept-Language, Referer, User-Agent, and Timezone-Offset. The browser request screenshot showed 10 request headers total; only visible non-secret header names/values should be captured for further comparison. Do not ask user to share Authorization, Cookie, or other secret values.
- Next: inspect the exact browser request's remaining non-secret headers (especially `Window`) and whether a cookie is present; use DevTools "Copy as cURL" only locally to compare, with all credentials removed before any sharing. Also investigate whether the backend ties the token to a browser/session/window context. Do not spoof IP or fabricate credentials.
- No match data changed; all work remains on the test branch; secret remains outside source and artifacts.

### 2026-12-12 — browser request headers reviewed

- Latest user screenshot shows 10 browser Request Headers: Accept, Accept-Language, Authorization, Referer, Sec-CH-UA, Sec-CH-UA-Mobile, Sec-CH-UA-Platform, Timezone-Offset, User-Agent, and Window.
- Browser values visible: Accept `application/json, text/plain, */*`; Accept-Language `ru`; Referer `https://nb-bet.com/`; Sec-CH-UA indicates Chromium/Google Chrome 158; Sec-CH-UA-Mobile `?0`; Sec-CH-UA-Platform `"Windows"`; Timezone-Offset `-120`; User-Agent Chrome 158 on Windows. The screenshot again exposes Authorization; treat the token as compromised and rotate/revoke it. Never ask the user to share it again.
- Current Python request is not yet an exact browser match: it adds Origin (not present in the 10 headers shown) and lacks Sec-CH-UA*, User-Agent Chrome 158, and Window.
- Added read-only bundle scanning for the string `Window`, timezone header, Sec-CH-UA, and common viewport/screen properties. This is intended to locate how the app generates the custom Window header before reproducing it; do not hardcode the screenshot's numeric Window value because it may be session/request-specific.
- Next: run diagnostic scan to inspect the app's Window header generation and then add only confirmed browser-equivalent headers. Credentials remain in GitHub Actions secret only; no secret values stored in repo or reports.

### 2026-12-12 — run #17 inspected

- Run #17 completed successfully on `test/nb-bet-import-2026-27` (run ID `49009082012`, commit `969e663c2a05f87641791862a6c07a5da066ff40`). Artifact `nbbet-multi-league-diagnostic` downloaded and inspected.
- All five competition pages still expose embedded initial HTML match data (EPL, LaLiga, Serie A, Ligue 1, Champions League); API cursor probes from Actions remain empty. EPL results cursor `1608106` returns HTTP 200 with 0 matches; fixtures cursor `1607908` returns HTTP 200 with 0 matches.
- Crucial source-code finding: webpack module `33957` is the shared header factory for API requests. In client-side pagination it constructs only `Authorization` and `Accept-Language`, and adds `Timezone-Offset` only when token exists. It does NOT construct a `Window` header. In server-side context it may add `Client-Url`, `Client-IP`, `Client-User-Agent`, `Client-Cookie`, `Client-HTTP-Version`, and `Client-Referer`.
- Therefore do NOT hardcode or try to reproduce the numeric `Window` value: it is not part of the discovered NB-Bet application header helper and may be injected by browser tooling/another layer. The prior hypothesis that Window is the missing app-generated header is unsupported.
- The authenticated Python requests already match the client header factory's core auth/language/timezone behavior. The outstanding mismatch is likely elsewhere (request environment, IP/region, session binding, backend anti-automation, or the user's screenshot request context); none is proven. GitHub Actions reports countryCode US, while user browser session is in Ukraine; treat regional behavior as a hypothesis only.
- Next investigation should pivot away from adding browser fingerprint headers: compare the exact browser response metadata and app's pagination action/transport configuration, and test whether API access is tied to origin/session/region. Never log or share Authorization/Cookie; no IP spoofing. No data changed; main branch untouched.

### 2026-12-12 — pivot to HTML embedded match data

- Run #17 artifact review confirms the five public tournament pages each include structured match data in Next.js initial state. EPL initial state contains 100 result records and 100 fixture records; the API continuation endpoint remains empty from Actions.
- Webpack inspection confirms the client header factory does not generate the custom `Window` header. Stop pursuing Window as an API requirement.
- Strategic pivot: validate whether the embedded page state can be parsed reliably and used as the primary importer source, avoiding the empty API continuation endpoint where possible.
- Updated `tools/nbbet_diagnostic.py` to audit embedded results/fixtures: counts, field-key consistency, status counts, and first/last record shapes. Match records are public match data; no credentials are emitted. Existing API probes remain read-only for comparison.
- Next: user runs the diagnostic on test branch; inspect all five league audit results. If schema is stable, build an HTML-state importer and separately determine whether pagination beyond the initial 100 is available through server-rendered page variants or another public endpoint.
- Main branch and season data remain untouched. No secret values are written to artifacts.

### 2026-12-12 — run #18 embedded-data audit

- Run #18 completed successfully on test branch (run ID `49009508263`, commit `17f3f1f62a7e2b751a2201096c3b732adb8448f5`). Artifact downloaded and inspected.
- All five public league pages returned HTTP 200 and contained stable embedded arrays:
  - EPL season 9532: reported 143 matches; 100 results + 100 fixtures embedded.
  - LaLiga season 9612: reported 155; 100 + 100.
  - Serie A season 9466: reported 141; 100 + 100.
  - Ligue 1 season 9485: reported 118; 100 + 100.
  - Champions League season 9503: reported 198; 100 results + 36 fixtures.
- Within each competition and each array, all records had a consistent field-key set. Key mapping confirmed from real samples: `3` event slug containing match ID; `4` Unix timestamp in milliseconds; `7` home team; `10` home score (null for unplayed fixture); `15` away team; `18` away score (null for unplayed fixture). Team logo URLs at `8` and `16`; additional numeric fields `46`–`51` appear to hold match statistics, not yet semantically mapped.
- Embedded first/last records and timestamps show the arrays are populated with season match data, but embedded count is capped at 100 per list while the page reports larger total counts (118–198). Thus HTML-only extraction is viable for an initial batch, but not yet a complete season importer.
- API continuation probes still return empty matches (HTTP 200) when called from GitHub Actions. This confirms a pagination gap, not a problem parsing the initial embedded records.
- Next investigation: find the page's route/query/filter mechanism for obtaining subsequent embedded windows, or another publicly accessible read-only listing route. Build importer only after complete pagination can be demonstrated. Do not assume ordering of results/fixtures or map fields 46–51 without verification.
- No changes to match data or main branch. Secret remains outside repository and diagnostic artifacts.

### 2026-12-12 — pagination route investigation / run #19 prepared

- Reviewed the run #18 artifact's exact webpack snippets. The league page module exposes an initialization action `S(headers, params)` calling `/page-soccer-league/{leagueId}/{seasonId}/{teamId}/{tableCountOfMonths}/{refereesSortType}/{totalsMarketType}/{totalsSortType}`. This route is distinct from `/soccer-league-matches/{type}/{season}/{team}/{lastMatchId}`.
- The initialization route may return a fresh page payload under a different server-side query path. It is a candidate to investigate, not yet proven to provide more than the initial 100/100 records.
- Added a read-only probe for this route using public tournament ID parsed from the page URL, selected season ID, teamId=0, and default zero-valued filter/sort tuple. The report records only response shape, counts, reported total, and sample match IDs. Existing cursor API probes remain for comparison.
- Run #19 is ready. If the route returns complete or differently sized arrays, next step will vary only the pagination-relevant parameter after identifying its meaning in the page component. No blind assumption that tableCountOfMonths is a page number.
- No data writes, no main branch changes, no secrets logged.


### 2026-12-12 — 2026/2027 penalties block restored for review

- Restored a separate Штрафы section in the 2026/2027 test-site index.html; the block was missing from the new-season interface.
- Layout: Nikitin's table first, Zargana's second. Each table has exactly four agreed columns: Игрок, ЖК, КК, Штраф. Yellow and red card columns are color-coded.
- Each player has an editable row; rows can be added or removed. Per-player fee is calculated as 5 UAH per yellow card and 20 UAH per red card. Owner totals accumulate card counts and total UAH.
- No accumulated suspensions or additional punishments are included. New-season penalty records are stored in the existing 2026/2027 local backup object under penalties; the export/import backup therefore carries them with the season data.
- Verified on the test-branch file that the navigation item, section, four-column table, two owner datasets, persistence initialization, fee calculation, and agreed rule text are present.
- Changes are limited to index.html and this status file on test/nb-bet-import-2026-27. main, archived 2025/2026 data, and match results were not changed.
- Next: user visually reviews the penalties block on the test preview. Only after approval resume the NB-Bet pagination request investigation.


### 2026-12-12 — penalties section script repair

- Rechecked the test-branch `index.html` after the user requested visual verification of the restored penalties section.
- Found a literal `\\n` token immediately before the final `renderUCL();renderAll();` call. This caused a JavaScript syntax error and prevented the page initialization script from running, so the penalties tab could not render despite its HTML/CSS/renderer being present.
- Replaced the literal token with a real line break in `index.html` on `test/nb-bet-import-2026-27` only. Commit: `53173bb5d857e591535ea222b02f7b895f23c2df`.
- Re-fetched the committed file and compiled its inline JavaScript successfully. Confirmed the penalties navigation item, section, renderer, persistence, and rendering hook are present.
- `main` was not modified. Browser rendering on a published test URL still needs a live-page check; the repository branch itself is not automatically a separate GitHub Pages deployment.


### 2026-12-12 — full team names and penalties visibility follow-up

- User reported that the penalties block was still not visible in the preview and team abbreviations remained.
- Re-inspected the current test-branch `index.html`. The penalties nav button, section, container, renderer and render hook are present. The standings and UCL renderers output full team names, but the CSS clipped names with `white-space: nowrap`, `overflow: hidden`, and ellipsis; fallback logo badges also use short labels.
- Updated only presentation CSS in `index.html`: team names can wrap instead of being truncated in standings, match rows and UCL fixtures; removed the stray literal `\\n` text immediately before the backup section. Kept all stored team keys, match data, penalty data, and fee logic unchanged.
- New commit: `e44d21d05ca52db5d1f08a4d7defb2ff37f0efbf` on `test/nb-bet-import-2026-27`. Re-fetched the committed file and verified the single inline JavaScript block compiles; penalties navigation/section/render hook and full-name rendering are present.
- `main` remains unchanged. A live browser rendering check is still needed; GitHub branch source verification alone does not prove that a previously shared preview URL is serving this latest branch commit.


### 2026-12-12 — resilient tab navigation and runtime diagnostics

- User reported every tab from EPL through backup was unresponsive after the penalties tab appeared.
- Added a delegated capture-phase navigation handler at the very start of the inline script. It switches `.active` on the matching nav button and view section, and also supports the home-page league cards. This handler is registered before the rest of the application initialization so a later runtime exception cannot prevent tab navigation.
- Added a visible JavaScript error banner for runtime errors to make any remaining initialization failure diagnosable in the browser.
- Inline JavaScript syntax revalidated. Commit `70069eebb0720c0ebba8a69f034a6be3f08a7694` on `test/nb-bet-import-2026-27` only. `main` untouched.
- Next verification: hard-refresh the test preview and check tab switching. If the app still has an initialization error, the page should now display its exact JavaScript error in a red banner.


### 2026-12-12 — navigation changed to native anchor links

- After the user confirmed the tabs still did not respond, inspected the exact committed HTML. The nav buttons depended on JavaScript event handlers; the application also ran `renderAll()` before registering the original handlers, so a runtime exception during initialization could leave every tab dead.
- Replaced the ten navigation buttons with ordinary `<a href="#section-id">` links and added CSS `:target` handling. Tab switching now works through native browser fragment navigation and does not depend on application JavaScript. All ten links and matching section IDs were checked; inline JavaScript syntax also compiles.
- Commit `8d64bfaa60ee71debe5df657b2e006c3397fcd98` on `test/nb-bet-import-2026-27` only. No changes to `main`.
- Browser-level visual validation remains outstanding; user should hard-refresh the test preview to verify native tab navigation and report any remaining issue.


### 2026-12-12 — penalty input workflow and owner color coding

- Removed the visible “Добавить игрока” button from both penalty tables and removed its event handler. Existing penalty records, editable card/player fields, delete controls, calculations (5 UAH per yellow, 20 UAH per red), and LocalStorage data remain intact. New player rows will be added by the project maintainer from user-provided dictation/text/screenshots after clarification.
- Added existing owner color badges to league standings and match result cards using the current ownership mapping: Nikitin in blue; Zargana in green. Applied only where `owner(league, team)` returns an owner; other clubs remain unchanged. No team ownership mapping or data was altered.
- Commit `cadae0a72f9fd559a2da473d0931cd011e332267` on `test/nb-bet-import-2026-27`. Inline JavaScript syntax checked. `main` untouched.


### 2026-12-12 — owner teams highlighted by color only

- User clarified that owner names must not appear beside clubs. Removed the visible NIKITIN/ZARGANA text badges from league standings and match result cards.
- Team names are now highlighted directly: Nikitin-owned clubs in blue, Zargana-owned clubs in green. Standings rows also receive a subtle matching tint. Ownership mapping and all match/penalty data remain unchanged.
- JavaScript syntax validated. Commit `0ba9ae0f71fd391acf7c100a49a26e7fea73fbfc` on `test/nb-bet-import-2026-27`; `main` untouched.


### 2026-12-12 — owner labels explicitly disabled

- User again reported visible “Никитин” / “Заргана” labels beside teams. Re-inspected the latest source: team-name color classes were correct, but obsolete owner-badge styling remained. Removed the old badge styles and added an explicit hide rule for owner-label/badge elements. Removed the obsolete standalone .owner styling as well.
- Ownership is communicated only by the club name color (Nikitin blue, Zargana green) and the subtle standings-row tint. No owner text should appear beside a club.
- Commits: 72b181f313c62a4412ffd96b09e698bb1b9b0058 (HTML) and follow-up status update. Test branch only; main and season data unchanged.


### 2026-12-12 — release published to main

- User approved publishing the tested branch to production.
- Merged pull request #1 from `test/nb-bet-import-2026-27` into `main`.
- Merge commit: `adce1c52f8bfe0e620f85b7d500fad0c5d3f9983`.
- Updated `.github/workflows/nbbet-diagnostic.yml` on main first to resolve the pre-existing add/add divergence; the tested diagnostic workflow is now included in the merge.
- Verified the published `main/index.html` matches the tested source (blob SHA `8a3d19f6ad3cf2d047f5de111e4c3c12da775565`). Confirmed the obsolete `ownerBadge()` function and its render calls are absent; owner labels are hidden, while the penalties renderer remains, the add-player button remains removed, and native anchor navigation remains.
- No manual match-result data was migrated, reset, or overwritten by this code merge. Browser/Pages visual publication is still pending cache/deployment verification.


### 2026-12-12 — Champions League ownership highlighting

- Applied the same owner color treatment to the Champions League table: Nikitin-owned clubs (Barcelona, Manchester City, Inter) use blue team-name text and a subtle blue row tint; Zargana-owned clubs (Real Madrid, Liverpool, PSG) use green text and a subtle green row tint.
- Applied matching owner text colors to those clubs in the five-round fixture cards.
- Removed the visible notice naming the Excel file used for the approved squad/calendar. Fixture data and pairings were not changed.
- JavaScript syntax validated; all targeted source replacements and post-edit checks passed.
- Commit: `f05507e786d243386aae962617a147fbedbe07de` on `main`.


### 2026-12-12 — add Roma to Nikitin's Champions League ownership

- Updated only the Champions League-specific `uclOwner(team)` mapping: Nikitin's five clubs are Barcelona, Manchester City, Inter, Roma, and Club Brugge (Брюгге).
- Roma receives the same blue team-name styling and subtle blue row tint in the UCL table, and blue team-name styling in UCL fixture cards.
- Domestic league ownership mapping was not changed; Roma is not marked as Nikitin's team in Serie A.
- JavaScript syntax check passed. Commit: `6b28ce35da2e51e596ad2be81e87281e1b1d6c89`.


## Release preparation — 2026-12-13

- Updated `.github/workflows/openmatchday-feed.yml` to run on pushes to both `main` and the integration test branch.
- Workflow checkout now follows the triggering ref (`${{ github.ref }}`) rather than hard-coding the test branch. After promotion, the scheduled run will operate on the default branch; test pushes continue to test on the test branch.
- Removed isolated `validation.html` from the release branch so its synthetic UCL scores and test penalty data cannot be published as part of the production release.
- The production entry point remains `index.html`; no production match records or penalty data were edited in this step.
- These changes are committed to `test/open-matchday-integration-2026-27` only. PR #2 must be rechecked and the workflow rerun before merge. `main` is still unchanged.
- Workflow update commit: `7ee7b2229f5e0b9d4c9cf498327f24f895c1f3d4`.
- Validation page removal commit: `74b59d531aef640eacee4d87a7f684a0776b743b`.


## Production release completed — 2026-12-13

- Pull Request #2 was merged into `main`: https://github.com/vitalijzargana-pixel/pesleague/pull/2
- Merge commit: `633a67ca7e0fc02e0293d17b33acc96d6ff67cf3`.
- Before merge, the Open-Matchday workflow was changed to run on pushes to both `main` and the integration test branch, and to check out the triggering ref (`${{ github.ref }}`). The daily schedule now resides on the default branch and can run against `main`.
- Removed isolated `validation.html` from the release contents; its synthetic UCL results and test penalty rows are not part of production.
- Confirmed `main` contains the updated `index.html`, workflow and normalized feed. Feed contains 454 importable results (EPL 115, La Liga 125, Serie A 117, Ligue 1 97).
- Post-merge workflow run #35 completed successfully: https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49130407825
- Main branch is now the released source. The test branch remains available for further development.
- GitHub Actions verification passed after merge. Actual browser/Pages visual check remains a separate final check; do not claim it was completed based solely on the workflow.


## 2026-12-13 — eFootball-inspired home screen (work branch)

- Created isolated work branch `feature/efootball-home-menu-2026-12-13` from the reviewed preview branch.
- Replaced only the home view markup and added home-view-scoped responsive styling for a game-style start screen, four legend name panels, season branding, and five clickable competition tiles (EPL, La Liga, Serie A, Ligue 1, Champions League).
- Kept existing competition views, match tables, result rendering, standings logic, penalties, local storage, import code, and archive behavior outside the home view unchanged.
- Preserved the existing match-count and big-win counter element IDs used by the existing scripts.
- The first implementation is a CSS-led structural preview. The generated composite artwork is not yet embedded as a repository asset; the four player panels currently use names rather than the uploaded portraits. This is a known visual follow-up, not a data/functionality change.
- Not merged to `main` and not deployed to production. User review required.


## 2026-12-13 — Home navigation revised to match user's visual reference

- Reworked the home screen structure to match the supplied reference: wide banner area, five tournament tiles beneath it, and a separate "Дополнительно" tile.
- Removed the duplicate tournament navigation tabs and the Results, Big Wins, Penalties, and Backup tabs from the top navigation. Kept a single "Главная" return tab for inner views.
- Moved Big Wins, Penalties, and Backup entry points into the expandable "Дополнительно" area.
- Removed the Results entry point from navigation; the underlying results view/data has not been deleted in this pass, to avoid destructive changes to match records or dependencies.
- Existing league/UCL views and all data logic remain outside the home-view rewrite.
- Important visual limitation: the actual illustrated four-player banner asset still needs to be embedded. This commit currently establishes the correct banner container and menu structure; it does not claim the portrait artwork is complete.
- Work branch only; no merge or production deployment.


## 2026-12-13 — home screen revision from user's visual reference

- Reworked the home layout to follow the supplied wide 16:6 reference composition: full-width top banner area, five competition tiles directly below, and a separate "Дополнительно" tile below the competitions.
- Removed the redundant top navigation strip and the standalone "Все результаты" view. Existing league/UCL sections remain the destination for match results.
- Moved access to "Крупные победы", "Штрафы", and "Резервная копия" under the expandable "Дополнительно" tile.
- Existing match records, tables, calculations, penalty storage, import logic, and archive data were not intentionally changed.
- Important asset limitation: the supplied banner artwork is not yet committed as a repository binary asset in this branch; the hero currently has a designed stadium-style fallback background and brand overlay. The final player artwork must be added as a repository image asset before this visual can be considered complete.
- Changes remain isolated to `feature/efootball-home-menu-2026-12-13`; no production merge or deployment.


## 2026-12-13 — navigation startup bug fix

- Root cause found: removing the standalone Results screen also removed its filter inputs, but two unguarded JavaScript listeners still attempted to bind to those missing inputs. This threw during initialization before `renderUCL()` and `renderAll()`, so league tables and match content never rendered.
- Removed the stale listeners. The common render sequence remains active, and the competition/UCL containers and data-rendering functions remain in place.
- No match, standings, fixture, disciplinary, or archive data was changed.
- The banner CSS now points to `assets/pesleague-efootball-banner.jpg`; the binary asset still needs to be committed and is not yet available in the branch.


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


## 2026-12-14 — Flashscore per-match player-statistics capability found

- Inspected the current branch HEAD, scorer UI aggregation, scheduled workflow, scraper script, and the actual committed JSON feed. No application or workflow code was changed in this investigation.
- Confirmed the currently committed feed is not usable as a season baseline: every scorer row in all five competitions has exactly 3 goals (EPL 247 rows, La Liga 262, Serie A 268, Ligue 1 215, UCL 327). The existing validation checks only that goals are a non-negative integer, so it accepts this visibly corrupt output. Do not display or use this aggregate feed for replacement calculations.
- Root cause in the current integration: the script calls only `/tournaments/top-scorers`, which returns cumulative competition leaderboard rows; it stores only player name and goals, without team, match id, round, or player appearances. This endpoint alone cannot support screenshot-covered match replacement or historical round snapshots.
- A viable upstream capability was found in the open-source Flashscore scraper currently cloned by the workflow: `GET /tournaments/results?tournament=<competition-link>&page=<n>` exposes completed match records and pagination; `GET /matches/player-statistics?match=<match-id>` exposes player-level statistics for an individual match, including player identity, team identity, starter status and typed statistic values. The scraper implementation uses Flashscore's persisted match-statistics queries (`epmsse` and `epmsd`). This provides a concrete path to per-match/per-round contributions without investigating substitution events or goal incidents.
- Next technical validation: inspect the actual player-statistics schema/stat labels and match result round fields; then run a small controlled sample across the five competitions to confirm goal values, team names, completed-match IDs, round mapping, and API rate/response behavior. Only after that build raw per-match snapshots and calculate displayed round totals by excluding screenshot-covered match IDs and substituting screenshot records for BOTH teams.
- Preserve raw Flashscore match/stat snapshots. Do not infer games/appearances from substitutions; if Games cannot be populated reliably from the source's starter/participation fields, keep the display decision explicit rather than inventing values.
- Existing branch remains `feature/flashscore-scorer-snapshots-2026-27`. `main`, published site, match results, standings, Open-Matchday, discipline, UCL data and 2025/2026 archive were not changed.


## 2026-12-14 — Read-only per-match Flashscore probe passed across all five competitions

- Added `tools/diagnose_flashscore_match_stats.py` and repurposed the feature-branch scorer workflow as a read-only diagnostic. It does not write the website's scorer JSON, match results, or any production data. The workflow uploads a diagnostic artifact only.
- GitHub Actions run **49377554637** completed successfully on `feature/flashscore-scorer-snapshots-2026-27`; artifact `flashscore-match-statistics-diagnostic` (artifact ID `16802965765`) was created. The diagnostic returned successful results for all five competitions.
- Live probe confirmed `/tournaments/results?tournament=...&page=1` returns completed match records with stable match ID, round label, date, status, both teams and scores, plus pagination. First-page samples: EPL 108 of 149 matches; La Liga 104 of 161; Serie A 108 of 149; Ligue 1 105 of 126; UCL 108 of 198. Each competition currently reports two pages; do not hardcode these counts.
- Live probe confirmed `/matches/details?match=<id>` returns the match round, date, teams, score, and whether player statistics are available. `/matches/player-statistics?match=<id>` returns per-player rows with player identity, team identity, starter flag, and typed statistics.
- The exact per-match statistic label is **`Goals`** in all five sampled competitions. The sum of player-level `Goals` values matched the official match score in every sample: EPL Crystal Palace 2–1 Manchester United (3 goals); La Liga Real Madrid 5–0 Osasuna (5); Serie A Atalanta 3–0 Genoa (3); Ligue 1 Lyon 1–2 Marseille (3); UCL Arsenal 2–4 Real Madrid (6). This validates the required goal-contribution extraction path.
- Match rounds were returned as expected (e.g. EPL Round 15, La Liga Round 16, Serie A Round 15, Ligue 1 Round 14, UCL League phase - Round 6). The UCL label needs its own round parser, separate from domestic integer rounds.
- The response also includes player names and team membership, so the per-match replacement can be applied to both teams. Do not assume `is_starter=false` means a player did not appear; this diagnostic was for goal attribution, not appearance/game counts. Keep Games separate until a reliable participation field is explicitly validated and agreed.
- Fixed the diagnostic JSON writer's trailing newline encoding after inspecting the first artifact. The first successful artifact remains readable after removing the literal suffix; the source script now writes a normal JSON newline. No automatic rerun was triggered by the bot-authored script correction.
- Next implementation step: expand the diagnostic from one sample per competition to complete paginated match lists, fetch player statistics for every completed match, retain raw per-match snapshots by competition and round, and add regression checks that per-match scorer goals sum to match scores (accounting for own goals if needed). Then apply screenshot match-ID replacement for BOTH teams and build round snapshots.
- All work remains on `feature/flashscore-scorer-snapshots-2026-27`. No production `main`, published site, match results, standings, Open-Matchday, discipline, UCL fixture data, or 2025/2026 archive was modified.


## 2026-12-14 — Controlled full-pagination diagnostic prepared (execution pending)

- Updated `tools/diagnose_flashscore_match_stats.py` in this feature branch (commit `91d5b02e85c1c9e7abb8b86cfd4a63c2313a3d91`).
- The diagnostic now requests every available results page for each of the five competitions, with a safety cap of 10 pages per competition. It records page counts, round labels, result-row fields and any availability flags.
- To avoid an uncontrolled burst of requests, it fetches player-statistics details for at most one sample match per results page (maximum 10 match samples across the five competitions if each has two pages). It prefers an explicit positive `has_player_statistics` flag where present.
- Each sampled match records player-statistic labels, player-level Goals sum and comparison with the match score. The run remains read-only and cannot write site/scorer/result data.
- The source update is committed, but a new GitHub Actions run has NOT yet been confirmed. Do not treat page-2 pagination, availability flags, or round coverage as validated until a successful run artifact is inspected.
- No production `main`, published site, Open-Matchday implementation, standings, match results, discipline, UCL fixture data or 2025/2026 archive was changed.


## 2026-12-14 — Controlled full-pagination diagnostic verified

- GitHub Actions run **49378276267** (run #6) completed successfully on `feature/flashscore-scorer-snapshots-2026-27`, head commit `91d5b02e85c1c9e7abb8b86cfd4a63c2313a3d91`. Diagnostic artifact ID: `16802179163` (SHA-256 `fbc88b61d139dd9b5586841ab3875cacc413c93c020fd912d0cd240a0a5383ae`).
- Full pagination was confirmed for all five competitions: EPL 149 matches (100 + 49); La Liga 161 (104 + 57); Serie A 149 (100 + 49); Ligue 1 126 (105 + 21); UEFA Champions League 198 (108 + 90). These are live counts from this run, not constants.
- The diagnostic collected 10 player-statistics samples: one per page for each competition. All 10 returned player-level rows and the `Goals` statistic. Nine samples had player Goals sum equal to the final score. The one mismatch was Angers 1–2 Rennes (Ligue 1, Round 3): player Goals sum 2 versus score total 3, explained by Jordan Lefort recording 1 Own goal. Therefore validation must account for own goals separately; a raw player Goals sum alone is not a universal match-score invariant.
- Samples covered page 2 for all five competitions, confirming the second page is accessible and contains older rounds. UCL round strings use `League phase - Round N`; keep a dedicated UCL parser.
- Results rows do not expose `has_player_statistics` in this run, so the diagnostic correctly fell back to one sample match per page. Do not interpret absence of that field as absence of player statistics.
- This remains a bounded diagnostic, not a full ingestion: only 10 match-statistics payloads were fetched. No scorer feed, website, match result, standings, Open-Matchday, discipline, UCL fixture data or 2025/2026 archive was modified. No production merge/deploy was performed.
- Next: design the ingestion and validation layer to preserve immutable per-match raw payloads, normalize player/team IDs and distinguish credited Goals from Own goals. Add a regression rule that reconciles credited goals plus own goals with match score, then apply screenshot-covered match replacement for both teams. Do not start an unrestricted hundreds-of-calls fetch until request volume, retries, and snapshot storage are bounded.


## 2026-12-14 — Top Scorers per-match data architecture documented

- Added `docs/TOP_SCORERS_DATA_MODEL.md` as the implementation contract for immutable match snapshots, incremental/resumable collection, normalized player/team IDs, per-match goal validation, round aggregation, and screenshot replacement.
- Confirmed exact statistic IDs in the diagnostic artifact: `GOALS` (credited goals) and `GOALS_OWN` (own goals). Match score reconciliation must be side-aware: a team's score equals its players' credited Goals plus own goals recorded by the opposing team. Own goals are not added to the own-goal scorer's personal scorer tally.
- Additional review of all 10 diagnostic samples found `MATCH_MINUTES_PLAYED` present on every player row. All starters had positive minutes; non-starters with zero minutes were unused players, and non-starters with positive minutes represented appearances. This is promising evidence for Games = minutes > 0, but remains a candidate pending broader validation across more matches and approval before display. Do not use `is_starter` as appearances.
- The architecture explicitly requires incremental fetching (new/missing/changed match IDs only), bounded batches, retry/backoff and resumable checkpoints; it prohibits an unbounded daily refetch of every historical match.
- No production code or scorer feed was changed in this step. No match/result, Open-Matchday, standings, discipline, UCL fixture or 2025/2026 archive data was modified. Work remains feature-branch only.
- Next implementation: add a small pure normalizer/validator with fixture tests for normal goals, own-goal score reconciliation, invalid/missing stats, stable IDs, and screenshot replacement on both sides. Do not yet enable the scorer UI or broad ingestion.


## 2026-12-14 — Pure per-match scorer normalizer and regression tests added

- Added `tools/top_scorers_normalizer.py`: a pure, no-I/O normalizer keyed by Flashscore player/team IDs. It reads statistic IDs `GOALS` and `GOALS_OWN`, keeps own goals out of personal scorer totals, and reconciles each side's score using the opposing side's own goals.
- Added `tools/test_top_scorers_normalizer.py` with five unit tests: ordinary goal reconciliation, own-goal reconciliation and exclusion from scorer totals, score mismatch quarantine, complete screenshot replacement for both teams, and ignoring unverified screenshot records.
- Local test result: **5/5 passed** using Python unittest. The test module is also wired into the existing manually dispatchable diagnostic workflow before the read-only Flashscore probe.
- Workflow push path filters now include the normalizer and its test. No data ingestion or website integration was added; this is isolated normalization logic only.
- Important boundary: this module does not fetch or persist raw snapshots, map Flashscore team IDs to site canonical keys, infer Games, or update the UI. Those remain later tasks.
- No production/main changes or deployment. No match results, standings, Open-Matchday, discipline, UCL fixtures, or 2025/2026 archive data changed.
- Next: run the updated workflow to validate the tests in GitHub Actions, then extend fixtures with missing/duplicate statistic IDs and test round-key normalization separately before building the incremental snapshot collector.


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

- GitHub Actions run **49382554851** completed with **SUCCESS** on commit `41475283f7d9afe2e6ee9581a2cc55fdc5152e8c` in `feature/flashscore-scorer-snapshots-2026-27`. All **17/17** normalizer and round-parser tests passed. The read-only diagnostic completed and uploaded artifact **16805457532** (SHA-256 `6cf271a846fe1c1721b9ce8fd96887130b7e0d8bdce0ffcc4556ccc6a4c0a119`).
- The expanded diagnostic selected **10 evenly spaced completed matches per competition** (50 samples total), with full paginated result indexes and at most 50 detailed-statistics requests. Player statistics were available in **48/50** samples. The two unavailable samples were UCL qualification-stage matches labelled `Qualification - 1/8-finals`; importantly, all **six sampled UCL League-phase matches** returned player statistics.
- Across the 48 samples with player statistics there were **2,093 player rows**. **2,092** rows contained exactly one valid `MATCH_MINUTES_PLAYED` value; one La Liga row had no minutes-stat ID because its statistics array was empty. There were **1,509 positive-minute rows** and **583 zero-minute rows**. No duplicate player IDs, missing minutes values, or malformed/duplicate minutes-stat rows were found.
- Every one of the **1,056 starters** in the 48 matches with player statistics had positive minutes; no starter had zero or unknown minutes. Among substitutes, **453** had positive minutes and **583** had zero minutes. This consistently supports the rule **Games = MATCH_MINUTES_PLAYED > 0** for rows where the minutes statistic is present.
- Data rule: a row with a valid minutes value greater than zero contributes one appearance; a valid zero contributes none. A player row with no minutes statistic remains **unknown** and must not be silently treated as zero or as an appearance. A match with no player-statistics payload must remain unavailable/unprocessed for appearances until a safe fallback or verified manual data exists.
- Decision: the minutes field is sufficiently consistent in this 48-match, five-competition sample to proceed with the scorer data-model implementation using the above guarded Games rule. This is not proof of 100% season-wide source coverage; preserve unknown states and quarantine incomplete matches. Do not infer appearances from `is_starter` alone.
- The diagnostic artifact also contains some raw aggregate-goals-versus-score discrepancies, including matches with own-goal rows. Those require the already specified side-aware `GOALS` / `GOALS_OWN` reconciliation and must not be interpreted as minutes-diagnostic failures or resolved by counting own goals as personal scorer goals.
- The run was read-only. No production `main`, published site, scorer UI/feed, match results, standings, Open-Matchday logic/data, discipline, UCL fixture data, or 2025/2026 archive was changed. Next: proceed with the bounded raw per-match snapshot collector and derived round snapshots; keep all writes isolated to this feature branch and update both status documents for every project change.


## 2026-12-14 — First bounded snapshot collector implementation

- Added `tools/top_scorers_snapshot_collector.py`: bounded paginated results retrieval (maximum ten pages per competition), completed-match gating, default maximum ten new detailed match-statistics requests per competition per invocation, content-hash-named append-only raw revisions, and per-competition index manifests.
- The collector validates each match through the existing score-aware normalizer. Valid records preserve exact match details and player-statistics payload, typed round, source hash, normalized scorer credits, and guarded appearance state. `MATCH_MINUTES_PLAYED > 0` means one appearance, zero means none, missing/malformed means unknown.
- Failed or unreconciled matches are quarantined in the manifest; they are not converted to zero-goal records. Already validated and quarantined match IDs are not repeatedly fetched. No scheduler or production importer was enabled.
- Added `tools/test_top_scorers_snapshot_collector.py` for completion gating, pagination/request limits, stable hashes, append-only persistence/idempotent repeat, and mismatch quarantine. Updated the feature-branch diagnostic workflow to run the new tests.
- Not yet live-tested against the source. Before any real data collection, verify the current results status representation and run into a disposable data directory. Canonical site player/club mapping, screenshot replacement integration, and round aggregation remain unimplemented.
- Changes are confined to `feature/flashscore-scorer-snapshots-2026-27`. No production `main`, published site, match results, standings, Open-Matchday, discipline, UCL fixtures, or 2025/2026 archive was modified.


## Snapshot collector CI validation — 2026-12-14

- GitHub Actions run **49387220445** (run #13) completed with **SUCCESS** on collector/workflow commit `1334190592950564343c8835802c8fd502ff2365`.
- The unified test command passed **23/23 tests**: 12 normalizer, 5 round-parser, and 6 snapshot-collector tests. The collector tests explicitly verified append-only raw snapshot persistence, repeat-run idempotency, bounded pagination/request settings, completed-match gating, and quarantine on score mismatch.
- The workflow's read-only Flashscore diagnostic also completed for all 5/5 competitions and uploaded artifact **16806233266** (SHA-256 `eb486faf870f56804998a1973cde9adab4e8cef404111630657ddde487ec5986`).
- This CI run tested the collector's local behavior against controlled fixtures; it did **not** execute the collector against live match data. The artifact belongs to the separate read-only diagnostic, not a collector import.
- Next: verify exact live results-row status values and run a bounded collector smoke test into a disposable directory before any raw data is committed. Do not enable scheduled ingestion, round aggregation, screenshot replacement, or site UI yet.


## Screenshot scorer evidence batch 01 recorded (2026-12-15)

- Added `data/top-scorers/manual-evidence/2026-12-14-screenshot-batch-01.json` on this feature branch (commit `616e358bbe63a4632336d9ba11c851034cbcb3dc`).
- Recorded eight user-confirmed PESLEAGUE matches and scorer/minute breakdowns: Inter–Monza 3:2; Torino–Milan 1:3; Toulouse–Lyon 0:5; PSG–Rennes 3:1; Newcastle–Liverpool 2:1; Manchester City–Bournemouth 1:1; Real Madrid–Real Sociedad 4:1; Barcelona–Athletic Club 3:0.
- Evidence is explicitly `pending_match_identity_review`: exact Flashscore match IDs, fixture rounds/dates and canonical team/player IDs are not established by the supplied screenshots. Therefore this file is an evidence ledger only and is not consumed by the round builder; no screenshot replacement or scorer aggregate is claimed yet.
- No production/main, website UI, Open-Matchday, match results/standings, discipline, UCL fixtures/results or 2025/2026 archive changed.
- Next: map each evidence record to its exact validated raw match ID and review stable team/player IDs; only then promote it to `manual.json` with `manual_verified` status and run the cumulative builder.

## Top scorers — diagnostic artifact inspection (2026-12-15)

- Inspected Actions artifact from run `49651888530` (`flashscore-match-statistics-diagnostic.zip`). It is a diagnostic sample, not a season dataset: the diagnostic paginates all results pages but fetches detailed player-statistics for at most 10 evenly spaced matches per competition; the disposable collector smoke saves only 1 match per competition.
- Results feed currently exposes 159 EPL rows (159 completed), 167 La Liga (167), 159 Serie A (159), 131 Ligue 1 (131), and 206 UCL rows (116 League phase completed). These are feed row counts, not confirmed unique fixtures for the PESLEAGUE season; UCL qualification/knockout rows are outside the agreed League phase scorer scope.
- The five smoke snapshots are valid, score-reconciled samples with player-goal rows and stable Flashscore IDs, but are not sufficient to build season tables. They remain in the expiring artifact only; nothing was imported into repository data or the website.
- Rechecked the eight screenshot fixture candidates: seven exact home/away pair matches resolve to Flashscore Round 1; PSG–Rennes remains not found. The resolver already contains `Paris Saint-Germain`, `PSG`, and `Paris SG` aliases, so this is not simply a missing common alias. Do not promote any screenshot record yet; exact fixture identity and reviewed player/team IDs are still required.
- The diagnostic's `MAX_SAMPLES_PER_TOURNAMENT=10` and collector smoke `max_new_matches=1` are explicit test limits. The existing collector can fetch bounded batches, but the workflow does not yet persist a resumable full-season backfill between runs. No claim of full-season coverage is made.
- Next: design a resumable, artifact-preserving backfill workflow that processes all eligible completed matches in controlled batches, validates per-round coverage and score reconciliation, and preserves immutable raw revisions. Separately resolve PSG–Rennes against the complete results feed. Only after that should screenshot identities be reviewed and round snapshots built.
- `main`, published site, Open-Matchday, match results, standings, discipline, custom UCL fixtures/results and 2025/26 archive remain untouched.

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

- Added `data/top-scorers/ucl/2026-2027/allowed-fixtures.json` from the approved five-round, 65-match PESLEAGUE UCL calendar. The allowlist contains the 32 fixture pairs where neither club is controlled by Nikitin or Zargana; the seven controlled clubs (Real, PSG, Liverpool, Barcelona, Manchester City, Inter, Roma) are excluded.
- Updated the Flashscore collector to accept an explicit team-pair allowlist and updated the resumable runner to process UCL League-phase matches only when their home/away pair matches this neutral allowlist. Qualification/knockout matches remain excluded. UCL no longer gets skipped wholesale.
- Added team-name aliases for Flashscore English names and PESLEAGUE Russian display names, plus unit tests for allowlist exclusion and alias matching. Expected scope is 26 completed neutral fixtures from the 32 scheduled neutral pairs; this count is provisional until the live Flashscore run report confirms it.
- Collection remains append-only under `data/top-scorers`; no site UI, `main`, manual results, standings, discipline, Open-Matchday or 2025/26 archive was changed.
- Next: inspect the Actions run triggered by the runner update; confirm all 37 tests pass, review the actual UCL candidate/processed counts and every quarantined or skipped record, then continue bounded domestic and UCL batches. Do not build scorer totals until all required fixtures and screenshot replacements are validated.

## 2026-12-16 — Backfill report and push-conflict correction

- Reviewed Actions run `49734391139` and its uploaded report. The collector processed 25 matches each for EPL, LaLiga, Serie A and Ligue 1, plus 11 completed neutral UCL fixtures (111 total); quarantined count was 0. UCL returned 206 result rows, of which 11 matched the exact 32-pair neutral allowlist and were completed. The expected 26 is therefore not confirmed; the remaining UCL schedule needs a Flashscore-only fixture-identity investigation before expanding or changing the allowlist.
- The run's data commit was rejected because the remote feature branch advanced after checkout. The raw snapshots and indexes from that failed runner workspace were not committed; only the JSON report artifact was retained. The run used an earlier code SHA and did not include the later regex normalization fix.
- Updating the workflow to rebase the generated data commit onto the latest feature branch before pushing, and to use batch-size 25 on push events while retaining manual dispatch input. This makes the collector data commit resilient to independent journal commits.
- No `main`, published site, production UI, match results, standings, discipline, Open-Matchday records/protection, or 2025/2026 archive was changed. No scorer totals are published from this batch.
- Next: inspect a fresh run on the latest feature-branch HEAD, verify tests and committed snapshots/indexes, then investigate why only 11 allowed UCL fixtures appear as completed in Flashscore. Do not infer the other 15 from another source.


## Flashscore scorer backfill — post-deduplication verification queued (2026-12-16)

- Diagnostic workflow run #49746175061 completed **SUCCESS** on feature branch head `116928cf21430f66df559fad10af26a97b82c843`; all **38/38** scorer unit tests passed, including duplicate-result-row deduplication regression.
- This was the per-match statistics diagnostic workflow, not the resumable backfill. Its disposable smoke inspected one UCL candidate and screenshot fixture resolution; it did not validate the new full backfill coverage report or persist a new scorer batch.
- The backfill workflow supports `workflow_dispatch` (default 25 new matches per competition) and push-triggered execution when its workflow file or runner changes. No workflow-dispatch connector action is available in this session, so a minimal workflow-file update will be used to trigger the same bounded 25-per-competition backfill on the feature branch.
- Next verification: confirm backfill run completion, 38/38 tests, per-competition processed/remaining counts, UCL exact 32-pair coverage and duplicate-row diagnostics, then verify pushed index counts and update this record with actual results.
- No scorer UI/aggregates, production/main, published site, Open-Matchday results/standings/discipline, custom UCL results or 2025/26 archive changes.


## 2026-12-16 — Bounded Flashscore backfill run #49747636161 verified

- Resumable backfill completed successfully on feature branch; all 38/38 scorer unit tests passed. Report artifact: `top-scorers-backfill-batch` (Actions run #49747636161).
- Saved and pushed 25 new immutable match snapshots/index entries each for EPL, LaLiga, Serie A and Ligue 1 (100 total). Remaining new candidates reported: EPL 54, LaLiga 62, Serie A 54, Ligue 1 30. No collection errors or quarantined records. Ligue 1 skipped one candidate with no player-statistics payload; 26 attempts were needed to save 25.
- Duplicate result rows were deduplicated before processing: EPL 9, LaLiga 5, Serie A 9, Ligue 1 5. UCL feed had 8 duplicate rows.
- UCL: 32 approved neutral fixture pairs remain the fixed target. The report found 12 unique eligible completed Flashscore fixtures, all already indexed from the previous batch; therefore this run processed 0 new UCL fixtures. It lists 20 allowlist pairs as unmatched in the current Flashscore result feed. Report's `remaining_candidates: 0` means no new matched candidates in this batch, NOT full 32-pair coverage. Do not mark UCL complete; investigate the 20 unmatched pairs using Flashscore only.
- Data commit: `8e2242208043395507569c48c24821b4b85438b4`; workflow head before collection: `f9f431b1cb12914dee26d8e918cea1ad5e99731a`. The run pushed immutable snapshots/indexes to this feature branch only.
- Production `main`, published site, Open-Matchday results/standings/discipline, custom UCL results and 2025/26 archive were not changed. No scorer UI or aggregate tables were published.
- Next: continue bounded domestic batches; separately investigate UCL's 20 unmatched approved pairs on Flashscore, and retain screenshot identity review as a publication blocker.


## 2026-12-16 — Next bounded domestic scorer batch requested

- Latest verified baseline remains successful backfill run #49747636161: 25 new matches persisted for each domestic league; remaining candidates were EPL 54, LaLiga 62, Serie A 54 and Ligue 1 30. The neutral UCL allowlist still has 20 of 32 approved pairings unmatched in the current Flashscore result feed; UCL coverage is not complete.
- Updated only the scorer feature-branch workflow file (commit 01727823a134f9e877c9fc744ea302f01d239a93) to request the next bounded batch. A rerun of the prior backfill job was also requested through GitHub Actions; the connector has not yet returned a new job result, so no new collection, test pass, or data persistence is claimed.
- No scorer aggregates/UI published. Main/production, published site, Open-Matchday results/standings/discipline, custom UCL results, and 2025/26 archive remain untouched.
- Next: verify the rerun's 38-test result, processed/remaining counts, quarantine/duplicate diagnostics and successful push; then continue bounded domestic batches. Investigate unmatched UCL fixtures through Flashscore only. Keep the eight screenshot records pending until exact match and canonical player/team identity review is complete.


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


## 2026-12-16 — Scorer table UI rule clarification

- Verified the domestic scorer-table renderer reads `matches_played` from each generated round snapshot and displays it in the `М` column; no field-mapping change was required.
- Updated the explanatory note below the four domestic scorer tables to describe the simplified rule: controlled-club scorers use their club's completed-fixture count; opponents use distinct fixtures in which they scored against a controlled club. A dash means no value is available.
- Round 1 snapshots for EPL, La Liga, Serie A and Ligue 1 contain `matches_played` values and the new rule marker on affected rows. UI rendering change is limited to explanatory copy.
- Verified scope remains feature branch only. No main merge/deployment, Open-Matchday results, standings, discipline, UCL, manual ledger, or 2025/26 archive changes.


## 2026-12-17 — Domestic scorer snapshots and competition navigation

- Changed the verified scorer builder from Round 1 only to every round number containing validated regular-season fixtures in each domestic league index. Each cumulative snapshot validates screenshot replacement IDs against the manual ledger only through that selected round, plus unique match IDs, screenshot source attribution and goals reconciliation.
- Updated the feature-branch Actions workflow to build and commit all generated cumulative round snapshots after scorer source, UI or workflow changes; regression tests and inline JavaScript syntax validation remain required.
- Added domestic competition sub-navigation: “Таблица”, “Игры тура”, “Бомбардиры”. The scorer table is now in its own tab instead of permanently appended below standings and fixtures. UCL layout and scorer logic are unchanged.
- Pending verification: GitHub Actions must pass and generate the available round snapshots (including Round 2) before the Round 2 UI and “М” values can be called verified. No main merge, deployment, manual results, discipline, UCL data, or 2025/26 archive changes.


## 2026-12-17 — Scorer navigation/cache and club crest correction

- Follow-up user preview reported scorer navigation still appearing below the round content and Round 2 showing the not-yet-built message, despite successful generation of Round 2 snapshots. The current branch HTML already contains separate tab panels; hardened the tab click handler to capture phase and bumped the snapshot request cache key so preview/CDN caches cannot keep the old page/data response.
- Added ESPN crest-ID aliases for provider naming variants (including Man Utd/Manchester United, Newcastle, Nottingham, Tottenham, Hull, Ipswich, Alaves, Atletico Madrid, Dep. A Coruna and AS Roma) to reduce missing club crests when source names differ from the canonical team list.
- Round 2 snapshot files were confirmed present for all four domestic competitions in the feature branch; this UI correction is pending a fresh browser preview. “М” logic and scorer calculations were not changed.
- No changes to main, deployment, standings data, manual result ledgers, discipline, UCL, or 2025/26 archive.


## 2026-12-17 — Exclude unverified controlled-club fixtures from public scorer data

- User confirmed the three-tab competition layout (Table / Round fixtures / Top scorers) is the preferred visual design and must be preserved unchanged.
- Corrected the scorer snapshot builder: any domestic-league fixture involving a controlled club (EPL Manchester City/Liverpool; LaLiga Barcelona/Real Madrid; Serie A Inter/Milan; Ligue 1 Lyon/PSG) is now excluded entirely from Flashscore scorer snapshots unless a verified manual screenshot replaces the whole match for both teams.
- This prevents public Flashscore data from adding goals or appearances for our players and from adding opponent goals/appearances from matches we have not played ourselves. Once a screenshot is verified, the manual match data for both teams is included instead.
- League tables and round results remain driven by the site's own saved match records. Controlled-club fixtures remain awaiting manual result entry; until entered, they must not contribute played matches, scores, points, or scorer totals.
- Existing manual records are not deleted or overwritten. No changes to visual styling, team ownership mapping, match fixtures, standings calculation, or the approved manual screenshot replacement workflow.
- Feature branch only; no main merge or deployment. Automated regression/build validation pending.


## 2026-12-17 — Verified screenshot results synchronized with standings and round fixtures

- Corrected the previous assumption that screenshot-confirmed owner fixtures should remain absent from the league table. The verified gameplay screenshot ledger is now also an additive source for the site's national-league match database.
- On page load, the app fetches the competition manual ledgers and accepts only records marked `manual_verified` with the expected season/competition, exact fixture identity, a matching scheduled home/away fixture and round, valid score, and at least one controlled club.
- Accepted records are added as `source=manual` with screenshot provenance and scorer rows. This makes the same verified match visible in the standings and selected-round fixtures, while its existing scorer snapshot remains screenshot-based for both teams.
- Merge is strictly additive: if the user's local database already contains the same fixture in either orientation, that record is preserved unchanged. No existing localStorage match, score, player data, or discipline data is overwritten or deleted.
- Current checked ledger files contain two EPL Round 1 screenshots (Manchester City–Bournemouth 1:1; Newcastle United–Liverpool 2:1) and two LaLiga Round 1 screenshots (Real Madrid–Real Sociedad 4:1; Barcelona–Athletic Club 3:0). No Serie A or Ligue 1 manual ledger file was present at this branch path; those competitions are skipped if no ledger exists.
- The Open-Matchday feed builder/client were inspected: controlled-club fixtures are excluded upstream and rejected by the client, so they cannot overwrite or bypass the screenshot/manual-only rule.
- Feature branch only. No main merge, production deployment, visual redesign, or changes to the approved three-tab UI. Browser and automated workflow validation are still pending; do not treat the fix as visually verified until a fresh isolated preview is checked.


## 2026-12-17 — Fix inline JavaScript syntax gate

- Inspected the latest feature-branch Actions failure: all 45 scorer regression tests passed, but Node syntax validation stopped on a literal backslash-n sequence immediately after the initial render/load calls in `index.html`.
- Replaced literal escaped newline sequences in the HTML source with actual line breaks. This restores valid inline JavaScript parsing and allows the cumulative snapshot build/validation job to run.
- The three domestic competition tabs (Table / Round fixtures / Top scorers) and cumulative round snapshots remain in place. Round selectors continue to reload the matching scorer snapshot.
- No changes to scorer goals, “М” calculation, screenshot provenance/replacements, standings logic, UCL, manual results, discipline, or the 2025/26 archive. Feature branch only; no main merge or deployment.
- Validation target: 45+ unit tests, inline JavaScript syntax, cumulative snapshot validation for all available rounds, and confirm the new Actions run succeeds. Browser preview still requires user-side visual confirmation.
