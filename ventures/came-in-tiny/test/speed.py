"""Large but ordinary files must open quickly; text must not trigger the trimmed-edge warning. Run: python3 test/speed.py"""
import asyncio,time,pathlib
from playwright.async_api import async_playwright
APP=(pathlib.Path(__file__).parent.parent/'app.html').as_uri()
N='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="10in" height="10in">'
def many(n,seg,g=''): return N+f'<g{g}>'+''.join(f'<path d="M{i%900} {i%800}'+'c10 0 20 20 30 0s-40 10 -30 0'*(seg//2)+'z"/>' for i in range(n))+'</g></svg>'
rot=' transform="rotate(20 500 500)"'
async def main():
  bad=0
  async with async_playwright() as p:
    b=await p.chromium.launch()
    async def go(s):
      pg=await b.new_page();await pg.goto(APP);t=time.time()
      await pg.set_input_files('#cit-file',files=[{'name':'t.svg','mimeType':'image/svg+xml','buffer':s.encode()}])
      await pg.wait_for_function("()=>document.getElementById('cit-status').textContent.startsWith('Opened')||document.getElementById('cit-err').textContent",timeout=60000)
      d=time.time()-t;txt=await pg.inner_text('#cit-artinfo');await pg.close();return d,txt
    for n,seg,g in [(1000,2,''),(3000,2,''),(1000,20,''),(1,20000,''),(1000,20,rot),(1,20000,rot),(4000,2,'')]:
      d,t=await go(many(n,seg,g));ok=d<8;bad+=not ok;print('ok' if ok else 'BAD',n,seg,bool(g),round(d,1),'s',t[:170].replace('\n',' '))
    W='past the trimmed edge'
    for name,s,want in [('text',N+'<rect width="300" height="300"/><text x="400" y="600" font-size="150">SALE</text></svg>',False),
      ('switch',N+'<rect width="300" height="300"/><switch><rect width="10" height="10"/><rect x="800" y="800" width="90" height="90"/></switch></svg>',False),
      ('hairline',N+'<rect x="400" y="400" width="100" height="100"/><path d="M400 450H900" stroke="#000" stroke-width=".01" fill="none"/></svg>',True)]:
      d,t=await go(s);ok=(W in t)==want;bad+=not ok;print('ok' if ok else 'BAD',name,t[-160:].replace('\n',' '))
    d,t=await go(N+'<style>@media screen{.a{width:50%;height:50%}}</style><rect class="a"/><circle cx="50" cy="50" r="40"/></svg>');ok='percent' in t;bad+=not ok;print('ok' if ok else 'BAD','media percent',t[:160])
    await b.close()
  print('FAILED' if bad else 'ALL OK',bad)
asyncio.run(main())
