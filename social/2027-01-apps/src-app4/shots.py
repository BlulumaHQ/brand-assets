import sys,re; sys.path.insert(0,'.')
from serve import *
from playwright.sync_api import sync_playwright
serve('/home/claude/housvis/public',8811); serve('bw/public',8812)
HIDE="document.querySelectorAll('body *').forEach(e=>{if(getComputedStyle(e).position==='fixed'&&/示範資料|Sample data/.test(e.innerText))e.style.display='none'})"
with sync_playwright() as p:
    b=p.chromium.launch()
    def pg(lang,vh=844,vw=390):
        c=b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=3,locale=lang,timezone_id='America/Vancouver',is_mobile=True,has_touch=True); block(c); fonts(c); return c.new_page()
    # Housvis
    g=pg('en-CA',760); g.goto('http://127.0.0.1:8811/app/?demo=1'); g.wait_for_timeout(2500)
    g.evaluate("location.hash='events'"); g.wait_for_timeout(800)
    hrefs=g.evaluate("[...document.querySelectorAll('a[href^=\"#greet/\"]')].map(a=>[a.getAttribute('href'),a.innerText])"); print(hrefs)
    for n,key in [('h-kevin','Kevin'),('h-wang','Wang')]:
        h=[h for h,t in hrefs if key in t][0]; g.evaluate(f"location.hash='{h[1:]}'"); g.wait_for_timeout(1000); g.screenshot(path=f'p/s-{n}.png')
    # Little Landing parent area (demo, gate answered)
    q=pg('zh-TW'); q.goto('https://littlelanding-app.bluluma.com/play?demo=1'); q.wait_for_timeout(4000)
    q.get_by_text('家長專區').click(); q.wait_for_timeout(1200)
    a,c=map(int,re.search(r'(\d+) × (\d+)',q.evaluate("document.body.innerText")).groups())
    q.locator('input').fill(str(a*c)); q.get_by_text('確認').click(); q.wait_for_timeout(1500); q.evaluate(HIDE)
    q.evaluate('scrollTo(0,492)'); q.wait_for_timeout(400); q.screenshot(path='p/s-ll.png')
    print(q.evaluate("Object.fromEntries(['今日進度','本週學會的句子','最常出錯的地方','建議','設定'].map(k=>{const e=[...document.querySelectorAll('body *')].find(e=>e.children.length==0&&e.innerText&&e.innerText.trim().startsWith(k));return [k,e?e.getBoundingClientRect().top+scrollY:null]}))"))
    # BowlWise, 9:16 screens
    w=pg('zh-TW',640,360); w.clock.set_fixed_time('2026-12-29T16:15:00Z'); w.goto('http://127.0.0.1:8812/app.html?demo=1'); w.wait_for_timeout(2000); w.evaluate(HIDE)
    # remove the two example meals first so today's list and total agree
    while w.locator('#sToday').get_by_text('×').count(): w.locator('#sToday').get_by_text('×').first.click(); w.wait_for_timeout(200)
    w.evaluate("go('sSnap')"); w.locator('#q').fill('粥'); w.wait_for_timeout(2500)
    w.evaluate("scrollTo(0,document.body.scrollHeight)"); w.wait_for_timeout(400); w.screenshot(path='p/s-bw1.png')
    w.locator('#hits .hit').first.click(); w.wait_for_timeout(1500); w.locator('#sSnap').get_by_text('早餐').click(); w.wait_for_timeout(2500)
    w.evaluate("scrollTo(0,0)"); w.wait_for_timeout(300); w.screenshot(path='p/s-bw2.png')
    w.get_by_text('記下來').click(); w.wait_for_timeout(800); w.evaluate("go('sToday')"); w.locator('#bigBtn').click(); w.wait_for_timeout(3000); w.evaluate("scrollTo(0,0)"); w.screenshot(path='p/s-bw3.png')
    b.close()
