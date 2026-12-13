# PESLEAGUE HUB — Open-Matchday integration status

_Last updated: 2026-12-13_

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
