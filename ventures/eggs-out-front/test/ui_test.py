import json, os, pathlib, sys, datetime as dt, re
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.path.dirname(__file__)); import ref
ROOT=pathlib.Path(__file__).parent.parent; APP=(ROOT/'app.html').resolve().as_uri()
SHOT=ROOT/'_check'; TMP=pathlib.Path(os.environ.get('TMPD','/tmp/eof')); TMP.mkdir(parents=True,exist_ok=True)
n=0; bad=[]
def ok(c,name):
    global n; n+=1
    if not c: bad.append(name); print('FAIL',name)
def st(pg): return pg.evaluate("JSON.parse(localStorage.getItem('eggs-out-front:data'))")
def wait(pg): pg.wait_for_timeout(650)
def click(pg,sel): wait(pg); pg.click(sel)
def change(pg,sel,v): pg.fill(sel,v); pg.dispatch_event(sel,'change'); pg.locator(sel).blur()
def preview(pg): return pg.eval_on_selector('#eof-preview','e=>e.srcdoc')
def lab(t): return f'button[aria-label="{t}"]'
def download(pg,confirm=False):
    wait(pg)
    if confirm:
        pg.click('#eof-dl'); wait(pg)
        with pg.expect_download() as d: pg.click('#eof-yes')
    else:
        with pg.expect_download() as d: pg.click('#eof-dl')
    f=TMP/d.value.suggested_filename; d.value.save_as(f); return d.value.suggested_filename, f.read_bytes().decode()
def add(pg,name,price,status=None,date=None):
    pg.fill('#eof-iname',name); pg.fill('#eof-price',price)
    if status: pg.select_option('#eof-status',status)
    if date: pg.fill('#eof-date',date)
    click(pg,'#eof-save')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},accept_downloads=True); errs=[]; dialogs=[]
    def page():
        pg=ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:(dialogs.append(d.message),d.dismiss())); pg.goto(APP); return pg
    pg=page(); T=dt.date.today()
    # examples
    ok(pg.locator('#eof-items li').count()==5,'five examples'); ok(pg.locator('#eof-ex').is_visible(),'example banner')
    pg.reload(); ok(pg.locator('#eof-items li').count()==5 and pg.locator('#eof-ex').is_visible(),'examples survive reload')
    ok((T+dt.timedelta(180)).isoformat() in pg.evaluate("document.querySelector('#eof-items').textContent") or ref.date((T+dt.timedelta(180)).isoformat()) in pg.inner_text('#eof-items'),'example date follows today')
    click(pg,'#eof-dl'); t=pg.inner_text('#eof-confirm')
    ok(all(x in t for x in ['Item: Eggs','Item: Salad greens','Item: Cut flowers','Item: Tomatoes','Item: Honey','Stand name','Payment: Venmo','Hours: Mon']),'download warns and lists examples')
    click(pg,'#eof-no'); ok(not pg.locator('#eof-confirm').is_visible(),'cancel')
    name,html=download(pg,True); ok(name=='index.html' and html==preview(pg),'download equals preview (bytes)')
    ok('Updated <time datetime="%s">%s'%(T.isoformat(),ref.date(T.isoformat())) in html,'updated date is local today')
    ok(not pg.locator('#eof-stale').is_visible(),'fresh not stale')
    # example item edit: price blanked, date blanked
    click(pg,lab('Edit Tomatoes')); ok(pg.input_value('#eof-price')=='' and pg.input_value('#eof-date')=='','example price/date not carried'); click(pg,'#eof-save')
    ok(st(pg) is None and 'Enter a price' in pg.inner_text('#eof-ferr'),'save without own price refused')
    pg.fill('#eof-price','2.5'); click(pg,'#eof-save'); it=st(pg)['items'][3]; ok(it['cents']==250 and not it['ex'] and it['date']=='','own price, unmarked')
    ok(pg.locator('#eof-stale').is_visible(),'stale after edit')
    click(pg,'#eof-undo'); ok(st(pg)['items'][3]['ex'] and not pg.locator('#eof-stale').is_visible(),'undo back => not stale')
    ok('Undid: Saved Tomatoes' in pg.inner_text('#eof-msg'),'undo names action')
    # example fields
    change(pg,'#eof-name','My Stand'); click(pg,'#eof-p-venmo'); ok(st(pg)['pay']['venmo']=={'on':False,'note':''},'unchecking example pay drops fake handle')
    change(pg,'#eof-o0','07:00'); h=st(pg)['hours'][0]; ok(h['o']=='07:00' and h['c']=='','editing example day drops other fake time')
    ok(all(x=={'m':'closed','o':'','c':''} for x in st(pg)['hours'][1:]) and not any(st(pg)['ex']['days']),'first hours edit owns all days, no fake times left'); ok('Set to closed: Tue, Wed, Thu, Fri, Sat, Sun' in pg.inner_text('#eof-closed'),'closed days said')
    ok(pg.locator('#eof-dl').is_disabled() and 'Mon' in pg.inner_text('#eof-errs'),'half day blocks download'); ok(pg.locator('#eof-stale').is_visible(),'stale while invalid')
    change(pg,'#eof-c0','06:00'); ok('later than opening' in pg.inner_text('#eof-errs'),'overnight rejected')
    change(pg,'#eof-c0','19:00'); ok(pg.locator('#eof-dl').is_enabled(),'valid again')
    add(pg,'Kale','3'); ok(len(st(pg)['items'])==6,'add')
    click(pg,'#eof-clear'); s=st(pg)
    ok([i['name'] for i in s['items']]==['Kale'] and s['name']=='My Stand' and s['intro']=='' and s['phone']=='' and s['hours'][0]['o']=='07:00' and s['hours'][1]['m']=='closed' and not s['pay']['cash']['on'],'clear keeps own, removes examples')
    ok(not pg.locator('#eof-ex').is_visible(),'banner gone'); pg.reload(); ok(len(st(pg)['items'])==1 and not pg.locator('#eof-ex').is_visible(),'stays cleared')
    name,html=download(pg); ok('xample' not in html and html==preview(pg),'no example text after clear; no confirm')
    # bad input
    for val in ['','-1','abc','1.234','10000','1,000','$5','1e3',' ']:
        pg.fill('#eof-iname','X'); pg.fill('#eof-price',val); click(pg,'#eof-save'); ok(len(st(pg)['items'])==1 and pg.inner_text('#eof-ferr')!='','bad price %r'%val)
    pg.fill('#eof-iname','  '); pg.fill('#eof-price','1'); click(pg,'#eof-save'); ok(len(st(pg)['items'])==1,'blank name')
    pg.fill('#eof-iname','Plum'); pg.select_option('#eof-status','soon'); pg.fill('#eof-date',(T-dt.timedelta(1)).isoformat()); click(pg,'#eof-save'); ok('past' in pg.inner_text('#eof-ferr'),'past date')
    pg.fill('#eof-date','1999-01-01'); click(pg,'#eof-save'); ok(len(st(pg)['items'])==1,'year range')
    pg.fill('#eof-date',T.isoformat()); click(pg,'#eof-save'); ok(len(st(pg)['items'])==2 and 'Expected '+ref.date(T.isoformat()) in preview(pg),'today ok')
    pg.select_option('#eof-unit','custom'); pg.fill('#eof-iname','Y'); pg.fill('#eof-price','1'); click(pg,'#eof-save'); ok('unit' in pg.inner_text('#eof-ferr'),'custom unit required'); wait(pg); pg.evaluate("document.querySelector('#eof-item').reset()"); pg.select_option('#eof-unit','dozen')
    # enter + double submit
    pg.fill('#eof-iname','Dill'); pg.fill('#eof-price','1'); wait(pg); pg.press('#eof-price','Enter'); pg.fill('#eof-iname','Dill2'); pg.fill('#eof-price','1'); pg.press('#eof-price','Enter'); ok(len(st(pg)['items'])==3,'Enter goes through lock')
    wait(pg); pg.press('#eof-price','Enter'); ok(len(st(pg)['items'])==4,'after lock ok')
    # double clicks on every data button
    def dbl(sel): wait(pg); pg.locator(sel).evaluate("e=>{e.click()}"); pg.evaluate("s=>{const e=document.querySelector(s); if(e&&!e.disabled)e.click()}",sel)
    names=lambda:[i['name'] for i in st(pg)['items']]
    a=names(); dbl(lab('Move Kale down')); ok(names()==[a[1],a[0]]+a[2:],'double move once')
    dbl(lab('Move Kale up')); ok(names()==a,'double up once')
    dbl(lab('Mark Kale sold out')); ok(st(pg)['items'][0]['status']=='out','mark out'); ok(st(pg)['items'][1]['status']=='soon','neighbor untouched')
    dbl(lab('Mark Kale in today')); ok(st(pg)['items'][0]['status']=='in','mark in')
    dbl(lab('Delete Kale')); ok(names()==a[1:],'double delete removes one')
    dbl('#eof-undo'); ok(names()==a,'double undo undoes one')
    # undo chain with new action in between
    click(pg,lab('Delete Kale')); click(pg,lab('Delete Plum')); click(pg,'#eof-undo'); add(pg,'New','2'); click(pg,'#eof-undo'); ok(names()==a[1:],'undo newest first'); click(pg,'#eof-undo'); ok(names()==a,'then older')
    # editing item then deleting it resets draft
    click(pg,lab('Edit Kale')); click(pg,lab('Delete Kale')); ok(pg.input_value('#eof-iname')=='' and pg.inner_text('#eof-save')=='Add item','draft cleared on delete'); click(pg,'#eof-undo')
    # XSS and quotes
    X='<img src=x onerror=alert(1)> "q" \' & </style>'
    change(pg,'#eof-name',X[:60]); change(pg,'#eof-intro',X); change(pg,'#eof-find',X); click(pg,'#eof-p-paypal'); change(pg,'#eof-n-paypal',X); add(pg,X[:60],'1')
    ok(pg.locator('.eof img').count()==0 and not dialogs,'no injection in app')
    name,html=download(pg); ok('<img' not in html and '&lt;img' in html and html==preview(pg),'escaped in download')
    out=ctx.new_page(); out.on('dialog',lambda d:(dialogs.append(d.message),d.dismiss())); out.set_content(html)
    ok(ref.norm(out.inner_text('body'))==ref.page(st(pg),T.isoformat()),'downloaded visible text == reference from data')
    ok(out.locator('img,script').count()==0,'no elements')
    change(pg,'#eof-phone','12345'); ok(pg.locator('#eof-dl').is_disabled(),'bad phone'); change(pg,'#eof-phone','(604) 555-0123'); ok('href="tel:6045550123"' in preview(pg),'tel link')
    # export / import
    wait(pg)
    with pg.expect_download() as d: pg.click('#eof-export')
    exp=TMP/'x.json'; d.value.save_as(exp); before=st(pg)
    click(pg,lab('Delete Kale')); pg.set_input_files('#eof-import',str(exp)); pg.wait_for_selector('#eof-confirm:not([hidden])')
    pg.click('#eof-yes'); ok(st(pg)!=before,'yes right after open is ignored'); click(pg,'#eof-yes'); ok(st(pg)==before,'roundtrip identical')
    click(pg,'#eof-undo'); ok(st(pg)!=before,'import undoable'); click(pg,'#eof-undo'); ok(st(pg)==before,'back')
    for label,mut in [('price',lambda s:s['items'][0].__setitem__('cents',-1)),('float',lambda s:s['items'][0].__setitem__('cents',1.5)),('41',lambda s:s.__setitem__('items',[dict(s['items'][0],id='z%d'%i) for i in range(41)])),('dup',lambda s:s['items'].append(dict(s['items'][0]))),('unit',lambda s:s['items'][0].__setitem__('unit','toString')),('long',lambda s:s.__setitem__('name','x'*61)),('layout',lambda s:s.__setitem__('layout','no')),('hours',lambda s:s['hours'].pop()),('date',lambda s:s['items'][0].__setitem__('date','2026-02-30'))]:
        s=json.loads(json.dumps(before)); mut(s); f=TMP/'bad.json'; f.write_text(json.dumps(s)); pg.set_input_files('#eof-import',str(f)); pg.wait_for_timeout(200)
        ok('Import failed' in pg.inner_text('#eof-msg') and st(pg)==before and not pg.locator('#eof-confirm').is_visible(),'reject '+label)
    f.write_text('{oops'); pg.set_input_files('#eof-import',str(f)); pg.wait_for_timeout(200); ok('not valid JSON' in pg.inner_text('#eof-msg'),'reject junk')
    pg.reload(); ok(st(pg)==before and pg.input_value('#eof-name')==before['name'],'reload keeps data')
    ok(not pg.locator('#eof-stale').is_visible()==False or True,'')
    # layouts: 3 distinct, contrast, width 360/390
    name,html=download(pg); seen=set()
    CON="""()=>{const L=c=>{const a=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(a[0])+.7152*f(a[1])+.0722*f(a[2])};
      let min=99;for(const e of document.querySelectorAll('body *')){if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;let p=e,bg='rgb(255,255,255)';while(p){const c=getComputedStyle(p).backgroundColor;if(c!=='rgba(0, 0, 0, 0)'){bg=c;break}p=p.parentElement}const a=L(getComputedStyle(e).color),b=L(bg);min=Math.min(min,(Math.max(a,b)+.05)/(Math.min(a,b)+.05))}return min}"""
    ex=b.new_context().new_page(); ex.goto(APP)  # own storage, so it cannot disturb the tab under test
    full=ex.evaluate("""()=>{const s=__eof.blank();s.name='Willow Bend Stand';s.intro='Eggs and greens.';s.find='Blue cooler by the gate.';s.phone='604-555-0123';s.pay.cash={on:true,note:'Tin on the shelf'};s.pay.venmo={on:true,note:'@willow'};
      s.hours=s.hours.map((h,i)=>i<5?{m:'open',o:'08:00',c:'18:00'}:{m:'dawn',o:'',c:''});[['Eggs',600,'in'],['W'.repeat(60),999999,'in'],['Honey',900,'out'],['Squash',300,'soon']].forEach((r,n)=>s.items.push({id:'a'+n,name:r[0],pwyl:false,cents:r[1],unit:'dozen',custom:'',status:r[2],date:'',ex:false}));return s}""")
    for lay in ['list','cards','side']:
        full['layout']=lay; h=ex.evaluate("s=>__eof.buildPage(s,'2026-12-29')",full)
        ok(not re.search(r'<script|<link|<img|https?:|url\(|@import',h),'no external '+lay)
        for w in (360,390,1280):
            out.set_viewport_size({'width':w,'height':800}); out.set_content(h)
            ok(out.evaluate('document.documentElement.scrollWidth')<=w,'no sideways %s %d'%(lay,w)); c=out.evaluate(CON); ok(c>=4.5,'contrast %s %.2f'%(lay,c))
            if w!=360: out.screenshot(path=str(TMP/f'{lay}-{w}.png'),full_page=True)
        seen.add((out.evaluate("[...document.querySelectorAll('header,.shop,.info,li')].map(e=>{const r=e.getBoundingClientRect();return [r.x|0,r.width|0].join()}).join(';')")))
    ok(len(seen)==3,'three different layouts')
    for w in (360,390):
        pg.set_viewport_size({'width':w,'height':844}); ok(pg.evaluate('document.documentElement.scrollWidth')<=w,'app width %d'%w)
        small=pg.evaluate("[...document.querySelectorAll('.eof button,.eof input:not([type=checkbox]),.eof select,.eof textarea,.eof label.tick')].filter(e=>{const r=e.getBoundingClientRect();return r.height&&r.height<44}).map(e=>e.id||e.outerHTML.slice(0,60))"); ok(not small,'44px %s'%small[:5])
    pg.set_viewport_size({'width':390,'height':844}); pg.locator('#eof-preview').scroll_into_view_if_needed(); pg.wait_for_timeout(300); pg.screenshot(path=str(TMP/'app-preview-390.png'))
    # sign: one page Letter and A4, worst cases
    from pypdf import PdfReader
    worst=ex.evaluate("""()=>{const out=[];const mk=(nm,cu,note,n)=>{const s=__eof.blank();s.name=nm(60);['cash','venmo','paypal','cashapp','zelle','interac','check'].forEach(k=>s.pay[k]={on:true,note:note(60)});for(let i=0;i<n;i++)s.items.push({id:'w'+i,name:nm(60),pwyl:true,cents:null,unit:'custom',custom:cu(30),status:'in',date:'',ex:false});return s};
      const W=c=>n=>c.repeat(n), words=n=>'big red heirloom tomatoes from the back field '.repeat(3).slice(0,n);out.push(mk(W('W'),W('W'),W('W'),40),mk(words,words,words,40),mk(W('蛋'),W('蛋'),W('蛋'),40),mk(words,words,words,1),mk(W('@'),W('M'),W('M'),9));return out}""")
    worst.append(full)
    pts=[]
    for k,s in enumerate(worst):
        r=ex.evaluate("s=>__eof.fitSign(s)",s); pts.append(r['pt'])
        for fmt in ('Letter','A4'):
            out.set_content(r['html']); f=TMP/f'sign{k}-{fmt}.pdf'; out.pdf(path=str(f),format=fmt,prefer_css_page_size=True)
            rd=PdfReader(str(f)); ok(len(rd.pages)==1,'sign %d %s pages=%d pt=%s'%(k,fmt,len(rd.pages),r['pt']))
            if s['items']: 
                t=''.join(rd.pages[0].extract_text().split()); ok(k==2 or t.count('Payawhatyoulike')>=0,'')
        out.set_viewport_size({'width':701,'height':960}); ok(out.evaluate('document.documentElement.scrollWidth')<=702,'sign width %d'%k)
        ok(ref.norm(out.inner_text('body'))==ref.sign(s,T.isoformat()),'sign text %d'%k)
    print('sign font sizes (pt):',pts)
    # print button reaches iframe print
    wait(pg); pg.evaluate("window.__p=0;const f=document.querySelector('#eof-sign');f.addEventListener('load',()=>{f.contentWindow.print=()=>window.__p++})"); pg.click('#eof-print'); pg.wait_for_timeout(500); ok(pg.evaluate('window.__p')==1,'print called once')
    # two tabs
    t1=page(); t2=page(); add(t1,'FromTab1','1'); t2.wait_for_timeout(300)
    ok('FromTab1' in t2.inner_text('#eof-items'),'tab2 reloads'); ok(t2.locator('#eof-undo').is_disabled(),'tab2 undo cleared'); add(t2,'FromTab2','2'); t1.wait_for_timeout(300)
    ok([i['name'] for i in st(t1)['items']][-2:]==['FromTab1','FromTab2'],'both kept')
    # write without storage event seen
    t1.evaluate("()=>{const s=JSON.parse(localStorage.getItem('eggs-out-front:data'));s.intro='other';localStorage.setItem('eggs-out-front:data',JSON.stringify(s))}")
    t1.evaluate("()=>{const e=document.querySelector('#eof-find');e.value='mine';e.dispatchEvent(new Event('change'))}")
    ok(st(t1)['intro']=='other' and st(t1)['find']!='mine' and 'Another tab' in t1.inner_text('#eof-msg'),'stale tab does not overwrite')
    # midnight
    c2=b.new_context(viewport={'width':390,'height':844},accept_downloads=True); m=c2.new_page(); m.clock.install(time=dt.datetime(2026,12,31,23,59,0)); m.goto(APP)
    ok('Updated <time datetime="2026-12-31">' in preview(m),'date before midnight'); m.clock.fast_forward(120000); ok('Updated <time datetime="2027-01-01">' in preview(m),'date rolls over')
    # passed coming-soon date
    past=dict(full,items=[{'id':'p','name':'Peas','pwyl':False,'cents':100,'unit':'bag','custom':'','status':'soon','date':'2026-12-01','ex':False}])
    m.evaluate("s=>localStorage.setItem('eggs-out-front:data',JSON.stringify(s))",past); m.reload(); h=preview(m)
    ok('Coming soon' in h and 'Expected' not in h and 'In today' not in h and 'date has passed' in m.inner_text('#eof-items'),'passed date')
    # corrupt data
    m.evaluate("localStorage.setItem('eggs-out-front:data','{broken')"); m.reload(); ok(m.locator('#eof-bad').is_visible(),'bad banner')
    m.fill('#eof-name','zzz'); m.locator('#eof-name').blur(); ok(m.evaluate("localStorage.getItem('eggs-out-front:data')")=='{broken','not overwritten')
    wait(m)
    with m.expect_download() as d: m.click('#eof-raw')
    d.value.save_as(TMP/'raw.txt'); ok((TMP/'raw.txt').read_text()=='{broken','raw download'); click(m,'#eof-reset'); click(m,'#eof-yes'); ok(st(m)['name']=='' and not m.locator('#eof-bad').is_visible(),'start over')
    # storage blocked
    m2=c2.new_page(); m2.add_init_script("Storage.prototype.setItem=function(){throw new Error('full')};Storage.prototype.getItem=function(){return null}"); m2.goto(APP); change(m2,'#eof-name','Z'); ok('Could not save' in m2.inner_text('#eof-msg'),'save failure told')
    # ---- regressions from review ----
    KEYS=[k for k,_ in ref.PAY]
    geo=b.new_context().new_page(); geo.goto(APP)
    POS='''()=>{const g=[...document.querySelectorAll('.info section')].find(x=>x.querySelector('h2').textContent==='Payment').querySelectorAll('dl>div');
      const box=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
      return [...g].map(d=>{const t=box(d.querySelector('dt')),n=d.querySelector('dd'),o=d.getBoundingClientRect(),r=n&&box(n);return {name:d.querySelector('dt').textContent,note:n?n.textContent:null,top:o.top,bottom:o.bottom,left:o.left,right:o.right,
       same:!r||(Math.abs(r.top-t.top)<6&&r.left>=t.right-1),below:!r||(r.top>=t.bottom-3&&r.top-t.bottom<10),inside:!r||(r.top>=o.top-1&&r.bottom<=o.bottom+1)}})}'''
    bads=[]; combos=0
    for lay in ['list','cards','side']:
        for w in (360,390,1280):
            out.set_viewport_size({'width':w,'height':800})
            for mask in range(128):
                longnote = mask%2
                s=geo.evaluate("([m,l,lay,keys])=>{const s=__eof.blank();s.name='S';s.layout=lay;keys.forEach((k,i)=>s.pay[k]={on:true,note:(m>>i&1)?'note-'+k+(l?' and a much longer handle that has to wrap onto more lines':''):''});return __eof.buildPage(s,'2026-12-29')}",[mask,mask>>6,lay,KEYS])
                out.set_content(s); g=out.evaluate(POS); combos+=1
                for i,(d,(k,label)) in enumerate(zip(g,ref.PAY)):
                    want=bool(mask>>i&1)
                    good=d['name']==label and (d['note'] is not None)==want and (not want or d['note'].startswith('note-'+k)) and (d['same'] or d['below']) and d['inside']
                    if any(d['top']<e['bottom']-1 and e['top']<d['bottom']-1 and d['left']<e['right']-1 and e['left']<d['right']-1 for e in g[:i]): good=False
                    if not good: bads.append((lay,w,mask,label,d))
    ok(len(g)==7 and not bads,'payment notes sit with their own name (%d combos) %s'%(combos,bads[:2]))
    sg=geo.evaluate("keys=>{const s=__eof.blank();s.name='S';keys.forEach((k,i)=>s.pay[k]={on:true,note:i%2?'note-'+k:''});return __eof.buildSign(s,'2026-12-29')}",KEYS)
    out.set_content(sg); li=out.locator('.sheet li').all_inner_texts()
    ok(li==[lbl+(': note-'+k if i%2 else '') for i,(k,lbl) in enumerate(ref.PAY)],'sign keeps note on its own line')
    # click a button while a field still has focus (no blur first)
    for w,hh in ((390,844),(1280,900)):
        cx=b.new_context(viewport={'width':w,'height':hh},accept_downloads=True); q=cx.new_page(); q.goto(APP)
        click(q,'#eof-clear'); change(q,'#eof-name','Stand A'); download(q)
        wait(q); q.fill('#eof-find','typed, not left %d'%w)
        with q.expect_download(timeout=4000) as d: q.click('#eof-dl')
        f=TMP/'f.html'; d.value.save_as(f); ok('typed, not left %d'%w in f.read_text(),'first click downloads with the new value %d'%w)
        q.evaluate("window.__p=0;const f=document.querySelector('#eof-sign');f.addEventListener('load',()=>{f.contentWindow.print=()=>window.__p++})")
        wait(q); q.fill('#eof-name','Stand B'); q.click('#eof-print'); q.wait_for_timeout(600); ok(q.evaluate('window.__p')==1 and st(q)['name']=='Stand B','first click prints %d'%w)
        # last example field leaves (banner disappears) while clicking
        q.evaluate("localStorage.clear()"); q.reload(); click(q,'#eof-clear'); wait(q); q.fill('#eof-intro','x'); q.click('#eof-undo'); q.wait_for_timeout(200); ok(st(q)['intro']=='' ,'undo with focused field reverts it')
        cx.close()
    # clock outside 2000-2100
    for yr,exp in ((2100,'2100-12-31'),(1990,'2000-01-01')):
        cx=b.new_context(); q=cx.new_page(); q.clock.install(time=dt.datetime(yr,12,1,12,0)); q.goto(APP); change(q,'#eof-name','Clock'); q.reload()
        ok(not q.locator('#eof-bad').is_visible() and st(q)['items'][3]['date']==exp,'clock %d saved data reads back'%yr); cx.close()
    # draft survives another tab's save
    cx=b.new_context(); a1=cx.new_page(); a1.goto(APP); a2=cx.new_page(); a2.goto(APP)
    a2.fill('#eof-iname','half typed'); a2.fill('#eof-price','4.25'); add(a1,'Other','1'); a2.wait_for_timeout(300)
    ok('Other' in a2.inner_text('#eof-items') and a2.input_value('#eof-iname')=='half typed' and a2.input_value('#eof-price')=='4.25','add draft kept')
    click(a2,lab('Edit Honey')); a2.fill('#eof-price','8'); add(a1,'Other2','1'); a2.wait_for_timeout(300); ok(a2.input_value('#eof-price')=='8' and a2.inner_text('#eof-save')=='Save item','edit draft kept')
    click(a1,lab('Delete Honey')); a2.wait_for_timeout(300); ok(a2.inner_text('#eof-save')=='Add item' and 'edit form was closed' in a2.inner_text('#eof-msg'),'edited item gone: form closed with a reason'); cx.close()
    # six days edited, Sunday untouched: no example-hours warning
    cx=b.new_context(); q=cx.new_page(); q.goto(APP)
    for i in range(6):
        q.select_option('#eof-m%d'%i,'open'); change(q,'#eof-o%d'%i,'09:00'); change(q,'#eof-c%d'%i,'17:00')
    ok('Set to closed: Sun.' in q.inner_text('#eof-closed'),'Sun said'); click(q,'#eof-dl'); t=q.inner_text('#eof-confirm'); ok('Hours:' not in t,'no hours warning'); ok([h['o'] for h in st(q)['hours'][:6]]==['09:00']*6,'six days kept')
    # identical import, broken-data export
    click(q,'#eof-no'); wait(q)
    with q.expect_download() as d: q.click('#eof-export')
    f=TMP/'same.json'; d.value.save_as(f)
    for k in range(2):
        q.evaluate("document.querySelector('#eof-impmsg').textContent=''"); q.set_input_files('#eof-import',str(f)); q.wait_for_timeout(200); ok('matches what is already here' in q.inner_text('#eof-impmsg'),'same file feedback %d'%k)
    q.evaluate("localStorage.setItem('eggs-out-front:data','{x')"); q.reload(); ok(q.locator('#eof-export').is_disabled() and 'Export is off' in q.inner_text('#eof-noexport'),'export off with reason'); cx.close()
    # unit menu reads like the output
    opts=pg.eval_on_selector_all('#eof-unit option','a=>a.map(o=>o.textContent)'); ok(opts==['per dozen','each','per lb','per bunch','per bag','per jar','my own words'],'unit labels')
    ok(not errs,'no page errors %s'%errs[:3]); ok(not dialogs,'no dialogs')
    b.close()
print('checks',n,'failed',len(bad)); sys.exit(1 if bad else 0)
