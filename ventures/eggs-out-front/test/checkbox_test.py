"""Typing in a field, then pressing a checkbox (box or its words) must work on the first press."""
import asyncio,pathlib
from playwright.async_api import async_playwright
APP=(pathlib.Path(__file__).parent.parent/'app.html').as_uri()
async def main():
  bad=n=0
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for touch in (True,False):
      for spot in ('box','words'):
        for start in (True,False):
          c=await b.new_context(viewport={'width':390 if touch else 1440,'height':844},has_touch=touch);g=await c.new_page();await g.goto(APP)
          v=g.locator('#eof-p-venmo')
          assert await v.count()==1
          if await v.is_checked()!=start: await v.click()
          await g.wait_for_timeout(700)
          f=g.locator('.eof input[type=text]:visible').first
          await f.fill('Maple Lane');await f.focus()
          t=v if spot=='box' else v.locator('xpath=..')
          await t.scroll_into_view_if_needed();r=await t.bounding_box()
          x,y=(r['x']+r['width']/2,r['y']+r['height']/2) if spot=='box' else (r['x']+r['width']-8,r['y']+r['height']/2)
          await (g.touchscreen.tap(x,y) if touch else g.mouse.click(x,y));await g.wait_for_timeout(300)
          on=await v.is_checked();saved=await f.input_value();await g.reload();kept=await g.locator('#eof-p-venmo').is_checked()
          ok=on!=start and kept!=start and saved=='Maple Lane';n+=1;bad+=not ok;print('ok' if ok else 'BAD',touch,spot,start,on,kept,saved);await c.close()
    await b.close()
  print(n,'cases',bad,'failed')
asyncio.run(main())
