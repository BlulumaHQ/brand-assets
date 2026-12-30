from playwright.sync_api import sync_playwright
ck='<svg width="38" height="38" viewBox="0 0 38 38" fill="none" stroke="#D7F25C" stroke-width="5"><path d="M5 20l9 10L33 8"/></svg>'
S={'zh':dict(tag='最後一頁｜先交出一件',h='你身邊哪個老闆，<br><em>還在半夜回客人？</em>',s='10 件事不用一次做完，先挑一件',
 l=['完整清單和 3 分鐘測驗，在第一則留言','想收私訊版，留言「自動化」','寫下你的行業，我幫你看先做哪件'],k='清單在第一則留言'),
'en':dict(tag='Last page: start with one',h='Who do you know<br><em>still replying at midnight?</em>',s='You don’t need all 10. Pick one.',
 l=['Full list and a 3-minute quiz: first comment','Prefer a DM? Comment “automate”','Tell me your industry and I’ll suggest<br>your first one'],k='The list is in the first comment')}
css='''@import url('node_modules/@fontsource/instrument-serif/400.css');@import url('node_modules/@fontsource/instrument-serif/400-italic.css');
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#0E1220;color:#fff;position:relative;overflow:hidden;font-family:Inter,'Noto Sans CJK TC'}
.bg{position:absolute;inset:0;background:url(zh/13.jpg)}.sh{position:absolute;inset:0;background:linear-gradient(180deg,transparent 0,transparent 375px,rgba(14,18,32,.8) 485px,#0E1220 522px)}
.main{position:absolute;left:84px;right:84px;bottom:176px}.tag{font-size:34px;font-weight:700;margin-bottom:14px}
h1{font-weight:400}h1 em{color:#D7F25C;font-style:normal}.zh h1{font:900 108px/1.18 'Noto Serif CJK TC'}.en h1{font:400 118px/.98 'Instrument Serif';letter-spacing:-.015em;white-space:nowrap}.en h1 em{font-style:italic;font-size:100px}
.rule{width:132px;height:6px;background:#D7F25C;margin:32px 0 24px}.sub{font-size:46px;font-weight:700;color:#D7F25C}.en .sub{font-size:42px;font-weight:600}
ul{list-style:none;padding:0;margin-top:18px}li{display:flex;gap:22px;font-size:38px;line-height:1.36;padding:13px 0}li svg{flex:none;margin-top:6px}.en li{font-size:37px}
.foot{position:absolute;left:84px;right:84px;bottom:74px;display:flex;justify-content:space-between;align-items:center;font-size:30px;color:#C3CADB}.k{background:#D7F25C;color:#0E1220;font-weight:700;padding:14px 26px;font-size:34px;line-height:1.25}'''
with sync_playwright() as p:
 b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1350})
 for l,d in S.items():
  open('p.html','w').write(f'<!doctype html><html lang="{"zh-Hant-TW" if l=="zh" else "en"}"><meta charset=utf-8><style>{css}</style><body class={l}><div class=bg></div><div class=sh></div><div class=main><div class=tag>{d["tag"]}</div><h1>{d["h"]}</h1><div class=rule></div><p class=sub>{d["s"]}</p><ul>'+''.join(f'<li>{ck}<span>{x}</span></li>' for x in d['l'])+f'</ul></div><div class=foot><span>Bluluma Design</span><span class=k>{d["k"]}</span></div>')
  g.goto('file:///home/claude/work/r/p.html');g.evaluate('document.fonts.ready')
  print(l,g.evaluate("[document.querySelector('.main').getBoundingClientRect().top,[...document.querySelectorAll('.main *')].map(e=>e.getBoundingClientRect().right+0).reduce((a,b)=>Math.max(a,b)),document.querySelector('h1').scrollWidth,[...document.fonts].filter(f=>f.status!='loaded').length]"))
  g.screenshot(path=f'{l}.jpg',type='jpeg',quality=90)
