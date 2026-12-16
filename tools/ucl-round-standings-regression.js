#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const html = fs.readFileSync('index.html', 'utf8');
const teamsMatch = html.match(/const UCL_TEAMS=(\[[\s\S]*?\]);\s*\/\/ Матчи/);
const fixturesMatch = html.match(/const UCL_FIXTURES=(\[[\s\S]*?\]);\s*let selectedUCLRound/);
assert.ok(teamsMatch && fixturesMatch, 'UCL teams and fixtures must be present');
const teams = vm.runInNewContext(teamsMatch[1]);
const fixtures = vm.runInNewContext(fixturesMatch[1]);
const start = html.indexOf('let selectedUCLRound = null;');
const end = html.indexOf('const PENALTY_OWNERS=', start);
assert.ok(start >= 0 && end > start, 'UCL round-aware functions must exist');
const source = html.slice(start, end);

const matches = [];
for (const round of [1, 2, 5]) {
  fixtures[round - 1].forEach(([home, away], index) => {
    if ((round === 2 || round === 5) && index === 0) return;
    matches.push({ round, home, away, homeGoals: 2, awayGoals: 1, source: 'manual' });
  });
}
const nodes = {};
const context = {
  UCL_TEAMS: teams, UCL_FIXTURES: fixtures, db: { ucl: { matches } },
  teamMark: () => '', ownerClass: value => value ? 'owner-' + value : '',
  safe: value => String(value),
  document: { getElementById(id) {
    if (!nodes[id]) nodes[id] = { innerHTML: '', textContent: '', value: '', addEventListener(type, fn) { this.handlers = this.handlers || {}; this.handlers[type] = fn; } };
    return nodes[id];
  }}
};
vm.createContext(context);
vm.runInContext(source, context, { filename: 'ucl-round-standings.js' });

assert.equal(vm.runInContext('latestCompletedUCLRound()', context), 1,
  'one missing fixture in round 2 must keep the latest consecutive completed round at 1');
assert.equal(vm.runInContext('uclStats(1).reduce((sum, row) => sum + row.p, 0)', context), 26,
  'round 1 snapshot must include exactly 26 team appearances');
assert.equal(vm.runInContext('uclStats(5).reduce((sum, row) => sum + row.p, 0)', context), 74,
  'round 5 snapshot must include all saved results through round 5 and exclude missing fixtures');
context.renderUCL();
assert.match(nodes.uclTable.innerHTML, /value="1" selected/,
  'default UCL selector must show latest consecutive completed round');
// The production UI uses a delegated document-level change handler.
vm.runInContext('selectedUCLRound = 5; renderUCL();', context);
assert.match(nodes.uclTable.innerHTML, /value="5" selected/,
  'selecting UCL round 5 must update the standings selector');
assert.match(nodes.uclTable.innerHTML, /Тур 5 ещё не закрыт полностью/,
  'incomplete selected UCL round must remain marked open');
assert.match(nodes.uclRounds.innerHTML, /Матчи выбранного тура — 5/,
  'UCL fixtures panel must switch to the selected round');

console.log(JSON.stringify({
  status: 'PASS',
  teams: teams.length,
  rounds: fixtures.length,
  matchesPerRound: fixtures.map(r => r.length),
  latestConsecutiveCompletedRound: 1,
  cumulativeSelectedRoundStats: true,
  incompleteSelectedRoundViewOnly: true,
  selectedRoundControlsFixturesAndStandings: true
}, null, 2));
