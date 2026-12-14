'use strict';

// Test-only migration prototype. It is intentionally not imported by index.html.
const assert = require('node:assert/strict');

function normalizeLabel(value) {
  return String(value || '').normalize('NFKC').trim().replace(/\s+/g, ' ').toLocaleLowerCase('en');
}
function fixtureId(match, competition) {
  const teams = [match.home, match.away].map(normalizeLabel).sort();
  return ['2026-2027', competition, Number(match.round), ...teams].join('|');
}
function teamId(team, competition) {
  return 'team|' + competition + '|' + normalizeLabel(team);
}
function migrateMatch(match, competition) {
  const migrated = JSON.parse(JSON.stringify(match));
  if (migrated.scorerV2) return migrated;
  const oldRows = Array.isArray(match.playerStats) ? match.playerStats : [];
  const source = ['screenshot', 'flashscore-verified'].includes(match.statSource)
    ? match.statSource : 'legacy-unknown';
  migrated.scorerV2 = {
    schemaVersion: 2,
    fixtureId: fixtureId(match, competition),
    source,
    verificationStatus: 'unverified',
    coverage: 'unknown',
    players: oldRows.map(row => ({
      playerId: typeof row.playerId === 'string' && row.playerId.trim() ? row.playerId : null,
      teamId: teamId(row.team, competition),
      player: row.player,
      team: row.team,
      appearances: row.appearances,
      goals: row.goals,
      ownGoals: Number.isInteger(row.ownGoals) ? row.ownGoals : 0
    }))
  };
  return migrated;
}
function migrateDatabaseV1ToV2(input) {
  const output = JSON.parse(JSON.stringify(input));
  output.scorerSchemaVersion = 2;
  output.matches = (output.matches || []).map(m => migrateMatch(m, m.league));
  if (output.ucl && Array.isArray(output.ucl.matches)) {
    output.ucl.matches = output.ucl.matches.map(m => migrateMatch(m, 'UCL'));
  }
  return output;
}

// Representative legacy database: manual and automatic results, scorer rows,
// UCL, penalties, unrelated fields and a pre-existing stable ID.
const legacy = {
  season: '2026/2027',
  matches: [
    { id: 'm-1', league: 'EPL', round: 15, home: 'Arsenal', away: 'Bournemouth',
      homeGoals: 4, awayGoals: 1, source: 'Open-Matchday', customNote: 'keep',
      statSource: 'flashscore-verified',
      playerStats: [
        { player: 'Bukayo Saka', team: 'Arsenal', appearances: 1, goals: 2, playerId: 'fs-player-1' },
        { player: 'Antoine Semenyo', team: 'Bournemouth', appearances: 1, goals: 1 }
      ] },
    { id: 'm-2', league: 'EPL', round: 15, home: 'Manchester City', away: 'Liverpool',
      homeGoals: 2, awayGoals: 1, source: 'manual',
      statSource: 'screenshot',
      playerStats: [{ player: 'Erling Haaland', team: 'Manchester City', appearances: 1, goals: 1 }] },
    { id: 'm-3', league: 'La Liga', round: 15, home: 'Osasuna', away: 'Elche',
      homeGoals: 2, awayGoals: 0, source: 'Open-Matchday', playerStats: [] }
  ],
  ucl: { matches: [{ id: 'u-1', round: 1, home: 'Реал', away: 'ПСЖ',
    homeGoals: 1, awayGoals: 0, source: 'manual', statSource: 'screenshot',
    playerStats: [{ player: 'Игрок', team: 'Реал', appearances: 1, goals: 1 }] }] },
  penalties: { nikitin: [{ player: 'N', yellow: 2, red: 0 }], zargana: [{ player: 'Z', yellow: 1, red: 1 }] },
  unrelated: { keep: true }
};

const before = JSON.stringify(legacy);
const migrated = migrateDatabaseV1ToV2(legacy);
assert.equal(JSON.stringify(legacy), before, 'migration must not mutate input');
assert.equal(migrated.scorerSchemaVersion, 2);
assert.equal(migrated.matches.length, 3);
assert.equal(migrated.matches[0].scorerV2.schemaVersion, 2);
assert.equal(migrated.matches[0].scorerV2.source, 'flashscore-verified');
assert.equal(migrated.matches[0].scorerV2.verificationStatus, 'unverified',
  'old source label alone must not imply full verification');
assert.equal(migrated.matches[0].scorerV2.coverage, 'unknown');
assert.equal(migrated.matches[0].scorerV2.players[0].playerId, 'fs-player-1');
assert.equal(migrated.matches[0].scorerV2.players[1].playerId, null,
  'never invent player IDs from display names');
assert.equal(migrated.matches[0].scorerV2.players[0].teamId, teamId('Arsenal', 'EPL'));
assert.equal(migrated.matches[1].scorerV2.source, 'screenshot');
assert.equal(migrated.matches[1].source, 'manual');
assert.equal(migrated.matches[0].customNote, 'keep');
assert.deepEqual(migrated.penalties, legacy.penalties);
assert.deepEqual(migrated.ucl.matches[0].scorerV2.players[0].teamId, teamId('Реал', 'UCL'));
assert.equal(migrated.ucl.matches[0].scorerV2.fixtureId, fixtureId(legacy.ucl.matches[0], 'UCL'));

// Deterministic fixture IDs are order-independent, while round/competition matter.
assert.equal(
  fixtureId({ round: 15, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'),
  fixtureId({ round: 15, home: 'Bournemouth', away: 'Arsenal' }, 'EPL')
);
assert.notEqual(
  fixtureId({ round: 15, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'),
  fixtureId({ round: 14, home: 'Arsenal', away: 'Bournemouth' }, 'EPL')
);

// Idempotence: already migrated records are not wrapped or rewritten.
const twice = migrateDatabaseV1ToV2(migrated);
assert.deepEqual(twice, migrated);

// Repeated migration preserves score, match identity, cards and source fields.
assert.deepEqual(
  migrated.matches.map(({ id, homeGoals, awayGoals, source }) => ({ id, homeGoals, awayGoals, source })),
  legacy.matches.map(({ id, homeGoals, awayGoals, source }) => ({ id, homeGoals, awayGoals, source }))
);
console.log('PASS: copy-only migration, v2 envelope, conservative legacy status, stable-ID policy, team IDs, deterministic fixtures, UCL separation, idempotence, and preservation of results/cards.');


// Round-cutoff contract for the v2 scorer snapshot. A selected round may be
// viewed while unfinished, but only saved, completed, fully verified fixtures
// contribute to cumulative totals. This is test-only; the site renderer is v1.
function scorerV2Snapshot(matches, selectedRound) {
  const totals = new Map();
  matches.filter(m =>
    Number.isInteger(m.round) && m.round >= 1 && m.round <= selectedRound &&
    Number.isInteger(m.homeGoals) && Number.isInteger(m.awayGoals) &&
    m.scorerV2 && m.scorerV2.verificationStatus === 'verified' &&
    m.scorerV2.coverage === 'full-match'
  ).forEach(m => m.scorerV2.players.forEach(p => {
    const key = p.playerId || (p.teamId + '|' + p.player);
    if (!totals.has(key)) totals.set(key, { player: p.player, goals: 0, appearances: 0 });
    totals.get(key).goals += p.goals;
    totals.get(key).appearances += p.appearances;
  }));
  return [...totals.values()];
}
const verifiedMatch = (id, round, goals, score = [1, 0]) => ({
  id, league: 'EPL', round, home: 'Arsenal', away: 'Bournemouth',
  homeGoals: score[0], awayGoals: score[1],
  scorerV2: { schemaVersion: 2, verificationStatus: 'verified', coverage: 'full-match',
    players: [{ playerId: 'player-saka', teamId: teamId('Arsenal', 'EPL'),
      player: 'Bukayo Saka', appearances: 1, goals }] }
});
const cutoffMatches = [
  verifiedMatch('r1', 1, 1),
  { ...verifiedMatch('r2-pending', 2, 3), homeGoals: null, awayGoals: null },
  verifiedMatch('r3', 3, 2),
  { ...verifiedMatch('r1-unverified', 1, 7), scorerV2: { schemaVersion: 2, verificationStatus: 'unverified', coverage: 'full-match', players: [{ playerId: 'unknown', teamId: teamId('Arsenal', 'EPL'), player: 'Unknown', appearances: 1, goals: 7 }] } },
  { ...verifiedMatch('r1-partial', 1, 8), scorerV2: { schemaVersion: 2, verificationStatus: 'verified', coverage: 'partial', players: [{ playerId: 'partial', teamId: teamId('Arsenal', 'EPL'), player: 'Partial', appearances: 1, goals: 8 }] } }
];
assert.deepEqual(scorerV2Snapshot(cutoffMatches, 1).map(x => x.goals), [1]);
assert.deepEqual(scorerV2Snapshot(cutoffMatches, 2).map(x => x.goals), [1],
  'an unfinished selected round is viewable but contributes no goals');
assert.deepEqual(scorerV2Snapshot(cutoffMatches, 3).map(x => x.goals), [3],
  'round 3 cumulative snapshot includes completed rounds 1 and 3 only');
assert.deepEqual(scorerV2Snapshot(cutoffMatches, 2), scorerV2Snapshot(cutoffMatches, 1));
assert.deepEqual(scorerV2Snapshot(cutoffMatches, 3).map(x => x.player), ['Bukayo Saka'],
  'unverified or partial-coverage fixtures must never enter cumulative totals');

// The current site backup is JSON.stringify(db, null, 2). Its importer upserts
// domestic fixtures by league/round/home/away and protects existing manual
// results from non-manual backup rows. Exercise those semantics without
// touching live localStorage or changing the site importer.
function backupExport(db) { return JSON.stringify(db, null, 2); }
function backupImportMerge(current, incoming) {
  const out = JSON.parse(JSON.stringify(current));
  for (const match of incoming.matches) {
    const old = out.matches.find(x => x.league === match.league &&
      x.round === match.round && x.home === match.home && x.away === match.away);
    if (!old) out.matches.push(match);
    else if (old.source !== 'manual') Object.assign(old, match);
  }
  if (incoming.ucl) {
    for (const match of incoming.ucl.matches) {
      const old = out.ucl.matches.find(x => x.round === match.round &&
        x.home === match.home && x.away === match.away);
      if (!old) out.ucl.matches.push(match);
      else if (!(old.source === 'manual' && match.source !== 'manual')) Object.assign(old, match);
    }
  }
  if (incoming.penalties) out.penalties = JSON.parse(JSON.stringify(incoming.penalties));
  return out;
}
const backupSource = JSON.parse(JSON.stringify(migrated));
backupSource.matches[0].scorerV2.verificationStatus = 'verified';
backupSource.matches[0].scorerV2.coverage = 'full-match';
const exported = backupExport(backupSource);
const parsedBackup = JSON.parse(exported);
assert.deepEqual(parsedBackup, backupSource, 'JSON backup round-trip preserves the complete database');
assert.deepEqual(parsedBackup.matches[0].playerStats, backupSource.matches[0].playerStats);
assert.deepEqual(parsedBackup.matches[0].scorerV2, backupSource.matches[0].scorerV2);
assert.deepEqual(parsedBackup.ucl, backupSource.ucl);
assert.deepEqual(parsedBackup.penalties, backupSource.penalties);

const localManual = JSON.parse(JSON.stringify(backupSource));
localManual.matches[1].homeGoals = 9;
localManual.matches[1].scorerV2 = {
  schemaVersion: 2, fixtureId: 'local-manual-preserved',
  verificationStatus: 'verified', coverage: 'full-match', players: []
};
const mergedOnce = backupImportMerge(localManual, parsedBackup);
const mergedTwice = backupImportMerge(mergedOnce, parsedBackup);
assert.equal(mergedOnce.matches.length, backupSource.matches.length,
  'import must upsert an existing fixture rather than append a duplicate');
assert.deepEqual(mergedTwice, mergedOnce,
  'repeated import of the same backup must be idempotent');
assert.equal(mergedOnce.matches[1].homeGoals, 9,
  'an existing manual result remains protected from a backup non-manual row');
assert.equal(mergedOnce.matches[1].scorerV2.fixtureId, 'local-manual-preserved');
assert.deepEqual(mergedOnce.penalties, parsedBackup.penalties);
assert.deepEqual(mergedOnce.ucl, parsedBackup.ucl);
console.log('PASS: selected-round cumulative cutoff, unfinished-round exclusion, completed-round inclusion, JSON backup round-trip, v1/v2 scorer preservation, UCL/penalty preservation, manual-result protection, and repeated-import idempotence.');


// Legacy visibility policy proposal:
// - keep migrated v1 rows inspectable in a clearly provisional review list;
// - do not include them in official v2 totals until the whole fixture is
// reverified and marked verified/full-match;
// - once verified, count the v2 fixture contribution exactly once.
function legacyRowsForReview(match) {
  return (Array.isArray(match.playerStats) ? match.playerStats : []).map(p => ({
    player: p.player, team: p.team, goals: p.goals,
    appearances: null, status: 'legacy-review'
  }));
}
function officialV2ScorerRows(matches, maxRound) {
  const totals = new Map();
  matches.filter(m => Number.isInteger(m.round) && m.round >= 1 &&
    m.round <= maxRound && Number.isInteger(m.homeGoals) &&
    Number.isInteger(m.awayGoals) && m.scorerV2 &&
    m.scorerV2.verificationStatus === 'verified' &&
    m.scorerV2.coverage === 'full-match'
  ).forEach(m => m.scorerV2.players.forEach(p => {
    const key = p.playerId || (p.teamId + '|' + p.player);
    if (!totals.has(key)) totals.set(key, { player: p.player, team: p.team, goals: 0 });
    totals.get(key).goals += p.goals;
  }));
  return [...totals.values()];
}
const legacyManual = migrated.matches[1];
const legacyReview = legacyRowsForReview(legacyManual);
assert.equal(legacyReview.length, 1);
assert.equal(legacyReview[0].status, 'legacy-review');
assert.equal(legacyReview[0].appearances, null,
  'unverified legacy appearances are not presented as validated games');
assert.equal(legacyReview[0].goals, 1,
  'legacy goal data remains inspectable and is not silently discarded');
assert.deepEqual(officialV2ScorerRows([legacyManual], 15), [],
  'legacy rows do not enter official v2 totals before verification');

const reverifiedManual = JSON.parse(JSON.stringify(legacyManual));
reverifiedManual.scorerV2.verificationStatus = 'verified';
reverifiedManual.scorerV2.coverage = 'full-match';
reverifiedManual.scorerV2.players = [{ playerId: 'verified-haaland',
  teamId: teamId('Manchester City', 'EPL'), player: 'Erling Haaland',
  team: 'Manchester City', appearances: 1, goals: 1, ownGoals: 0 }];
assert.deepEqual(officialV2ScorerRows([reverifiedManual], 15).map(x => x.goals), [1]);
assert.equal(legacyRowsForReview(reverifiedManual).length, 1,
  'v1 data remains preserved for audit after v2 verification');
console.log('PASS: legacy visibility proposal preserves review access, withholds unverified appearances and excludes legacy rows from official v2 totals until full-fixture verification.');
