/* NB-Bet automatic feed client. Loaded after the core PESLEAGUE app. */
(function () {
  const FEED_URL = 'data/nbbet-results-2026-27.json';
  const SOURCE = 'NB-Bet';

  function setStatus(message, error) {
    const box = document.getElementById('backupStatus');
    if (!box) return;
    box.textContent = message;
    box.style.color = error ? '#ff9b9b' : '';
  }

  // Render source provenance accurately and make the "automatic" filter include NB-Bet.
  window.renderMatch = function (m) {
    const o1 = owner(m.league, m.home), o2 = owner(m.league, m.away);
    const sourceLabel = m.source === 'manual' ? 'Ручной ввод' :
      (m.source === SOURCE ? 'NB-Bet · автоматический импорт' : String(m.source || 'Импорт'));
    return `<div class="match ${m.homeGoals-m.awayGoals>=4&&o1?'bigwin':''} ${m.awayGoals-m.homeGoals>=4&&o2?'bigwin':''}"><div class="club">${teamMark(m.home)}<span class="teamname ${ownerClass(o1)}" title="${safe(m.home)}">${safe(m.home)}</span></div><div class="score">${m.homeGoals} : ${m.awayGoals}</div><div class="club right"><span class="teamname ${ownerClass(o2)}" title="${safe(m.away)}">${safe(m.away)}</span>${teamMark(m.away)}</div><small style="grid-column:1/-1;text-align:center">Тур ${m.round} · ${safe(sourceLabel)} · ${safe(m.id)}</small></div>`;
  };

  window.renderAllResults = function () {
    const league = document.getElementById('filterLeague').value;
    const source = document.getElementById('filterSource').value;
    const rows = db.matches.filter(m =>
      (league === 'all' || m.league === league) &&
      (source === 'all' || (source === 'manual' ? m.source === 'manual' : m.source !== 'manual'))
    ).sort((a,b) => a.league.localeCompare(b.league) || a.round-b.round);
    document.getElementById('allResults').innerHTML = rows.length
      ? rows.map(renderMatch).join('')
      : '<div class="empty">Пока нет результатов.</div>';
  };

  async function syncNBBetFeed() {
    try {
      setStatus('Проверяю обновления NB-Bet…');
      const response = await fetch(FEED_URL + '?v=' + Date.now(), { cache: 'no-store' });
      if (!response.ok) throw new Error('Фид недоступен: HTTP ' + response.status);
      const feed = await response.json();
      if (feed.schema !== 'pesleague-nbbet-feed-v1' || feed.season !== '2026/2027' ||
          feed.source !== SOURCE || !Array.isArray(feed.matches) ||
          feed.safety?.only_finished_status_3 !== true ||
          feed.safety?.round_mapping_required !== true ||
          feed.safety?.owner_matches_excluded !== true ||
          feed.safety?.marseille_matches_excluded !== true ||
          feed.safety?.ucl_excluded_until_custom_schedule_mapping !== true ||
          feed.safety?.manual_site_records_must_never_be_overwritten !== true) {
        throw new Error('Проверка структуры и правил безопасности NB-Bet не пройдена');
      }

      // Validate the entire feed before touching the in-memory season database.
      // A malformed later row must never leave a partially applied import.
      const candidates = [];
      const seen = new Set();
      const identities = new Set();
      const roundSlots = new Set();
      for (const incoming of feed.matches) {
        if (!incoming || incoming.source !== SOURCE || !incoming.sourceEventId) {
          throw new Error('В фиде обнаружена запись без корректного источника или ID');
        }
        const eventId = String(incoming.sourceEventId);
        if (seen.has(eventId)) throw new Error('Повторяющийся ID события NB-Bet: ' + eventId);
        seen.add(eventId);
        validate(incoming);
        if (matchIsManualRequired(incoming)) {
          throw new Error('Фид содержит матч, который должен вноситься вручную');
        }
        const identity = [incoming.league, incoming.round, incoming.home, incoming.away].join('|');
        if (identities.has(identity)) throw new Error('Повторяющийся матч в фиде: ' + identity);
        identities.add(identity);
        for (const team of [incoming.home, incoming.away]) {
          const slot = [incoming.league, incoming.round, team].join('|');
          if (roundSlots.has(slot)) throw new Error('Команда указана дважды в одном туре: ' + slot);
          roundSlots.add(slot);
        }
        candidates.push(incoming);
      }

      let added = 0, updated = 0, protectedManual = 0, unchanged = 0;
      for (const incoming of candidates) {
        const old = db.matches.find(x => x.league === incoming.league &&
          x.round === incoming.round && x.home === incoming.home && x.away === incoming.away);
        if (!old) {
          db.matches.push(incoming);
          added++;
        } else if (old.source === 'manual') {
          protectedManual++;
        } else if (old.source === SOURCE &&
          old.homeGoals === incoming.homeGoals && old.awayGoals === incoming.awayGoals) {
          unchanged++;
        } else {
          Object.assign(old, incoming);
          updated++;
        }
      }
      if (added || updated) save();
      else renderAll();
      const generated = feed.generated_at ? new Date(feed.generated_at).toLocaleString('ru-RU') : 'не указано';
      setStatus('NB-Bet обновлён: добавлено ' + added + ', обновлено ' + updated +
        ', защищено ручных результатов ' + protectedManual + ', без изменений ' + unchanged +
        '. Данные фида: ' + generated + '.');
      return { added, updated, protectedManual, unchanged };
    } catch (error) {
      setStatus('Автообновление NB-Bet: ' + (error.message || error), true);
      return null;
    }
  }

  // Expose a manual retry and run once on each page opening.
  window.syncNBBetFeed = syncNBBetFeed;
  const toolbar = document.querySelector('#backup .toolbar');
  if (toolbar && !document.getElementById('syncNBBetBtn')) {
    const button = document.createElement('button');
    button.id = 'syncNBBetBtn';
    button.className = 'btn primary';
    button.textContent = 'Обновить результаты NB-Bet';
    button.addEventListener('click', syncNBBetFeed);
    toolbar.appendChild(button);
  }
  window.nbBetSyncReady = syncNBBetFeed();
})();