'use strict';

// Test-only migration prototype. It is intentionally not imported by index.html.
const assert = require('node:assert/strict');

function normalizeLabel(value) {
  return String(value || '').normalize('NFKC').trim().replace(/\\s+/g, ' ').toLocaleLowerCase('en');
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
