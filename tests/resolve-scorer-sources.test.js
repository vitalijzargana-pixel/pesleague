'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const zlib = require('node:zlib');

const CONTROLLED_TEAMS = new Set([
  'Manchester City', 'Liverpool', 'Barcelona', 'Real Madrid',
  'Inter', 'Milan', 'Lyon', 'Paris Saint-Germain'
]);

function fixtureKey(match) {
  if (!match || typeof match.league !== 'string' || !Number.isInteger(match.round) ||
      typeof match.home !== 'string' || typeof match.away !== 'string' || match.home === match.away) {
    throw new Error('Invalid fixture identity');
  }
  return [match.league, match.round, ...[match.home, match.away].sort()].join('|');
}

function validPlayerStats(match) {
  if (!Array.isArray(match.playerStats) || match.playerStats.length === 0) return false;
  const seen = new Set();
  return match.playerStats.every(row => {
    if (!row || typeof row.player !== 'string' || !row.player.trim() ||
        !row.playerId || !row.teamId || ![match.home, match.away].includes(row.team) ||
        !Number.isInteger(row.appearances) || ![0, 1].includes(row.appearances) ||
        !Number.isInteger(row.goals) || row.goals < 0 ||
        !Number.isInteger(row.ownGoals) || row.ownGoals < 0) return false;
    const key = `${row.teamId}|${row.playerId}`;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function isControlled(match, controlledTeams = CONTROLLED_TEAMS) {
  return controlledTeams.has(match.home) || controlledTeams.has(match.away);
}

// Test-only candidate resolver. It selects exactly one whole-match record per fixture.
// It is deliberately not connected to index.html, the site database, or Open-Matchday.
function resolveScorerMatchSources(flashscoreMatches, screenshotMatches, options = {}) {
  const controlledTeams = options.controlledTeams || CONTROLLED_TEAMS;
  const baselineByKey = new Map();
  const screenshotsByKey = new Map();
  const unresolved = [];

  for (const match of flashscoreMatches) {
    const key = fixtureKey(match);
    if (!baselineByKey.has(key)) baselineByKey.set(key, []);
    baselineByKey.get(key).push(match);
  }
  for (const match of screenshotMatches) {
    const key = fixtureKey(match);
    if (!screenshotsByKey.has(key)) screenshotsByKey.set(key, []);
    screenshotsByKey.get(key).push(match);
  }

  const selected = [];
  const allKeys = new Set([...baselineByKey.keys(), ...screenshotsByKey.keys()]);
  for (const key of allKeys) {
    const screenshots = screenshotsByKey.get(key) || [];
    const baselines = baselineByKey.get(key) || [];

    if (screenshots.length > 1) {
      unresolved.push({ key, reason: 'multiple_screenshot_records' });
      continue;
    }
    if (screenshots.length === 1) {
      const screenshot = screenshots[0];
      if (screenshot.statSource !== 'screenshot' ||
          screenshot.verificationStatus !== 'verified' ||
          screenshot.coverage !== 'full-match' || !validPlayerStats(screenshot)) {
        unresolved.push({ key, reason: 'screenshot_not_fully_verified' });
        continue;
      }
      selected.push(screenshot);
      continue;
    }

    if (baselines.length > 1) {
      unresolved.push({ key, reason: 'multiple_flashscore_records' });
      continue;
    }
    if (baselines.length === 1) {
      const baseline = baselines[0];
      if (baseline.statSource !== 'flashscore-verified' || isControlled(baseline, controlledTeams) ||
          !validPlayerStats(baseline)) {
        unresolved.push({ key, reason: 'flashscore_record_not_eligible' });
        continue;
      }
      selected.push(baseline);
    }
  }
  return { selected, unresolved };
}

function loadFixture() {
  const encoded = fs.readFileSync(path.join(__dirname, 'fixtures/neutral-domestic-scorers-2026-27.json.gz.b64'), 'utf8').trim();
  return JSON.parse(zlib.gunzipSync(Buffer.from(encoded, 'base64')).toString('utf8'));
}

function totalGoals(matches) {
  return matches.reduce((sum, match) => sum + match.playerStats.reduce((n, p) => n + p.goals, 0), 0);
}

const fixture = loadFixture();
const baseline = fixture.matches;
assert.equal(baseline.length, 5);
assert.equal(baseline.reduce((n, m) => n + m.playerStats.length, 0), 208);

// Without screenshots, retain one eligible Flashscore record for each neutral fixture.
let result = resolveScorerMatchSources(baseline, []);
assert.equal(result.selected.length, 5);
assert.equal(result.unresolved.length, 0);
assert.equal(totalGoals(result.selected), 11);

// A fully verified screenshot replaces the complete match record, including both teams.
const target = baseline.find(m => m.league === 'EPL' && m.round === 15);
const screenshot = structuredClone(target);
screenshot.statSource = 'screenshot';
screenshot.verificationStatus = 'verified';
screenshot.coverage = 'full-match';
const scored = screenshot.playerStats.find(p => p.team === screenshot.home && p.goals > 0);
const replacement = screenshot.playerStats.find(p => p.team === screenshot.home && p.appearances === 1 && p.goals === 0);
assert.ok(scored && replacement);
scored.goals -= 1;
replacement.goals += 1;
result = resolveScorerMatchSources(baseline, [screenshot]);
assert.equal(result.selected.length, 5);
assert.equal(result.unresolved.length, 0);
const selectedTarget = result.selected.find(m => fixtureKey(m) === fixtureKey(target));
assert.equal(selectedTarget.statSource, 'screenshot');
assert.deepEqual(selectedTarget.playerStats, screenshot.playerStats);
assert.equal(totalGoals(result.selected), 11, 'screenshot contribution must not be added to Flashscore contribution');

// An unverified screenshot blocks baseline fallback for the same fixture.
const incomplete = { ...screenshot, verificationStatus: 'pending' };
result = resolveScorerMatchSources(baseline, [incomplete]);
assert.equal(result.selected.length, 4);
assert.ok(result.unresolved.some(x => x.key === fixtureKey(target) && x.reason === 'screenshot_not_fully_verified'));

// Duplicate screenshots are ambiguous and fail closed.
result = resolveScorerMatchSources(baseline, [screenshot, structuredClone(screenshot)]);
assert.equal(result.selected.length, 4);
assert.ok(result.unresolved.some(x => x.key === fixtureKey(target) && x.reason === 'multiple_screenshot_records'));

// Controlled-club Flashscore is rejected; a verified full-match screenshot is eligible.
const controlled = structuredClone(target);
controlled.home = 'Liverpool';
controlled.away = 'Leeds United';
controlled.playerStats = controlled.playerStats.map(p => ({ ...p, team: p.team === target.home ? 'Liverpool' : 'Leeds United' }));
result = resolveScorerMatchSources([{ ...controlled, statSource: 'flashscore-verified' }], []);
assert.equal(result.selected.length, 0);
assert.equal(result.unresolved[0].reason, 'flashscore_record_not_eligible');
const controlledShot = { ...controlled, statSource: 'screenshot', verificationStatus: 'verified', coverage: 'full-match' };
result = resolveScorerMatchSources([], [controlledShot]);
assert.equal(result.selected.length, 1);
assert.equal(result.selected[0].statSource, 'screenshot');

console.log('PASS: baseline selection, whole-match screenshot replacement, no double counting, fail-closed incomplete/duplicate screenshots, controlled-club source rules.');
