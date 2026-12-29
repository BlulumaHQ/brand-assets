#!/usr/bin/env python3
"""Round 2 regressions: one Undo = one step; sample status at midnight; timed redraw.
Run: python3 test/undo_test.py [rounds=300] [seed=1]"""
import json, os, pathlib, sys, datetime as dt, zoneinfo
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
HTML='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="margin:0">'+(HERE.parent/'app.html').read_text()
URL='http://lf.test/'; KEY='liftfree.v1'; TZ=zoneinfo.ZoneInfo('America/Vancouver')
ROUNDS=int(sys.argv[1]) if len(sys.argv)>1 else 300; SEED=int(sys.argv[2]) if len(sys.argv)>2 else 1
passed=0; fails=[]; errors=[]
def ok(c,n):
    global passed
    if c: passed+=1
    else: fails.append(n); print('FAIL',n)

# Runs inside the page: random actions through the real buttons, then Undo all the way.
FUZZ=r'''async seed=>{
 let s=seed*2654435761>>>0;const rnd=n=>{s^=s<<13;s>>>=0;s^=s>>17;s^=s<<5;s>>>=0;return s%n};
 const $=i=>document.getElementById(i),q=(x)=>[...document.querySelectorAll(x)],pick=a=>a[rnd(a.length)];
 const hit=sel=>{const e=typeof sel==='string'?pick(q(sel)):sel;if(!e)return false;e.click();return true};
 const yes=()=>{if($('gate'))hit('[data-a=gateyes]')};
 const blank=()=>({sample:true,hidden:[],bays:[{id:'b1',name:'Bay 1'},{id:'b2',name:'Bay 2'}],week:[0,1,2,3,4,5,6].map(i=>({open:i>0&&i<6,from:'08:00',to:'17:00'})),lunch:{on:true,from:'12:00',to:'13:00'},holidays:[],jobs:[]});
 const data=()=>{const r=localStorage.getItem('liftfree.v1');return r?JSON.parse(r).data:blank()};
 const view=()=>[$('jobs').textContent,$('hols').textContent,$('sampleBar').textContent,q('#setup input').map(e=>e.type==='checkbox'?e.checked:e.value).join('|')].join('\n');
 const snap=()=>({view:view(),data:JSON.stringify(data())});
 const same=(a,b)=>a.view===b.view&&a.data===b.data;
 const log=[],stack=[];let cur=snap();let n=0;
 /* a user press that changed the data is one Undo step */
 const step=()=>{const next=snap();if(next.data!==cur.data){stack.push(cur);cur=next}};
 const day=()=>'2027-0'+(1+rnd(3))+'-'+String(1+rnd(28)).padStart(2,'0');
 const acts={
  sdel(){const b=pick(q('#jobs [data-a=delask]'));if(!b)return;b.click();hit(b.closest('.box').querySelector('[data-a=del]'))},
  done(){hit('#jobs [data-a=done]')},
  add(){hit('[data-a=new]');$('ecar').value='R'+(++n);$('ehrs').value=String(1+rnd(5));$('edate').value=day();hit('[data-a=jobsave]');yes()},
  edit(){if(!hit('#jobs [data-a=edit]'))return;$('ecar').value='E'+(++n);hit('[data-a=jobsave]');yes()},
  book(){$('qh').value=String(1+rnd(8));$('qh').dispatchEvent(new Event('input'));$('qcar').value='B'+(++n);hit('#answers [data-a=book]');if($('gate')){yes();step();if(rnd(2))hit('#answers [data-a=book]')}},
  setup(){const k=rnd(4);if(k===0)$('bay0').value='Front'+rnd(3);else if(k===1)$('lon').checked=!$('lon').checked;else if(k===2)$('t1').value=pick(['16:00','17:00','18:00']);else $('bay2').value=$('bay2').value?'':'Third';hit('[data-a=setupsave]');yes()},
  holadd(){$('hdate').value=day();hit('[data-a=holadd]');yes()},
  holdel(){hit('[data-a=holdel]');yes()},
  wipe(){hit('[data-a=wipe]');hit('[data-a=wipeyes]')},
  clear(){hit('[data-a=clear]')},
  async imp(){
   const x=data();if(rnd(3)===0){}else if(rnd(2)){x.sample=true;x.hidden=[];x.jobs=[]}else{x.sample=false;x.hidden=[];x.holidays=[day()]}
   const dt=new DataTransfer();dt.items.add(new File([JSON.stringify({app:'liftfree',v:1,data:x})],'b.json'));$('file').files=dt.files;$('file').dispatchEvent(new Event('change'));
   for(let i=0;i<200&&!q('[data-a=impyes]').length;i++)await new Promise(r=>setTimeout(r,2));hit('[data-a=impyes]')}
 };
 const names=Object.keys(acts);
 /* half the rounds start the way the review did: get rid of every sample first */
 const lead=seed%2?[pick(['sdel','done'])]:[];if(lead.length)lead.push(lead[0],lead[0]);
 for(let i=0;i<25;i++){
  const a=i<lead.length?lead[i]:pick(names);log.push(a);
  await acts[a]();
  if($('gate'))hit('[data-a=gateno]');hit('[data-a=cancel]');
  $('qh').value='';$('qh').dispatchEvent(new Event('input'));hit('[data-a=setupreset]');
  step();
 }
 const steps=stack.length;
 for(let i=stack.length-1;i>=0;i--){
  if($('undoBtn').disabled)return {bad:'undo ran out at step '+i,log};
  hit('#undoBtn');hit('[data-a=setupreset]');
  const got=snap(),want=stack[i];
  if(!same(got,want))return {bad:'undo '+(steps-i)+' of '+steps+' differs',log,got,want};
 }
 if(!$('undoBtn').disabled)return {bad:'undo left over',log};
 return {steps};
}'''

with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])
    def open_(when=dt.datetime(2026,12,29,9,0),stored=None,init=None):
        c=br.new_context(viewport={'width':390,'height':844},timezone_id='America/Vancouver')
        c.route('**/*',lambda r:r.fulfill(body=HTML,content_type='text/html') if r.request.url==URL else r.abort())
        pg=c.new_page(); pg.set_default_timeout(4000); pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.clock.install(time=when.replace(tzinfo=TZ))
        if init: pg.add_init_script(init)
        if stored is not None: pg.add_init_script("if(!sessionStorage.s){localStorage.setItem('%s',%s);sessionStorage.s=1}"%(KEY,json.dumps(json.dumps(dict(app='liftfree',v=1,data=stored)))))
        pg.goto(URL); return pg
    def tap(pg,sel): pg.wait_for_timeout(1250); pg.locator(sel).first.click()
    def saved(pg):
        s=pg.evaluate("localStorage.getItem('%s')"%KEY); return json.loads(s)['data'] if s else None
    def cars(pg): return [j['car'] for j in saved(pg)['jobs']]
    def case(f,*a):
        try: f(*a)
        except Exception as e: ok(False,f.__name__+': '+str(e).split('\n')[0])
        for c in br.contexts: c.close()
    def add(pg,name):
        tap(pg,'[data-a=new]'); pg.fill('#ecar',name); pg.fill('#ehrs','1'); tap(pg,'[data-a=jobsave]')
    def drop_all(pg,how):
        for i in range(3):
            if how=='delete': tap(pg,'#jobs [data-a=delask]'); tap(pg,'[data-a=del]')
            else: tap(pg,'#jobs [data-a=done]')

    def review_a(how):
        pg=open_(); drop_all(pg,how); add(pg,'REAL1'); ok(cars(pg)==['REAL1'],how+': added')
        tap(pg,'#undoBtn'); ok(cars(pg)==[] and 'REAL1' not in pg.inner_text('#jobs'),'A '+how+' all then add: one Undo removes it')
        for i in range(3): tap(pg,'#undoBtn')
        ok(pg.locator('#jobs [data-job]').count()==3 and pg.locator('#undoBtn').is_disabled(),'A '+how+': all the way back to 3 samples')
    def review_b():
        pg=open_(); drop_all(pg,'done'); add(pg,'REAL1'); add(pg,'REAL2')
        tap(pg,'#undoBtn'); ok(cars(pg)==['REAL1'],'B first Undo leaves REAL1')
        tap(pg,'#undoBtn'); ok(cars(pg)==[] and 'REAL2' not in pg.inner_text('#jobs'),'B second Undo leaves nothing')
    def review_c():
        pg=open_(); drop_all(pg,'delete'); pg.locator('summary:has-text("Days off")').click(); pg.fill('#hdate','2027-02-01'); tap(pg,'[data-a=holadd]')
        tap(pg,'#undoBtn'); ok(saved(pg)['holidays']==[] and '2027' not in pg.inner_text('#hols'),'C Undo removes the day off')

    def book_after_dropping():
        pg=open_(); drop_all(pg,'done'); pg.fill('#qcar','K'); tap(pg,'#answers [data-a=book]'); ok(saved(pg)['sample'] is False and cars(pg)==['K'],'booking after samples are gone turns sample mode off')
    def same_import_no_step():
        pg=open_(); drop_all(pg,'done'); add(pg,'K'); pg.locator('summary:has-text("Backup")').click()
        f=json.dumps(dict(app='liftfree',v=1,data=saved(pg)))
        pg.set_input_files('#file',files=[dict(name='b.json',mimeType='application/json',buffer=f.encode())]); tap(pg,'[data-a=impyes]'); tap(pg,'#undoBtn')
        ok(cars(pg)==[],'importing an identical backup takes no Undo step')
    def midnight(when,status):
        pg=open_(when=when); t=pg.locator('#jobs [data-job="s1"]').inner_text()
        ok(status in t,f'sample status at {when:%a %H:%M}: want {status}: '+t.replace('\n',' | ')[:110])
    def flips_while_open():
        pg=open_(when=dt.datetime(2026,12,29,7,59,50)); pg.locator('#jobs [data-job="s1"] [data-a=edit]').click(); pg.fill('#ecar','Typed early')
        pg.clock.run_for(20000); ok('In progress' in pg.inner_text('#jobs [data-job="s1"]'),'sample becomes in progress at opening')
        ok(pg.input_value('#ecar')=='Typed early','typing kept across opening')
        tap(pg,'[data-a=jobsave]'); tap(pg,'[data-a=gateyes]'); ok(saved(pg) is not None and cars(pg)==['Typed early'],'sample edit still saves after the 8:00 status change: '+pg.inner_text('body')[:0])

    def redraw_keeps_open():
        pg=open_(when=dt.datetime(2026,12,29,9,14))
        pg.locator('#jobs [data-a=delask]').first.click(); pg.clock.run_for('16:00')
        ok(pg.locator('#jobs [data-a=del]').count()==1,'delete question stays open across a quarter hour')
        tap(pg,'[data-a=del]'); ok(len(saved(pg)['hidden'])==1 and pg.locator('#jobs [data-job]').count()==2,'and its Yes still works: '+str(saved(pg) and saved(pg)['hidden']))
        pg=open_(when=dt.datetime(2026,12,29,9,14))
        pg.locator('summary:has-text("Backup")').click(); pg.locator('[data-a=wipe]').click()
        pg.locator('summary:has-text("Days off")').click(); pg.fill('#hdate','2027-02-01'); pg.fill('#qh','2'); pg.fill('#qcar','Half typed')
        pg.locator('summary:has-text("Bays and")').click(); pg.fill('#bay0','Half'); pg.fill('#fe','a@b'); pg.locator('[data-a=new]').click(); pg.fill('#ecar','Half job'); pg.fill('#ehrs','2.')
        pg.clock.run_for('31:00')
        ok([pg.input_value(s) for s in ('#hdate','#qh','#qcar','#bay0','#fe','#ecar','#ehrs')]==['2027-02-01','2','Half typed','Half','a@b','Half job','2.'],'half-typed fields kept')
        ok(pg.locator('[data-a=wipeyes]').count()==1,'delete-all question stays')
        pg=open_(when=dt.datetime(2026,12,29,9,14)); pg.fill('#qcar','G'); pg.locator('#answers [data-a=book]').first.click(); pg.clock.run_for('16:00')
        ok(pg.locator('#gate').count()==1,'start-own question stays')
        c=br.new_context(timezone_id='America/Vancouver'); c.route('**/*',lambda r:r.fulfill(body=HTML,content_type='text/html') if r.request.url==URL else r.abort())
        pg=c.new_page(); pg.clock.install(time=dt.datetime(2026,12,29,9,14,tzinfo=TZ)); pg.add_init_script("localStorage.setItem('liftfree.v1','{oops')"); pg.goto(URL)
        pg.locator('[data-a=freshask]').click(); pg.clock.run_for('16:00'); ok(pg.locator('[data-a=fresh]').count()==1,'start-over question stays')

    def fuzz():
        pg=open_(init="(()=>{let t=0;performance.now=()=>t+=5000})()"); total=0; bad=0
        for i in range(ROUNDS):
            pg.evaluate("localStorage.clear()"); pg.reload()
            r=pg.evaluate(FUZZ,SEED*100000+i)
            if 'bad' in r:
                bad+=1
                if bad<=2: print('round',i,r['bad'],r['log'],'\n got',str(r.get('got'))[:400],'\n want',str(r.get('want'))[:400])
            else: total+=r['steps']
        ok(bad==0,f'fuzz: {bad} of {ROUNDS} rounds broke'); print(f'fuzz: {ROUNDS} rounds x 25 actions, {total} undo steps checked in good rounds, {bad} broken rounds')

    for h in ('delete','done'): case(review_a,h)
    case(review_b); case(review_c); case(book_after_dropping); case(same_import_no_step)
    for w,s in ((dt.datetime(2026,12,29,0,0),'Booked'),(dt.datetime(2027,1,1,0,0),'Booked'),(dt.datetime(2027,3,15,7,59),'Booked'),(dt.datetime(2026,12,29,8,0),'In progress')): case(midnight,w,s)
    case(flips_while_open); case(redraw_keeps_open); case(fuzz)
    br.close()
ok(not errors,'no page errors '+str(errors[:3]))
print(f'{passed} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)
