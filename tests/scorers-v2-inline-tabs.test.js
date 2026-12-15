'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const html = fs.readFileSync('index.html','utf8');
for (const league of ['epl','laliga','seriea','ligue1','ucl']) {
  assert.match(html,new RegExp('data-scorer-mode="table" data-league="'+league+'"'));
  assert.match(html,new RegExp('data-scorer-mode="scorers" data-league="'+league+'"'));
  assert.match(html,new RegExp('id="table-view-'+league+'"'));
  assert.match(html,new RegExp('id="scorers-view-'+league+'"'));
  assert.match(html,new RegExp('id="scorer-round-'+league+'"'));
}
assert.match(html,/scorers-v2\.js/);
assert.match(html,/uclScorerRows\(combined,UCL_FIXTURES/);
assert.match(html,/Накопительно по/);

// Domestic Flashscore totals are season-wide, so no fake per-round selector is shown.
assert.match(html,/Сезонная статистика Flashscore · не разбивка по турам/);
assert.doesNotMatch(html,/scorer-round-select-/);
// Each competition has exactly one scorer mount point; stale legacy panels must not duplicate IDs.
for (const id of ['scorers-epl','scorers-laliga','scorers-seriea','scorers-ligue1','scorers-ucl']) {
  const count = (html.match(new RegExp('id="'+id+'"','g')) || []).length;
  assert.equal(count,1,'duplicate scorer mount point: '+id);
}
assert.doesNotMatch(html,/Loading top scorers…/);

console.log('PASS: all five competitions expose inline standings/scorers tabs; domestic scorer mounts are unique and season-wide; UCL remains calendar-scoped.');
