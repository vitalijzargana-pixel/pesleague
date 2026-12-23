#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const html = fs.readFileSync('index.html', 'utf8');
const teamsMatch = html.match(/const UCL_TEAMS=(\[[\s\S]*?\]);\s*\/\/ Матчи/);
const fixturesMatch = html.match(/const UCL_FIXTURES=(\[[\s\S]*?\]);/);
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
const listeners = {};
const context = {
  UCL_TEAMS: teams, UCL_FIXTURES: fixtures, db: { ucl: { matches } },
  teamMark: () => '', ownerClass: value => value ? 'owner-' + value : '',
  teamDisplay: value => String(value), safe: value => String(value),
  renderScorers: (id, rows) => { context.scorerRows = { id, rows }; },
  document: {
    addEventListener(type, fn) { listeners[type] = fn; },
    getElementById(id) {
      if (!nodes[id]) nodes[id] = { innerHTML: '', textContent: '', value: '' };
      return nodes[id];
    }
  }
};
vm.createContext(context);
vm.runInContext(source, context, { filename: 'ucl-round-standings.js' });

assert.equal(vm.runInContext('UCL_TEAMS.length', context), 26);
assert.equal(fixtures.length, 5);
assert.ok(fixtures.every(round => round.length === 13), 'each UCL round must contain 13 fixtures');
assert.equal(vm.runInContext('latestCompletedUCLRound()', context), 1,
  'one missing fixture in round 2 must keep the latest consecutive completed round at 1');
assert.equal(vm.runInContext('uclStats(1).reduce((sum, row) => sum + row.p, 0)', context), 26,
  'round 1 snapshot must include exactly 26 team appearances');
assert.equal(vm.runInContext('uclStats(5).reduce((sum, row) => sum + row.p, 0)', context), 74,
  'round 5 snapshot must include all saved results through round 5 and exclude missing fixtures');

context.renderUCL();
assert.match(nodes.uclTable.innerHTML, /value="1" selected/,
  'default UCL selector must show latest consecutive completed round');
vm.runInContext('selectedUCLRound = 5; renderUCL();', context);
assert.match(nodes.uclTable.innerHTML, /value="5" selected/,
  'selecting UCL round 5 must update the standings selector');
assert.match(nodes.uclTable.innerHTML, /Тур 5 ещё не закрыт полностью/,
  'incomplete selected UCL round must remain marked open');
assert.match(nodes.uclRounds.innerHTML, /Матчи выбранного тура — 5/,
  'UCL fixtures panel must switch to the selected round');

// Exercise the actual delegated UCL mode-switch handler from index.html in both directions.
const toggleStart = html.indexOf("document.addEventListener('click',function(event){\n  const button=event.target.closest('[data-scorers-toggle]');");
assert.ok(toggleStart >= 0, 'delegated scorer-mode click handler must exist');
const toggleEnd = html.indexOf('\n });', toggleStart);
assert.ok(toggleEnd > toggleStart, 'scorer-mode click handler must be complete');
const toggleSource = html.slice(toggleStart, toggleEnd + 4);
const panelClasses = new Set();
const panel = {
  classList: {
    toggle(name) {
      if (panelClasses.has(name)) { panelClasses.delete(name); return false; }
      panelClasses.add(name); return true;
    }
  }
};
const attributes = {};
const button = {
  textContent: 'Бомбардиры',
  setAttribute(name, value) { attributes[name] = value; },
  closest() { return panel; }
};
context.document.addEventListener = (type, fn) => { listeners[type] = fn; };
vm.runInContext(toggleSource, context);
const click = listeners.click;
assert.equal(typeof click, 'function');
click({ target: { closest: selector => selector === '[data-scorers-toggle]' ? button : null } });
assert.equal(panelClasses.has('scorers-mode'), true);
assert.equal(button.textContent, 'К таблице');
assert.equal(attributes['aria-pressed'], 'true');
click({ target: { closest: selector => selector === '[data-scorers-toggle]' ? button : null } });
assert.equal(panelClasses.has('scorers-mode'), false);
assert.equal(button.textContent, 'Бомбардиры');
assert.equal(attributes['aria-pressed'], 'false');

console.log(JSON.stringify({
  status: 'PASS',
  teams: teams.length,
  rounds: fixtures.length,
  matchesPerRound: fixtures.map(r => r.length),
  latestConsecutiveCompletedRound: 1,
  cumulativeSelectedRoundStats: true,
  incompleteSelectedRoundViewOnly: true,
  selectedRoundControlsFixturesAndStandings: true,
  scorerModeToggleBothDirections: true
}, null, 2));
