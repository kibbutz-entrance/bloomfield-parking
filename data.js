/* Data rules shared by the UI and deterministic Node tests. */
(function(root){
  'use strict';
  const DAY=/^\d{4}-\d{2}-\d{2}$/;
  const TIME=/^(?:[01]\d|2[0-3]):[0-5]\d$/;
  const fresh=(value,now,limit=2)=>Number.isFinite(Date.parse(value))&&Date.parse(value)<=now+300000&&now-Date.parse(value)<=limit*3600000;
  const dateAt=value=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Jerusalem',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(value));
  const timeAt=value=>new Intl.DateTimeFormat('en-GB',{timeZone:'Asia/Jerusalem',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).format(new Date(value));
  function validate(data){
    if(!data||data.schema!==2||!Array.isArray(data.games)||!Array.isArray(data.sources)||!data.coverage)throw Error('Invalid schedule');
    if(!DAY.test(data.coverage.start)||!DAY.test(data.coverage.through))throw Error('Invalid coverage');
    const seen=new Set();
    for(const g of data.games){
      if(!g.id||seen.has(g.id)||!DAY.test(g.d)||!g.t||typeof g.t.he!=='string'||typeof g.c!=='boolean'||!Array.isArray(g.sources))throw Error('Invalid event');
      seen.add(g.id);
      if(g.k&&!TIME.test(g.k))throw Error('Invalid kickoff');
      if(g.start||g.end){
        if(!Number.isFinite(Date.parse(g.start))||!Number.isFinite(Date.parse(g.end))||Date.parse(g.end)<=Date.parse(g.start))throw Error('Invalid event window');
      }
    }
    return data;
  }
  function sourceFresh(data,id,now){const s=data.sources.find(s=>s.id===id);return !!s&&['ok','partial'].includes(s.status)&&fresh(s.last_success,now,2)}
  // Published fixtures do not expire because a refresh is late. Retain actual
  // evidence, including cached successful responses; freshness is disclosure only.
  function sourceUsable(data,id,now){const s=data.sources.find(s=>s.id===id);return !!s&&['ok','partial','error'].includes(s.status)&&Number.isFinite(Date.parse(s.last_success))&&Date.parse(s.last_success)<=now+300000}
  function sourceComplete(s){return s.status==='ok'||(s.status==='error'&&s.last_success_status==='ok')}
  function coverageHealth(data,day,now=Date.now()){
    if(!data||day<data.coverage.start||day>data.coverage.through)return {usable:false,publishers:0,partial:true};
    const groups=new Set(data.sources.filter(s=>sourceComplete(s)&&sourceUsable(data,s.id,now)).map(s=>s.publisher||({stadium_sports:'stadium',stadium_culture:'stadium',ifa_maccabi:'ifa',ifa_hapoel:'ifa'}[s.id]||s.id)));
    const stadiumGroups=[...groups].filter(p=>['stadium','city','maccabi','hapoel','ifa'].includes(p));
    // Two independent publishers, including an operator or city-wide calendar.
    // A duplicate feed or a nightclub alone cannot establish stadium coverage.
    return {usable:stadiumGroups.length>=2&&(groups.has('stadium')||groups.has('city')),publishers:groups.size,
      delayed:data.sources.some(s=>sourceComplete(s)&&sourceUsable(data,s.id,now)&&!sourceFresh(data,s.id,now)),
      partial:data.sources.some(s=>s.status!=='ok'||!sourceFresh(data,s.id,now))};
  }
  function coverageFresh(data,day,now=Date.now()){return coverageHealth(data,day,now).usable}
  function eventsForDay(data,day){
    return (data?.games||[]).filter(g=>g.start&&g.end?dateAt(g.start)<=day&&dateAt(Date.parse(g.end)-1)>=day:g.d===day);
  }
  function windows(events,day){
    const intervals=events.filter(g=>g.start&&g.end).map(g=>[dateAt(g.start)<day?'00:00':timeAt(g.start),dateAt(g.end)>day?'24:00':timeAt(g.end)]).sort((a,b)=>a[0].localeCompare(b[0]));
    const out=[];
    for(const interval of intervals){const prev=out[out.length-1];if(prev&&interval[0]<=prev[1])prev[1]=prev[1]>interval[1]?prev[1]:interval[1];else out.push([...interval])}
    return out;
  }
  // Three answers only: probably busy, probably clear, or not sure. Any listed
  // event counts as busy, even with an unfinal time or disagreeing sources; the
  // backend already widens a disputed event to cover every published time.
  function assess(data,day,now=Date.now()){
    if(!data)return {state:'unknown',events:[],windows:[],reason:'unavailable'};
    const events=eventsForDay(data,day);
    if(events.length)return {state:'busy',events,windows:windows(events,day)};
    return coverageHealth(data,day,now).usable?{state:'clear',events:[],windows:[]}:{state:'unknown',events:[],windows:[],reason:day>data.coverage.through?'horizon':'stale'};
  }
  root.ParkingData={validate,fresh,dateAt,timeAt,sourceFresh,sourceUsable,coverageHealth,coverageFresh,eventsForDay,windows,assess};
  if(typeof module!=='undefined')module.exports=root.ParkingData;
})(typeof window!=='undefined'?window:globalThis);
