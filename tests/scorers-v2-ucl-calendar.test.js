'use strict';
const assert = require('node:assert/strict');
const scorer = require('../scorers-v2.js');
const season = '2026/2027';
const fixtures = [
  [['Team A','Team B']],
  [['Team C','Team D']]
];
function match(round, home, away, source, player, goals, appearances) {
  const row = { round, home, away, homeGoals: goals, awayGoals: 0 };
  row.scorerV2 = {
    schemaVersion: 2,
    fixtureId: scorer.fixtureId(row, 'UCL', season),
    source,
    verificationStatus: 'verified',
    coverage: 'full-match',
    players: [
      { playerId: player, teamId: scorer.teamId(home,'UCL'), player, team: home,
        appearances, goals, ownGoals: 0 }
    ]
  };
  return row;
}
const opts = { season, controlledTeams: ['Team A'] };
const allowedScreenshot = match(1,'Team A','Team B','screenshot','A Player',1,1);
const allowedFlashscore = match(2,'Team C','Team D','flashscore-verified','C Player',2,1);
const outsideClub = match(1,'Team X','Team Y','flashscore-verified','X Player',4,1);
const wrongRound = match(6,'Team A','Team B','screenshot','A Player',1,1);
const wrongPair = match(1,'Team A','Team C','screenshot','A Player',1,1);

let rows = scorer.uclScorerRows(
  [allowedScreenshot, allowedFlashscore, outsideClub, wrongRound, wrongPair],
  fixtures, 5, scorer, opts
);
assert.deepEqual(rows.map(x=>x.player).sort(), ['A Player','C Player']);
assert.equal(rows.find(x=>x.player==='A Player').goals,1);
assert.equal(rows.find(x=>x.player==='C Player').appearances,1);

// Controlled-team fixtures must use screenshots, not a Flashscore substitute.
const controlledFlashscore = match(1,'Team A','Team B','flashscore-verified','A Player',3,1);
rows = scorer.uclScorerRows([controlledFlashscore],fixtures,5,scorer,opts);
assert.equal(rows.length,0);


const flashscoreSubstitute = {...allowedScreenshot,
  scorerV2: {...allowedScreenshot.scorerV2, source:'flashscore-verified',
    players:[{playerId:'A Player',player:'A Player',team:'Team A',
      teamId:scorer.teamId('Team A','UCL'),appearances:1,goals:3,ownGoals:0}]}
};
rows = scorer.uclScorerRows(
  [flashscoreSubstitute, allowedScreenshot], fixtures, 5, scorer, opts
);
assert.equal(rows.length,1);
assert.equal(rows[0].goals,1); // screenshot fully replaces Flashscore, never adds to it

// Duplicate screenshot records for one allowed fixture remain ambiguous.
rows = scorer.uclScorerRows(
  [allowedScreenshot, {...allowedScreenshot}], fixtures, 5, scorer, opts
);
assert.equal(rows.length,0);

// Only fixtures in the first five rounds are eligible; appearances are sourced from match rows.
const sixthRoundFixtures = fixtures.concat([[['Team E','Team F']]]);
const sixthRound = match(6,'Team E','Team F','flashscore-verified','E Player',1,1);
rows = scorer.uclScorerRows([sixthRound],sixthRoundFixtures,5,scorer,opts);
assert.equal(rows.length,0);

console.log('PASS: UCL scorer rows are restricted to the supplied five-round fixture calendar; outsider clubs, wrong pairs, round 6, controlled Flashscore rows, and duplicate fixture records are excluded.');
