#!/usr/bin/env python3
"""build.py ventures/<slug>   Renders and checks one company folder. Exit 1 = something must be fixed.

Input:  favicon.svg logo.svg logo-white.svg avatar.svg (square) cover.html post-1.html ... post-6.html og.html(optional) index.html app.html
Output: avatar.png(1024) logo.png apple-touch-icon.png icon-512.png favicon.ico cover.jpg cover-check.jpg post-N.png og.png screens in _check/
Cover text must carry data-t="eyebrow|headline|sub|tag". Post text is every visible text node.
"""
import sys, re, io, json, pathlib
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
d=pathlib.Path(sys.argv[1]).resolve(); err=[]; warn=[]; APP='--app' in sys.argv  # --app: check only app.html
def need(n):
    p=d/n
    if not p.exists(): err.append(f'missing {n}')
    return p.exists()
for n in (() if APP else ('favicon.svg','logo.svg','logo-white.svg','avatar.svg')):
    if need(n):
        s=(d/n).read_text()
        if re.search(r'<text|<image|<foreignObject|@import|https?://(?!www\.w3\.org)',s): err.append(f'{n}: must be pure paths (no <text>, <image> or links)')
        if 'viewBox' not in s: err.append(f'{n}: no viewBox')
full=(d/'brand.html').exists()
if full:
    for n in ('logo-stacked.svg','logo-mono.svg'):
        if need(n) and re.search(r'<text|<image|<foreignObject',(d/n).read_text()): err.append(f'{n}: must be pure paths')
elif not APP: warn.append('no brand.html: full logo set and brand sheet are still missing')
RECTS='''sel=>{const o=[];const w=document.createTreeWalker(document.body,4);let n;while(n=w.nextNode()){if(!n.textContent.trim())continue;const e=n.parentElement;if(['SCRIPT','STYLE'].includes(e.tagName))continue;const c=getComputedStyle(e);if(c.visibility=='hidden'||c.display=='none')continue;const r=document.createRange();r.selectNodeContents(n);const t=e.closest('[data-t]');for(const b of r.getClientRects()){if(b.width<1)continue;o.push({x:b.left,y:b.top,r:b.right,b:b.bottom,f:parseFloat(c.fontSize),t:t?t.dataset.t:null,s:n.textContent.trim().slice(0,40),shot:!!e.closest('[data-screen]')})}}return o}'''
def hit(a,z): return a['x']<z[2] and a['r']>z[0] and a['y']<z[3] and a['b']>z[1]
with sync_playwright() as p:
    import os
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox','--allow-file-access-from-files'])
    def svg(n,out,w,h=None):
        if not (d/n).exists(): return
        pg=b.new_page(viewport={'width':w,'height':h or w}); pg.set_content(f'<body style="margin:0;background:transparent"><div style="width:{w}px">{(d/n).read_text()}</div><style>svg{{width:100%;height:auto;display:block}}</style>')
        pg.locator('svg').first.screenshot(path=str(d/out),omit_background=True); pg.close()
    svg('avatar.svg','avatar.png',1024); svg('avatar.svg','apple-touch-icon.png',180); svg('avatar.svg','icon-512.png',512); svg('logo.svg','logo.png',1200,1200); svg('logo-white.svg','logo-white.png',1200,1200); svg('favicon.svg','_f.png',256)
    if (d/'_f.png').exists():
        Image.open(d/'_f.png').convert('RGBA').save(d/'favicon.ico',sizes=[(16,16),(32,32),(48,48)]); (d/'_f.png').unlink()
    if (d/'avatar.png').exists():
        im=Image.open(d/'avatar.png')
        if im.size!=(1024,1024): err.append(f'avatar not square: {im.size}')
        if im.convert('RGBA').getextrema()[3][0]<255: err.append('avatar.svg has transparent areas; Facebook needs a full background')
    def shot(html,out,w,h,jpg=False):
        pg=b.new_page(viewport={'width':w,'height':h}); bad=[]; pg.on('requestfailed',lambda r:bad.append(r.url)); pg.goto((d/html).as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
        for u in bad: err.append(f'{html}: could not load {u[-80:]}')
        raw=pg.screenshot(); im=Image.open(io.BytesIO(raw)).convert('RGB'); im.save(d/out,quality=92) if jpg else im.save(d/out)
        r=pg.evaluate(RECTS); pg.close(); return im,r
    if not APP and need('cover.html'):
        im,rs=shot('cover.html','cover.jpg',1640,924,True)
        AV=(490,580,1240,924); ZN={'menu button':(100,240,190,340),'top right buttons':(1070,240,1500,340),'profile picture':AV}
        kinds={r['t'] for r in rs}
        if 'headline' not in kinds: err.append('cover: no data-t="headline"')
        for r in rs:
            if r['shot']: continue
            if not r['t']: err.append(f"cover: text without data-t: {r['s']}"); continue
            if r['x']<205 or r['r']>1045 or r['y']<198 or r['b']>752: err.append(f"cover: '{r['s']}' outside the safe area ({r['x']:.0f},{r['y']:.0f},{r['r']:.0f},{r['b']:.0f}); allowed x 205-1045, y 198-752")
            for k,z in ZN.items():
                if hit(r,z): err.append(f"cover: '{r['s']}' is under the {k}")
            if r['t']=='headline' and r['f']<72: err.append(f"cover: headline {r['f']:.0f}px, needs 72+")
            if r['t']=='sub' and r['f']<36: err.append(f"cover: subtitle {r['f']:.0f}px, needs 36+")
            if r['t'] in('tag','eyebrow') and r['f']<26: err.append(f"cover: {r['t']} {r['f']:.0f}px, needs 26+")
        W=Image.new('RGB',(1000,1100),'#eef1f5'); dk=im.crop((0,150,1640,774)).resize((1000,380)); W.paste(dk,(0,0))
        m=im.crop((57,0,1583,924)); g=ImageDraw.Draw(m,'RGBA'); g.ellipse((433,550,1183,1300),fill=(255,255,255,235)); g.rectangle((43,240,133,340),fill=(0,0,0,130)); g.rectangle((1013,240,1443,340),fill=(0,0,0,130)); W.paste(m.resize((1000,605)),(0,420)); W.save(d/'cover-check.jpg',quality=88)
    posts=sorted(d.glob('post-[0-9]*.html'),key=lambda q:int(re.search(r'\d+',q.stem)[0]))
    if not APP and len(posts)<7: err.append(f'only {len(posts)} posts, need 7')
    for q in posts:
        im,rs=shot(q.name,q.stem+'.png',1080,1350)
        for r in rs:
            if r['shot']: continue
            if r['x']<80 or r['r']>1000 or r['y']<100 or r['b']>1250: err.append(f"{q.name}: '{r['s']}' outside the 8% margin")
            if r['f']<30: err.append(f"{q.name}: '{r['s']}' {r['f']:.0f}px, needs 30+")
    if full: shot('brand.html','brand.png',1600,1200)
    if (d/'og.html').exists(): shot('og.html','og.png',1200,630)
    ck=d/'_check'; ck.mkdir(exist_ok=True)
    for n in (('app.html',) if APP else ('index.html','app.html')):
        if not need(n): continue
        h=(d/n).read_text()
        for t,pat in {'emoji':r'[\U0001F300-\U0001FAFF]','lorem ipsum':r'(?i)lorem ipsum','TODO':r'TODO|FIXME','builder name':r'(?i)lovable','remote script':r'<script[^>]+src='}.items():
            if re.search(pat,h): err.append(f'{n}: contains {t}')
        if len(re.findall(r'<h1[\s>]',h))!=1: err.append(f'{n}: needs exactly one h1')
        for w,hh in ((390,844),(1440,900)):
            pg=b.new_page(viewport={'width':w,'height':hh}); e=[]; pg.on('pageerror',lambda x:e.append(str(x)))
            pg.route('**/*',lambda r: r.continue_() if r.request.url.startswith(('file:','data:','blob:')) else r.abort())
            pg.goto((d/n).as_uri()); pg.wait_for_timeout(500)
            for x in e: err.append(f'{n} @{w}: script error {x[:160]}')
            sw=pg.evaluate('document.documentElement.scrollWidth')
            if sw>w+1: err.append(f'{n} @{w}: page is {sw}px wide (sideways scroll)')
            small=pg.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]):not([type=radio]):not([type=hidden]),select')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&r.height&&r.height<40}).length")
            if w==390 and small: warn.append(f'{n}: {small} controls under 40px tall on phone')
            pg.screenshot(path=str(ck/f'{n[:-5]}-{w}.png'),full_page=True); pg.close()
    b.close()
for w in warn: print('warn ',w)
for e in dict.fromkeys(err): print('FIX  ',e)
print('RESULT', 'FAIL' if err else 'PASS', d.name); sys.exit(1 if err else 0)
