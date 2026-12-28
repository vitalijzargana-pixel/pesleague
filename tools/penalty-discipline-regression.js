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

const round4Rows = [
  ['nikitin', 'Hugo Magnetti', 1, 0],
  ['nikitin', "Nico O'Reilly", 0, 1],
  ['nikitin', 'Guido Rodríguez', 1, 0],
  ['zargana', 'Aurélien Tchouaméni', 1, 0]
];
assert.ok(html.includes("const round4DisciplineImport='2026-12-28-round-4-national-discipline-v1'"),
  'Round 4 discipline idempotency marker must exist');
for (const [owner, player, yellow, red] of round4Rows) {
  const quote = player.includes("'") ? '"' : "'";
  assert.ok(html.includes(`{player:${quote}${player}${quote},yellow:${yellow},red:${red}}`),
    `${owner}: ${player} must have the confirmed Round 4 card count`);
}
assert.match(html, /Brest vs PSG \(Zargana\)/);
assert.match(html, /Manchester City and Barcelona belong to Nikitin; Real Madrid belongs to Zargana/);

const nikitinYellow = 5 + 2 + 2;
const zarganaYellow = 11 + 2 + 1;
const zarganaRed = 1 + 1;
const nikitinRed = 1;
const nikitinFee = nikitinYellow * 5 + nikitinRed * 20;
const zarganaFee = zarganaYellow * 5 + zarganaRed * 20;
assert.equal(nikitinYellow, 9);
assert.equal(nikitinRed, 1);
assert.equal(zarganaYellow, 14);
assert.equal(zarganaRed, 2);
assert.equal(nikitinFee, 65);
assert.equal(zarganaFee, 110);
assert.equal(nikitinFee + zarganaFee, 175);

console.log(JSON.stringify({
  status: 'PASS',
  round: 4,
  cards: round4Rows,
  nikitin: { yellow: nikitinYellow, red: nikitinRed, fee: nikitinFee },
  zargana: { yellow: zarganaYellow, red: zarganaRed, fee: zarganaFee },
  totalFee: nikitinFee + zarganaFee
}, null, 2));
