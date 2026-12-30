"""Drawn flyer image for the Made for a Few Facebook Page (no photos, so no AI label needed).
python3 fb_post.py OUT.jpg "Headline" "tab one|tab two|tab three|tab four|tab five" [PULL_INDEX] [SHEET] [BACKGROUND]
Needs playwright + Chrome and Instrument Sans: npm pack @fontsource-variable/instrument-sans@5, set FONT=<...latin-wght-normal.woff2>.
Always open the result and look at it: headline inside the sheet, tab words not cut."""
import html,os,pathlib,sys
from playwright.sync_api import sync_playwright as P
D=pathlib.Path(__file__).resolve().parent;a=sys.argv
out,head,tabs=a[1],html.escape(a[2]),[html.escape(t) for t in a[3].split('|')]
pull=int(a[4]) if len(a)>4 else 2;sheet=a[5] if len(a)>5 else '#FF7DB0';bg=a[6] if len(a)>6 else '#C6D6E0'
INK='#1C1E3A';size=150 if len(head)<28 else 128 if len(head)<48 else 104
strip=''.join(f'<i style="background:{"#FFE27A" if k==pull else sheet};{"transform:translateY(38px);" if k==pull else ""}writing-mode:vertical-rl;display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:600;font-size:36px">{t}</i>' for k,t in enumerate(tabs))
h=f'''<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:IS;src:url(file://{os.environ["FONT"]});font-weight:400 700}}*{{box-sizing:border-box;margin:0}}body{{font-family:IS;color:{INK};background:{bg};overflow:hidden}}svg{{display:block;width:100%;height:auto}}</style>
<div style="position:absolute;left:100px;top:100px;width:880px;transform:rotate(1.1deg)"><div style="background:{sheet};height:640px;padding:70px 64px"><h1 style="font-size:{size}px;line-height:1;letter-spacing:-.028em">{head}</h1></div><div style="display:grid;grid-template-columns:repeat({len(tabs)},1fr);gap:3px;height:420px">{strip}</div></div>
<div style="position:absolute;left:100px;bottom:60px;width:330px">{(D/"logo.svg").read_text()}</div>'''
t=pathlib.Path(out).with_suffix('.html');t.write_text(h)
with P() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--allow-file-access-from-files','--no-sandbox'])
    g=b.new_page(viewport={'width':1080,'height':1350});g.goto(t.resolve().as_uri());g.wait_for_timeout(400)
    if g.evaluate("(()=>{const h=document.querySelector('h1'),s=h.parentElement;return h.offsetTop+h.offsetHeight>s.clientHeight||[...document.querySelectorAll('i')].some(i=>i.scrollHeight>i.clientHeight)})()"): sys.exit('TEXT TOO LONG')
    g.screenshot(path=out,type='jpeg',quality=92);b.close()
t.unlink()
