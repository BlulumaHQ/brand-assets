"""Builds bl-app5-*.jpg (1080x1350). Needs playwright and a folder of @fontsource packages
(archivo, fredoka, noto-sans-tc, inter): python3 build.py <fonts folder>.
Screens (s-*.png) are real app screenshots in demo mode, taken with shots.py.
photo-bowlwise.jpg is ventures/supperslip/photo-hands.jpg from main (AI photo, no branding)."""
import sys, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = pathlib.Path(sys.argv[1]).resolve()
def u(p): return pathlib.Path(p).as_uri()
def font_css():
    css = ''
    for fam, ws in (('archivo', (700, 800)), ('fredoka', (600,)), ('noto-sans-tc', (500, 700, 900)), ('inter', (500, 700, 800))):
        d = FONTS/fam/'package'
        for w in ws: css += (d/f'{w}.css').read_text().replace('url(./files/', f'url({u(d)}/files/')
    return css
BASE = '*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Inter,"Noto Sans TC",sans-serif}.a{position:absolute}img{display:block}'
BLU = ROOT/'bluluma/logo-white.png'
def img(src, x, y, w, extra=''): return f'<img class="a" src="{u(HERE/src)}" style="left:{x}px;top:{y}px;width:{w}px;{extra}">'
def foot(bg, fg, logo, lh, desc, h=112):
    return f'''<div class="a" style="left:0;bottom:0;width:1080px;height:{h}px;background:{bg};color:{fg};display:flex;align-items:flex-end;padding:0 88px 108px;gap:34px;z-index:5">
<img src="{u(logo)}" style="height:{lh}px"><div style="font-size:19px;line-height:1.5;font-weight:500">{desc}<br>Real app screen, sample data／真實畫面，示範資料</div>
<img src="{u(BLU)}" style="height:44px;margin-left:auto"></div>'''
# the footer is tall enough for logos to clear the bottom edge by 8% of their own side of the frame
FH = 210

# 1. Little Landing: photo on top, sticker book laid out as a 3x2 board, punchline in the empty sixth slot
TW, TH = 246, 328
tiles = ''.join(img(f's-ll-{i+1}.png', 147 + (i % 3)*(TW+24), 420 + (i//3)*(TH+16), TW, 'border-radius:34px;box-shadow:0 14px 30px rgba(15,60,62,.28)') for i in range(5))
ll = f'''<body style="background:#86CFD1;color:#16393B">
<div class="a" style="left:0;top:0;width:1080px;height:600px;overflow:hidden"><img src="{u(HERE/'photo-ll.webp')}" style="width:1080px"></div>
<div class="a" style="left:0;top:0;width:1080px;height:600px;background:linear-gradient(90deg,rgba(14,40,42,.9) 0%,rgba(14,40,42,.72) 40%,rgba(14,40,42,0) 62%)"></div>
<div class="a" style="left:88px;top:92px;color:#fff;font-family:Fredoka;font-weight:600;font-size:82px;line-height:1.1">Two stickers<br><span style="color:#FFC24B">to go.</span></div>
<div class="a" style="left:90px;top:296px;color:#fff;font-size:37px;font-weight:700">貼紙簿還差兩張。</div>
{tiles}
<div class="a" style="left:{147+2*(TW+24)}px;top:{420+TH+16}px;width:{TW}px;height:{TH}px;display:flex;flex-direction:column;justify-content:center;padding-left:6px">
<div style="font-family:Fredoka;font-weight:600;font-size:40px;line-height:1.2">Grocery.<br>Clinic.<br>Then done.</div>
<div style="font-size:27px;font-weight:700;line-height:1.5;margin-top:18px">超市和診所<br>過關就集滿。</div></div>
{foot('#1F3B3D', '#FFF8E9', HERE/'logo-ll-white.png', 70, 'English game for newcomer kids', h=FH)}
</body>'''

# 2. Housvis: showing photo on top, expenses screen printed as a till receipt
zig = ','.join(f'{i*5}% {100 if i % 2 == 0 else 97.6}%' for i in range(20, -1, -1))
hv = f'''<body style="background:#F4F0E6;color:#261834">
<div class="a" style="left:0;top:0;width:1080px;height:608px;overflow:hidden"><img src="{u(HERE/'photo-housvis.webp')}" style="width:1080px"></div>
<div class="a" style="left:88px;top:668px;font-family:Archivo;font-weight:800;font-size:68px;line-height:1.1;letter-spacing:-1px">Tax time.<br>Where’s<br>that gas<br><span style="background:#F39A1E;padding:0 12px;margin-left:-4px">receipt?</span></div>
<div class="a" style="left:90px;top:1002px;font-size:33px;font-weight:700;line-height:1.55">要報稅了，<br>加油收據呢？</div>
<div class="a" style="left:520px;top:440px;width:480px;height:650px;filter:drop-shadow(0 22px 30px rgba(38,24,52,.34));transform:rotate(2.2deg)">
<div style="width:100%;height:100%;background:#fff;clip-path:polygon(0 0,100% 0,{zig});position:relative">
{img('s-h-exp.png', 30, 28, 420)}
{img('s-h-btn.png', 30, 512, 420)}
</div></div>
{foot('#261834', '#E9E1F0', ROOT/'housvis/logo-white.png', 38, 'Housvis: AI assistant for realtors', h=FH)}
</body>'''

# 3. BowlWise: one dinner-table photo as the whole canvas, portion slider as a card on the tablecloth
bw = f'''<body style="background:#0F0B08;color:#fff">
<img class="a" src="{u(HERE/'photo-bowlwise.jpg')}" style="left:0;top:110px;width:1080px">
<div class="a" style="left:0;top:110px;width:1080px;height:260px;background:linear-gradient(180deg,#0F0B08 0%,rgba(15,11,8,0) 100%)"></div>
<div class="a" style="left:88px;top:74px;font-size:74px;font-weight:800;letter-spacing:-1.5px;line-height:1.14">Shared plate?<br><span style="color:#F5B400">Log your share.</span></div>
<div class="a" style="left:90px;top:262px;font-size:33px;font-weight:700">大家一起夾的菜，只記你吃的那份。</div>
<div class="a" style="left:220px;top:806px;width:640px;background:#fff;border-radius:28px;padding:28px 36px 22px;box-shadow:0 26px 60px rgba(0,0,0,.55)">
<img src="{u(HERE/'s-bw-dish.png')}" style="width:568px"><div style="height:2px;background:#E3E8F0;margin:20px 0 16px"></div><img src="{u(HERE/'s-bw-tot.png')}" style="width:568px"></div>
{foot('#163A6B', '#E4ECF8', ROOT/'bowlwise/logo-white.svg', 52, 'BowlWise 碗算: calorie log, estimates only', h=FH)}
</body>'''

with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    for name, body in (('little-landing', ll), ('housvis', hv), ('bowlwise', bw)):
        f = HERE/f'_{name}.html'
        f.write_text(f'<!doctype html><meta charset="utf-8"><style>{font_css()}{BASE}</style>{body}', encoding='utf-8')
        pg.goto(u(f)); pg.wait_for_load_state('load'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(800)
        pg.screenshot(path=str(HERE.parent/f'bl-app5-{name}.jpg'), type='jpeg', quality=92)
        f.unlink()
    b.close()
