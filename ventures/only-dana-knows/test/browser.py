"""UI behaviour at 390px (and 360px): example data, dates, locks, undo, bad input, files, reload, two tabs, XSS, print."""
import json,pathlib,re,subprocess,datetime,sys,tempfile
from playwright.sync_api import sync_playwright
APP=(pathlib.Path(__file__).parent.parent/'app.html').resolve().as_uri()
K='only-dana-knows:v1'; TMP=pathlib.Path(tempfile.mkdtemp())
ok=0; bad=[]
def check(c,name):
    global ok
    if c: ok+=1
    else: bad.append(name); print('FAIL',name)
with sync_playwright() as p:
    b=p.chromium.launch(); errs=[]; dialogs=[]
    def ctx(w=390,init=None,clock=None,tz='America/Vancouver'):
        c=b.new_context(viewport={'width':w,'height':844},timezone_id=tz,accept_downloads=True)
        if init:c.add_init_script(init)
        pg=c.new_page()
        if clock:pg.clock.install(time=clock)
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:(dialogs.append(d.message),d.accept()))
        pg.goto(APP); return c,pg
    wait=lambda pg:pg.wait_for_timeout(650)
    data=lambda pg:json.loads(pg.evaluate(f"localStorage.getItem('{K}')") or 'null')
    txt=lambda pg,s:pg.inner_text(s)
    def btn(pg,label):return pg.get_by_role('button',name=label,exact=True)
    def addP(pg,name,days=(0,1,2,3,4)):
        wait(pg); pg.fill('#odk-pname',name)
        for i in range(7):pg.locator('#odk-pdays input').nth(i).set_checked(i in days)
        pg.click('#odk-psave')
    def addJ(pg,name,days=(0,1,2,3,4,5,6),level='stop',how='',where=''):
        wait(pg); pg.fill('#odk-jname',name)
        for i in range(7):pg.locator('#odk-jdays input').nth(i).set_checked(i in days)
        pg.select_option('#odk-jlevel',level); pg.fill('#odk-jhow',how); pg.fill('#odk-jwhere',where); pg.click('#odk-jsave')
    def clear(pg): wait(pg); pg.click('#odk-clear')
    names=lambda pg,k:[x['name'] for x in data(pg)[k]]
    def dbl(pg,loc):
        wait(pg); loc.evaluate('e=>{e.click()}'); 
    # --- example data ---
    c,pg=ctx(clock=datetime.datetime(2026,12,29,20,0,tzinfo=datetime.timezone.utc))
    check(pg.is_visible('#odk-demo'),'example banner'); check('example' in txt(pg,'#odk-people'),'example tags')
    check(data(pg) is None,'example not saved until touched'); check(pg.input_value('#odk-date')=='2026-12-29','today local')
    a=txt(pg,'#odk-answer'); check('Nobody can do: 3. One person can do: 2. Two or more: 0.' in a,'example answer')
    check('includes example data' in a,'answer labelled on pure example')
    pg.reload(); check(pg.is_visible('#odk-demo'),'example survives reload')
    # add own -> mix note
    addP(pg,'Marta'); check('includes example data' in txt(pg,'#odk-answer'),'mix note')
    # a mark is the user's; the example person and job stay examples
    pg.locator('[data-id=jdry] summary').click(); wait(pg)
    pg.locator('[data-k="k:pluis:jdry"]').select_option('learning')
    d=data(pg); check(next(x for x in d['people'] if x['id']=='pluis')['ex'] and next(x for x in d['jobs'] if x['id']=='jdry')['ex'],'mark does not adopt person or job')
    check(d['skills']['pluis|jdry']=={'s':'learning','ex':False},'mark stored')
    check(pg.locator('[data-id=jdry] details').evaluate('e=>e.open'),'details stay open')
    # edit example person
    wait(pg); btn(pg,'Edit Priya').click(); wait(pg); pg.locator('#odk-pdays input').nth(1).check(); pg.click('#odk-psave')
    check('Priya' in txt(pg,'#odk-ticks') and 'Not scheduled' not in txt(pg,'#odk-ticks'),'days edit updates answer')
    clear(pg); d=data(pg)
    check(sorted(x['name'] for x in d['people'])==['Marta','Priya'],'clear keeps edited+added people')
    check(d['jobs']==[],'clear removes example jobs')
    check(d['skills']=={},'no fictional marks remain'); check('1 mark you set on an example person or job went with it' in txt(pg,'#odk-msg'),'clear says what went: '+txt(pg,'#odk-msg'))
    check(not pg.is_visible('#odk-demo'),'banner gone'); check(pg.locator('#odk-app .tag:text-is("example")').count()==0 and pg.locator('#odk-app .mix').count()==0,'no example labels left')
    wait(pg); pg.click('#odk-undo'); check(pg.is_visible('#odk-demo') and len(data(pg)['people'])==4,'undo clear')
    c.close()
    # --- selection, delete, undo ---
    c,pg=ctx(); clear(pg); check(data(pg)['people']==[] and data(pg)['jobs']==[],'clear all')
    pg.reload(); check(not pg.is_visible('#odk-demo') and data(pg)['people']==[],'cleared stays cleared')
    every=range(7)
    for n in ['Ann','Ben','Cy']:addP(pg,n,every)
    for n in ['J1','J2','J3']:addJ(pg,n)
    for i in range(3): pg.locator('#odk-jobs summary').nth(i).click()
    def mark(pi,ji,v):
        d=data(pg); wait(pg); pg.locator(f'[data-k="k:{d["people"][pi]["id"]}:{d["jobs"][ji]["id"]}"]').select_option(v)
    mark(0,0,'can');mark(0,1,'can');mark(1,0,'learning')
    pg.get_by_label('Ann').first.check(); check('Nobody can do: 3' in txt(pg,'#odk-answer'),'tick out')
    check('Ann: 2 jobs' in txt(pg,'#odk-only'),'only one list')
    wait(pg); btn(pg,'Delete Ann').click()
    m=txt(pg,'#odk-msg'); check('Deleted Ann. Also removed 2 skill marks (2 Can do alone, 0 Learning).' == m,'delete msg '+m)
    check('Out: nobody ticked' in txt(pg,'#odk-answer') and pg.locator('#odk-ticks input:checked').count()==0,'selection after delete')
    wait(pg); btn(pg,'Delete J1').click(); check('1 skill mark (0 Can do alone, 1 Learning)' in txt(pg,'#odk-msg') and 'how-to' in txt(pg,'#odk-msg'),'job delete msg')
    wait(pg); pg.click('#odk-undo'); check(names(pg,'jobs')==['J1','J2','J3'],'undo 1 order')
    wait(pg); pg.click('#odk-undo'); check(names(pg,'people')==['Ann','Ben','Cy'] and len(data(pg)['skills'])==3,'undo 2 restores marks')
    addJ(pg,'J4'); wait(pg); pg.click('#odk-undo'); check(names(pg,'jobs')==['J1','J2','J3'] and txt(pg,'#odk-msg').startswith('Undone: Added J4.'),'new action then undo')
    # delete item being edited: form resets
    wait(pg); btn(pg,'Edit Ben').click(); pg.fill('#odk-pname','Benny'); wait(pg); btn(pg,'Delete Ben').click()
    check(pg.input_value('#odk-pname')=='Benny' and txt(pg,'#odk-psave')=='Add person' and 'no longer here' in txt(pg,'#odk-perr'),'draft moved to add form on delete'); wait(pg); pg.click('#odk-pcancel'); check(pg.input_value('#odk-pname')=='','cancel drops moved draft')
    wait(pg); pg.click('#odk-undo')
    # --- double click on every data button ---
    def double(loc):
        wait(pg); loc.evaluate('e=>{e.click();e.click()}')
    n=len(data(pg)['people']); double(btn(pg,'Delete Ann')); check(len(data(pg)['people'])==n-1,'dbl delete person')
    wait(pg); n=len(data(pg)['people']); btn(pg,'Delete Ben').dblclick(); check(len(data(pg)['people'])==n-1,'real dblclick delete (next moves up)')
    n=len(data(pg)['jobs']); wait(pg); btn(pg,'Delete J1').dblclick(); check(len(data(pg)['jobs'])==n-1,'dblclick delete job')
    double(pg.locator('#odk-undo')); check(len(data(pg)['jobs'])==n,'dbl undo once')
    wait(pg); pg.fill('#odk-pname','Dee'); double(pg.locator('#odk-psave')); check(names(pg,'people').count('Dee')==1 and txt(pg,'#odk-perr')=='','dbl add person')
    wait(pg); pg.fill('#odk-pname','Eve'); pg.press('#odk-pname','Enter'); pg.fill('#odk-pname','Fay'); pg.press('#odk-pname','Enter')
    check('Eve' in names(pg,'people') and 'Fay' not in names(pg,'people') and pg.input_value('#odk-pname')=='Fay','Enter shares lock, draft kept')
    wait(pg); pg.fill('#odk-pname',''); pg.fill('#odk-jname','K'); pg.locator('#odk-jdays input').first.check(); double(pg.locator('#odk-jsave')); check(names(pg,'jobs').count('K')==1,'dbl add job')
    # --- bad input ---
    before=data(pg)
    for val,msg in [('','Type a name'),('   ','Type a name'),('x'*31,'at most'),('  eVE ','already')]:
        wait(pg); pg.fill('#odk-pname',val); pg.click('#odk-psave'); check(msg in txt(pg,'#odk-perr'),'person err '+msg)
    wait(pg); btn(pg,'Edit Eve').click(); wait(pg); pg.fill('#odk-pname',''); pg.click('#odk-psave'); check('Type a name' in txt(pg,'#odk-perr'),'blank edit refused'); pg.click('#odk-pcancel')
    for name,days,how,where,msg in [('',(0,),'','','Type a name'),('n'*61,(0,),'','','at most'),('k',(0,),'','','already'),('Z',(),'','','at least one day'),('Z',(0,),'h'*2001,'','2000'),('Z',(0,),'','w'*121,'120')]:
        addJ(pg,name,days,'stop',how,where); check(msg in txt(pg,'#odk-jerr'),'job err '+msg)
    check(data(pg)==before,'errors change nothing')
    wait(pg); pg.click('#odk-jcancel') if pg.is_visible('#odk-jcancel') else pg.fill('#odk-jname','')
    addP(pg,'é'*30); check(len(names(pg,'people')[-1])==30,'30 code points ok')
    for i in range(20):
        if len(data(pg)['people'])>=15:break
        addP(pg,f'P{i}')
    addP(pg,'Over'); check(len(data(pg)['people'])==15 and 'limit' in txt(pg,'#odk-perr'),'15 limit')
    for v in ['','1999-12-31','2101-01-01']:
        pg.evaluate("v=>{const i=document.getElementById('odk-date');i.type='text';i.value=v;i.dispatchEvent(new Event('change'))}",v)
        check('between 2000 and 2100' in txt(pg,'#odk-dateerr') and txt(pg,'#odk-answer')=='' and not pg.is_visible('#odk-print'),'bad date '+v)
    c.close()
    # --- XSS, export, import, reload, print ---
    c,pg=ctx(); clear(pg)
    x='<img src=x onerror=alert(1)> "&\''
    long=('Step <b>&amp; "go"\n\n'+'word '*370+'\nENDMARK')[:2000]; long=long[:-7]+'ENDMARK'
    addP(pg,x[:30],range(7)); addJ(pg,x,range(7),'stop',long,x); addJ(pg,'U'*60,range(7),'wait','','')
    dialogs.clear()
    check(pg.locator('#odk img').count()==0 and x in txt(pg,'#odk-answer'),'xss text')
    check(pg.evaluate('document.documentElement.scrollWidth')<=390,'no sideways 390 long names')
    pg.set_viewport_size({'width':360,'height':800}); pg.locator('#odk-jobs summary').first.click(); check(pg.evaluate('document.documentElement.scrollWidth')<=360,'no sideways 360'); pg.set_viewport_size({'width':390,'height':844})
    small=pg.evaluate("[...document.querySelectorAll('#odk button,#odk input:not([type=checkbox]):not(.hp),#odk select,#odk summary,#odk label.ck')].filter(e=>e.getBoundingClientRect().height&&e.getBoundingClientRect().height<43.5).map(e=>e.outerHTML.slice(0,80))")
    check(not small,'44px '+str(small))
    pg.emulate_media(media='print'); pg.evaluate("window.dispatchEvent(new Event('beforeprint'))")
    pdf=TMP/'sheet.pdf'; pg.pdf(path=str(pdf),format='Letter',margin={'top':'0.5in','bottom':'0.5in','left':'0.5in','right':'0.5in'})
    t=subprocess.run(['pdftotext',str(pdf),'-'],capture_output=True,text=True).stdout
    check('ENDMARK' in t,'long how-to not cut'); check('No steps written yet' in t,'empty how-to'); check('Cover sheet:' in t and 'Teach next' not in t,'sheet only')
    check(t.count('word')==long.count('word'),'every word printed %d/%d'%(t.count('word'),long.count('word')))
    pg.evaluate("window.dispatchEvent(new Event('afterprint'))"); pg.emulate_media(media='screen')
    pg.evaluate('()=>{window.print=()=>{window.__printed=(window.__printed||0)+1}}'); pg.click('#odk-print'); check(pg.evaluate('window.__printed')==1,'print button'); pg.evaluate("window.dispatchEvent(new Event('afterprint'))")
    with pg.expect_download() as dl: pg.click('#odk-export')
    f=TMP/'e.json'; dl.value.save_as(f); saved=data(pg); check(json.loads(f.read_text())==saved,'export equals state')
    wait(pg); btn(pg,'Delete '+'U'*60).click(); wait(pg); pg.set_input_files('#odk-import',str(f)); pg.wait_for_timeout(200)
    check(data(pg)==saved and any('Replace what is here' in m for m in dialogs),'import round trip')
    wait(pg); pg.click('#odk-undo'); check(len(data(pg)['jobs'])==1,'undo import')
    before=data(pg)
    def imp(content,label):
        g=TMP/'bad.json'; g.write_text(content); wait(pg); pg.set_input_files('#odk-import',str(g)); pg.wait_for_timeout(150)
        check('Nothing was changed' in txt(pg,'#odk-ierr') and data(pg)==before,'reject '+label)
    imp('nope','syntax'); imp('{}','empty')
    def mut(fn,label):
        o=json.loads(f.read_text()); fn(o); imp(json.dumps(o),label)
    mut(lambda o:o['jobs'][0].update(days=[False]*7),'no days'); mut(lambda o:o['jobs'][1].update(howto='x'*2001),'howto')
    mut(lambda o:o['jobs'][1].update(name=o['jobs'][0]['name'].upper()),'dupe'); mut(lambda o:o['skills'].update({'__proto__':{'s':'can','ex':False},'p1|zz':{'s':'can','ex':False}}),'skill ref')
    mut(lambda o:o.update(people=o['people']*16),'16'); mut(lambda o:o['people'][0].update(name=''),'blank name'); mut(lambda o:o['jobs'][0].update(level='x'),'level')
    pg.reload(); check(data(pg)==before and 'U'*60 not in txt(pg,'#odk-jobs'),'reload keeps')
    check(not any('1'==m for m in dialogs),'no alert ran')
    c.close()
    # --- demo export re-imports ---
    c,pg=ctx()
    with pg.expect_download() as dl: pg.click('#odk-export')
    f2=TMP/'d.json'; dl.value.save_as(f2); wait(pg); pg.set_input_files('#odk-import',str(f2)); pg.wait_for_timeout(200)
    check(txt(pg,'#odk-ierr')=='' and pg.is_visible('#odk-demo') and len(data(pg)['people'])==3,'example export imports')
    c.close()
    # --- two tabs ---
    c,pg=ctx(); clear(pg); pg2=c.new_page(); pg2.on('pageerror',lambda e:errs.append(str(e))); pg2.goto(APP)
    addP(pg,'One'); pg2.wait_for_timeout(200); check('One' in txt(pg2,'#odk-people') and 'another tab' in txt(pg2,'#odk-msg'),'tab 2 updates')
    check(not pg2.is_visible('#odk-undo'),'no undo across tabs')
    addP(pg2,'Two'); pg.wait_for_timeout(200); check(names(pg,'people')==['One','Two'],'no overwrite'); check(not pg.is_visible('#odk-undo'),'tab1 undo dropped')
    wait(pg); btn(pg,'Edit One').click(); pg.fill('#odk-pname','Uno'); wait(pg2); btn(pg2,'Edit One').click(); wait(pg2); pg2.fill('#odk-pname','Ein'); pg2.click('#odk-psave'); pg.wait_for_timeout(200)
    check(names(pg,'people')==['Ein','Two'] and pg.input_value('#odk-pname')=='Uno' and txt(pg,'#odk-psave')=='Save person','stale edit keeps draft')
    wait(pg); pg.click('#odk-psave'); check('changed since' in txt(pg,'#odk-perr') and names(pg,'people')[0]=='Ein','first save warns')
    wait(pg); pg.click('#odk-psave'); check(names(pg,'people')[0]=='Uno','second save applies')
    c.close()
    # --- regressions from acceptance review ---
    for w in (390,360,1440):
        for doctype in (False,True):
            c=b.new_context(viewport={'width':w,'height':844}); pg=c.new_page(); f=TMP/f'w{doctype}.html'
            f.write_text(('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="margin:0">' if doctype else '<meta charset="utf-8">')+pathlib.Path(__file__).parent.parent.joinpath('app.html').read_text())
            pg.goto(f.as_uri()); sw=pg.evaluate('document.documentElement.scrollWidth'); check(sw==w,f'scrollWidth {w} doctype={doctype}: {sw}'); c.close()
    # one example mark changed, then clear
    c,pg=ctx(); pg.locator('[data-id=jopen] summary').click(); wait(pg); pg.locator('[data-k="k:ppriya:jopen"]').select_option('can'); clear(pg)
    d=data(pg); check(d['people']==[] and d['jobs']==[] and d['skills']=={},'one mark does not keep Priya or Open the shop')
    wait(pg); pg.click('#odk-undo'); check(len(data(pg)['people'])==3 and data(pg)['skills']['ppriya|jopen']=={'s':'can','ex':False},'undo brings back'); c.close()
    # rename Dana to Amy
    c,pg=ctx(clock=datetime.datetime(2026,12,29,20,0,tzinfo=datetime.timezone.utc))
    check(pg.locator('#odk-ticks input:checked').count()==1,'default tick'); wait(pg); btn(pg,'Edit Dana').click(); pg.fill('#odk-pname','Amy'); wait(pg); pg.click('#odk-psave')
    check(pg.locator('#odk-ticks input:checked').count()==0,'rename drops default tick')
    addJ(pg,'Mine'); pg.locator('#odk-jobs summary').last.click(); j=data(pg)['jobs'][-1]['id']; wait(pg); pg.locator(f'[data-k="k:pdana:{j}"]').select_option('can')
    wait(pg); btn(pg,'Edit Open the shop').click(); pg.fill('#odk-jwhere','Hook'); wait(pg); pg.click('#odk-jsave')
    check('includes example data' in txt(pg,'#odk-answer'),'still labelled'); clear(pg); d=data(pg)
    check([x['name'] for x in d['people']]==['Amy'] and [x['name'] for x in d['jobs']]==['Open the shop','Mine'],'kept Amy and edited job')
    check(d['skills']=={f'pdana|{j}':{'s':'can','ex':False}},'kept own mark only')
    check('1 example mark between people and jobs you kept was removed too' in txt(pg,'#odk-msg'),'says removed: '+txt(pg,'#odk-msg'))
    check('includes example' not in txt(pg,'#odk-app').replace('Cleared example data',''),'label gone'); c.close()
    # drafts survive undo, clear, import, other tab
    def fill(pg):
        pg.fill('#odk-pname','Draft P'); pg.locator('#odk-pdays input').nth(2).check(); pg.fill('#odk-jname','Draft J'); pg.fill('#odk-jhow','step one'); pg.locator('#odk-jdays input').nth(3).check(); pg.fill('#odk-jwhere','there')
    def kept(pg): return pg.input_value('#odk-pname')=='Draft P' and pg.locator('#odk-pdays input').nth(2).is_checked() and pg.input_value('#odk-jname')=='Draft J' and pg.input_value('#odk-jhow')=='step one' and pg.locator('#odk-jdays input').nth(3).is_checked() and pg.input_value('#odk-jwhere')=='there'
    c,pg=ctx(); fill(pg); clear(pg); check(kept(pg),'add draft after clear'); wait(pg); pg.click('#odk-undo'); check(kept(pg),'add draft after undo')
    with pg.expect_download() as dl: pg.click('#odk-export')
    g=TMP/'g.json'; dl.value.save_as(g); wait(pg); pg.set_input_files('#odk-import',str(g)); pg.wait_for_timeout(200); check(kept(pg),'add draft after import')
    pg2=c.new_page(); pg2.goto(APP); addP(pg2,'Other'); pg.wait_for_timeout(200); check(kept(pg) and 'Other' in txt(pg,'#odk-people'),'add draft after other tab')
    # editing: add draft set aside and returned
    wait(pg); btn(pg,'Edit Open the shop').click(); pg.fill('#odk-jhow','edited how'); wait(pg); pg.click('#odk-jcancel'); check(pg.input_value('#odk-jname')=='Draft J' and pg.input_value('#odk-jhow')=='step one','add draft back after cancel')
    wait(pg); btn(pg,'Edit Open the shop').click(); pg.fill('#odk-jhow','edited how'); clear(pg)
    check(pg.input_value('#odk-jhow')=='edited how' and pg.input_value('#odk-jname')=='Open the shop' and txt(pg,'#odk-jsave')=='Add job' and 'no longer here' in txt(pg,'#odk-jerr'),'edit draft moved after clear')
    wait(pg); pg.click('#odk-jsave'); check(names(pg,'jobs')==['Open the shop'] and pg.input_value('#odk-jname')=='Draft J','moved draft saves, add draft returns')
    wait(pg); btn(pg,'Edit Open the shop').click(); pg.fill('#odk-jhow','typing'); wait(pg2); btn(pg2,'Delete Open the shop').click(); pg.wait_for_timeout(200)
    check(pg.input_value('#odk-jhow')=='typing' and 'no longer here' in txt(pg,'#odk-jerr'),'edit draft after other tab delete')
    wait(pg); pg.click('#odk-jcancel'); addJ(pg,'Temp'); wait(pg); btn(pg,'Edit Temp').click(); pg.fill('#odk-jhow','mid'); wait(pg); pg.click('#odk-undo')
    check(pg.input_value('#odk-jhow')=='mid' and 'no longer here' in txt(pg,'#odk-jerr'),'edit draft after undo'); c.close()
    # the select in use does not move
    for w in (390,1440):
        c,pg=ctx(w); pg.locator('#odk-jobs summary').nth(1).click()
        for pid,v in [('pluis','can'),('pluis','none'),('ppriya','can'),('pdana','none')]:
            wait(pg); sel=pg.locator(f'[data-k="k:{pid}:jcard"]'); sel.evaluate("e=>e.scrollIntoView({block:'center'})"); y=sel.bounding_box()['y']; sel.select_option(v); y2=sel.bounding_box()['y']
            check(abs(y2-y)<=1,f'select stays {w} {pid} {v}: {y}->{y2}')
        c.close()
    # no work days asks; "Nothing changed." has no Undo
    c,pg=ctx(); dialogs.clear(); addP(pg,'Zed',()); check(any('no work days' in m for m in dialogs) and 'Zed' in names(pg,'people'),'asks, accept saves')
    wait(pg); btn(pg,'Edit Zed').click(); wait(pg); pg.click('#odk-psave'); check(txt(pg,'#odk-msg')=='Nothing changed.' and not pg.is_visible('#odk-undo'),'no undo')
    pg.locator('#odk-ticks input').last.click(); check(not pg.is_visible('#odk-undo'),'no undo after rerender'); c.close()
    c=b.new_context(); pg=c.new_page(); pg.on('dialog',lambda d:d.dismiss()); pg.goto(APP); addP(pg,'Zed',()); check(data(pg) is None and pg.input_value('#odk-pname')=='Zed','decline keeps draft, saves nothing'); c.close()
    # --- corrupt storage ---
    c,pg=ctx(); pg.evaluate(f"localStorage.setItem('{K}','{{broken')"); pg.reload()
    check(pg.is_visible('#odk-bad') and not pg.is_visible('#odk-app'),'bad data shown')
    check(pg.evaluate(f"localStorage.getItem('{K}')")=='{broken','not overwritten')
    with pg.expect_download() as dl: pg.click('#odk-baddl')
    f3=TMP/'r.txt'; dl.value.save_as(f3); check(f3.read_text()=='{broken','raw download')
    wait(pg); pg.click('#odk-badreset'); check(pg.is_visible('#odk-app') and pg.is_visible('#odk-demo'),'start over')
    c.close()
    c,pg=ctx(init="Storage.prototype.setItem=function(){throw new Error('full')}"); clear(pg); check('could not be saved' in txt(pg,'#odk-nostore') and pg.locator('#odk-people .box').count()==0,'write failure warned, app works'); c.close()
    c,pg=ctx(init="Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})"); check("isn't allowing saving" in txt(pg,'#odk-nostore'),'no storage warned'); addP(pg,'Mem'); check('Mem' in txt(pg,'#odk-people'),'memory mode'); c.close()
    # --- dates: local weekday, midnight ---
    for tz,utc,day in [('America/Toronto',datetime.datetime(2026,12,30,4,59),'Tue, Dec 29'),('Pacific/Auckland',datetime.datetime(2026,12,29,12,0),'Wed, Dec 30')]:
        c,pg=ctx(tz=tz,clock=utc.replace(tzinfo=datetime.timezone.utc)); check(day in txt(pg,'#odk-answer'),'local day '+tz); c.close()
    c,pg=ctx(tz='America/Toronto',clock=datetime.datetime(2026,12,30,4,58,30,tzinfo=datetime.timezone.utc))  # Toronto: UTC-5
    check(pg.input_value('#odk-date')=='2026-12-29','before midnight')
    pg.clock.fast_forward('02:00'); check(pg.input_value('#odk-date')=='2026-12-30' and 'Wed, Dec 30' in txt(pg,'#odk-answer'),'rolls at midnight')
    pg.fill('#odk-date','2027-01-04'); pg.clock.fast_forward('24:00:00'); check(pg.input_value('#odk-date')=='2027-01-04','picked date stays'); c.close()
    # form attributes
    c,pg=ctx()
    check(pg.evaluate("(()=>{const f=document.querySelector('form[data-signup]');return f.dataset.ok==='Thanks. We read every note.'&&f.email.required&&!f.note.required&&f.consent.required&&f.consent.value==='1'&&f.website.tabIndex===-1})()"),'signup form')
    pg.screenshot(path=str(pathlib.Path(__file__).parent.parent/'_check'/'demo-top-390.png')); c.close()
    check(not errs,'page errors '+str(errs[:3]))
    b.close()
print('passed',ok,'failed',len(bad),bad); sys.exit(1 if bad else 0)
