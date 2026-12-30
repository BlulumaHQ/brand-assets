# IG version: 8 slides (IG auto-publish allows max 10). Two jobs per slide, cropped from the approved slides.
import subprocess,re
from playwright.sync_api import sync_playwright
R='/home/claude/brand-assets'; D=f'{R}/social/2026-12-automate-carousel'
import json
js=subprocess.check_output(['node','-e',f"console.log(JSON.stringify(require('{R}/carousel-templates/bluluma/data.js')))"],text=True);J=json.loads(js)
cl=lambda x:x.replace('|','').replace('&nbsp;',' ').replace('<br>',' ')
css='''@import url('file:///home/claude/work/r/node_modules/@fontsource/instrument-serif/400.css');@import url('file:///home/claude/work/r/node_modules/@fontsource/instrument-serif/400-italic.css');
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#0E1220;color:#fff;position:relative;overflow:hidden;font-family:Inter,'Noto Sans CJK TC'}
.hd{position:absolute;left:84px;right:84px;top:48px;height:80px;display:flex;align-items:center;justify-content:space-between;font-size:28px}.hd img{height:80px;margin-left:-6px}
.r{position:absolute;left:0;right:0;height:550px;overflow:hidden}.r1{top:150px}.r2{top:712px}
.p{position:absolute;left:0;right:0;top:0;height:330px;background-size:1080px auto;background-repeat:no-repeat}.p:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,18,32,0) 25%,rgba(14,18,32,.75) 78%,#0E1220 99%)}
.t{position:absolute;left:84px;right:84px;bottom:22px}.h{display:flex;align-items:flex-end;gap:22px}.n{font:italic 400 128px/.8 'Instrument Serif';color:#D7F25C;padding-right:6px}
h1{font-weight:400}.zh h1{font:900 70px/1.1 'Noto Serif CJK TC'}.en h1{font:400 74px/.95 'Instrument Serif';letter-spacing:-.01em}
.s{text-wrap:balance;color:#D7F25C;font-weight:700;margin-top:18px}.zh .s{font-size:39px;line-height:1.3}.en .s{font-size:33px;line-height:1.25;font-weight:600}
.f{color:#DDE2EE;margin-top:10px}.zh .f{font-size:33px;line-height:1.4}.en .f{font-size:29px;line-height:1.35}.f b{color:#fff}
.ft{position:absolute;left:84px;right:84px;bottom:38px;display:flex;justify-content:space-between;font-size:28px;color:#C3CADB}'''
Y=json.load(open('/home/claude/work/y.json')) if __import__('os').path.exists('/home/claude/work/y.json') else {}
with sync_playwright() as p:
 b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350})
 for l in('zh','en'):
  its=[x for x in J[l] if x.get('n')]
  for k in range(5):
   h=f'<!doctype html><html lang="{"zh-Hant-TW" if l=="zh" else "en"}"><meta charset=utf-8><style>{css}</style><body class={l}><div class=hd><img src="file://{R}/bluluma/logo-white.svg"><span>{k+2}/7</span></div>'
   for j,c in((0,'r1'),(1,'r2')):
    i=its[2*k+j];n=int(i['n']);f=f'{D}/zh/{n+2:02d}.jpg'
    h+=f'<div class="r {c}"><div class=p style="background-image:url(file://{f});background-position:0 -{Y.get(str(n),150)}px"></div><div class=t><div class=h><span class=n>{i["n"]}</span><h1>{cl(i["h"])}</h1></div><p class=s>{cl(i["s"])}</p><p class=f><b>{"第一步：" if l=="zh" else "First step: "}</b>{cl(i["f"])}</p></div></div>'
   h+=f'<div class=ft><span>Bluluma Design</span><span>{"往左滑 →" if l=="zh" else "Swipe →"}</span></div>'
   open('ig.html','w').write(h);g.goto('file:///home/claude/work/ig.html');g.evaluate('document.fonts.ready');g.wait_for_timeout(150)
   g.screenshot(path=f'ig-{l}-{k+2}.jpg',type='jpeg',quality=90)
   print(l,k+2,g.evaluate("[...document.querySelectorAll('.t')].map(e=>Math.round(e.offsetHeight))"))
 b.close()
from PIL import Image
for l in('zh','en'):
 a=Image.new('RGB',(5*440,540))
 for k in range(5): a.paste(Image.open(f'ig-{l}-{k+2}.jpg').resize((432,540)),(k*440,0))
 a.save(f'ig-{l}-sheet.jpg')
