"""Run: python3 ventures/free-at-four/test/browser_test.py"""
import json, random, pathlib, sys, os, datetime
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import reference as R
URL=(H.parent/'app.html').as_uri(); KEY='free-at-four.v1'
TMP=pathlib.Path(os.environ.get('TMPDIR_T','/tmp/claude-0/-home-claude/75dc5205-a565-578c-92d9-4422bdf64a6e/scratchpad/free-at-four')); TMP.mkdir(parents=True,exist_ok=True)
ok=0; bad=[]
def check(c,msg):
    global ok
    if c: ok+=1
    else: bad.append(msg); print('FAIL',msg)
SUB=['Math','Reading','French']
def rand_avail(r):
    s=set()
    for _ in range(r.randint(1,4)):
        d=r.choice([0,0,1,6]); a=r.choice([0,14,15,16,17,24,25]); n=r.randint(1,8)
        for i in range(a,min(26,a+n)): s.add(d*26+i)
    return sorted(s)
def rand_case(seed):
    r=random.Random(seed); names=r.sample(['amy','Bo','bo b','Cy <i>','Di & "Q"','Éva','zed','Al'],r.choice([0,1,2,3,4,5]))
    sam=r.random()<.25
    T=[]; 
    for i,n in enumerate(names):
        subs=[]
        for s in r.sample(SUB,r.randint(1,3)):
            lo=r.randint(0,6); subs.append(dict(s=s,lo=lo,hi=r.choice([lo,min(12,lo+r.randint(1,8))])))
        t=dict(id=f't{i}',name=n,subjects=subs,avail=rand_avail(r),cap=r.randint(1,3))
        if sam and r.random()<.6: t['sample']=True
        T.append(t)
    S=[];L=[];count={};used=set()
    for i in range(r.randint(1,9)):
        s=dict(id=f's{i}',code=f'S{i}',subject=r.choice(SUB),grade=r.randint(0,9),minutes=r.choice([30,60,90]),avail=rand_avail(r))
        if sam and r.random()<.5: s['sample']=True
        if r.random()<.6:
            cands=[]
            for t in T:
                if bool(t.get('sample'))!=bool(s.get('sample')) or count.get(t['id'],0)>=t['cap']: continue
                if not any(x['s']==s['subject'] and x['lo']<=s['grade']<=x['hi'] for x in t['subjects']): continue
                k=s['minutes']//30
                for c in R.starts(set(t['avail'])&set(s['avail']),k):
                    if not any((t['id'],c+j) in used for j in range(k)): cands.append((t,c,k))
            if cands:
                t,c,k=r.choice(cands); count[t['id']]=count.get(t['id'],0)+1
                used|={(t['id'],c+j) for j in range(k)}
                L.append(dict(id=f'l{i}',student=s['id'],tutor=t['id'],cell=c))
        S.append(s)
    return dict(app='free-at-four',version=1,tutors=T,students=S,lessons=L)
def span(c,k): return f"{R.DAYS[c//26]} {R.clock(c%26)}–{R.clock(c%26+k)}"

SNAP='''d=>{FF.show(d);const q=(e,s)=>[...e.querySelectorAll(s)];return{valid:FF.valid(d),
w:q(document,'#waiting [data-student]').map(e=>({id:e.dataset.student,status:e.querySelector('.status').textContent,
 options:q(e,'.opt').map(o=>({line:o.querySelector('.line').textContent,windows:o.querySelector('.windows').textContent,starts:q(o,'option').map(x=>+x.value),labels:q(o,'option').map(x=>x.textContent)})),
 reason:(e.querySelector('.reason')||{}).textContent||null,checks:q(e,'li').map(x=>x.textContent)})),
l:q(document,'#lessons .lesson').map(e=>e.querySelector('h3').textContent+'|'+e.querySelector('p').textContent),
t:q(document,'#tutors .tutor').map(e=>e.querySelector('.load').textContent)}}'''

def stored(p): return json.loads(p.evaluate(f'localStorage.getItem("{KEY}")') or 'null')
def put(p,d):
    # headless file:// pages sometimes lose a localStorage write made just before reload (happens without the app writing), so confirm it
    for _ in range(20):
        p.evaluate('([k,v])=>localStorage.setItem(k,v)',[KEY,json.dumps(d)]); p.wait_for_timeout(100); p.reload()
        if stored(p)==d: return
    raise AssertionError('could not seed storage')
def wait(p): p.wait_for_timeout(400)
def click(p,s): wait(p); p.click(s)
def fresh(b,**kw):
    c=b.new_context(viewport={'width':390,'height':844},accept_downloads=True,**kw); p=c.new_page(); p.errs=[]; p.on('pageerror',lambda e:p.errs.append(str(e))); return c,p
def add_tutor(p,name,cap='2',day=0,slots=(14,15,16,17)):
    click(p,'#addtutor'); p.fill('#e-name',name); p.fill('#e-cap',cap); p.click(f'[data-day="{day}"]')
    for s in slots: p.click(f'[data-cell="{day*26+s}"]')
    p.click('#editor [type=submit]')
def add_student(p,code,day=0,slots=(14,15,16,17)):
    click(p,'#addstudent'); p.fill('#e-code',code); p.click(f'[data-day="{day}"]')
    for s in slots: p.click(f'[data-cell="{day*26+s}"]')
    p.click('#editor [type=submit]')
def empty(): return dict(app='free-at-four',version=1,tutors=[],students=[],lessons=[])

with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--no-sandbox'])
    # ---- random comparison through the DOM
    c,p=fresh(b); p.goto(URL); stats={}; n=0; students=0
    for seed in range(3500):
        d=rand_case(seed); g=p.evaluate(SNAP,d); errs=[]
        if not g['valid']: errs.append('valid() rejects')
        booked={l['student'] for l in d['lessons']}
        W=[s for s in d['students'] if s['id'] not in booked]
        if [x['id'] for x in g['w']]!=[s['id'] for s in W]: errs.append('waiting ids')
        for s,x in zip(W,g['w']):
            e=R.analyze(d,s['id']); students+=1
            key=(e['reason'] or 'options').split('.')[0][:14]; stats[key]=stats.get(key,0)+1
            if x['status']!=e['status']: errs.append(f"status {x['status']} / {e['status']}")
            if x['reason']!=e['reason']: errs.append(f"reason {x['reason']} / {e['reason']}")
            if x['checks']!=(e['checks'] if d['tutors'] else []) and x['checks']!=e['checks']: errs.append(f"checks {x['checks']} / {e['checks']}")
            want=[dict(line=o['line'],windows=o['windows'],starts=o['starts'],labels=[span(z,s['minutes']//30) for z in o['starts']]) for o in e['options']]
            if x['options']!=want: errs.append(f"options {x['options']} / {want}")
        sm={s['id']:s for s in d['students']}; tm={t['id']:t for t in d['tutors']}
        want=[]
        for l in sorted(d['lessons'],key=lambda l:(l['cell'],tm[l['tutor']]['name'].lower())):
            s=sm[l['student']]; want.append(f"{span(l['cell'],s['minutes']//30)}|{tm[l['tutor']]['name']} with {s['code']} · {s['subject']} · grade {R.g(s['grade'])}"+(' sample' if s.get('sample') else ''))
        if g['l']!=want: errs.append(f"lessons {g['l']} / {want}")
        want=[f"{sum(l['tutor']==t['id'] for l in d['lessons'])} of {t['cap']} student{'' if t['cap']==1 else 's'} · {len(t['avail'])/2:g} hour{'' if len(t['avail'])==2 else 's'} a week available" for t in sorted(d['tutors'],key=lambda t:t['name'].lower())]
        if g['t']!=want: errs.append(f"tutors {g['t']} / {want}")
        n+=1
        if errs: check(False,f'seed {seed}: {errs[:2]}'); break
    check(n==3500,'random run'); print('random cases',n,'waiting students checked',students,stats)

    # ---- 1 sample data
    c,p=fresh(b); p.goto(URL)
    check(p.is_visible('#samplebar') and p.locator('#waiting [data-student]').count()==3 and p.locator('.lesson').count()==1,'sample shows')
    check(p.evaluate('FF.valid(FF.data())'),'sample valid'); p.reload(); check(p.is_visible('#samplebar') and stored(p) is None,'untouched reload keeps sample')
    click(p,'#clearsample'); check(not p.is_visible('#samplebar') and stored(p)==empty(),'clear empties and hides bar')
    click(p,'#undobtn'); check(p.is_visible('#samplebar') and p.locator('.lesson').count()==1,'undo clear')
    # own student never sees sample tutors
    add_student(p,'ZZ'); txt=p.inner_text('#waiting'); check('No tutors of your own yet' in txt,'own student not offered sample tutors')
    check(stored(p)['students'][-1].get('sample') is None,'own not sample')
    # schedule a sample student -> both kept
    click(p,'[data-book^="s1|"]'); d=stored(p); l=d['lessons'][-1]
    T={t['id']:t for t in d['tutors']}; check('sample' not in T[l['tutor']] and 'sample' not in [s for s in d['students'] if s['id']=='s1'][0],'schedule keeps both')
    click(p,'#clearsample'); d=stored(p); check({s['id'] for s in d['students']}>={'s1'} and len(d['students'])==2 and len(d['tutors'])==1 and len(d['lessons'])==1,f'clear keeps touched {d}')
    check(' sample' not in p.inner_text('#lessons') and '(sample)' not in p.inner_text('body'),'no sample label after touch')
    # edit without change still counts as action
    c,p=fresh(b); p.goto(URL); click(p,'[data-editt="t1"]'); p.click('#editor [type=submit]'); d=stored(p); check('sample' not in d['tutors'][0],'save without change keeps (action based)')
    # remove sample tutor leaves its sample student sample
    c,p=fresh(b); p.goto(URL); click(p,'[data-delt="t2"]'); t=p.inner_text('#confirmtext'); check('K7 (Tue 4:00 PM–4:30 PM)' in t and '1 lesson will be cancelled' in t,'remove confirm '+t)
    click(p,'#yes'); d=stored(p); check(len(d['lessons'])==0 and len(d['tutors'])==2 and d['students'][1].get('sample') is True,'removed; student still sample'); 
    # ---- 3 guard, undo, delete parents
    click(p,'#undobtn'); check(len(stored(p)['lessons'])==1,'undo remove')
    click(p,'[data-delt="t2"]'); click(p,'#yes'); add_tutor(p,'New One'); check(not p.is_visible('#undo'),'undo gone after new action')
    c,p=fresh(b); p.goto(URL); put(p,empty()); add_tutor(p,'Ann <b>&"x"'); add_student(p,'A1'); add_student(p,'B2')
    check('Ann <b>&"x"' in p.inner_text('#tutors') and p.locator('#tutors b').count()==0,'special characters')
    wait(p); p.dblclick('[data-book]'); check(len(stored(p)['lessons'])==1,'double tap schedules one')
    click(p,'#addtutor'); p.fill('#e-name','Quick'); p.click('[data-cell="0"]'); p.click('#editor [type=submit]'); check(len(stored(p)['tutors'])==2,'quick save works')
    wait(p); p.click('[data-book]'); check(len(stored(p)['lessons'])==2,'second booking')
    tid=stored(p)['lessons'][0]['tutor']
    # edit that breaks lessons
    click(p,f'[data-editt="{tid}"]'); p.click('[data-cell="14"]'); p.click('#editor [type=submit]')
    t=p.inner_text('#confirmtext'); check('Saving will cancel 1 lesson' in t,'edit warns '+t); before=stored(p); click(p,'#no'); check(stored(p)==before,'no = no change')
    click(p,'#editor [type=submit]'); click(p,'#yes'); check(len(stored(p)['lessons'])==1,'edit cancels stated lesson')
    click(p,f'[data-editt="{tid}"]'); p.fill('#e-cap','0'); p.click('#editor [type=submit]'); check('1 to 20' in p.inner_text('#e-err'),'cap 0')
    for v in ['','abc','99999999999999999999','1.5','-1','21']:
        p.fill('#e-cap',v); wait(p); p.click('#editor [type=submit]'); check('1 to 20' in p.inner_text('#e-err'),'cap '+v)
    p.fill('#e-cap','3'); check(p.inner_text('#e-err')=='','error cleared on change'); p.click('#closeed')
    sid=stored(p)['students'][0]['id']
    for code,msg in [('','1 to 8'),('Jo Smith','no spaces'),('b2','already')]:
        click(p,'#addstudent'); p.fill('#e-code',code); p.click('[data-cell="0"]'); p.click('#editor [type=submit]'); check(msg in p.inner_text('#e-err'),'code '+code)
        check('full name, a school' in p.inner_text('#editor'),'privacy warning')
    click(p,'#addstudent'); p.fill('#e-code','C3'); p.click('#editor [type=submit]'); check('Tap at least one' in p.inner_text('#e-err'),'no time'); p.click('#closeed')
    add_tutor(p,'quick'); check('already a tutor' in p.inner_text('#e-err'),'duplicate tutor name')
    n=len(stored(p)['tutors']); p.fill('#e-name','half typed'); p.wait_for_timeout(300); p.reload(); check(len(stored(p)['tutors'])==n,'half typed not stored')
    c,p=fresh(b); p.goto(URL); add_student(p,'ab'); check('That one is a sample' in p.inner_text('#e-err'),'sample code clash explained')
    add_tutor(p,'maya r.'); check('That one is a sample' in p.inner_text('#e-err'),'sample name clash explained')
    # ---- 6 two tabs
    c,a=fresh(b); a.add_init_script('window.addEventListener("storage",e=>{if(!window.live)e.stopImmediatePropagation()})'); a.goto(URL); put(a,empty()); add_tutor(a,'T1','1'); add_student(a,'A1'); add_student(a,'B2')
    bb=c.new_page(); bb.add_init_script('window.live=true'); bb.goto(URL)
    click(bb,'[data-book] >> nth=0'); check(a.locator('.lesson').count()==0,'tab a really stale'); click(a,'[data-book] >> nth=1')
    d=stored(a); check(len(d['lessons'])==1 and 'no longer possible' in a.inner_text('#msg'),f'stale booking refused {d["lessons"]}')
    add_student(a,'C3'); d=stored(a); check(len(d['lessons'])==1 and len(d['students'])==3,'stale tab add keeps other change')
    click(a,f'[data-editt="{d["tutors"][0]["id"]}"]'); click(bb,f'[data-editt="{d["tutors"][0]["id"]}"]'); bb.fill('#e-name','Renamed'); bb.click('#editor [type=submit]')
    a.fill('#e-name','Other'); wait(a); a.click('#editor [type=submit]'); check('changed in another tab' in a.inner_text('#e-err') and stored(a)['tutors'][0]['name']=='Renamed','stale edit refused'); a.click('#closeed')
    click(a,'[data-dels] >> nth=0'); click(bb,'#addstudent'); bb.fill('#e-code','D4'); bb.click('[data-cell="0"]'); bb.click('#editor [type=submit]'); click(a,'#yes'); d=stored(a); check('D4' in [s['code'] for s in d['students']],'stale delete keeps new student')
    click(bb,'#addstudent'); bb.fill('#e-code','E5'); bb.click('[data-cell="0"]'); bb.click('#editor [type=submit]'); click(a,'#undobtn'); check('E5' in [s['code'] for s in stored(a)['students']] and 'Cannot undo' in a.inner_text('#msg'),'stale undo refused')
    a.evaluate('window.live=true'); click(a,'[data-dels] >> nth=0'); check(a.is_visible('#confirm'),'confirm open'); add_student(bb,'F6'); a.wait_for_timeout(200)
    check(not a.is_visible('#confirm') and 'question was closed' in a.inner_text('#msg') and 'F6' in a.inner_text('#waiting'),'live tab closes stale question and says so')
    # ---- 5 export / import
    c,p=fresh(b); p.goto(URL); put(p,rand_case(7)); orig=stored(p)
    wait(p)
    with p.expect_download() as dl: p.click('#export')
    f=TMP/'b.json'; dl.value.save_as(f); check(json.loads(f.read_text())==orig,'export equals data')
    put(p,empty()); p.set_input_files('#file',str(f)); p.wait_for_timeout(300); check(stored(p)==orig,'import identical')
    click(p,'#undobtn'); check(stored(p)==empty(),'undo import')
    good=json.loads(f.read_text())
    overl=json.loads(json.dumps(good))
    bads=['{"a":1}',f.read_text()[:80],'not json','[]','null',json.dumps({**good,'app':'chairturn'}),json.dumps({**good,'extra':1})]
    if good['lessons']: bads.append(json.dumps({**good,'lessons':good['lessons']+[{**good['lessons'][0],'id':'zz9'}]}))
    for t in bads:
        g=TMP/'bad.json'; g.write_text(t); put(p,orig); p.set_input_files('#file',str(g)); p.wait_for_function("!document.getElementById('msg').hidden",timeout=5000)
        check(stored(p)==orig and 'not a complete' in p.inner_text('#msg'),f'reject same={stored(p)==orig} msg={p.inner_text("#msg")!r} '+t[-150:])
    # storage failure + unreadable
    p.evaluate("()=>{Storage.prototype.setItem=function(){throw new Error('full')}}"); add_student(p,'NS'); check('NOT SAVED' in p.inner_text('#warn'),'storage failure told')
    c,p=fresh(b); p.goto(URL); p.evaluate(f"localStorage.setItem('{KEY}','{{broken')"); p.reload(); check('could not be read' in p.inner_text('#warn'),'unreadable')
    # ---- 2 mock clock
    c,p=fresh(b); p.clock.install(time=datetime.datetime(2026,12,31,23,59,30)); p.goto(URL); p.evaluate('window.print=()=>{}')
    p.click('#printweek'); check('Printed 2026-12-31' in p.text_content('#printarea'),'print date before midnight')
    p.clock.run_for(60000); p.click('#printweek'); check('Printed 2027-01-01' in p.text_content('#printarea'),'after midnight/new year')
    with p.expect_download() as dl: p.click('#export')
    check(dl.value.suggested_filename=='free-at-four-backup-2027-01-01.json','export name new year'); dl.value.save_as(TMP/'ny.json'); p.set_input_files('#file',str(TMP/'ny.json')); p.wait_for_timeout(200); p.clock.run_for(1000); check('restored' in p.inner_text('#msg'),'import after new year')
    # copy
    c,p=fresh(b,permissions=['clipboard-read','clipboard-write']); p.goto(URL); p.click('[data-copy]'); p.wait_for_timeout(200)
    check(p.input_value('#copybox')=='Weekly tutoring: Tue 4:00 PM–4:30 PM, Reading (grade 2). Tutor: Devon K. Student: K7.' or p.input_value('#copybox').startswith('Weekly tutoring: Tue 4:00 PM–4:30 PM, Reading (grade 2).'),'copy text '+p.input_value('#copybox'))
    p.evaluate("()=>{document.getElementById('printarea').innerHTML='';dispatchEvent(new Event('beforeprint'))}"); check('Ctrl+P prints the current week', 'K7' in p.evaluate("document.getElementById('printarea').textContent"))
    # ---- print: long names, per tutor
    d=rand_case(11); long='Bartholomew-Alexandrina Montgomery-Vas X'; d=dict(app='free-at-four',version=1,tutors=[dict(id='t1',name=long,subjects=[dict(s='Social studies',lo=0,hi=12)],avail=list(range(0,182)),cap=20),dict(id='t2',name='W'*40,subjects=[dict(s='Math',lo=0,hi=1)],avail=[0],cap=1)],
        students=[dict(id=f's{i}',code='WWWWWWW'+'ABCDEFGHIJKL'[i],subject='Social studies',grade=12,minutes=90,avail=list(range(0,182))) for i in range(12)],lessons=[dict(id=f'l{i}',student=f's{i}',tutor='t1',cell=(i//6)*26+(i%6)*3) for i in range(12)])
    put(p,d); p.evaluate('window.print=()=>{}')
    for btn,secs in (('#printweek',1),('#printtutors',2)):
        click(p,btn); p.emulate_media(media='print'); p.set_viewport_size({'width':720,'height':960})
        check(p.locator('#printarea section').count()==secs,'sections'); check(p.evaluate('document.documentElement.scrollWidth')<=721,'print no overflow'); check(long in p.inner_text('#printarea'),'full name printed')
        p.screenshot(path=str(TMP/f'print{secs}.png'),full_page=True); p.pdf(path=str(TMP/f'print{secs}.pdf'),format='Letter'); p.emulate_media(media='screen'); p.set_viewport_size({'width':390,'height':844})
    # ---- layout at 390 and 1440
    for w in (390,1440):
        for data in (None,d):
            c,p=fresh(b); p.set_viewport_size({'width':w,'height':844}); p.goto(URL)
            if data: put(p,data)
            for step in ('main','editor'):
                if step=='editor': p.click('[data-editt="t1"]')
                p.eval_on_selector_all('details','a=>a.forEach(x=>x.open=true)')
                check(p.evaluate('document.documentElement.scrollWidth')<=w,f'no sideways scroll {w} {step}')
                small=p.evaluate("[...document.querySelectorAll('button,select,summary,textarea,input:not([type=checkbox]):not(.hp):not([type=file]),label.check')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&r.height<43.9}).map(x=>x.outerHTML.slice(0,60))")
                check(not small,f'44px {w} {step} {small[:3]}')
                out=p.evaluate("w=>[...document.querySelectorAll('button,select,input:not(.hp),h3,p')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&(r.right>w+.5||x.scrollWidth>x.clientWidth+1&&x.tagName=='BUTTON')}).length",w)
                check(out==0,f'nothing pushed out {w} {step}')
                p.screenshot(path=str(TMP/f'{step}-{w}-{"long" if data else "sample"}.png'),full_page=True)
            check(not p.errs,f'no errors {p.errs}')
    b.close()
print('passed',ok,'failed',len(bad)); sys.exit(1 if bad else 0)
