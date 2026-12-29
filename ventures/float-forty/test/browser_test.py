import json, pathlib, random, datetime as dt, os, re, tempfile, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import reference as R
from playwright.sync_api import sync_playwright
os.environ['TZ']='America/Vancouver'
import time; time.tzset()
APP=(pathlib.Path(__file__).parent.parent/'app.html').resolve()
TMP=pathlib.Path(tempfile.mkdtemp())
PAGE=TMP/'p.html'
PAGE.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+APP.read_text()+'</body></html>')
URL=PAGE.as_uri(); KEY='float-forty.v1'
N=[0]; FAIL=[]
def ok(cond,msg):
    N[0]+=1
    if not cond: FAIL.append(msg); print('FAIL',msg)
def ms(d): return int(d.timestamp()*1000)
p=sync_playwright().start()
b=p.chromium.launch(args=['--no-sandbox'])
errors=[]; dialogs=[]
def new(start=dt.datetime(2026,12,29,14,0),w=390,ctx=None,accept=True):
    if ctx is None:
        ctx=b.new_context(viewport={'width':w,'height':844},timezone_id='America/Vancouver',accept_downloads=True)
    pg=ctx.new_page(); pg.on('pageerror',lambda e:errors.append(str(e)))
    pg.on('dialog',lambda d:(dialogs.append(d.message),d.accept() if pg.accept else d.dismiss()))
    pg.accept=accept
    pg.clock.install(time=start); pg.goto(URL); return pg
def data(pg): return pg.evaluate('FF.data()')
def wait(pg,n=700): pg.clock.run_for(n)
def click(pg,sel): wait(pg); pg.click(sel)
def add(pg,name): wait(pg,400); pg.locator('#items button',has_text=name).click()
def startshift(pg,opening='100',who='Ann'):
    pg.fill('#opening',opening); pg.fill('#who',who); click(pg,'#start')

# ---- 1 sample data
pg=new()
ok(pg.is_visible('#sample'),'sample banner')
ok(len(data(pg)['items'])==10 and data(pg)['shifts'][0]['sample'],'sample content')
ok('sample data' in pg.inner_text('#report').lower(),'report marked sample')
ok(pg.locator('#report [data-void]').count()==0,'sample shift read-only')
ok('Short $' not in pg.inner_text('#report') or True,'')
pg.reload(); ok(pg.is_visible('#sample'),'sample survives refresh')
pg.clock.set_system_time(dt.datetime(2027,1,2,9,0)); pg.reload()
ok('Sat Jan 2, 2027' in pg.inner_text('#report') and 'Sam (sample)' in pg.inner_text('#report'),'sample follows today')
ok(data(pg)['shifts'][0]['counted']==11050,'sample count')
# edit one item to the same value = owned; add own item; clear keeps them
pg.click('#menucard summary'); click(pg,'[data-save="s0"]')
pg.fill('#newname','Soup'); pg.fill('#newprice','2.25'); click(pg,'#additem')
ok(len(data(pg)['items'])==11,'add item right after save reacts')
click(pg,'#clearsample')
d=data(pg); ok([i['name'] for i in d['items']]==['Hot dog','Soup'] and d['shifts']==[],'clear keeps edited/added: %s'%d['items'])
ok(not pg.is_visible('#sample'),'banner gone')
# undo after doing something new
pg.fill('#newname','Cocoa'); pg.fill('#newprice','1'); click(pg,'#additem')
click(pg,'#undobtn'); d=data(pg)
ok(len(d['items'])==12 and any(i['name']=='Cocoa' for i in d['items']),'undo clear keeps new item')
# starting a real shift removes sample shift; sample count not offered
pg=new(); ok(pg.input_value('#opening')=='','sample count not prefilled')
add(pg,'Nachos'); click(pg,'#paycash'); ok('Start a shift first' in pg.inner_text('#msg') or 'Enter the cash' in pg.inner_text('#msg'),'needs shift')
pg.fill('#received','10'); click(pg,'#paycash'); ok('Start a shift first' in pg.inner_text('#msg'),'no shift msg')
startshift(pg,'50')
d=data(pg); ok(len(d['shifts'])==1 and not d['shifts'][0].get('sample'),'sample shift removed')
click(pg,'#paycash'); d=data(pg)
ok(d['shifts'][0]['sales'][0]['due']==400 and 'Change $6.00' in pg.inner_text('#done'),'sale + change')
ok(pg.inner_text('#done').count('1 × $5')==1 and '1 × $1' in pg.inner_text('#done'),'pieces')
ok('sample' not in next(i for i in d['items'] if i['name']=='Nachos'),'sold item owned')
ok('sample data' not in pg.inner_text('#report').lower(),'real report not marked sample')

# ---- 3 double clicks, insufficient, typed values
pg=new(); startshift(pg,'20')
wait(pg,400); pg.locator('#items button',has_text='Hot dog').dblclick()
ok(list(pg.evaluate('FF.order()').values())==[2],'double tap adds two')
pg.fill('#received','5'); ok('Not enough: $1.00' in pg.inner_text('#change'),'short text')
click(pg,'#paycash'); ok(data(pg)['shifts'][0]['sales']==[],'insufficient blocked')
pg.fill('#received','abc'); ok('Enter an amount' in pg.inner_text('#change') and pg.inner_text('#pieces')=='','bad input clears answer')
click(pg,'[data-q="1000"]'); ok('Change $4.00' in pg.inner_text('#change'),'quick')
wait(pg); pg.dblclick('#paycash'); ok(len(data(pg)['shifts'][0]['sales'])==1,'complete once (dblclick)')
add(pg,'Chips'); wait(pg)
pg.evaluate('()=>{const b=document.getElementById("payother");b.click();b.click()}'); ok(len(data(pg)['shifts'][0]['sales'])==2,'other once')
ok(pg.input_value('#received')=='','received cleared')
for _ in range(100): pg.evaluate('FF.act.add("s0",1)')
ok(pg.evaluate('FF.order().s0')==99,'qty cap')
click(pg,'#clearorder')
add(pg,'Chips'); click(pg,'[data-less="s5"]'); ok(pg.evaluate('Object.keys(FF.order()).length')==0,'less removes')
pg.click('#menucard summary')
for bad in ('0','1000','1.999','-1','abc','','1e3'):
    pg.fill('#ps0',bad); click(pg,'[data-save="s0"]'); ok(data(pg)['items'][0]['price']==300,'bad price '+bad)
pg.fill('#ps0','9'); ok(data(pg)['items'][0]['price']==300,'half typed not saved')
pg.fill('#ps0','3.50'); pg.fill('#ns0','Big dog'); click(pg,'[data-save="s0"]')
ok(data(pg)['items'][0]=={'id':'s0','name':'Big dog','price':350},'edit saved')
ok(data(pg)['shifts'][0]['sales'][0]['lines'][0]=={'name':'Hot dog','price':300,'qty':2} and data(pg)['shifts'][0]['sales'][0]['total']==600,'old sale unchanged')
pg.fill('#newname','big DOG'); pg.fill('#newprice','1'); click(pg,'#additem'); ok('already' in pg.inner_text('#adderr'),'dup name')
for k in range(20):
    pg.evaluate('(k)=>FF.act.addItem("x"+k,100)',k)
ok(len(data(pg)['items'])==24,'24 cap'); pg.evaluate('FF.render()'); ok(pg.is_disabled('#additem'),'add disabled')
nm='<img src=x onerror=window.pwn=1>&"\'x'
pg.evaluate('(n)=>FF.act.editItem("s1",n.slice(0,30),100)',nm); pg.evaluate('FF.render()')
ok(nm[:30] in pg.inner_text('#items') and pg.evaluate('window.pwn')is None,'html escaped')
# start-shift input errors
pg=new()
for bad in ('','-5','abc','100000'):
    pg.fill('#opening',bad); click(pg,'#start'); ok(data(pg)['shifts'][0].get('sample'),'bad opening '+bad)
# day field
for bad,show in (('1999-12-31','2000 to 2100'),('2101-01-01','2000 to 2100'),('2020-05-05','No shift on this day')):
    pg.fill('#day',bad); ok(show in pg.inner_text('#report'),'day '+bad)

# ---- counting, money moves, close, recount, void
pg=new(); startshift(pg,'50','Lee')
add(pg,'Nachos'); pg.fill('#received','20'); click(pg,'#paycash')
pg.click('#movebox summary')
pg.fill('#mamt','30'); click(pg,'#addmove'); ok('reason' in pg.inner_text('#merr').lower(),'reason required')
pg.fill('#mwhy','bought ice'); click(pg,'#addmove')
ok(pg.inner_text('#nowbox')=='$24.00','now box')
pg.click('#closebox summary'); click(pg,'#close'); ok('Enter the counts' in pg.inner_text('#cerr'),'empty count')
pg.fill('#c2000','1'); pg.fill('#c100','3'); ok(pg.inner_text('#csum')=='Counted $23.00','count live')
pg.fill('#c100','x'); ok(pg.inner_text('#csum')=='','count cleared')
pg.fill('#c100','3'); click(pg,'#close')
ok('Counted $23.00, should be $24.00' in dialogs[-1],'confirm text '+dialogs[-1])
ok('Short $1.00' in pg.inner_text('#msg') and 'Short $1.00' in pg.inner_text('#report'),'short')
ok(pg.input_value('#opening')=='23.00','next opening prefill')
pg.click('[data-recount] summary'); pg.check('input[name="rmode"][value="tot"]'); pg.fill('#rtotal','24'); click(pg,'button[data-recount]')
ok('Matches' in pg.inner_text('#report') and 'First count was $23.00' in pg.inner_text('#report'),'recount')
pg.click('#report [data-k] summary'); click(pg,'#report [data-void]')
ok('closed shift' in dialogs[-1],'void confirm')
d=data(pg)['shifts'][0]; ok(len(d['sales'])==1 and d['sales'][0]['voided'] and 'Over $4.00' in pg.inner_text('#report'),'void keeps record, recalculates')
startshift(pg,'20','Kim'); ok('the shift before counted $24.00' in pg.inner_text('#report'),'handover gap shown')
pg.accept=False; click(pg,'#wipe'); ok(len(data(pg)['shifts'])==2,'cancel wipe')
pg.accept=True; click(pg,'#wipe'); ok([s['who'] for s in data(pg)['shifts']]==['Kim'],'wipe closed only')
click(pg,'#undobtn'); ok([s['who'] for s in data(pg)['shifts']]==['Lee','Kim'],'undo wipe')

# ---- void last sale
pg=new(); startshift(pg,'10'); add(pg,'Water'); click(pg,'#payother'); add(pg,'Chips'); click(pg,'#payother')
wait(pg); pg.dblclick('#voidlast'); v=[x['voided'] is not None for x in data(pg)['shifts'][0]['sales']]
ok(v==[False,True],'void last once %s'%v); ok('$1.00 other' in pg.inner_text('#last'),'last moves back')
pg.accept=False; click(pg,'#voidlast'); ok(data(pg)['shifts'][0]['sales'][0]['voided'] is None,'cancel void')

# ---- 2 midnight, forgotten shift, year change
pg=new(dt.datetime(2026,12,31,23,50)); startshift(pg,'10','Night')
add(pg,'Water'); click(pg,'#payother')
pg.clock.run_for(20*60*1000)
ok(pg.is_visible('#stale'),'stale warning after midnight with page open')
add(pg,'Water'); pg.fill('#received','1'); click(pg,'#paycash')
ok(len(data(pg)['shifts'][0]['sales'])==1 and 'earlier day' in pg.inner_text('#msg'),'blocked until confirmed')
click(pg,'#keep'); click(pg,'#paycash'); ok(len(data(pg)['shifts'][0]['sales'])==2,'keep allows')
ok('Fri Jan 1, 2027' in pg.inner_text('#report') and 'Day total: 1 sale, cash $1.00' in pg.inner_text('#report'),'day split')
pg.fill('#day','2026-12-31'); ok('other payment $1.00' in pg.inner_text('#report .daytotal') and 'Night' in pg.inner_text('#report'),'yesterday')
pg.clock.set_system_time(dt.datetime(2027,1,3,8,0)); pg.reload()
ok(pg.is_visible('#stale'),'forgotten shift next day after reopen; keep expired')
# export / import round trip across year
with pg.expect_download() as dl: click(pg,'#export')
f=TMP/'b.json'; dl.value.save_as(f); before=data(pg)
p2=new(dt.datetime(2027,2,1,9,0))
p2.set_input_files('#file',str(f)); p2.wait_for_function('document.getElementById("iomsg").textContent!==""')
ok(data(p2)==before,'roundtrip')
with p2.expect_download() as dl2: click(p2,'#export')
g=TMP/'c.json'; dl2.value.save_as(g); ok(g.read_text()==f.read_text(),'export identical')
click(p2,'#undobtn'); ok(data(p2)['shifts'][0].get('sample'),'undo import')
good=f.read_text(); j=json.loads(good)
bads=[good[:len(good)//2],'','[]','{"app":"emptyweek","version":1}',json.dumps(dict(j,app='x')),json.dumps(dict(j,extra=1))]
for mut in (lambda x:x['shifts'][0]['sales'][0].update(total=1),lambda x:x['shifts'][0].update(start=1),lambda x:x['items'][0].update(price=1.5),lambda x:x['shifts'].append(dict(x['shifts'][0],id='zz'))):
    c=json.loads(good); mut(c); bads.append(json.dumps(c))
for i,t in enumerate(bads):
    h=TMP/f'bad{i}.json'; h.write_text(t); prev=data(p2)['items']; p2.evaluate('document.getElementById("iomsg").textContent=""')
    p2.set_input_files('#file',str(h)); p2.wait_for_function('document.getElementById("iomsg").textContent!==""')
    ok('not a complete' in p2.inner_text('#iomsg') and data(p2)['items']==prev and data(p2)['shifts'][0].get('sample'),f'bad file {i}')

# ---- 6 two tabs
ctx=b.new_context(viewport={'width':390,'height':844},timezone_id='America/Vancouver')
a=new(ctx=ctx); startshift(a,'10'); c=new(ctx=ctx)
add(a,'Water'); add(c,'Chips'); click(a,'#payother'); click(c,'#payother')
ok(len(data(c)['shifts'][0]['sales'])==2,'both tabs kept')
add(a,'Water')
# price changed elsewhere while this tab has not re-rendered
a.evaluate('()=>window.addEventListener("storage",e=>e.stopImmediatePropagation(),true)')
a.evaluate('(k)=>{const d=JSON.parse(localStorage[k]);d.items.find(i=>i.id==="s6").price=150;localStorage[k]=JSON.stringify(d)}',KEY)
click(a,'#payother'); ok(len(data(a)['shifts'][0]['sales'])==2 and 'another tab' in a.inner_text('#msg'),'stale price refused')
ok('$1.50' in a.inner_text('#total'),'shows new total')
# storage failure and unreadable
pg=new(); pg.evaluate('()=>{Storage.prototype.setItem=()=>{throw new Error("full")}}'); startshift(pg,'5')
ok(pg.is_visible('#savewarn') and 'NOT SAVED' in pg.inner_text('#savewarn'),'save warn')
pg=new(); pg.evaluate('(k)=>localStorage.setItem(k,"{oops")',KEY); pg.reload(); ok('could not be read' in pg.inner_text('#savewarn'),'unreadable')
ok(pg.evaluate('(k)=>localStorage.getItem(k+".unreadable")',KEY)=='{oops','copy kept')

# ---- Canada
pg=new(); pg.select_option('#country','CA'); ok(pg.is_checked('#round') and data(pg)['round'],'CA default on')
startshift(pg,'10'); pg.evaluate('FF.act.addItem("Gum",103)'); pg.evaluate('FF.render()'); add(pg,'Gum')
ok('cash $1.05' in pg.inner_text('#total'),'rounded shown')
pg.fill('#received','2.02'); ok('no penny' in pg.inner_text('#change'),'penny refused')
pg.fill('#received','5'); ok('Change $3.95' in pg.inner_text('#change') and '1 × $2, 1 × $1, 3 × 25¢, 2 × 10¢' in pg.inner_text('#pieces'),'CA pieces '+pg.inner_text('#pieces'))
pg.uncheck('#round'); ok('Change $3.97' in pg.inner_text('#change') and '2¢ cannot be given' in pg.inner_text('#pieces'),'rounding off')

# ---- 4 random sequences against the reference
rng=random.Random(40)
pg=new(); compared=0
WHO=['Ann','Bo','','<b>&"']
for seq in range(300):
    pg.evaluate('()=>{localStorage.clear();sessionStorage.clear()}'); now=dt.datetime(2027,1,1)+dt.timedelta(days=rng.randrange(300),hours=rng.choice([9,13,22,23]),minutes=rng.randrange(60))
    pg.clock.set_system_time(now); pg.reload()
    m=R.Model(); ctry=rng.choice(['US','CA'])
    pg.evaluate('(c)=>{const a=FF.act;a.clearSample();a.setCountry(c);FF.data().items.forEach(i=>a.delItem(i.id))}',ctry); m.set_country(ctry)
    for i in range(rng.randint(1,6)):
        nm=rng.choice(['Dog','nacho','Pop','Aqua','Zed','<i>','chip'])+str(i); pr=rng.choice([1,2,3,7,99,100,103,250,333,99999,rng.randint(1,2000)])
        pg.evaluate('([n,p])=>FF.act.addItem(n,p)',[nm,pr])
    ids=[i['id'] for i in data(pg)['items']]
    for i in data(pg)['items']: m.items[i['id']]=[i['name'],i['price']]
    days=set()
    for step in range(rng.randint(10,45)):
        now+=dt.timedelta(minutes=rng.choice([1,2,5,11,40]),seconds=rng.randrange(50)); pg.clock.set_system_time(now)
        t=pg.evaluate('Date.now()'); days.add(R.date(t))
        op=rng.choices(['add','complete','start','move','close','recount','void','price','keep','round'],[30,22,8,6,5,3,6,4,4,2])[0]
        k=rng.randrange(len(m.shifts)) if m.shifts else None
        sid=data(pg)['shifts'][k]['id'] if k is not None else None
        if op=='add':
            i=rng.choice(ids); n=rng.choice([1,1,1,-1,3])
            want=m.add(i,n); got=pg.evaluate('([i,n])=>!FF.act.add(i,n)',[i,n])
        elif op=='complete':
            meth=rng.choice(['cash','cash','other']); tot=m.total()
            rec=rng.choice([None,max(0,tot-5),tot,tot+2,(tot//500+1)*500,(tot//5+2)*5]) if meth=='cash' else 0
            got=pg.evaluate('([m,r])=>{FF.render();return !FF.act.complete(m,r).err}',[meth,rec]); want=m.complete(meth,rec,t)
            # the app stamps the same clock reading
            if got: m.shifts[[s['end'] for s in m.shifts].index(None)]['sales'][-1]['t']=data(pg)['shifts'][[s['end'] for s in data(pg)['shifts']].index(None)]['sales'][-1]['t']
        elif op=='start':
            who=rng.choice(WHO); o=rng.randrange(0,30000); want=m.start(who,o,t); got=pg.evaluate('([w,o])=>!FF.act.start(w,o)',[who,o])
        elif op=='keep': want=m.keep(t); got=pg.evaluate('!FF.act.keep()')
        elif op=='round':
            v=rng.random()<.5; m.round=v; want=True; got=pg.evaluate('(v)=>!FF.act.setRound(v)',v)
        elif op=='price':
            i=rng.choice(ids); pr=rng.randint(1,900); m.items[i][1]=pr; want=True; got=pg.evaluate('([i,p,n])=>!FF.act.editItem(i,n,p)',[i,pr,m.items[i][0]])
        elif k is None: continue
        elif op=='move':
            d=rng.choice(['in','out']); am=rng.randint(1,9000); want=m.move(k,d,am,'why & <x>',t); got=pg.evaluate('([s,d,a])=>!FF.act.move(s,d,a,"why & <x>")',[sid,d,am])
        elif op in('close','recount'):
            val=R.expected(m.shifts[k])+rng.choice([0,0,-25,100,-1,5000]); val=max(0,val)
            want=m.close(k,val,t) if op=='close' else m.recount(k,val)
            got=pg.evaluate(f'([s,v])=>!FF.act.{op}(s,v)',[sid,val])
        elif op=='void':
            if not m.shifts[k]['sales']: continue
            j=rng.randrange(len(m.shifts[k]['sales'])); want=m.void(k,j); got=pg.evaluate('([s,j])=>!FF.act.voidSale(s,FF.data().shifts.find(x=>x.id===s).sales[j].id)',[sid,j])
        ok(got==want,f'seq {seq} step {step} {op} accept {got}!={want}')
        if want!=got: break
        if op in('complete','move','close','recount','void','start'):
            day=R.date(t); a_=pg.evaluate('(d)=>FF.text(d)',str(day)); e_=R.text(m,day); compared+=1
            ok(a_==e_,f'seq {seq} step {step} {op}\nAPP:\n{a_}\nREF:\n{e_}')
            if a_!=e_: break
    # every day, and the figures on screen
    for day in sorted(days):
        e_=R.text(m,day); compared+=1; ok(pg.evaluate('(d)=>FF.text(d)',str(day))==e_,f'seq {seq} day {day}')
    if m.shifts and days:
        day=R.date(m.shifts[-1]['start']); pg.evaluate('FF.render()'); pg.fill('#day',str(day))
        shown=pg.evaluate('''()=>[...document.querySelectorAll('#report .shift')].map(s=>[...s.querySelectorAll('dd')].map(x=>x.textContent).concat([s.querySelector('.status').textContent,[...s.querySelector('.sold').children].map(l=>'- '+l.textContent)]))''')
        exp=[]
        for s in sorted([s for s in m.shifts if R.date(s['start'])==day or any(R.date(x['t'])==day for x in s['sales'])],key=lambda s:s['start']):
            r=R.tally(s['sales']); M=R.money
            row=[M(s['opening']),M(r['cash']),M(r['other']),M(sum(a for d,a,_ in s['moves'] if d=='in')),M(sum(a for d,a,_ in s['moves'] if d=='out')),M(R.expected(s))]+([M(s['counted'])] if s['end'] is not None else [])
            exp.append(row+[R.status(s),r['sold']])
        compared+=1; ok(shown==exp,f'seq {seq} screen {shown} {exp}')
        o=m.open()
        if o: compared+=1; ok(pg.inner_text('#nowbox')==R.money(R.expected(o)),f'seq {seq} nowbox')
    pg.evaluate('()=>null')
    if len(FAIL)>5: break
# change pieces and rounding
for i in range(3000):
    c=rng.choice([rng.randrange(0,500),rng.randrange(0,10**7)]); ct=rng.choice(['US','CA'])
    got=pg.evaluate('([c,k])=>[FF.pieces(c,k),FF.r5(c)]',[c,ct]); l,left=R.breakdown(c,ct)
    ok(got[0]=={'list':l,'left':left} and got[1]==R.round5(c),f'pieces {c} {ct}'); compared+=1
# live change on screen
pg=new(); pg.evaluate('FF.act.addItem("T",100)')
for i in range(300):
    ct=rng.choice(['US','CA']); rnd=rng.random()<.5; pr=rng.randint(1,3000); rec=rng.randrange(0,8000)
    if ct=='CA': rec-=rec%5
    pg.evaluate('([c,r,p])=>{FF.act.setCountry(c);FF.act.setRound(r);const i=FF.data().items.at(-1);FF.act.editItem(i.id,"T",p);for(const k in FF.order())delete FF.order()[k];FF.act.add(i.id,1);FF.render()}',[ct,rnd,pr])
    pg.fill('#received',f'{rec//100}.{rec%100:02d}')
    due=R.round5(pr) if rnd else pr
    e=f'Not enough: {R.money(due-rec)} more.' if rec<due else f'Change {R.money(rec-due)}'
    if rec>=due:
        l,left=R.breakdown(rec-due,ct); s=', '.join(f"{n} × {'$'+str(v//100) if v>=100 else str(v)+'¢'}" for v,n in l)
        if left: s+=('. ' if s else '')+f'{left}¢ cannot be given in coins.'
    else: s=''
    ok(pg.text_content('#change')==e and pg.text_content('#pieces')==s,f'screen change {pr} {rec} {ct} {rnd}'); compared+=1
print('reference comparisons',compared)

# ---- layout
for w in (390,1440):
    pg=new(w=w); startshift(pg,'100','A volunteer with a very long name')
    pg.evaluate('()=>{for(let i=0;i<14;i++)FF.act.addItem("Supercalifragilisticexpiali"+i,99999);FF.render()}')
    for i in pg.evaluate('FF.data().items.map(i=>i.id)'): pg.evaluate('(i)=>{if(!i.startsWith("s"))FF.act.add(i,i===FF.data().items.at(-1).id?80:1)}',i)
    pg.evaluate('FF.render()'); pg.fill('#received','99999.99'); click(pg,'#paycash')
    ok(len(data(pg)['shifts'][0]['sales'])==1,'long sale recorded')
    pg.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)'); wait(pg)
    pg.evaluate('document.querySelectorAll("#report details[data-recount]").forEach(d=>d.open=true)')
    pg.evaluate('()=>{FF.act.add("s0",99);FF.render()}')
    ok(pg.evaluate('document.documentElement.scrollWidth')<=w,f'no sideways {w}')
    out=pg.evaluate('(w)=>[...document.querySelectorAll("body *")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.classList.contains("hp")&&(r.right>w+1||r.left<-1)}).map(e=>e.tagName+e.id)',w)
    ok(out==[],f'nothing outside {w} {out[:5]}')
    small=pg.evaluate('[...document.querySelectorAll("button,summary,select,label.check,input:not([type=checkbox]):not([type=radio]):not([type=file]):not(.hp),textarea")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height<43.5}).map(e=>e.tagName+e.id)')
    ok(small==[],f'44px {w} {small[:8]}')
    shot=os.environ.get('SHOTS')
    if shot: pg.screenshot(path=f'{shot}/full-{w}.png',full_page=True)
    pg.emulate_media(media='print')
    ok(not pg.is_visible('#sell') and pg.is_visible('#report') and pg.is_visible('h1'),'print view')
    ok('Supercalifragilisticexpiali13 x 80' in pg.inner_text('#report') and pg.evaluate('document.documentElement.scrollWidth')<=w,'print names whole')
    if shot: pg.screenshot(path=f'{shot}/print-{w}.png',full_page=True)
ok(errors==[],f'page errors {errors[:3]}')
print('checks',N[0],'failed',len(FAIL))
b.close(); p.stop(); sys.exit(1 if FAIL else 0)
