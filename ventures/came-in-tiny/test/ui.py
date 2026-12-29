"""UI behaviour at 390px: python3 test/ui.py"""
import pathlib, json, gzip, datetime
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
wrap=HERE/'_ui.html'
wrap.write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0">'+(HERE.parent/'app.html').read_text())
bad=[]; n=0
def ok(cond,msg):
    global n; n+=1
    if not cond: bad.append(msg); print('FAIL',msg)
S='<svg xmlns="http://www.w3.org/2000/svg" %s><rect x="10" y="10" width="50" height="40"/></svg>'
def opn(pg,data,name='t.svg'):
    pg.set_input_files('#cit-file',files=[{'name':name,'mimeType':'image/svg+xml','buffer':data if isinstance(data,bytes) else data.encode()}])
    pg.wait_for_function("n=>document.getElementById('cit-err').textContent||document.getElementById('cit-status').textContent==='Opened '+n",arg=name,timeout=30000)
    return pg.text_content('#cit-err')
T=lambda pg,i:pg.text_content('#cit-'+i)
store=lambda pg:json.loads(pg.evaluate("localStorage.getItem('came-in-tiny-v1')") or 'null')
tick=lambda pg:pg.wait_for_timeout(650)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':390,'height':844},accept_downloads=True); pg=cx.new_page()
    errs=[]; dialogs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.on('dialog',lambda d:(dialogs.append(d.message),d.accept()))
    pg.goto(wrap.as_uri())
    ok(pg.locator('#cit-presets>li').count()==5,'five examples'); ok(pg.locator('#cit-presets .tag').count()==5,'tagged'); ok(store(pg) is None,'nothing written yet')
    ok(pg.is_visible('#cit-exbar'),'example bar')
    # sample
    pg.click('#cit-sample'); pg.wait_for_function("document.getElementById('cit-status').textContent.startsWith('Opened')")
    ok('At 96 per inch: 3 in wide × 3 in tall' in T(pg,'now') and 'At 72 per inch: 4 in wide × 4 in tall' in T(pg,'now'),'sample size '+T(pg,'now'))
    ok(store(pg) is None,'sample not recorded')
    ok(pg.evaluate("document.getElementById('cit-img').naturalWidth>0 && document.getElementById('cit-img').src.startsWith('blob:')"),'preview')
    ok(pg.evaluate("document.querySelectorAll('.cit path').length")==0,'svg not in page DOM')
    pg.screenshot(path=str(HERE/'ui-390.png'),full_page=True)
    ok(pg.evaluate('document.documentElement.scrollWidth')<=390,'390 width')
    # size garbage
    for v,u in [('', 'in'),('abc','in'),('-3','in'),('0','in'),('0.09','in'),('120.01','in'),('0.25','cm'),('305','cm'),('1e2','in'),('3,5','in'),('Infinity','in'),('  ','in')]:
        pg.select_option('#cit-unit',u); pg.fill('#cit-size',v)
        ok(T(pg,'sizeerr') and pg.is_disabled('#cit-dl') and pg.is_disabled('#cit-dl72') and not T(pg,'out'),'reject %r %s'%(v,u))
    for v,u in [('0.1','in'),('120','in'),('0.254','cm'),('304.8','cm'),('2.5','in'),('.5','in')]:
        pg.select_option('#cit-unit',u); pg.fill('#cit-size',v); ok(not T(pg,'sizeerr') and pg.is_enabled('#cit-dl'),'accept %s %s'%(v,u))
    # preset chip fills
    pg.click('#cit-chips button >> nth=0'); ok(pg.input_value('#cit-size')=='3' and 'New size: 3 in' in T(pg,'out'),'chip')
    # bad files
    P=[(b'','empty'),(gzip.compress(b'<svg/>'),'svgz'),(b'\x89PNG\r\n\x1a\n0000','PNG'),(b'\xff\xd8\xff\xe0','JPEG'),(b'%PDF-1.7','PDF'),(b'PK\x03\x04aa','ZIP'),
       (b'GIF89a','GIF'),(b'hello','does not look like'),(b'<html><body></body></html>','not an SVG'),((S%'width="5"')[:-10].encode(),'cut off'),(b'<svg xmlns="http://www.w3.org/2000/svg"><rect></svg>','code error'),
       (b'<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;">]><svg xmlns="http://www.w3.org/2000/svg"><title>&b;</title></svg>','DOCTYPE shortcut'),
       (b'<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///etc/passwd">]><svg xmlns="http://www.w3.org/2000/svg"><title>&x;</title></svg>','DOCTYPE shortcut'),
       (b'   \n ','nothing'),(b'<svg xmlns="http://www.w3.org/2000/svg" width="1e400"/>','No visible'),
       (b' '*(5*1024*1024+1),'over 5 MB')]
    for data,want in P:
        e=opn(pg,data)
        if want=='No visible': ok(pg.is_disabled('#cit-dl') and 'No visible' in T(pg,'artinfo'),'huge number handled '+e)
        else: ok(want.lower() in e.lower() and pg.is_hidden('#cit-result'),'bad file %s -> %s'%(want,e))
    lim=(S%'width="96" height="96"').encode(); lim+=b' '*(5*1024*1024-len(lim)); ok(opn(pg,lim)=='','exactly 5 MB')
    bomb='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"><defs><rect id="a0" width="1" height="1"/>'+''.join('<g id="a%d">%s</g>'%(i,'<use href="#a%d"/>'%(i-1)*10) for i in range(1,8))+'</defs><use href="#a7"/></svg>'
    ok('too many times' in opn(pg,bomb),'use bomb')
    # snippet without xmlns, pasted; Illustrator style doctype + switch
    pg.click('summary:has-text("paste")'); pg.fill('#cit-paste','<svg width="2in" height="1in"><use xlink:href="#q"/><rect width="9" height="9"/></svg>'); pg.click('#cit-usepaste')
    pg.wait_for_function("document.getElementById('cit-status').textContent==='Opened pasted.svg'")
    ok('2 in wide × 1 in tall' in T(pg,'now') and 'xmlns' in T(pg,'now'),'paste snippet')
    ai='<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd" [\n<!ENTITY ns_extend "http://ns.adobe.com/Extensibility/1.0/">\n<!ENTITY ns_ai "http://ns.adobe.com/AdobeIllustrator/10.0/">\n]>\n<svg version="1.1" xmlns:x="&ns_extend;" xmlns:i="&ns_ai;" xmlns="http://www.w3.org/2000/svg" x="0px" y="0px" viewBox="0 0 72 72" style="enable-background:new 0 0 72 72;"><switch><foreignObject requiredExtensions="&ns_ai;" width="1" height="1"><i:pgfRef/></foreignObject><g i:extraneous="self"><circle cx="36" cy="36" r="30"/></g></switch></svg>'
    ok(opn(pg,ai,'ai.svg')=='' and '1 in wide' in T(pg,'now') and 'At 96 per inch: 0.75 in' in T(pg,'now'),'illustrator '+T(pg,'now'))
    ok('foreignObject' in T(pg,'removed') and pg.is_enabled('input[value=art]'),'illustrator cleaned')
    # external links hidden in animations and unusual attributes
    opn(pg,'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 99 99"><rect width="9" height="9" data-x="url(http://evil.example/1)"><set attributeName="fill" to="url(http://evil.example/2)"/><animate attributeName="fill" values="red;url(http://evil.example/3)"/></rect></svg>','an.svg')
    with pg.expect_download() as d: pg.click('#cit-dl')
    ok('evil.example' not in pathlib.Path(d.value.path()).read_text(),'animation links removed')
    # XSS in names
    x='"><img src=x onerror=window.pwned=1>&\'.svg'
    opn(pg,S%'width="100" height="80"',x); ok(x in T(pg,'recent'),'name shown as text')
    today=datetime.date.today().isoformat(); ok(store(pg)['recent'][0]['date']==pg.evaluate("new Date().toLocaleDateString('en-CA')"),'local date')
    for i in range(12): opn(pg,S%'width="1in" height="1in"','f%d.svg'%i)
    ok(len(store(pg)['recent'])==10 and store(pg)['recent'][0]['name']=='f11.svg','last ten')
    ok('rect' not in pg.evaluate("localStorage.getItem('came-in-tiny-v1')"),'no file content stored')
    # add preset, validation, double click, XSS
    for nm,v,want in [('', '3','name'),('A','','size'),('A','x','plain number'),('A','0','plain number' if False else '0.1'),('A','500','0.1')]:
        tick(pg); pg.fill('#cit-pname',nm); pg.fill('#cit-pval',v); pg.click('#cit-add button'); ok(want in T(pg,'msg') and len(store(pg)['presets'])==5,'add reject %r %r %s'%(nm,v,T(pg,'msg')))
    tick(pg); pg.fill('#cit-pname','<img src=x onerror=window.pwned=1>&"'); pg.fill('#cit-pval','4'); pg.dblclick('#cit-add button')
    ok(len(store(pg)['presets'])==6,'add once'); ok(pg.evaluate('window.pwned')is None and pg.locator('#cit-presets img,#cit-chips img,#cit-recent img').count()==0,'no xss')
    tick(pg); pg.fill('#cit-pname','Enter me'); pg.fill('#cit-pval','5'); pg.press('#cit-pval','Enter'); pg.press('#cit-pval','Enter'); ok(len(store(pg)['presets'])==7,'enter adds once')
    # edit example -> no longer example
    tick(pg); li=pg.locator('#cit-presets>li').first; li.locator('summary').click(); li.locator('input').nth(1).fill(''); li.locator('button:has-text("Save")').click()
    ok('Type a size' in li.text_content() and store(pg)['presets'][0]['value']==3,'blank edit not zero')
    tick(pg); li.locator('input').nth(1).fill('3.5'); li.locator('button:has-text("Save")').dblclick(); s=store(pg)['presets'][0]; ok(s['value']==3.5 and s['example'] is False,'edited')
    tick(pg); before=store(pg); pg.dblclick('#cit-clearex'); s=store(pg)
    ok([q['name'] for q in s['presets']][0]=='Mug decal' and len(s['presets'])==3 and pg.is_hidden('#cit-exbar'),'clear examples keeps edited and added')
    tick(pg); pg.dblclick('#cit-undo'); ok(store(pg)==before,'undo clear once'); ok('clear examples' in T(pg,'msg'),'undo says what')
    # delete double click removes one only
    tick(pg); pg.locator('#cit-presets>li').nth(1).locator('summary').click(); c0=len(store(pg)['presets']); pg.locator('#cit-presets>li').nth(1).locator('button:has-text("Delete")').dblclick(); ok(len(store(pg)['presets'])==c0-1,'delete once')
    tick(pg); pg.click('#cit-undo'); ok(store(pg)==before,'undo delete')
    # undo then new action then undo
    tick(pg); pg.click('#cit-undo'); ok(store(pg)['presets'][0]['value']==3 and store(pg)['presets'][0]['example'] is True,'undo edit '+str(store(pg)['presets'][0]))
    tick(pg); pg.fill('#cit-pname','New'); pg.fill('#cit-pval','1'); pg.click('#cit-add button'); tick(pg); pg.click('#cit-undo'); ok(not any(q['name']=='New' for q in store(pg)['presets']),'undo add after undo')
    tick(pg); r=store(pg)['recent']; pg.dblclick('#cit-clearrec'); ok(store(pg)['recent']==[],'clear list'); tick(pg); pg.click('#cit-undo'); ok(store(pg)['recent']==r,'undo list')
    # export / import
    tick(pg); snap=store(pg)
    with pg.expect_download() as d: pg.click('#cit-export')
    data=pathlib.Path(d.value.path()).read_bytes(); j=json.loads(data); ok(j['presets']==snap['presets'] and j['recent']==snap['recent'],'export')
    tick(pg); pg.fill('#cit-pname','after'); pg.fill('#cit-pval','2'); pg.click('#cit-add button'); changed=store(pg)
    def imp(raw):
        tick(pg); pg.set_input_files('#cit-import',files=[{'name':'b.json','mimeType':'application/json','buffer':raw}]); pg.wait_for_timeout(150)
    for raw in [b'nope',b'{}',json.dumps({**j,'presets':[{**j['presets'][0],'value':-1}]}).encode(),json.dumps({**j,'presets':j['presets']*2}).encode(),json.dumps({**j,'recent':[{'name':'a','w':1,'h':1,'sure':True,'date':'1999-01-01'}]}).encode(),json.dumps({**j,'presets':[{**j['presets'][0],'unit':'toString'}]}).encode()]:
        imp(raw); ok(store(pg)==changed and 'failed' in T(pg,'msg'),'bad import '+T(pg,'msg'))
    n0=len(dialogs); imp(data); ok(store(pg)==snap and len(dialogs)==n0+1,'import back'); tick(pg); pg.click('#cit-undo'); ok(store(pg)==changed,'undo import')
    pg.reload(); ok(store(pg)==changed and pg.locator('#cit-presets>li').count()==len(changed['presets']),'reload keeps')
    # two tabs
    pg2=cx.new_page(); pg2.goto(wrap.as_uri()); pg2.on('dialog',lambda d:d.accept())
    pg.fill('#cit-pname','tab one'); pg.fill('#cit-pval','1'); pg.click('#cit-add button'); pg2.wait_for_timeout(200)
    ok('tab one' in pg2.text_content('#cit-presets'),'tab two updated')
    pg2.fill('#cit-pname','tab two'); pg2.fill('#cit-pval','2'); pg2.click('#cit-add button'); pg.wait_for_timeout(200)
    names=[q['name'] for q in store(pg)['presets']]; ok('tab one' in names and 'tab two' in names,'no overwrite')
    tick(pg); pg.click('#cit-undo'); names=[q['name'] for q in store(pg)['presets']]; ok('tab two' in names and 'tab one' not in names,'undo only own')
    pg2.close()
    # corrupt data
    pg.evaluate("localStorage.setItem('came-in-tiny-v1','{broken')"); pg.reload()
    ok('could not be read' in T(pg,'store'),'bad data notice'); opn(pg,S%'width="1in" height="1in"'); tick(pg); pg.fill('#cit-pname','z'); pg.fill('#cit-pval','1'); pg.click('#cit-add button')
    ok(pg.evaluate("localStorage.getItem('came-in-tiny-v1')")=='{broken','bad data kept')
    with pg.expect_download() as d: pg.click('text=Download the raw text')
    ok(pathlib.Path(d.value.path()).read_text()=='{broken','raw download')
    tick(pg); pg.click('text=Start over'); ok(len(store(pg)['presets'])==5,'start over'); tick(pg); pg.click('#cit-undo'); ok(pg.evaluate("localStorage.getItem('came-in-tiny-v1')")=='{broken','undo start over')
    # past midnight, cleared examples stay cleared
    pg.evaluate("localStorage.clear()"); pg.clock.install(time=datetime.datetime(2026,12,31,23,59,0)); pg.reload()
    opn(pg,S%'width="1in" height="1in"','a.svg'); pg.clock.fast_forward('02:00'); opn(pg,S%'width="1in" height="1in"','b.svg')
    ok([r['date'] for r in store(pg)['recent']]==['2027-01-01','2026-12-31'],'midnight %s'%store(pg)['recent'])
    cx3=b.new_context(viewport={'width':360,'height':800}); q=cx3.new_page(); q.goto(wrap.as_uri()); q.click('#cit-clearex'); q.reload(); ok(q.locator('#cit-presets>li').count()==0 and q.is_hidden('#cit-exbar'),'cleared stays')
    opn(q,S%'width="100" height="80" viewBox="0 0 10 10"','w'*150+'.svg')
    for li in q.locator('summary').all(): li.click()
    ok(q.evaluate('document.documentElement.scrollWidth')<=360,'360 width %d'%q.evaluate('document.documentElement.scrollWidth'))
    # no storage
    cx4=b.new_context(); q=cx4.new_page(); q.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})"); q.goto(wrap.as_uri())
    ok('not saving' in q.text_content('#cit-store'),'no storage notice'); q.fill('#cit-pname','m'); q.fill('#cit-pval','1'); q.click('#cit-add button'); ok(q.locator('#cit-presets>li').count()==6,'works in memory')
    # form: browser validation, not intercepted
    ok(pg.evaluate("(()=>{const f=document.querySelector('form[data-signup]');return !f.checkValidity()&&f.getAttribute('data-ok')==='Thanks. We read every note.'&&!!f.querySelector('input[name=website]')&&f.querySelector('[name=consent]').required})()"),'form')
    # keyboard focus visible
    pg.focus('#cit-sample'); pg.keyboard.press('Tab'); ok(pg.evaluate("getComputedStyle(document.activeElement).outlineStyle")!='none','focus ring')
    ok(not errs,'page errors %s'%errs[:3])
    b.close()
wrap.unlink()
print('checks',n,'failed',len(bad))
