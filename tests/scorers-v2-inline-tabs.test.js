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
console.log('PASS: all five competitions expose inline standings/scorers tabs and UCL uses calendar-scoped scorer rows.');
