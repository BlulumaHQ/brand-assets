import json, random, re, os, pathlib, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,os.path.dirname(__file__)); import ref
APP=(pathlib.Path(__file__).parent.parent/'app.html').resolve().as_uri()
R=random.Random(int(os.environ.get('SEED','7'))); N=int(os.environ.get('N','5000'))
ATOMS=['egg','Eggs','a','Bee\'s','"q"','&amp;','&','<img src=x onerror=alert(1)>','</style><script>alert(1)</script>','</title>','é','蛋','x'*25,'$5','--',' ','\t','\n','\ud800','<!--',']]>','50%','{}','`','\\']
def text(n,empty=.0):
    if R.random()<empty: return ''
    return ''.join(R.choice(ATOMS)+R.choice([' ','']) for _ in range(R.randint(1,5)))[:n]
def day(): return f"{R.randint(2026,2028)}-{R.randint(1,12):02d}-{R.randint(1,28):02d}"
def tm(): return R.choice(['00:00','00:30','08:00','09:05','11:59','12:00','12:30','13:00','18:00','23:59',f'{R.randint(0,23):02d}:{R.randint(0,59):02d}'])
def hour():
    m=R.choice(['closed','open','open','dawn']); o,c=sorted([tm(),tm()])
    if R.random()<.04: o,c=c,o
    if R.random()<.02: c=''
    return {'m':m,'o':o,'c':c}
def state(today):
    pool=[hour() for _ in range(R.randint(1,3))]
    items=[]
    for n in range(R.choice([0,1,3,5,9,40])):
        pwyl=R.random()<.2; u=R.choice(['dozen','each','lb','bunch','bag','jar','custom'])
        items.append({'id':f'i{n}','name':text(60).strip() or 'n','pwyl':pwyl,'cents':None if pwyl else R.choice([0,5,50,100,999999,R.randint(0,999999)]),'unit':u,'custom':(text(30).strip() or 'per tray') if u=='custom' else '','status':R.choice(['in','soon','out']),'date':R.choice(['',today,day()]),'ex':False})
    ph=R.choice(['','','(555) 010-0199','+1 604.555.0123','5550100199','123','555-010-0199 ext 2','((555)) 0100199','<b>','+44 20 7946 0958'])
    ex={'name':False,'intro':False,'find':False,'phone':False,'pay':{k:False for k,_ in ref.PAY},'days':[False]*7}
    return {'v':1,'name':text(60,.03),'intro':text(140,.3),'find':text(200,.3),'phone':ph,'pay':{k:{'on':R.random()<.4,'note':text(60,.4)} for k,_ in ref.PAY},'hours':[dict(R.choice(pool)) if R.random()<.8 else hour() for _ in range(7)],'items':items,'layout':R.choice(['list','cards','side']),'ex':ex}
fail=[]; counts={'pages':0,'signs':0,'problem':0,'price':0,'hrs':0}
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); app=b.new_page(); app.goto(APP); out=b.new_page(); reqs=[]; dialogs=[]
    out.on('request',lambda r:reqs.append(r.url)); out.on('dialog',lambda d:(dialogs.append(1),d.dismiss()))
    for n in range(N):
        today=day(); s=state(today); js=json.dumps(s)  # escaped JSON keeps lone surrogates intact
        r=app.evaluate("([j,t])=>{const s=JSON.parse(j);const p=__eof.problems(s);return {p,h:p.length?null:__eof.buildPage(s,t),g:p.length?null:__eof.buildSign(s,t)}}",[js,today])
        if len(r['p'])!=ref.nprob(s): fail.append(('problems',n,r['p'],s['phone'],s['hours']))
        if r['p']: counts['problem']+=1; continue
        for key,exp,tag in (('h',ref.page(s,today),'pages'),('g',ref.sign(s,today),'signs')):
            h=r[key]; out.set_content(h)
            got=ref.norm(out.evaluate('document.body.innerText')); counts[tag]+=1
            if got!=exp: fail.append((tag,n,got[:400],exp[:400]))
            if out.evaluate("document.querySelectorAll('script,img,link,iframe,object,[src]').length"): fail.append(('element',n,tag))
            # parsed DOM, not raw text: escaped user text inside an attribute is not an event handler
            if out.evaluate("[...document.querySelectorAll('*')].some(e=>[...e.attributes].some(a=>a.name.startsWith('on')))||/url\\(|@import/.test([...document.querySelectorAll('style')].map(e=>e.textContent).join())"): fail.append(('active',n))
        h=r['h']; out.set_content(h)
        head=out.evaluate("[document.title,document.querySelector('meta[name=description]').content,document.documentElement.lang,!!document.querySelector('meta[charset]'),!!document.querySelector('meta[name=viewport]'),[...document.links].map(a=>a.getAttribute('href'))]")
        nm=ref.norm(ref.tidy(s['name']))
        tel=ref.tidy(s['phone']); want=['tel:'+('+' if tel.startswith('+') else '')+re.sub(r'\D','',tel)] if tel else []
        if ref.norm(head[0])!=nm or head[2]!='en' or not head[3] or not head[4] or head[5]!=want or not head[1] or not h.startswith('<!doctype html>'): fail.append(('head',n,head,nm))
    # hours and price as separate pure functions
    for n in range(N):
        hs=[hour() for _ in range(2)]; hs=[h if h['m']!='open' or (h['c'] and h['c']>h['o']) else {'m':'closed','o':'','c':''} for h in hs]
        week=[R.choice(hs) for _ in range(7)]
        got=app.evaluate("h=>__eof.mergeHours(h)",week); counts['hrs']+=1
        if [tuple(x) for x in got]!=ref.hours(week): fail.append(('merge',got,ref.hours(week)))
    strs=[]; 
    for n in range(N):
        strs.append(R.choice([f'{R.randint(0,12000)}',f'{R.randint(0,9999)}.{R.randint(0,99):02d}',f'{R.randint(0,9999)}.{R.randint(0,9)}',f'.{R.randint(0,99)}',''.join(R.choice('0123456789.,-$ e') for _ in range(R.randint(0,7)))]))
    got=app.evaluate("a=>a.map(__eof.parsePrice)",strs)
    from decimal import Decimal
    for s,g in zip(strs,got):
        t=s.strip(); ok=bool(re.fullmatch(r'[0-9]{1,4}(\.[0-9]{1,2})?|\.[0-9]{1,2}',t)); e=int(Decimal(t)*100) if ok else None; counts['price']+=1
        if g!=e: fail.append(('price',s,g,e))
    if dialogs: fail.append(('dialog',len(dialogs)))
    if [u for u in reqs if not u.startswith(('about:','data:'))]: fail.append(('requests',reqs[:3]))
    b.close()
print(counts,'failures',len(fail))
for f in fail[:8]: print(ascii(f)[:900])
sys.exit(1 if fail else 0)
