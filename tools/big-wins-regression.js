#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const html = fs.readFileSync('index.html', 'utf8');
const ownerMatch = html.match(/const OWNERS=(\{[\s\S]*?\});/);
assert.ok(ownerMatch, 'owner configuration must be readable');
const siteConfig = vm.runInNewContext('(' + ownerMatch[1] + ')');

const start = html.indexOf('function bigWins(){');
const end = html.indexOf('function renderAll(){', start);
assert.ok(start >= 0 && end > start, 'big-win functions must be present');

const db = {
  matches: [
    { league: 'Ligue 1', round: 1, home: 'Toulouse', away: 'Lyon', homeGoals: 0, awayGoals: 5, id: 'toulouse-lyon' },
    { league: 'Ligue 1', round: 2, home: 'Lille', away: 'Paris Saint-Germain', homeGoals: 0, awayGoals: 4, id: 'lille-psg' },
    { league: 'Ligue 1', round: 4, home: 'Paris FC', away: 'Lyon', homeGoals: 4, awayGoals: 0, id: 'paris-fc-lyon' },
  ],
  ucl: { matches: [] },
};

const context = vm.createContext({
  db,
  OWNERS: siteConfig,
  owner(league, team) {
    return siteConfig[league]?.[team] || '';
  },
  uclOwner() {
    return '';
  },
  setTextIfPresent() {},
  setText() {},
});
vm.runInContext(html.slice(start, end), context);

const wins = vm.runInContext('bigWins()', context);
assert.deepEqual(
  wins.map(match => match.id).sort(),
  ['lille-psg', 'paris-fc-lyon', 'toulouse-lyon'].sort(),
  'a free-club match with a managed opponent must enter the large-win list',
);

const ledger = vm.runInContext('bigWinLedgerRows()', context);
const byId = Object.fromEntries(ledger.map(row => [row.home + '-' + row.away, row]));

assert.equal(byId['Toulouse-Lyon'].debtor, 'zargana');
assert.equal(byId['Toulouse-Lyon'].creditor, 'nikitin');

assert.equal(byId['Lille-Paris Saint-Germain'].debtor, 'nikitin');
assert.equal(byId['Lille-Paris Saint-Germain'].creditor, 'zargana');

assert.equal(byId['Paris FC-Lyon'].debtor, 'nikitin');
assert.equal(byId['Paris FC-Lyon'].creditor, 'zargana');
assert.equal(byId['Paris FC-Lyon'].fee, 20);

const resolvedParisFc = vm.runInContext(
  "resolveMatchOwners(owner('Ligue 1','Paris FC'),owner('Ligue 1','Lyon'))",
  context,
);
assert.deepEqual(
  JSON.parse(JSON.stringify(resolvedParisFc)),
  { home: 'zargana', away: 'nikitin' },
  'Paris FC must be managed by Zargana and Lyon by Nikitin in this match',
);

assert.ok(
  html.includes('const rows=national.map(m=>{'),
  'national big-win cards must resolve free-club owners at render time',
);

console.log('Big-win ownership and inclusion regression: PASS');
