## Правило числа матчей бомбардира (2026-12-17)

Число матчей — количество разных матчей, в которых подтвержден выход игрока или ему записан гол. Каждый матч считается один раз независимо от минут, замен и удалений. Гол в матче сам подтверждает участие и дает один матч, даже если минут нет или источник ошибочно указал 0.

- Для команд, не управляемых Никитиным или Зарганой, участие автоматически берется из Flashscore: больше нуля минут = один матч. В матчах против управляемого клуба данные Flashscore для обеих команд заменяются полным ручным скриншотным протоколом.
- Для управляемых клубов голы и участие берутся только из проверенных скриншотов. Игрок, которому на скриншоте засчитан гол, автоматически получает один матч; поле `player_appearances` хранит других игроков, чье участие видно на скриншоте.
- Один и тот же матч не складывается повторно при совпадении участия и гола. Считаются разные ID матчей; прочерк не используется для бомбардира с голом.
- У каждой команды бомбардира проверяется соответствие названия эмблеме; отсутствующая эмблема блокирует сборку.

Подтвержденные скриншоты заменяют статистику Flashscore целиком для обеих команд, без смешивания источников в одном матче. Неуправляемый матч вне скриншотного покрытия использует Flashscore; матч с управляемым клубом без скриншота не подменяется Flashscore.

Старая подстановка по числу матчей контролируемого клуба удалена. Сборка и пересборка идут в изолированной ветке `test/scorer-validated-minutes-2026-12-17`; релизная ветка и `main` не менялись. GitHub Actions [#38](https://github.com/vitalijzargana-pixel/pesleague/actions/runs/50091519684) завершился успешно: регрессионные тесты, JavaScript и пересборка прошли. Все бомбардиры в снимках четырёх лиг имеют числовое «М»; проверка не нашла неназначенных эмблем. Для игроков управляемых клубов участие в снимках идет только из скриншотов.

## Cumulative round snapshot builder — first implementation (2026-12-14)

- Added `tools/top_scorers_round_builder.py`, a pure aggregation layer and explicit CLI. It reads validated immutable match revisions from the per-competition index and writes a derived cumulative snapshot for one selected round. It does not fetch source data or touch the site.
- Selected round N includes validated completed matches from the same stage through N; a future/unfinished selected round can be built as a view-only cumulative snapshot with zero completed matches in that round. The output reports actual completed match counts but does not claim a round is closed because expected fixture counts are not yet supplied.
- Every included raw revision must match the index's competition, season, match ID, snapshot hash and round metadata. Missing or mismatched validated revisions stop the build rather than silently dropping a match.
- A `manual.json` file may provide `{"matches":{"<match-id>":{...}}}` records. Only `manual_verified` replaces Flashscore; the record must match competition/season/match ID, explicitly cover both Flashscore team IDs in `covered_team_ids`, and provide the complete scorer list for both teams in `player_goals`. Each scorer requires a reviewed stable `player_id`, name, participating `team_id`, and positive integer goal count. Pending/rejected records do not override Flashscore. No fuzzy name matching is performed.
- Screenshot replacement is whole-match replacement: the Flashscore contribution for both sides is omitted, then the full verified screenshot scorer list is counted exactly once. Own goals are not scorer rows. A zero-goal verified match may use an empty `player_goals` list while still covering both teams.
- Aggregation is by stable player ID; team totals are retained separately so a player transfer does not split the player's season goal total. Output carries per-match source and raw revision provenance. Games/appearances remain omitted.
- UCL snapshots are keyed as source `league_phase` round N and remain separate from the custom five-round PESLEAGUE UCL fixture calendar; no automatic mapping between the two calendars is implemented.
- The builder has regression coverage for cumulative selection, whole-match screenshot replacement, pending screenshot behavior, both-team coverage, hash validation, UCL stage scoping, player transfers, future-round view-only snapshots and malformed screenshot scorer rows.
- CLI example: `python tools/top_scorers_round_builder.py --competition epl --season 2026-2027 --round 1`. It writes under `data/top-scorers/<competition>/<season>/rounds/`; it requires the raw/index files to be present locally. This feature-branch step has not yet been run against a committed season dataset.
- Not yet implemented: automatic all-round generation, round expected-fixture/closure metadata, reviewed Flashscore-to-site team/player maps, screenshot-entry workflow, full historical backfill, scheduler, website/UI integration or production display.

# Top Scorers — per-match data model and ingestion plan (2026/2027)

## Status

Architecture proposal based on the successful bounded Flashscore diagnostic (GitHub Actions run 49378276267). This document defines the next implementation boundary; it does not itself enable imports or change the scorer UI.

## Source contract established by live responses

- Competition results endpoint: `GET /tournaments/results?tournament=<competition-link>&page=<n>`. Result rows expose stable match ID, date, round, status, home/away team objects and scores. Pagination must be read dynamically; observed counts are a dated snapshot, not constants.
- Match details endpoint: `GET /matches/details?match=<match-id>`.
- Player statistics endpoint: `GET /matches/player-statistics?match=<match-id>`.
- Player rows expose `player.id`, `player.name`, `team.id`, `team.name`, `side`, `is_starter`, and a typed `statistics[]` collection. Match samples across all five competitions expose stable player and team IDs.
- Goal statistic IDs observed: `GOALS` / label `Goals`; `GOALS_OWN` / label `Own goals`. Use statistic IDs, not localized display labels, as the primary keys.
- The result list did not expose `has_player_statistics` in the successful run. Its absence must not be interpreted as statistics being unavailable.
- Domestic rounds are strings such as `Round 15`. UCL rounds are strings such as `League phase - Round 6`; preserve the original label and parse UCL stage/round separately.

## Immutable storage layout

Recommended static-repository layout:

```text
data/top-scorers/
  raw/
    epl/<match-id>.json
    laliga/<match-id>.json
    serie-a/<match-id>.json
    ligue-1/<match-id>.json
    ucl/<match-id>.json
  index/
    epl.json
    laliga.json
    serie-a.json
    ligue-1.json
    ucl.json
  rounds/
    epl/<round-key>.json
    laliga/<round-key>.json
    serie-a/<round-key>.json
    ligue-1/<round-key>.json
    ucl/<round-key>.json
```

- Raw match snapshots are append-only and keyed by competition + season + match ID. Never rewrite a raw payload in place. If the source changes, write a new version/revision with fetched timestamp and content hash, while retaining the previous revision.
- Each raw envelope stores source name, competition key, season key, match ID, fetched-at UTC, source match metadata, exact player-statistics response, source status, and SHA-256 content hash.
- The per-competition index maps match IDs to round key, date, status, home/away team IDs, score, raw snapshot revision, and validation state. It is a derived manifest and may be rebuilt from raw snapshots.
- Round snapshots are derived outputs, never source-of-truth. Store their generation timestamp and the exact input match IDs/revisions so a result can be reproduced.
- Never place screenshots or user-entered result records into Flashscore raw storage. Keep screenshot scorer data in its own manual source file keyed by competition + season + match ID.

## Incremental collection — bounded, resumable

1. Fetch all results pages for each competition and build a current match-ID manifest. Follow the API's pagination values; never hardcode page counts or result totals.
2. Classify only completed matches with valid final scores as eligible. Preserve postponed, live, abandoned, and incomplete rows in the manifest with explicit statuses; do not fetch their player statistics as if final.
3. Compare eligible match IDs and metadata with the local index. Request player statistics only for unseen matches, missing snapshots, or matches whose source metadata indicates a material change. Do not re-fetch every historical match on every daily run.
4. Process in small batches with a configurable per-run request ceiling, modest concurrency, timeouts, retry/backoff for transient errors, and a persisted cursor/queue. A failed batch must resume without losing successful snapshots.
5. If a source request fails or a response is malformed, mark that match `pending` or `error`; never silently convert it to zero goals and never replace a previously valid snapshot with an error response.
6. A scheduled refresh can check result pages daily, while full player-stat refreshes are incremental. Any deliberate historical refresh must be an explicit, bounded workflow input.

## Normalization and goal accounting

- Player identity key: Flashscore player ID. Display name is metadata, not a primary key.
- Club identity key: Flashscore team ID mapped through a reviewed competition/season team map to the site's canonical club key. Do not merge players or clubs by fuzzy display-name matching.
- Scorer credit: sum each player's `GOALS` value only. Do not add `GOALS_OWN` to the own-goal scorer's personal goal total.
- Match-score reconciliation is team-aware. For a given side, expected score = that team's player `GOALS` + the opposing team's `GOALS_OWN`. In the Angers 1–2 Rennes sample, Angers had one credited goal and Jordan Lefort's own goal; Rennes had one credited goal. Thus the score reconciles as Angers 1, Rennes 1 + 1 own goal.
- Do not use the simple sum of all player `GOALS` as a universal match-score invariant. The Angers–Rennes sample proves that own goals must be included in score reconciliation but excluded from the own-goal scorer's league tally.
- A match is eligible for the scorer table only after both sides reconcile or a documented exception is reviewed. Unreconciled matches remain quarantined and are not silently included.

## Screenshot replacement contract

- A manually confirmed screenshot record is keyed by the exact competition + season + match ID and contains the full scorer list for both teams, including own-goal designation where relevant.
- If a match ID is screenshot-covered, exclude the entire Flashscore contribution for that match for both clubs and replace it with the complete screenshot contribution for both clubs.
- Never add screenshot goals on top of Flashscore match rows. Never replace only the controlled club side while retaining the opponent's Flashscore contribution.
- Screenshot coverage state is explicit: `manual_verified`, `pending_review`, or `rejected`. Only `manual_verified` replaces the source match.
- If a screenshot entry has an unknown player identity, keep its confirmed display name and resolve it through a reviewed alias/player map; do not silently match by similar names.

## Round calculation

For a selected round, include all eligible completed matches up to and including that round according to the competition's round ordering. A selected unfinished round is still viewable; only completed matches in it contribute.
- Domestic round keys are numeric `round-N` parsed from `Round N`.
- UCL round keys preserve the stage and number, e.g. `league-phase-round-6`. Do not coerce knockout labels or other stage strings into domestic integers.
- For each match in scope, select exactly one contribution source: verified screenshot replacement OR validated Flashscore raw snapshot. Never both.
- Aggregate player goals by canonical player ID and club mapping. Sort by goals descending, with a stable deterministic tie-break (club/player display name) that does not change between refreshes.
- Games/appearances may be derived from `MATCH_MINUTES_PLAYED > 0` only after the minutes field is validated across a broader sample and the data owner approves it. The current 10 samples are promising: the field was present for every player row; all starters had positive minutes; non-starters with zero minutes were unused, while non-starters with positive minutes represented appearances. This is a candidate validation, not yet a season-wide guarantee. Until the follow-up test is complete, omit Games rather than use `is_starter`.

## Required regression tests before enabling production display

1. Every raw snapshot has unique competition + season + match ID and a valid source hash.
2. A repeated daily run does not duplicate match contributions or mutate prior raw revisions.
3. A failed/malformed match fetch never becomes a zero-goal record and never destroys a valid prior snapshot.
4. Player and team IDs map deterministically; unknown IDs quarantine the match rather than fuzzy-merge.
5. Ordinary goal totals reconcile to both team scores when adjusted for opponent own goals.
6. Own goals do not increase the own-goal scorer's personal league total.
7. Screenshot replacement removes Flashscore contributions for both sides of exactly one match and adds the full verified manual contribution exactly once.
8. Changing selected round changes the included match set predictably; an unfinished round is not falsely marked complete.
9. Domestic and UCL round parsers are tested independently.
10. If Games is enabled, minutes > 0 is tested against known starter, substitute and unused-player examples in every competition.

## Explicit non-goals / protection

- Do not modify Open-Matchday, domestic standings, match results, discipline, UCL fixtures, or the 2025/2026 archive.
- Do not alter production `main` or deploy as part of this stage.
- Do not enable an aggregate Flashscore top-scorers feed; it lacks match-level provenance and cannot support screenshot replacement safely.
- Do not infer player appearances from `is_starter=false`.


## Bounded snapshot collector — first implementation

- `tools/top_scorers_snapshot_collector.py` is a branch-local command-line collector for the five configured competitions. It reads the paginated results index (maximum ten pages per competition), selects completed matches with final scores, and limits new detailed-statistics fetches to ten matches per competition per invocation by default.
- It stores exact match details and player-statistics responses in content-hash-named raw revision files under `data/top-scorers/<competition>/<season>/raw/<match-id>/<sha256>.json`. Existing raw revisions are never overwritten. A separate per-competition index records match IDs, round, score, validation state, snapshot hash, and raw path.
- A match is marked validated only after the pure normalizer reconciles both team scores using player `GOALS` and opponent `GOALS_OWN`. Failed or incomplete payloads are quarantined in the index and do not create a zero-goal raw record.
- Appearance records use `MATCH_MINUTES_PLAYED > 0` for one appearance, zero for none, and `unknown` when the statistic is absent or malformed. Raw statistics remain preserved for audit.
- Repeated runs skip already validated and quarantined IDs; new candidates are processed in bounded batches. The collector is deliberately not wired to a scheduled or production workflow yet. It has no reviewed canonical site club/player mapping and does not yet generate round aggregates or apply screenshot replacement.
- Unit tests cover completion gating, request caps, deterministic hashing, successful snapshot persistence, idempotent repeat, and score-mismatch quarantine. The diagnostic workflow runs these tests on the feature branch.
- This implementation is not a live import run. Before a real fetch, verify the current source completion-status shape and run the collector in a disposable output directory; inspect generated records and quarantine behavior before committing collected data.
