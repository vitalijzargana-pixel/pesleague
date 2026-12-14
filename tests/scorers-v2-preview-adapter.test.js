'use strict';
const assert = require('node:assert/strict');
const V2 = require('../scorers-v2.js');
const Preview = require('../scorers-v2-preview-adapter.js');

function match(round, home, away, homeGoals, awayGoals, rows, v2Status) {
  const m = { league: 'EPL', round, home, away, homeGoals, awayGoals,
    playerStats: rows.map(r => ({ player:r[0], team:r[1], appearances:r[2], goals:r[3] })) };
  if (v2Status) {
    m.scorerV2 = {
      schemaVersion: 2,
      fixtureId: V2.fixtureId(m, 'EPL'),
      source: 'screenshot',
      verificationStatus: v2Status,
      coverage: v2Status === 'verified' ? 'full-match' : 'unknown',
      players: rows.map(r => ({
        playerId:null, teamId:V2.teamId(r[1],'EPL'), player:r[0], team:r[1],
        appearances:r[2], goals:r[3], ownGoals:0
      }))
    };
  }
  return m;
}

const records = [
  match(1,'Arsenal','Bournemouth',2,0,[['Bukayo Saka','Arsenal',1,2],['David Raya','Arsenal',1,0]]),
  match(2,'Liverpool','Chelsea',1,1,[['Mohamed Salah','Liverpool',1,1],['Cole Palmer','Chelsea',1,1]],'verified'),
  match(3,'Manchester City','Everton',0,0,[['Ederson','Manchester City',1,0]],'unverified'),
  match(4,'Arsenal','Tottenham Hotspur',1,0,[['Kai Havertz','Arsenal',1,1]])
];
const result = Preview.buildPreview(records, 3, 'EPL', V2, {
  controlledTeams:['Liverpool','Manchester City']
});
assert.deepEqual(result.official.map(r=>[r.player,r.goals]),[
  ['Mohamed Salah',1],['Cole Palmer',1]
]);
assert.equal(result.legacyReview.length, 4);
assert.ok(result.legacyReview.every(r=>r.status==='legacy-review' && r.appearances===null));
assert.ok(result.legacyReview.some(r=>r.player==='Bukayo Saka' && r.goals===2));
assert.ok(result.legacyReview.some(r=>r.player==='Mohamed Salah'));
assert.ok(result.legacyReview.some(r=>r.player==='Ederson'));
assert.ok(!result.legacyReview.some(r=>r.player==='Kai Havertz'), 'round 4 must be outside selected round');
assert.equal(result.official.reduce((n,r)=>n+r.goals,0),2);
assert.equal(result.hasOfficialRows,true);
assert.equal(result.hasLegacyReviewRows,true);

const uclMatch = {...records[1], league:'UCL'};
uclMatch.scorerV2 = {...records[1].scorerV2, fixtureId:V2.fixtureId(uclMatch,'UCL'),
  players:records[1].scorerV2.players.map(p=>({...p,teamId:V2.teamId(p.team,'UCL')}))};
const ucl = Preview.buildPreview([uclMatch],5,'UCL',V2,{controlledTeams:['Liverpool']});
assert.equal(ucl.official.length,2,'UCL uses a separate competition namespace and accepts verified screenshot data');
console.log('PASS: isolated preview adapter separates official V2 rows from legacy review rows, applies round cutoff, and retains legacy audit rows without validating appearances.');
