#!/usr/bin/env python3
"""Phone (390x844) browser tests for app.html. Run: python3 test/browser_test.py"""
import json, os, pathlib, random, sys, datetime as dt
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); sys.dont_write_bytecode=True
src=(HERE/'reference.py').read_text().rsplit('\nmain()',1)[0]
ref={'__file__':str(HERE/'reference.py'),'__name__':'ref'}; exec(src,ref)
HTML='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="margin:0">'+(HERE.parent/'app.html').read_text()
URL='http://lf.test/'; KEY='liftfree.v1'
passed=0; fails=[]; errors=[]
def ok(cond,name):
    global passed
    if cond: passed+=1
    else: fails.append(name); print('FAIL',name)
def week(o='08:00',c='17:00',days=range(1,6)): return [dict(open=i in days,**{'from':o,'to':c}) for i in range(7)]
def data(jobs=(),bays=2,hol=(),sample=False,w=None,lunch=True):
    return dict(sample=sample,hidden=[],bays=[dict(id='b%d'%i,name='Bay %d'%(i+1)) for i in range(bays)],week=w or week(),lunch=dict(on=lunch,**{'from':'12:00','to':'13:00'}),holidays=list(hol),jobs=list(jobs))
def job(i,bay='b0',date='2026-12-29',time='08:00',mins=60,status='booked',car=None,lift=False,pd=''):
    return dict(id=i,bay=bay,car=car or 'Car '+i,customer='',minutes=mins,date=date,time=time,status=status,onLift=lift,partsDate=pd)
def wrap(d): return json.dumps(dict(app='liftfree',v=1,data=d))
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])
    ctxs=[]
    def open_(when=dt.datetime(2026,12,29,10,0),stored=None,raw=None,w=390,h=844,init=None,exact=False):
        c=br.new_context(viewport={'width':w,'height':h},timezone_id='America/Vancouver',accept_downloads=True); ctxs.append(c)
        c.route('**/*',lambda r:r.fulfill(body=HTML,content_type='text/html') if r.request.url==URL else r.abort())
        pg=c.new_page(); pg.on('pageerror',lambda e:errors.append(str(e))); pg.on('console',lambda m:m.type=='error' and errors.append(m.text))
        z=when.replace(tzinfo=__import__('zoneinfo').ZoneInfo('America/Vancouver'))
        pg.clock.install(time=z-dt.timedelta(seconds=1) if exact else z)
        if exact: pg.clock.pause_at(z)
        if init: pg.add_init_script(init)
        s=raw if raw is not None else (wrap(stored) if stored is not None else None)
        if s is not None: pg.add_init_script("if(!sessionStorage.s){localStorage.setItem('%s',%s);sessionStorage.s=1}"%(KEY,json.dumps(s)))
        pg.goto(URL); return pg
    def done(pg): pg.context.close()
    def saved(pg):
        s=pg.evaluate("localStorage.getItem('%s')"%KEY); return json.loads(s)['data'] if s else None
    def cards(pg): return pg.locator('#jobs [data-job]').count()
    def dbl(pg,loc,gap):
        loc.scroll_into_view_if_needed(); b=loc.bounding_box(); x=b['x']+b['width']/2; y=b['y']+b['height']/2
        pg.mouse.click(x,y); pg.wait_for_timeout(gap); pg.mouse.click(x,y)
    def tap(pg,sel):
        pg.wait_for_timeout(1250); pg.locator(sel).first.click()

    def yes(pg):
        if pg.locator('#gate').count(): tap(pg,'[data-a=gateyes]')
    def book(pg):
        tap(pg,'[data-a=book]')
        if pg.locator('#gate').count(): tap(pg,'[data-a=gateyes]'); tap(pg,'[data-a=book]')
    # main flow
    pg=open_()
    ok(pg.locator('.opt').count()==3,'three options on open')
    bb=pg.locator('.opt').first.bounding_box(); ok(bb['y']+bb['height']<844,'main answer on first screen')
    ok('3 sample jobs and 0 of yours' in pg.inner_text('#sampleBar'),'sample count shown')
    pg.locator('[data-a=book]').first.click(); ok('Type the car' in pg.inner_text('#bookerr') and saved(pg) is None,'book without car refused')
    pg.fill('#qcar','Red Corolla'); book(pg)
    ok('Booked Red Corolla' in pg.inner_text('#booked') and len(saved(pg)['jobs'])==1,'one tap books')
    ok(pg.locator('.opt').count()==0 and pg.input_value('#qh')=='','answers cleared after booking')
    ok('Nothing was sent' in pg.inner_text('#booked'),'says nothing sent')
    ok(pg.inner_text('#sampleBar')=='' and cards(pg)==1,'samples gone once a real job exists')
    ok('clash' not in pg.inner_text('#jobs').lower(),'offered slot does not clash')
    done(pg)

    for gap in (350,600,900):
        pg=open_(); pg.fill('#qcar','A'); dbl(pg,pg.locator('[data-a=book]').first,gap); ok(saved(pg) is None and pg.locator('#gate').count()==1,f'double book on samples only asks {gap}'); done(pg)
        pg=open_(stored=data()); pg.fill('#qcar','A'); dbl(pg,pg.locator('[data-a=book]').first,gap); ok(len(saved(pg)['jobs'])==1,f'double book {gap}')
        tap(pg,'#undoBtn'); ok(saved(pg)['jobs']==[] and cards(pg)==0,f'undo booking {gap}')
        done(pg)
        pg=open_(stored=data([job('a',date='2027-01-04'),job('c',date='2027-01-05'),job('e',date='2027-01-06')]))
        pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=delask]').first,gap); ok(cards(pg)==3,f'double delete-ask does not confirm {gap}')
        pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=del]').first,gap); ok(len(saved(pg)['jobs'])==2 and cards(pg)==2,f'double confirm delete {gap}')
        pg.wait_for_timeout(1250); dbl(pg,pg.locator('#jobs [data-a=done]').first,gap); ok(sum(j['status']=='done' for j in saved(pg)['jobs'])==1,f'double done {gap}')
        tap(pg,'[data-a=new]'); pg.fill('#ecar','New one'); pg.fill('#ehrs','1'); pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=jobsave]'),gap); ok(len(saved(pg)['jobs'])==3,f'double save job {gap}')
        pg.locator('summary:has-text("Days off")').click()
        for v in ('2027-02-01','2027-02-02','2027-02-03'):
            pg.fill('#hdate',v); pg.wait_for_timeout(1250)
            if v=='2027-02-01': dbl(pg,pg.locator('[data-a=holadd]'),gap)
            else: pg.locator('[data-a=holadd]').click()
        ok(len(saved(pg)['holidays'])==3,f'double add day off {gap}')
        pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=holdel]').first,gap); ok(len(saved(pg)['holidays'])==2,f'regression: slow double tap removes one day off {gap}')
        pg.locator('summary:has-text("Bays and")').click(); pg.fill('#bay2','Third'); pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=setupsave]'),gap); ok(len(saved(pg)['bays'])==3,f'double save setup {gap}')
        pg.wait_for_timeout(1250); pg.locator('#undoBtn').click(); ok(len(saved(pg)['bays'])==2,f'one undo reverses setup once {gap}')
        pg.locator('summary:has-text("Backup")').click()
        pg.set_input_files('#file',files=[dict(name='b.json',mimeType='application/json',buffer=wrap(data([job('z')])).encode())])
        pg.locator('[data-a=impyes]').wait_for(); pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=impyes]'),gap); ok([j['id'] for j in saved(pg)['jobs']]==['z'],f'double replace {gap}')
        tap(pg,'[data-a=wipe]'); pg.wait_for_timeout(1250); dbl(pg,pg.locator('[data-a=wipeyes]'),gap); ok(saved(pg)['jobs']==[],f'double delete all {gap}')
        tap(pg,'#undoBtn'); ok(len(saved(pg)['jobs'])==1,f'one undo restores all {gap}')
        done(pg)
        pg=open_(); pg.wait_for_timeout(100); dbl(pg,pg.locator('[data-a=clear]'),gap); ok(cards(pg)==0 and saved(pg)['sample'] is False,f'double clear sample {gap}')
        tap(pg,'#undoBtn'); ok(cards(pg)==3,f'undo clear sample {gap}'); done(pg)

    # 20 steps, 20 undos
    pg=open_(stored=data()); pg.locator('summary:has-text("Days off")').click()
    for i in range(20):
        pg.fill('#hdate',f'2027-03-{i+1:02d}'); pg.wait_for_timeout(1210); pg.locator('[data-a=holadd]').click()
    ok(len(saved(pg)['holidays'])==20,'20 steps')
    for i in range(20): pg.wait_for_timeout(1210); pg.locator('#undoBtn').click()
    ok(saved(pg)['holidays']==[] and pg.locator('#undoBtn').is_disabled(),'20 undos')
    pg.fill('#hdate','2027-03-01'); tap(pg,'[data-a=holadd]'); tap(pg,'#undoBtn'); ok(saved(pg)['holidays']==[],'new action then one undo'); done(pg)
    pg=open_(stored=data()); pg.fill('#qcar','one'); pg.locator('[data-a=book]').first.click(); pg.fill('#qh','1'); pg.fill('#qcar','two'); tap(pg,'[data-a=book]')
    ok(len(saved(pg)['jobs'])==2,'two bookings in a row both kept'); done(pg)

    # sample data
    pg=open_(); pg.reload(); ok(cards(pg)==3 and saved(pg) is None,'untouched reload keeps samples')
    pg.locator('#jobs [data-a=edit]').first.click(); pg.fill('#ecar','My edited car'); tap(pg,'[data-a=jobsave]'); tap(pg,'[data-a=gateyes]')
    ok('My edited car' in pg.inner_text('#jobs') and pg.locator('#jobs [data-job]:has-text("My edited car") .tag').count()==0,'edited sample is mine')
    ok('Sample:' not in pg.inner_text('#jobs'),'editing a sample starts own schedule')
    ok(cards(pg)==1 and 'My edited car' in pg.inner_text('#jobs') and pg.inner_text('#sampleBar')=='','clear keeps mine and hides banner')
    pg.reload(); ok(cards(pg)==1,'cleared stays cleared'); done(pg)

    # storage full / blocked
    for name,init in (('full',"Storage.prototype.setItem=function(){throw new DOMException('q','QuotaExceededError')}"),('blocked',"Object.defineProperty(window,'localStorage',{get:function(){throw new Error('no')}})")):
        pg=open_(init=init); pg.fill('#qcar','Kept car'); book(pg)
        pg.clock.fast_forward(6000); pg.wait_for_timeout(200)
        ok('Kept car' in pg.inner_text('#jobs'),f'regression: booking stays when storage {name}')
        ok('torage' in pg.inner_text('#alerts') or 'save' in pg.inner_text('#alerts'),f'warned when {name}')
        pg.locator('summary:has-text("Backup")').click()
        with pg.expect_download() as d: tap(pg,'[data-a=export]')
        ok('Kept car' in open(d.value.path()).read(),f'backup has it when {name}'); done(pg)

    # damaged store, bad imports
    pg=open_(raw='{oops'); ok('cannot be read' in pg.inner_text('#alerts'),'damaged notice')
    pg.fill('#qcar','x'); book(pg); ok(pg.evaluate("localStorage.getItem('liftfree.v1')")=='{oops','damaged not overwritten')
    with pg.expect_download() as d: tap(pg,'[data-a=rawdl]')
    ok(open(d.value.path()).read()=='{oops','damaged downloadable'); done(pg)
    pg=open_(stored=data([job('a')])); pg.locator('summary:has-text("Backup")').click()
    bads=['{oops','[]','{"app":"x"}',wrap(data([job('a',mins=0)])),wrap(data([job('a',date='2101-01-01')])),wrap(data([job('a',time='08:07')])),wrap(data([job('a',bay='zz')])),wrap(data([job('a'),job('a')])),wrap(data([job('a',car='x'*41)])),wrap(dict(data(),bays=[]))]
    for i,b in enumerate(bads):
        pg.set_input_files('#file',files=[dict(name=f'{i}.json',mimeType='application/json',buffer=b.encode())]); pg.wait_for_selector('#imp .err')
        ok([j['id'] for j in saved(pg)['jobs']]==['a'],f'bad import {i} changes nothing')
    pg.set_input_files('#file',files=[dict(name='e.json',mimeType='application/json',buffer=wrap(data([job('a',car='🚗'*40)])).encode())]); pg.wait_for_selector('[data-a=impyes]'); ok(True,'40 emoji accepted by import')
    pg.locator('[data-a=impno]').click(); tap(pg,'[data-a=new]'); pg.fill('#ecar','🚗'*40); pg.fill('#ehrs','1'); tap(pg,'[data-a=jobsave]'); ok(len(saved(pg)['jobs'])==2,'40 emoji accepted by form'); done(pg)

    # export / import round trip
    pg=open_(when=dt.datetime(2026,12,31,16,0)); pg.fill('#qcar','Round'); book(pg)
    tap(pg,'[data-a=new]'); pg.fill('#ecar','Yesterday'); pg.fill('#edate','2026-12-30'); pg.fill('#etime','09:00'); pg.fill('#ehrs','16'); tap(pg,'[data-a=jobsave]')
    pg.fill('#qh','3'); snap=lambda g:[g.inner_text(s) for s in ('#answers','#jobs','#board','#alerts','#sampleBar')]
    a=snap(pg); pg.locator('summary:has-text("Backup")').click()
    with pg.expect_download() as d: tap(pg,'[data-a=export]')
    f=open(d.value.path()).read(); tap(pg,'[data-a=wipe]'); tap(pg,'[data-a=wipeyes]')
    pg.set_input_files('#file',files=[dict(name='r.json',mimeType='application/json',buffer=f.encode())]); tap(pg,'[data-a=impyes]')
    ok(snap(pg)==a,'round trip same screen'); ok('2027' in a[2],'year shown across new year'); done(pg)

    # two tabs
    pg=open_(stored=data()); p2=pg.context.new_page(); p2.on('pageerror',lambda e:errors.append(str(e))); p2.goto(URL)
    pg.fill('#qcar','Tab one'); pg.locator('[data-a=book]').first.click(); p2.wait_for_timeout(300)
    ok('Tab one' in p2.inner_text('#jobs'),'other tab updates')
    p2.fill('#qcar','Tab two'); p2.locator('[data-a=book]').first.click()
    ok(sorted(j['car'] for j in saved(p2)['jobs'])==['Tab one','Tab two'],'no overwrite between tabs')
    js=saved(p2)['jobs']; ok((js[0]['bay'],js[0]['time'])!=(js[1]['bay'],js[1]['time']),'second tab got a different slot')
    pg.wait_for_timeout(300); tap(pg,'#jobs [data-a=edit]'); pg.fill('#ecar','typing...')
    p2.wait_for_timeout(1250); p2.locator('#jobs [data-a=done]').first.click(); pg.wait_for_timeout(300)
    ok(pg.input_value('#ecar')=='typing...','typing not overwritten by other tab')
    tap(pg,'[data-a=jobsave]'); ok('changed somewhere else' in pg.inner_text('#eerr') and sum(j['status']=='done' for j in saved(pg)['jobs'])==1,'stale edit refused'); done(pg)

    # parts rules (regression)
    for pdv,label in (('2026-12-28','expired'),('','unknown')):
        pg=open_(stored=data([job('a',status='parts',lift=True,pd=pdv,date='2026-12-22')],bays=2))
        t=pg.inner_text('#answers'); ok('Bay 1' not in t and 'Bay 2' in t,f'regression: {label} parts bay never offered')
        ok('Bay 1 gets no automatic times' in pg.inner_text('#alerts'),f'{label} reminder'); done(pg)
    pg=open_(stored=data([job('a',status='parts',lift=True,pd='2026-12-29',date='2026-12-22',mins=120)],bays=1),exact=True)
    ok('drop off Today, Tue Dec 29 at 1:00 pm' in pg.locator('.opt').first.inner_text(),'parts due today counts from now')
    pg.clock.set_system_time(dt.datetime(2026,12,30,8,0,tzinfo=__import__('zoneinfo').ZoneInfo('America/Vancouver'))); pg.clock.fast_forward(6000)
    ok('no time to offer' in pg.inner_text('#answers').lower(),'parts date expires overnight'); done(pg)
    pg=open_(stored=data([job('a',status='parts',lift=True,pd='',date='2026-12-22')],bays=1),exact=True); pg.locator('#jobs [data-a=edit]').click(); pg.select_option('#est','progress')
    ok(pg.input_value('#edate')=='2026-12-29' and pg.input_value('#etime')=='10:00','resume moves start to now'); done(pg)

    # conflict: a delay flags, never moves
    pg=open_(stored=data([job('a',mins=60,date='2026-12-30'),job('c',date='2026-12-30',time='09:00')],bays=1))
    tap(pg,'#jobs [data-a=edit]'); pg.fill('#ehrs','3'); tap(pg,'[data-a=jobsave]')
    ok('Clash with Car c' in pg.inner_text('#jobs') and saved(pg)['jobs'][1]['time']=='09:00','delay flags clash and moves nothing'); done(pg)

    # time edges
    T=dt.datetime
    for when,exp,name in ((T(2026,12,29,0,0,0),'drop off Today, Tue Dec 29 at 8:00 am','regression: midnight is the new day'),
        (T(2026,12,29,11,45),'Today, Tue Dec 29 at 11:45 am','before lunch'),(T(2026,12,29,12,0),'Today, Tue Dec 29 at 1:00 pm','lunch start'),
        (T(2026,12,29,13,0),'Today, Tue Dec 29 at 1:00 pm','lunch end'),(T(2026,12,29,17,0),'Tomorrow, Wed Dec 30 at 8:00 am','at close'),
        (T(2027,1,2,10,0),'Mon Jan 4 at 8:00 am','weekend'),(T(2027,3,14,10,0),'Tomorrow, Mon Mar 15 at 8:00 am','DST day')):
        pg=open_(when=when,stored=data(bays=1),exact=True); ok(exp in pg.locator('.opt').first.inner_text(),name); done(pg)
    pg=open_(stored=data(bays=1,hol=['2026-12-29'])); ok('Tomorrow' in pg.locator('.opt').first.inner_text(),'day off skipped'); done(pg)
    pg=open_(when=T(2027,3,12,16,0),stored=data(bays=1),exact=True); pg.fill('#qh','9'); ok('Expected ready Mon Mar 15 at 5:00 pm' in pg.locator('.opt').first.inner_text(),'9 h across DST weekend is wall clock'); done(pg)
    pg=open_(when=T(2026,12,29,11,45,30),stored=data(bays=1),exact=True); ok('1:00 pm' in pg.locator('.opt').first.inner_text(),'seconds past the slot round up'); done(pg)
    pg=open_(when=T(2026,12,31,23,59,50),stored=data(bays=1,w=week(days=range(7))))
    ok('Tomorrow, Fri Jan 1, 2027' in pg.inner_text('#answers'),'new year next day'); pg.clock.fast_forward(20000)
    ok('Today, Fri Jan 1' in pg.inner_text('#answers') and 'Today, Fri Jan 1' in pg.inner_text('#board'),'rolls over midnight while open'); done(pg)

    # bad input
    pg=open_(stored=data())
    for v,part in (('','not filled'),('0','0 hours'),('-2','number of hours'),('abc','number of hours'),('201','over 200'),('1e9','number of hours'),('1.1','quarter'),('99999999999','over 200')):
        pg.fill('#qh',v); t=(pg.inner_text('#answers')+pg.inner_text('#qerr')).lower(); ok(part in t and pg.locator('.opt').count()==0,f'hours {v!r}')
    pg.fill('#qh','90'); ok('Reads as 90 h of work' in pg.inner_text('#qread'),'90 read back')
    pg.locator('[data-a=new]').click()
    def bad(f,v,part,name):
        pg.fill('#ecar','c'); pg.fill('#ehrs','1'); pg.fill('#edate','2026-12-29'); pg.fill('#etime','08:00'); pg.fill(f,v); tap(pg,'[data-a=jobsave]')
        ok(part in pg.inner_text('#eerr') and saved(pg)['jobs']==[],name)
    bad('#ecar','  ','Type the car','blank car'); bad('#ehrs','','Not filled','blank hours'); bad('#edate','1999-12-31','2000 to 2100','year 1999'); bad('#edate','2101-01-01','2000 to 2100','year 2101'); bad('#etime','08:10','quarter','off grid'); bad('#ecar','é'*41,'over 40','long car')
    pg.locator('summary:has-text("Bays and")').click()
    for i in (0,1): pg.fill(f'#bay{i}','')
    tap(pg,'[data-a=setupsave]'); ok('1 to 4 bays' in pg.inner_text('#serr'),'no bays refused'); done(pg)
    pg=open_(stored=data([job('a',date='2027-01-04')])); pg.locator('summary:has-text("Bays and")').click(); pg.fill('#bay0',''); tap(pg,'[data-a=setupsave]')
    ok('still on the bay' in pg.inner_text('#serr') and len(saved(pg)['bays'])==2,'bay with jobs cannot be removed'); done(pg)

    # layout, keyboard, form
    for wdt,hh in ((390,844),(1440,900)):
        pg=open_(w=wdt,h=hh); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.locator('[data-a=new]').click(); pg.select_option('#est','parts')
        ok(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'no sideways scroll {wdt}')
        small=pg.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]):not(.hp),select,summary,label.check')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43.5).map(e=>e.outerHTML.slice(0,60))")
        ok(not small,f'44px targets {wdt} {small}')
        ok(pg.evaluate("[...document.querySelectorAll('input:not([type=hidden]):not(.hp),select,textarea')].every(e=>e.labels.length)"),'labels'); done(pg)
    pg=open_(stored=data()); pg.fill('#qcar','Keys'); pg.locator('[data-a=book]').first.focus(); pg.keyboard.press('Enter'); ok(len(saved(pg)['jobs'])==1,'keyboard books')
    pg.evaluate("window.n=0;document.querySelector('[data-signup]').addEventListener('submit',e=>{e.preventDefault();window.n++})")
    pg.fill('#fe','a@b.co'); pg.check('[name=consent]'); pg.locator('[data-signup] button').click(); ok(pg.evaluate('window.n')==1,'feedback submit not blocked'); done(pg)

    # every number on screen against the brute-force reference
    def clock(m): return f'{(m//60+11)%12+1}:{m%60:02d} {"am" if m<720 or m//60==24 else "pm"}'
    def dayname(d,today):
        x=dt.date(1970,1,1)+dt.timedelta(d); s=f'{x:%a %b} {x.day}'
        if x.year!=(dt.date(1970,1,1)+dt.timedelta(today)).year: s+=f', {x.year}'
        return ('Today, ' if d==today else 'Tomorrow, ' if d==today+1 else '')+s
    hrs=lambda m:' '.join(x for x in (f'{m//60} h' if m//60 else '',f'{m%60} min' if m%60 else '') if x) or '0 h'
    r=random.Random(11); mism=0; n=0; values=0
    while n<60:
        d,base,nowm,_,W=ref['rnd'](r)
        W=W or 120
        if W>12000: continue
        n+=1
        for j in d['jobs']: j['car']=j['id']
        d.update(sample=False,hidden=[])
        x=dt.date(1970,1,1)+dt.timedelta(base); h,m=divmod(nowm,60)
        if x==dt.date(2027,3,14) and h==2: h=3
        when=dt.datetime(x.year,x.month,x.day,h,m)
        pg=open_(when=when,stored=d)
        pg.clock.pause_at((when+dt.timedelta(seconds=30)).replace(tzinfo=__import__('zoneinfo').ZoneInfo('America/Vancouver')))
        pg.fill('#qh',str(W/60).removesuffix('.0'))
        e=ref['evaluate'](d,base,h*60+m,True,W)
        at=lambda t:f'{dayname(t//1440,base)} at {clock(t%1440)}'
        names={b['id']:b['name'] for b in d['bays']}
        exp=[f"{names[o['bay']]}: drop off {at(o['s'])}|Expected ready {at(o['e'])}" for o in e['options']]
        got=pg.eval_on_selector_all('.opt div',"a=>a.map(x=>x.querySelector('strong').textContent+'|'+x.querySelector('span').textContent)")
        expb=[('Closed' if c['state']=='closed' else 'Blocked, finish not known' if c['state']=='blocked' else hrs(c['free'])+' free' if c['free'] else 'No free time') for row in e['board'] for c in row['cells']]
        gotb=pg.eval_on_selector_all('#board .free','a=>a.map(x=>x.textContent)')
        ready={i:('Expected ready '+at(s['b']) if s['b']<10**15 else 'Finish not known') for i,s in e['spans'].items()}
        jt=dict(pg.eval_on_selector_all('#jobs [data-job]','a=>a.map(x=>[x.dataset.job,x.textContent])'))
        values+=len(exp)*2+len(expb)+len(ready)
        if exp!=got or expb!=gotb or any(('The shop is closed at this drop-off time' in t)!=(i in e['closed']) for i,t in jt.items()) or any(v not in jt.get(i,'') or jt[i].count('Clash with')!=len(e['clashes'].get(i,[])) for i,v in ready.items()):
            mism+=1
            if mism<3: print(when,W,exp,got,expb[:6],gotb[:6],json.dumps(d))
        done(pg)
    ok(mism==0,f'screen vs reference: {n} boards, {values} values, {mism} mismatched'); print(f'screen vs reference: {n} boards, {values} values, {mism} mismatched')

    br.close()
ok(not errors,'no console errors '+str(errors[:3]))
print(f'{passed} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)
