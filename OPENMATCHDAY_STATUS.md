
## 2026-12-17 — UCL fixture-count audit and scorer-rule documentation reconciliation

- Static audit of `index.html` on `fix/cumulative-scorers-rounds-2026-27` confirms 5 UCL rounds, exactly 13 fixtures in each round, and 13 unique home/away pairs per round. The earlier suspected 13-vs-12 fixture discrepancy could not be reproduced. No fixture/result data was edited.
- Existing `tools/ucl-round-standings-regression.js` expects 13 fixtures per round and covers incomplete-round protection, cumulative standings, and synchronized selected-round rendering. No fresh Actions run or browser validation is claimed by this static audit.
- The older journal note describing the controlled-club selected-round appearance shortcut is superseded by the newer evidence-based implementation recorded above: exact appearances require validated match-minute evidence; otherwise the UI can show only the number of distinct verified scoring fixtures as a lower bound.
- No code, snapshots, manual evidence, match results, standings, penalties, UCL data, or archive data were changed. `main` and GitHub Pages remain untouched.

## 2026-12-17 — Scorer appearance evidence correction

- Removed the selected-round-number shortcut for controlled-club scorers. The `М` column now uses validated match-minute evidence for exact counts. If minutes are incomplete, it uses the number of distinct verified matches in which the player scored as a lower bound; several goals in one fixture count as one match. Goal evidence prevents a contradictory zero-appearance result.
- Added regression tests for controlled-club screenshot scorers, missing minutes, zero-minute conflicts, and distinct-match counting. Actions run #11 / ID `50035787776`: **SUCCESS**, 18/18 tests passed. Rebuilt 60 cumulative snapshots: EPL 1–15, LaLiga 1–16, Serie A 1–15, Ligue 1 1–14.
- User-round spot checks:
  - EPL R6: Haaland 1 match / 1 goal; Guimarães 2*, Henderson 1*, Hinshelwood 1*, Jackson 2*, Tavernier 2*, Evanilson 1*. Asterisk = minimum distinct scoring fixtures, because full minutes are incomplete.
  - LaLiga R7: Güler 1 / 1, Yamal 1 / 2; Boyé 2* / 4, Brugué 2* / 4.
  - Serie A R6: Moreira 1 / 2. Verified controlled-team rows are only screenshot-backed; Rabiot and Sissè are absent from this rebuilt verified snapshot.
  - Ligue 1 R9: Dembélé 1 / 2; Lepaul 7 goals in at least 4 scoring fixtures; Tengstedt 5 goals in at least 4 scoring fixtures. Exact appearances are not fully known.
- Updated `index.html`: lower-bound counts receive `*` and a tooltip/footnote; scorer JSON request cache key changed to `v=20261217-02`.
- Existing manual evidence, goals and match scores were not altered. Manual match records do not currently contain full appearance rosters; do not substitute real-world lineups for the user's gameplay lineups. Exact appearances for players who did not score in screenshot-replaced fixtures require verified lineup/appearance evidence.
- Test branch only. No publication to `main`.


## 2026-12-17 — Cumulative scorer rebuild verified

- Workflow `Build cumulative domestic scorer rounds` run #7 / ID `50029333319` completed **SUCCESS**. All 17 builder regression tests passed; evidence refresh, snapshot generation, copy, validation and commit passed.
- Regenerated 60 contiguous snapshots: EPL 1–15, LaLiga 1–16, Serie A 1–15, Ligue 1 1–14. Latest cumulative match coverage is 123 / 131 / 123 / 100 respectively. Incomplete rounds remain blocked by the coverage gate.
- Diego Moreira audit across Serie A Rounds 1–5: goals remain 2 throughout (verified screenshot evidence only); appearances now read 1, 2, 3, 4, 5 as the selected round advances. Round 5 is confirmed as 2 goals / 5 matches. Unverified real-world Milan scorer rows do not enter the snapshots.
- The first workflow attempt exposed one obsolete LaLiga Round 23 derived JSON artifact on the evidence branch. That single stale output was removed; raw evidence and the match index were not touched. The retry passed.
- Club-crest audit: all 79 distinct Round 5 labels resolve to an ESPN crest key/alias or one of the two existing verified overrides. Added Coventry, Nottingham and Tottenham aliases; Manchester United and Athletic Club aliases remain.
- Test branch only. No main deployment, and no changes to user match results, manual screenshot evidence, standings, penalties, UCL data or 2025/26 archive.


## 2026-12-17 — Round 5 crest audit and snapshot validation follow-up

- Audited the four Round 5 domestic scorer JSON files: 79 distinct club labels. Added three missing aliases in `index.html`: Coventry, Nottingham and Tottenham now map to the full names used by the ESPN crest map. Manchester United and Athletic Club aliases were preserved. 77 labels map through canonical ESPN IDs/aliases; Le Mans and Venezia use their existing verified overrides.
- Index commit: `60029c2fffbfcbd146e2a4a987624a8f2c46432e`.
- Workflow run #7 passed builder tests and cumulative generation, but snapshot-file validation caught an obsolete LaLiga Round 23 artifact in the evidence branch. Removed only that stale derived JSON file; raw match evidence and the index remain untouched. The failed job is queued for retry.
- Final verification remains pending: check the rerun, then confirm Diego Moreira retains only screenshot-confirmed goals and his Round 5 appearance count follows the approved controlled-club rule.
- Test branches only; no deployment or production change.


## 2026-12-17 — Controlled-club scorer appearances correction

- Updated `tools/top_scorers_round_builder.py` so the `М` column follows the user's approved rule for controlled clubs: controlled-club scorers count through the selected round; opponent scorers against controlled clubs receive one appearance per distinct verified gameplay match, not one per goal. Neutral-club scorers still require validated match-level appearance/minute evidence.
- Added tests for a controlled-club scorer at Round 5 and an opponent hat-trick counting as one match. Goal totals remain sourced only from validated snapshots or user-verified screenshots; exact controlled-team IDs continue to block unverified Flashscore contributions.
- Audited Serie A Round 1–5 snapshots: Diego Moreira's release-branch goal total is 2 from verified screenshot evidence and is not to be increased with real-world Milan data. The appearance correction should make the Round 5 `М` value 5 once the cumulative rebuild completes.
- Builder commit: `affae131d629bcad9d065b6a4e98ea7099e6ed66`; test commit: `d17d8cb13823bbf4ce5122c93978a7b252715d5f`.
- Actions run #7 / ID `50029333319` for `Build cumulative domestic scorer rounds` is pending. Verify regenerated snapshots and CI before asking the user to review the preview.
- Existing crest alias resolver retained; browser check still required for Manchester United, Athletic Club and other previously reported fallback badges.
- Test branch only. `main`, match results, manual evidence, standings, penalties, UCL data and the 2025/26 archive remain unchanged.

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


## 2026-12-15 — Prepare isolated same-origin Scorer V2 preview

- Created test branch `test/scorer-v2-same-origin-preview` from the current `main` head. Copied the previously CI-validated read-only V2 helper, preview adapter, and standalone preview page; added a PR/push safety workflow and static smoke test.
- The intended page path after release is `/pesleague/scorers-v2-preview.html`, under the same GitHub Pages origin as the live site. This is necessary because browser localStorage is origin-scoped; a preview on a separate hostname cannot read the live site's `pesleague_2026_2027_v1` database.
- The preview is not linked from `index.html`, does not import or change the live scorer renderer, and contains no localStorage write/delete/clear or migration call. It reads only the existing season database key and renders in a separate page.
- This branch is prepared for PR review only. A same-origin browser check cannot happen until this static file is included in the deployed Pages site. No deployment or merge has been performed; no production `index.html`, match data, results, standings, Open-Matchday, discipline, UCL records, or 2025/2026 archive was changed.
- Next: run the new safety workflow, review the narrow PR, then after approval merge the static preview-only files. Open the preview page in the same browser profile as PESLEAGUE HUB and verify actual localStorage rendering. Remove the temporary page in a later reviewed change once validation is complete.


## 2026-12-15 — Flashscore reference panel in isolated Scorer V2 preview

- Extended only the standalone scorers-v2-preview.html page with a separate Flashscore reference panel, loading the existing data/top-scorers-2026-27.json feed.
- The panel shows the selected competition's player and goal totals, sorted by goals, and displays the feed timestamp/source. It is explicitly labelled as a season-wide reference snapshot, independent of the selected round and separate from verified Scorer V2 rows.
- Flashscore rows are not merged into V2 totals, do not validate manual screenshot records, and are not written to localStorage. The live index.html, live scorer tables, match results, standings, penalties, Open-Matchday feed/importer, and 2025/2026 archive remain untouched.
- Extended the preview smoke test to assert the separate reference panel and feed path while retaining read-only localStorage assertions.
- Work is isolated to test/scorer-v2-flashscore-reference; no merge or deployment has been performed. Next: run CI, inspect the PR diff, then request browser review of the separate Flashscore panel.


## 2026-12-15 — Scorer V2 Flashscore data quality and table fields

- Started isolated branch `test/scorer-v2-complete-flashscore-stats` from current `main` after the user clarified the required columns: rank, club crest, player, appearances, goals. Goals-per-match is explicitly excluded.
- Audited the prior Flashscore JSON and found it unsuitable for display: every row had exactly 3 goals and omitted team, crest and appearances. The prior preview's successful page load was not a valid data-quality verification.
- Reworked the feed builder so the competition scorer chart is used only to discover participating club IDs; player appearances and goals are read from each club's exact competition-specific squad table. Club names and crests are included in each normalized row. The builder rejects the all-competitions total table to avoid mixing competitions.
- Added fail-closed validation for season, team coverage, club/logo, player name, integer appearances/goals, positive scorer rows and identical goal totals. The JSON is atomically replaced only after all five competitions validate; a failed run preserves the prior file.
- Updated the isolated preview to show the requested five columns with club crests and to refuse displaying the old unvalidated JSON as accurate statistics. Confirmed V2 and legacy-review blocks remain separate.
- Added unit tests for exact competition-table selection and rejection of missing crests, missing appearances and uniform goal totals. Updated both scorer workflows to run the tests.
- No changes to production `index.html`, live scorer renderer, match results, standings, discipline/penalties, Open-Matchday data/importer, or 2025/2026 archive. No deployment or merge performed. Next: CI and inspect the PR; live feed refresh must pass the new validation before its data can be considered publishable.

- Live scraper integration was attempted on 2026-12-15 in GitHub Actions. The scorer chart supplied club IDs, but at least one club (Bologna) exposed only a `Total` squad table and no exact `Serie A` table. The refresh correctly stopped rather than using cross-competition totals; the old malformed JSON was not overwritten. Unit/regression checks passed, but end-to-end feed generation remains blocked until an exact competition-scoped appearances source is available for all clubs.

- Follow-up implementation on 2026-12-15: stopped requiring a separate per-competition squad filter. The squad Total table is now used strictly to discover roster player IDs/URLs; its combined goals/appearances are never displayed. For each candidate, the scraper reads the player career page and accepts only a row matching all three keys: season 2026/2027, exact competition name, and exact club ID. This also covers competitions where Flashscore exposes only a Total squad table (e.g. Bologna) while the player's career page carries the league row. Regression tests now cover exact season/competition/club matching and rejection of other competitions/clubs.


## 2026-12-15 — Production publication of Nikitin's UCL calendar

- Published the five-round, 65-match Champions League schedule supplied by Nikitin to the production `main` branch in `index.html`.
- The schedule uses the site's canonical team names and existing UCL rendering/standings logic. Structural checks: 5 rounds; 13 fixtures and all 26 unique clubs in each round; no repeated opponent pairings across the five rounds.
- No scores or results were entered or changed. Existing UCL result storage, national-league data, scorer data, discipline records, Open-Matchday feeds and the 2025/2026 archive were left untouched.
- Production commit: `3c05eafae6f9bb0a5123a168ea128e5b77a13ee2`. GitHub Pages publication follows the repository's normal deployment workflow; live page visibility must be confirmed after deployment completes.


## 2026-12-16 — Isolated Round 1 top-scorers integration branch

- Prepared `deploy/scorers-round1-2026-27` from the current `main` rather than merging the divergent development branch.
- Scope is limited to the domestic scorer UI/loader in `index.html` plus Round 1 cumulative snapshots for EPL, LaLiga, Serie A and Ligue 1.
- Existing Open-Matchday match records, manual results, standings, discipline data and the 2025/2026 archive are explicitly out of scope and untouched.
- UCL scorers remain excluded pending fixture coverage reconciliation. Later domestic rounds remain unavailable until validated snapshots are built.
- Regression/build checks and live GitHub Pages verification are pending; no production merge or deployment has occurred.


## 2026-12-16 — Scorer UI and screenshot result integrity fix branch

- Isolated work in `fix/scorers-navigation-logos-results-2026-27` from current `main`.
- Scorer tables are being moved behind a dedicated “Бомбардиры” toggle next to the round selector; table/calendar content remains the default view.
- Club aliases are being normalized to canonical team names before crest lookup.
- Audit of all eight screenshot replacements found that the scorer builder replaced scorer rows but left Flashscore scores in match metadata. Verified screenshot scores differ from Flashscore for all eight records. Barcelona–Athletic screenshot is 3:0 (Yamal 2, Rodri 1), while the raw Flashscore match record is 2:0.
- Added a separate guarded feed for eight screenshot-verified manual results. It validates exact scheduled fixtures and owner-team scope, inserts only missing matches, protects existing manual records and all other sources, and reports score conflicts without overwriting.
- Both project docs are updated on this branch. No main merge or production deployment yet; tests and live verification remain pending.


## 2026-12-16 — Validation update for scorer UI and match reconciliation

- Integration branch checks: inline application JavaScript syntax passed; both external client scripts passed syntax parsing.
- Verified all eight screenshot-backed fixtures against the canonical first-round fixture calendar; all eight exact/unordered fixture checks passed, including the documented PSG/Rennes orientation exception.
- Simulated the screenshot-results importer against an empty season store: it added exactly 8 results, saved once and refreshed the UI. A second run added 0 duplicates and protected all 8 existing manual records.
- Verified club-name alias resolution for every club appearing in the four Round 1 scorer tables: no unresolved crest mappings remain.
- Verified the four scorer snapshots retain their validated totals (EPL 27 goals/26 scorers; LaLiga 29/27; Serie A 25/21; Ligue 1 27/22) while screenshot match scores now match the user's evidence.
- Updated the scorer snapshot builder and screenshot ledgers on the scorer feature branch. GitHub Actions run #17 completed successfully: regression tests, inline JavaScript syntax, snapshot build/validation and commit steps all passed.
- Still pending: review/merge of the isolated fix branch, GitHub Pages publication, and live browser confirmation on the user's device. Existing manual records with conflicting scores are deliberately not overwritten; the importer reports such conflicts.


## 2026-12-16 — Round-standings regression harness aligned with delegated selector handling

- The first production push after scorer fixes published successfully, but the Open-Matchday feed workflow stopped at the round-standings regression harness. The harness expected a per-select change handler even though the site intentionally uses a delegated document-level change listener.
- Updated the focused test to apply the selected round state and exercise the existing standings/calendar render functions, instead of expecting a DOM listener that the production code does not register on the select node.
- No production application logic or match data changed in this test-only correction.


## 2026-12-16 — UCL standings regression harness aligned with delegated selector handling

- The next Open-Matchday workflow run passed the domestic round regression after the previous harness correction, then exposed the same stale per-select-handler assumption in the UCL round regression.
- Updated the UCL focused test to set the selected-round state and rerender through the production `renderUCL` function, matching the site's delegated document-level change handling.
- Test-only change; no UCL fixtures, results, scorer data or production UI logic changed.


## 2026-12-16 — UCL regression harness lexical-state correction

- The UCL regression harness was updated for delegated selector behavior, but its selected-round variable is a top-level lexical `let` inside the VM context, not a property on the context object. The first rerun therefore did not update the value used by `renderUCL`.
- Corrected the test to set `selectedUCLRound` from inside the VM context before rendering. Test-only correction; no application or UCL data changed.


## 2026-12-16 — Scorer navigation and screenshot results fix published

- Merged PR #13 (`cf73c1b`) with the dedicated scorer panel, club alias-to-crest mapping, screenshot-backed manual-results importer, corrected screenshot scores in all four Round 1 scorer snapshots, and refresh-after-import behavior.
- The importer adds the eight exact screenshot-confirmed Round 1 fixtures as manual records. It is idempotent and protects existing manual records and all other data sources; conflicting manual scores are reported and not overwritten.
- Merged PRs #14–#16 to align the existing domestic and UCL regression harnesses with the application's delegated round-selector handling. These are test-only changes.
- Open-Matchday workflow run #49769555000 completed successfully, including browser import safety, domestic round standings, UCL round standings and feed build/commit. Latest generated feed contains 470 validated matches.
- GitHub Pages build and deployment run #49769583155 completed successfully for the main branch head after the feed update.
- Programmatic checks: all eight screenshot fixtures match the canonical Round 1 schedule; the screenshot importer adds eight once and adds zero on a repeat run; every club in the four scorer tables resolves to an existing crest; inline and client JavaScript syntax checks pass.
- External page inspection from the assistant environment is unavailable, so final visual confirmation on the user's phone remains pending. No 2025/2026 archive, UCL scorer feed, discipline or unrelated manual records were changed.


## 2026-12-16 — Cumulative scorer snapshot pipeline repair

- Confirmed why selecting rounds beyond Round 1 showed no scorer statistics: the live loader requests `round-N.json`, but only `round-1.json` existed in production for each domestic competition.
- Added a cumulative builder based on validated per-match Flashscore snapshots plus the verified screenshot ledgers. For a screenshot-replaced fixture, screenshot scorer rows replace the complete Flashscore contribution for both teams; neutral matches remain Flashscore-sourced. No additive merge or double counting is allowed.
- Added regression tests for cumulative round coverage and the existing screenshot replacement/appearance rules. Added a coverage gate that stops at the first incomplete round instead of publishing partial statistics as complete.
- Added a release-branch workflow to build snapshots from the verified feature-branch evidence and copy only generated round JSON files into the release branch. Manual and daily rebuild triggers are configured; source evidence, Open-Matchday results, standings, penalties and 2025/26 archive are not modified by this workflow.
- Current change is isolated to `fix/cumulative-scorers-rounds-2026-27`; workflow run, generated snapshot coverage and PR review remain pending.


## 2026-12-16 — Owner-controlled fixture protection and cumulative round build verified

- Fixture audit confirmed the exact owner-controlled club IDs for all four domestic competitions. Flashscore scorer rows are now excluded for both teams in any fixture involving an owner-controlled club until a user screenshot verifies that gameplay match. A verified screenshot replaces the full Flashscore contribution for both teams, with no double counting.
- Regression coverage now explicitly checks that an unverified owner-controlled fixture contributes zero players/goals from either side, and that screenshot verification restores both sides. Focused test suite: **15/15 passed**.
- Generated and validated 55 cumulative round snapshots: EPL 1–15, LaLiga 1–16, Serie A 1–15, Ligue 1 1–9. Round 2 contains 18 eligible matches for EPL/LaLiga/Serie A and 16 for Ligue 1; the owner-controlled matches are deliberately withheld pending screenshots. Existing Round 1 screenshot totals and provenance remain intact.
- Ligue 1 Round 10 has 8/9 validated match-stat fixtures. Cumulative generation therefore stops at Round 9 for Ligue 1; no partial Round 10+ tables are presented as complete.
- Added a daily/manual GitHub Actions refresh: fetch the next bounded Flashscore match-stat batch into the isolated evidence branch, rebuild cumulative snapshots, copy only the validated JSON outputs to the release branch. Run #49772577519 completed SUCCESS. No Open-Matchday results, standings, penalties, UCL records, or 2025/26 archive were changed.
- Work is on `fix/cumulative-scorers-rounds-2026-27`; production main and the published Pages site remain unchanged until PR review/merge.


## 2026-12-16 — Scorer crest alias repair and Round 2 audit

- Audited the user's Round 2 EPL screenshot and the four Round 2 domestic scorer JSON snapshots.
- Root cause for missing crests: snapshot club labels `Manchester Utd`, `Newcastle`, `Ath Bilbao` and `Malaga` were not normalized to canonical crest-map names. Added four aliases in the shared resolver (`Manchester United`, `Newcastle United`, `Athletic Club`, `Málaga`). This restores use of the existing club crest URLs wherever the shared logo renderer is used.
- Round 2 appearance audit found records with `matches_played: null` in each domestic competition (EPL 4, LaLiga 1, Serie A 4, Ligue 1 6). The snapshot builder intentionally marks matches played unknown unless appearance records are complete; `—` is safer than fabricating a count. A separate data-coverage task is required to validate those players' appearances.
- No match results, scorer goal totals, manual screenshot records, standings, penalties, UCL data or 2025/26 archive were modified.
- Code and both project logs are updated on `fix/cumulative-scorers-rounds-2026-27`. Main branch and live site are unchanged pending PR review, checks and deployment.

- Extended the logo audit to every distinct club label in all four Round 2 domestic snapshots: **65/65 labels** resolve through the shared canonical-name alias map to an existing ESPN crest ID or through an explicit verified override (`Le Mans`).
- Checked the scorer-table adapter: `matches_played` is correctly passed to the `М` column. The remaining dashes are source-data unknowns (`null`), not a rendering mismatch. No replacement values were guessed; validated appearance-level evidence is needed for exact match counts.


## 2026-12-16 — Round 2 appearance recovery source audit

- Confirmed the Round 2 `М` dashes originate in the source coverage, not the HTML renderer: `loadTopScorers()` maps integer `matches_played` to the column and intentionally displays `—` for unknown values.
- Builder logic is match-scoped: it sums a player's positive minutes across relevant validated fixtures and sets the result to unknown if any relevant match lacks a complete appearance list or that player's minutes.
- Reviewed the separate Scorer V2 scraper. Its career endpoint yields season-to-date totals by exact season/competition/club, not per-match participation. These values cannot safely populate a selected-round cumulative table (Round 1/2/3 etc.) and must not be substituted.
- Do not infer an appearance from a goal, roster membership or club fixture. The 15 unknowns remain unknown until match-level appearance evidence is retrieved and validated. Screenshot-controlled fixtures also need explicit appearance confirmation for both teams, beyond the current scorer-only manual rows.
- Required next implementation: ingest per-fixture player appearance/minute rows keyed to exact match/player IDs, extend manual screenshot evidence to cover both teams' appearances, then rebuild and test every selected-round snapshot. No production deployment or unrelated competition/archive data changes.


## 2026-12-17 — Domestic league view controls

- Added a dedicated **Игры тура** button beside the round selector and **Бомбардиры** button on each of the four domestic-league pages. The selected round remains shared by standings, fixtures, and scorer snapshots.
- **Игры тура** displays only the fixtures/results for the selected round; **Бомбардиры** displays the selected-round cumulative scorer snapshot; each mode can return to the standings via **К таблице**. Added **Главная** to return to the home screen.
- The controls are UI-only. No match data, manual screenshots, scorer JSON snapshots, standings calculations, penalties, UCL records, or storage keys were altered.
- Commit: `7c03a217999680a37002ff7a435766e055d0bdc3`. Work remains on `fix/cumulative-scorers-rounds-2026-27`; `main` and production site were not changed.
- Pending: verify buttons and layout in the browser, including narrow/mobile widths, before considering release.

- Follow-up fix `f224f2dcfc98c9e29c90177501936f1f41dd6eec`: corrected the view-mode CSS so the toolbar buttons remain available while fixtures or scorers are displayed. Browser/mobile verification remains pending.

- Added **Главная** to the Champions League page header as well (commit `5b6df4307a82da68f0ff02f2917ce888e400d1e2`). UCL match and standings data were not modified.


## 2026-12-17 — Ligue 1 scorer display regression investigation

- Checked the committed Ligue 1 cumulative snapshots for rounds 1–14. Ousmane Dembélé is recorded as 2 goals/1 appearance and Lois Openda as 3 goals/1 appearance in every snapshot. The incorrect 9-match values reported in the browser therefore do not match the current JSON source files.
- Bumped the scorer snapshot fetch cache-buster to `20261217-03` and added a guard requiring `competition` and `selected_round.round_number` in the fetched JSON to match the request. This should prevent stale cached content from being reused unnoticed.
- Commit: `dc27a618b28214402bf78e7197e2ddda0ccbc5b2`. No statistics or match data changed; production `main` remains untouched.
- Pending: browser check of Ligue 1 at round 1 and another round using the refreshed preview URL.


## 2026-12-17 — Follow-up diagnosis of scorer dashes, navigation and club crests

- Rechecked the active candidate branch `fix/cumulative-scorers-rounds-2026-27` (branch head observed as `080bb601af4c25c3e0397afdddfeeb345260f6c6`). This version contains the four domestic-league toolbar controls: round selector, **Игры тура**, **Бомбардиры**, and **Главная**. The previously inspected `fix/scorers-navigation-logos-results-2026-27` / `fix/round-standings-regression-harness` file version does not contain those controls and is not the correct preview candidate for the user's expected interface.
- Inspected the selected Round 14 cumulative scorer snapshots on this branch. EPL: 159 scorers, 71 complete appearance totals, 88 lower-bound totals marked incomplete, 0 null totals. LaLiga: 159 scorers, 62 complete, 97 incomplete lower-bound totals, 0 null totals. Serie A: 163 scorers, 75 complete, 88 incomplete lower-bound totals, 0 null totals. Ligue 1: 135 scorers, 119 complete and 16 null totals (all 16 nulls belong to Rennes or Toulouse players).
- The current UI intentionally displays an integer with an asterisk when the snapshot contains a proven minimum based on scoring fixtures, and displays an em dash only for a null total. Therefore, if the user's EPL/LaLiga/Serie A browser view shows em dashes for Round 14, it does not match these exact JSON files; likely causes still to verify are a different preview branch, stale browser/CDN assets, or a failed snapshot request. No such cause is asserted until the exact preview URL/browser response is checked.
- Confirmed the shared crest resolver has explicit aliases for the reported snapshot labels: `Newcastle`, `Manchester Utd`, `Tottenham`, `Coventry`, `Nottingham`, `Malaga`, and `Ath Bilbao`; canonical crest IDs exist for the corresponding club keys in `ESPN_IDS`. Actual remote image delivery/browser loading has not yet been verified, so the reported missing crests remain an open visual check.
- No HTML, scorer JSON, match results, localStorage data, penalties, UCL data, or 2025/26 archive changed in this diagnostic pass. Production `main` and GitHub Pages remain untouched. Next: verify the exact preview URL and inspect browser network/rendering for the selected round; recover per-fixture appearance evidence for the 16 Ligue 1 nulls and incomplete appearance totals before replacing any unknown values.


## 2026-12-17 — Live GitHub Pages URL traced to main branch

- User supplied the exact public URL: `https://vitalijzargana-pixel.github.io/pesleague/`. Direct page retrieval was unavailable in the web reader, so the deployed source was checked against the repository's GitHub Pages/default branch content.
- GitHub reports `main` head commit `e951bd8e91b62724dbbde335acb82b226aefa19c` (2026-12-17 13:08:42 UTC). The `main:index.html` blob is `11e5061c7a8cd26886c97d79fc84cdddfea43231` (133,088 characters). It contains the scorer toggle only; it does **not** contain `data-matches-toggle` or `data-home-button`. This matches the user's report that the live site lacks **Игры тура** and **Главная**.
- The candidate working branch `fix/cumulative-scorers-rounds-2026-27` has the newer league toolbar implementation with round selector, **Игры тура**, **Бомбардиры**, and **Главная**. Therefore the immediate navigation regression is explained: the public GitHub Pages URL serves `main`, while the navigation repair remains isolated on the working branch and has not been merged/deployed.
- No merge or deployment was performed. User's live site and all production data remain unchanged. Remaining tasks before proposing release: resolve scorer appearance coverage and verify crest delivery/browser rendering against the live build; run regression checks; then request explicit approval before merging/publishing.
