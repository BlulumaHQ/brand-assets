import io, json, math, os, random, subprocess, sys, pathlib
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H))
from reference import *
TMP=pathlib.Path('/home/claude/work/halfway-round'); TMP.mkdir(parents=True,exist_ok=True)
(TMP/'page.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+(H.parent/'app.html').read_text()+'</body></html>')
URL=(TMP/'page.html').as_uri(); K='halfway-round.v1'
ok=0; bad=[]
def check(c,n):
    global ok
    if c: ok+=1
    else: bad.append(n); print('FAIL',n)
errs=[]
def state(p): return json.loads(p.evaluate(f"localStorage.getItem('{K}')") or 'null')
def push(p,s):
    p.evaluate("""s=>{localStorage.setItem('halfway-round.v1',s);dispatchEvent(new StorageEvent('storage',{key:'halfway-round.v1'}))}""",json.dumps(s))
def txt(p,i): return p.evaluate(f"(document.getElementById('{i}')||{{}}).textContent")
def act(p,a): p.click(f'#hr [data-act={a}]')
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--no-sandbox'])
    def new(w=390,h=844,init=None):
        c=b.new_context(viewport={'width':w,'height':h},accept_downloads=True)
        if init: c.add_init_script(init)
        p=c.new_page(); p.on('console',lambda m: errs.append(m.text) if m.type=='error' else None); p.on('pageerror',lambda e:errs.append(str(e))); p.goto(URL); return c,p
    c,p=new()
    # main flow
    check(txt(p,'a-dec')=='9.6875 in x 2.0000 in','sample answer '+str(txt(p,'a-dec')))
    act(p,'add'); check('Fill in' in txt(p,'answer'),'blank jar asks')
    for i,v in [('name','Honey 1lb'),('measure','9 7/16'),('height','3'),('top','0'),('bottom','1/4'),('extra','1/4')]: p.fill('#'+i,v)
    check(txt(p,'a-dec')=='9.6875 in x 2.7500 in','typed answer')
    check('9.4375 in = 239.7 mm' in txt(p,'h-measure'),'read-as')
    s0=state(p)['jars'][1]
    for _ in range(5): p.wait_for_timeout(10); act(p,'mm'); check(p.input_value('#measure')=='239.71','mm shown'); act(p,'in')
    check(state(p)['jars'][1]==s0 and p.input_value('#measure')=='9.4375','unit round trip lossless')
    # bad input
    for v,word in [('-1','negative'),('abc','number'),('9,5','number'),('1000','Too big'),('9 17/16','fraction'),('0','more than 0')]:
        p.fill('#measure',v); check(word.lower() in txt(p,'h-measure').lower() and p.locator('#a-dec').count()==0,'bad '+v)
    p.fill('#measure',''); check('Not filled' in txt(p,'h-measure') and 'Fill in' in txt(p,'answer'),'empty not zero')
    p.fill('#measure','9'); p.fill('#top','3'); check('whole height' in txt(p,'h-bottom') and p.locator('#a-dec').count()==0,'H<=0'); p.fill('#top','0')
    p.fill('#name','🍯'*60); check(len(state(p)['jars'][1]['name'].encode('utf-16-le'))//2<=80,'emoji name')
    # sample
    act(p,'clear'); check(len(state(p)['jars'])==1 and p.is_hidden('#samplebar'),'clear keeps own, bar gone')
    act(p,'undo'); check(len(state(p)['jars'])==2 and p.is_visible('#samplebar'),'undo clear')
    c2,q=new(); q.reload(); check(q.is_visible('#samplebar'),'sample survives reload')
    q.fill('#height','3'); check(q.is_hidden('#samplebar') and not state(q)['jars'][0].get('sample'),'edited not sample')
    q.wait_for_timeout(10); check(q.locator('#hr [data-act=clear]').is_visible()==False,'no clear for edited'); c2.close()
    # slow double clicks
    for gap in (350,600,900):
        for a,delta in (('add',1),('del',-1)):
            p.wait_for_timeout(1250); n=len(state(p)['jars']); box=p.locator(f'#hr [data-act={a}]').bounding_box()
            act(p,a); p.wait_for_timeout(gap); p.mouse.click(box['x']+5,box['y']+5) if a=='add' else act(p,a) if p.is_enabled(f'#hr [data-act={a}]') else None
            check(len(state(p)['jars'])==n+delta,f'{a} double {gap}: {n}->{len(state(p)["jars"])}')
        c3,q=new(); act(q,'clear'); q.wait_for_timeout(gap); act(q,'undo'); check(len(state(q)['jars'])==1,f'clear then undo {gap}'); c3.close()
    # 20 changes, 20 undos
    c4,q=new(); hist=[]
    for i in range(20):
        hist.append(q.input_value('#height'))
        q.fill('#height',str(3+i)); q.evaluate('document.activeElement.blur()')
    for i in range(20):
        act(q,'undo'); check(q.input_value('#height')==hist[19-i],f'undo {i}')
    q.locator('#height').press_sequentially('12'); act(q,'undo'); check(q.input_value('#height')=='2.5','typing is one undo step '+q.input_value('#height'))
    # export / import
    q.fill('#name','Keep me'); before=txt(q,'answer')
    with q.expect_download() as d: act(q,'export')
    f=TMP/'exp.json'; d.value.save_as(str(f))
    q.fill('#height','7'); q.set_input_files('#imp',str(f)); q.wait_for_timeout(200); check('Replace your 1' in txt(q,'imptext'),'import preview')
    act(q,'impyes'); check(q.input_value('#height')=='7','replace under 400ms ignored')
    q.wait_for_timeout(450); act(q,'impyes'); check(txt(q,'answer')==before,'import same answer')
    act(q,'undo'); check(q.input_value('#height')=='7','undo import')
    for name,content in [('a.json','{nope'),('b.json','{"v":1,"jars":[{"id":"<x>"}]}'),('c.json','null')]:
        (TMP/name).write_text(content); s=state(q); q.set_input_files('#imp',str(TMP/name)); q.wait_for_timeout(100)
        check('Nothing changed' in txt(q,'imptext') and state(q)==s and q.is_hidden('#hr [data-act=impyes]'),'bad import '+name)
    c4.close()
    # two tabs
    c5,t1=new(); t2=c5.new_page(); t2.goto(URL)
    t1.fill('#name','from one'); t2.wait_for_timeout(200); check(t2.input_value('#name')=='from one','tab sync')
    t2.fill('#height','4'); t1.wait_for_timeout(200); check(state(t1)['jars'][0]['name']=='from one' and state(t1)['jars'][0]['height']==4*IN,'no overwrite')
    t1.evaluate(f"(()=>{{const s=JSON.parse(localStorage.getItem('{K}'));s.rev+=5;s.jars[0].name='newer';localStorage.setItem('{K}',JSON.stringify(s))}})()")
    t1.fill('#top','0'); check(state(t1)['jars'][0]['name']=='newer' and 'Another tab' in txt(t1,'warn'),'stale tab does not save'); c5.close()
    # damaged save
    c6,q=new(); q.evaluate(f"localStorage.setItem('{K}','{{broken')"); q.reload()
    q.fill('#height','4'); check(q.evaluate(f"localStorage.getItem('{K}')")=='{broken' and 'damaged' in txt(q,'warn'),'damaged kept')
    with q.expect_download() as d: act(q,'dlbad')
    act(q,'fresh'); check(state(q)['v']==1,'start fresh'); c6.close()
    # storage off / full
    for n,js in [('off',"Object.defineProperty(window,'localStorage',{get(){throw new Error('x')}})"),('full',"Storage.prototype.setItem=function(){throw new Error('q')}")]:
        c7,q=new(init=js); act(q,'add'); check('save' in txt(q,'warn').lower() and q.locator('#sel option').count()==2,'storage '+n); c7.close()
    # pictures
    c8,q=new()
    Image.new('RGB',(1000,300),'white').save(TMP/'a.png'); q.set_input_files('#file',str(TMP/'a.png')); q.wait_for_timeout(300)
    check(txt(q,'imginfo')==imgtext(1000,300,int(9.6875*IN),2*IN,'in','up'),'image text '+txt(q,'imginfo'))
    q.reload(); q.wait_for_timeout(300); check('1000 x 300' in txt(q,'imginfo'),'image persists')
    (TMP/'x.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 50" onload="window.pwn=1"><script>window.pwn=1</script><rect width="200" height="50" fill="red"/></svg>')
    q.set_input_files('#file',str(TMP/'x.svg')); q.wait_for_timeout(300); check(txt(q,'imginfo').startswith('SVG') and q.evaluate('window.pwn===undefined') and q.locator('#hr script').count()==0,'svg safe')
    q.evaluate("(()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k.includes('.img.'))throw new Error('q');return o.call(this,k,v)}})()")
    q.set_input_files('#file',str(TMP/'a.png')); q.wait_for_timeout(300); q.fill('#height','3')
    check('too big to save' in txt(q,'imginfo') and state(q)['jars'][0]['height']==3*IN,'image quota'); c8.close()
    # projection pixels
    c9,q=new(); errpx=[]; rng=random.Random(5)
    for case in range(12):
        C=rng.uniform(6,14); ht=rng.uniform(2,5); ov=.25; style=rng.choice(['full','front'])
        ex=ov if style=='full' else C*.6
        j=dict(id=f'p{case}',name='p',mode='c',measure=round(C*IN),height=round(ht*IN),top=0,bottom=0,style=style,extra=round(ex*IN))
        W=(-(-(j['measure']+j['extra'])//15875) if style=='full' else j['extra']//15875)*15875
        push(q,dict(v=1,rev=case*10+50,unit='in',paper='letter',margin=0,space=0,sel=j['id'],jars=[j]))
        iw=3000; ih=600; im=Image.new('RGB',(iw,ih),'white'); d=ImageDraw.Draw(im)
        step=W/8; lines=[k*step for k in range(-3,4)]
        for x in lines: cx=(x+W/2)/W*iw; d.rectangle([cx-5,0,cx+4,ih],fill='black')
        im.save(TMP/'l.png'); q.set_input_files('#file',str(TMP/'l.png')); q.wait_for_timeout(250)
        turn=rng.choice([0,0,25,-40]); q.evaluate(f"(()=>{{const t=document.getElementById('turn');t.value={turn};t.dispatchEvent(new Event('input',{{bubbles:true}}))}})()")
        row=q.evaluate("Array.from(document.getElementById('cv').getContext('2d').getImageData(0,210,420,1).data)")
        R=j['measure']/(2*math.pi); sc=min(360/(2*R),390/j['height']); Rp=R*sc
        for x in lines:
            th=x/R-math.radians(turn)
            th=math.atan2(math.sin(th),math.cos(th))
            if abs(th)>math.radians(60): continue
            want=210+Rp*math.sin(th)
            xs=[i for i in range(int(want)-7,int(want)+8) if 0<=i<420]
            wt=[max(0,120-row[i*4]) for i in xs]
            if not sum(wt): errpx.append(99); continue
            errpx.append(abs(sum((i+.5)*w for i,w in zip(xs,wt))/sum(wt)-want))
    check(len(errpx)>30 and max(errpx)<1.0,f'projection n={len(errpx)} max={max(errpx):.2f}px'); print('projection lines',len(errpx),'max err px',round(max(errpx),2))
    c9.close()
    # print true size
    for unit,paper,meas,ht in [('in','letter',9.4375,2.5),('mm','a4',12.0,4.0),('in','letter',5.0,3.0)]:
        c10,q=new()
        j=dict(id='q',name='q',mode='c',measure=round(meas*IN),height=round(ht*IN),top=0,bottom=0,style='full',extra=IN//4)
        push(q,dict(v=1,rev=99,unit=unit,paper=paper,margin=IN//4,space=0,sel='q',jars=[j])); q.wait_for_timeout(300)
        q.pdf(path=str(TMP/'s.pdf'),prefer_css_page_size=True,print_background=True)
        for f in TMP.glob('pg*'): f.unlink()
        subprocess.run(['pdftoppm','-r','508','-png',str(TMP/'s.pdf'),str(TMP/'pg')],check=True)
        Wmm=(meas+.25)*25.4; Wmm=math.ceil(Wmm*10-1e-6)/10 if unit=='mm' else Wmm; Hmm=ht*25.4; Hmm=math.floor(Hmm*10+1e-6)/10 if unit=='mm' else Hmm; m=6.35; pwmm=PAPER[paper][0]/MM
        L=pwmm-2*m; exp=[Wmm] if Wmm<=L else [L, Wmm-(L-10)]
        rects=[];bars=[]
        for f in sorted(TMP.glob('pg*.png')):
            im=Image.open(f).convert('L'); wpx,hpx=im.size; px=im.load()
            check(abs(wpx/20-pwmm)<.5,'paper width')
            # horizontal black runs
            runs={}
            data=im.point(lambda v:255 if v<60 else 0)
            for y in range(hpx):
                line=data.crop((0,y,wpx,y+1)).tobytes(); x=line.find(b'\xff')
                while x>=0:
                    e=line.find(b'\x00',x); e=wpx if e<0 else e
                    if e-x>400: runs.setdefault((x,e),[]).append(y)
                    x=line.find(b'\xff',e)
            for (x0,x1),ys in sorted(runs.items(),key=lambda t:t[1][0]):
                groups=[[ys[0]]]
                for y in ys[1:]:
                    if y-groups[-1][-1]>1: groups.append([y])
                    else: groups[-1].append(y)
                if len(groups)==1 and len(groups[0])<60: bars.append((x1-x0)/20)
                else:
                    for a,z in zip(groups[::2],groups[1::2]): rects.append(((x1-x0)/20,(z[-1]+1-a[0])/20))
        check(any(abs(v-25.4)<.3 for v in bars) and any(abs(v-50)<.3 for v in bars),f'bars {bars}')
        check(len(rects)==len(exp) and all(abs(r[0]-e)<.3 and abs(r[1]-Hmm)<.3 for r,e in zip(rects,exp)),f'print {rects} want {exp} x {Hmm}')
        print('print',paper,'got',[(round(a,2),round(b,2)) for a,b in rects],'want',[round(e,2) for e in exp],round(Hmm,2),'bars',bars)
        c10.close()
    # random: every number on screen
    c11,q=new(); rng=random.Random(20261229); n=0; wrong=[]; tried=0
    rev=1000
    while n<3200:
        s,j=rand(rng); tried+=1; e=screen(s,j)
        if not e: continue
        rev+=1; s['rev']=rev; parts=e.pop('parts')
        got=q.evaluate("""([s,ids])=>{localStorage.setItem('halfway-round.v1',s);dispatchEvent(new StorageEvent('storage',{key:'halfway-round.v1'}));
          const o={};ids.forEach(i=>o[i]=(document.getElementById(i)||{}).textContent);o.parts=document.querySelectorAll('#hr-print .part').length;return o}""",[json.dumps(s),list(e)])
        gp=got.pop('parts')
        if got!=e or gp!=parts: wrong.append((j,s,{k:(got[k],e[k]) for k in e if got[k]!=e[k]},gp,parts))
        n+=1
    check(not wrong,'random '+str(wrong[:2])); print('random screen cases',n,'wrong',len(wrong))
    # shown width never below around+overlap (full) or above the exact width (gap, front)
    br=0
    for _ in range(3000):
        s,j=rand(rng); j.pop('wtop',None); j.pop('wbot',None)
        if not screen(s,j): continue
        rev+=1; s['rev']=rev; W=calc(j,s['unit'])['xW']
        t=q.evaluate("""s=>{localStorage.setItem('halfway-round.v1',s);dispatchEvent(new StorageEvent('storage',{key:'halfway-round.v1'}));return document.getElementById('a-dec').textContent}""",json.dumps(s))
        v=float(t.split()[0])*(IN if s['unit']=='in' else MM)
        br+= (v<W-0.01) if j['style']=='full' else (v>W+0.01)
    check(br==0,'width bound'); print('width bound wrong',br)
    # SVG size conversion, same function as the page uses
    def attr():
        if rng.random()<.1: return None
        num=rng.choice([str(rng.randint(0,5000)),f'{rng.uniform(0,500):.3f}','.5','1e2','-3','abc','','5 5'])
        return num+rng.choice(['','px','mm','cm','in','pt','pc','em','%','vw','rem','ex','MM',' mm'])
    cases=[(attr(),attr(),rng.choice([None,'0 0 30 10','0,0,200,50','0 0 0 5','bad'])) for _ in range(5000)]
    got=q.evaluate('c=>c.map(a=>__hr.svgSize(a[0],a[1],a[2]))',cases)
    bs=[(c_,g,svgsize(*c_)) for c_,g in zip(cases,got) if (g is None)!=(svgsize(*c_) is None) or (g and any(abs(x-y)>1e-9*max(1,y) for x,y in zip(g,svgsize(*c_))))]
    check(not bs,'svg sizes '+str(bs[:3])); print('svg size cases',len(cases),'wrong',len(bs))
    # random image shape/dpi against the real engine via upload
    rw=0
    for k in range(60):
        s,j=rand(rng)
        while not screen(s,j): s,j=rand(rng)
        rev+=1; s['rev']=rev; j['id']=s['sel']=f'i{k}'; push(q,s)
        iw,ih=rng.randint(50,3000),rng.randint(50,1200); Image.new('RGB',(iw,ih),'white').save(TMP/'r.png'); q.set_input_files('#file',str(TMP/'r.png')); q.wait_for_timeout(120)
        r=calc(j,s['unit']); want=imgtext(iw,ih,r['W'],r['H'],s['unit'],'up' if j['style']=='full' else 'down')
        got=txt(q,'imginfo').split(' This picture is')[0]
        if got!=want: rw+=1; print(got,'|',want)
    check(rw==0,'random images'); print('random image cases 60 wrong',rw)
    c11.close()
    # form, layout
    for w,h in ((390,844),(1440,900)):
        c12,q=new(w,h)
        check(q.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'no sideways scroll {w}')
        small=q.evaluate("[...document.querySelectorAll('#hr button,#hr select,#hr input:not([type=checkbox]):not([name=website]):not(#imp)')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<44&&e.type!='range').map(e=>e.id||e.textContent)")
        check(not small,f'44px {small}')
        q.evaluate("document.addEventListener('submit',e=>{window.sub=!e.defaultPrevented;e.preventDefault()})")
        q.fill('#em','a@b.co'); q.check('#hr [name=consent]'); q.click('#hr form button'); check(q.evaluate('window.sub===true'),'form submit free')
        q.screenshot(path=str(TMP/f'shot{w}.png'),full_page=True); c12.close()
    b.close()
check(not errs,'console '+str(errs[:3]))
print('PASS',ok,'FAIL',len(bad),bad[:5])
sys.exit(1 if bad else 0)
