# Scorer V2 — isolated preview adapter and UI integration proposal

_Status: adapter/test-only milestone; not loaded by the website._  
_Branch: `test/scorer-v2-runtime-helpers`._

## What was inspected

The current `index.html` still has one legacy path:
- `validPlayerStats(match, isUcl)` validates `playerStats` and `statSource`.
- `scorerRows(matches, maxRound, isUcl)` aggregates by team + lowercased display name.
- `renderScorers(id, rows)` renders the existing columns player, club, appearances, goals.
- `loadTopScorers()` calls that path for EPL, La Liga, Serie A, Ligue 1 and UCL after round-selector changes.
- The existing storage key remains `pesleague_2026_2027_v1`; `save()` serializes the complete DB object.

No v2 code is currently imported by `index.html`. The legacy renderer remains active.

## Adapter milestone

Added `scorers-v2-preview-adapter.js`, a pure adapter not referenced by the page, plus Node tests. Its output is deliberately data-only:
- `official`: rows returned by the v2 helper after verification, full-match, round, source-policy and score checks.
- `legacyReview`: retained v1 player rows, labelled `legacy-review`; appearances are always null.
- Both views are independent. A fixture can appear in the audit/review list while its verified v2 contribution is counted once in official totals.
- The selected round is an inclusive cumulative cutoff.
- Competition identity is passed explicitly, keeping UCL isolated from domestic leagues.

This adapter does not mutate matches or localStorage and does not render HTML.

## UI integration proposal (not approved or implemented)

1. Load `scorers-v2.js` and the adapter only on a disposable preview branch/page.
2. Keep current `scorerRows()` / `renderScorers()` untouched; add a second preview container below the existing scorer table.
3. Feed domestic match subsets and the selected round to `buildPreview()`; pass UCL matches separately with competition key `UCL`.
4. Render two labelled panels: “Подтверждённые бомбардиры V2” and collapsed “Старые записи — проверка”. Legacy appearances must display a dash, never a number.
5. Keep the existing table as the primary view during browser review. Do not change save/import/export or migrate stored data in this stage.
6. Test desktop/mobile, each competition, round switching, empty states, UCL isolation, and controlled-club screenshot policy.
7. Only after browser review and explicit approval should a separate cutover proposal be considered.

## Known blocker before production approval

The five-match/208-row neutral diagnostic fixture is candidate-ready but not production-ready. The successful test uses synthetic verified/full-match copies solely to exercise the helper's acceptance path; the original sample is explicitly kept unverified and excluded. No real neutral fixture should be promoted until the source-completeness gate is resolved.

## Safety boundary

No `index.html`, runtime import, CSS/UI, localStorage, backup import/export, match results, standings, Open-Matchday, penalties, UCL calendar/results, 2025/2026 archive, `main`, Pages deployment, merge or release changes are part of this milestone.
