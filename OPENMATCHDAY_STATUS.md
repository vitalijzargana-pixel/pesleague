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


## 2026-12-15 — Isolated scorer schema v2 migration contract

- Created branch `test/scorer-schema-v2-migration` from `feature/round-aware-scorers-manual-priority`; no changes to `main` or deployment.
- Re-inspected the actual site persistence contract: browser `localStorage` key `pesleague_2026_2027_v1`; top-level `matches`, `ucl.matches`, and `penalties`; startup copy-only legacy-key recovery; `save()` serializes the whole DB; JSON backup exports the whole DB. Existing scorer rows are `playerStats` with `player/team/appearances/goals`, and source is the match-level `statSource`.
- Added test-only `tests/scorer-schema-v2-migration.test.js`. It proposes a separate `scorerV2` envelope per match and top-level `scorerSchemaVersion: 2`, retaining every v1 field. It creates deterministic order-independent fixture keys and namespaced team keys, preserves existing stable player IDs, and leaves unknown player IDs null rather than guessing.
- Conservative migration rule: old records remain `verificationStatus: unverified` and `coverage: unknown`, even if the old source label says screenshot or Flashscore. The migration does not retroactively assert full-match coverage or verification. Existing `playerStats`, match scores, source labels, UCL records, penalties and unrelated fields remain intact. UCL team IDs are namespaced separately.
- Validation passed in an isolated JavaScript runtime: copy-only input immutability, v2 envelope, no fabricated player IDs, conservative legacy status, manual/source preservation, UCL separation, deterministic fixture key, idempotence, and preservation of scores/cards/other fields.
- The test is not imported by `index.html`; no live runtime, storage, scorer table, Open-Matchday feed, results, standings, discipline, UCL results, or archive was modified. This is a migration-contract prototype, not approval to switch production aggregation to v2.
- Next: add round-cutoff and backup export/import round-trip tests around a representative database snapshot, then review whether legacy records should remain visible in the old scorer table while v2 records are introduced. Runtime integration still requires explicit approval.


## 2026-12-15 — Scorer round-cutoff and backup compatibility contract

- Extended the isolated test-only schema-v2 suite with cumulative round snapshot checks: a selected unfinished round remains selectable but contributes no goals until its match has a saved integer score; completed matches are included only through the selected round.
- Added a round-3 fixture to verify later completed rounds are excluded from earlier snapshots and included when selected.
- Reproduced the current site's backup contract in isolated tests: export serializes the complete database as JSON; domestic imports upsert by league/round/home/away; existing manual results are protected from non-manual backup rows; UCL matches and penalties are retained.
- Added JSON export/import round-trip assertions for both legacy playerStats and the proposed scorerV2 envelope, match scores, UCL records, penalties, and unrelated database fields. Repeated import must not append duplicate fixtures or change the resulting database.
- These are contract tests only. index.html, the live localStorage database, backup importer/exporter, scorer renderer, Open-Matchday, standings, results, discipline, UCL records, and 2025/2026 archive remain unchanged. No merge, main update, or deployment.
- Next: run the repository test file in a Node-capable CI workflow and review the legacy-row visibility policy before proposing any runtime integration.


## 2026-12-15 — Node CI added for scorer schema contract

- Added a branch-scoped GitHub Actions workflow that runs the actual Node test file on pushes affecting the scorer contract test or workflow, with a manual dispatch option.
- Tightened round-snapshot assertions: unverified records and records with partial coverage are excluded even if their match score is present; unfinished fixtures and fixtures beyond the selected round remain excluded.
- Corrected whitespace normalization in deterministic fixture/team key generation.
- CI result will be recorded after the workflow completes. The workflow is limited to test/scorer-schema-v2-migration and does not deploy or alter site/runtime data.


## 2026-12-15 — Scorer schema v2 contract CI passed

- GitHub Actions run #1 (49409544142) completed SUCCESS on the test branch. The executable Node test step passed.
- The suite covers copy-only v1-to-v2 migration, conservative verification/coverage defaults, deterministic fixture/team keys, preservation of known player IDs, UCL separation, round-limited cumulative snapshots, exclusion of unfinished/unverified/partial-coverage records, JSON backup round-trip, manual-result protection, and idempotent repeated import.
- The test-only workflow is scoped to test/scorer-schema-v2-migration; no runtime integration, deployment, main-branch change, or live season-data modification occurred.
- Next: inspect and decide the legacy scorer-row visibility policy, then prepare an integration proposal separately. Do not implement runtime changes without explicit approval.


## 2026-12-15 — Legacy scorer visibility policy review

- Inspected the actual scorer renderer on this branch: it currently aggregates legacy playerStats when the match-level statSource is screenshot or flashscore-verified, and renders appearances ("И") and goals ("Г"). It does not read scorerV2.
- The schema migration deliberately keeps all legacy playerStats and source labels, but marks the new v2 envelope unverified / coverage unknown. Therefore the migration alone does not change the current table, and the old table must not be described as v2-verified.
- Recommended transition policy: retain legacy rows in a separate, clearly labelled review/provisional view; do not silently delete them; do not present legacy appearances as validated; exclude them from official v2 totals until the entire match contribution is reverified with full coverage. Once verified, use only the v2 fixture contribution for the official total, never add legacy and v2 contributions together.
- Added isolated assertions for legacy review visibility, preserving goal rows, suppressing unverified appearance counts, excluding legacy rows from official v2 totals, and enabling v2 inclusion only after verified/full-match status. These tests do not alter the live scorer renderer.
- No production UI/runtime, localStorage, match results, standings, Open-Matchday, discipline, UCL data, or archive changed. No merge, main update, or deployment.
- Next: if approved, prepare a separate implementation plan for a provisional legacy panel plus verified v2 leaderboard, including fixture deduplication before totals are combined.


## 2026-12-15 — Legacy scorer visibility tests passed

- GitHub Actions run #2 (49411284488) completed SUCCESS; the executable Node contract suite passed after adding the legacy visibility policy assertions.
- Policy review result: preserve legacy scorer rows for audit/review, but do not treat their appearances as validated or include them in official v2 totals until the complete fixture has verified status and full-match coverage. The current v1 renderer remains unchanged and still reads v1 fields only.
- The proposed review panel and v2 official leaderboard are not implemented. No runtime, UI, localStorage, season data, main branch, or deployment changes.


## 2026-12-15 — Scorer v2 interface integration plan recorded

- Added `docs/SCORERS_V2_INTEGRATION_PLAN.md` on `test/scorer-schema-v2-migration` to define the future interface transition: official v2 verified/full-match totals plus a separate provisional legacy review panel.
- The plan records the current integration facts: the existing scorer sections and round-selector refresh hooks are present, while the current renderer remains v1-only and does not consume `scorerV2`.
- Documented source restrictions, full-fixture screenshot replacement, UCL separation, round cutoff rules, migration and backup safety, and staged testing/review/cutover acceptance criteria.
- Documentation-only change. No site runtime, Open-Matchday feed/client/workflow, match results, standings, penalties, UCL pairings/results, localStorage, archive, `main`, or deployment was changed.
- No runtime integration has been implemented or approved. The next engineering stage must remain on an isolated test branch and begin with pure v2 helpers plus regression tests.


## 2026-12-15 — Scorer V2 helper implementation journal

- Started isolated branch `test/scorer-v2-runtime-helpers` from the scorer integration-plan branch.
- Added standalone `scorers-v2.js` with pure functions for deterministic fixture/team identity, conservative copy-only migration, verification and coverage gates, exact controlled-team source policy, score reconciliation including own goals, duplicate fixture exclusion, round-cumulative official totals, and legacy review extraction.
- Added Node regression tests and a branch-only GitHub Actions workflow (Node 22). The test cases cover round cutoffs, unverified/partial/unfinished exclusion, controlled-club screenshot requirement, score mismatch, own-goal accounting, duplicate fixtures, stable IDs, UCL namespace, migration preservation/idempotence and legacy review.
- A test-fixture correction was made to ensure an away own goal is credited to the home score while not being counted as an individual goal; zero-goal rows are omitted from the leaderboard.
- Helper code is not connected to `index.html`. No site UI/runtime, localStorage, backups, match results, standings, Open-Matchday, penalties, UCL records, archive, `main`, or deployment changed.
- CI result pending. No merge or release; this remains an isolated engineering prototype.


## 2026-12-15 — Scorer V2 runtime helper CI passed

- GitHub Actions run #6 (`49416045437`) on `test/scorer-v2-runtime-helpers` completed **SUCCESS** using Node 22.
- The passing suite covers deterministic fixture/team identity, copy-only and idempotent v1 migration, preservation of old fields/UCL/penalties, official verified/full-match aggregation, round cutoff, controlled-team screenshot-only source gating, score reconciliation including own goals, duplicate-fixture rejection, invalid player/team/fixture rejection, legacy review visibility and omission of zero-goal rows.
- Earlier failed CI runs were used to identify and fix test-code issues; the final run passed. No failed run changed user data.
- The implementation remains a standalone prototype and is not connected to `index.html`. The branch diff contains only the helper module, its regression test, its scoped workflow and the two project documents.
- No site UI/runtime, localStorage, backup handling, results, standings, Open-Matchday, discipline, UCL records, 2025/2026 archive, `main`, or deployment changed.
- Next stage: validate the helper against a copied set of real PESLEAGUE fixtures / neutral match-level sample, without wiring it into the live interface.


## 2026-12-15 — Scorer V2 real neutral-sample validation

- Added a copy of the existing diagnostic sample (5 neutral domestic fixtures, 208 player rows) to isolated branch test/scorer-v2-runtime-helpers; source fixture SHA: 34027c2c0653c3c064b343fd1fbf7949a549303e.
- Added a Node test that maps the actual rows into the V2 helper shape, verifies the five exact fixture identities/scores, and runs score reconciliation and cumulative goal aggregation across the four domestic competitions.
- Synthetic verified/full-match flags are used only on disposable test copies to exercise the helper. The original diagnostic records are kept unverified/unknown and are asserted to remain excluded from official V2 totals because the diagnostic had not passed the production-readiness gate.
- No site runtime/UI, localStorage, backup, results, standings, Open-Matchday, discipline, UCL data, archive, main, or deployment changes. CI is pending.

- Initial CI run #7 (49417400436) passed the existing V2 helper suite; the new sample test stopped on a label mismatch in its expected value (“LaLiga” vs the fixture's actual “La Liga”). Corrected the test expectation; no source data or runtime code was changed by the failed run.

## 2026-12-15 — Real neutral-sample V2 validation passed

- GitHub Actions run #8 (49417512692) completed SUCCESS. Both the scorer V2 helper regression suite and the real neutral-sample validation step passed.
- Validated 5 neutral domestic fixtures and all 208 player rows across EPL, La Liga, Serie A and Ligue 1. All 5 scores reconciled, including own-goal accounting; aggregate personal goals total 11.
- Original diagnostic records remain unverified / unknown and are excluded from official V2 totals. Synthetic verified/full-match copies were used only to test the helper's acceptance path and do not constitute production approval of the source.
- Run #7 had failed on an expected competition-label typo; corrected test passed in run #8.
- No live site runtime/UI, localStorage, backup, results, standings, Open-Matchday, discipline, UCL data, archive, main, or deployment changes. No merge/release.

## 2026-12-15 — Scorer V2 preview adapter work

- Inspected the live legacy scorer path in index.html; no v2 script is loaded and the existing scorer table remains v1-only.
- Added a standalone data-only preview adapter and regression test on test/scorer-v2-runtime-helpers. It separates verified V2 official totals from legacy review rows, respects the round cutoff, marks legacy appearances null, and keeps UCL separate.
- Added a design proposal for a dual-panel test preview. Adapter is not imported by the site and does not write storage or mutate match records.
- Neutral source readiness remains unresolved: the original 5-match sample stays unverified/unknown and is excluded from official totals.
- No live UI/runtime, localStorage, backup, results, standings, Open-Matchday, discipline, UCL data, archive, main, merge or deployment changes. CI pending.

- Preview-adapter CI run #9 (49418351050) passed prior suites and identified two test-harness issues: tied scorer order expectation contradicted alphabetical sorting, and the UCL test fixture reused EPL team IDs. Corrected the test harness; no adapter/runtime/site code changed.

- Run #10 (49418419968) showed the previous test edit had not changed the exact expected-order lines; this was a repeated harness-only failure. Corrected the exact expected order to match the documented alphabetical tie-break. Adapter and site code unchanged.

- Run #11 (49418499858) caught an incorrect test expectation: legacy review correctly contains five rows (2 + 2 + 1) across the selected fixtures, not four. Corrected the assertion; adapter behavior is as intended.

## 2026-12-15 — Scorer V2 preview adapter tests passed

- GitHub Actions run #12 (49418571937) completed SUCCESS. Existing helper suite, real neutral sample test (5 fixtures / 208 player rows), and isolated preview adapter test all passed.
- Confirmed the preview adapter keeps official verified V2 rows separate from legacy review rows, does not validate legacy appearances, applies selected-round cutoffs, and isolates UCL team/fixture identity from domestic competitions.
- The adapter is not loaded by index.html and does not write to localStorage or modify match records. Existing site scorer UI remains unchanged.
- A separate dual-panel browser preview proposal is recorded; no production cutover, merge or deployment has been made.
- No changes to main, match results, standings, Open-Matchday, penalties, UCL calendar/results or archive.

## 2026-12-15 — Read-only scorer V2 preview page

- Added a separate scorers-v2-preview.html test page to display V2 official rows and legacy review rows with competition and round selectors. It reads the existing season localStorage key only.
- Static inspection test ensures no localStorage writes, deletes, clears, or migration calls. The page is not linked from index.html and is not deployed; actual browser/localStorage review is still pending.
- No live site renderer, results, standings, Open-Matchday, penalties, UCL data, archive, main, merge or deployment changes.

## 2026-12-15 — Read-only scorer V2 preview safety checks passed

- GitHub Actions run #13 (49418742797) completed SUCCESS: helper suite, 5-match/208-row neutral sample, preview adapter test, and read-only preview page smoke test all passed.
- The separate preview page has competition/round selectors and official/review panels. Its static safety test confirms it reads the existing localStorage key without any localStorage write, delete, clear, or migration operation.
- Actual browser rendering with the user's localStorage is still pending; the page is not deployed and must be served from the same origin to access existing site storage.
- index.html, live site UI, results, standings, Open-Matchday, discipline, UCL data, archive, main, and deployment remain untouched.
