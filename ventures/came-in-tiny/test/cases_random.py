"""Random cases through the real page. Reference rules are written here from test/SPEC.md and share no code with app.html.
   python3 test/cases_random.py [count] [seed]"""
import sys, re, io, random, base64, subprocess, pathlib, tempfile, os, xml.etree.ElementTree as ET
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
N=int(sys.argv[1]) if len(sys.argv)>1 else 2100
SEED=int(sys.argv[2]) if len(sys.argv)>2 else 1
S='http://www.w3.org/2000/svg'
PER={'in':1,'cm':1/2.54,'mm':1/25.4,'pt':1/72,'pc':1/6}
PNG=base64.b64encode((lambda b:(Image.new('RGBA',(4,4),(9,90,200,255)).save(b,'PNG'),b.getvalue())[1])(io.BytesIO())).decode()
def short(n):
    if n<0.01: return float('%.2g'%n)
    return int(n*100+0.5)/100
def num(r,v):
    s=r.choice(['plain','plain','sci','plus','dot'])
    if s=='sci': return '%.6e'%v
    if s=='plus' and v>0: return '+%.4f'%v
    if s=='dot' and 0<v<1: return ('%.4f'%v)[1:]
    return '%.4f'%v

def gen(i,r):
    c={'i':i,'kind':r.choice(['geo','geo','check'])}
    p=r.choice(['','','svg:'])
    wu=r.choice(['','px','in','cm','mm','pt','pc','%','none','em'])
    hu=wu if r.random()<0.6 else r.choice(['','px','in','cm','mm','pt','pc','none','%'])
    has_vb=r.random()<0.7
    # viewBox in user units, possibly negative origin
    vx=r.choice([0,0,r.uniform(-500,500)]); vy=r.choice([0,0,r.uniform(-500,500)])
    vw=r.choice([r.uniform(20,900),100,3000]); vh=vw*r.choice([1,0.5,2,r.uniform(.4,2.5)])
    vx,vy,vw,vh=[round(a,4) for a in (vx,vy,vw,vh)]
    def dim(u,px):
        if u=='none': return None
        if u=='%': return r.choice(['100%','50%'])
        if u=='em': return '10em'
        if u in PER: v=px/96/PER[u]
        else: v=px
        return num(r,round(v,4))+u
    base=r.uniform(40,1200)
    ratio=vh/vw if has_vb and r.random()<0.8 else r.uniform(.4,2.2)
    ws=dim(wu,base); hs=dim(hu,base*ratio)
    wrong_case=(not has_vb) and r.random()<0.15
    par=r.choice([None,None,None,'none','xMidYMid meet','xMinYMin meet','xMaxYMax slice'])
    def val(s):
        if s is None: return None
        m=re.match(r'^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(px|in|cm|mm|pt|pc)?$',s)
        if not m or float(m[1])<=0: return None
        return (float(m[1]), '' if m[2] in (None,'px') else m[2])
    W,H=val(ws),val(hs); vb=(vx,vy,vw,vh) if has_vb else None
    if not(W and H):
        if vb and W: H=(W[0]*vh/vw,W[1])
        elif vb and H: W=(H[0]*vw/vh,H[1])
        elif vb: W,H=(vw,''),(vh,'')
        else: W=H=None
    inch=lambda l,d: l[0]*PER[l[1]] if l[1] else l[0]/d
    exp={'W':W,'H':H,'vb':vb}
    if W:
        exp['at96']=(inch(W,96),inch(H,96)); exp['at72']=(inch(W,72),inch(H,72)); exp['physical']=bool(W[1] and H[1])
    # where the drawing goes, in user units
    if vb: area=(vx,vy,vw,vh)
    elif W: area=(0,0,exp['at96'][0]*96,exp['at96'][1]*96)
    else: area=(0,0,300,150)
    ax,ay,aw,ah=area
    t=lambda name,attrs,inner=None: '<%s%s %s%s'%(p,name,attrs,'/>' if inner is None else '>%s</%s%s>'%(inner,p,name))
    body=[]; defs=[]; bbox=None; counts=dict(text=0,image=0,line=0,gradient=0,filter=0,mask=0,clip=0,hidden=0); colors=set()
    def grow(x0,y0,x1,y1):
        nonlocal bbox
        bbox=(x0,y0,x1,y1) if not bbox else (min(bbox[0],x0),min(bbox[1],y0),max(bbox[2],x1),max(bbox[3],y1))
    PAL=['#000000','#ff0000','#00ff00','#0000ff','#123456','#abcdef']
    if c['kind']=='geo':
        for k in range(r.randint(1,4)):
            x=ax+aw*r.uniform(.05,.6); y=ay+ah*r.uniform(.05,.6); w=aw*r.uniform(.08,.3); h=ah*r.uniform(.08,.3)
            col=r.choice(PAL); colors.add(col)
            typ=r.choice(['rect','rect','circle','ellipse','stroked','moved','scaled','path'])
            if typ=='rect': body.append(t('rect','x="%r" y="%r" width="%r" height="%r" fill="%s"'%(x,y,w,h,col))); grow(x,y,x+w,y+h)
            elif typ=='circle':
                q=min(w,h)/2; body.append(t('circle','cx="%r" cy="%r" r="%r" fill="%s"'%(x+q,y+q,q,col))); grow(x,y,x+2*q,y+2*q)
            elif typ=='ellipse': body.append(t('ellipse','cx="%r" cy="%r" rx="%r" ry="%r" style="fill:%s"'%(x+w/2,y+h/2,w/2,h/2,col))); grow(x,y,x+w,y+h)
            elif typ=='stroked':
                sw=min(w,h)*.2; body.append(t('rect','x="%r" y="%r" width="%r" height="%r" fill="%s" stroke="%s" stroke-width="%r"'%(x,y,w,h,col,col,sw))); grow(x-sw/2,y-sw/2,x+w+sw/2,y+h+sw/2)
            elif typ=='moved': body.append(t('g','transform="translate(%r,%r)"'%(x,y),t('rect','width="%r" height="%r" fill="%s"'%(w,h,col)))); grow(x,y,x+w,y+h)
            elif typ=='scaled': body.append(t('rect','transform="scale(2)" x="%r" y="%r" width="%r" height="%r" fill="%s"'%(x/2,y/2,w/2,h/2,col))); grow(x,y,x+w,y+h)
            else: body.append(t('path','d="M%r %r h%r v%r h%r Z" fill="%s"'%(x,y,w,h,-w,col))); grow(x,y,x+w,y+h)
    else:
        css=[]; colors=set()
        defs.append(t('rect','id="unused%d" width="5" height="5" fill="#777777"'%i))
        defs.append(t('text','x="1" y="9"','unused'))
        defs.append(t('linearGradient','id="g1"',t('stop','offset="0" stop-color="#f00"')))
        defs.append(t('filter','id="f1"',t('feGaussianBlur','stdDeviation="1"')))
        defs.append(t('mask','id="m1"',t('rect','width="9999" height="9999" fill="#fff"')))
        defs.append(t('clipPath','id="c1"',t('rect','width="9999" height="9999"')))
        defs.append(t('path','id="leaf" d="M0 0h9v9z"'))
        xy='x="%r" y="%r" width="%r" height="%r"'%(ax+aw*.1,ay+ah*.1,aw*.2,ah*.2)
        for k in range(r.randint(1,9)):
            what=r.choice(['fill','attrline','styleline','groupline','classline','line','text','image','gradient','filter','mask','clip','none','vis','op','use','inherit'])
            col=r.choice(PAL)
            if what=='fill': body.append(t('rect',xy+' fill="%s"'%col)); colors.add(col)
            elif what=='attrline': body.append(t('rect',xy+' fill="none" stroke="#000"')); counts['line']+=1
            elif what=='styleline': body.append(t('rect',xy+' fill="#000" style="fill: none; stroke: red"')); counts['line']+=1
            elif what=='groupline': body.append(t('g','fill="none" stroke="#111"',t('rect',xy)+t('circle','r="4"'))); counts['line']+=2
            elif what=='classline':
                css.append('.cut%d{fill:none;stroke:#222}'%k); body.append(t('rect',xy+' class="a cut%d"'%k)); counts['line']+=1
            elif what=='line': body.append(t('line','x1="0" y1="0" x2="9" y2="9" stroke="#000"')); counts['line']+=1
            elif what=='text': body.append(t('text','x="%r" y="%r" fill="%s"'%(ax+aw/3,ay+ah/3,col),'Hi &amp; bye')); counts['text']+=1; colors.add(col)
            elif what=='image': body.append(t('image',xy+' href="data:image/png;base64,%s"'%PNG)); counts['image']+=1
            elif what=='gradient': body.append(t('rect',xy+' fill="url(#g1)"')); counts['gradient']+=1
            elif what in('filter','mask','clip'):
                an={'filter':'filter="url(#f1)"','mask':'mask="url(#m1)"','clip':'clip-path="url(#c1)"'}[what]
                body.append(t('rect',xy+' fill="%s" %s'%(col,an))); counts[what]+=1; colors.add(col)
            elif what=='none': body.append(t('g','display="none"',t('rect',xy)+t('text','y="3"','x'))); counts['hidden']+=1
            elif what=='vis': body.append(t('rect',xy+' visibility="hidden"')); counts['hidden']+=1
            elif what=='op': body.append(t('rect',xy+' style="opacity:0"')); counts['hidden']+=1
            elif what=='use': body.append(t('use','href="#leaf" x="3" fill="%s"'%col)); colors.add(col)
            else: body.append(t('g','fill="%s"'%col,t('rect',xy))); colors.add(col)
        if css: defs.insert(0,t('style','',''.join(css)))
    # dangerous content, which must disappear
    bad=r.sample(['script','onload','onclick','fo','alink','img','styleurl','import','pi','use','anim','cssesc','importsemi','importsemi'],r.choice([0,0,1,3,6]))
    danger=[]; rootx=''; pi=''
    if 'script' in bad: danger.append(t('script','','alert("evil.example")'))
    if 'onload' in bad: rootx+=' onload="alert(&quot;evil.example&quot;)"'
    if 'onclick' in bad: danger.append(t('g','ONCLICK="evil.example()" onmouseover="evil.example()"',''))
    if 'fo' in bad: danger.append(t('foreignObject','width="5" height="5"','<div xmlns="http://www.w3.org/1999/xhtml"><iframe src="http://evil.example/"></iframe></div>'))
    if 'alink' in bad: danger.append(t('a','href="http://evil.example/x"',''))
    if 'img' in bad: danger.append(t('image','xmlns:xl="http://www.w3.org/1999/xlink" width="5" height="5" xl:href="http://evil.example/a.png"'))
    if 'styleurl' in bad: danger.append(t('g','style="background-image:url(\'http://evil.example/b\')" fill="url(http://evil.example/c#x)"',''))
    if 'import' in bad: danger.append(t('style','','@import url(http://evil.example/d.css);'))
    if 'pi' in bad: pi='<?xml-stylesheet href="http://evil.example/s.css" type="text/css"?>'
    if 'use' in bad: danger.append(t('use','href="http://evil.example/e.svg#a"'))
    if 'anim' in bad: danger.append(t('a','href="#z"','<%sset attributeName="href" to="javascript:evil.example()"/>'%p))
    if 'importsemi' in bad: danger.append(t('style','',r.choice(["@import url('http://evil.example/css?family=Lato:wght@400;700');",'@import url(http://evil.example/a;b);','@IMPORT "http://evil.example/x;y" screen;',"/* @import url('a;b'); */@import url(\"http://evil.example/;\") layer(x);"])+'rect{stroke-miterlimit:3}'))
    if 'cssesc' in bad: danger.append(t('style','','.zz{fill:u\\72l(http://evil.example/f)}'))
    c['bad']=bad
    attrs=['xmlns%s="%s"'%(':svg' if p else '',S)]
    if ws is not None: attrs.append('width="%s"'%ws)
    if hs is not None: attrs.append('height="%s"'%hs)
    if vb:
        sep=r.choice([' ',',',', ','  ','\n'])
        attrs.append('viewBox="%s"'%sep.join(num(r,a) for a in vb))
    if wrong_case: attrs.append('%s="0 0 7 7"'%r.choice(['viewbox','ViewBox','VIEWBOX']))
    if par: attrs.append('preserveAspectRatio="%s"'%par)
    ent=r.random()<0.12; dt=''
    if ent:
        dt='<!DOCTYPE %ssvg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd" [\n <!ENTITY ns_x "http://ns.adobe.com/Extensibility/1.0/">\n <!ENTITY st0 "fill:#000000;">\n]>\n'%p
        attrs.append('xmlns:x="&ns_x;"')
        body.append(t('desc','x:a="1"','&ns_x;'))
    enc=r.choice(['utf-8','utf-8','utf-8-sig','utf-16','utf-16-le','utf-16-be'])
    decl='<?xml version="1.0" encoding="%s"?>\n'%('UTF-16' if '16' in enc else 'UTF-8') if r.random()<0.7 else ''
    text=decl+pi+dt+'<!-- made é -->\n<%ssvg %s%s>\n'%(p,' '.join(attrs),rootx)+t('title','','Leaf "é" & co'.replace('&','&amp;'))+t('defs','',''.join(defs))+''.join(danger)+''.join(body)+'\n</%ssvg>\n'%p
    c.update(enc=enc,data=text.encode(enc),text=text,exp=exp,area=area,par=par,bbox=bbox,counts=counts,colors=len(colors),ent=ent,p=p,wrong=wrong_case)
    # request
    c['side']=r.choice('wh'); c['unit']=r.choice(['in','cm'])
    c['size']=r.choice(['0.1','120','3','10','2.5']) if c['unit']=='in' else r.choice(['0.254','304.8','7.5','25'])
    if r.random()<0.6: c['size']='%.3f'%r.uniform(.3,60)
    c['inch']=float(c['size'])/(2.54 if c['unit']=='cm' else 1)
    c['mode']=('art' if (not W or r.random()<0.5) else 'canvas') if c['kind']=='geo' else ('canvas' if W else 'art')
    c['out']=r.choice(['in','in','72','96'])
    c['name']=r.choice(['leaf.svg','My Mug.SVG','a"b<c>.svg','名字 & co.svg','x.final.v2.svg','...svg'])
    return c

def mapping(c):
    e=c['exp']
    if not e['W']: return (1/96,1/96)
    W,H=e['at96']; vb=e['vb'] or (0,0,W*96,H*96)
    sx,sy=W/vb[2],H/vb[3]; par=c['par'] or 'xMidYMid meet'
    if e['vb'] and par!='none':
        sx=sy=(max if par.endswith('slice') else min)(sx,sy)
    return sx,sy

def tree(data):
    return ET.fromstring(data)
def canon(el,orig,root=True):
    """(tag, attrs, text, children); for the original, dangerous things are dropped first"""
    local=el.tag.split('}')[-1]
    at=dict(el.attrib)
    if root:
        for k in ('width','height','viewBox','style'): at.pop(k,None)
    kids=[]
    for k in el:
        ln=k.tag.split('}')[-1]
        if orig and (ln in('script','foreignObject') or (ln=='set' and k.get('attributeName')=='href')): continue
        kids.append((canon(k,orig,False),(k.tail or '').strip()))
    if orig:
        for k in list(at):
            v=at[k]
            if k.lower().startswith('on') or (k.split('}')[-1]=='href' and 'evil.example' in v): del at[k]
            elif 'evil.example' in v: at[k]=re.sub(r"url\([^)]*evil\.example[^)]*\)",'none',v)
    text=(el.text or '').strip()
    if local=='style' and orig:
        if 'rect{stroke-miterlimit:3}' in text: text=('/* @import url(\'a;b\'); */' if text.startswith('/*') else '')+'rect{stroke-miterlimit:3}'
        else:
            text=re.sub(r'@import[^;]*;','',text)
            if 'evil.example' in text: text='.zz{fill:none}'
    if local=='style': text=re.sub(r'/\*.*?\*/','',text,flags=re.S).strip()
    return (el.tag,sorted(at.items()),text,kids)

def render(data,w,h):
    with tempfile.NamedTemporaryFile(suffix='.svg',delete=False) as f: f.write(data)
    out=subprocess.run(['rsvg-convert','-w',str(w),'-h',str(h),'-a',f.name],capture_output=True)
    os.unlink(f.name)
    if out.returncode: raise RuntimeError(out.stderr.decode()[:200])
    return Image.open(io.BytesIO(out.stdout)).convert('RGBA')

fails=[]; stats=dict(cases=0,downloads=0,art=0,canvas=0,renders=0,artrender=0,entity=0,dangerous=0,utf16=0,prefix=0,refused=0,numbers=0)
def check(cond,c,msg):
    stats['numbers']+=1
    if not cond: fails.append((c['i'],msg))

wrap=HERE/('_page%d.html'%SEED)
wrap.write_text('<!doctype html><meta charset="utf-8"><body>'+(HERE.parent/'app.html').read_text())
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844},accept_downloads=True)
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); net=[]
    pg.on('request',lambda q: net.append(q.url) if not q.url.startswith(('file:','blob:','data:')) else None)
    pg.goto(wrap.as_uri())
    for i in range(N):
        c=gen(i,random.Random(SEED*1000003+i)); e=c['exp']; stats['cases']+=1
        try:
            pg.set_input_files('#cit-file',files=[{'name':c['name'],'mimeType':'image/svg+xml','buffer':c['data']}])
            pg.wait_for_function("n=>document.getElementById('cit-err').textContent||document.getElementById('cit-status').textContent==='Opened '+n",arg=c['name'],timeout=20000)
            err=pg.text_content('#cit-err')
            if err: check(False,c,'refused: '+err); continue
            now=pg.text_content('#cit-now')
            if not e['W']: check('does not say how big' in now,c,'should not know size: '+now[:80])
            else:
                got=[float(x) for x in re.findall(r'([\d.e+-]+) in (?:wide|tall)',now)]
                want=[short(v) for v in (e['at96'] if e['physical'] else e['at96']+e['at72'])]
                check(len(got)==len(want) and all(abs(g-w)<=max(0.0101,w*1e-6) for g,w in zip(got,want)),c,'now %s want %s'%(got,want))
                vb=e['vb']
                mm=vb and abs((e['at96'][0]/e['at96'][1])/(vb[2]/vb[3])-1)>0.0011
                near=vb and 0.0009<abs((e['at96'][0]/e['at96'][1])/(vb[2]/vb[3])-1)<=0.0011
                if not near: check(bool(mm)==('different shapes' in now),c,'mismatch note %s'%mm)
            if c['wrong']: check('Only "viewBox" counts' in now,c,'wrong case not said')
            rm=pg.text_content('#cit-removed'); check(bool(c['bad'])==bool(rm),c,'removed list %s %r'%(c['bad'],rm))
            if not e['W'] and c['kind']=='check' and c['counts']['text']+c['counts']['image']+c['counts']['line']+c['counts']['gradient']+c['colors']==0:
                # nothing visible and no page size: nothing can be sized
                check(pg.is_disabled('#cit-dl') and 'No visible shapes' in pg.text_content('#cit-artinfo'),c,'empty drawing should not download'); stats['refused']+=1; continue
            if c['kind']=='check':
                chk=pg.locator('#cit-checks li').all_text_contents()
                got={}
                keys={'live text':'text','embedded picture':'image','line-only':'line','gradient':'gradient','filter':'filter','use of a mask':'mask','clipping':'clip','hidden':'hidden','different fill':'colors'}
                for s in chk:
                    n,rest=s.split(' \u00d7 ',1)
                    got[next(v for k,v in keys.items() if k in rest)]=int(n)
                want={k:v for k,v in c['counts'].items() if v}
                if c['colors']: want['colors']=c['colors']
                check(got==want,c,'checklist got %s want %s'%(got,want))
            # choose size
            mode=c['mode']
            if mode=='art' and pg.is_disabled('input[value=art]'):
                check(False,c,'art unavailable: '+pg.text_content('#cit-artinfo')); continue
            pg.check('input[value=%s]'%mode); pg.select_option('#cit-side',c['side']); pg.select_option('#cit-unit',c['unit']); pg.fill('#cit-size',c['size'])
            sx,sy=mapping(c)
            if c['kind']=='geo':
                bb=c['bbox']; bw,bh=bb[2]-bb[0],bb[3]-bb[1]; artar=bw*sx/(bh*sy)
                if e['W']:
                    m=re.search(r'Artwork itself: about ([\d.]+) \u00d7 ([\d.]+) in',pg.text_content('#cit-artinfo'))
                    check(bool(m),c,'no art info')
                    if m:
                        for g,w in zip(map(float,m.groups()),(bw*sx,bh*sy)):
                            check(abs(g-w)<=0.011+0.003*max(bw*sx,bh*sy),c,'art size shown %s want %.4f'%(m.groups(),w))
            if c['kind']!='geo': artar=None
            ar=artar if mode=='art' else e['at96'][0]/e['at96'][1] if mode=='canvas' else None
            mixed=bool(e['W']) and bool(e['W'][1])!=bool(e['H'][1])
            if mixed:
                stats['mixed']=stats.get('mixed',0)+1
                if c['out']=='72':
                    s72=mapping(dict(c,exp=dict(e,at96=e['at72'])))
                    ar=bw*s72[0]/(bh*s72[1]) if mode=='art' else e['at72'][0]/e['at72'][1]
            if mode=='art' and c['kind']!='geo': ar=None
            out=c['out']; bid={'in':'#cit-dl','72':'#cit-dl72','96':'#cit-dl96'}[out]
            if pg.is_disabled(bid):
                msg=pg.text_content('#cit-sizeerr')
                other=c['inch']/ar if ar and c['side']=='w' else c['inch']*ar if ar else 1
                check('long and thin' in msg and (other<0.001 or other>1e5),c,'button disabled: '+msg); stats['refused']+=1; continue
            with pg.expect_download() as d: pg.click(bid)
            d=d.value; data=pathlib.Path(d.path()).read_bytes(); stats['downloads']+=1
            root=tree(data); k=1 if out=='in' else int(out)
            def val(s):
                m=re.match(r'^([\d.]+)(in)?$',s); assert m and (m[2]=='in')==(out=='in'),s
                return float(m[1])/k
            W,H=val(root.get('width')),val(root.get('height'))
            tgt=W if c['side']=='w' else H; oth=H if c['side']=='w' else W
            check(abs(tgt-c['inch'])<=0.001,c,'target %s got %s'%(c['inch'],tgt))
            if ar:
                wo=c['inch']/ar if c['side']=='w' else c['inch']*ar
                tol=0.001 if mode=='canvas' else 0.001+wo*(0.0015*max(bw*sx,bh*sy)/min(bw*sx,bh*sy)+0.0015)
                check(abs(oth-wo)<=tol,c,'other side %s got %s'%(wo,oth))
            shown=pg.text_content('#cit-out')
            m=re.search(r'New size: ([\d.e+-]+) in wide \u00d7 ([\d.e+-]+) in tall \(([\d.e+-]+) \u00d7 ([\d.e+-]+) cm\)',shown)
            check(bool(m),c,'no new size text '+shown)
            if mixed and out=='72':
                # "New size" is the inches/96 shape; the 72 button's own size is stated in the note
                n72=re.search(r'72 button makes ([\d.e+-]+) in wide \u00d7 ([\d.e+-]+) in tall',shown)
                check(bool(n72),c,'no 72 size stated '+shown)
                for g,w in zip(map(float,n72.groups()),(W,H)): check(abs(g-w)<=0.0101,c,'72 note %s vs file %s'%(g,w))
                m=None
            if m:
                for g,w in zip(map(float,m.groups()),(W,H,W*2.54,H*2.54)): check(abs(g-w)<=0.0101,c,'shown %s vs file %s'%(g,w))
            fn=d.suggested_filename
            check(fn.endswith('.svg') and not re.search(r'[\\/:*?<>|"]',fn) and ('-trimmed' in fn)==(mode=='art') and (('-%sper'%out) in fn)==(out!='in') and len(fn)>5,c,'filename '+fn)
            txt=data.decode('utf-8')
            check('evil.example' not in txt and '<!DOCTYPE' not in txt and not re.search(r'<(\w+:)?(script|foreignObject)\b|\son\w+=',txt,re.I),c,'danger left')
            orig=tree(c['data'])
            check(canon(orig,True)==canon(root,False),c,'content changed')
            vbout=root.get('viewBox'); check(vbout is not None,c,'no viewBox')
            parts=[float(x) for x in re.split(r'[\s,]+',vbout.strip())]
            if mode=='canvas':
                stats['canvas']+=1
                if e['vb']: check(vbout==orig.get('viewBox').replace('\n',' ') or vbout==orig.get('viewBox'),c,'viewBox changed %r %r'%(vbout,orig.get('viewBox')))
                else: check(parts[:2]==[0,0] and abs(parts[2]-e['at96'][0]*96)<1e-3 and abs(parts[3]-e['at96'][1]*96)<1e-3,c,'added viewBox %s'%parts)
            elif c['kind']=='geo':
                stats['art']+=1
                tolx=max(bw,bh)*0.0016
                got=(parts[0],parts[1],parts[0]+parts[2],parts[1]+parts[3])
                check(all(abs(g-w)<=tolx for g,w in zip(got,bb)),c,'bbox got %s want %s tol %s'%(got,bb,tolx))
            # pictures, drawn by a different renderer (librsvg)
            if i%3==0 and c['kind']=='geo' and mode=='art' and 0.04<W/H<25:
                pw_,ph_=(600,max(1,round(600*H/W))) if W>=H else (max(1,round(600*W/H)),600)
                probe=data.replace(re.search(rb'<(?:svg:)?svg[^>]*>',data)[0],re.sub(rb' width="[^"]*"',b' width="%d"'%pw_,re.sub(rb' height="[^"]*"',b' height="%d"'%ph_,re.search(rb'<(?:svg:)?svg[^>]*>',data)[0])))
                im=render(probe,pw_,ph_); box=im.getchannel('A').point(lambda a:255 if a>40 else 0).getbbox(); stats['artrender']+=1
                check(box and box[0]<=3 and box[1]<=3 and box[2]>=im.width-3 and box[3]>=im.height-3,c,'ink does not fill trimmed page %s of %s'%(box,im.size))
            if mode=='canvas' and set(c['bad'])<={'importsemi','script','onload','pi'} and 0.1<e['at96'][0]/e['at96'][1]<10:
                a96=e['at96'][0]/e['at96'][1]; pw_,ph_=(300,round(300/a96)) if a96>=1 else (round(300*a96),300)
                def sized(raw,enc):
                    s=raw.decode(enc)
                    m=re.search(r'<(?:svg:)?svg\s[^>]*>',s); tag=m[0]
                    new=re.sub(r'\s(width|height)="[^"]*"','',tag)
                    vbx='' if 'viewBox=' in new else ' viewBox="0 0 %r %r"'%(e['at96'][0]*96,e['at96'][1]*96)
                    new=new[:-1]+' width="%d" height="%d"%s>'%(pw_,ph_,vbx)
                    return re.sub(r'^\ufeff?<\?xml [^>]*\?>','',s.replace(tag,new).lstrip('\ufeff')).strip().encode('utf-8')
                A=render(sized(c['data'],c['enc']),pw_,ph_); B=render(sized(data,'utf-8'),pw_,ph_); stats['renders']+=1
                diff=ImageChops.difference(A,B); mx=max(x[1] for x in diff.getextrema())
                check(A.size==B.size and mx<=8,c,'picture differs, max %d'%mx)
            stats['entity']+=c['ent']; stats['dangerous']+=bool(c['bad']); stats['utf16']+='16' in c['enc']; stats['prefix']+=bool(c['p'])
        except Exception as ex:
            fails.append((i,'exception '+repr(ex)[:300]))
    b.close()
wrap.unlink()
print(stats); print('page errors',errs[:3]); print('outside requests',net[:5])
print('FAILS',len(fails),'in',len({f[0] for f in fails}),'cases')
import collections
for f in fails[:25]: print(f)
