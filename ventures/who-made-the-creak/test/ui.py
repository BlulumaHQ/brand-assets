import json, sys, pathlib, datetime
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
BODY = '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + (ROOT/'app.html').read_text()
URL='http://creak.test/'; KEY='who-made-the-creak:v1'
fails=[]; n=0
def check(c, what):
    global n; n+=1
    if not c: fails.append(what); print('FAIL', str(what)[:500])
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    def new(width=390, clock=None, init=None):
        ctx = br.new_context(viewport={'width':width,'height':844}, accept_downloads=True)
        ctx.route('**/*', lambda r: r.fulfill(status=200, content_type='text/html', body=BODY) if r.request.url==URL else r.abort())
        if init: ctx.add_init_script(init)
        pg = ctx.new_page(); pg.errs=[]; pg.on('pageerror', lambda e: pg.errs.append(str(e)))
        pg.answer=True
        pg.on('dialog', lambda d: d.accept() if pg.answer else d.dismiss())
        if clock: pg.clock.install(time=clock)
        pg.goto(URL); return ctx, pg
    wait=lambda pg: pg.wait_for_timeout(650)
    st=lambda pg: json.loads(pg.evaluate('k=>localStorage.getItem(k)', KEY) or 'null')
    txt=lambda pg,i: pg.inner_text('#'+i)
    lis=lambda pg: pg.locator('#list li').count()
    def dbl(pg, sel):  # two real clicks, no wait
        pg.evaluate('s=>{const b=document.querySelector(s);b.click();const c=document.querySelector(s);if(c)c.click();}', sel)
    ctx,pg=new()
    # examples
    check(lis(pg)==5 and pg.is_visible('#exBar'), 'five examples')
    check(st(pg) is None, 'nothing saved before action')
    today=datetime.date.today()
    check('Downloaded: %s'%(today-datetime.timedelta(9)) in txt(pg,'list'), 'example date follows today')
    pg.reload(); check(lis(pg)==5, 'examples after reload')
    for a in pg.query_selector_all('#list a'): check(a.get_attribute('rel')=='noopener noreferrer' and a.get_attribute('href').startswith('https://example.com/'), 'rel')
    # add own sound -> adopt
    pg.fill('#fTitle','<img src=x onerror=window.__x=1> "a" & b'); pg.fill('#fAuthor','Me & <b>'); pg.fill('#fUrl','https://example.com/mine'); pg.select_option('#fLic','bync4')
    pg.press('#fTitle','Enter'); pg.press('#fTitle','Enter')
    s=st(pg); p=s['projects'][0]
    check(len(p['sounds'])==6 and p['name']=='My game' and p['sold']=='unsure' and not p['ex'], ('adopt', p['name'], len(p['sounds'])))
    check(txt(pg,'counts').startswith('1 sound: 0 ready, 0 missing info, 1 to check'), txt(pg,'counts'))
    check('EXAMPLE' not in pg.input_value('#oTxt') and 'example_' not in pg.input_value('#oTxt'), 'examples not mixed')
    check(pg.evaluate('window.__x')is None and pg.locator('#list img').count()==0, 'xss')
    check('Examples are no longer counted' in txt(pg,'msg'), 'adopt message')
    wait(pg); dbl(pg,'#undo'); s=st(pg)['projects'][0]
    check(len(s['sounds'])==5 and s['name']=='Example: Cellar Door' and s['sold']=='yes' and pg.input_value('#pName')=='Example: Cellar Door', ('undo adopt',s['name']))
    check(txt(pg,'msg').startswith('Undone: Added'), txt(pg,'msg'))
    # delete double click removes one
    wait(pg); pg.evaluate("()=>{const l=()=>document.querySelector('#list [data-del]');l().click();l().click();}"); check(lis(pg)==4, ('dbl delete', lis(pg)))
    wait(pg); pg.click('#list [data-del]'); check(lis(pg)==3,'second delete')
    wait(pg); pg.click('#undo'); wait(pg); pg.click('#undo'); check(lis(pg)==5,'multi undo')
    # clear examples keeps edited one
    wait(pg); pg.click('#list li:nth-child(4) [data-edit]'); pg.fill('#fAuthor','Real Person'); dbl(pg,'#sSave')
    p=st(pg)['projects'][0]; check(len(p['sounds'])==5 and sum(not x['ex'] for x in p['sounds'])==1 and p['sold']=='unsure', 'edit example')
    wait(pg); dbl(pg,'#clearEx'); p=st(pg)['projects'][0]
    check(len(p['sounds'])==1 and p['sounds'][0]['author']=='Real Person' and pg.is_hidden('#exBar'), ('clear',p))
    wait(pg); pg.click('#undo'); check(lis(pg)==5,'undo clear')
    ctx.close()
    ctx,pg=new(); dbl(pg,'#clearEx'); s=st(pg); check(len(s['projects'])==1 and s['projects'][0]['sounds']==[] and s['projects'][0]['name']=='My game','clear pristine')
    pg.reload(); check(lis(pg)==0 and pg.is_hidden('#exBar'),'stays cleared')
    check(pg.input_value('#oTxt')=='' , 'empty out')
    pg.click('[data-copy=oTxt]'); check('nothing to copy' in txt(pg,'copyMsg'),'empty copy')
    # input errors
    def tryadd(fields, expect):
        pg.click('#sCancel'); 
        for k,v in fields.items(): pg.select_option('#'+k,v) if k=='fLic' else pg.fill('#'+k,v)
        wait(pg); before=lis(pg); pg.click('#sSave'); check(lis(pg)==before and expect in txt(pg,'sErr'), (expect, txt(pg,'sErr'), list(fields)))
    tryadd({'fTitle':'   '},'at least')
    tryadd({'fTitle':'x'*201},'over 200')
    tryadd({'fTitle':'x','fAuthor':'a'*101},'over 100')
    tryadd({'fTitle':'x','fUrl':'javascript:alert(1)'},'http')
    tryadd({'fTitle':'x','fDate':str(today+datetime.timedelta(1))},'after today')
    tryadd({'fTitle':'x','fDate':'1999-01-01'},'2000')
    pg.fill('#fTitle','y'); check(txt(pg,'sErr')=='', 'error clears on edit')
    pg.click('#sCancel'); pg.fill('#fTitle','ok'); pg.fill('#fDate',str(today)); wait(pg); pg.click('#sSave'); check(lis(pg)==1,'today ok')
    # other license box
    pg.select_option('#fLic','other'); check(pg.is_visible('#fLicName'),'other box'); pg.fill('#fTitle','paid'); wait(pg); pg.click('#sSave')
    check('Missing: license name, needs credit (Yes or No)' in txt(pg,'list'),'lic name and credit missing')
    # projects
    wait(pg); pg.fill('#pName','  '); pg.click('#pSave'); check('name' in txt(pg,'pErr'),'empty name')
    pg.fill('#pName','Game A'); wait(pg); pg.select_option('#pSold','no'); check(st(pg)['projects'][0]['sold']=='no' and pg.input_value('#pName')=='Game A','sold applies at once, name draft kept')
    wait(pg); pg.fill('#fTitle','z'); pg.click('#sSave'); check(pg.input_value('#pName')=='Game A','name draft kept after add'); wait(pg); pg.click('#undo'); pg.fill('#pName','Game A'); wait(pg); dbl(pg,'#pSave'); check(st(pg)['projects'][0]['name']=='Game A','saved')
    for i in range(7):
        wait(pg)
        if pg.is_enabled('#pNew'): dbl(pg,'#pNew')
    check(len(st(pg)['projects'])==5 and pg.is_disabled('#pNew'), ('five projects', len(st(pg)['projects'])))
    pg.fill('#fTitle','draft'); pg.fill('#csv','a,b'); first=str(st(pg)['projects'][0]['id']); pg.select_option('#projSel',first)
    check(pg.input_value('#fTitle')=='' and pg.input_value('#csv')=='' and lis(pg)==2, 'other project has no drafts')
    wait(pg); pg.answer=False; pg.click('#pDel'); check(len(st(pg)['projects'])==5,'cancel delete')
    wait(pg); pg.answer=True; pg.click('#list [data-edit]'); dbl(pg,'#pDel'); check(len(st(pg)['projects'])==4 and pg.input_value('#fTitle')=='' and pg.inner_text('#formTitle')=='Add a sound' and 'its 2 sounds' in txt(pg,'msg'), ('delete project', len(st(pg)['projects']), txt(pg,'msg')))
    wait(pg); pg.click('#undo'); check(len(st(pg)['projects'])==5,'undo delete project')
    # thank toggle
    wait(pg); pg.select_option('#projSel',first); wait(pg); pg.click('#thank'); pg.evaluate('thank.click()'); check(pg.is_checked('#thank')==st(pg)['projects'][0]['thankCC0']==False,'thank lock')
    # paste
    csv='title,author,url,license,changes,file\n"Bang, loud",Ann,https://www.example.com/s/1/,Attribution 4.0,,bang.wav\nThud,Bo,http://example.com/s/1#x,Attribution,,BANG.wav\nbad,"open'
    pg.fill('#csv',csv); pg.click('#preview'); t=txt(pg,'pre'); check('2 sounds ready' in t and 'Line 4' in t and 'no version' in t, t)
    pg.fill('#csv',csv+' '); check(pg.is_hidden('#import'),'edit hides import'); pg.click('#preview'); wait(pg); b=lis(pg); dbl(pg,'#import'); check(lis(pg)==b+2, ('paste import', lis(pg)-b))
    d=txt(pg,'dups'); check('Same source link: Bang, loud, Thud' in d and 'Same file name: Bang, loud, Thud' in d, d)
    # export / import
    wait(pg)
    with pg.expect_download() as dl: pg.click('#exp')
    f='/tmp/claude-0/-home-claude/c84048ac-a361-53aa-ade7-a361e2efea7f/scratchpad/wmc-backup.json'; dl.value.save_as(f); exported=json.load(open(f))
    check(exported==st(pg),'export equals state')
    for name,sel in (('CREDITS.txt','oTxt'),('CREDITS.md','oMd'),('credits-ingame.txt','oShort')):
        with pg.expect_download() as x: pg.click('[data-dl=%s]'%sel)
        check(x.value.suggested_filename==name and pathlib.Path(x.value.path()).read_text()==pg.input_value('#'+sel),('dl',name))
    pg.click('#list [data-del]'); wait(pg)
    pg.set_input_files('#impFile',f); pg.wait_for_timeout(300); check(st(pg)==exported,'import roundtrip')
    wait(pg); pg.click('#undo'); check(st(pg)!=exported,'undo import')
    for bad in ['{', '[]', json.dumps({**exported,'v':2}), json.dumps({**exported,'current':999}), json.dumps(exported).replace('"lic": "by4"','"lic": "zz"').replace('"lic":"by4"','"lic":"zz"'), json.dumps(exported).replace('https://www.example.com/s/1/','javascript:alert(1)')]:
        before=st(pg); pathlib.Path(f).write_text(bad); wait(pg); pg.set_input_files('#impFile',[]); pg.set_input_files('#impFile',f); pg.wait_for_timeout(200)
        check(st(pg)==before and txt(pg,'impErr').startswith('Not imported'), ('bad import', bad[:60], txt(pg,'impErr')))
    # copy, fallback
    pg.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject()}})"); pg.click('[data-copy=oTxt]'); pg.wait_for_timeout(100)
    check('Ctrl+C' in txt(pg,'copyMsg') and pg.evaluate('oTxt.selectionEnd-oTxt.selectionStart==oTxt.value.length'),'fallback')
    # two tabs
    pg2=ctx.new_page(); pg2.errs=[]; pg2.on('pageerror', lambda e: pg2.errs.append(str(e))); pg2.goto(URL); pg.fill('#fTitle','tab1 draft'); pg2.fill('#fTitle','from tab two'); pg2.click('#sSave'); pg.wait_for_timeout(300)
    check('from tab two' in txt(pg,'list') and pg.is_disabled('#undo') and 'another tab' in txt(pg,'msg') and pg.input_value('#fTitle')=='tab1 draft', 'storage event keeps draft')
    # stale tab without event
    s=st(pg); s['projects'][0]['name']='Changed Elsewhere'; pg.evaluate('([k,v])=>localStorage.setItem(k,v)',[KEY,json.dumps(s)])
    wait(pg); pg.click('#list [data-del]'); check(st(pg)==s and 'another tab' in txt(pg,'msg'),'stale write refused')
    check(pg.evaluate('document.documentElement.scrollWidth')<=390,'390')
    pg.set_viewport_size({'width':360,'height':800}); check(pg.evaluate('document.documentElement.scrollWidth')<=360,'360')
    small=pg.evaluate("[...document.querySelectorAll('.wmc button,.wmc select,.wmc input:not([type=checkbox]):not([type=file]):not(.trap),.wmc label.chk')].filter(e=>{const r=e.getBoundingClientRect();return r.height&&r.height<44}).map(e=>e.id||e.textContent)")
    check(not small, ('small', small)); check(not pg.errs+pg2.errs, pg.errs+pg2.errs)
    # feedback form not intercepted
    check(pg.evaluate("(()=>{const f=document.querySelector('form[data-signup]');const e=new Event('submit',{cancelable:true});f.dispatchEvent(e);return !e.defaultPrevented&&f.querySelector('[name=website]').tabIndex===-1&&f.consent.required&&f.email.required})()"),'form')
    ctx.close()
    # corrupted storage
    ctx,pg=new(); pg.evaluate('k=>localStorage.setItem(k,"{oops")',KEY); pg.reload()
    check(pg.is_visible('#bad') and pg.is_hidden('#app'),'bad shown')
    with pg.expect_download() as x: pg.click('#badDl')
    check(pathlib.Path(x.value.path()).read_text()=='{oops','raw download')
    pg.answer=False; wait(pg); pg.click('#badNew'); check(pg.evaluate('k=>localStorage.getItem(k)',KEY)=='{oops','not overwritten')
    pg.answer=True; wait(pg); pg.click('#badNew'); check(lis(pg)==5 and st(pg)['v']==1,'start over'); ctx.close()
    # blocked storage
    ctx,pg=new(init="Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})")
    check(pg.is_visible('#storeWarn') and lis(pg)==5,'blocked'); pg.fill('#fTitle','x'); pg.click('#sSave'); check(lis(pg)==6 and pg.is_visible('#storeWarn') and not pg.errs,'works without storage'); ctx.close()
    ctx,pg=new(init="Storage.prototype.setItem=function(){throw new Error('full')}")
    pg.fill('#fTitle','x'); pg.click('#sSave'); check(pg.is_visible('#storeWarn') and lis(pg)==6,'quota'); ctx.close()
    # midnight
    ctx,pg=new(clock=datetime.datetime(2026,12,31,23,59,0))
    check(pg.get_attribute('#fDate','max')=='2026-12-31','max'); check('Downloaded: 2026-12-22' in txt(pg,'list'),'ex date')
    pg.fill('#fTitle','kept draft'); pg.clock.fast_forward(120000)
    check(pg.get_attribute('#fDate','max')=='2027-01-01' and 'Downloaded: 2026-12-23' in txt(pg,'list') and pg.input_value('#fTitle')=='kept draft', 'rollover')
    pg.fill('#fDate','2027-01-01'); pg.click('#sSave'); check(lis(pg)==6,'new day date accepted'); ctx.close()
    # 300 limit, with examples making room
    ctx,pg=new()
    pg.fill('#csv','\n'.join('s%d,a,,CC0'%i for i in range(302))); pg.click('#preview'); t=txt(pg,'pre'); check('300 sounds ready to add, 2 lines will stay in the box' in t, t[:200])
    pg.click('#import'); check(lis(pg)==300 and txt(pg,'counts').startswith('300 sounds'), ('300',lis(pg)))
    pg.fill('#fTitle','one more'); wait(pg); pg.click('#sSave'); check('up to 300' in txt(pg,'sErr'),'limit msg')
    with pg.expect_download() as x: pg.click('#exp')
    wait(pg); pg.set_input_files('#impFile', x.value.path()); pg.wait_for_timeout(500); check(txt(pg,'impErr')=='' and lis(pg)==300,'big roundtrip'); ctx.close()
    # regressions from review
    ctx,pg=new(); box=lambda: pg.input_value('#csv')
    bad='Bad,b,ftp://x,CC0'; good='Good,a,https://example.com/g,CC BY 9.9'
    pg.fill('#csv','title,author,url,license\n'+good+'\n'+bad+'\nPack,,,other: Studio NC pack\n"open,x\ny,z\nw'); pg.click('#preview'); wait(pg); pg.click('#import')
    left='title,author,url,license\n'+bad+'\n"open,x\ny,z\nw'
    check(box()==left, ('left over', box())); t=txt(pg,'pre'); check('4 lines not added' in t and 'Lines 3 to 5 (3 lines)' in t, t)
    l=txt(pg,'list'); check('You pasted: \u201cCC BY 9.9\u201d' in l and 'needs credit (Yes or No)' in l and 'name you typed mentions non-commercial, and you have not decided' in l, l)
    check(st(pg)['projects'][0]['sounds'][-2]['pasted']=='CC BY 9.9','pasted saved')
    wait(pg); pg.click('#undo'); check(box()=='title,author,url,license\n'+good+'\n'+bad+'\nPack,,,other: Studio NC pack\n"open,x\ny,z\nw', ('undo restores box', box()))
    pg.click('#preview'); wait(pg); pg.click('#import'); pg.fill('#csv','edited'); wait(pg); pg.click('#undo'); check(box().startswith('edited\n') and good in box() and 'Studio NC pack' in box(), ('undo appends', box()))
    # NC typed name, sold yes, unlisted all named
    pg.select_option('#pSold','yes'); pg.fill('#fTitle','Pack'); pg.select_option('#fLic','other'); pg.fill('#fLicName','Studio NC pack'); wait(pg); pg.click('#sSave')
    check('name you typed mentions non-commercial' in txt(pg,'list') and '1 missing info, 1 to check' in txt(pg,'counts'), txt(pg,'counts'))
    wait(pg); pg.click('#list li:last-child [data-edit]'); pg.select_option('#fCredit','no'); wait(pg); pg.click('#sSave'); check('you answered no credit needed: Pack' in txt(pg,'outWarn'), txt(pg,'outWarn'))
    # drafts survive project switch and another tab; name draft kept
    first=str(st(pg)['current']); wait(pg); pg.click('#pNew'); second=str(st(pg)['current']); pg.select_option('#projSel',first)
    pg.fill('#fTitle','my draft'); pg.fill('#csv','my box'); pg.fill('#pName','unsaved name'); pg.select_option('#projSel',second)
    check(pg.input_value('#fTitle')=='' and box()=='','second is clean'); pg.select_option('#projSel',first)
    check(pg.input_value('#fTitle')=='my draft' and box()=='my box' and pg.input_value('#pName')=='unsaved name','draft back')
    pg2=ctx.new_page(); pg2.goto(URL); pg2.select_option('#projSel',second); pg2.fill('#fTitle','two'); pg2.click('#sSave'); pg.wait_for_timeout(300)
    check(pg.input_value('#projSel')==first and pg.input_value('#fTitle')=='my draft' and box()=='my box' and pg.input_value('#pName')=='unsaved name','other tab keeps drafts')
    wait(pg); pg.select_option('#pSold','no'); pg.click('#pSave'); check(st(pg)['projects'][0]['name']=='unsaved name','save right after sold')
    wait(pg); pg.select_option('#pSold','yes'); pg.click('#pSave'); check('Already saved' in txt(pg,'msg'),'not silent')
    # old backups
    old=st(pg); 
    for q in old['projects']:
        for x in q['sounds']: x.pop('pasted',None); x['credit']=x['lic']=='other'
    old['projects'][0]['sounds'][-1]['credit']=False
    r=pg.evaluate('o=>window.__creak.checkState(o)',old); check(r['projects'][0]['sounds'][-1]['credit']=='' and r['projects'][0]['sounds'][-1]['pasted']=='','old false')
    check(pg.evaluate('document.documentElement.scrollWidth')<=390 and not pg.errs,'390'); ctx.close()
    for y in (1999,2150):
        ctx,pg=new(clock=datetime.datetime(y,5,5,12)); pg.fill('#fTitle','x'); pg.click('#sSave'); pg.reload(); check(pg.is_hidden('#bad') and lis(pg)==6,('clock',y)); ctx.close()
    br.close()
print('ui checks', n, 'failures', len(fails)); sys.exit(1 if fails else 0)
