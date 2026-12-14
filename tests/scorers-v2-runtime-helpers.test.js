'use strict';
const assert = require('node:assert/strict');
const V2 = require('../scorers-v2.js');

const teamId = V2.teamId;
const makeMatch = (overrides = {}) => {
  const match = {
    id: 'fixture-1', league: 'EPL', round: 1, home: 'Arsenal', away: 'Bournemouth',
    homeGoals: 2, awayGoals: 1,
    scorerV2: {
      schemaVersion: 2,
      fixtureId: V2.fixtureId({ round: 1, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'),
      source: 'flashscore-verified', verificationStatus: 'verified', coverage: 'full-match',
      players: [
        { playerId: 'saka-id', teamId: teamId('Arsenal', 'EPL'), player: 'Bukayo Saka',
          team: 'Arsenal', appearances: 1, goals: 2, ownGoals: 0 },
        { playerId: 'semenyo-id', teamId: teamId('Bournemouth', 'EPL'), player: 'Antoine Semenyo',
          team: 'Bournemouth', appearances: 1, goals: 1, ownGoals: 0 }
      ]
    }
  };
  return Object.assign(match, overrides);
};

// Deterministic, order-independent fixture identity; competition and round isolate keys.
assert.equal(V2.fixtureId({ round: 1, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'),
  V2.fixtureId({ round: 1, home: 'Bournemouth', away: 'Arsenal' }, 'EPL'));
assert.notEqual(V2.fixtureId({ round: 2, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'),
  V2.fixtureId({ round: 1, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'));
assert.notEqual(V2.fixtureId({ round: 1, home: 'Arsenal', away: 'Bournemouth' }, 'UCL'),
  V2.fixtureId({ round: 1, home: 'Arsenal', away: 'Bournemouth' }, 'EPL'));
assert.throws(() => V2.fixtureId({ round: 0, home: 'A', away: 'B' }, 'EPL'));
assert.equal(V2.teamId(' Arsenal  FC ', 'EPL'), V2.teamId('arsenal fc', 'EPL'));
assert.notEqual(V2.teamId('Arsenal', 'EPL'), V2.teamId('Arsenal', 'UCL'));

// Copy-only migration: preserve old records and never infer verification or player IDs.
const legacy = {
  season: '2026/2027',
  matches: [{ league: 'EPL', round: 1, home: 'Arsenal', away: 'Bournemouth',
    homeGoals: 2, awayGoals: 1, source: 'manual', statSource: 'screenshot',
    playerStats: [{ player: 'Saka', team: 'Arsenal', appearances: 1, goals: 2, playerId: 'known-id' },
      { player: 'Player B', team: 'Bournemouth', appearances: 1, goals: 1 }] }],
  ucl: { matches: [{ round: 1, home: 'Real', away: 'PSG', homeGoals: 1, awayGoals: 0,
    playerStats: [{ player: 'Player C', team: 'Real', appearances: 1, goals: 1 }] }] },
  penalties: { sample: [{ yellow: 1 }] }, unrelated: { preserve: true }
};
const original = JSON.stringify(legacy);
const migrated = V2.migrateDatabaseV1ToV2(legacy);
assert.equal(JSON.stringify(legacy), original);
assert.equal(migrated.scorerSchemaVersion, 2);
assert.equal(migrated.matches[0].scorerV2.verificationStatus, 'unverified');
assert.equal(migrated.matches[0].scorerV2.coverage, 'unknown');
assert.equal(migrated.matches[0].scorerV2.players[0].playerId, 'known-id');
assert.equal(migrated.matches[0].scorerV2.players[1].playerId, null);
assert.equal(migrated.ucl.matches[0].scorerV2.fixtureId,
  V2.fixtureId(legacy.ucl.matches[0], 'UCL'));
assert.deepEqual(migrated.penalties, legacy.penalties);
assert.deepEqual(migrated.unrelated, legacy.unrelated);
assert.deepEqual(V2.migrateDatabaseV1ToV2(migrated), migrated);

// Only complete, verified, full-match records enter official totals.
const valid = makeMatch();
assert.equal(V2.isOfficialV2Fixture(valid, 1, 'EPL'), true);
assert.equal(V2.officialScorerRows([valid], 1, 'EPL')[0].goals, 2);
assert.deepEqual(V2.officialScorerRows([valid], 0, 'EPL'), []);
assert.deepEqual(V2.officialScorerRows([Object.assign({}, valid, { homeGoals: null })], 1, 'EPL'), []);
assert.deepEqual(V2.officialScorerRows([Object.assign({}, valid, {
  scorerV2: Object.assign({}, valid.scorerV2, { verificationStatus: 'unverified' })
})], 1, 'EPL'), []);
assert.deepEqual(V2.officialScorerRows([Object.assign({}, valid, {
  scorerV2: Object.assign({}, valid.scorerV2, { coverage: 'partial' })
})], 1, 'EPL'), []);
assert.deepEqual(V2.officialScorerRows([Object.assign({}, valid, {
  scorerV2: Object.assign({}, valid.scorerV2, { source: 'legacy-unknown' })
})], 1, 'EPL'), []);

// Controlled-club fixtures cannot use the neutral Flashscore source; screenshots cover both teams.
assert.deepEqual(V2.officialScorerRows([valid], 1, 'EPL',
  { controlledTeams: ['Liverpool', 'Arsenal'] }), []);
const controlledScreenshot = makeMatch({
  scorerV2: Object.assign({}, valid.scorerV2, { source: 'screenshot' })
});
assert.equal(V2.officialScorerRows([controlledScreenshot], 1, 'EPL',
  { controlledTeams: ['Arsenal'] }).length, 2);

// Own goals reconcile the score but are excluded from the player's personal goal total.
const ownGoal = makeMatch({
  homeGoals: 2, awayGoals: 1,
  scorerV2: Object.assign({}, makeMatch().scorerV2, {
    players: [
      { playerId: 'home-scorer', teamId: teamId('Arsenal', 'EPL'), player: 'Home Scorer',
        team: 'Arsenal', appearances: 1, goals: 1, ownGoals: 0 },
      { playerId: 'away-own', teamId: teamId('Bournemouth', 'EPL'), player: 'Away Defender',
        team: 'Bournemouth', appearances: 1, goals: 0, ownGoals: 1 },
      { playerId: 'away-scorer', teamId: teamId('Bournemouth', 'EPL'), player: 'Away Scorer',
        team: 'Bournemouth', appearances: 1, goals: 1, ownGoals: 0 }
    ]
  })
});
const ownGoalRows = V2.officialScorerRows([ownGoal], 1, 'EPL');
assert.equal(ownGoalRows.length, 2);
assert.equal(ownGoalRows.find(row => row.player === 'Home Scorer').goals, 1);
assert.equal(ownGoalRows.find(row => row.player === 'Away Scorer').goals, 1);
assert.equal(ownGoalRows.some(row => row.player === 'Away Defender'), false,
  'own-goal scorer is not credited with an individual goal');

// Score mismatch, unknown club, malformed player rows and incorrect fixture keys fail closed.
const mismatch = makeMatch({ homeGoals: 3 });
assert.deepEqual(V2.officialScorerRows([mismatch], 1, 'EPL'), []);
const wrongClub = makeMatch({
  scorerV2: Object.assign({}, valid.scorerV2, {
    players: [{ playerId: 'x', teamId: teamId('Chelsea', 'EPL'), player: 'X',
      team: 'Chelsea', appearances: 1, goals: 2, ownGoals: 0 }]
  })
});
assert.deepEqual(V2.officialScorerRows([wrongClub], 1, 'EPL'), []);
const wrongKey = makeMatch({
  scorerV2: Object.assign({}, valid.scorerV2, { fixtureId: 'not-the-fixture' })
});
assert.deepEqual(V2.officialScorerRows([wrongKey], 1, 'EPL'), []);

// Duplicate fixture records are excluded entirely to prevent double counting.
assert.deepEqual(V2.officialScorerRows([valid, makeMatch({ id: 'duplicate' })], 1, 'EPL'), []);

// Legacy data remains reviewable, but appearances are not asserted as validated.
const review = V2.legacyRowsForReview(legacy.matches[0]);
assert.equal(review.length, 2);
assert.equal(review[0].status, 'legacy-review');
assert.equal(review[0].appearances, null);
assert.equal(review[0].goals, 2);

// Round N is cumulative and excludes later rounds.
const round2 = makeMatch({
  id: 'r2', round: 2,
  scorerV2: Object.assign({}, valid.scorerV2, {
    fixtureId: V2.fixtureId({ round: 2, home: 'Arsenal', away: 'Bournemouth' }, 'EPL')
  })
});
assert.equal(V2.officialScorerRows([valid, round2], 1, 'EPL')[0].goals, 2);
assert.equal(V2.officialScorerRows([valid, round2], 2, 'EPL')[0].goals, 4);

console.log('PASS: scorer v2 runtime helpers — fixture/team identity, conservative migration, round cutoffs, verified/full-match gate, controlled-club source policy, own-goal reconciliation, duplicate rejection, legacy review and official aggregation.');
