"""Regression cases from review: python3 test/regress.py"""
import pathlib, io, re, datetime
from PIL import Image
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent
wrap=HERE/'_reg.html'; wrap.write_text('<!doctype html><meta charset="utf-8"><body>'+(HERE.parent/'app.html').read_text())
n=0; bad=[]
def ok(c,m):
    global n; n+=1
    if not c: bad.append(m); print('FAIL',m)
def opn(pg,text,name):
    pg.set_input_files('#cit-file',files=[{'name':name,'mimeType':'image/svg+xml','buffer':text.encode()}])
    pg.wait_for_function("n=>document.getElementById('cit-err').textContent||document.getElementById('cit-status').textContent==='Opened '+n",arg=name,timeout=30000)
def dl(pg,b='#cit-dl'):
    pg.wait_for_timeout(150)
    pg.on('console',lambda m:None)
    if pg.is_disabled(b): print('DISABLED',pg.text_content('#cit-sizeerr'))
    try:
        with pg.expect_download(timeout=5000) as d: pg.click(b)
    except Exception:
        print('NO DOWNLOAD',b,pg.text_content('#cit-sizeerr'),pg.text_content('#cit-done'),pg.text_content('#cit-now')[:300]); raise
    return pathlib.Path(d.value.path()).read_text()
def look(pg,svg):
    """natural size and centre pixel as a browser <img> draws it"""
    return pg.evaluate("""s=>new Promise((res,rej)=>{const i=new Image();i.onload=()=>{const c=document.createElement('canvas');c.width=c.height=50;const g=c.getContext('2d');g.drawImage(i,0,0,50,50);res([i.naturalWidth,i.naturalHeight,Array.from(g.getImageData(25,25,1,1).data)])};i.onerror=()=>rej('img');i.src=URL.createObjectURL(new Blob([s],{type:'image/svg+xml'}))})""",svg)
def doc(style,extra='',attrs='width="96" height="96"',body=None):
    return '<svg xmlns="http://www.w3.org/2000/svg" %s viewBox="0 0 96 96">%s%s</svg>'%(attrs,'<style>%s</style>'%style if style else '',body or '<rect class="st0" width="96" height="96"/>'+extra)
RED='.st0{fill:#ff0000}'
IMPORTS=["@import url('https://fonts.googleapis.com/css?family=Lato:wght@400;700');","@import url(https://evil.example/a;b;c);",'@import "https://evil.example/x;y";',
 "@import url('https://evil.example/a;b') layer(base) supports(display:grid) screen and (min-width:1px);","@import 'a;1';\n@import url(\"b;2\");@import url(c);","/* @import url('x;y'); */","<![CDATA[@import url('https://evil.example/a;b');]]>",
 "@IMPORT URL('https://evil.example/a;b');","@\\69mport u\\72l('https://evil.example/a;b');",'@import "https://evil.example/q\\";}{;z";',"@import url(https://evil.example/a\\);b);"]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(accept_downloads=True); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(wrap.as_uri())
    for i,imp in enumerate(IMPORTS):
        for css in (imp+RED, RED.replace('.st0','.zz{}\n')+imp if False else imp+'\n'+RED):
            src=doc(css); opn(pg,src,'i%d.svg'%i); out=dl(pg)
            a,c=look(pg,src),look(pg,out)
            ok(c[2]==a[2]==[255,0,0,255],'import %d colour %s %s'%(i,a[2],c[2]))
            live=re.sub(r'/\*.*?\*/','',out,flags=re.S)
            ok('@import' not in live.lower() and '\\69mport' not in live and 'evil.example' not in live and 'googleapis' not in live,'import %d left: %s'%(i,out[-200:]))
    # embedded svg picture
    s=doc('',body='<rect width="96" height="96" fill="#00f"/><image width="9" height="9" href="data:image/svg+xml;base64,PHN2Zy8+"/>'); opn(pg,s,'e.svg')
    ok('embedded SVG picture removed' in pg.text_content('#cit-removed') and 'outside the file' not in pg.text_content('#cit-removed'),'svg picture label')
    ok('SVG picture embedded' in pg.text_content('#cit-checks') and 'data:image/svg' not in dl(pg),'svg picture listed')
    # thin and faint shapes outside the trimmed box
    core='<rect x="30" y="30" width="20" height="20"/>'
    for nm,x in [('thin','<line x1="5" y1="90" x2="90" y2="90" stroke="#000" stroke-width="0.0096"/>'),('faint','<rect x="70" y="70" width="20" height="20" opacity="0.04"/>')]:
        opn(pg,doc('',body=core+x),nm+'.svg'); pg.check('input[value=art]')
        m=re.search(r'New size: ([\d.]+) in wide',pg.text_content('#cit-out')); out=dl(pg); vb=[float(v) for v in re.search(r'viewBox="([^"]*)"',out)[1].split()]
        cut=vb[0]+vb[2]<89 or vb[1]+vb[3]<89
        ok(not cut or '1 shape reaches past' in pg.text_content('#cit-out'),nm+' silently cut %s %s'%(vb,pg.text_content('#cit-out')))
        print(nm,'box',vb,'warned','reaches past' in pg.text_content('#cit-out'))
    opn(pg,doc('',body='<line x1="5" y1="90" x2="90" y2="90" stroke="#000" stroke-width="0.0001"/>'),'only.svg')
    t=pg.text_content('#cit-artinfo'); ok(pg.is_disabled('input[value=art]') and 'too thin or faint' in t or '1 shape' in t,'only hairline '+t)
    opn(pg,doc('',body=core+'<circle cx="60" cy="60" r="10" transform="rotate(45 60 60)"/>'),'rot.svg'); ok('past the trimmed' not in pg.text_content('#cit-artinfo'),'no false warning')
    # non-scaling stroke
    for x in ['<path d="M9 9H80" stroke="#000" vector-effect="non-scaling-stroke"/>','<path d="M9 9H80" stroke="#000" style="vector-effect: non-scaling-stroke"/>']:
        opn(pg,doc('',x),'ns.svg'); ok(pg.is_disabled('input[value=art]') and 'non-scaling-stroke' in pg.text_content('#cit-artinfo'),'non scaling')
    opn(pg,doc('path{vector-effect:non-scaling-stroke}',body='<path d="M9 9H80" stroke="#000"/>'),'ns2.svg'); ok(pg.is_disabled('input[value=art]'),'non scaling css')
    # stylesheet sizes on the root
    for i,css in enumerate(['svg{width:500px;height:20px}','svg{width:500px!important;height:20px!important}','#r{width:9in}',':root{max-width:10px;min-height:900px}','*{width:50%}']):
        s=doc(css+RED,attrs='id="r" width="96" height="96"'); opn(pg,s,'s%d.svg'%i)
        for mode in ('canvas','art'):
            if i==4 and mode=='art': ok(pg.is_disabled('input[value=art]'),'css percent disables trim'); continue
            pg.check('input[value=%s]'%mode); pg.fill('#cit-size','3'); out=dl(pg); v=look(pg,out)
            ok(v[:2]==[288,288] and v[2]==look(pg,s)[2],'css size %d %s %s'%(i,mode,v))
            if pg.is_disabled('#cit-dl72'): print('DISABLED',i,mode,pg.text_content('#cit-sizeerr'),pg.text_content('#cit-artinfo'))
            v=look(pg,dl(pg,'#cit-dl72')); ok(v[0]==216,'css size 72 %s'%v[:2])
        ok('style block' in pg.text_content('#cit-now'),'css size said')
    # mixed units
    s=doc('',attrs='width="2in" height="144" preserveAspectRatio="none"'); opn(pg,s,'m.svg'); t=pg.text_content('#cit-now')
    ok('At 96 per inch: 2 in wide × 1.5 in tall' in t and 'At 72 per inch: 2 in wide × 2 in tall' in t,'mixed now '+t)
    for mode in ('canvas','art'):
        pg.check('input[value=%s]'%mode); pg.fill('#cit-size','4'); o=pg.text_content('#cit-out')
        ok('4 in wide × 3 in tall' in o and '72 button makes 4 in wide × 4 in tall' in o,'mixed out '+o)
        g=lambda x:[re.search(r' %s="([\d.]+)'%k,x)[1] for k in ('width','height')]
        ok(g(dl(pg))==['4','3'] and g(dl(pg,'#cit-dl96'))==['384','288'] and g(dl(pg,'#cit-dl72'))==['288','288'],'mixed files')
    # clock outside 2000-2100
    for y in (1999,2101):
        c=b.new_context(); q=c.new_page(); q.clock.install(time=datetime.datetime(y,6,1)); q.goto(wrap.as_uri()); opn(q,doc(''),'c.svg')
        ok('year %d'%y in q.text_content('#cit-msg'),'clock said'); q.reload(); ok('could not be read' not in q.text_content('#cit-store'),'clock %d readable'%y); c.close()
    ok(pg.evaluate("document.querySelectorAll('iframe').length")==0 and not errs,'clean %s'%errs[:3])
    b.close()
wrap.unlink(); print('checks',n,'failed',len(bad))
