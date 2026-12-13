#!/usr/bin/env node
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const feed = JSON.parse(fs.readFileSync('data/nbbet-results-2026-27.json', 'utf8'));
const clientSource = fs.readFileSync('nbbet-feed-client.js', 'utf8');
const html = fs.readFileSync('index.html', 'utf8');
assert.ok(html.includes('<script src="nbbet-feed-client.js"></script>'), 'test branch HTML must load the client');
assert.ok(html.includes("function matchIsManualRequired(m)"), 'site manual-match guard must exist');
assert.ok(feed.matches.length >= 3, 'feed must contain at least three rows for merge tests');

const ownerTeams = {
  'EPL': new Set(['Liverpool', 'Manchester City']),
  'La Liga': new Set(['Barcelona', 'Real Madrid']),
  'Serie A': new Set(['Inter', 'Milan']),
  'Ligue 1': new Set(['Lyon', 'Paris Saint-Germain', 'Marseille'])
};
function isManual(m) {
  return !!(ownerTeams[m.league] &&
    (ownerTeams[m.league].has(m.home) || ownerTeams[m.league].has(m.away)));
}
function clone(x) { return JSON.parse(JSON.stringify(x)); }

function makeHarness(initialDb, suppliedFeed) {
  const elements = new Map();
  function el(id) {
    if (!elements.has(id)) elements.set(id, {
      id, value: id === 'filterLeague' ? 'all' : (id === 'filterSource' ? 'auto' : ''),
      style: {}, textContent: '', innerHTML: '', children: [],
      appendChild(x) { this.children.push(x); },
      addEventListener() {}
    });
    return elements.get(id);
  }
  const toolbar = el('toolbar');
  const document = {
    getElementById: el,
    querySelector(selector) { return selector === '#backup .toolbar' ? toolbar : null; },
    createElement(tag) { return { tag, addEventListener() {}, className: '', textContent: '' }; }
  };
  let saveCount = 0;
  let fetchCount = 0;
  const db = clone(initialDb);
  const context = {
    document, db,
    fetch: async () => { fetchCount++; return { ok: true, json: async () => clone(suppliedFeed) }; },
    Date, Set, String, Number, Array, Object, Error,
    owner: () => '',
    ownerClass: () => '',
    teamMark: () => '',
    safe: s => String(s),
    matchIsManualRequired: isManual,
    validate(m) {
      if (!ownerTeams[m.league]) throw new Error('bad league');
      if (!Number.isInteger(m.round) || m.round < 1) throw new Error('bad round');
      if (!Number.isInteger(m.homeGoals) || !Number.isInteger(m.awayGoals) ||
          m.homeGoals < 0 || m.awayGoals < 0) throw new Error('bad score');
      if (m.home === m.away) throw new Error('same team');
      if (isManual(m) && m.source !== 'manual') throw new Error('manual-only match');
    },
    save() { saveCount++; context.renderAllResults(); },
    renderAll() { context.renderAllResults(); },
    console
  };
  // In a browser, window properties are also global identifiers; mirror that in the VM.
  context.window = context;
  vm.runInNewContext(clientSource, context, { filename: 'nbbet-feed-client.js' });
  return { context, db, el, get saveCount() { return saveCount; }, get fetchCount() { return fetchCount; } };
}

(async () => {
  const first = clone(feed.matches[0]);
  const second = clone(feed.matches[1]);
  const third = clone(feed.matches[2]);
  const manual = { ...first, homeGoals: 7, awayGoals: 6, source: 'manual', id: 'USER-MANUAL' };
  const oldAuto = { ...second, homeGoals: 0, awayGoals: 0, source: 'NB-Bet', id: 'OLD-NB-BET' };
  const penalties = { nikitin: [{ player: 'Synthetic', yellow: 2 }], zargana: [] };
  const ucl = { matches: [{ id: 'KEEP-UCL-ROW' }] };
  const h = makeHarness({ season: '2026/2027', matches: [manual, oldAuto], penalties, ucl }, feed);
  const result = await h.context.window.nbBetSyncReady;
  assert.ok(result, 'valid feed should import: ' + h.el('backupStatus').textContent);
  assert.equal(result.added, feed.matches.length - 2);
  assert.equal(result.updated, 1);
  assert.equal(result.protectedManual, 1);
  assert.equal(h.db.matches.find(m => m.id === 'USER-MANUAL').homeGoals, 7, 'manual score must remain unchanged');
  assert.equal(h.db.matches.find(m => m.id === second.id).homeGoals, second.homeGoals, 'existing NB-Bet row should refresh');
  assert.deepEqual(h.db.penalties, penalties, 'penalties must be preserved');
  assert.deepEqual(h.db.ucl, ucl, 'UCL data must be preserved');
  assert.equal(h.saveCount, 1, 'successful merge should save once');
  assert.ok(h.el('allResults').innerHTML.includes('NB-Bet · автоматический импорт'), 'auto filter should display NB-Bet provenance');
  assert.ok(!h.el('allResults').innerHTML.includes('USER-MANUAL'), 'auto filter should not display manual rows');

  const repeat = await h.context.window.syncNBBetFeed();
  assert.equal(repeat.added, 0, 'second import must not add duplicates');
  assert.equal(repeat.updated, 0, 'second import must not rewrite unchanged NB-Bet rows');
  assert.equal(repeat.protectedManual, 1);
  assert.equal(h.saveCount, 1, 'idempotent import must not save unchanged data');

  const badFeed = clone(feed);
  badFeed.matches[badFeed.matches.length - 1].homeGoals = -1;
  const sentinel = { season: '2026/2027', matches: [{ id: 'KEEP-EXISTING', league: 'EPL',
    round: 1, home: 'Arsenal', away: 'Chelsea', homeGoals: 1, awayGoals: 0, source: 'manual' }],
    penalties: clone(penalties), ucl: clone(ucl) };
  const bad = makeHarness(sentinel, badFeed);
  const rejected = await bad.context.window.nbBetSyncReady;
  assert.equal(rejected, null, 'invalid feed must be rejected');
  assert.deepEqual(bad.db, sentinel, 'invalid feed must not partially mutate season data');
  assert.equal(bad.saveCount, 0, 'invalid feed must not save');

  const unsafeFeed = clone(feed);
  unsafeFeed.safety.manual_site_records_must_never_be_overwritten = false;
  const unsafe = makeHarness(sentinel, unsafeFeed);
  assert.equal(await unsafe.context.window.nbBetSyncReady, null, 'unsafe feed flags must be rejected');
  assert.deepEqual(unsafe.db, sentinel);
  assert.equal(unsafe.saveCount, 0);

  console.log(JSON.stringify({
    status: 'PASS',
    feedRows: feed.matches.length,
    manualRecordPreserved: true,
    NB_BetRecordUpdated: true,
    duplicateImportIdempotent: true,
    penaltiesPreserved: true,
    UCLPreserved: true,
    automaticFilterWorks: true,
    invalidFeedRejectedAtomically: true,
    unsafeFeedRejected: true
  }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
