"""Regression tests for the first rejection (rounding, sample+picture, SVG units, ratio wording, taper, Replace, Undo, focus)."""
import json, math, pathlib, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).resolve().parent
TMP=pathlib.Path('/home/claude/work/halfway-round'); TMP.mkdir(parents=True,exist_ok=True)
(TMP/'reg.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+(H.parent/'app.html').read_text()+'</body></html>')
URL=(TMP/'reg.html').as_uri(); IN=254000
Image.new('RGB',(900,300),'red').save(TMP/'reg.png')
fails=[]; n=0; errs=[]
def check(c,name):
    global n; n+=1
    if not c: fails.append(name); print('FAIL',name)
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--no-sandbox'])
    def new():
        c=b.new_context(viewport={'width':390,'height':844},accept_downloads=True); p=c.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.set_default_timeout(3000); p.goto(URL); return c,p
    T=lambda p,i:p.evaluate(f"(document.getElementById('{i}')||{{}}).textContent") or ''
    st=lambda p:json.loads(p.evaluate("localStorage.getItem('halfway-round.v1')") or 'null')
    A=lambda p,a:p.click(f'#hr [data-act={a}]')
    def guarded(name,fn):
        c,p=new()
        try: fn(p)
        except Exception as e: check(False,name+' '+str(e).split('\n')[0])
        c.close()
    def rounding(p):
        A(p,'mm')
        for i,v in [('measure','240'),('height','60'),('top','3'),('bottom','3'),('extra','0')]: p.fill('#'+i,v)
        check(T(p,'a-dec')=='240.0 mm x 54.0 mm','mm 240 '+T(p,'a-dec'))
        check('9 1/2 x 2 1/8 in' in T(p,'a-16'),'1/16 up '+T(p,'a-16'))
        A(p,'in'); p.fill('#measure','9.45'); check(T(p,'a-dec').startswith('9.5000 in') and '9 1/2 x' in T(p,'a-16'),'9.45 '+T(p,'a-16'))
        check('never shorter' in T(p,'answer'),'full promise')
        p.select_option('#style','gap'); p.fill('#extra','0.25'); check('9 3/16 x' in T(p,'a-16') and 'gap is never smaller' in T(p,'answer'),'gap down '+T(p,'answer'))
        p.select_option('#style','front'); p.fill('#extra','3.05'); check('To the 1/16 in: 3 x' in T(p,'a-16') and 'never wider' in T(p,'answer'),'front down '+T(p,'answer'))
        check('1.6 mm' in p.inner_text('#hr') and '(2 mm)' not in p.inner_text('#hr'),'1.6 mm')
    guarded('rounding',rounding)
    def pic(p):
        p.set_input_files('#file',str(TMP/'reg.png')); p.wait_for_timeout(300)
        check(p.is_hidden('#samplebar') and not st(p)['jars'][0].get('sample'),'picture unmarks sample')
        check('sample' not in p.inner_text('#sel').lower(),'no sample name')
        A(p,'noimg'); check('No picture' in T(p,'imginfo'),'removed'); A(p,'undo'); p.wait_for_timeout(300)
        check('900 x 300' in T(p,'imginfo'),'undo restores picture '+T(p,'imginfo'))
        p.reload(); p.wait_for_timeout(300); check('900 x 300' in T(p,'imginfo'),'restored picture persists')
    guarded('pic',pic)
    def picorder(p):
        p.fill('#height','3'); p.set_input_files('#file',str(TMP/'reg.png')); p.wait_for_timeout(300); A(p,'undo'); p.wait_for_timeout(200)
        check(p.input_value('#height')=='3' and 'No picture' in T(p,'imginfo') and p.is_hidden('#samplebar'),'undo takes back only the picture')
    guarded('picorder',picorder)
    def svg(p):
        def up(attrs,body='<rect width="100%" height="100%" fill="red"/>'):
            (TMP/'u.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" {attrs}>{body}</svg>'); p.set_input_files('#file',str(TMP/'u.svg')); p.wait_for_timeout(300); return T(p,'imginfo')
        px={'':1,'px':1,'mm':96/25.4,'cm':96/2.54,'in':96,'pt':96/72,'pc':16,'em':16}
        for u,k in px.items():
            t=up(f'width="200{u}" height="50{u}"'); check(f'{4:.2f} times as wide' in t,'unit '+u+' '+t[:90])
        t=up('width="2in" height="96px"'); check('2.00 times as wide' in t,'mixed '+t)
        # whole drawing must survive: blue mark at the far right of a mm-sized file
        up('width="200mm" height="50mm"','<rect width="756" height="189" fill="red"/><rect x="700" width="56" height="189" fill="blue"/>')
        got=p.evaluate("""()=>new Promise(r=>{const u=JSON.parse(localStorage.getItem('halfway-round.img.sample')).url,i=new Image();i.onload=()=>{const c=document.createElement('canvas');c.width=400;c.height=100;const g=c.getContext('2d');g.drawImage(i,0,0,400,100);r([...g.getImageData(390,50,1,1).data])};i.src=u})""")
        check(got[2]>200 and got[0]<50,f'not cropped {got}')
        for a in ['width="100%" height="50%"','width="200mm"','width="5vw" height="2vw"','width="0" height="5"','width="-4" height="5"']:
            t=up(a); check('size' in t.lower() and 'viewBox' in t,'refuse '+a+' '+t[:80])
        t=up('width="100%" height="100%" viewBox="0 0 30 10"'); check('3.00 times' in t,'percent with viewBox '+t)
    guarded('svg',svg)
    def ratio(p):
        p.set_input_files('#file',str(TMP/'reg.png')); p.wait_for_timeout(300); t=T(p,'imginfo')
        check('3.00 times as wide as it is tall' in t and '4.84 times' in t and '%' not in t,'ratio '+t)
    guarded('ratio',ratio)
    def taper(p):
        p.fill('#wtop','9.4375'); p.fill('#wbot','9.5'); check(p.locator('#a-dec').count()==1,'exactly 1/16 ok')
        p.fill('#wbot','9'); check(p.locator('#a-dec').count()==0 and 'does not fit' in T(p,'answer') and p.is_disabled('#printbtn'),'taper blocks '+T(p,'answer'))
        p.fill('#wbot',''); check(p.locator('#a-dec').count()==1,'cleared ok')
        p.fill('#wbot','abc'); check(p.locator('#a-dec').count()==0 and 'number' in T(p,'h-wbot'),'bad optional')
        p.fill('#wbot',''); p.fill('#wtop',''); p.select_option('#mode','d'); p.fill('#measure','3'); p.fill('#wtop','3'); p.fill('#wbot','2.97'); check(p.locator('#a-dec').count()==0,'diameter taper')
    guarded('taper',taper)
    def imp(p):
        with p.expect_download() as d: A(p,'export')
        d.value.save_as(str(TMP/'reg.json')); p.fill('#height','7')
        p.set_input_files('#imp',str(TMP/'reg.json')); p.wait_for_selector('#impbox:not([hidden])'); A(p,'impyes')
        check(p.input_value('#height')=='7' and 'again' in T(p,'imptext'),'instant press answers')
        p.wait_for_timeout(450); A(p,'impyes'); check(p.input_value('#height')=='2.5','accepted at 450ms')
    guarded('imp',imp)
    def undo(p):
        for i in range(6): p.fill('#height',str(3+i)); p.evaluate('document.activeElement.blur()')
        for i in range(6): A(p,'undo'); p.wait_for_timeout(300)
        check(p.input_value('#height')=='2.5','undo every press')
    guarded('undo',undo)
    def focus(p):
        p.focus('#hr [data-act=export]'); p.keyboard.press('Tab')
        check(p.evaluate("document.activeElement.id")=='imp' and p.evaluate("getComputedStyle(document.querySelector('#hr .file')).outlineStyle")=='solid','focus ring')
    guarded('focus',focus)
    b.close()
check(not errs,'errors '+str(errs[:2]))
print('regression checks',n,'fail',len(fails))
sys.exit(1 if fails else 0)
