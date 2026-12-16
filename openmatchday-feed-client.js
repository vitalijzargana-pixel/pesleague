(() => {
  'use strict';

  const FEED_URL = 'https://raw.githubusercontent.com/vitalijzargana-pixel/pesleague/test/open-matchday-integration-2026-27/data/openmatchday-results-2026-27.json';
  const EXPECTED_SCHEMA = 'pesleague-open-matchday-feed-v1';
  const EXPECTED_SEASON = '2026/2027';
  const EXPECTED_SOURCE = 'Open-Matchday';
  const REQUIRED_SAFETY = [
    'only_finished_matches',
    'official_round_number_required',
    'owner_matches_excluded',
    'ucl_excluded',
    'manual_site_records_must_never_be_overwritten',
    'unknown_teams_rejected',
    'duplicate_matches_rejected'
  ];

  const button = document.getElementById('openMatchdaySyncBtn');
  const status = document.getElementById('openMatchdayStatus');
  if (!button || !status) return;

  function show(message, isError = false) {
    status.textContent = message;
    status.style.color = isError ? '#ff8d8d' : '';
  }

  function matchKey(match) {
    return [match.league, match.round, match.home, match.away].join('|');
  }

  function validateFeed(feed, api) {
    if (!feed || feed.schema !== EXPECTED_SCHEMA) throw new Error('Неизвестный формат фида.');
    if (feed.season !== EXPECTED_SEASON || feed.source !== EXPECTED_SOURCE) {
      throw new Error('Не совпадают сезон или источник данных.');
    }
    if (!Array.isArray(feed.matches) || !Number.isInteger(feed.count) || feed.count !== feed.matches.length) {
      throw new Error('Повреждён список матчей или неверно указано количество.');
    }
    if (!feed.safety || REQUIRED_SAFETY.some(flag => feed.safety[flag] !== true)) {
      throw new Error('Фид не прошёл обязательные проверки безопасности.');
    }

    const ids = new Set();
    const keys = new Set();
    const teamRounds = new Set();
    const clean = [];

    for (const raw of feed.matches) {
      const match = {
        id: String(raw.id || ''),
        league: String(raw.league || ''),
        round: Number(raw.round),
        date: String(raw.date || ''),
        home: String(raw.home || ''),
        away: String(raw.away || ''),
        homeGoals: Number(raw.homeGoals),
        awayGoals: Number(raw.awayGoals),
        source: String(raw.source || ''),
        sourceProvider: String(raw.sourceProvider || '')
      };
      if (!match.id || match.source !== EXPECTED_SOURCE) throw new Error('У матча отсутствует ID или неверный источник.');
      if (ids.has(match.id)) throw new Error('В фиде обнаружен повторяющийся ID матча.');
      ids.add(match.id);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(match.date) || Number.isNaN(Date.parse(match.date))) {
        throw new Error('Некорректная дата матча: ' + match.id);
      }
      if (!Number.isInteger(match.round) || !Number.isInteger(match.homeGoals) ||
          !Number.isInteger(match.awayGoals) || match.homeGoals < 0 || match.awayGoals < 0) {
        throw new Error('Некорректный тур или счёт: ' + match.id);
      }
      if (!match.home || !match.away || match.home === match.away) {
        throw new Error('Некорректные команды: ' + match.id);
      }
      const key = matchKey(match);
      if (keys.has(key)) throw new Error('Повтор матча в одном туре: ' + key);
      keys.add(key);
      for (const team of [match.home, match.away]) {
        const teamRound = match.league + '|' + match.round + '|' + team;
        if (teamRounds.has(teamRound)) throw new Error('Команда указана дважды в одном туре: ' + teamRound);
        teamRounds.add(teamRound);
      }
      if (api.matchIsManualRequired(match)) {
        throw new Error('Фид содержит матч команды, который должен вноситься вручную: ' + match.home + ' — ' + match.away);
      }
      api.validate(match);
      clean.push(match);
    }
    return clean;
  }

  async function sync() {
    if (button.disabled) return;
    const api = window.pesleagueOpenMatchdayAPI;
    if (!api || typeof api.getDb !== 'function' || typeof api.save !== 'function') {
      show('Импорт пока недоступен: не загружен модуль PESLEAGUE.', true);
      return;
    }

    button.disabled = true;
    const oldText = button.textContent;
    button.textContent = 'Обновление…';
    show('Получаю свежий фид Open-Matchday…');

    try {
      const response = await fetch(FEED_URL + '?v=' + Date.now(), { cache: 'no-store' });
      if (!response.ok) throw new Error('Источник недоступен (HTTP ' + response.status + ').');
      const feed = await response.json();
      const incoming = validateFeed(feed, api);
      const db = api.getDb();
      if (!db || db.season !== EXPECTED_SEASON || !Array.isArray(db.matches)) {
        throw new Error('Не найдена база сезона 2026/2027.');
      }

      // All incoming rows are validated before the first mutation.
      let added = 0, updated = 0, protectedManual = 0, protectedOtherSource = 0;
      let changed = false;

      for (const match of incoming) {
        const existing = db.matches.find(item => matchKey(item) === matchKey(match));
        if (!existing) {
          db.matches.push(match);
          added++;
          changed = true;
        } else if (existing.source === 'manual') {
          protectedManual++;
        } else if (existing.source === EXPECTED_SOURCE) {
          const fields = ['id', 'date', 'homeGoals', 'awayGoals', 'sourceProvider'];
          const differs = fields.some(field => existing[field] !== match[field]);
          if (differs) {
            Object.assign(existing, match);
            updated++;
            changed = true;
          }
        } else {
          // Do not overwrite records from any other source.
          protectedOtherSource++;
        }
      }

      if (changed) { api.save(); if (typeof api.refresh === 'function') api.refresh(); }
      const generated = feed.generated_at ? new Date(feed.generated_at).toLocaleString('ru-RU') : 'не указано';
      show('Open-Matchday обновлён: добавлено ' + added + ', обновлено ' + updated +
        '. Защищено ручных записей: ' + protectedManual +
        '. Других источников не затронуто: ' + protectedOtherSource +
        '. Матчей в фиде: ' + incoming.length +
        '. Фид сформирован: ' + generated + '.');
    } catch (error) {
      show('Импорт Open-Matchday не выполнен: ' + (error && error.message ? error.message : String(error)), true);
    } finally {
      button.disabled = false;
      button.textContent = oldText;
    }
  }

  button.addEventListener('click', sync);
  // Daily feed is refreshed by GitHub Actions; each page visit picks up the latest version.
  sync();
})();
