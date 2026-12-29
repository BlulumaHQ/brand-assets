"""Phone-size browser test of app.html, and a check of the PDF it makes (pypdf 6.21.4 + pypdfium2 5.15.2)."""
import io,json,os,pathlib,re,sys,datetime
from playwright.sync_api import sync_playwright
import pypdf, pypdfium2
HERE=pathlib.Path(__file__).resolve().parent; APP='http://cut-on-fold.test/'  # served like a real site, so two tabs share storage the way they would online
PAGE='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>'+(HERE.parent/'app.html').read_text()+'</body></html>'
OUT=pathlib.Path('/home/claude/work/cut-on-fold'); OUT.mkdir(parents=True,exist_ok=True)
KEY='cut-on-fold-v1'; PASS=[]; FAIL=[]
def ok(name,cond,info=''):
    (PASS if cond else FAIL).append(name)
    if not cond: print('FAIL',name,str(info)[:300])
ID='DAFxGK-pV1g'; TK='4DJKz0siCk1SWfrIWPyx7Q'
def T(i,extra=''): return f'https://www.canva.com/design/DA{i:09d}/{TK}/view?utm_content=a&utm_campaign=designshare&utm_medium=link&utm_source=publishsharelink&mode=preview{extra}'
def link(i,url=None,name=None,**k): return dict(id=f'x{i}',name=name if name is not None else f'Item {i}',url=url or T(i),note='',pro='',tick=None,sample=False,**k)
def st(links,**k):
    d=dict(app='cut-on-fold',v=1,rev=1,shop='My Shop',product='My Set',steps='Step one.',contact='',size='letter',links=links); d.update(k); return d
errors=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'],executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    def new(state=None,clock=None,init=None,raw=None,w=390,h=844):
        c=b.new_context(viewport={'width':w,'height':h},accept_downloads=True)
        c.route('http://cut-on-fold.test/**',lambda r: r.fulfill(body=PAGE,content_type='text/html; charset=utf-8') if r.request.url==APP else r.fulfill(status=204))
        pg=c.new_page(); pg.on('pageerror',lambda e:errors.append(str(e))); pg.on('console',lambda m:m.type=='error' and errors.append(m.text))
        if clock: pg.clock.install(time=clock)
        if init: pg.add_init_script(init)
        pg.goto(APP)
        if state is not None or raw is not None:
            pg.evaluate('([k,v])=>localStorage.setItem(k,v)',[KEY,raw if raw is not None else json.dumps(state)]); pg.reload()
        return pg
    def saved(pg): return json.loads(pg.evaluate(f'localStorage.getItem("{KEY}")') or 'null')
    def n(pg): return pg.locator('#links .box[data-id]').count()
    def btn(pg,a,i=None): return pg.locator(f'button[data-a="{a}"]'+(f'[data-id="{i}"]' if i else '')).first
    def status(pg): return pg.inner_text('#status')
    def double(pg,loc,gap):
        loc.evaluate('e=>e.scrollIntoView({block:"center"})'); r=loc.bounding_box(); x,y=r['x']+r['width']/2,r['y']+r['height']/2
        pg.mouse.click(x,y); pg.wait_for_timeout(gap); pg.mouse.click(x,y); pg.wait_for_timeout(100)
    def confirm(pg): pg.wait_for_timeout(1300); btn(pg,'yes').click()

    # main flow
    pg=new()
    ok('sample shown with verdicts','sample data' in pg.inner_text('body') and 'must be fixed' in status(pg) and btn(pg,'pdf').is_disabled())
    r=pg.locator('#status').bounding_box(); ok('main answer on first screen',r['y']+r['height']<844,r)
    btn(pg,'clearsample').click()
    ok('clear sample hides bar',pg.locator('#samplebar').is_hidden() and n(pg)==0 and pg.input_value('#shop')=='')
    ok('blank fields show errors','shop name' in pg.inner_text('#shop-err') and btn(pg,'pdf').is_disabled())
    pg.fill('#shop','Paper & Co'); pg.fill('#product','Wedding set')
    pg.fill('#paste',f'Invite {T(1)}\nMenu: https://www.canva.com/design/DA000000002/{TK}/edit\n喜帖 canva.link/abc123'); btn(pg,'add').click()
    ok('bulk add 3',n(pg)==3 and [l['name'] for l in saved(pg)['links']]==['Invite','Menu','喜帖'],saved(pg)['links'])
    ok('edit blocks',btn(pg,'pdf').is_disabled() and 'edit link' in status(pg))
    ids=[l['id'] for l in saved(pg)['links']]
    ok('edit has no tick button',pg.locator(f'button[data-a="tick"][data-id="{ids[1]}"]').count()==0)
    f=pg.locator(f'#url-{ids[1]}'); f.fill(T(2)); ok('typing address drops old verdict','Not checked yet' in pg.inner_text(f'.box[data-id="{ids[1]}"]')); f.press('Enter'); pg.wait_for_timeout(200)
    ok('fixed link now template','Template link' in pg.inner_text(f'.box[data-id="{ids[1]}"]'))
    ok('short needs tick',btn(pg,'pdf').is_disabled())
    btn(pg,'tick',ids[2]).click(); d=datetime.date.today().isoformat()
    ok('tick records local date',saved(pg)['links'][2]['tick']['date']==d and not btn(pg,'pdf').is_disabled(),saved(pg)['links'][2])
    with pg.expect_download() as dl: btn(pg,'pdf').click()
    ok('pdf downloads with size shown','MB' in pg.inner_text('#pdfout') and '20MB' in pg.inner_text('#pdfout'))
    pg.locator(f'#url-{ids[2]}').fill('canva.link/other'); pg.locator('#shop').click(); pg.wait_for_timeout(300)
    ok('changing url voids tick, one click not swallowed',btn(pg,'pdf').is_disabled() and pg.evaluate('document.activeElement.id')=='shop')
    # click a button straight from an edited address field
    pg.locator(f'#url-{ids[2]}').fill('canva.link/third'); btn(pg,'tick',ids[2]).click(); pg.wait_for_timeout(300)
    ok('click straight after address edit is kept',saved(pg)['links'][2]['url']=='https://canva.link/third' and saved(pg)['links'][2]['tick'],saved(pg)['links'][2])
    pg.locator(f'#url-{ids[0]}').fill(T(2)); pg.locator(f'#url-{ids[0]}').press('Enter'); pg.wait_for_timeout(200)
    ok('duplicate flagged and needs tick','Same design' in pg.inner_text('#links') and btn(pg,'pdf').is_disabled())
    pg.close()

    # slow double clicks
    for gap in (350,600,900):
        pg=new(st([link(1),link(2),link(3,'https://canva.link/q'),link(4)]))
        pg.fill('#paste',T(9)); double(pg,btn(pg,'add'),gap); ok(f'double add {gap}',n(pg)==5,n(pg))
        pg.wait_for_timeout(1300); double(pg,btn(pg,'tick','x3'),gap); ok(f'double tick {gap}',saved(pg)['links'][2]['tick'] is not None)
        double(pg,btn(pg,'del','x1'),gap); ok(f'double delete only asks {gap}',n(pg)==5 and pg.locator('#ask').is_visible())
        pg.wait_for_timeout(1300); double(pg,btn(pg,'yes'),gap); ok(f'double yes deletes one {gap}',n(pg)==4 and pg.locator('#ask').is_hidden(),(n(pg),pg.locator('#ask').is_visible()))
        pg.wait_for_timeout(1300); btn(pg,'del','x2').click(); pg.wait_for_timeout(1300); double(pg,btn(pg,'no'),gap); ok(f'double no {gap}',n(pg)==4)
        pg.wait_for_timeout(1300); double(pg,btn(pg,'undo'),gap); ok(f'double undo one step {gap}',n(pg)==5,n(pg))
        got=[]; pg.on('download',lambda d:got.append(d)); pg.wait_for_timeout(1300)
        double(pg,btn(pg,'export'),gap); pg.wait_for_timeout(500); ok(f'double export {gap}',len(got)==1,len(got))
        got.clear(); pg.wait_for_timeout(1300); double(pg,btn(pg,'pdf'),gap); pg.wait_for_timeout(800); ok(f'double pdf {gap}',len(got)==1,(len(got),btn(pg,'pdf').is_disabled()))
        pg.wait_for_timeout(1300); double(pg,btn(pg,'asknew'),gap); ok(f'double new-product only asks {gap}',n(pg)==5)
        pg.wait_for_timeout(1300); double(pg,btn(pg,'yes'),gap); ok(f'double yes new product {gap}',n(pg)==0)
        pg.close()
        pg=new(); double(pg,btn(pg,'clearsample'),gap); ok(f'double clear sample {gap}',n(pg)==0,n(pg)); pg.close()
    pg=new(st([link(1),link(2),link(3,'https://canva.link/q')]))
    btn(pg,'del','x1').click(); confirm(pg); btn(pg,'tick','x3').click(); ok('different buttons in a row are not eaten',n(pg)==2 and saved(pg)['links'][1]['tick'])
    pg.close()

    # undo 20
    pg=new(st([]),clock=datetime.datetime(2026,12,29,12))
    for i in range(20): pg.fill('#paste',T(i)); btn(pg,'add').click(); pg.clock.fast_forward(1300)
    ok('20 adds',n(pg)==20)
    for i in range(20): btn(pg,'undo').click(); pg.clock.fast_forward(1300)
    ok('20 undos',n(pg)==0 and btn(pg,'undo').is_disabled(),n(pg))
    pg.fill('#paste',T(1)); btn(pg,'add').click(); pg.clock.fast_forward(1300); pg.fill('#shop','Changed'); btn(pg,'undo').click()
    ok('undo takes only the latest step',pg.input_value('#shop')=='My Shop' and n(pg)==1,(pg.input_value('#shop'),n(pg)))
    pg.close()

    # sample data
    pg=new(); pg.reload(); ok('untouched sample stays after reload',n(pg)==3 and pg.locator('#samplebar').is_visible())
    ids=[l.get_attribute('data-id') for l in pg.locator('#links .box[data-id]').all()]
    pg.fill(f'#name-{ids[0]}','Mine'); pg.wait_for_timeout(100)
    ok('edited sample loses tag',[l['sample'] for l in saved(pg)['links']]==[False,True,True])
    ok('sample tag leaves the edited card',pg.locator(f'.box[data-id="{ids[0]}"] .tag').count()==0 and pg.locator('#links .tag').count()==2)
    pg.fill('#shop','Real Shop'); pg.fill('#paste',T(5)); btn(pg,'add').click(); pg.wait_for_timeout(100)
    ok('real and sample counted apart','2 links of yours and 2 sample links' in status(pg),status(pg))
    ok('mixed blocks pdf',btn(pg,'pdf').is_disabled())
    btn(pg,'clearsample').click()
    ok('clear keeps edited and added',[l['name'] for l in saved(pg)['links']]==['Mine',''] and pg.input_value('#shop')=='Real Shop' and pg.locator('#samplebar').is_hidden(),saved(pg))
    pg.wait_for_timeout(1300); btn(pg,'undo').click(); ok('clear sample can be undone',n(pg)==4); pg.close()

    # storage full / off / broken
    pg=new(init='Storage.prototype.setItem=function(){throw new Error("full")}')
    pg.fill('#paste',T(1)); btn(pg,'add').click()
    ok('full storage: warned, data stays',n(pg)==4 and pg.locator('#storeerr').is_visible()); pg.fill('#shop','Z'); pg.locator('#product').click(); ok('full storage: typing stays',pg.input_value('#shop')=='Z' and n(pg)==4); pg.close()
    pg=new(init='Object.defineProperty(window,"localStorage",{get(){throw new Error("off")}})')
    pg.fill('#paste',T(1)); btn(pg,'add').click(); ok('storage off: works and warns',n(pg)==4 and pg.locator('#storeerr').is_visible()); pg.close()
    pg=new(raw='{broken'); pg.fill('#paste',T(1)); btn(pg,'add').click()
    ok('bad saved data not overwritten',pg.evaluate(f'localStorage.getItem("{KEY}")')=='{broken' and pg.locator('#corrupt').is_visible())
    with pg.expect_download() as dl: btn(pg,'dlbad').click()
    ok('bad data downloadable',pathlib.Path(dl.value.path()).read_text()=='{broken')
    btn(pg,'askfresh').click(); confirm(pg); ok('start fresh',pg.locator('#corrupt').is_hidden() and saved(pg)['app']=='cut-on-fold'); pg.close()

    # import and export
    src=st([link(1,name='喜帖 🎉'),link(2,'https://canva.link/q')],size='a4',contact='a@b.co'); src['links'][1]['tick']={'sig':'https://canva.link/q|short|0','date':'2026-12-31'}
    pg=new(src); before=(status(pg),pg.inner_text('#links'),pg.evaluate('document.querySelector("#preview canvas").toDataURL()') if pg.wait_for_timeout(500) is None else '')
    with pg.expect_download() as dl: btn(pg,'export').click()
    data=pathlib.Path(dl.value.path()).read_bytes(); pg.close()
    pg=new()
    for label,payload in [('bad json',b'{nope'),('wrong app',b'{"a":1}'),('bad date',json.dumps(dict(src,links=[dict(src['links'][1],tick={'sig':'x','date':'1999-02-30'})])).encode()),('bad url form',json.dumps(st([dict(link(1),url=' x ')])).encode())]:
        pg.set_input_files('#imp',files=[{'name':'f.json','mimeType':'application/json','buffer':payload}]); pg.wait_for_timeout(200)
        ok('import rejects '+label,'Nothing changed' in pg.inner_text('#imperr') and n(pg)==3 and pg.locator('#ask').is_hidden(),pg.inner_text('#imperr'))
    pg.set_input_files('#imp',files=[{'name':'f.json','mimeType':'application/json','buffer':data}]); pg.wait_for_timeout(300)
    ok('import asks first','Replace the 3 links' in pg.inner_text('#ask') and n(pg)==3)
    confirm(pg); pg.wait_for_timeout(600)
    ok('imported tick must be redone',btn(pg,'pdf').is_disabled() and 'another device on 2026-12-31' in pg.inner_text('#links') and saved(pg)['links'][1]['tick']['sig']=='',pg.inner_text('#links')[-300:])
    pg.wait_for_timeout(1300); btn(pg,'tick','x2').click(); pg.wait_for_timeout(600)
    ok('round trip same preview, links ready again',not btn(pg,'pdf').is_disabled() and pg.evaluate('document.querySelector("#preview canvas").toDataURL()')==before[2])
    pg.wait_for_timeout(1300); btn(pg,'undo').click()
    pg.wait_for_timeout(1300); btn(pg,'undo').click(); ok('import undo',n(pg)==3 and pg.input_value('#shop')=='Sample Paper Studio'); pg.close()

    # two tabs
    a=new(st([link(1)])); c=a.context.new_page(); c.goto(APP)
    a.fill('#paste',T(2)); btn(a,'add').click(); c.wait_for_timeout(300)
    ok('other tab updates',n(c)==2)
    c.fill('#shop','From tab two'); a.wait_for_timeout(200); ok('old tab keeps new link',len(saved(c)['links'])==2 and saved(c)['shop']=='From tab two' and a.input_value('#shop')=='From tab two')
    a.locator('#product').click(); a.keyboard.press('End'); a.keyboard.type(' one'); c.fill('#contact','hi'); a.wait_for_timeout(200); a.keyboard.type('!')
    ok('typing field not overwritten',a.input_value('#product')=='My Set one!' and saved(a)['contact']=='hi',(a.input_value('#product'),saved(a)))
    a.close(); c.close()

    # midnight and new year
    pg=new(st([link(1,'https://canva.link/q')]),clock=datetime.datetime(2026,12,31,23,59,40))
    btn(pg,'tick','x1').click(); ok('tick on Dec 31','2026-12-31' in pg.inner_text('#links'))
    pg.clock.fast_forward(60000); btn(pg,'tick','x1').click(); pg.clock.fast_forward(1300); btn(pg,'tick','x1').click()
    ok('after midnight the new year date','2027-01-01' in pg.inner_text('#links'),pg.inner_text('#links')[-200:]); pg.close()

    # junk
    pg=new(st([])); btn(pg,'add').click(); ok('empty paste error','at least one' in pg.inner_text('#pasteerr'))
    pg.wait_for_timeout(1300); pg.fill('#paste','-5\n999999999999999999999\n<script>alert(1)</script>\n🎉\njavascript:alert(1)'); btn(pg,'add').click()
    ok('junk is blocked, not run',n(pg)==5 and btn(pg,'pdf').is_disabled() and pg.locator('#links a').count()==0,pg.inner_text('#status'))
    pg.wait_for_timeout(1300); pg.fill('#paste','https://a.com/'+'x'*2100); btn(pg,'add').click(); ok('too long url refused',n(pg)==5 and 'longer than' in pg.inner_text('#pasteerr'))
    pg.wait_for_timeout(1300); pg.fill('#paste','\n'.join(T(i) for i in range(196))); btn(pg,'add').click(); ok('over 200 refused',n(pg)==5 and '200' in pg.inner_text('#pasteerr'))
    pg.fill('#shop','囍'*130); ok('name limit by code points, said',len(pg.input_value('#shop'))==120 and 'limit' in pg.inner_text('#fielderr'))
    ok('feedback form left alone',pg.evaluate('''()=>{const f=document.querySelector("form[data-signup]");f.email.value="a@b.co";f.consent.checked=true;let prevented=null;f.addEventListener("submit",e=>{prevented=e.defaultPrevented;e.preventDefault()});f.querySelector("button").click();return prevented===false}'''))
    pg.close()

    for w,h in ((390,844),(1440,900)):
        pg=new(st([link(1,name='W'*120),link(2,'https://evil.com/'+'a'*400)],shop='S'*120),w=w,h=h); pg.wait_for_timeout(500)
        ok(f'no sideways scroll {w}',pg.evaluate('document.documentElement.scrollWidth')<=w)
        small=pg.evaluate('[...document.querySelectorAll("button,a.btn,input:not([type=checkbox]):not([name=website]),select")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height<44}).length')
        ok(f'44px targets {w}',small==0,small); pg.close()

    bad_url=f'https://www.canva.com/design/{ID}/{TK}/edit」'
    l=dict(link(1,bad_url),tick={'sig':bad_url+'|unclear|0','date':'2026-12-29'})
    pg=new(st([l])); ok('saved edit link with old tick stays blocked',btn(pg,'pdf').is_disabled() and 'EDIT LINK' in pg.inner_text('#links') and pg.locator('button[data-a="tick"]').count()==0); pg.close()

    # ---------- the PDF ----------
    spy='window.__t=[];const f=CanvasRenderingContext2D.prototype.fillText;CanvasRenderingContext2D.prototype.fillText=function(s,...a){if(this.canvas.width>1400)window.__t.push(s);return f.call(this,s,...a)}'
    long_cjk='超長的中文標題沒有空格也要完整換行'*6; emoji='Party 🎉👨‍👩‍👧 invite (A4) \\ & # 50% <b>'; word='Unbroken'*14
    specials=[T(1,'&x=a(1)&y=b)c('),T(2,'#frag&(z)'),T(3,'&q=囍帖é'),T(4,'&n=%E5%9B%8D&s=$\'!*,;+@[]{}|^`&z=1'),T(5,'&p=(((')]
    links=[link(i+1,u,nm) for i,(u,nm) in enumerate(zip(specials,[long_cjk[:120],emoji,word[:120],'喜帖 邀請函','']))]
    links+=[link(i) for i in range(6,81)]
    links[5].update(note='note '*40,pro='yes'); links[6].update(pro='no',url=f'https://www.canva.com/design/DA000000007/{TK}/view'); links[6]['tick']={'sig':links[6]['url']+'|view|0','date':'2026-12-29'}
    for size,dim in (('letter',(612,792)),('a4',(595.28,841.89))):
        pg=new(st(links,size=size,shop='小店 Étude & Co',product='婚禮套組 🎉 '+'very long product name '*4,contact='hello@example.com (回覆：週一至五)',steps='1. 點按鈕。\n2. Make your copy.'),init=spy)
        with pg.expect_download() as dl: btn(pg,'pdf').click()
        path=OUT/f'{size}.pdf'; dl.value.save_as(path); info=pg.inner_text('#pdfout'); drawn=pg.evaluate('window.__t')
        rd=pypdf.PdfReader(str(path),strict=True); npages=len(rd.pages)
        ok(f'{size} page count',npages>=10 and f'{npages} pages' in info and f'{npages} pages' in pg.inner_text('#pageinfo') and pg.locator('#preview canvas').count()==npages,(npages,info))
        ok(f'{size} size shown',str(path.stat().st_size) in info and path.stat().st_size<20e6,(path.stat().st_size,info))
        ok(f'{size} page size',all(abs(float(pp.mediabox.width)-dim[0])<.01 and abs(float(pp.mediabox.height)-dim[1])<.01 for pp in rd.pages))
        ann=[(i,a.get_object()) for i,pp in enumerate(rd.pages) for a in pp.get('/Annots',[])]
        uris=[str(a['/A']['/URI']) for _,a in ann]
        want=[''.join(ch if ord(ch)<128 else ''.join('%%%02X'%x for x in ch.encode()) for ch in l['url']) for l in links]
        ok(f'{size} 80 links, exact and in order',uris==want,[(x,y) for x,y in zip(uris,want) if x!=y][:2] or len(uris))
        doc=pypdfium2.PdfDocument(str(path)); covered=True; margins=True; why=''
        for i in range(npages):
            im=doc[i].render(scale=2).to_pil().convert('RGB'); W,H=im.size
            if i in (0,1,npages-1): im.save(OUT/f'{size}-p{i+1}.png')
            px=im.load()
            blue=lambda x,y: abs(px[x,y][0]-31)<30 and abs(px[x,y][1]-78)<30 and abs(px[x,y][2]-121)<30
            rects=[[float(v) for v in a['/Rect']] for j,a in ann if j==i]
            mask=[0]*H
            for x0,y0,x1,y1 in rects:
                L,R_,Tp,B_=round(x0*2),round(x1*2),round(H-y1*2),round(H-y0*2)
                inside=all(blue(x,y) for x,y in [(L+3,Tp+3),(R_-4,Tp+3),(L+3,B_-4),(R_-4,B_-4)])
                outside=not any(blue(x,y) for x,y in [(L-4,(Tp+B_)//2),(R_+4,(Tp+B_)//2),((L+R_)//2,Tp-4),((L+R_)//2,B_+4)])
                if not(inside and outside): covered=False; why=(i,x0,y0)
            buttons=sum(1 for y in range(1,H) if blue(round(48*2)+30,y) and not blue(round(48*2)+30,y-1) and y+50<H and blue(round(48*2)+30,y+50))
            if buttons!=len(rects): covered=False; why=(i,'buttons',buttons,len(rects))
            from PIL import ImageChops, Image
            box=ImageChops.difference(im,Image.new('RGB',im.size,'white')).point(lambda v:255 if v>24 else 0).getbbox()
            if box and (box[0]<92 or box[2]>W-92 or box[3]>H-40): margins=False; why=(i,box,W,H)
        ok(f'{size} link boxes sit exactly on buttons',covered,why)
        ok(f'{size} nothing runs off the page',margins,why)
        squash=lambda s:re.sub(r'\s','',s); all_=squash(''.join(drawn))
        for t in [long_cjk[:120],emoji,word[:120],'喜帖 邀請函','Template 5','note '*40,'very long product name '*4,'Needs Canva Pro','No Canva Pro needed','Open template 80','hello@example.com (回覆：週一至五)','小店 Étude & Co']:
            ok(f'{size} text drawn whole {t[:14]}',squash(t) in all_,t)
        pg.close()
    b.close()
ok('no console or page errors',not errors,errors[:3])
print(f'{len(PASS)} passed, {len(FAIL)} failed'); sys.exit(1 if FAIL else 0)
