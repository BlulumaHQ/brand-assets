"""Real app screens in demo mode (no backend calls: see serve.block). Run from a folder holding serve.py and fonts/."""
import sys; sys.path.insert(0,'.')
from serve import *
from playwright.sync_api import sync_playwright
from PIL import Image
serve('/home/claude/housvis/public',8811); serve('/home/claude/bowlwise/public',8812)
HIDE="document.querySelectorAll('body *').forEach(e=>{if(getComputedStyle(e).position==='fixed'&&/示範資料|Sample data/.test(e.innerText))e.style.display='none'})"
with sync_playwright() as p:
    b=p.chromium.launch()
    def pg(lang,w=390,h=844,dsf=3):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dsf,locale=lang,timezone_id='America/Vancouver',is_mobile=True,has_touch=True); block(c); fonts(c); return c.new_page()
    # Housvis: expenses screen and the accountant export button
    g=pg('en-CA',390,1100); g.goto('http://127.0.0.1:8811/app/?demo=1'); g.wait_for_timeout(2500)
    g.evaluate("location.hash='expenses'"); g.wait_for_timeout(1200); g.screenshot(path='p/s-h-exp.png')
    print(g.evaluate("[...document.querySelectorAll('.cardp,.list')].map(e=>{const r=e.getBoundingClientRect();return [e.className,r.x,r.y,r.width,r.height]})"))
    g.evaluate("location.hash='income'"); g.wait_for_timeout(1200)
    g.locator('[data-act=exportAcct]').screenshot(path='p/s-h-btn.png')
    # BowlWise: one shared dish at a quarter portion
    w=pg('zh-TW',390,900); w.goto('http://127.0.0.1:8812/app.html?demo=1'); w.wait_for_timeout(2000); w.evaluate(HIDE)
    w.evaluate("go('sSnap')"); w.locator('#q').fill('糖醋排骨'); w.wait_for_timeout(800); w.locator('#hits .hit').first.click(); w.wait_for_timeout(1200)
    w.locator('#dishes input[type=range]').fill('0.25'); w.wait_for_timeout(2500); w.evaluate(HIDE)
    w.locator('#dishes .dish').first.screenshot(path='p/s-bw-dish.png'); Image.open('p/s-bw-dish.png').crop((0,0,960,290)).save('p/s-bw-dish.png'); w.locator('#snapRes .tot').screenshot(path='p/s-bw-tot.png')
    print(w.evaluate("document.querySelector('#snapRes').innerText"))
    # Little Landing: sticker book (live demo)
    q=pg('zh-TW',390,1100); q.goto('https://littlelanding-app.bluluma.com/play?demo=1'); q.wait_for_timeout(4500)
    q.locator('[aria-label="Sticker book"]').click(); q.wait_for_timeout(2500); q.evaluate(HIDE)
    # equal row heights, so the lone tile in the last row is as tall as the others
    q.evaluate("[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).display==='grid'&&e.children.length===5).forEach(e=>e.style.gridAutoRows='228.5px')"); q.wait_for_timeout(500); q.screenshot(path='p/s-ll.png')
    boxes=q.evaluate("""[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>140&&r.width<200&&r.height>180&&r.height<280}).map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})""")
    print(boxes)
    im=Image.open('p/s-ll.png'); seen=[]
    for x,y,wd,ht in boxes:
        if any(abs(x-a)<30 and abs(y-c)<30 for a,c in seen): continue
        seen.append((x,y)); im.crop((int(x*3),int(y*3),int((x+171)*3),int((y+228.5)*3))).save(f"p/s-ll-{len(seen)}.png")
    print(len(seen))
    Image.open("p/s-h-exp.png").crop((36,215,1134,1395)).save("p/s-h-exp.png")
    b.close()
