#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const feed = JSON.parse(fs.readFileSync('data/openmatchday-results-2026-27.json', 'utf8'));
const clientSource = fs.readFileSync('openmatchday-feed-client.js', 'utf8');

function clone(value) { return JSON.parse(JSON.stringify(value)); }
function key(m) { return [m.league, m.round, m.home, m.away].join('|'); }

function makeHarness(suppliedFeed, initialDb) {
  const handlers = {};
  const button = { disabled: false, textContent: 'Обновить результаты Open-Matchday',
    addEventListener(type, fn) { handlers[type] = fn; } };
  const status = { textContent: '', style: {} };
  const document = {
    getElementById(id) {
      if (id === 'openMatchdaySyncBtn') return button;
      if (id === 'openMatchdayStatus') return status;
      return null;
    }
  };
  const db = clone(initialDb);
  let saves = 0;
  const ownerTeams = {
    'EPL': new Set(['Liverpool', 'Manchester City']),
    'La Liga': new Set(['Barcelona', 'Real Madrid']),
    'Serie A': new Set(['Inter', 'Milan']),
    'Ligue 1': new Set(['Lyon', 'Paris Saint-Germain'])
  };
  const api = {
    getDb: () => db,
    save: () => { saves++; },
    matchIsManualRequired: m => !!(ownerTeams[m.league] &&
      (ownerTeams[m.league].has(m.home) || ownerTeams[m.league].has(m.away))),
    validate: m => {
      if (!['EPL', 'La Liga', 'Serie A', 'Ligue 1'].includes(m.league)) throw new Error('bad league');
      if (!Number.isInteger(m.round) || m.round < 1) throw new Error('bad round');
      if (!Number.isInteger(m.homeGoals) || !Number.isInteger(m.awayGoals) ||
          m.homeGoals < 0 || m.awayGoals < 0) throw new Error('bad score');
      if (m.home === m.away) throw new Error('same team');
      if (api.matchIsManualRequired(m)) throw new Error('manual-only match');
    }
  };
  const context = {
    document, window: { pesleagueOpenMatchdayAPI: api },
    fetch: async () => ({ ok: true, json: async () => clone(suppliedFeed) }),
    Date, Set, String, Number, Array, Object, Error, console
  };
  vm.runInNewContext(clientSource, context, { filename: 'openmatchday-feed-client.js' });
  return { db, button, status, handlers, get saves() { return saves; } };
}

(async () => {
  assert.equal(feed.schema, 'pesleague-open-matchday-feed-v1');
  assert.equal(feed.source, 'Open-Matchday');
  assert.ok(feed.matches.length > 0);

  const sample = clone(feed.matches.slice(0, 4));
  const manual = { ...sample[0], id: 'USER-MANUAL-KEEP', homeGoals: 8, awayGoals: 7, source: 'manual' };
  const oldAuto = { ...sample[1], homeGoals: 0, awayGoals: 0, source: 'Open-Matchday' };
  const legacy = { ...sample[2], homeGoals: 4, awayGoals: 4, source: 'legacy-import' };
  const penalties = { nikitin: [{ player: 'Test', yellow: 2, red: 0 }], zargana: [] };
  const ucl = { matches: [{ id: 'KEEP-UCL-ROW' }] };
  const initial = { season: '2026/2027', matches: [manual, oldAuto, legacy],
    penalties: clone(penalties), ucl: clone(ucl) };
  const miniFeed = { ...clone(feed), matches: sample, count: sample.length };
  const h = makeHarness(miniFeed, initial);

  await new Promise(resolve => setTimeout(resolve, 40));
  assert.equal(h.db.matches.find(m => m.id === 'USER-MANUAL-KEEP').homeGoals, 8,
    'manual result must never be overwritten');
  const refreshed = h.db.matches.find(m => key(m) === key(sample[1]));
  assert.equal(refreshed.homeGoals, sample[1].homeGoals, 'Open-Matchday row must refresh');
  assert.equal(h.db.matches.find(m => key(m) === key(sample[2])).homeGoals, 4,
    'records from other sources must not be overwritten');
  assert.equal(JSON.stringify(h.db.penalties), JSON.stringify(penalties), 'penalties must be preserved');
  assert.equal(JSON.stringify(h.db.ucl), JSON.stringify(ucl), 'UCL data must be preserved');
  assert.equal(h.saves, 1, 'one save after first successful import');
  assert.match(h.status.textContent, /добавлено 1, обновлено 1/);
  assert.match(h.status.textContent, /Других источников не затронуто: 1/);

  await h.handlers.click();
  assert.equal(h.saves, 1, 'identical second import must not write again');

  const sentinel = { season: '2026/2027', matches: [manual], penalties: clone(penalties), ucl: clone(ucl) };
  const badFeed = clone(miniFeed);
  badFeed.matches[1].homeGoals = -1;
  const bad = makeHarness(badFeed, sentinel);
  await new Promise(resolve => setTimeout(resolve, 40));
  assert.equal(bad.saves, 0, 'invalid feed must not save');
  assert.equal(JSON.stringify(bad.db), JSON.stringify(sentinel), 'invalid feed must not partially mutate DB');
  assert.match(bad.status.textContent, /не выполнен/);

  const ownerFeed = clone(miniFeed);
  ownerFeed.matches[0].home = 'Liverpool';
  const owner = makeHarness(ownerFeed, sentinel);
  await new Promise(resolve => setTimeout(resolve, 40));
  assert.equal(owner.saves, 0, 'manual-only owner match must be rejected');
  assert.equal(JSON.stringify(owner.db), JSON.stringify(sentinel), 'owner match rejection must be atomic');

  const marseilleBase = feed.matches.find(m => m.league === 'Ligue 1' &&
    !['Lyon', 'Paris Saint-Germain'].includes(m.home) &&
    !['Lyon', 'Paris Saint-Germain'].includes(m.away));
  assert.ok(marseilleBase, 'need a non-owner Ligue 1 opponent for Marseille test');
  const marseilleRow = { ...clone(marseilleBase), id: 'TEST-MARSEILLE-LIGUE1', home: 'Marseille' };
  const marseilleFeed = { ...clone(feed), matches: [marseilleRow], count: 1 };
  const marseille = makeHarness(marseilleFeed, { season: '2026/2027', matches: [], penalties: clone(penalties), ucl: clone(ucl) });
  await new Promise(resolve => setTimeout(resolve, 40));
  assert.equal(marseille.saves, 1, 'Marseille Ligue 1 match must be imported');
  assert.ok(marseille.db.matches.some(m => m.id === 'TEST-MARSEILLE-LIGUE1'),
    'Marseille Ligue 1 result must be present after import');

  console.log(JSON.stringify({
    status: 'PASS',
    realFeedRows: feed.count,
    manualResultPreserved: true,
    OpenMatchdayRecordUpdated: true,
    otherSourceProtected: true,
    duplicateImportIdempotent: true,
    penaltiesPreserved: true,
    UCLPreserved: true,
    invalidFeedRejectedAtomically: true,
    ownerMatchRejectedAtomically: true,
    marseilleLigue1MatchImported: true
  }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
