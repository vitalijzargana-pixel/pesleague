#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const html = fs.readFileSync('index.html', 'utf8');
function extractObject(name) {
  const marker = `const ${name}=`;
  const markerAt = html.indexOf(marker);
  assert.ok(markerAt >= 0, `${name} must be present`);
  const start = html.indexOf('{', markerAt + marker.length);
  assert.ok(start >= 0, `${name} object must be present`);
  let depth = 0, quote = null, escaped = false;
  for (let i = start; i < html.length; i++) {
    const char = html[i];
    if (quote) {
      if (escaped) escaped = false;
      else if (char === '\\') escaped = true;
      else if (char === quote) quote = null;
      continue;
    }
    if (char === "'" || char === '"') { quote = char; continue; }
    if (char === '{') depth++;
    else if (char === '}') {
      depth--;
      if (depth === 0) return html.slice(start, i + 1);
    }
  }
  assert.fail(`${name} object is not closed`);
}
const leagueMatch = extractObject('LEAGUES');
const fixtureMatch = extractObject('FULL_FIXTURES');
const ownerMatch = extractObject('OWNERS');
assert.ok(leagueMatch && fixtureMatch && ownerMatch, 'league, fixture and owner config must be present');

const config = vm.runInNewContext('({LEAGUES:' + leagueMatch + ',OWNERS:' + ownerMatch + '})');
const fixtures = JSON.parse(fixtureMatch);
const start = html.indexOf('function fixtureResult(');
const end = html.indexOf('function renderMatch(', start);
assert.ok(start >= 0 && end > start, 'round-aware standings functions must exist');
const functionsSource = html.slice(start, end);

function makeDbRows(league, rounds) {
  return fixtures[league].filter(f => rounds.includes(f.round)).map((f, i) => ({
    id: 'TEST-' + league + '-' + f.round + '-' + i,
    league, round: f.round, home: f.home, away: f.away,
    homeGoals: 2, awayGoals: 1,
    source: (config.OWNERS[league] && (config.OWNERS[league][f.home] || config.OWNERS[league][f.away])) ? 'manual' : 'Open-Matchday'
  }));
}

for (const [league, meta] of Object.entries(config.LEAGUES)) {
  const roundOne = fixtures[league].filter(f => f.round === 1);
  const roundTwo = fixtures[league].filter(f => f.round === 2);
  const roundEight = fixtures[league].filter(f => f.round === 8);
  assert.ok(roundOne.length && roundTwo.length && roundEight.length, league + ' must have complete fixture rounds');

  const db = { matches: makeDbRows(league, [1, 2, 8]) };
  const missingRoundTwo = db.matches.findIndex(m => m.round === 2);
  const missingRow = db.matches.splice(missingRoundTwo, 1)[0];
  const missingRoundEight = db.matches.findIndex(m => m.round === 8);
  db.matches.splice(missingRoundEight, 1);
  const nodes = {};
  const context = {
    db, LEAGUES: config.LEAGUES, OWNERS: config.OWNERS, FULL_FIXTURES: fixtures,
    selectedRounds: {}, roundSelectionManual: {},
    allTeams: name => config.LEAGUES[name].teams,
    owner: (name, team) => (config.OWNERS[name] && config.OWNERS[name][team]) || '',
    ownerClass: value => value ? 'owner-' + value : '',
    safe: value => String(value),
    teamMark: () => '',
    renderMatch: () => '<div class="match"></div>',
    document: { getElementById(id) {
      if (!nodes[id]) nodes[id] = { innerHTML: '', textContent: '', value: '', handlers: {}, addEventListener(type, fn) { this.handlers[type] = fn; } };
      if (id.startsWith('roundFilter-') && !nodes[id].value) nodes[id].value = String(context.selectedRounds[league] || 1);
      return nodes[id];
    }}
  };
  vm.createContext(context);
  vm.runInContext(functionsSource, context, { filename: 'index-round-standings.js' });

  assert.equal(vm.runInContext('latestCompletedRound(' + JSON.stringify(league) + ')', context), 1,
    league + ': a single missing fixture must keep round 2 open');
  db.matches.push(missingRow);
  assert.equal(vm.runInContext('latestCompletedRound(' + JSON.stringify(league) + ')', context), 2,
    league + ': fully completed first two rounds must auto-select round 2');

  const expectedAppearances = (roundOne.length + roundTwo.length + roundEight.length - 1) * 2;
  assert.equal(vm.runInContext('stats(' + JSON.stringify(league) + ', 8).reduce((sum, row) => sum + row.p, 0)', context),
    expectedAppearances, league + ': round 8 view must include saved results from rounds 1, 2 and 8 only');

  const oneRoundAppearances = roundOne.length * 2;
  assert.equal(vm.runInContext('stats(' + JSON.stringify(league) + ', 1).reduce((sum, row) => sum + row.p, 0)', context),
    oneRoundAppearances, league + ': round 1 snapshot must exclude later rounds');

  context.renderTable(league);
  assert.match(nodes['table-' + meta.id].innerHTML, /value="2" selected/, league + ': default selector must use latest consecutive completed round');
  assert.match(nodes['roundStatus-' + meta.id].textContent, /по итогам тура 2/,
    league + ': standings status must show selected round 2');

  context.renderRound(league);
  // The production UI uses one delegated document-level change handler.
  // This focused harness tests the same state transition without pretending
  // that a nested <select> is a separately registered node.
  context.selectedRounds[league] = 8;
  context.renderStandings(league);
  context.renderRound(league);
  assert.match(nodes['roundStatus-' + meta.id].textContent, /по итогам тура 8/, league + ': selecting round 8 must update the standings snapshot');
  assert.match(nodes['roundStatus-' + meta.id].textContent, /по итогам тура 8/,
    league + ': selected round 8 must be reflected in standings');
  assert.match(nodes['roundStatus-' + meta.id].textContent, /ещё не закрыт полностью/,
    league + ': viewing an incomplete future round must not mark it closed');
}

console.log(JSON.stringify({
  status: 'PASS',
  competitionsTested: Object.keys(config.LEAGUES),
  missingFixtureKeepsRoundOpen: true,
  latestConsecutiveCompletedRoundSelected: true,
  roundOneAndRoundEightSnapshotsCumulative: true,
  futureIncompleteRoundRemainsViewOnly: true,
  allSavedResultsCountedBySelectedRound: true
}, null, 2));
