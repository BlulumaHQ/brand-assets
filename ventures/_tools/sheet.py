import pathlib
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
import os,sys
V=pathlib.Path(__file__).resolve().parent.parent; O=sys.argv[1] if len(sys.argv)>1 else '/tmp'
"""sheet.py [out-dir]: every company's site hero, cover and six posts side by side, no names covered. Look for repeated skeletons."""
S=[d for d in sorted(V.iterdir()) if d.is_dir() and d.name[0]!='_' and (d/'post-6.png').exists() and (d/'index.html').exists()]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1440,'height':900})
    pg.route('**/*',lambda r:(r.fulfill(path=str(d/r.request.url.split('/a/'+d.name+'/')[-1])) if '/a/'+d.name+'/' in r.request.url and (d/r.request.url.split('/a/'+d.name+'/')[-1]).exists() else r.continue_()) if r.request.url.startswith(('file','data','blob')) else r.abort())
    for h in range((len(S)+9)//10):
        W=Image.new('RGB',(1840,10*215),'white')
        for i,d in enumerate(S[h*10:h*10+10]):
            y=i*215; pg.goto((d/'index.html').as_uri()); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/h.png')
            W.paste(Image.open('/tmp/h.png').convert('RGB').resize((320,200)),(0,y+12))
            W.paste(Image.open(d/'cover.jpg').resize((355,200)),(330,y+12))
            for k in range(6): W.paste(Image.open(d/f'post-{k+1}.png').convert('RGB').resize((160,200)),(695+k*165,y+12))
            ImageDraw.Draw(W).text((2,y),d.name,fill='black')
        W.save(f'{O}/sheet-{h+1}.jpg',quality=85); print(f'{O}/sheet-{h+1}.jpg')
