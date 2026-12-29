#!/usr/bin/env python3
"""Round 1 review regressions. Run: python3 test/regress_test.py"""
import json, os, pathlib, sys, datetime as dt, zoneinfo
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
HTML='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="margin:0">'+(HERE.parent/'app.html').read_text()
URL='http://lf.test/'; KEY='liftfree.v1'; TZ=zoneinfo.ZoneInfo('America/Vancouver')
passed=0; fails=[]; errors=[]
def ok(c,n):
    global passed
    if c: passed+=1
    else: fails.append(n); print('FAIL',n)
def data(jobs=(),sample=False):
    return dict(sample=sample,hidden=[],bays=[dict(id='b0',name='Bay 1')],week=[dict(open=0<i<6,**{'from':'08:00','to':'17:00'}) for i in range(7)],lunch=dict(on=True,**{'from':'12:00','to':'13:00'}),holidays=[],jobs=list(jobs))
def job(i,date,time): return dict(id=i,bay='b0',car='Car '+i,customer='',minutes=60,date=date,time=time,status='booked',onLift=False,partsDate='')
def wrap(d): return json.dumps(dict(app='liftfree',v=1,data=d))
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])
    def open_(stored=None,raw=None,when=dt.datetime(2026,12,29,9,0),init=None):
        c=br.new_context(viewport={'width':390,'height':844},timezone_id='America/Vancouver',accept_downloads=True)
        c.route('**/*',lambda r:r.fulfill(body=HTML,content_type='text/html') if r.request.url==URL else r.abort())
        pg=c.new_page(); pg.set_default_timeout(3000); pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.clock.install(time=when.replace(tzinfo=TZ))
        s=raw if raw is not None else (wrap(stored) if stored is not None else None)
        if s is not None: pg.add_init_script("if(!sessionStorage.s){localStorage.setItem('%s',%s);sessionStorage.s=1}"%(KEY,json.dumps(s)))
        if init: pg.add_init_script(init)
        pg.goto(URL); return pg
    def saved(pg):
        s=pg.evaluate("localStorage.getItem('%s')"%KEY)
        try: return json.loads(s)['data']
        except Exception: return None
    def tap(pg,sel): pg.wait_for_timeout(1250); pg.locator(sel).first.click()
    def case(f):
        try: f()
        except Exception as e: ok(False,f.__name__+': '+str(e).split('\n')[0])
        for c in br.contexts: c.close()

    def samples_never_touch_real():
        pg=open_(); ok('sample jobs' in pg.inner_text('#answers').lower(),'answers labelled as sample')
        pg.fill('#qcar','Real red Corolla'); pg.locator('[data-a=book]').first.click()
        ok('Start your own schedule' in pg.inner_text('body') and saved(pg) is None,'asks before first real booking')
        tap(pg,'[data-a=gateno]'); ok(saved(pg) is None and pg.locator('#jobs [data-job]').count()==3,'cancel changes nothing')
        tap(pg,'[data-a=book]'); tap(pg,'[data-a=gateyes]')
        ok(saved(pg)['jobs']==[] and saved(pg)['sample'] is False,'cleared, not yet booked')
        ok('Today, Tue Dec 29 at 9:15' in pg.locator('.opt').first.inner_text(),'new times without samples')
        tap(pg,'[data-a=book]'); ok(saved(pg)['jobs'][0]['date']=='2026-12-29','real car booked today')
        pg.clock.set_system_time(dt.datetime(2026,12,30,9,0,tzinfo=TZ)); pg.reload()
        ok('clash' not in pg.inner_text('body').split('How it counts')[0].lower().replace('clashes are','') and 'Sample' not in pg.inner_text('#jobs'),'no sample clash next day')
        pg=open_(); pg.fill('#qcar','X'); pg.locator('[data-a=book]').first.click(); tap(pg,'[data-a=gateyes]'); tap(pg,'#undoBtn')
        ok(pg.locator('#jobs [data-job]').count()==3,'undo brings samples back')
        for what in ('hol','new','edit','setup'):
            pg=open_()
            if what=='hol': pg.locator('summary:has-text("Days off")').click(); pg.fill('#hdate','2027-01-05'); pg.locator('[data-a=holadd]').click()
            elif what=='new': pg.locator('[data-a=new]').click(); pg.fill('#ecar','Mine'); pg.fill('#ehrs','1'); tap(pg,'[data-a=jobsave]')
            elif what=='edit': pg.locator('#jobs [data-a=edit]').first.click(); pg.fill('#ecar','Mine'); tap(pg,'[data-a=jobsave]')
            else: pg.locator('summary:has-text("Bays and")').click(); pg.fill('#bay0','Front'); tap(pg,'[data-a=setupsave]')
            ok(saved(pg) is None,what+' asks first'); tap(pg,'[data-a=gateyes]'); d=saved(pg)
            ok(d['sample'] is False and {'hol':len(d['holidays'])==1,'new':[j['car'] for j in d['jobs']]==['Mine'],'edit':[j['car'] for j in d['jobs']]==['Mine'],'setup':d['bays'][0]['name']=='Front'}[what],what+' applied after yes')
    def import_over_damaged():
        for btn in ('import','fresh'):
            pg=open_(raw='{oops')
            if btn=='import':
                pg.locator('summary:has-text("Backup")').click(); pg.set_input_files('#file',files=[dict(name='b.json',mimeType='application/json',buffer=wrap(data([job('z','2027-01-05','08:00')])).encode())]); pg.locator('[data-a=impyes]').click()
            else: tap(pg,'[data-a=freshask]'); tap(pg,'[data-a=fresh]')
            d=saved(pg); ok(d is not None and len(d['jobs'])==(1 if btn=='import' else 0),btn+' over damaged really written')
            ok(pg.evaluate("localStorage.getItem('liftfree.v1.damaged')")=='{oops',btn+' keeps damaged copy'); pg.reload(); ok('cannot be read' not in pg.inner_text('body'),btn+' survives reload')
        for name,raw in (('damaged+full','{oops'),('full',wrap(data()))):
            pg=open_(raw=raw,init="Storage.prototype.setItem=function(){throw new Error('full')}")
            pg.locator('summary:has-text("Backup")').click(); pg.set_input_files('#file',files=[dict(name='b.json',mimeType='application/json',buffer=wrap(data([job('z','2027-01-05','08:00')])).encode())]); tap(pg,'[data-a=impyes]')
            t=pg.inner_text('#imp'); ok('Restored' not in t and 'not ' in t.lower(),name+' import does not claim success')
            ok(pg.evaluate("localStorage.getItem('liftfree.v1')")==raw,name+' original untouched')
        pg=open_(stored=data(),init="Storage.prototype.setItem=function(){throw new Error('full')}")
        pg.fill('#qcar','K'); pg.locator('[data-a=book]').first.click()
        ok('NOT saved' in pg.inner_text('#booked') and 'NOT saved' in pg.inner_text('#undoMsg'),'booking says not saved')
    def closed_dropoff():
        MSG='The shop is closed at this drop-off time. Call the customer to change it.'
        for kind in 'ABCD':
            pg=open_(stored=data([job('a','2027-01-05','15:00' if kind=='B' else ('12:00' if False else '08:00') if kind!='C' else '11:00')]))
            if kind=='A':
                pg.locator('summary:has-text("Days off")').click(); pg.fill('#hdate','2027-01-05'); pg.locator('[data-a=holadd]').click(); note=pg.inner_text('#herr')+pg.inner_text('#hmsg')
            else:
                pg.locator('summary:has-text("Bays and")').click()
                if kind=='B': pg.fill('#t2','12:00')
                if kind=='C': pg.fill('#lf','11:00')
                if kind=='D': pg.uncheck('#o2')
                tap(pg,'[data-a=setupsave]'); note=pg.inner_text('#smsg')
            ok('1 job' in note and 'Car a' in note,kind+' told at once')
            ok(MSG in pg.inner_text('#jobs'),kind+' card'); ok(MSG in pg.inner_text('[data-day="2027-01-05"]'),kind+' board')
    def day_off_year():
        d=data(); d['holidays']=['2027-01-01','2026-12-31']; pg=open_(stored=d); pg.locator('summary:has-text("Days off")').click()
        t=pg.inner_text('#hols'); ok(t.count('2027')==1 and t.count('2026')==1,'year once: '+t.replace('\n',' '))
    def taps():
        pg=open_(stored=data()); pg.locator('summary:has-text("Days off")').click()
        for i in range(4): pg.fill('#hdate',f'2027-02-0{i+1}'); tap(pg,'[data-a=holadd]')
        pg.wait_for_timeout(1250); u=pg.locator('#undoBtn')
        for i in range(4): u.click(); pg.wait_for_timeout(320)
        ok(saved(pg)['holidays']==[],'four quick undos all count')
        pg=open_(stored=data()); pg.fill('#qcar','K'); pg.locator('[data-a=book]').first.focus(); pg.keyboard.press('Enter')
        ok(pg.evaluate("document.activeElement.id")=='booked','keyboard focus on result')
        ok('counts from now' in pg.inner_text('body'),'parts today explained')
        for what in ('cancel','input'):
            pg=open_(); pg.locator('#jobs [data-a=edit]').first.click(); pg.fill('#ecar','Mine'); tap(pg,'[data-a=jobsave]')
            if what=='cancel': tap(pg,'[data-a=cancel]')
            else: pg.fill('#ecar','Mine 2')
            ok(pg.locator('#gate').count()==0 and saved(pg) is None,'pending question dropped on '+what)
        pg=open_(stored=data(),init="Storage.prototype.setItem=function(){throw new Error('full')}")
        pg.fill('#qcar','Kept'); pg.locator('[data-a=book]').first.click(); pg.locator('summary:has-text("Backup")').click()
        pg.set_input_files('#file',files=[dict(name='b.json',mimeType='application/json',buffer=wrap(data()).encode())]); tap(pg,'[data-a=impyes]')
        pg.clock.fast_forward(6000); ok('Kept' in pg.inner_text('#jobs'),'failed import keeps unsaved booking')
    for f in (samples_never_touch_real,import_over_damaged,closed_dropoff,day_off_year,taps): case(f)
    br.close()
ok(not errors,'no page errors '+str(errors[:3]))
print(f'{passed} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)
