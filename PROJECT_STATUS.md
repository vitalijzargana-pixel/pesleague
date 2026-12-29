## 2026-12-28 — Защита скриншотных бомбардиров от автопересборки

- Автоматическая сборка снимков на `main` безусловно копировала свежие данные поверх текущих JSON и удалила ручные скриншотные оверлеи тура 4 из четырёх лиг.
- Восстановлены подтверждённые записи из состояния до пересборки; базовые сгенерированные строки бомбардиров оставлены из свежих снимков.
- В туре 4 восстановлены ручные результаты: EPL — Liverpool 1:1 Fulham и Manchester Utd 2:2 Manchester City; Ла Лига — Valencia 0:0 Barcelona и Real Betis 4:5 Real Madrid; Серия А — Inter 3:1 Udinese и Lazio 3:0 Milan; Лига 1 — Brest 0:3 Paris Saint-Germain и Paris FC 4:0 Lyon.
- Кумулятивные показатели тура 4 после восстановления: EPL — 40 матчей, 114 авторских голов; Ла Лига — 40 и 112; Серия А — 40 и 120; Лига 1 — 36 и 106.
- Workflow теперь объединяет новые снимки с существующими скриншотными матчами и ручными блоками. Повторное объединение идемпотентно; несовпадающий результат одного match ID останавливает сборку вместо перезаписи.
- Локальная регрессия и GitHub Actions пересборки прошли; после неё на опубликованном сайте проверены результаты и восстановленные бомбардиры всех четырёх лиг. В Ла Лиге проверено переключение «Бомбардиры» ↔ «К таблице» в обе стороны и видимость эмблем.
- PR #31 слит; финальный snapshot commit `e5166f38adce6cd1e132c8cfc9b23e6e6dd6b726`, GitHub Pages deployment run `52298106589` завершился успешно.

## 2026-12-28 — Карточки национальных лиг, тур 4

- По скриншотам и уточнениям добавлены четыре карточки; текущие строки предварительно сверены, дубликатов этих игроков в разделе штрафов не было.
- Распределение:

| Игрок | Клуб | Матч / тур | Кто управлял клубом | ЖК | КК | Кому начислено |
|---|---|---|---|---:|---:|---|
| Hugo Magnetti | Brest | Brest — PSG, Лига 1, тур 4 | Никитин управлял свободным Brest против команды Зарганы | 1 | 0 | Никитин |
| Nico O'Reilly | Manchester City | Manchester United — Manchester City, АПЛ, тур 4 | Никитин — владелец команды | 0 | 1 | Никитин |
| Guido Rodríguez | Barcelona | Valencia — Barcelona, Ла Лига, тур 4 | Никитин — владелец команды | 1 | 0 | Никитин |
| Aurélien Tchouaméni | Real Madrid | Real Betis — Real Madrid, Ла Лига, тур 4 | Заргана — владелец команды | 1 | 0 | Заргана |

- Пользователь подтвердил, что карточка O'Reilly — прямая красная, не удаление за вторую жёлтую; карточка Tchouaméni — жёлтая.
- Одноразовая миграция `2026-12-28-round-4-national-discipline-v1` добавляет только эти подтверждённые значения, суммирует их в существующей строке игрока и защищена маркером от повторного начисления.
- Итоги после импорта: Никитин — 9 ЖК, 1 КК, 65 грн; Заргана — 14 ЖК, 2 КК, 110 грн; всего — 23 ЖК, 3 КК, 175 грн.
- Источник — пользовательские игровые скриншоты и явные уточнения; Open-Matchday и карточки других туров не менялись.

## 2026-12-24 — Дисциплинарные карточки первого тура Лиги чемпионов

- Добавлен однократный импорт шести подтверждённых пользователем жёлтых карточек в существующий раздел штрафов.
- Распределение по участникам: Никитин — Aleksandar Stanković и Rodrigo (2 ЖК, 10 грн); Заргана — Chris Smalling, Nathan Aké, Éder Militão и Ryan Gravenberch (4 ЖК, 20 грн).
- Для карточек игроков свободных клубов применяется правило национальных чемпионатов: свободным клубом управляет второй участник матча. Поэтому карточки Smalling («Порту») и Aké («Фенербахче») относятся к Заргане в матчах против команд Никитина.
- Импорт не перезаписывает существующие строки: если игрок уже есть в разделе штрафов, количество карточек добавляется к его текущей строке. Защита от повторного импорта — отдельный маркер 2026-27-ucl-round-1-discipline-v1.
- Изменён только index.html и этот паспорт проекта. Результаты матчей, бомбардиры, национальные лиги и архив не менялись. Изменения изолированы в отдельной ветке; main не изменён.

---

## 2026-12-22 — Заполнение подтверждённых матчей Лиги чемпионов, туры 2–5

- Добавлены статические источники с реальными результатами и авторами голов для 19 сыгранных пар во 2–5 турах, которые не относятся к командам Никитина/Зарганы: 7 матчей во 2-м туре, 5 в 3-м, 5 в 4-м и 2 в 5-м.
- Матчи команд владельцев без скриншотов оставлены пустыми. Пары, для которых к 22.12.2026 ещё нет сыгранного реального матча, также оставлены без счёта до появления результата.
- Импорт UCL расширен на все пять файлов туров. Импорт идемпотентный; имеющиеся записи и результаты с конфликтующим счётом сохраняются. Автоголы остаются в командном счёте, но не попадают в бомбардиры.
- Национальные чемпионаты, дисциплинарная статистика и архив сезонов не изменялись.

---

## 2026-12-23 — Результаты и бомбардиры первого тура Лиги чемпионов

- Изменения изолированы в ветке `feature/ucl-round-1-results-scorers-2026-12-23`; production `main` не изменён, merge/deploy не выполнялись.
- Добавлен источник `data/ucl-rounds/2026-2027/round-1.json`: все 13 утверждённых пар первого тура. Шесть матчей команд Никитина/Зарганы и авторские голы внесены строго по шести пользовательским скриншотам; остальные семь пар заполнены реальными результатами и авторами голов соответствующих матчей сезона 2026/27. Для реальных матчей сохранены даты, туры-источники и ссылки на клубные/официальные отчёты.
- Суммарно в 13 матчах — 44 гола по счёту; в личный зачёт бомбардиров внесено 40 голов. Четыре автогола остаются в счёте команд, но не начисляются игрокам.
- В `index.html` добавлен идемпотентный импорт первого тура в `db.ucl.matches` и таблица бомбардиров UCL. Существующие результаты не перезаписываются: совпадающий счёт может получить отсутствующий список бомбардиров; конфликтующий счёт пропускается. Календарь, состав участников, пять туров, национальные чемпионаты, штрафы и архив не менялись.
- Импорт хранится в localStorage сезона и срабатывает при открытии сайта после публикации ветки. До проверки пользователем и отдельного согласования ветка не должна сливаться в `main`.
- Это покрытие только первого тура UCL; следующие туры не считаются автоматически заполненными.

---

## 2026-12-22 — Правило матчей бомбардиров управляемых команд

- Для каждого бомбардира команды Никитина или Зарганы показатель «М» равен числу матчей, сыгранных этой командой в турнире до выбранного тура включительно.
- Индивидуальное участие игрока не учитывается: выходил ли он на поле, оставался в запасе или не попадал в состав — значения не имеет. Голы остаются самостоятельным показателем.
- В интерфейсе число матчей команды определяется по подтверждённым матчам из снимка и пользовательским игровым результатам; одна и та же пара команд в одном туре учитывается один раз.
- Для игроков остальных клубов сохраняется прежний расчёт по подтверждённым появлениям/голам.
- Это правило заменяет прежний подход с подсчётом личных выходов для управляемых клубов.
- Изменены index.html и снимки второго тура четырёх лиг; версия загрузки снимков обновлена до 20261222-r2-03.
- При выборе туров после второго интерфейс переносит подтверждённые скриншотами голы второго тура в кумулятивный список; игры второго тура учитываются как тур 2 во всех последующих выборках. Календарная дата хранится как реквизит матча и не определяет тур или число матчей.

---
## 2026-12-17 — Итог: статистика управляемых клубов берётся только из скриншотов

- Уточнено и зафиксировано правило: для команд под управлением Никитина и Зарганы статистика игроков учитывается исключительно по пользовательским скриншотам. Flashscore не является источником статистики игроков этих команд.
- Для остальных команд используется проверенная статистика Flashscore. Если матч с участием управляемой команды подтверждён скриншотом, скриншотная статистика заменяет вклад Flashscore для обеих команд в этом матче.
- «М» считается по уникальным подтверждённым матчам: любое видимое на скриншоте участие игрока учитывается как один матч независимо от минут, выхода на замену или замены/удаления; подтверждённый гол также означает участие. Голы и матчи независимы: голы игрока управляемой команды не дают права подтягивать ему матчи из Flashscore.
- Исправлен пропуск алиаса AC Milan в фильтре управляемых клубов; в сборке применяется точная идентификация клубов. Повторно собраны и опубликованы снимки четырёх лиг. Ошибочные данные Flashscore для Гонсалу Рамуша, Кристиана Пулишича и Адриена Рабьо удалены; без скриншотного подтверждения их статистика не показывается.
- Изменения опубликованы в PR #21 и PR #22; сборка GitHub Pages завершилась успешно. Проверка опубликованного снимка Серии А за 13-й тур подтвердила отсутствие Flashscore-строк этих игроков.
- Эта запись уточняет предыдущие записи от 2026-12-17 о том, что исправление ещё готовится.

---

## 2026-12-17 — Поправка источника статистики «Милана»

- В опубликованном снимке Серии А выявлено нарушение правила: Гонсалу Рамуш (тур 13: 11 матчей, 3 гола), Кристиан Пулишич и Адриен Рабьо получили статистику Flashscore при клубе AC Milan.
- Причина: фильтр управляемых клубов нормализовал название клуба, но список владельцев содержал только `Milan`; исходная строка Flashscore `AC Milan` не совпадала. Исправлен список алиасов, добавлена регрессионная проверка на AC Milan.
- Исправление готовится в PR; после включения в `main` нужно повторно собрать кумулятивные снимки четырёх лиг, затем проверить публичную Серию А. До пересборки старые снимки остаются неверными.

---

## 2026-12-17 — Публикация исправлений бомбардиров

Исправление опубликовано через релизную ветку на основании одобренного изменения PR #19. «М» считается по уникальным матчам: подтверждённый выход или гол дают один матч независимо от минут. Игроки команд Никитина и Зарганы учитываются только по скриншотам; для других команд применяются проверенные данные Flashscore, а в матче с нашей командой скриншотные данные заменяют статистику обеих сторон. Скриншот может содержать `player_appearances` для видимых участников без голов.

Пересобраны снимки доступных туров четырёх лиг. Исправлены соответствия эмблем клубов, включая Manchester Utd, Coventry, Newcastle, Nottingham, Tottenham, Ath Bilbao и Málaga. Тесты и проверка эмблем прошли в CI до выпуска.

---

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


## 2026-12-16 — Isolated preparation of Round 1 top-scorers publication

- Created integration branch `deploy/scorers-round1-2026-27` from the current `main` to avoid merging the divergent scorer-development branch wholesale.
- Ported only the verified domestic scorer renderer and round-snapshot loader into `index.html`; added cumulative Round 1 snapshot files for EPL, LaLiga, Serie A and Ligue 1.
- The four tables show place, player, club/crest, confirmed matches played (М) and goals (Г). Unknown appearances remain a dash. The scorer loader follows the selected domestic round; later rounds show a not-yet-built message until their snapshots exist.
- Champions League scorer panel is explicitly marked as a later stage; UCL data is not included in this domestic-only publication.
- No match results, standings, penalties, Open-Matchday feed/data, localStorage schema or 2025/2026 archive were changed.
- Validation and production publication are pending. This branch is isolated for review; `main` has not been modified by this work.


## 2026-12-16 — Scorer navigation, club-name aliases and screenshot-result reconciliation

- Added a dedicated “Бомбардиры” control beside each domestic round selector. The scorer table now opens as a separate panel state; the standings and round calendar are hidden until “К таблице” is pressed.
- Added explicit Flashscore-to-canonical club aliases for Hull, Ipswich, Leeds, Alaves, Atl. Madrid, Betis, Dep. A Coruna and AS Roma so the scorer table uses the existing verified club crest map instead of fallback abbreviations.
- Root cause confirmed for Lamine Yamal: the screenshot ledger records Barcelona–Athletic Club 3:0 and Yamal 2 + Rodri 1, but the Round 1 scorer snapshot retained Flashscore’s 2:0 match score while replacing only scorer rows. The same score mismatch was found across all eight screenshot-replaced fixtures.
- Added a separate screenshot-verified manual-results feed and a guarded client importer. It adds only exact scheduled Round 1 fixtures involving owner-controlled teams, uses screenshot scores, and never overwrites existing manual records or records from other sources. Conflicting existing manual scores are reported, not changed.
- Updated the four Round 1 scorer snapshot `match_sources` score/provenance fields to the corresponding verified screenshot scores for all eight screenshot replacements.
- Added the screenshot-result sync status to the backup area. Import changes use the existing season store and refresh the standings/calendar after successful additions.
- No production merge/deployment has occurred on this fix branch. Regression and browser verification are pending.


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


## 2026-12-16 — Cumulative domestic scorer rounds repair

- Audited the production round selector and confirmed it already requests the snapshot for the selected round; the production repository contained only Round 1 snapshots. This was a data-pipeline gap, not a selector/rendering defect.
- Added the provenance-preserving cumulative snapshot builder and regression tests to the release branch. The builder sums all validated matches through the selected round, uses Flashscore for neutral fixtures, and fully replaces both teams' Flashscore scorer rows with user-verified screenshot rows for exact controlled-team fixtures.
- Added a coverage gate: only contiguous rounds with the full expected fixture count are generated (10 matches for EPL, LaLiga and Serie A; 9 for Ligue 1). Incomplete later rounds are not published as complete snapshots. Existing manual evidence is checked for inclusion in every applicable cumulative snapshot.
- Added a GitHub Actions workflow that reads the verified raw evidence and screenshot ledgers from `feature/flashscore-scorer-snapshots-2026-27`, copies only validated round JSON snapshots into the release branch, and supports manual and daily rebuilds. It does not copy raw evidence or mutate the 2025/26 archive, match results, standings, discipline, or Open-Matchday records.
- Work is isolated to `fix/cumulative-scorers-rounds-2026-27`; production `main` is unchanged pending workflow validation and PR review.


## 2026-12-16 — Owner-controlled scorer protection and cumulative round publication validated

- Corrected the aggregation policy after a fixture-level audit: the eight owner-controlled clubs are Manchester City and Liverpool (EPL), Barcelona and Real Madrid (LaLiga), Inter and Milan (Serie A), Lyon and Paris Saint-Germain (Ligue 1). A Flashscore match involving any of these clubs is excluded for **both teams** until the exact gameplay fixture is verified by a user screenshot. Once verified, the screenshot replaces the complete Flashscore contribution for both sides.
- Added exact season team-ID protection to `tools/top_scorers_round_builder.py` and a regression test proving an unverified controlled fixture contributes neither team's players; the screenshot replacement test proves the verified screenshot restores both sides. Latest focused suite: **15 tests passed**.
- Successfully built and validated **55 cumulative snapshots**: EPL Rounds 1–15, LaLiga 1–16, Serie A 1–15, Ligue 1 1–9. Round 2 now contains 18 eligible matches in EPL/LaLiga/Serie A and 16 in Ligue 1 (controlled-team fixtures remain withheld until screenshots). Screenshot replacement provenance is retained in all cumulative snapshots.
- Ligue 1 Round 10 currently has only 8 of the expected 9 validated match-stat records. The builder stops at Round 9 rather than publishing incomplete Round 10+ cumulative statistics as complete.
- The workflow now refreshes the verified Flashscore match index/raw snapshots (bounded 25 new matches per competition), then rebuilds and publishes only validated cumulative JSON snapshots. Manual dispatch and daily schedule are configured. Workflow run #49772577519 completed successfully. On merge to main, the scheduled workflow will keep the published snapshots current without changing match results, standings, discipline or the 2025/26 archive.
- Changes remain isolated to `fix/cumulative-scorers-rounds-2026-27`; production main is unchanged pending PR merge and Pages deployment.


## 2026-12-19 — Внесены дисциплинарные карточки первого тура

- Добавлен одноразовый безопасный перенос подтверждённых карточек первого тура в локальные данные штрафов при следующем открытии сайта.
- Никитин: Valentin Rongier, Rafik Belghali, Ardian Ismajli — 3 ЖК, 15 грн.
- Заргана: Guillaume Restes, Koni De Winter, Davide Bartesaghi, Fikayo Tomori — 4 ЖК; Aymeric Laporte — 1 прямая КК. Итого 40 грн.
- Всего: 7 ЖК и 1 КК, 55 грн.
- Распределение выполнено по стороне матча/Steam-аккаунту: в матче Milan–Torino Milan управлял Заргана, Torino — Никитин; все карточки игроков Torino отнесены Никитину.
- Миграция одноразовая, не перезаписывает существующие строки игроков с совпадающими именами и не затрагивает результаты, UCL, архив или другие записи штрафов. После загрузки сайта проверить блок «ШТРАФЫ» в том же браузере, где ведётся сезон.
- Production main обновлён по прямому указанию пользователя; требуется проверка отображения на устройстве пользователя.


## 2026-12-19 — Цветовая разметка еврокубковых зон национальных лиг

- В таблицах национальных чемпионатов добавлена динамическая подсветка мест: 1–4 — синий оттенок (Лига чемпионов), 5–6 — оранжевый (Лига Европы), 7-е — зелёный (Лига конференций).
- Подсветка пересчитывается при выборе другого тура; добавлена компактная легенда.
- Изменён только рендеринг национальных таблиц и CSS. Очки, результаты, localStorage, штрафы, архив и таблица Лиги чемпионов не затрагивались.
- Требуется визуальная проверка после публикации GitHub Pages.


## 2026-12-22 — Регламент и расчёт крупных побед (тестовая ветка)

- В дополнительное меню добавлен отдельный раздел «Регламент» с карточками призовых выплат и раскрывающимися подразделами: призовые, форматы соревнований, еврокубковые места, дисциплина и крупные победы.
- Зафиксированы подтверждённые суммы: победа в Лиге чемпионов — 200 грн; национальном чемпионате — 100 грн; Лиге Европы — 50 грн; национальном кубке — 50 грн.
- Зафиксированы подтверждённые правила: ЖК — 5 грн, КК — 20 грн; еврокубковые зоны 1–4 / 5–6 / 7; формат UCL — 26 команд, 5 туров и 5 матчей на команду; крупная победа от 4 мячей — 20 грн плюс 5 грн за каждый следующий мяч.
- В разделе «Крупные победы» добавлены два вычисляемых баланса и история начислений. Расчёт использует существующие результаты и не меняет их, не записывает начисления в базу и не создаёт новые записи localStorage.
- Уточнено правило определения участника для крупных побед: если одна команда закреплена за Никитиным или Зарганой, а вторая свободная, свободная команда автоматически относится ко второму участнику матча. Начисление рассчитывается по победителю и проигравшему; матчи, где обе команды свободные либо участника нельзя определить, в баланс не включаются.
- Изменения находятся только в ветке `feature/regulations-and-bigwins-ledger`. `main` и production не изменялись. Требуется проверка пользователем до любого PR merge/deploy.
- Результаты матчей, таблицы, календарь, UCL, штрафы, localStorage и архив не мигрировались и не редактировались.


## 2026-12-24 — Уточнено отображение штрафов по участникам

- Проверены подтверждённые карточки 1-го тура Лиги чемпионов: Stanković и Rodrigo записаны Никитину; Smalling, Aké, Militão и Gravenberch — Заргане, согласно тому, кто управлял свободным клубом в матче.
- Уточнён текст раздела «Штрафы»: итоговые суммы агрегируют карточки участника за весь сезон и все соревнования; для свободного клуба карточка записывается фактически управлявшему им участнику. Сами начисления и записи карточек не изменялись.
- Проверено отображение раздела штрафов и обеих групп записей на опубликованном сайте.

## 2026-12-22 — Внесён 3-й тур национальных чемпионатов

- В фид ручных результатов добавлены восемь подтверждённых пар 3-го тура АПЛ, Ла Лиги, Лиги 1 и Серии А; сохранены точные счета и канонические названия команд из `FULL_FIXTURES`.
- В накопительные таблицы бомбардиров 3-го тура добавлены авторы 20 голов по данным пользователя. Нулевые матчи записаны только в результаты и не создают строк бомбардиров.
- Для ручных голов сохранены отдельные IDs и данные по каждому туру. Загрузка более поздних туров переносит только приращение голов текущего ручного тура, без повторного начисления накопительных голов из прошлых туров.
- При подсчёте матчей игрокам команд Никитина и Зарганы учитываются также подтверждённые ручные матчи 3-го тура; счётчик равен числу сыгранных командой матчей. Игрокам свободных клубов учитываются фактические появления и голы.
- Изменения внесены в `main`: `index.html`, `data/manual-match-results-2026-27.json` и снимки бомбардиров 3-го тура по четырём чемпионатам.
- Проверена схема фида и точное совпадение восьми пар с календарём 3-го тура; суммы голов авторов сверены со счетами (АПЛ 4, Ла Лига 1, Лига 1 9, Серия А 6). Встроенный JavaScript проверен на синтаксическую корректность.

## 2026-12-28 — Исправление падающих проверок сборки и регрессий

- Исправлена проверка сборщика кумулятивных бомбардиров: устаревший импорт удалённого `CONTROLLED_TEAM_IDS` заменён чтением актуального списка управляемых клубов из `top_scorers_round_builder.py`.
- Исправлены parsers регрессий национальных и UCL-таблиц для актуальной однострочной структуры `index.html`; UCL-harness получил требуемую заглушку рендера бомбардиров.
- В проверку UCL добавлена защита переключения `Бомбардиры` ↔ `К таблице` для сохранения обоих состояний выбранного тура.
- Данные матчей, результаты туров 2–3, карточки, localStorage, национальные лиги, эмблемы и архив не изменялись.

---

## 2026-12-28 — Исправлен логотип АПЛ

- В заголовке раздела АПЛ заменён неработающий источник Commons на официальный SVG логотип Premier League, уже использующийся в карточке главной страницы.
- Команда, результаты, таблицы, бомбардиры, штрафы и локальное хранилище не изменялись.

---

## 2026-12-28 — Карточки третьего тура национальных чемпионатов

- Добавлена идемпотентная миграция подтверждённых карточек 3-го тура: Fernando Calero и Abdoul Ouattara — Никитину; Jay Dasilva — Заргане.
- Распределение проверено по точному матчу: Málaga против Реала управляется Никитином, Ipswich против Ливерпуля — Никитином, Coventry против Манчестер Сити — Зарганой.
- Повторные кадры Jay Dasilva относятся к разным эпизодам поля: после двух ЖК он получил КК. Карточки пересчитаны как 2 ЖК и 1 КК.
- Накопительный итог после корректировки: Никитин 7 ЖК, Заргана 13 ЖК и 2 КК. Всего 20 ЖК, 2 КК, 140 грн.
- Результаты матчей, бомбардиры, UCL, archive и localStorage-других разделов не заменялись.

---

## 2026-12-28 — Результаты и бомбардиры 4-го тура национальных лиг

- По скриншотам добавлены восемь точных пар 4-го тура в фид ручных результатов и соответствующие снимки бомбардиров: АПЛ — Liverpool 1:1 Fulham, Manchester United 2:2 Manchester City; Ла Лига — Valencia 0:0 Barcelona, Real Betis 4:5 Real Madrid; Серия А — Inter 3:1 Udinese, Lazio 3:0 Milan; Лига 1 — Brest 0:3 Paris Saint-Germain, Paris FC 4:0 Lyon.
- В накопительные снимки добавлены авторы 29 голов по игровым скриншотам. В матче Real Betis — Real Madrid: Cucho Hernández (1), Troy Parrott (3), Kylian Mbappé (2), Vinícius Júnior (2), Yan Diomande (1); сумма 4:5 совпадает со счётом. Повторные загрузки защищены стабильными ID ручных матчей и отдельным блоком приращений 4-го тура; последующие туры переносят только подтверждённые голы 4-го тура.
- Исправлена прежняя трактовка эмблемы: кадр 4:5 относится к Real Betis — Real Madrid, официальной паре 4-го тура, а не к Sevilla.
- Сохранены все прежние ручные результаты и карточки. Календарь, счета и авторские голы проверены по `FULL_FIXTURES` и скриншотам; автоматические источники и данные других турниров не изменялись.

---

## 2026-12-29 — Исправление раздела «Крупные победы»

- В разделе «Крупные победы» добавлена проверка через фактическое управление матча, а не только прямое владение клубом в справочнике.
- Для Paris FC 4:0 Lyon установлен фактический порядок: Paris FC управлял ЗАРГАНА, Lyon управлял Никитин. Начисление — Никитин → Заргана, 20 грн.
- Для ранее отображённых свободных клубов сохранено правило: против команды Никитина свободный клуб за ЗАРГАНУ, против команды ЗАРГАНЫ — за Никитина.
- Исправлена фильтрация карточек крупных побед: матчи с закрепленным клубом и свободным соперником теперь попадают в раздел и журнал. Toulouse 0:5 Lyon — Заргана → Никитин 25 грн; Lille 0:4 Paris Saint-Germain — Никитин → Заргана 20 грн.
- Результат Paris FC 4:0 Lyon не менялся и не переименовывался; исправлен только расчёт и отображение управления в разделе крупных побед.
- Добавлена регрессионная проверка `tools/big-wins-regression.js` в workflow Open-Matchday.

