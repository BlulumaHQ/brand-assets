import pathlib,datetime
from playwright.sync_api import sync_playwright
D=pathlib.Path(__file__).resolve().parent.parent
FF=open(D/'src/common.py').read()
import sys;sys.path.insert(0,str(D/'src'));from common import FF
css=FF.replace('fonts/',(D/'fonts').as_uri()+'/').replace('font-family:BO','font-family:"Bowlby One"').replace('font-family:KA','font-family:Karla').replace('font-family:HL','font-family:"Hedvig Letters Serif"')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None,args=['--no-sandbox','--allow-file-access-from-files'])
    c=b.new_context(viewport={'width':900,'height':1100},device_scale_factor=2,timezone_id='America/Vancouver')
    pg=c.new_page(); pg.clock.install(time=datetime.datetime(2027,1,2,15,55,tzinfo=datetime.timezone.utc))
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto((D/'app.html').as_uri()); pg.add_style_tag(content=css); pg.wait_for_timeout(600)
    pg.screenshot(path='/tmp/app.png')
    d=pg.locator('.dog')
    for i,n in((0,'moose'),(1,'biscuit')):
        pg.add_style_tag(content='.dog{padding:0 14px 8px!important;border:0!important}.med{border:0!important;padding-top:4px!important}') if i==0 else None
        m=d.nth(i).locator('.med').first if i==0 else d.nth(i).locator('.med').nth(1)
        m.screenshot(path=str(D/f'shot-{n}.png'))
    pg.locator('.slot.given').first.get_by_text('Given',exact=True).click(); pg.wait_for_timeout(200)
    pg.add_style_tag(content='#bb dialog::backdrop{background:#FBF8F3!important}#bb dialog{border-radius:0!important;background:#FBF8F3!important}')
    pg.locator('dialog').screenshot(path=str(D/'shot-warn.png')); pg.keyboard.press('Escape')
    pg.locator('nav button[data-v=sheet]').click(); pg.wait_for_timeout(200); pg.add_style_tag(content='#bb{background:#fff!important}')
    pg.locator('.page').first.screenshot(path=str(D/'shot-sheet.png'))
    print(errs); b.close()
