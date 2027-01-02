import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('small-ferry',[('B','libre-franklin',400,'Libre Franklin'),('B','libre-franklin',700,'Libre Franklin')])
def f(pg):
    pg.get_by_role('button',name='Skip').click();pg.wait_for_timeout(400);import itertools
    for o in itertools.permutations('123'):
        r=pg.get_by_role('button',name='Restart').first
        if r.is_enabled(): r.click();pg.wait_for_timeout(150)
        for _ in range(3*14):
            n0=pg.locator('body').inner_text()
            for i in o:
                pg.keyboard.press(i);pg.wait_for_timeout(60)
                if pg.locator('body').inner_text()!=n0: break
            if pg.get_by_role('button',name='Sail').first.is_enabled(): break
        if pg.get_by_role('button',name='Sail').first.is_enabled():
            pg.get_by_role('button',name='Sail').first.click();pg.wait_for_timeout(6000);tx=pg.locator('body').inner_text()
            if 'STUCK' in tx.upper(): pg.screenshot(path='/tmp/stuck.png',full_page=True);return tx[:700]
    pg.screenshot(path='/tmp/stuck.png',full_page=True);return 'none '+tx[:500] if 'tx' in dir() else n0[:600]
print(k.app(f,460,900,at='2027-01-02T09:00:00-08:00'))
k.webp(None,'app-stuck.webp',93,im=cv2.imread('/tmp/stuck.png')[1108:1690])
