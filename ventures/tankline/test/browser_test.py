#!/usr/bin/env python3
"""Real-browser tests at 390x844. Run: python3 test/browser_test.py"""
import json, os, pathlib, datetime as dt
from playwright.sync_api import sync_playwright
APP=(pathlib.Path(__file__).resolve().parent.parent/'app.html').read_text()
PAGE='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>t</title></head><body style="margin:0">'+APP+'</body></html>'
URL='http://tankline.test/app'; passed=0; failed=[]; errors=[]
def ok(c,name):
    global passed
    if c: passed+=1
    else: failed.append(name); print('FAIL',name)
def ctx(b,w=390,h=844,init=None,clock=None):
    c=b.new_context(viewport={'width':w,'height':h},accept_downloads=True,timezone_id='America/Vancouver')
    c.route('**/*',lambda r:r.fulfill(body=PAGE,content_type='text/html') if r.request.url==URL else r.abort())
    if init: c.add_init_script(init)
    p=c.new_page(); p.on('pageerror',lambda e:errors.append(str(e))); p.on('console',lambda m:m.type=='error' and 'ERR_FAILED' not in m.text and errors.append(m.text))
    if clock: p.clock.install(time=clock)
    p.goto(URL); return c,p
head=lambda p:p.inner_text('#answer strong')
data=lambda p:json.loads(p.evaluate("localStorage.getItem('tankline-data')") or 'null')
stops=lambda p:p.locator('#route .card:not(.fill)').count()
fills=lambda p:p.locator('#route .fill').count()
types=lambda p:p.locator('#types .card').count()
gap=lambda p:p.wait_for_timeout(1250)
def press(p,sel): p.locator(sel).first.click()
def double(p,sel,ms):
    el=p.locator(sel).first; el.scroll_into_view_if_needed(); b=el.bounding_box(); x,y=b['x']+b['width']/2,b['y']+b['height']/2
    p.mouse.click(x,y); p.wait_for_timeout(ms); p.mouse.click(x,y); p.wait_for_timeout(100)
def add_type(p,name,use):
    gap(p); press(p,'[data-act=addtype]'); c=p.locator('#types .card').last
    c.locator('[data-t=tname]').fill(name)
    if use is not None: c.locator('[data-f=tuse]').fill(use)
def add_stop(p,name,typ):
    gap(p); p.fill('#a-name',name); p.select_option('#a-type',label=typ); press(p,'[data-act=addstop]')
def fresh(b,cap='50',res='0',start='10',**k):
    c,p=ctx(b,**k); press(p,'[data-act=clearsample]'); p.fill('#cap',cap); p.fill('#res',res); p.fill('#start',start); return c,p

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])

    # ---- main flow + regression: least amounts assume only the least was added before
    c,p=ctx(b)
    ok(p.is_visible('#sample') and 'Refill before stop' in head(p),'sample opens with an answer')
    box=p.locator('#answer').bounding_box(); ok(box['y']+box['height']<=844,'main answer on first screen')
    ok(head(p)==p.evaluate('tanklineView().head'),'screen headline equals engine')
    press(p,'[data-act=clearsample]')
    ok(not p.is_visible('#sample') and stops(p)==0 and p.input_value('#cap')=='' and p.input_value('#start')=='','clear sample empties untouched sample and hides notice')
    ok('Fill in' in head(p),'blank is not zero: asks to fill in')
    p.fill('#cap','50'); p.fill('#res','0'); p.fill('#start','10'); add_type(p,'Big','30')
    for n in ('A','B','C'): add_stop(p,n,'Big')
    ok(head(p)=='Refill before stop 1: add at least 20.0 gal to get through stop 1','first least amount')
    t=p.inner_text('#answer')
    ok('before stop 2 (B): add at least 30.0 gal to get through stop 2' in t and 'before stop 3 (C): add at least 30.0 gal to get through stop 3' in t,'REGRESSION later amounts assume least, not full')
    gap(p); press(p,'[data-act=putfill]'); gap(p)
    ok(fills(p)==1 and head(p)=='Refill before stop 2: add at least 30.0 gal to get through stop 2','put refill in route')
    for _ in range(2): press(p,'[data-act=putfill]'); gap(p)
    ok(head(p)=='Enough water for all 3 stops' and 'About 0.0 gal' in p.inner_text('#answer'),'all refills placed -> enough, exactly at reserve')
    ok(p.locator('#route [data-res], #route .res').first.inner_text().startswith('Leave') or 'Arrive' in p.inner_text('#route'),'levels per row shown')

    # ---- regression: a type with no amount is never 0
    add_type(p,'Unfilled',None); add_stop(p,'D','Unfilled')
    ok(head(p)=="Can't tell yet" and "No water amount for this stop" in p.inner_text('#route') and 'Enough' not in p.inner_text('#answer'),'REGRESSION unfilled type is not 0')
    p.locator('#types [data-f=tuse]').last.fill('0'); ok(head(p).startswith('Enough'),'typed 0 is accepted as 0')
    p.locator('#types [data-f=tuse]').last.fill(''); ok(head(p)=="Can't tell yet",'emptied again clears old answer')
    # too big
    p.locator('#types [data-f=tuse]').last.fill('60'); ok("won't fit in one tank" in head(p)+p.inner_text('#answer') and '10.0 gal' in p.inner_text('#answer'),'too big stop says so')
    c.close()

    # ---- regression: half typed tank box not overwritten when editing elsewhere
    c,p=ctx(b)
    p.fill('#cap',''); p.locator('#cap').press_sequentially('12'); p.locator('#res').fill('abc')
    ok(p.input_value('#cap')=='12' and p.input_value('#res')=='abc','REGRESSION text stays when moving to another box')
    gap(p); press(p,'[data-act=addtype]')
    ok(p.input_value('#res')=='abc' and p.input_value('#cap')=='12','REGRESSION text stays after a redraw')
    ok(head(p)=='Fix the box marked in red' and p.inner_text('#e-res')!='','bad text clears the answer')
    p.locator('#start').fill('7.'); ok(p.input_value('#start')=='7.','trailing dot not rewritten while typing')
    # junk
    for bad,word in (('-5','below zero'),('12,5','dot'),('abc','number'),('1.25','one decimal'),('99999999','Too big'),('1e9','number'),('500','tank holds')):
        p.fill('#res','10'); p.fill('#cap','100'); p.fill('#start',bad); ok(word in p.inner_text('#e-start') and head(p).startswith('Fix'),'junk '+bad)
    p.fill('#cap','0'); ok('more than 0' in p.inner_text('#e-cap'),'zero tank')
    p.fill('#cap','100'); p.fill('#res','100'); ok('less than the tank' in p.inner_text('#e-res'),'reserve = tank refused')
    p.fill('#res','10'); p.fill('#start','65.5'); p.locator('#cap').focus()
    before=data(p)['starts']
    for _ in range(5): gap(p); press(p,'[data-act=unit][data-id=L]'); gap(p); press(p,'[data-act=unit][data-id=gal]')
    ok(data(p)['starts']==before and p.input_value('#start')=='65.5' and p.input_value('#cap')=='100','unit round trip does not drift')
    gap(p); press(p,'[data-act=unit][data-id=L]'); ok(p.input_value('#cap')=='378.5' and '100.0 gal' in p.inner_text('#h-cap'),'litres really converted, reading shown')
    c.close()

    c,p=ctx(b); p.fill('#cap',''); p.fill('#cap','100'); p.fill('#res','200'); ok(p.inner_text('#e-res')!='','reserve refused')
    p.fill('#cap','300'); p.locator('h1').click(); ok(p.inner_text('#e-res')=='' and data(p)['tank']['res']['n']==2000,'refused box accepted once it fits'); c.close()
    c,p=ctx(b); press(p,'[data-act=done]'); ok(not p.is_visible('[data-act=learn]'),'no learn button yet')
    p.locator('#route [data-f=actual]').fill('18'); gap(p); press(p,'[data-act=learn]'); ok(p.locator('#types [data-f=tuse]').first.input_value()=='18','actual amount becomes the type amount'); c.close()

    # ---- slow double taps
    for ms in (350,600,900):
        c,p=ctx(b)
        double(p,'[data-act=clearsample]',ms); ok(stops(p)==0 and not p.is_visible('#sample'),f'{ms} clear sample')
        p.fill('#cap','50');p.fill('#res','0')
        gap(p); double(p,'[data-act=full]',ms); ok(p.input_value('#start')=='50',f'{ms} full tank')
        p.fill('#start','0')
        gap(p); double(p,'[data-act=addtype]',ms); ok(types(p)==1,f'{ms} add type once')
        p.locator('#types [data-f=tuse]').fill('30')
        gap(p); p.fill('#a-name','A'); p.select_option('#a-type',index=1); double(p,'[data-act=addstop]',ms); ok(stops(p)==1,f'{ms} add stop once')
        gap(p); p.fill('#a-name','B'); p.locator('#a-name').press('Enter'); p.wait_for_timeout(ms); p.locator('#a-name').press('Enter'); ok(stops(p)==2,f'{ms} Enter adds once')
        gap(p); double(p,'[data-act=putfill]',ms); ok(fills(p)==1,f'{ms} put refill once')
        gap(p); double(p,'[data-act=addfill]',ms); ok(fills(p)==2,f'{ms} add refill once')
        gap(p); add_stop(p,'C','New type'); gap(p)
        order=[i['id'] for i in data(p)['items']]
        double(p,'#route .card:not(.fill) >> nth=0 >> [data-act=down]',ms)
        ok(sum(x!=y for x,y in zip(order,[i['id'] for i in data(p)['items']]))==2,f'{ms} move happens once')
        gap(p); n=p.locator('[data-act=done]').first
        double(p,'[data-act=done]',ms); ok(n.is_checked() and sum(i.get('done') is True for i in data(p)['items'])==1,f'{ms} REGRESSION checkbox double tap stays ticked')
        gap(p); el=p.locator('label.tick:has([data-act=done]) span').first; double(p,'label.tick:has([data-act=done]) span',ms)
        ok(sum(i.get('done') is True for i in data(p)['items'])==0,f'{ms} label double tap toggles once')
        gap(p); k=len(data(p)['items']); double(p,'#route [data-act=del]',ms); ok(len(data(p)['items'])==k-1,f'{ms} REGRESSION delete double tap removes one row')
        gap(p); add_type(p,'Y','1'); gap(p); k=types(p); double(p,'[data-act=deltype]',ms); ok(types(p)==k-1,f'{ms} delete type once')
        gap(p); k=len(data(p)['items']); d0=data(p); double(p,'#undo',ms); ok(data(p)!=d0 and len(data(p)['types'])==2,f'{ms} undo')
        gap(p); s=json.dumps(data(p))
        p.set_input_files('#imp',files=[{'name':'a.json','mimeType':'application/json','buffer':s.encode()}]); p.wait_for_selector('#impbox:visible')
        double(p,'[data-act=impyes]',ms); ok(data(p)==json.loads(s) and not p.is_visible('#impbox'),f'{ms} import confirm once')
        gap(p); k=len(data(p)['items'])
        press(p,'#route [data-act=del]'); gap(p); press(p,'#route [data-act=del]'); ok(len(data(p)['items'])==k-2,f'{ms} two deliberate deletes both work')
        c.close()
    # different buttons quickly are not swallowed
    c,p=ctx(b); press(p,'[data-act=addtype]'); p.wait_for_timeout(100); press(p,'[data-act=addfill]'); ok(types(p)==4 and fills(p)==1,'different buttons back to back')
    c.close()

    # ---- 20 steps then 20 undos
    c,p=ctx(b,clock=dt.datetime(2026,12,29,9,0))
    snaps=[]
    norm=lambda: json.dumps([p.inner_text('#route'),p.inner_text('#types'),p.inner_text('#answer'),p.input_value('#cap'),p.input_value('#start'),p.is_visible('#sample')])
    acts=['addtype','addfill','up','del','done','full','unit:L','addfill','del','addtype','deltype','down','unit:gal','done','addfill','up','del','addtype','addfill','clearsample']
    for a in acts:
        p.clock.run_for(1500); snaps.append(norm())
        n,_,arg=a.partition(':'); sel=f'[data-act={n}]'+(f'[data-id={arg}]' if arg else '')
        if n=='up': sel='#route [data-act=up]'
        press(p,sel)
    ok(len(snaps)==20,'20 steps')
    good=True
    for i in range(19,-1,-1):
        p.clock.run_for(1500); press(p,'#undo'); 
        if norm()!=snaps[i]: good=False; print('undo diverged at',i,acts[i]); break
    ok(good,'20 undos give back each screen')
    # undo after new work keeps nothing lost from earlier
    p.clock.run_for(1500); press(p,'[data-act=addfill]'); p.clock.run_for(1500); press(p,'[data-act=addtype]'); p.clock.run_for(1500); press(p,'#undo')
    ok(types(p)==3 and fills(p)==1,'undo takes back only the last step')
    c.close()

    # ---- sample rules
    c,p=ctx(b); p.reload(); ok(p.is_visible('#sample') and stops(p)==4,'untouched sample survives reload')
    p.locator('#route details summary').first.click(); p.locator('#route [data-t=name]').first.fill('Real Ray')
    ok('(sample)' not in p.locator('#route .card').first.inner_text(),'edited row no longer says sample')
    gap(p); add_stop(p,'Mine','Sedan'); ok('Includes sample stops' in p.inner_text('#answer'),'mixing is stated')
    gap(p); press(p,'[data-act=clearsample]')
    ok(stops(p)==2 and 'Real Ray' in p.inner_text('#route') and 'Mine' in p.inner_text('#route'),'clear keeps edited and added')
    ok(not p.is_visible('#sample') and types(p)==1 and p.locator('#types [data-f=tuse]').input_value()=='','notice gone; used sample type kept with amount emptied')
    gap(p); press(p,'#undo'); ok(stops(p)==5 and p.is_visible('#sample'),'clear sample can be undone')
    c.close()

    # ---- storage full / blocked
    c,p=ctx(b,init="Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')}")
    press(p,'[data-act=addfill]'); gap(p); press(p,'[data-act=addtype]')
    ok(p.is_visible('#savewarn') and fills(p)==1 and types(p)==4,'full storage: warns and keeps new data'); c.close()
    c,p=ctx(b,init="Object.defineProperty(window,'localStorage',{get(){throw new DOMException('no','SecurityError')}})")
    press(p,'[data-act=addfill]'); ok(p.is_visible('#savewarn') and fills(p)==1 and 'stop' in head(p),'blocked storage still works'); c.close()
    c,p=ctx(b,init="if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('tankline-data','{broken')}")
    press(p,'[data-act=addfill]'); ok(p.is_visible('#corrupt') and p.evaluate("localStorage.getItem('tankline-data')")=='{broken','corrupt save not overwritten')
    gap(p)
    with p.expect_download() as d: press(p,'[data-act=dlbad]')
    ok(pathlib.Path(d.value.path()).read_text()=='{broken','corrupt save downloadable')
    gap(p); press(p,'[data-act=fresh]'); ok(data(p)['v']==1 and p.evaluate("Object.keys(localStorage).some(k=>k.includes('unreadable'))"),'start fresh keeps a copy'); c.close()

    # ---- import / export
    c,p=ctx(b); press(p,'[data-act=addtype]')
    for bad in ('{nope','[]','{"v":1}',json.dumps({**data(p),'items':[{'id':'a','k':'s','date':'1999-01-01'}]}),json.dumps({**data(p),'tank':{'cap':{'n':-1,'u':'gal'},'res':None}}),json.dumps({**data(p),'types':[{'id':'a"><img>','name':'x','use':None}]})):
        k=data(p); p.set_input_files('#imp',files=[{'name':'a.json','mimeType':'application/json','buffer':bad.encode()}]); p.wait_for_function("document.querySelector('#e-imp').textContent!=''")
        ok(data(p)==k and not p.is_visible('#impbox'),'bad import refused '+bad[:20])
    gap(p); press(p,'[data-act=unit][data-id=L]'); p.locator('#start').fill('200.5')
    screen=lambda: [p.inner_text('#answer'),p.inner_text('#route'),p.inner_text('#types'),p.input_value('#start'),p.input_value('#cap')]
    gap(p); want=screen()
    with p.expect_download() as d: press(p,'[data-act=export]')
    f=pathlib.Path(d.value.path()).read_bytes()
    c2,p2=ctx(b); p2.set_input_files('#imp',files=[{'name':'a.json','mimeType':'application/json','buffer':f}]); p2.wait_for_selector('#impbox:visible'); press(p2,'[data-act=impyes]')
    ok([p2.inner_text('#answer'),p2.inner_text('#route'),p2.inner_text('#types'),p2.input_value('#start'),p2.input_value('#cap')]==want,'export then import: same screen')
    gap(p2); press(p2,'#undo'); ok(p2.input_value('#cap')=='100','import can be undone'); c2.close(); c.close()

    # ---- two tabs
    c,p=ctx(b); press(p,'[data-act=addfill]'); q=c.new_page(); q.goto(URL)
    q.locator('[data-act=addtype]').click(); p.wait_for_timeout(300); ok(types(p)==4,'other tab shows the change')
    gap(p); press(p,'[data-act=addfill]'); q.wait_for_timeout(300)
    ok(len(data(p)['types'])==4 and fills(q)==2,'older tab does not overwrite newer')
    p.fill('#cap',''); p.locator('#cap').press_sequentially('8x'); gap(q); q.locator('[data-act=addtype]').click(); p.wait_for_timeout(300)
    ok(p.input_value('#cap')=='8x','text being typed survives the other tab'); c.close()

    # ---- midnight, new year, DST
    c,p=ctx(b,clock=dt.datetime(2026,12,31,23,59,0))
    p.clock.run_for(2000); p.locator('#route details summary').first.click(); p.locator('#route [data-t=name]').first.fill('Keep me')
    p.clock.run_for(1500); press(p,'[data-act=day][data-id="1"]'); p.clock.run_for(1500); p.fill('#a-name','Jan one'); press(p,'[data-act=addstop]')
    p.clock.run_for(1500); press(p,'[data-act=day][data-id="0"]'); p.clock.run_for(120000)
    ok('January 1, 2027' in p.inner_text('#datelabel') and 'Jan one' in p.inner_text('#route'),'midnight: tomorrow became today')
    p.clock.run_for(1500); press(p,'[data-act=day][data-id="-1"]'); ok('December 31, 2026' in p.inner_text('#datelabel') and 'Keep me' in p.inner_text('#route'),'yesterday keeps edited stop'); c.close()
    c,p=ctx(b,clock=dt.datetime(2027,3,13,23,59,30)); press(p,'[data-act=day][data-id="1"]'); ok('March 14, 2027' in p.inner_text('#datelabel'),'DST tomorrow')
    p.clock.run_for(60000); ok('March 15, 2027' in p.inner_text('#datelabel'),'DST rollover'); c.close()

    # ---- layout, keyboard, signup form
    for w,h in ((390,844),(1440,900)):
        c,p=ctx(b,w,h)
        for s in p.locator('#route details summary').all(): s.click()
        p.locator('#route [data-t=name]').first.fill('W'*40)
        press(p,'[data-act=done]')
        ok(p.evaluate('document.documentElement.scrollWidth')<=w,f'{w} no sideways scroll')
        small=p.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]):not([name=website]),select,textarea,summary,label.tick')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height<44}).map(e=>e.outerHTML.slice(0,60))")
        ok(not small,f'{w} 44px targets {small[:3]}')
        ok(p.locator('h1').count()==1,'one h1')
        p.evaluate("window.sent=0;document.querySelector('[data-signup]').addEventListener('submit',e=>{if(!e.defaultPrevented)window.sent++;e.preventDefault()})")
        p.fill('#f-email','a@b.co'); p.check('[name=consent]'); press(p,'[data-signup] button'); ok(p.evaluate('window.sent')==1,'signup submit not intercepted')
        p.locator('[data-act=addfill]').focus(); p.keyboard.press('Space'); ok(fills(p)==1,'keyboard works')
        c.close()
    b.close()
ok(not errors,'no console errors '+str(errors[:3]))
print(f'{passed} passed, {len(failed)} failed'); raise SystemExit(1 if failed else 0)
