// Loads the logic block straight out of app.html and replays scenarios from stdin.
const fs=require('fs'),path=require('path');
const html=fs.readFileSync(path.join(__dirname,'..','app.html'),'utf8');
const src=html.split('/*LOGIC-START*/')[1].split('/*LOGIC-END*/')[0];
const L=new Function(src+'\nreturn {act,view,validate,emptyState,sampleState,plotHistory,personHistory,activePlots,seasonPreview};')();
function translate(s,e){ // names and labels -> ids ('?' when there is no such thing)
  const plot=l=>(L.activePlots(s).find(p=>p.label.toLowerCase()===String(l).toLowerCase())||{id:'?'}).id;
  const person=n=>(s.people.find(p=>p.name===n)||{id:'?'}).id;
  const o=Object.assign({},e);
  if(['editPlot','retirePlot'].includes(e.type))o.id=plot(e.plot);
  if(e.type==='addGardener')o.plotId=plot(e.plot);
  if(e.type==='offer'){o.plotId=plot(e.plot);o.personId=person(e.person)}
  if(e.type==='outcome'){const id=plot(e.plot);o.offerId=(s.offers.find(x=>!x.outcome&&x.plotId===id)||{id:'?'}).id}
  if(['editPerson','hold','release','removePerson','giveUp','editGardener','logHours','renew','markPaid'].includes(e.type))o.id=person(e.person);
  return o}
function entry(h){if(h.kind==='offered')return [h.kind,h.pos,h.made,h.replyBy,h.passed.map(x=>[x.name,x.pos,x.code,x.info])];
  if(['paid','unpaid','corrected'].includes(h.kind))return [h.kind,h.fee,h.paidOn,h.due,h.amt,h.season];
  if(['accepted','declined','noreply','withdrawn'].includes(h.kind))return [h.kind,h.moved===undefined?null:h.moved];return [h.kind]}
function canon(s,today){
  const v=L.view(s,today),byId=(l,i)=>l.find(x=>x.id===i);
  return {season:s.settings.season,
    plots:v.plots.map(x=>[x.plot.label,x.plot.size,x.state,x.plot.openSince,x.gardener?x.gardener.name:null,x.offer?[byId(s.people,x.offer.personId).name,x.offer.made,x.offer.replyBy,x.lapsed]:null]),
    queue:v.queue.map(x=>[x.person.name,x.pos,x.initials,x.person.hold?x.person.hold.reason:null,x.offer?byId(s.plots,x.offer.plotId).label:null]),
    sugg:v.suggestions.map(g=>[g.plot.label,g.person?g.person.name:null,g.pos,g.passed.map(x=>[x.name,x.pos,x.code,x.info])]),
    live:v.live.map(x=>[x.plot.label,x.person.name,x.lapsed]),
    gardeners:v.gardeners.map(g=>[g.person.name,g.plot.label,g.person.fee,g.person.paidOn,g.person.reqQ,g.logged,g.short,g.owes,g.renewed,g.person.paid,g.over]),
    totals:['open','offer','gardened','waiting','held','lapsed','notRenewed','owing','owed','short','overCount','overSum'].map(k=>v.totals[k]),
    preview:L.seasonPreview(s),
    plotHistory:s.plots.map(p=>L.plotHistory(s,p.id).map(entry)),
    personHistory:s.people.map(p=>[p.name,L.personHistory(s,p.id).map(entry)])}}
const out=[];
for(const sc of JSON.parse(fs.readFileSync(0,'utf8'))){
  if(sc.legacy){const s=L.validate(sc.legacy);const again=L.validate(JSON.parse(JSON.stringify(s)));const bare=JSON.parse(JSON.stringify(s));bare.people.forEach(p=>delete p.paid);
    out.push({view:canon(s,sc.today),stable:JSON.stringify(again)===JSON.stringify(s),kept:JSON.stringify(bare)===JSON.stringify(sc.legacy)});continue}
  let s=L.emptyState(sc.start),stack=[],seasonBad=null;const steps=[];
  for(const [e,today] of sc.steps){
    let ok=true;
    if(e.type==='undo'){if(stack.length)s=stack.pop();else ok=false}
    else try{const before=L.seasonPreview(s),n=L.act(s,translate(s,e),today);
      if(e.type==='newSeason'){const w=L.view(n,today),t=w.totals;if(!(w.gardeners.length===before.gardeners&&t.owed===before.after&&t.owing===(before.fee?before.gardeners:0)&&t.overSum===0&&w.gardeners.every(g=>g.person.paid===0&&g.person.paidOn===null&&g.person.fee===before.fee&&g.person.reqQ===before.reqQ&&!g.renewed)&&w.gardeners.reduce((a,g)=>a+g.logged,0)===before.nextQ))seasonBad='new season differs from what the box said'}
      stack.push(s);if(stack.length>30)stack.shift();s=n}catch(x){if(!x.bad)throw x;ok=false}
    /* each person's payment lines of a season must add up to what is recorded as paid */
    for(const p of s.people){const lines=L.personHistory(s,p.id).filter(h=>h.personId===p.id&&h.amt!==undefined);const y=p.status==='gardener'?s.settings.season:lines.length?lines[lines.length-1].season:0;
      const sum=lines.filter(h=>h.season===y).reduce((t,h)=>t+h.amt,0);if((p.status==='gardener'||p.paid)&&sum!==p.paid)seasonBad='payment lines of '+p.name+' add up to '+sum+', paid '+p.paid}
    let roundtrip=true;try{roundtrip=JSON.stringify(L.validate(JSON.parse(JSON.stringify(s))))===JSON.stringify(L.validate(L.validate(s)))&&JSON.stringify(canon(L.validate(s),today))===JSON.stringify(canon(s,today))}catch(x){roundtrip=x.message}
    if(seasonBad){roundtrip=seasonBad;seasonBad=null}
    steps.push({ok,roundtrip,view:canon(s,today)});
  }
  out.push(steps)}
process.stdout.write(JSON.stringify(out));
