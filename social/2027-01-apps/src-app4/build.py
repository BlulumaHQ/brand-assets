"""Builds bl-app4-*.jpg (1080x1350). Needs playwright and the system / fontsource fonts.
Screens (s-*.png) are real app screenshots in demo mode, taken with shots.py."""
import sys, pathlib
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None  # folder with all.css from @fontsource
def u(p): return pathlib.Path(p).as_uri()
def font_css():
    if not FONTS: return ''
    return (FONTS/'all.css').read_text().replace('https://fonts.gstatic.com/', '').replace('url(', 'url(') \
        .replace('url(archivo/', f'url({u(FONTS)}/archivo/package/files/').replace('url(noto-sans-tc/', f'url({u(FONTS)}/noto-sans-tc/package/files/') \
        .replace('url(nunito/', f'url({u(FONTS)}/nunito/package/files/').replace('url(fredoka/', f'url({u(FONTS)}/fredoka/package/files/') \
        .replace('url(inter/', f'url({u(FONTS)}/inter/package/files/')
BASE = '*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Inter,"Noto Sans TC",sans-serif}.a{position:absolute}img{display:block}'
BLU = ROOT/'bluluma/logo-white.png'
def phone(src, x, y, w, rot=0, extra=''):
    return f'<div class="a" style="left:{x}px;top:{y}px;width:{w}px;padding:11px;background:#111418;border-radius:54px;transform:rotate({rot}deg);box-shadow:0 30px 60px rgba(10,8,20,.42);{extra}"><img src="{u(HERE/src)}" style="width:100%;border-radius:44px"></div>'
def foot(bg, fg, logo, lh, desc, blu=BLU, h=112):
    return f'''<div class="a" style="left:0;bottom:0;width:1080px;height:{h}px;background:{bg};color:{fg};display:flex;align-items:center;padding:0 58px;gap:40px;z-index:5">
<img src="{u(logo)}" style="height:{lh}px"><div style="font-size:21px;line-height:1.45;font-weight:500">{desc}<br>Real app screen, sample data／真實畫面，示範資料</div>
<img src="{u(blu)}" style="height:50px;margin-left:auto"></div>'''

# 1. Little Landing: side by side, parent area on the left, photo column on the right
ll = f'''<body style="background:#FFF8E9;color:#1F2426">
<div class="a" style="left:64px;top:62px;font-family:Fredoka,Nunito;font-weight:600;font-size:74px;line-height:1.12">“Learn anything today?”<br><span style="color:#0F7C82">“Nothing.”</span></div>
<div class="a" style="left:66px;top:262px;font-size:36px;font-weight:700;line-height:1.5">「今天學了什麼？」「沒有啊。」<br><span style="font-weight:500">打開家長專區看一下。</span></div>
<div class="a" style="left:548px;top:396px;width:532px;height:848px;overflow:hidden"><img src="{u(HERE/'photo-ll.webp')}" style="height:848px;width:auto;margin-left:-690px;max-width:none"></div>
{phone('s-ll.png', 52, 396, 450, 0)}
{foot('#1F3B3D', '#FFF8E9', HERE/'logo-ll-white.png', 74, 'English game for newcomer kids')}
</body>'''

# 2. Housvis: photo on top, two tilted greeting screens
hv = f'''<body style="background:#261834;color:#fff">
<div class="a" style="left:0;top:0;width:1080px;height:800px;overflow:hidden"><img src="{u(HERE/'photo-housvis.webp')}" style="height:800px;width:auto;margin-left:-342px;max-width:none"></div>
<div class="a" style="left:0;top:0;width:1080px;height:800px;background:linear-gradient(90deg,rgba(24,14,36,.86) 0%,rgba(24,14,36,.5) 48%,rgba(24,14,36,0) 68%),linear-gradient(180deg,rgba(38,24,52,0) 66%,#261834 100%)"></div>
<div class="a" style="left:64px;top:74px;font-family:Archivo;font-weight:800;font-size:68px;line-height:1.14;letter-spacing:-1px">Two birthdays.<br><span style="background:#F39A1E;color:#261834;padding:0 14px;margin-left:-4px">Two languages.</span></div>
<div class="a" style="left:66px;top:266px;font-size:35px;font-weight:700;line-height:1.55">客戶生日到了，<br>中文、英文祝福<br>都先幫你打好。</div>
{phone('s-h-kevin.png', 112, 640, 400, -4)}
{phone('s-h-wang.png', 566, 640, 400, 4)}
{foot('#1C1128', '#E9E1F0', ROOT/'housvis/logo-white.png', 40, 'Housvis: AI assistant for realtors')}
</body>'''

# 3. BowlWise: headline, photo band, three 9:16 screens in a row
shot = ''.join(f'<div class="a" style="left:{x}px;top:642px;width:326px;padding:8px;background:#111418;border-radius:30px;box-shadow:0 18px 40px rgba(15,35,70,.25)"><img src="{u(HERE/f"s-bw{i}.png")}" style="width:310px;border-radius:23px"></div>' for i, x in ((1, 33), (2, 377), (3, 721)))
bw = f'''<body style="background:#EDF2F9;color:#14213A">
<div class="a" style="left:0;top:0;width:1080px;height:236px;background:#1F4E8C"></div>
<div class="a" style="left:54px;top:22px;color:#fff;font-size:80px;font-weight:800;letter-spacing:-1.5px">No photo? <span style="color:#F5B400">Type 粥.</span></div>
<div class="a" style="left:56px;top:146px;color:#fff;font-size:36px;font-weight:700">忘了拍照也沒關係，打菜名就能記。</div>
<div class="a" style="left:0;top:236px;width:1080px;height:390px;overflow:hidden"><img src="{u(HERE/'photo-bowlwise.webp')}" style="width:1080px;margin-top:-88px"></div>
{shot}
{foot('#163A6B', '#E4ECF8', ROOT/'bowlwise/logo-white.svg', 56, 'BowlWise 碗算: calorie log, estimates only', h=100)}
</body>'''

with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1350})
    for name, body in (('little-landing', ll), ('housvis', hv), ('bowlwise', bw)):
        f = HERE/f'_{name}.html'
        f.write_text(f'<!doctype html><meta charset="utf-8"><style>{font_css()}{BASE}</style>{body}', encoding='utf-8')
        pg.goto(u(f)); pg.wait_for_load_state('load'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(800)
        pg.screenshot(path=str(HERE.parent/f'bl-app4-{name}.jpg'), type='jpeg', quality=92)
        f.unlink()
    b.close()
