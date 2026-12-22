(() => {
  'use strict';
  const status = document.getElementById('manualMatchStatus');
  const api = window.pesleagueOpenMatchdayAPI;
  if (!api || !status) return;
  const FEED_URL = 'data/manual-match-results-2026-27.json';
  function sameFixture(a,b) {
    return a.league===b.league && a.round===b.round &&
      ((a.home===b.home && a.away===b.away) || (a.home===b.away && a.away===b.home));
  }
  function sameScore(a,b) {
    if (a.home===b.home && a.away===b.away)
      return a.homeGoals===b.homeGoals && a.awayGoals===b.awayGoals;
    return a.homeGoals===b.awayGoals && a.awayGoals===b.homeGoals;
  }
  async function sync() {
    try {
      const response = await fetch(FEED_URL + '?v=20261222-r2-01', {cache:'no-store'});
      if (!response.ok) throw new Error('HTTP ' + response.status);
      const feed = await response.json();
      if (!feed || feed.schema!=='pesleague-manual-match-results-v1' ||
          feed.season!=='2026/2027' || feed.source!=='user-provided PESLEAGUE gameplay screenshots' ||
          !Array.isArray(feed.matches) || feed.count!==feed.matches.length ||
          !feed.safety || feed.safety.screenshot_verified!==true ||
          feed.safety.existing_manual_records_never_overwritten!==true ||
          feed.safety.other_sources_never_overwritten!==true) {
        throw new Error('Фид подтверждённых результатов не прошёл проверку схемы/безопасности.');
      }
      const db=api.getDb();
      if (!db || db.season!=='2026/2027' || !Array.isArray(db.matches))
        throw new Error('Не найдена база сезона 2026/2027.');
      const ids=new Set(),keys=new Set();
      const incoming=feed.matches.map(raw=>{
        const match={id:String(raw.id||''),league:String(raw.league||''),round:Number(raw.round),
          date:String(raw.date||''),home:String(raw.home||''),away:String(raw.away||''),
          homeGoals:Number(raw.homeGoals),awayGoals:Number(raw.awayGoals),
          source:'manual',sourceProvider:'verified-user-screenshot'};
        if(!match.id||ids.has(match.id))throw new Error('Пустой или повторный ID скриншотного матча.');
        ids.add(match.id);
        if(!/^\d{4}-\d{2}-\d{2}$/.test(match.date)||
           !Number.isInteger(match.round)||!Number.isInteger(match.homeGoals)||
           !Number.isInteger(match.awayGoals)||match.homeGoals<0||match.awayGoals<0||
           !match.home||!match.away||match.home===match.away)
          throw new Error('Некорректные дата, команды или счёт в матче '+match.id);
        const key=[match.league,match.round,[match.home,match.away].sort().join('|')].join('|');
        if(keys.has(key))throw new Error('Повторяющаяся пара команд в фиде: '+key);
        keys.add(key);
        if(typeof api.isKnownFixture==='function'&&!api.isKnownFixture(match))
          throw new Error('Скриншотный матч не совпал с календарём: '+match.home+' — '+match.away);
        if(!api.matchIsManualRequired(match))
          throw new Error('Скриншотный матч не относится к команде владельца: '+match.home+' — '+match.away);
        api.validate(match);
        return match;
      });
      let added=0,unchanged=0,conflicts=0,protectedOther=0,changed=false;
      for(const match of incoming){
        const existing=db.matches.find(row=>sameFixture(row,match));
        if(!existing){db.matches.push(match);added++;changed=true;}
        else if(existing.source==='manual'){
          if(sameScore(existing,match))unchanged++;
          else conflicts++;
        } else protectedOther++;
      }
      if(changed)api.save();
      // Re-render even when matching manual rows already exist locally, so the
      // screenshot-confirmed round becomes the active view on every device.
      api.refresh();
      status.textContent='Скриншотные результаты: добавлено '+added+
        '; совпадающих ручных записей защищено '+unchanged+
        '; конфликтующих ручных результатов '+conflicts+
        '; записей других источников защищено '+protectedOther+'.';
      status.style.color=conflicts?'#ffbd66':'';
    } catch(error) {
      status.textContent='Синхронизация скриншотных результатов не выполнена: '+
        (error&&error.message?error.message:String(error));
      status.style.color='#ff8d8d';
    }
  }
  sync();
})();
