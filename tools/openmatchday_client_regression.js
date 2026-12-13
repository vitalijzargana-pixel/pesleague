#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const feed = JSON.parse(fs.readFileSync('data/openmatchday-results-2026-27.json', 'utf8'));
const clientSource = fs.readFileSync('openmatchday-feed-client.js', 'utf8');
const indexSource = fs.readFileSync('index.html', 'utf8');
const leagueMatch = indexSource.match(/const LEAGUES=(\{[\s\S]*?\});\s*const FULL_FIXTURES=/);
const ownerMatch = indexSource.match(/const OWNERS=(\{[\s\S]*?\});\s*\/\/ Короткие/);
assert.ok(leagueMatch && ownerMatch, 'site league/owner configuration must be readable');
const siteConfig = vm.runInNewContext('({LEAGUES:' + leagueMatch[1] + ',OWNERS:' + ownerMatch[1] + '})');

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
  const ownerTeams = Object.fromEntries(Object.entries(siteConfig.OWNERS).map(([league, teams]) =>
    [league, new Set(Object.keys(teams))]));
  const api = {
    getDb: () => db,
    save: () => { saves++; },
    matchIsManualRequired: m => !!(ownerTeams[m.league] &&
      (ownerTeams[m.league].has(m.home) || ownerTeams[m.league].has(m.away))),
    validate: m => {
      const league = siteConfig.LEAGUES[m.league];
      if (!league) throw new Error('bad league');
      if (!league.teams.includes(m.home) || !league.teams.includes(m.away)) throw new Error('bad team');
      if (!Number.isInteger(m.round) || m.round < 1 || m.round > league.rounds) throw new Error('bad round');
      if (!Number.isInteger(m.homeGoals) || !Number.isInteger(m.awayGoals) ||
          m.homeGoals < 0 || m.awayGoals < 0) throw new Error('bad score');
      if (m.home === m.away) throw new Error('same team');
      if (api.matchIsManualRequired(m) && m.source !== 'manual') throw new Error('manual-only match');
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
  assert.ok(clientSource.includes("https://raw.githubusercontent.com/vitalijzargana-pixel/pesleague/test/open-matchday-integration-2026-27/data/openmatchday-results-2026-27.json"),
    'browser client must read the moving test-branch feed, not an immutable historical snapshot');
  assert.ok(clientSource.includes("'?v=' + Date.now()") && clientSource.includes("cache: 'no-store'"),
    'feed request must bypass browser cache so scheduled feed commits become visible');

  const sample = clone(feed.matches.slice(0, 5));
  const manual = { ...sample[0], id: 'USER-MANUAL-KEEP', homeGoals: 8, awayGoals: 7, source: 'manual' };
  const oldAuto = { ...sample[1], id: 'OLD-AUTO-ID', date: '2026-01-01', homeGoals: 0, awayGoals: 0, source: 'Open-Matchday', sourceProvider: 'old-provider' };
  const legacy = { ...sample[2], homeGoals: 4, awayGoals: 4, source: 'legacy-import' };
  const penalties = { nikitin: [{ player: 'Test', yellow: 2, red: 0 }], zargana: [] };
  const ucl = { matches: [{ id: 'KEEP-UCL-ROW' }] };
  const absentFromFeed = { ...sample[4], id: 'KEEP-OLD-ROW', source: 'manual', homeGoals: 6, awayGoals: 5 };
  const initial = { season: '2026/2027', matches: [manual, oldAuto, legacy, absentFromFeed],
    penalties: clone(penalties), ucl: clone(ucl) };
  const miniFeed = { ...clone(feed), matches: sample.slice(0, 4), count: 4 };
  const h = makeHarness(miniFeed, initial);

  await new Promise(resolve => setTimeout(resolve, 40));
  assert.deepEqual(h.db.matches.find(m => m.id === 'USER-MANUAL-KEEP'), manual,
    'manual result must remain byte-for-byte unchanged');
  assert.match(h.status.textContent, /Защищено ручных записей: 1/,
    'manual protection counter must report one protected record');
  const refreshed = h.db.matches.find(m => key(m) === key(sample[1]));
  assert.equal(refreshed.homeGoals, sample[1].homeGoals, 'Open-Matchday score must refresh');
  assert.equal(refreshed.awayGoals, sample[1].awayGoals, 'Open-Matchday away score must refresh');
  assert.equal(refreshed.id, sample[1].id, 'Open-Matchday source ID must refresh');
  assert.equal(refreshed.date, sample[1].date, 'Open-Matchday date must refresh');
  assert.equal(refreshed.sourceProvider, sample[1].sourceProvider, 'Open-Matchday provider must refresh');
  assert.equal(h.db.matches.filter(m => key(m) === key(sample[1])).length, 1,
    'refresh must update the existing row, not create a duplicate');
  assert.equal(h.db.matches.find(m => key(m) === key(sample[2])).homeGoals, 4,
    'records from other sources must not be overwritten');
  assert.equal(JSON.stringify(h.db.penalties), JSON.stringify(penalties), 'penalties must be preserved');
  assert.equal(JSON.stringify(h.db.ucl), JSON.stringify(ucl), 'UCL data must be preserved');
  assert.ok(h.db.matches.some(m => m.id === 'KEEP-UCL-ROW') === false,
    'UCL sentinel is stored in the separate UCL collection, not national matches');
  assert.ok(h.db.matches.some(m => m.id === 'KEEP-OLD-ROW'),
    'national records absent from the incoming feed must never be deleted');
  assert.equal(h.saves, 1, 'one save after first successful import');
  assert.match(h.status.textContent, /добавлено 1, обновлено 1/);
  assert.match(h.status.textContent, /Других источников не затронуто: 1/);
  assert.match(h.status.textContent, /Других источников не затронуто: 1/);

  await h.handlers.click();
  assert.equal(h.saves, 1, 'identical second import must not write again');
  assert.match(h.status.textContent, /добавлено 0, обновлено 0/);
  assert.equal(h.db.matches.filter(m => key(m) === key(sample[1])).length, 1,
    'repeat import must remain duplicate-free');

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

  // Validate every club-owner exclusion using the site's live OWNERS configuration.
  for (const [league, teams] of Object.entries(siteConfig.OWNERS)) {
    const ownerTeam = Object.keys(teams)[0];
    const safeOpponent = siteConfig.LEAGUES[league].teams.find(t => t !== ownerTeam && !teams[t]);
    assert.ok(safeOpponent, 'need a non-owner opponent for ' + league);
    const base = feed.matches.find(m => m.league === league &&
      m.home !== ownerTeam && m.away !== ownerTeam &&
      !Object.keys(teams).includes(m.home) && !Object.keys(teams).includes(m.away));
    assert.ok(base, 'need a feed sample for ' + league);
    const ownerRow = { ...clone(base), id: 'OWNER-' + league, home: ownerTeam, away: safeOpponent };
    const rejectedOwner = makeHarness({ ...clone(feed), matches: [ownerRow], count: 1 },
      { season: '2026/2027', matches: [], penalties: clone(penalties), ucl: clone(ucl) });
    await new Promise(resolve => setTimeout(resolve, 40));
    assert.equal(rejectedOwner.saves, 0, league + ' owner match must be rejected');
    assert.equal(rejectedOwner.db.matches.length, 0, league + ' owner match must not mutate DB');
  }

  const uclFeed = { ...clone(feed), matches: [{ ...clone(sample[0]), league: 'Champions League' }], count: 1 };
  const rejectedUcl = makeHarness(uclFeed, { season: '2026/2027', matches: [], penalties: clone(penalties), ucl: clone(ucl) });
  await new Promise(resolve => setTimeout(resolve, 40));
  assert.equal(rejectedUcl.saves, 0, 'UCL rows must never enter the national-league importer');

  const badTeamFeed = { ...clone(feed), matches: [{ ...clone(sample[0]), home: 'Unknown FC' }], count: 1 };
  const rejectedTeam = makeHarness(badTeamFeed, { season: '2026/2027', matches: [], penalties: clone(penalties), ucl: clone(ucl) });
  await new Promise(resolve => setTimeout(resolve, 40));
  assert.equal(rejectedTeam.saves, 0, 'unknown clubs must be rejected by the actual site team lists');

  console.log(JSON.stringify({
    status: 'PASS',
    realFeedRows: feed.count,
    manualResultPreserved: true,
    OpenMatchdayRecordUpdated: true,
    updatedCounterEqualsOneForChangedExistingRecord: true,
    updatedIdDateScoreAndProviderVerified: true,
    changedRecordNotDuplicated: true,
    secondImportReportsZeroChanges: true,
    otherSourceProtected: true,
    duplicateImportIdempotent: true,
    penaltiesPreserved: true,
    UCLPreserved: true,
    invalidFeedRejectedAtomically: true,
    ownerMatchRejectedAtomically: true,
    allFourLeaguesOwnerProtectionVerifiedAgainstSiteConfig: true,
    unknownTeamRejectedAgainstSiteConfig: true,
    UCLRejectedByNationalImporter: true,
    absentFeedRowsNotDeleted: true,
    marseilleLigue1MatchImported: true
  }, null, 2));
})().catch(error => { console.error(error); process.exitCode = 1; });
