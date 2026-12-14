# Scorer schema v2 — interface integration plan

_Status: design only; no runtime implementation approved._  
_Target season: 2026/2027._  
_Work branch: `test/scorer-schema-v2-migration`.

## 1. Purpose and release boundary

Introduce a trustworthy, round-aware top-scorers view while retaining every legacy scorer row for review. The new official table must count only complete, verified, match-level contributions. This plan is deliberately separate from the working site.

**This milestone changes documentation only.** It does not edit `index.html`, JavaScript runtime files, localStorage, backups, match results, standings, Open-Matchday, discipline, UCL pairings/results, the 2025/2026 archive, `main`, GitHub Pages, or deployment settings. No merge or release is authorized.

## 2. Current interface and persistence facts

Inspection of `index.html` on this branch established:

- Each competition already has a `Top Scorers` section: `scorers-epl`, `scorers-laliga`, `scorers-seriea`, `scorers-ligue1`, and `scorers-ucl`.
- Domestic round selectors update `selectedRounds`; the UCL selector updates `selectedUCLRound`. Both call `loadTopScorers()`, so the existing round-aware refresh hook can be retained.
- The current renderer reads only legacy `match.playerStats` and `match.statSource`. It aggregates by team plus lowercased player display name and renders player, club, appearances (И), and goals (Г).
- The current renderer does not read `scorerV2`. A v2 migration alone therefore cannot make the current table a v2 table.
- Persistence remains the existing localStorage database key `pesleague_2026_2027_v1`; `save()` serializes the database. JSON backup export serializes the complete database, and import merges match records.
- The contract test is currently a test-only prototype. It is not imported by `index.html` and is not production runtime code.

## 3. Target presentation

Keep the existing placement and competition-specific round selector. Within each competition's scorer section, render two clearly separated views:

### A. Official top scorers (v2)

- Source: only `scorerV2` contributions with `verificationStatus: "verified"` and `coverage: "full-match"`.
- Require a saved completed score (both scores are non-negative integers) and a valid round not later than the selected round.
- Aggregate a fixture contribution once. Never add legacy `playerStats` to v2 for the same fixture.
- Columns: player, club, appearances (И), goals (Г). Appearances are permitted only from the verified full-match v2 contribution; legacy appearances never leak into this table.
- Sort by goals descending, appearances descending, then player name.
- Empty state should say that verified match-level data has not yet been added, rather than implying the whole competition has no scorers.

### B. Legacy data — review

- Preserve legacy rows in a visibly provisional/review area, preferably collapsed by default so the official table remains prominent.
- Label these rows as legacy / not yet verified. Keep player, club, and recorded goals visible for audit.
- Do not show legacy appearances as validated; display a dash or omit the column.
- A legacy row remains reviewable even after its fixture is reverified. It is an audit trail, not an additional contribution to official totals.
- Do not silently delete, rewrite, or promote legacy rows merely because the old `statSource` says `screenshot` or `flashscore-verified`.

The same two-view policy applies to domestic competitions and the custom UCL page, but UCL fixture identity remains in its own `UCL` namespace.

## 4. Data and identity rules

The tested v2 envelope is attached per match:

- Top-level `scorerSchemaVersion: 2`.
- Per-match `scorerV2`: `schemaVersion`, deterministic `fixtureId`, `source`, `verificationStatus`, `coverage`, and `players`.
- Player rows retain `playerId` when an authentic stable ID exists; otherwise `playerId` is null. Never infer an ID from a name.
- Team IDs are competition-namespaced. UCL identities must not collide with domestic team identities.
- The current fixture-key prototype is order-independent and includes season, competition, round, and normalized team labels. Before runtime use, fixture matching must also resolve known canonical aliases explicitly and reject ambiguous/unrecognized mappings; do not fuzzy-match club names.
- Player aggregation should use a real stable player ID when present. If no stable ID exists, use an exact deterministic composite of competition/team identity and normalized display name; no fuzzy name matching. Do not merge players across clubs on display-name similarity alone.
- Preserve raw source snapshots and source labels for audit. Verification status and full-match coverage are separate explicit facts; source labels alone do not establish either.

## 5. Source acceptance and full-fixture replacement

- Neutral domestic matches may use the validated match-level Flashscore source, subject to the existing diagnostic contract and score reconciliation.
- A fixture involving a controlled club must use the user's screenshot/manual source for the **whole fixture**, both teams included. Do not combine one team's screenshot contribution with the other team's Flashscore contribution.
- A verified screenshot record replaces the entire Flashscore contribution for that fixture; it is not an additive patch.
- A screenshot is not automatically complete merely because it exists. Mark it official only after the whole-match player-goal contribution and score reconciliation have been reviewed and coverage is explicitly `full-match`.
- Own goals are retained distinctly for score reconciliation but are not added to an individual player's personal goals total.
- Exclude any fixture that contains a controlled club from the neutral Flashscore source, even if the fixture was selected through the neutral opponent's match list.
- The custom Champions League remains isolated from domestic competitions. Use only the approved 26-team / 5-round PESLEAGUE calendar; do not map provider UCL rounds to it by assumption.

## 6. Round calculation

For a selected round N:

1. Include only fixtures in the same competition with integer round 1..N.
2. Require a saved, completed score.
3. Require verified status and full-match coverage.
4. Include only the v2 fixture contribution once.
5. A later or unfinished selected round remains viewable, but contributes no goals until its result and scorer record are saved and verified.
6. Missing, unverified, or partial fixtures do not contribute to official totals. Do not infer missing players or appearances.

The official totals are therefore cumulative through the selected round, not a season-wide total when the user is viewing an earlier round.

## 7. Migration, backups, and manual-data protection

- Migration must be copy-only and idempotent. Keep all v1 fields and all existing match records intact.
- Legacy v1 rows become review/provisional records with `verificationStatus: "unverified"` and `coverage: "unknown"`, even if their previous source label appears trusted.
- Keep the existing localStorage key initially; do not rename or replace it as part of the first UI integration.
- Continue exporting the full database JSON so v1 and v2 fields survive backup round-trip.
- Extend backup-import regression tests before changing the importer. Preserve existing manual-result protection, UCL rows, penalties, unrelated fields, and idempotent upsert behavior.
- A non-manual backup must never overwrite an existing manual fixture or its scorer contribution. A screenshot/manual contribution must not be downgraded by an automatic source refresh.
- Do not change the existing results/import path as part of the scorer UI milestone.

## 8. Implementation sequence after explicit approval

1. **Pure v2 runtime helpers:** add migration, validation, fixture-key resolution, round snapshot aggregation, and legacy-review extraction in isolated functions; keep the current renderer active.
2. **Unit/regression coverage:** test valid and invalid statuses, full/partial coverage, both team orientations, duplicate fixture keys, exact player identity, own goals, controlled-club source exclusion, screenshot whole-fixture replacement, UCL namespace isolation, and round cutoffs.
3. **Backup compatibility:** test export/import round-trip and manual-result protection with mixed v1/v2 databases before changing production import code.
4. **Parallel UI preview:** render v2 official and legacy review panels alongside the existing table on a separate test branch/page. Do not replace the existing table yet.
5. **Data reconciliation:** compare the proposed official table against the 13-fixture neutral sample (208 player rows) and manually verified controlled fixtures. Investigate every score mismatch, duplicate, missing contribution, and identity collision.
6. **User browser review:** verify desktop and mobile, every competition, round switching, empty states, and backup restore.
7. **Controlled cutover:** only after explicit approval, replace the legacy official display with v2 official totals while keeping the review panel and backup data. No merge/deploy without a separate explicit release approval.

## 9. Acceptance criteria

- No legacy row appears in official v2 totals unless its complete fixture has been reverified and represented in v2; it is counted exactly once.
- No legacy appearance count is presented as verified.
- A single fixture is never double-counted because both v1 and v2 representations exist.
- Screenshot/manual data replaces the whole fixture contribution and is protected from automatic updates/imports.
- No controlled-club fixture is accepted from the neutral Flashscore source.
- UCL and domestic identities/rounds remain separate.
- Round N contains only completed, verified, full-match contributions through N.
- Backup round-trip preserves all old and new fields, manual results, UCL data, penalties, and unrelated records.
- All regression workflows pass; the user confirms the preview works on phone and desktop.
- `main`, production Pages, match/standings/discipline/Open-Matchday data, and the archive remain untouched until separately authorized.

## 10. Current status

- Schema/migration contract suite: passed in GitHub Actions run #2 (`49411284488`).
- This proves the isolated test contract only; it does not prove that a runtime migration or interface implementation exists.
- Existing `index.html` remains v1-renderer-only.
- Next engineering action, after approval: implement step 1 in a dedicated test-only branch and add tests before wiring any UI.
