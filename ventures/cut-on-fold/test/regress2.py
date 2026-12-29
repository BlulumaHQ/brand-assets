"""Review round 2 regressions: edit links in any printed text; no tick / open on an address not yet seen; glued text."""
import json,subprocess,pathlib,sys
from playwright.sync_api import sync_playwright
HERE=pathlib.Path(__file__).resolve().parent; APP='http://cut-on-fold.test/'
PAGE='<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body>'+(HERE.parent/'app.html').read_text()
P='https://www.canva.com/design/DAGabcDEF01/Zx9_abcdEFGH-ijklMNOP1'; E=P+'/edit'; V=P+'/view'
T=V+'?utm_source=publishsharelink&mode=preview'
FAIL=[];N=[0]
def ok(n,c,i=''):
    N[0]+=1
    if not c: FAIL.append(n); print('FAIL',n,str(i)[:200])
BAD=['If the button fails, copy this: '+E,'copy '+E+' then save','canva.com/design/DAGabcDEF01/Zx9_abcdEFGH-ijklMNOP1/edit',P+'/\nedit',P+'/ed\nit now',P+'/ed it',
 'www.canva.\ncom/design/DAGabcDEF01/edit',P.replace('/','%2F').replace(':','%3A')+'%2Fedit',P+'%u002Fedit',P+'&#47;edit',P+'&sol;edit','網址：'+E+'謝謝',E.replace('/edit','／ｅｄｉｔ'),'see (https://m.canva.com/design/x/y/edit)']
FINE=['Choose File / Edit on canva.com','1. Open '+T+'\n2. Edit your copy','Open '+V+' and then edit','Open '+V+' then use File/Edit','Go to canva.com/design and edit your copy','Edit your copy, then download it.']
base=lambda **k:dict(dict(app='cut-on-fold',v=1,rev=1,shop='My Shop',product='My Set',steps='Step.',contact='',size='letter',links=[dict(id='x1',name='A',url=T,note='',pro='',tick=None,sample=False)]),**k)
# engine
states=[]
for t in BAD+FINE:
    for f in ['shop','product','steps','contact','name','note']:
        s=base()
        if f in s: s[f]=t
        else: s['links'][0][f]=t
        states.append(s)
urls=[V+'謝謝',V+'謝謝！',T+'&nbsp;',V+'&nbsp;',V+'?utm_source=sharebutton謝謝',T+'&謝謝','canva.link/abc謝謝',P+'/ed it',P+'%u002Fedit',P+'/謝謝view',V+'?x=謝謝','bit.ly/a謝b']
out=json.loads(subprocess.run(['node',str(HERE/'harness.js')],input=json.dumps({'urls':urls,'pastes':['Invite '+P+'/ed it'],'states':states}),capture_output=True,text=True,check=True).stdout)
for i,s in enumerate(out['states']):
    t=(BAD+FINE)[i//6]; bad=i//6<len(BAD)
    ok(f'text {i%6} {t!r}',(not s['canMake'] and 'textedit' in s['why']) if bad else s['canMake'],s['why'])
want=[(V,'view'),(V,'view'),(T,'template'),(V,'view'),(V+'?utm_source=sharebutton','view'),(T,'template'),('https://canva.link/abc','short'),(None,'edit'),(None,'edit'),(None,'broken'),(None,'broken'),(None,'broken')]
for raw,(u,v,_),(wu,wv) in zip(urls,out['urls'],want): ok('url '+raw[-25:],v==wv and (wu is None or u==wu),(u,v))
ok('paste /ed it',[x['verdict'] for x in out['states'][:0]]==[] and len(out['pastes'][0])==1 and out['pastes'][0][0]['url'].endswith('/ed it'),out['pastes'])
# browser
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); errors=[]
    def new(st):
        c=b.new_context(viewport={'width':390,'height':844}); c.route('**/*',lambda r:r.fulfill(body=PAGE,content_type='text/html; charset=utf-8'))
        pg=c.new_page(); pg.on('pageerror',lambda e:errors.append(str(e))); pg.goto(APP)
        pg.evaluate('s=>localStorage.setItem("cut-on-fold-v1",s)',json.dumps(st)); pg.reload(); return pg
    saved=lambda pg:json.loads(pg.evaluate('localStorage.getItem("cut-on-fold-v1")'))['links'][0]
    st=lambda pg:pg.inner_text('#status')
    pg=new(base())
    for sel,label in [('#shop','Shop name'),('#product','Product name'),('#steps','Steps'),('#contact','Contact'),('#name-x1','name'),('#note-x1','note')]:
        old=pg.input_value(sel); pg.fill(sel,'x '+E)
        ok('ui blocks '+sel,pg.is_disabled('#pdfbtn') and label.lower() in st(pg).lower(),st(pg)); pg.fill(sel,old); ok('ui frees '+sel,not pg.is_disabled('#pdfbtn'),st(pg))
    V2=V.replace('DAGabcDEF01','DAGzzzDEF02')
    for start_ticked in (False,True):
        s=base(); s['links'][0].update(url=V,tick={'sig':V+'|view|0','date':'2026-12-29'} if start_ticked else None)
        pg=new(s); pg.fill('#url-x1',V2); pg.click('button[data-a=tick]'); pg.wait_for_timeout(300); l=saved(pg)
        ok('tick not on unseen url',l['url']==V2 and (not l['tick'] or l['tick']['sig']!=V2+'|view|0'),l)
        ok('asks to open first','open' in pg.inner_text('#urlerr-x1').lower() and pg.is_disabled('#pdfbtn'),pg.inner_text('#urlerr-x1'))
        pg.wait_for_timeout(1300); pg.click('button[data-a=tick]'); pg.wait_for_timeout(200); ok('second look can tick',saved(pg)['tick']['sig']==V2+'|view|0',saved(pg))
    s=base(); s['links'][0]['url']=V; pg=new(s); pg.fill('#url-x1',V2)
    with pg.context.expect_page() as np: pg.click('text=Open link')
    np.value.wait_for_load_state(); ok('open link opens what is on screen',np.value.url==V2,np.value.url)
    # another tab's re-render must not leave an unsaved address on screen
    s=base(); s['links'][0]['url']=V; pg=new(s); o=pg.context.new_page(); o.goto(APP)
    pg.click('#url-x1'); pg.fill('#url-x1',V2); o.fill('#contact','hi'); pg.wait_for_timeout(300); pg.click('#shop'); pg.wait_for_timeout(300)
    ok('address kept after other-tab redraw',saved(pg)['url']==V2 and pg.input_value('#url-x1')==V2,saved(pg))
    pg=new(base(links=[])); pg.fill('#paste','Invite '+P+'/ed\nit'); pg.click('button[data-a=add]')
    ok('split paste refused or blocked',pg.is_disabled('#pdfbtn') and 'edit link' in (pg.inner_text('#pasteerr')+st(pg)).lower(),pg.inner_text('#pasteerr'))
    s=base(); s['links'][0]['url']=V; pg=new(s); pg.fill('#url-x1',V+'?'+'a'*2100); pg.click('button[data-a=tick]'); pg.wait_for_timeout(300)
    ok('no tick while a too-long address is on screen',saved(pg)['tick'] is None,saved(pg)['tick'])
    s=base(); pg=new(s); pg.fill('#url-x1',V+'?'+'a'*2100); pg.fill('#shop','Z'); pg.wait_for_timeout(200)
    ok('typing elsewhere does not re-enable PDF',pg.is_disabled('#pdfbtn'))
    ok('no errors',not errors,errors); b.close()
print(f'{N[0]-len(FAIL)} passed, {len(FAIL)} failed'); sys.exit(1 if FAIL else 0)
