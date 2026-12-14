(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.PESLEAGUEScorersV2Preview = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  function buildPreview(matches, maxRound, competition, scorerV2, options) {
    if (!scorerV2 || typeof scorerV2.officialScorerRows !== 'function' ||
        typeof scorerV2.legacyRowsForReview !== 'function') {
      throw new TypeError('scorerV2 helper API is required');
    }
    const source = Array.isArray(matches) ? matches : [];
    const scoped = source.filter(function (match) {
      return match && match.league === competition &&
        Number.isInteger(match.round) && match.round >= 1 && match.round <= maxRound;
    });
    const official = scorerV2.officialScorerRows(scoped, maxRound, competition, options || {});
    const legacyReview = [];
    scoped.forEach(function (match) {
      (scorerV2.legacyRowsForReview(match) || []).forEach(function (row) {
        legacyReview.push({
          fixtureId: scorerV2.fixtureId(match, competition, options && options.season),
          round: match.round,
          home: match.home,
          away: match.away,
          score: Number.isInteger(match.homeGoals) && Number.isInteger(match.awayGoals)
            ? match.homeGoals + ':' + match.awayGoals : '—',
          player: row.player,
          team: row.team,
          goals: Number.isInteger(row.goals) ? row.goals : null,
          appearances: null,
          status: 'legacy-review'
        });
      });
    });
    return Object.freeze({
      competition: competition,
      throughRound: maxRound,
      official: official,
      legacyReview: legacyReview,
      hasOfficialRows: official.length > 0,
      hasLegacyReviewRows: legacyReview.length > 0
    });
  }

  return Object.freeze({ buildPreview });
});
