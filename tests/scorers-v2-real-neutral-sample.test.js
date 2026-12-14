'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const zlib = require('node:zlib');
const V2 = require('../scorers-v2.js');

// Diagnostic sample is candidate evidence, NOT production-approved data.
// Synthetic verification gates below exist only on disposable test copies.
const encoded = fs.readFileSync('tests/fixtures/neutral-domestic-scorers-2026-27.json.gz.b64', 'utf8').trim();
const fixture = JSON.parse(zlib.gunzipSync(Buffer.from(encoded, 'base64')).toString('utf8'));
assert.equal(fixture.matches.length, 5);
assert.equal(fixture.matches.reduce((n, m) => n + m.playerStats.length, 0), 208);

const expected = [
  ['EPL', 15, 'Arsenal', 'Bournemouth', 4, 1],
  ['EPL', 14, 'Tottenham Hotspur', 'Arsenal', 1, 1],
  ['La Liga', 15, 'Osasuna', 'Elche', 2, 0],
  ['Serie A', 14, 'Napoli', 'Lecce', 0, 1],
  ['Ligue 1', 13, 'Marseille', 'Nice', 1, 0]
];
const actual = fixture.matches.map(m => [m.league, m.round, m.home, m.away, m.homeGoals, m.awayGoals]);
assert.deepEqual(actual, expected, 'fixture identities and scores must match the reviewed sample');

const prepared = fixture.matches.map(m => ({
  ...m,
  scorerV2: {
    schemaVersion: 2,
    fixtureId: V2.fixtureId(m, m.league),
    source: m.statSource,
    verificationStatus: 'verified',
    coverage: 'full-match',
    players: m.playerStats.map(p => ({
      playerId: p.playerId,
      teamId: V2.teamId(p.team, m.league),
      player: p.player,
      team: p.team,
      appearances: p.appearances,
      goals: p.goals,
      ownGoals: p.ownGoals
    }))
  }
}));

for (const m of prepared) {
  assert.equal(m.statSource, 'flashscore-verified');
  assert.equal(V2.isOfficialV2Fixture(m, m.round, m.league), true,
    m.league + ' R' + m.round + ' ' + m.home + '–' + m.away + ' must reconcile');
}
const grouped = new Map();
for (const m of prepared) {
  if (!grouped.has(m.league)) grouped.set(m.league, []);
  grouped.get(m.league).push(m);
}
const leaderboard = [];
for (const [league, matches] of grouped) {
  leaderboard.push(...V2.officialScorerRows(matches, 15, league));
}
assert.equal(prepared.length, 5);
assert.equal(prepared.reduce((n, m) => n + m.scorerV2.players.length, 0), 208);
assert.equal(prepared.reduce((n, m) => n + m.scorerV2.players.reduce((s, p) => s + p.goals, 0), 0), 11);
assert.equal(leaderboard.reduce((n, p) => n + p.goals, 0), 11);
assert.ok(leaderboard.length > 0);

// The actual diagnostic records are never promoted to verified/full-match.
const provisional = fixture.matches.map(m => ({
  ...m,
  scorerV2: {
    schemaVersion: 2, fixtureId: V2.fixtureId(m, m.league),
    source: m.statSource, verificationStatus: 'unverified', coverage: 'unknown',
    players: m.playerStats.map(p => ({
      playerId: p.playerId, teamId: V2.teamId(p.team, m.league),
      player: p.player, team: p.team, appearances: p.appearances,
      goals: p.goals, ownGoals: p.ownGoals
    }))
  }
}));
for (const m of provisional) {
  assert.equal(V2.isOfficialV2Fixture(m, m.round, m.league), false);
  assert.deepEqual(V2.officialScorerRows([m], m.round, m.league), []);
}
console.log('PASS: 5 real neutral fixtures / 208 player rows; synthetic full-match test gates reconcile scores and 11 goals; originals remain excluded.');
