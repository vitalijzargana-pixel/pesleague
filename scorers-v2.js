(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.PESLEAGUEScorersV2 = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const VALID_SOURCES = new Set(['screenshot', 'flashscore-verified']);

  function normalizeLabel(value) {
    return String(value == null ? '' : value)
      .normalize('NFKC').trim().replace(/\s+/g, ' ').toLocaleLowerCase('en');
  }

  function requireLabel(value, field) {
    const label = String(value == null ? '' : value).normalize('NFKC').trim().replace(/\s+/g, ' ');
    if (!label) throw new TypeError(field + ' is required');
    return label;
  }

  function cloneJson(value) {
    return JSON.parse(JSON.stringify(value));
  }

  function fixtureId(match, competition, season) {
    if (!match || typeof match !== 'object') throw new TypeError('match is required');
    const comp = requireLabel(competition, 'competition');
    const round = Number(match.round);
    if (!Number.isInteger(round) || round < 1) throw new TypeError('round must be a positive integer');
    const teams = [requireLabel(match.home, 'home'), requireLabel(match.away, 'away')]
      .map(normalizeLabel).sort();
    if (teams[0] === teams[1]) throw new TypeError('home and away teams must differ');
    return [requireLabel(season || '2026-2027', 'season'), normalizeLabel(comp), round, ...teams].join('|');
  }

  function teamId(team, competition) {
    return 'team|' + normalizeLabel(requireLabel(competition, 'competition')) + '|' +
      normalizeLabel(requireLabel(team, 'team'));
  }

  function migrateMatch(match, competition, season) {
    const migrated = cloneJson(match);
    if (migrated.scorerV2) return migrated;
    const rows = Array.isArray(match.playerStats) ? match.playerStats : [];
    const oldSource = VALID_SOURCES.has(match.statSource) ? match.statSource : 'legacy-unknown';
    migrated.scorerV2 = {
      schemaVersion: 2,
      fixtureId: fixtureId(match, competition, season),
      source: oldSource,
      verificationStatus: 'unverified',
      coverage: 'unknown',
      players: rows.map(function (row) {
        return {
          playerId: typeof row.playerId === 'string' && row.playerId.trim() ? row.playerId.trim() : null,
          teamId: teamId(row.team, competition),
          player: row.player,
          team: row.team,
          appearances: row.appearances,
          goals: row.goals,
          ownGoals: Number.isInteger(row.ownGoals) ? row.ownGoals : 0
        };
      })
    };
    return migrated;
  }

  function migrateDatabaseV1ToV2(input, season) {
    const output = cloneJson(input);
    output.scorerSchemaVersion = 2;
    output.matches = (Array.isArray(output.matches) ? output.matches : [])
      .map(function (match) { return migrateMatch(match, match.league, season); });
    if (output.ucl && Array.isArray(output.ucl.matches)) {
      output.ucl.matches = output.ucl.matches.map(function (match) {
        return migrateMatch(match, 'UCL', season);
      });
    }
    return output;
  }

  function isCompletedScore(match) {
    return !!match && Number.isInteger(match.homeGoals) && match.homeGoals >= 0 &&
      Number.isInteger(match.awayGoals) && match.awayGoals >= 0;
  }

  function isControlledFixture(match, controlledTeams) {
    const controlled = new Set((controlledTeams || []).map(normalizeLabel));
    return controlled.has(normalizeLabel(match.home)) || controlled.has(normalizeLabel(match.away));
  }

  function sourcePolicyPasses(match, options) {
    const source = match.scorerV2 && match.scorerV2.source;
    if (!VALID_SOURCES.has(source)) return false;
    if (isControlledFixture(match, options.controlledTeams) && source !== 'screenshot') return false;
    return true;
  }

  function validatePlayerRows(match, competition) {
    const rows = match.scorerV2.players;
    if (!Array.isArray(rows) || rows.length === 0) return false;
    const home = normalizeLabel(match.home);
    const away = normalizeLabel(match.away);
    let homeGoals = 0, awayGoals = 0, homeOwnGoals = 0, awayOwnGoals = 0;
    for (const row of rows) {
      if (!row || typeof row !== 'object' || !normalizeLabel(row.player) ||
          !normalizeLabel(row.team) || !Number.isInteger(row.goals) || row.goals < 0 ||
          !Number.isInteger(row.appearances) || row.appearances < 0 ||
          !Number.isInteger(row.ownGoals) || row.ownGoals < 0) return false;
      const side = normalizeLabel(row.team);
      if (side !== home && side !== away) return false;
      const expectedTeamId = teamId(row.team, competition);
      if (row.teamId !== expectedTeamId) return false;
      if (side === home) {
        homeGoals += row.goals;
        homeOwnGoals += row.ownGoals;
      } else {
        awayGoals += row.goals;
        awayOwnGoals += row.ownGoals;
      }
    }
    // Own goals count for the opposing side in the match score, never as a
    // personal goal in the scorer leaderboard.
    return homeGoals + awayOwnGoals === match.homeGoals &&
      awayGoals + homeOwnGoals === match.awayGoals;
  }

  function isOfficialV2Fixture(match, maxRound, competition, options) {
    const opts = options || {};
    if (!match || !Number.isInteger(match.round) || match.round < 1 ||
        match.round > maxRound || !isCompletedScore(match)) return false;
    const v2 = match.scorerV2;
    if (!v2 || v2.schemaVersion !== 2 || v2.verificationStatus !== 'verified' ||
        v2.coverage !== 'full-match' || !sourcePolicyPasses(match, opts)) return false;
    let expectedId;
    try { expectedId = fixtureId(match, competition, opts.season); }
    catch (_) { return false; }
    if (v2.fixtureId !== expectedId) return false;
    return validatePlayerRows(match, competition);
  }

  function officialScorerRows(matches, maxRound, competition, options) {
    const opts = options || {};
    const grouped = new Map();
    (Array.isArray(matches) ? matches : []).forEach(function (match) {
      let id;
      try { id = fixtureId(match, competition, opts.season); } catch (_) { return; }
      if (!grouped.has(id)) grouped.set(id, []);
      grouped.get(id).push(match);
    });

    const totals = new Map();
    grouped.forEach(function (fixtures, id) {
      // Ambiguous duplicate fixture records are excluded rather than summed.
      if (fixtures.length !== 1) return;
      const match = fixtures[0];
      if (!isOfficialV2Fixture(match, maxRound, competition, opts)) return;
      match.scorerV2.players.forEach(function (player) {
        const tid = teamId(player.team, competition);
        const identity = typeof player.playerId === 'string' && player.playerId.trim()
          ? 'id|' + player.playerId.trim() + '|' + tid
          : 'name|' + tid + '|' + normalizeLabel(player.player);
        if (!totals.has(identity)) {
          totals.set(identity, { player: player.player, team: player.team, teamId: tid,
            appearances: 0, goals: 0 });
        }
        const total = totals.get(identity);
        total.appearances += player.appearances;
        total.goals += player.goals;
      });
    });
    return Array.from(totals.values()).filter(function (row) { return row.goals > 0; }).sort(function (a, b) {
      return b.goals - a.goals || b.appearances - a.appearances ||
        a.player.localeCompare(b.player);
    });
  }

  function uclScorerRows(matches, fixtures, maxRound, scorerV2, options) {
    const opts = options || {};
    const allowed = new Set();
    (Array.isArray(fixtures) ? fixtures : []).forEach(function (roundFixtures, index) {
      const round = index + 1;
      if (round > maxRound || round > 5) return;
      (Array.isArray(roundFixtures) ? roundFixtures : []).forEach(function (pair) {
        if (!Array.isArray(pair) || pair.length !== 2) return;
        try { allowed.add(fixtureId({ round: round, home: pair[0], away: pair[1] }, 'UCL', opts.season)); }
        catch (_) {}
      });
    });
    const grouped = new Map();
    (Array.isArray(matches) ? matches : []).forEach(function (match) {
      if (!match || !Number.isInteger(match.round) || match.round < 1 ||
          match.round > Math.min(5, maxRound)) return;
      let id;
      try { id = fixtureId(match, 'UCL', opts.season); } catch (_) { return; }
      if (!allowed.has(id)) return;
      if (!grouped.has(id)) grouped.set(id, []);
      grouped.get(id).push(match);
    });
    const eligible = [];
    grouped.forEach(function (records) {
      // Screenshot evidence is authoritative and replaces Flashscore for the same fixture.
      const screenshots = records.filter(function (match) {
        return match && match.scorerV2 && match.scorerV2.source === 'screenshot';
      });
      if (screenshots.length === 1) {
        eligible.push(screenshots[0]);
        return;
      }
      if (screenshots.length > 1) return;
      // Without screenshot evidence, one unique Flashscore record may be used.
      const flashscore = records.filter(function (match) {
        return match && match.scorerV2 && match.scorerV2.source === 'flashscore-verified';
      });
      if (flashscore.length === 1 && records.length === 1) eligible.push(flashscore[0]);
    });
    return scorerV2.officialScorerRows(eligible, Math.min(5, maxRound), 'UCL', opts);
  }

  function legacyRowsForReview(match) {
    return (Array.isArray(match && match.playerStats) ? match.playerStats : []).map(function (row) {
      return { player: row.player, team: row.team, goals: row.goals,
        appearances: null, status: 'legacy-review' };
    });
  }

  return Object.freeze({
    normalizeLabel, fixtureId, teamId, migrateMatch, migrateDatabaseV1ToV2,
    isCompletedScore, isControlledFixture, isOfficialV2Fixture,
    officialScorerRows, uclScorerRows, legacyRowsForReview
  });
});
