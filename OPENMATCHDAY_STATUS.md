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
 

## 2026-12-15 — Scorer V2 test-branch changes (tracking note)

- Scorer V2 interface work is isolated on `test/scorer-v2-inline-tabs-ucl-filter`; no Open-Matchday source, feed, importer, or workflow behavior was changed.
- Added the agreed in-place standings/scorers switch to all four domestic league pages and the custom Champions League page. Existing match calendar and round selectors remain available.
- UCL scorer aggregation is now scoped to exact fixtures in the existing custom five-round calendar. It rejects out-of-calendar pairs, rounds beyond five, duplicate records, and Flashscore data for controlled-team fixtures; controlled matches must use screenshot evidence.
- Current Flashscore UCL career feed is unsuitable for this custom stage because it contains 36 clubs and all-stage season totals. The new UCL view therefore uses only verified per-match Scorer V2 records and will show no leaderboard until eligible match records exist.
- No Open-Matchday records or behavior were changed. Automated checks and browser review are pending. Main remains untouched.

- Scorer V2 verification note: GitHub Actions run [49492910477](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49492910477) passed the UCL fixture-scope and inline-tab wiring checks. This work did not change the Open-Matchday integration.
- Draft PR #11: https://github.com/vitalijzargana-pixel/pesleague/pull/11. Main remains unchanged; no merge or deployment.

### 2026-12-15 — UCL scorer source intake (test branch)

- Added a fail-closed Flashscore match-level importer scoped to the exact 26-team / 65-fixture / five-round custom calendar. It validates competition, round, exact pair and score; only non-controlled fixtures may use Flashscore.
- Controlled-team fixtures remain screenshot-only. Screenshot records replace Flashscore records for the same fixture; duplicates are excluded.
- The manual workflow writes a match-level feed only to the test branch. It has not yet been run against Flashscore; no verified UCL scorer feed is being claimed at this stage.
- No Open-Matchday feed/import or match/penalty data was changed. Main remains unchanged.

- Latest scorer regression runs [49493751221](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49493751221) and [49493758815](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49493758815) passed. These are tests only; no Flashscore UCL feed build has been dispatched and no Open-Matchday data was altered.


## Scorer V2 UCL importer journal — 2026-12-15

- Importer parser correction: custom `UCL_FIXTURES` is JavaScript syntax with single-quoted strings, so the builder now uses safe Python literal parsing rather than JSON parsing. Unit tests passed in Actions run #49494411221.
- Live Flashscore collection in run #49494411221 reached the provider and returned 3 verified candidate matches; 62 of 65 custom fixtures were skipped by the strict matching/eligibility rules.
- The validation step caught a serialization defect: a literal backslash-n was written after the JSON payload, causing `JSONDecodeError: Extra data`. No generated feed was committed.
- Fixing the writer to append an actual newline, then rerunning validation. This is not yet a completed/approved UCL scorer feed.
- Test branch only; no changes to `main`, production, saved results, penalties, or archive data.


## 2026-12-15 — UCL scorer live importer result

- Fixed the JSON writer newline defect. Build run [49494740287](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49494740287) passed end-to-end and committed the generated match-level JSON to the test branch.
- Current snapshot: 3 verified exact-match records from 65 custom fixtures; 62 skipped. Included matches: Napoli 0–1 Arsenal (R1), Aston Villa 6–0 Fenerbahçe (R2), Galatasaray 1–0 Aston Villa (R5). Each match's player-goal total reconciles to the final score.
- The 62 skips are not silently treated as zero-goal games. Audit reasons include missing exact Flashscore fixture and ambiguous duplicate fixtures. Coverage is currently insufficient for a complete custom UCL scorer table; investigate matching and duplicates next.
- Regression run [49494740235](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49494740235) passed the UCL calendar, inline tabs, read-only safety and feed validation checks.
- This is scorer-only work; no Open-Matchday feed/import behavior or match results/discipline data changed. Main and production remain untouched; PR #11 is still unmerged.


## 2026-12-15 — UCL Flashscore pagination diagnosis and fix

- Root cause identified in the upstream scraper contract: `/tournaments/results` returns `total_pages` under `pagination.total_pages`, not at the response root. The importer read the wrong location and therefore processed only page 1 of the season results.
- Updated `fetch_all_results` to read the documented nested pagination field and request every results page; season validation remains enforced on each page.
- Added a regression test with a three-page mock response to prove all pages are requested and combined. This change does not relax exact round/team/competition checks, controlled-team screenshot-only policy, or player-goal reconciliation.
- Live rebuild and broader audit are pending. Existing three-match JSON is stale relative to this fix and must not be treated as complete.
- Test branch `test/scorer-v2-inline-tabs-ucl-filter` only. No main/production deployment, manual results, discipline, Open-Matchday data, domestic scorer feeds, or 2025/2026 archive changed; PR #11 remains unmerged.

- Added audit counters to the generated feed summary (`flashscore_results_pages` and `flashscore_results_total`) so the next live build will prove how many source pages were actually consumed; automated/live verification is still pending.


## 2026-12-15 — UCL results pagination contract correction

- Live build run [49500263784](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49500263784) completed successfully after fixing a Python syntax defect; all six UCL importer tests passed and the Scorer V2 regression run [49500263822](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49500263822) passed.
- The generated feed contained 4 verified matches, 61 skipped fixtures, and reported one results page with no total count. Investigation of the upstream scraper source (`routes.py` `paginate`) showed that its hosted API deliberately flattens pagination into top-level `total_pages` and `count`; the earlier nested-field assumption was incorrect.
- Corrected importer and regression fixture to use the documented flat response contract. This is the required pagination fix; another live build is required to verify the real page count and resulting fixture coverage. The four-match snapshot must not be treated as complete.
- No matching rules were loosened. Exact custom-calendar fixture matching, controlled-team screenshot-only policy, and player-goal reconciliation remain intact. Main/production, manual match data, discipline, Open-Matchday records and 2025/2026 archive remain untouched; PR #11 remains unmerged.


## 2026-12-15 — UCL scorer feed: latest live verification

- Build [49500656804](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49500656804) succeeded and committed the generated UCL match-level feed; read-only Scorer V2 regression [49500656816](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49500656816) also passed.
- Pagination is verified against the upstream hosted API's **flat** response contract: 2 pages, 198 results. Earlier journal wording that described nested `pagination.total_pages` was incorrect.
- Current feed: 3 verified exact matches; 62 skipped (56 no exact Flashscore fixture, 2 ambiguous duplicates, 4 controlled-team fixtures reserved for screenshot data). This is incomplete and must not be treated as a full UCL scorer feed.
- No matching safeguards were relaxed. No Open-Matchday data/imports, domestic feeds, manual match results, discipline, `main`/production, or 2025/2026 archive were changed. PR #11 remains unmerged.


## 2026-12-15 — Domestic scorer tabs cleanup; UCL work paused

- Removed the duplicate legacy Top Scorers panels from La Liga, Serie A, Ligue 1 and UCL markup; each scorer tab now has a unique mount point. Domestic scorer data is labeled as a season-wide Flashscore aggregate and no longer shows a misleading per-round selector.
- Current validated domestic feed snapshot: EPL 59 rows, La Liga 65, Serie A 71, Ligue 1 114. Legacy UCL aggregate (36 clubs) is not used by the custom UCL scorer view.
- Per user direction, pause all UCL scorer importer/build work until Nikitin provides the approved custom 26-team / five-round calendar. Do not change the existing UCL fixture list before receiving it.
- Domestic screenshot replacement is not yet complete: current Flashscore aggregate lacks exact per-match player contributions needed to remove controlled matches before applying screenshot records. Never add screenshots on top of an aggregate that already includes those matches. Keep this explicitly open rather than publishing double-counted totals.
- Only scorer-tab HTML/test cleanup on this branch. No Open-Matchday feed/import, manual match results, discipline, production/main, or 2025/2026 archive changes.


## Domestic scorer reconciliation — read-only Flashscore audit added (2026-12-15)

- Added a diagnostic for controlled-team fixtures in the four domestic leagues. It requests per-match Flashscore player statistics and records which statistic labels and goal rows are actually available.
- Added a dedicated GitHub Actions workflow that stores the audit JSON as an artifact; it does not publish or overwrite scorer data.
- No manual match records, screenshot records, Open-Matchday feed, UCL results/calendar, discipline entries, or 2025/2026 archive data were changed.
- Screenshot replacement remains pending until the audit verifies complete match coverage and a reliable goal-stat field. Do not add screenshot totals to the existing aggregate because that would risk double counting.
- UCL remains paused until Nikitin supplies the approved calendar. Work is confined to `test/scorer-v2-inline-tabs-ucl-filter`.


## Controlled-match scorer audit — first complete validation (2026-12-15)

- Dedicated read-only Flashscore audit passed in Actions run #3: https://github.com/vitalijzargana-pixel/pesleague/actions/runs/49523768974
- Inspected 74 controlled-team fixtures across the four domestic leagues: EPL 21, La Liga 21, Serie A 11, Ligue 1 21. Flashscore player-statistics responses were available for every inspected fixture.
- Player goal totals plus opposing own-goal events matched the final score in all 74 fixtures. No request errors or score mismatches.
- This validates match-level player-goal data as a reliable subtraction source. Appearance/minute reconciliation and screenshot replacement still need implementation and verification; current scorer JSON and visible tables were not changed.
- The audit is diagnostic-only and isolated to `test/scorer-v2-inline-tabs-ucl-filter`. UCL remains paused pending Nikitin's calendar.

 
## 2026-12-15 — Domestic round 1 screenshot scorer intake

- Recorded the 8 user-provided first-round results and scorer lists in `data/screenshot-scorers-round-1-2026-27.json`: EPL, La Liga, Serie A and Ligue 1, two fixtures per competition, 31 goals.
- Added a clearly separated screenshot-only round 1 scorer table under each domestic Flashscore season aggregate. No screenshot row is currently added to the Flashscore season totals, avoiding double counting.
- The screenshot data includes scorers only; each listed scorer is assigned one confirmed appearance. Non-scorer appearances and full-match player coverage are not available from the supplied final-score screens.
- This is not yet the reconciled domestic season leaderboard. Flashscore per-match contributions and appearances still require subtraction/verification before screenshot records can replace them in the aggregate.
- UCL remains paused until Nikitin supplies the approved custom calendar. No UCL, Open-Matchday, results, discipline, production/main or archive data changed.
- Test branch only; PR #11 remains unmerged.


## 2026-12-15 — Round 1 screenshot results added to test standings

- Fixed the missing-results defect in the scorer preview: the same 8 screenshot-confirmed first-round results are now merged into the test branch's local season database at preview startup.
- All 8 results are checked against the approved domestic round 1 fixture list; manual source records are preserved on repeat loads. Existing non-manual entries for these exact controlled fixtures are replaced by the confirmed manual scores.
- Standings and round-result views now calculate matches played, goals, goal difference, points, wins/draws/losses from those 8 records. No Open-Matchday feed data, UCL, penalties, production/main, or archive is modified.
- Scorer tables remain explicitly source-separated from Flashscore until appearance reconciliation is complete.
