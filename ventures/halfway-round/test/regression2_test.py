"""Second rejection: one cut size everywhere, on-screen relations (parsed from screen text), damaged data, bad margin, full storage."""
import json, math, pathlib, random, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent
TMP=pathlib.Path('/home/claude/work/halfway-round'); TMP.mkdir(parents=True,exist_ok=True)
(TMP/'reg2.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+(H.parent/'app.html').read_text()+'</body></html>')
URL='http://hr.test/'; IN=254000; K='halfway-round.v1'
fails=[]; n=0; errs=[]
def check(c,name):
    global n; n+=1
    if not c:
        fails.append(name)
        if len(fails)<25: print('FAIL',name)
NUM=r'([\d.]+) (in|mm)'
def jar(**k):
    j=dict(id='a',name='a',mode='c',measure=round(9.4375*IN),height=round(2.5*IN),top=IN//4,bottom=IN//4,style='full',extra=IN//4); j.update(k); return j
def mk(j,unit='in',rev=1,**k):
    s=dict(v=1,rev=rev,unit=unit,paper='letter',margin=IN//4,space=IN//8,sel=j['id'],jars=[j]); s.update(k); return s
PUSH="""s=>{localStorage.setItem('halfway-round.v1',s);dispatchEvent(new StorageEvent('storage',{key:'halfway-round.v1'}));
 const o={};['a-dec','a-16','a-see','a-zone','a-seam','sheet','h-measure','h-height','h-top','h-bottom','h-extra'].forEach(i=>o[i]=(document.getElementById(i)||{}).textContent||'');
 const v=document.querySelector('#hr-print .part svg image');o.pw=v&&+v.getAttribute('width');o.ph=v&&+v.getAttribute('height');return o}"""
def per(pw,ph,m,g,w,h):
    def c(s,l):
        k=0;pos=0
        while pos+l<=s+1e-6: k+=1;pos+=l+g
        return k
    return max(c(pw-2*m,w)*c(ph-2*m,h),c(pw-2*m,h)*c(ph-2*m,w))
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--no-sandbox'])
    def new(init=None):
        c=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
        c.route('**/*',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=(TMP/'reg2.html').read_text()) if r.request.url==URL else (r.continue_() if r.request.url.startswith(('data:','blob:')) else r.fulfill(body='')))
        if init: c.add_init_script(init)
        p=c.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.on('console',lambda m: errs.append(m.text) if m.type=='error' else None); p.set_default_timeout(3000); p.goto(URL); return c,p
    c,p=new(); rev=10
    def push(s):
        global rev; rev+=1; s['rev']=rev; return p.evaluate(PUSH,json.dumps(s))
    # reviewer cases
    g=push(mk(jar(measure=round(3.15*IN),height=round(7.5*IN))))
    check(g['sheet'].startswith('2 labels') and '3 7/16 x 7 in' in g['a-16'] and '3.4375 in x 7.0000 in' in g['a-dec'],'3 vs 2 '+g['sheet']+' '+g['a-dec'])
    g=push(mk(jar(style='front',extra=round(2.0625*IN))))
    check('2.0625 in x' in g['a-dec'] and 'middle 2.0625 in' in g['a-see'],'front '+g['a-dec']+g['a-see'])
    # property test on screen text
    rng=random.Random(7); done={'in':0,'mm':0}
    def L(lo,hi,step): return max(1,round(rng.uniform(lo,hi)*IN/step)*step)
    while min(done.values())<1700:
        unit=min(done,key=done.get); step=rng.choice([15875,7938,254,1000,100,1]); mode=rng.choice('cd')
        m=L(.5,19,step) if mode=='d' else L(.6,rng.choice([6,16,60]),step); C=m*math.pi if mode=='d' else m
        h=L(.4,rng.choice([3,9,12]),step); style=rng.choice(['full','gap','front'])
        ex=L(0,min(1,C/IN/2),step) if style=='full' else L(.07,C/IN*.95,step)
        j=jar(mode=mode,measure=m,height=h,top=L(0,h/IN*.3,step),bottom=L(0,h/IN*.3,step),style=style,extra=ex)
        s=mk(j,unit,paper=rng.choice(['letter','a4']),margin=L(.01,1,step),space=L(.01,.5,step))
        g=push(s)
        if not g['a-dec']: continue
        a=re.findall(NUM,g['a-dec']); W,Hh=float(a[0][0]),float(a[1][0]); U=25.4 if unit=='mm' else 1
        if not W or not Hh: continue
        done[unit]+=1; bad=[]
        see=[float(x[0]) for x in re.findall(NUM,g['a-see'])]; zone=[float(x[0]) for x in re.findall(NUM,g['a-zone'])]
        rd=lambda i:float(re.search(NUM,g[i]).group(1)); tol=.011 if unit=='mm' else .00011
        C=rd('h-measure')*(math.pi if mode=='d' else 1); x=rd('h-extra')
        if not see[0]<=W: bad.append('seen>label')
        if not see[1]<=see[0]: bad.append('looks>seen')
        if not zone[0]<=see[0]: bad.append('zone>seen')
        if not zone[1]<=zone[0] or not zone[1]<=see[1]: bad.append('zonelooks')
        if not Hh<=rd('h-height')-rd('h-top')-rd('h-bottom')+3*tol: bad.append('tall')
        if style=='full':
            if not W>=C+x-4*tol: bad.append('short')
            if abs(rd('a-seam')-x)>1e-9: bad.append('overlap differs')
        elif not W<=(C-x if style=='gap' else x)+4*tol: bad.append('wide')
        if unit=='in':
            f=re.search(r': (.+?) x (.+?) in',g['a-16']); v=lambda t:sum(__import__('fractions').Fraction(q) for q in t.split())
            if float(v(f[1]))!=W or float(v(f[2]))!=Hh: bad.append('1/16 differs')
        uw=W*IN/U if unit=='mm' else W*IN; uh=Hh*IN/U if unit=='mm' else Hh*IN
        pp={'letter':(2159000,2794000),'a4':(2100000,2970000)}[s['paper']]
        k=per(pp[0],pp[1],s['margin'],s['space'],uw,uh); got=int(g['sheet'].split()[0]) if g['sheet'][0].isdigit() else 0
        if got!=k: bad.append(f'count {got}!={k}')
        if k and a[0][0]+' ' and f"{a[0][0]} {a[0][1]} x {a[1][0]} {a[1][1]}" not in g['sheet']: bad.append('sheet size not named')
        mm=10000
        if g['pw'] is not None and (abs(g['pw']*mm-uw)>1 or abs(g['ph']*mm-uh)>1): bad.append('print size')
        check(not bad,f'{bad} {unit} {j} {g["a-dec"]} | {g["a-see"]} | {g["sheet"]}')
    print('property cases',done)
    c.close()
    # damaged data of every shape
    ok=mk(jar())
    def mod(**k): s=json.loads(json.dumps(ok)); s.update(k); return s
    def mj(**k): s=json.loads(json.dumps(ok)); s['jars'][0].update(k); return s
    cases=['{broken','null','[]','5','"x"','true','{}',{"v":2,"rev":5,"jars":{}},{"v":1,"rev":5,"unit":"cm","jars":[]},mod(v=2,rev=9),mod(jars={}),mod(jars=[None],rev=5),mod(jars=[{"id":"a"}],rev=5),
        mod(unit='cm',rev=5),mod(paper='toString',rev=5),mod(margin='5',rev=5),mod(margin=None and 1,rev='7'),mod(rev=None),mod(rev=1e300),mj(measure='9'),mj(measure='NaN'),mj(height=1.5),'{"v":1,"rev":NaN}']
    for i,bad in enumerate(cases):
        raw=bad if isinstance(bad,str) else json.dumps(bad); c,p=new(); e0=len(errs)
        try:
            p.evaluate("r=>localStorage.setItem('halfway-round.v1',r)",raw); p.reload()
            check(p.is_visible('#hr [data-act=fresh]') and p.evaluate(f"localStorage.getItem('{K}')")==raw,f'{i} flagged and kept {raw[:60]}')
            p.click('#hr [data-act=fresh]'); s=json.loads(p.evaluate(f"localStorage.getItem('{K}')"))
            check(s['v']==1 and s['unit']=='in' and isinstance(s['jars'],list) and len(s['jars'])==1 and p.is_hidden('#warn') and p.is_hidden('#hr [data-act=fresh]'),f'{i} fresh replaced {raw[:60]}')
            with p.expect_download() as d: p.click('#hr [data-act=dlbad]')
            check(pathlib.Path(d.value.path()).read_text()==raw,f'{i} damaged downloadable after fresh')
            p.fill('#height','4'); p.reload(); check(p.input_value('#height')=='4' and p.is_hidden('#warn'),f'{i} works after')
            (TMP/'bad.json').write_text(raw); p.set_input_files('#imp',str(TMP/'bad.json')); p.wait_for_timeout(80)
            check('Nothing changed' in p.inner_text('#imptext'),f'{i} import refused {raw[:60]}')
        except Exception as e: check(False,f'{i} {raw[:50]} {str(e).splitlines()[0]}')
        check(len(errs)==e0,f'{i} errors {errs[e0:e0+1]}'); c.close()
    # damage arriving while the page is open is not overwritten
    for raw in ('{broken','{"v":2,"rev":1,"jars":{}}'):
        c,p=new(); p.evaluate("r=>localStorage.setItem('halfway-round.v1',r)",raw); p.fill('#height','4')
        check(p.evaluate(f"localStorage.getItem('{K}')")==raw and p.is_visible('#hr [data-act=fresh]') and p.input_value('#height')=='4','live damage kept '+raw)
        c.close()
    c,p=new(); p.fill('#margin','abc'); check(p.is_disabled('#printbtn') and 'page margin' in p.inner_text('#stripnote').lower(),'bad margin '+p.inner_text('#stripnote'))
    p.fill('#margin','0.25'); check(p.is_enabled('#printbtn'),'margin fixed'); c.close()
    Image.new('RGB',(900,300),'red').save(TMP/'reg.png')
    c,p=new("Storage.prototype.setItem=function(){throw new Error('q')}"); p.set_input_files('#file',str(TMP/'reg.png')); p.wait_for_timeout(300); t=p.inner_text('#imginfo')
    check('settings are saved' not in t and 'Neither' in t,'full storage message '+t); c.close()
    b.close()
check(not errs,'errors '+str(errs[:2]))
print('regression2 checks',n,'fail',len(fails))
sys.exit(1 if fails else 0)
