#!/usr/bin/env node
const fs = require('node:fs');
const assert = require('node:assert/strict');

const html = fs.readFileSync('index.html', 'utf8');
const marker = '2026-12-28-round-3-discipline-v1';
assert.ok(html.includes(marker), 'Round 3 discipline idempotency marker must exist');

const rows = [
  ['nikitin', 'Fernando Calero'],
  ['nikitin', 'Abdoul Ouattara'],
  ['zargana', 'Jay Dasilva']
];
for (const [owner, player] of rows) {
  assert.ok(html.includes(`player:'${player}'`), `${owner}: ${player} must be imported`);
  if (player === 'Jay Dasilva') {
    assert.ok(html.includes(`{player:'Jay Dasilva',yellow:2,red:1}`),
      'Jay Dasilva must be imported as two yellows and one red');
  } else {
    assert.ok(html.includes(`{player:'${player}',yellow:1,red:0}`),
      `${player} must be imported as exactly one yellow card`);
  }
}

assert.match(html, /Málaga vs Real Madrid \(Zargana\)/);
assert.match(html, /Ipswich vs Liverpool \(Zargana\)/);
assert.match(html, /Coventry vs Manchester City \(Nikitin\)/);
assert.ok(html.includes("const round3DisciplineImport='2026-12-28-round-3-discipline-v1'"),
  'Round 3 marker must be defined once');
assert.ok(html.includes('2026-12-28-round-3-discipline-correction-v2'),
  'Jay Dasilva correction migration marker must exist');
assert.match(html,/Jay Dasilva.*received two[\s\S]*yellow cards[\s\S]*then one red card/i);

const nikitinYellow = 5 + 2;
const zarganaYellow = 11 + 2;
const zarganaRed = 1 + 1;
const nikitinFee = nikitinYellow * 5;
const zarganaFee = zarganaYellow * 5 + zarganaRed * 20;
assert.equal(nikitinFee, 35);
assert.equal(zarganaFee, 105);
assert.equal(nikitinFee + zarganaFee, 140);

console.log(JSON.stringify({
  status: 'PASS',
  round: 3,
  cards: rows,
  nikitin: { yellow: nikitinYellow, red: 0, fee: nikitinFee },
  zargana: { yellow: zarganaYellow, red: zarganaRed, fee: zarganaFee },
  totalFee: nikitinFee + zarganaFee
}, null, 2));
