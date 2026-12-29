#!/usr/bin/env python3
"""Regressions from acceptance rounds 1 and 2. Run: python3 test/regress_test.py"""
import pathlib
src=(pathlib.Path(__file__).parent/'browser_test.py').read_text()
exec(src.split('with sync_playwright() as pw:')[0])
def reload(p): p.reload()
def tank(b,cap='100',res='10',start='70',uses=()):
    c,p=fresh(b,cap,res,start)
    for i,u in enumerate(uses):
        add_type(p,f'T{i}',u); add_stop(p,f'S{i+1}',f'T{i}')
    p.locator('h1').click(); return c,p
def typed(p,sel,text):
    p.locator(sel).first.fill(''); p.locator(sel).first.press_sequentially(text)
def run(name,f,b):
    try: f(b)
    except Exception as e: ok(False,name+' crashed '+str(e)[:150])
def prefix(b):
    for sel,good,bad in (('#start','70','150'),('#res','10','150'),('#cap','100','100000'),('#start','70','70.25'),('#types [data-f=tuse]','15','15.55'),('#types [data-f=tuse]','15','100000')):
        for how in ('reload','litres'):
            c,p=tank(b,uses=['15']); before=data(p); typed(p,sel,bad)
            ok('Fix the box' in head(p),f'{sel} {bad}: no answer while refused')
            if how=='reload': reload(p)
            else: gap(p); press(p,'[data-act=unit][data-id=L]')
            d=data(p); ok(d['tank']==before['tank'] and d['starts']==before['starts'] and d['types']==before['types'],f'{sel} {bad} {how}: old value kept'); c.close()
    for sel in ('#route [data-f=use]','#route [data-f=actual]','#route [data-f=amt]'):
        c,p=tank(b,uses=['15'])
        if 'actual' in sel: press(p,'[data-act=done]')
        elif 'amt' in sel:
            gap(p); press(p,'[data-act=addfill]'); p.locator('#route [data-s=full]').select_option('0')
        else: p.locator('#route summary').first.click()
        typed(p,sel,'20'); p.locator('h1').click(); before=data(p)['items']; typed(p,sel,'20.55'); reload(p)
        ok(data(p)['items']==before,sel+' old value kept'); c.close()
    c,p=tank(b,uses=['15']); typed(p,'#start','55'); ok(data(p)['starts'] and '70' in json.dumps(data(p)['starts']) or data(p)['starts'][next(iter(data(p)['starts']))]['n']==700,'not saved before leaving')
    ok(p.evaluate('tanklineView().head')!=None,'preview'); p.locator('h1').click(); ok(list(data(p)['starts'].values())[0]['n']==550,'saved on leaving'); c.close()
def green(b):
    c,p=tank(b,start='25',uses=['15']); gap(p); press(p,'[data-act=unit][data-id=L]')
    ok('About 37.8 L left at the end (reserve 37.8 L)' in p.inner_text('#answer') and '37.8' in p.inner_text('#h-res') and p.input_value('#res')=='37.8','same rounding for the same amount'); c.close()
    c,p=tank(b,uses=['15']); gap(p); press(p,'[data-act=unit][data-id=L]'); typed(p,'#start','94.6')
    ok(head(p).startswith('Enough'),'a difference under 0.1 L is not a shortage'); c.close()
def fillbtn(b):
    c,p=tank(b,start='10',uses=['90']); gap(p); press(p,'[data-act=unit][data-id=L]'); gap(p); press(p,'[data-act=putfill]')
    t=p.inner_text('#route'); ok("won't fit" not in t and head(p).startswith('Enough'),'put refill: no false overflow')
    gap(p); press(p,'[data-act=unit][data-id=gal]'); ok("won't fit" not in p.inner_text('#route') and head(p).startswith('Enough') and p.input_value('#route [data-f=amt]')=='90','same after switching back')
    gap(p); press(p,'[data-act=unit][data-id=L]'); typed(p,'#route [data-f=amt]','340.7'); p.locator('h1').click(); ok("won't fit" not in p.inner_text('#route'),'typing the shown amount is not an overflow'); c.close()
def through(b):
    c,p=tank(b,start='30',uses=['15','15','15','15']); t=p.inner_text('#answer')
    ok(head(p)=='Refill before stop 2: add at least 40.0 gal to get through stop 4','headline says how far')
    ok('Stop 2 alone needs at least 10.0 gal' in t,'this stop alone'); c.close()
def times(b):
    c,p=tank(b,uses=['15','15']); p.locator('#route summary').nth(0).click(); p.locator('#route [data-t=time]').nth(0).fill('14:00'); p.locator('#route summary').nth(1).click(); p.locator('#route [data-t=time]').nth(1).fill('09:00')
    names=lambda:[i['name'] for i in data(p)['items']]
    ok('out of order' in p.inner_text('.tl') and names()==['S1','S2'],'warns, does not move')
    gap(p); p.locator('[data-act=sorttime]').click(timeout=2000); ok(names()==['S2','S1'] and not p.is_visible('[data-act=sorttime]'),'sort by time'); c.close()
def clearown(b):
    c,p=ctx(b); add_stop(p,'Mine','SUV'); t=p.inner_text('#sample'); ok('Mine' in t and 'keep' in t,'says which own stops use sample amounts')
    gap(p); press(p,'[data-act=clearsample]'); it=data(p)['items'][0]
    ok(it['use']=={'n':220,'u':'gal'} and 'Uses 22.0 gal' not in 'x' and data(p)['types'][0]['use'] is None,'amount kept on the stop'); c.close()
def midnight(b):
    c,p=ctx(b,clock=dt.datetime(2026,12,29,23,59,0)); press(p,'[data-act=clearsample]'); p.fill('#cap','100'); p.fill('#res','10'); p.fill('#start','70')
    p.clock.run_for(1500); press(p,'[data-act=addtype]'); p.clock.run_for(1500); p.fill('#a-name','Ann'); press(p,'[data-act=addstop]'); p.clock.run_for(1500); p.fill('#a-name','Bea'); press(p,'[data-act=addstop]')
    p.clock.run_for(1500); press(p,'[data-act=done]'); p.clock.run_for(120000); t=p.inner_text('.tl')
    ok('Ann (done)' in t and 'Bea (not done)' in t and 'each day' in t,'yesterday visible and explained'); c.close()
def focus(b):
    c,p=tank(b,uses=['15']); p.locator('[data-act=done]').focus(); p.keyboard.press('Space'); p.wait_for_timeout(100)
    ok(p.evaluate("document.activeElement.getAttribute('data-act')")=='done','focus stays on Done'); c.close()
def badtime(b):
    c,p=tank(b,uses=['15']); p.locator('#route summary').click(); el=p.locator('#route [data-t=time]'); el.fill('09:30'); el.focus(); p.keyboard.press('Backspace')
    ok(data(p)['items'][0]['time']=='09:30','half typed time does not wipe the saved time'); c.close()
def refill(p,amt=None):
    gap(p); press(p,'[data-act=addfill]')
    if amt is not None: p.locator('#route [data-s=full]').last.select_option('0'); p.locator('#route [data-f=amt]').last.fill(amt); p.locator('h1').click()
def plain(b,start,seq,cap='100',res='10'):
    """seq: ('s',use or None,done) stops, ('f',amount or None=fill up) refills"""
    c,p=tank(b,cap,res,start); n=0
    for x in seq:
        if x[0]=='f': refill(p,x[1]); continue
        add_type(p,f'T{n}',x[1]); add_stop(p,f'S{n+1}',f'T{n}'); n+=1
        if x[2]: gap(p); p.locator('[data-act=done]').last.click()
    p.locator('h1').click(); return c,p
ans=lambda p:p.inner_text('#answer')
def donefirst(b):
    c,p=plain(b,'50',[('s','30',False),('s','30',True)])
    ok(head(p)=='Refill before stop 1: add at least 20.0 gal to get through stop 1','r2-1 done stop used first: '+head(p))
    ok('Arrive 50.0 gal, leave 20.0 gal' in p.inner_text('#route') and 'Done stops are counted first' in ans(p),'r2-1 rows say the same')
    gap(p); press(p,'[data-act=putfill]'); ok(head(p)=='Enough water for all 2 stops' and 'About 10.0 gal' in ans(p),'r2-1 put refill is still to do: '+ans(p)); c.close()
    c,p=plain(b,'50',[('s','30',True),('f','40'),('s','30',True),('s','40',False)])
    ok(head(p).startswith('Refill before stop 3: add at least 20.0') and 'Counted as done' in p.inner_text('#route'),'r2-1 refill between done stops happened: '+head(p)); c.close()
def bigstop(b):
    for seq,start,want in (([('s','30',False),('f','40'),('s','95',False)],'10','30.0'),([('s','22',False),('f','30'),('s','95',False)],'10','22.0'),([('s','23.7',False),('f','40'),('s','95',False)],'10','23.7'),([('s','30',False),('f',None),('s','95',False)],'10','30.0')):
        c,p=plain(b,start,seq)
        ok(head(p)==f'Refill before stop 1: add at least {want} gal to get through stop 1',f'r2-2 {seq} -> {head(p)}')
        gap(p); press(p,'[data-act=putfill]'); ok(p.input_value('#route [data-f=amt] >> nth=0')==want.replace('.0',''),'r2-2 one tap puts the least'); c.close()
def missing(b):
    c,p=plain(b,'100',[('s',None,False),('f',None),('s','50',False),('s','50',False)])
    t=ans(p); ok("can't be told if the water is enough for stop 1." in t and 'Counting from the fill-up after stop 1, water lasts through stop 2.' in t and 'As planned, water lasts' not in t,'r2-3 '+t); c.close()
    c,p=plain(b,'100',[('f',''),('s','20',False),('f',None),('s','20',False)])
    ok(head(p)=="Can't tell yet" and 'enough for stop 1.' in ans(p),'r2-3 stop after an empty refill was never checked: '+ans(p)); c.close()
    c,p=plain(b,'100',[('s',None,True),('s','95',False),('f',None),('s','20',False)])
    ok(head(p)=="Can't tell yet" and "Stop 2 won't fit in one tank" in ans(p),'r2-3 too big is known even with level unknown: '+ans(p)); c.close()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])
    for f in (prefix,green,fillbtn,through,times,clearown,midnight,focus,badtime,donefirst,bigstop,missing): run(f.__name__,f,b)
    b.close()
ok(not errors,'no console errors '+str(errors[:3]))
print(f'{passed} passed, {len(failed)} failed'); raise SystemExit(1 if failed else 0)
