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


## 2026-12-14 — Separate scorer-source experiment (test only)

- Open-Matchday remains the sole automatic source for domestic match results; this experiment does not replace or modify that feed.
- Test branch: `test/flashscore-top-scorers-2026-27`.
- Added manual workflow `.github/workflows/flashscore-top-scorers-diagnostic.yml` and read-only script `tools/flashscore_top_scorers_diagnostic.py`.
- Candidate: self-hosted open-source Flashscore scraper, with no login/API key/paid hosted service. Probe targets: Premier League, LaLiga, Serie A, Ligue 1, UEFA Champions League.
- Report artifact is diagnostic only. Do not integrate or display scorer data until all five competitions return correct 2026/2027 season data and English player names. Main branch, Open-Matchday feed, manual results, penalties, UCL records, and 2025/2026 archive remain untouched.


## 2026-12-14 — Scorer diagnostic validation tightened

- First GitHub Actions run completed successfully and returned HTTP 200 plus a `top_scorers` payload shape for all five competitions.
- That first run did not prove the requested season or English player-name output; the initial report truncated actual sample rows. No production-readiness claim is made from HTTP status alone.
- Updated the diagnostic to record the returned season, competition name, row count, and up to five player/team/goal samples for each tournament. It now separately checks that the season metadata contains 2026 and 2027 and that sample player names are English ASCII strings.
- The workflow now fails if any competition fails, or if season/name-language checks are not met. Still diagnostic-only; no scorer UI or production data changes.


- Second diagnostic confirmed the 2026/2027 season label and populated scorer rows in all five competitions (HTTP 200; sample scorer data present). The first strict language check initially returned false because Flashscore nests player names under `player.name`; corrected the parser to read that documented response shape. A further run is required before calling the English-name check passed.


## 2026-12-14 — Flashscore match-level source probe (test only)

- Added an isolated read-only diagnostic for senior Liverpool and Real Madrid match records on the 2026/2027 season.
- Probe endpoints: team search/results, match details, lineups, and match summary incidents. The JSON artifact captures player lists by lineup group, goal events/player IDs, substitution events, and score/event consistency checks.
- This is separate from Open-Matchday. No domestic results feed, manual-result protection, penalties, UCL records, or archived 2025/2026 data was edited. Main remains unchanged.
- No scorer statistics are imported or displayed by this diagnostic. Source data remains untrusted until the sample match records and appearance/event completeness are verified.


## 2026-12-14 — Match-level Flashscore diagnostic outcome

- Diagnostic run `49373335886` completed; report artifact confirms lineups (11 starters each side), substitution events, and scorer player IDs on all four sampled Liverpool/Real Madrid matches.
- Three of four samples matched final-score goal totals. Real Madrid–Osasuna (5–0) yielded only four parsed `Goal` incidents, so the strict validation failed. This is unresolved and may be missing source data or an event classification/parser issue.
- Tournament-level top-scorer workflow `49373335284` passed separately; it does not prove match-level completeness.
- Flashscore remains exploratory only; do not import production scorer data until the 5–0 discrepancy and neutral-team samples are verified.
- No Open-Matchday feed, manual-result protection, penalties, UCL records, 2025/2026 archive, or production `main` data was changed.


## Flashscore diagnostics expanded — raw incidents and neutral sample (2026-12-14)

- Updated the read-only diagnostic to save every raw incident from match summaries, including unfiltered event payloads and a distinct list of incident types.
- Added broader goal-type discovery and separate substitution-in/substitution-out lists to identify scoring event types and confirm whether both player directions are exposed.
- Added Arsenal as a neutral/independent team sample in addition to Liverpool and Real Madrid.
- Diagnostic script commit: `520cb3535b69c163a83705491647eb1432a29606`. A push-triggered workflow run is expected; artifact review is still pending.
- No match results, Open-Matchday data, manual entries, penalties, UCL records, archive or production files were modified. No production integration or merge was performed.
- Next: review raw incident payloads and substitution coverage from the new artifact; keep Flashscore blocked from production until score reconciliation is reliable.


## Expanded Flashscore diagnostic findings — penalty and substitution coverage (2026-12-14)

- Workflow run #7 completed at the expected fail-closed completeness check; artifact upload succeeded (ID `16800597684`). No production workflow or site failure occurred.
- The raw incident payload exposed `Penalty Awarded` records alongside missing goal-event counts:
  - Real Madrid–Osasuna 5:0: 4 Goal events; a 23' penalty incident naming Mbappé carries a 1:0 score snapshot.
  - Arsenal–Bournemouth 4:1: 3 Goal events; penalty incidents at 9' (Havertz, 1:0 snapshot) and 52' (Ødegaard, 2:1 snapshot).
- Penalty-awarded records are not themselves proof of successful conversion. They are candidate explanations for missing goal events, not accepted scorer records. Outcome verification remains required.
- Liverpool–Leeds 0:0, Chelsea–Liverpool 3:0 and Athletic Bilbao–Real Madrid 1:1 reconciled. Arsenal neutral-team sample was collected but also showed incomplete goal incidents.
- All six samples had lineups and 11 starters per side. Only `Substitution - Out` incidents appeared; no incoming-player events were found. The summary endpoint cannot currently prove substitute appearances.
- Result: Flashscore still fails completeness/appearance requirements and is not approved for automatic scorer-table ingestion. Continue only with read-only endpoint investigation or verified manual match screenshots.
- No production `main`, Open-Matchday, match results, penalties, Champions League records or archive data were changed.


## 2026-12-14 — Per-match player-statistics and commentary diagnostic

- Extended the read-only Flashscore match diagnostic to query `/matches/player-statistics` for each of the six controlled/neutral sample matches. The report captures player IDs, per-player `GOALS` and `GOALS_OWN`, team attribution, minute-stat availability and candidate appearance counts.
- Added score reconciliation using credited team goals = own-team `GOALS` + opponent `GOALS_OWN`. This keeps own goals out of individual scorer totals while reconciling the match score correctly.
- For samples where incident-goal count or player-stat score reconciliation fails, the diagnostic now also captures penalty-related commentary from `/matches/commentary`; a `Penalty Awarded` incident is still not treated as a converted penalty without corroboration.
- Updated script committed as `820d0530ab5f37341315c4ffeb1ba3e9a1ca2b12` on `test/flashscore-top-scorers-2026-27`. The push-triggered GitHub Actions run must be reviewed before interpreting results.
- This remains diagnostic-only. It does not approve automatic Flashscore import, alter the production scorer feed, change `index.html`, match results, standings, discipline, Open-Matchday data/protection, UCL records, or the 2025/2026 archive. Production `main` remains untouched.
- Next: inspect the new artifact and compare player-statistics score reconciliation and minute-field coverage across all six samples. Keep manual screenshots authoritative for matches involving controlled clubs.


## 2026-12-14 — Player-statistics validation results (Flashscore diagnostic run #11)

- GitHub Actions match-level diagnostic run `49394303994` uploaded artifact `16810661665`. The job is marked failed because the original summary-event completeness gate remains intentionally fail-closed; this is not a production-site failure.
- The separate `/matches/player-statistics` response was available for all six samples (40–46 player rows per match). Per-player `GOALS` plus opponent `GOALS_OWN` reconciled the final score in **6/6** matches, including Real Madrid–Osasuna 5:0 and Arsenal–Bournemouth 4:1 where summary goal incidents were incomplete.
- Commentary confirmed the missing Real Madrid penalty goal by Mbappé and the early Arsenal penalty goal by Havertz. Do not infer conversion from `Penalty Awarded` alone; the commentary outcome is the corroborating evidence.
- A minutes-like stat field was present for every player row in all six samples. Candidate appearances (starter or minutes > 0) yielded 11 starters plus the same number of substitutes as the corresponding `Substitution - Out` incidents for each side in all six matches. This is a promising cross-check, not yet a season-wide approval.
- The six samples contained no own-goal example, so `GOALS_OWN` crediting still requires a dedicated own-goal match validation. More neutral-team samples across all five competitions, including UCL, are also required.
- Decision: Flashscore player statistics are a stronger candidate baseline for neutral-team matches than summary goal incidents. Matches involving Nikitin's or Zargana's controlled clubs remain screenshot-authoritative for BOTH teams; Flashscore must not override those records.
- Follow-up diagnostic commit `b715486d44a6cc4188bedd5700475c6c9e449ec7` adds score-bearing/key commentary moments and an explicit appearance/substitution comparison. Its Actions run is still pending review. No production feed, site UI, match results, standings, discipline, Open-Matchday, UCL records, or 2025/2026 archive was changed.


## 2026-12-14 — Follow-up commentary and appearance cross-check (run #14)

- Follow-up Actions run `49394509608` uploaded artifact `16810181656`. The job remains **FAILURE by design** because the original summary-event count gate is still false; artifact upload succeeded and the new player-statistics checks passed.
- Player-statistics availability, score reconciliation, minutes-field presence, and appearance/substitution-count comparison all passed for **6/6** samples. For each team, candidate appearances equalled 11 starters plus the number of `Substitution - Out` incidents, independently matching the match's substitution count.
- Full key-moment commentary confirms the two omitted summary goals: Mbappé's converted penalty for Real Madrid at 23' and Ødegaard's goal for Arsenal at 52'. The Arsenal–Bournemouth score of 4:1 is therefore reconciled by the player-statistics endpoint even though the summary incident parser surfaced only three goals.
- Conclusion remains limited to these six samples. The diagnostic does not establish season-wide completeness, does not test an own-goal case, and does not cover neutral samples in Serie A, Ligue 1 or UCL yet. Expand those samples and deliberately validate `GOALS_OWN` before approving neutral-match automation.
- Controlled-club matches remain screenshot-authoritative for BOTH teams. No production scorer data/UI, match results, standings, discipline, Open-Matchday data, UCL records or 2025/2026 archive was modified.


## 2026-12-14 — Expanded neutral-team validation across five competitions

- Extended the read-only match diagnostic to sample up to two finished 2026/2027 matches per selected team, bounded at seven teams / fourteen match records: Liverpool (Premier League), Real Madrid and Osasuna (La Liga), Arsenal (Premier League), Napoli (Serie A), Marseille (Ligue 1), and Bayern Munich (Champions League). The selection requires the expected competition rather than silently substituting another tournament.
- Added explicit reporting of per-player `GOALS_OWN` rows and checks for coverage of all five target competitions, a UCL match, and at least one actual own-goal case. A missing own-goal sample remains a validation gap, not a zero-goal conclusion.
- Code committed to `test/flashscore-top-scorers-2026-27` as `7233d5c6a9487be5ab22cd9603267707484ffbd3`. Push-triggered Actions run and artifact are pending inspection; no results are claimed yet.
- The workflow remains read-only. Controlled-team match contributions must still be replaced by complete screenshot records for both teams. No site UI, production scorer feed, league results, standings, discipline, Open-Matchday records, custom UCL fixtures/results, or 2025/2026 archive changed; `main` is untouched.
- Next: inspect the run artifact for the actual competition mix and own-goal evidence; if a required team/competition is unavailable or no own-goal sample appears, document that limitation and use a deliberately selected historical own-goal fixture rather than relaxing reconciliation.


## 2026-12-14 — Expanded diagnostic run #19: own-goal row initialization fix

- The expanded 14-match diagnostic reached all five competitions and produced match-level output for Liverpool, Real Madrid, Arsenal, Osasuna, Napoli, Marseille and Bayern Munich. It then stopped on an implementation error: the new `own_goal_rows` collection had been initialized for home players but not away players. No diagnostic artifact was written, so no final aggregate conclusion is drawn from this run.
- The console output already showed multiple matches where player-statistics score reconciliation depended on the own-goal component (for example, 2:2 / 1:1 and 3:1 / 1:1 cases). This makes the dedicated own-goal validation especially important; the exact scorer attribution will be checked from the corrected report.
- Fixed the missing away-side initializer in commit `52018815d3cf025ab43ff4b49ab464dd6b1d1633`. A new Actions run is pending. The diagnostic remains read-only and capped at two matches per target team. No production/site/league/discipline/Open-Matchday/UCL-calendar/archive data changed.


## 2026-12-14 — Five-competition sample results and deduplication

- Corrected diagnostic run `49396057923` uploaded artifact `16811845881`: **14 selected match records** across all five competitions, including UCL, with all new checks passing. One fixture (Real Madrid–Osasuna) was selected from both clubs' result lists, so the sample represented 13 unique fixtures.
- Player statistics reconciled the final score in **14/14 selected records**. Minutes were present for all returned player rows in all 14 records, and the appearance candidate count matched 11 starters plus substitution-out events in **14/14**.
- A real own-goal case was captured: Aleksandar Pavlovic (Bayern Munich) recorded `GOALS_OWN=1` in Lille–Bayern (2:1). The credited score reconciled correctly: Lille's total included Bayern's own goal, while Pavlovic's own goal is not counted as a personal scorer goal.
- The legacy summary-event goal list matched the final score in only **9/14** selected records; five records were incomplete. This confirms that summary incidents must not be the primary scorer source.
- The overall diagnostic job remains **FAILURE by design** because the old event-completeness gate is retained as a fail-closed check. The new player-statistics sample checks passed, but this is still a bounded sample, not full-season proof.
- Follow-up commit `d7fa7ec087ac6bb062bc2df802e66b883110176b` deduplicates fixtures selected from both teams' result pages and adds a separate `player_statistics_candidate_ready` indicator. Its fresh Actions run is pending; no final result is claimed yet.
- Still preserve the rule that any match involving a controlled club must be replaced as a whole by the user's verified screenshot scorer list for both sides. No production/site data, match results, standings, discipline, Open-Matchday, custom UCL calendar/results or 2025/2026 archive changed.


## 2026-12-14 — Deduplicated five-competition validation confirmed (run #25)

- Corrected diagnostic Actions run `49396288117` uploaded artifact `16812185889`. The deduplicated report contains **13 unique finished matches** selected from seven team searches across the Premier League, LaLiga, Serie A, Ligue 1 and Champions League League Phase.
- `player_statistics_candidate_ready = true`: all five competitions and UCL represented; a real own-goal case found; player statistics available and final score reconciled in **13/13**; minutes present for every player row in **13/13**; appearance candidates matched 11 starters plus substitution-out counts in **13/13**.
- Own-goal validation: in Lille–Bayern (2:1), Flashscore lists Aleksandar Pavlovic (Bayern) with `GOALS_OWN=1`. The builder's score-credit rule reconciles this as Lille's goal, while Pavlovic receives no personal goal. This is the first directly observed own-goal fixture in this diagnostic.
- Summary incident goals matched the final score in only **8/13** unique matches. The diagnostic workflow therefore still ends **FAILURE** on the deliberately retained old event-completeness gate; this does not contradict the successful player-statistics candidate checks. The report's `production_ready` remains false.
- The separate top-scorers endpoint check, run `49396288142`, completed successfully for all five competitions and confirmed season `2026/2027` plus English names. It remains a coverage/season diagnostic only; aggregate top-scorer totals are not used as the match-level data source.
- No production ingestion or site UI integration is authorized by these diagnostics. Controlled-club fixtures remain screenshot-authoritative for both sides; UCL League Phase rounds remain distinct from the custom PESLEAGUE five-round calendar. No production results, standings, discipline, Open-Matchday, custom UCL data or 2025/2026 archive changed.
- Next: exercise the existing collector/normalizer against a small fixture set including the validated Pavlovic own-goal match and screenshot replacement cases, then continue the bounded historical backfill design. No full-season backfill or production deployment has begun.


## 2026-12-14 — Per-player rows added for controlled sample conversion

- Extended the diagnostic artifact to retain every player's stable Flashscore ID, English name, team ID/name, side, personal `GOALS`, separate `GOALS_OWN`, and candidate `appearances` (1 if starter or minutes > 0; 0 if minutes are explicitly zero; null if minutes are unknown).
- This preserves the distinction between a player's own goals and an own goal credited to the opponent, and gives the next test-only conversion step enough data to exercise the site's existing `playerStats` record contract. No UI or scorer table is populated from this artifact yet.
- Commit `a1b9fd86ae40e4fd88380425e6015f4a49afc1b9`; fresh Actions artifact pending. All existing safeguards remain: screenshot replacement for both sides of controlled-club fixtures, no fuzzy name matching, and no automatic UCL mapping to PESLEAGUE's custom calendar.


## 2026-12-14 — Match round label capture

- The 13-match artifact confirmed full player-level rows and zero unknown appearance flags, but team-results rows did not carry a round label. The diagnostic now falls back to the match-details `round` field and records both the resolved round and the raw detail label.
- This is needed before any neutral sample can be joined to PESLEAGUE's existing round-based cumulative table. The change is diagnostic-only; no round mapping, UCL mapping, match result or site record is inferred from dates.
- Commit `034d6a558dfd2ed6b54460509dcfb22a82600566`; fresh Actions verification pending.


## 2026-12-14 — Per-player payload and round metadata verified (run #33)

- Actions run `49397028453` uploaded artifact `16811446836`. The 13 unique match records each now include every player row: stable player ID, English display name, team ID/name, personal goals, separate own goals, and appearance flag. There were **zero unknown appearance flags** in this sample.
- The details endpoint supplied explicit round labels for all 13 matches: domestic labels such as `Round 15` and UCL labels such as `League phase - Round 6`. This removes the previous missing-round metadata issue; domestic numeric round parsing can now be tested without inferring from dates.
- Candidate sample checks remain green: five competitions represented, UCL represented, one verified own-goal case, score reconciliation 13/13, minutes coverage 13/13, appearance/substitution cross-check 13/13. The overall workflow remains failed only because the legacy summary-event count gate is still intentionally strict; `production_ready=false`.
- Next: produce a disposable neutral-domestic-only conversion fixture from this artifact, excluding any match containing a controlled club (including AC Milan and Lyon) and keeping UCL out until an explicit mapping to the custom PESLEAGUE calendar exists. Validate its rows against the feature branch's existing `playerStats` contract; do not populate or publish the site yet.


## 2026-12-14 — Neutral domestic sample joins to the PESLEAGUE fixture calendar

- Compared the five eligible neutral domestic fixtures from the run #33 artifact against the existing `FULL_FIXTURES` calendar on `feature/round-aware-scorers-manual-priority`. All five pairings and numeric rounds match exactly after the one explicit team-name normalization `Tottenham` → `Tottenham Hotspur`:
  - EPL round 15: Arsenal–Bournemouth.
  - EPL round 14: Tottenham Hotspur–Arsenal.
  - LaLiga round 15: Osasuna–Elche.
  - Serie A round 14: Napoli–Lecce.
  - Ligue 1 round 13: Marseille–Nice.
- Excluded Liverpool, Real Madrid, AC Milan and Lyon fixtures because each includes a controlled club; excluded UCL fixtures because Flashscore League Phase round labels must not be mapped to the custom PESLEAGUE UCL calendar without an approved mapping.
- These five fixtures contain 208 player rows with known appearances and per-player goals. They are a validation candidate only; no records have been inserted into the website database or deployed.
- Next: package this small sample as an explicitly non-production test fixture and exercise the existing `playerStats` validation/aggregation contract, including cumulative round cutoffs. Keep the live site and manual result store untouched.


## 2026-12-14 — Neutral domestic playerStats contract fixture

- Created isolated branch `test/neutral-domestic-scorers-contract` from the scorer UI contract branch. Added `tests/fixtures/neutral-domestic-scorers-2026-27.json.gz.b64` as a gzip-compressed, base64-encoded **test-only** fixture derived from the five verified neutral domestic matches. It is not wired to the site, database, Open-Matchday, or production deployment.
- Converted competition identifiers to the exact site keys (`EPL`, `La Liga`, `Serie A`, `Ligue 1`) and normalized `Tottenham` to `Tottenham Hotspur`. Added `homeGoals`/`awayGoals` alongside the original score for compatibility with the site's match record shape. The five pairings and rounds were checked against the existing `FULL_FIXTURES` calendar.
- Exercised the existing `validPlayerStats` / `scorerRows` contract shape: all 208 player rows satisfy required player/team/appearance/goals types; no duplicate team+normalized-name rows within a match; all five match player-goal totals reconcile to the final score; no controlled club and no UCL rows are present. Round cutoffs and cumulative totals pass (EPL through R14 = 2 goals; through R15 = 7; La Liga R15 = 2; Serie A R14 = 1; Ligue 1 R13 = 1). A zero-appearance/zero-goal row is omitted from a single-match scorer result, while a zero-goal player with an appearance remains.
- Important limitation: this reduced candidate payload does **not** retain stable Flashscore player IDs. The current site's scorer contract keys aggregation by team + lower-cased display name, so this fixture validates the existing UI contract but does not resolve identity collisions/name variants. Do not treat this as production-ready; stable-ID preservation and screenshot replacement tests remain required before any ingestion decision.
- The existing scorer UI and all production data remain unchanged. No main branch, deployment, Open-Matchday feed, results, standings, discipline, custom UCL data, or 2025/2026 archive was modified.
- Next: recover stable player IDs into the neutral fixture from the immutable diagnostic artifact, then add explicit whole-match screenshot-replacement tests and review the scorer table's appearances/games display before considering production integration.


### Follow-up implementation-level contract check

- Ran a temporary Node.js harness using the exact `validPlayerStats` and `scorerRows` function bodies from `index.html` against the decoded fixture. Result: **PASS** — 5/5 records accepted, 208 player rows, round-cutoff totals match, zero-appearance/zero-goal rows are omitted, zero-goal appearances remain, controlled-club Flashscore records are rejected, controlled-club screenshot records are accepted, and duplicate team+name rows are rejected. The harness was temporary and was not committed; the compressed fixture is committed for repeatable future checks.


### 2026-12-14 — Stable player IDs restored from immutable diagnostic artifact

- Rebuilt the committed test fixture directly from the original Actions artifact `16811446836` (run #33), replacing the earlier reduced version. All **208/208** player rows now retain Flashscore `player_id` and `team_id`, alongside display name, normalized site team name, side, appearances, personal goals and own-goal field. Repeat player IDs across the two Arsenal fixtures are preserved consistently.
- Rechecked exact fixture joins and the site's current `validPlayerStats` / `scorerRows` functions with a temporary Node harness: **PASS** — 5/5 fixtures accepted; all IDs present and unique within each match; no controlled-club or UCL fixture; score/round totals EPL through R14=2 and through R15=7, La Liga R15=2, Serie A R14=1, Ligue 1 R13=1. Controlled-club Flashscore sample rejected; equivalent screenshot-source sample accepted.
- Correction to the earlier limitation note: stable IDs were absent only from the first reduced test payload. They are now preserved in the fixture. However, the live scorer aggregation function still groups rows by team + lower-cased player display name and does not yet use `playerId` as its identity key. No production code was changed to switch identity logic.
- Whole-match screenshot replacement is **not yet implemented or validated** by this scorer fixture. The current check only confirms source eligibility (controlled-club Flashscore rejected, screenshot accepted); neutral screenshot-over-Flashscore replacement must be implemented and tested as a separate match-level selection step before production use.
- Fixture remains test-only and is stored as gzip+base64 at `tests/fixtures/neutral-domestic-scorers-2026-27.json.gz.b64`. No site runtime data, main branch, deployment, Open-Matchday feed, league results, standings, discipline, custom UCL data, or 2025/2026 archive was modified.
- Next: implement a deterministic match-level source resolver that chooses one complete authoritative record per fixture (screenshot wins over Flashscore for the same fixture), then test both teams' contribution is replaced rather than added. After that, update aggregation identity to stable player IDs with a reviewed fallback policy for manually entered screenshot names.


### 2026-12-14 — Test-only whole-match source resolver

- Added `tests/resolve-scorer-sources.test.js`. It is an isolated candidate resolver and test harness, not imported by `index.html` and not connected to the live database or Open-Matchday.
- Executed the committed test logic locally against the committed 5-match / 208-player fixture: **PASS**. It selects one Flashscore baseline per neutral fixture; a fully verified full-match screenshot replaces the entire fixture record (both teams), not an additive scorer delta; total goals remain 11 rather than double-counting; pending/unverified or duplicate screenshots fail closed and suppress baseline fallback; controlled-club Flashscore is rejected while a verified screenshot is eligible.
- This validates the source-selection rule as a standalone test candidate only. The resolver still needs review and integration into the scorer data pipeline, including matching real screenshot records to canonical fixture IDs and ensuring a screenshot's coverage is truly complete. No production code was changed.
- Next: review the candidate resolver against actual manual screenshot storage format, then port the approved match-level replacement into the separate scorer feature branch and add an end-to-end test against the real DB shape. Continue to keep `main`, deployed site, Open-Matchday, league results, discipline, UCL records and archive untouched until explicit approval.


### Integration schema review — current site scorer DB contract

- Inspected the scorer feature branch `index.html` after the standalone resolver tests. The live scorer contract currently documents only `{player, team, appearances, goals}` plus match-level `statSource`; `validPlayerStats` deduplicates by team + lower-cased display name. The current source code has no `verificationStatus`, full-match coverage marker, player/team stable IDs, or screenshot-to-fixture resolver.
- Therefore the passing candidate resolver deliberately requires metadata and stable IDs that are **not yet part of the site's persisted DB schema**. It must not be copied into production as-is. A safe integration needs an explicit schema migration/versioning plan and a confirmed representation of the user's full-match screenshot records before any runtime change.
- Decision: keep resolver and fixture isolated on this test branch. No attempt to infer screenshot completeness from `statSource='screenshot'` alone; no changes to the feature branch or production site.
