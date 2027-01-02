import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('splityard',[('A','chivo',900,'Chivo'),('B','chivo',400,'Chivo'),('B','chivo',700,'Chivo'),('M','chivo-mono',500,'Chivo Mono')]) if (V/'splityard/fonts/chivo-700.woff2').exists() else Kit('splityard',[('A','chivo',900,'Chivo'),('B','chivo',400,'Chivo'),('M','chivo-mono',500,'Chivo Mono')])
GB='url(/a/splityard/board-green.webp) 0 0/100% 100%';RB='url(/a/splityard/board-raw.webp) 0 0/100% 100%';R2='url(/a/splityard/board-raw-2.webp) 0 0/100% 100%'
css=f'''
#v .hero{{background:#16100b url(/a/splityard/hero.webp) 0 0/100% auto;min-height:54.1vw;color:#fff;position:relative}}
#v .hero .wrap{{max-width:max(1240px,min(1640px,85vw));padding-top:28px;padding-bottom:70px}}
#v .top svg{{width:clamp(190px,21vw,280px);height:auto}}
#v h1{{font-size:clamp(44px,5.8vw,104px);margin-top:clamp(24px,4.4vw,70px);text-shadow:0 2px 8px rgba(0,50,20,.55)}}
#v h2{{font-size:clamp(36px,4.6vw,70px)}}
#v .lead{{font-size:22px;max-width:27ch;font-weight:700;text-shadow:0 1px 6px rgba(0,50,20,.8)}}
#v .hero .btn{{margin-top:28px}}
#v .job{{background:#2B1D14;color:#F6E8CF;padding:100px 0 110px}}
#v .job .head{{display:flex;justify-content:space-between;align-items:flex-end;gap:30px;flex-wrap:wrap;margin-bottom:34px}}
#v .pick{{display:flex;gap:10px;flex-wrap:wrap}}
#v .pick button{{min-height:58px;padding:10px 24px;font:700 20px var(--body);border:3px solid #EBCB97;background:none;color:#F6E8CF;cursor:pointer}}
#v .pick button[aria-pressed=true]{{background:#EBCB97;color:#2B1D14}}
#v .stack{{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;background:#120c08;padding:5px}}
#v .stack div{{min-height:150px;padding:20px 22px;background:{RB};color:#2B1D14;display:flex;justify-content:space-between;align-items:flex-start;font-weight:700;font-size:20px;line-height:1.3;transition:filter .2s}}
#v .stack div small{{display:block;font:500 17px var(--mono)}}
#v .stack b{{font:900 64px/.9 var(--head)}}
#v .stack .A{{background:{RB}}}#v .stack .B{{background:{GB};color:#fff}}#v .stack .C{{background:#2B1D14 {R2};background-blend-mode:soft-light;color:#F6E8CF}}
#v .sum{{display:flex;align-items:baseline;gap:30px;flex-wrap:wrap;margin-top:34px}}
#v .sum strong{{font:900 clamp(64px,9vw,136px)/1 var(--head);letter-spacing:-.03em}}
#v .unit{{display:grid;grid-template-columns:1fr 1fr;background:#F6E8CF}}
#v .unit img{{width:100%;height:100%;object-fit:cover;min-height:520px}}
#v .unit>div{{padding:90px clamp(28px,6vw,96px)}}
#v .unit ul{{list-style:none;margin:30px 0 0;padding:0}}
#v .unit li{{display:flex;justify-content:space-between;gap:20px;padding:13px 0;border-bottom:3px solid #2B1D14;font-weight:700;font-size:20px}}
#v .unit li span{{font:500 21px var(--mono);white-space:nowrap}}
#v .worth{{background:#0A7A3A;color:#fff;padding:110px 0;clip-path:polygon(0 0,100% 0,100% calc(100% - 46px),75% calc(100% - 46px),75% 100%,50% 100%,50% calc(100% - 46px),25% calc(100% - 46px),25% 100%,0 100%);margin-bottom:-46px;position:relative;z-index:2}}
#v .worth p{{font-size:22px}}
#v .ask{{background:#F6E8CF;padding:150px 0 110px}}
#v .ask h2{{margin-bottom:38px}}
#v .q{{background:{RB};margin-bottom:6px;box-shadow:0 4px 0 #5d4632;transition:transform .2s}}
#v .q:nth-of-type(3n+2){{background:{GB};color:#fff}}
#v .q[open]{{transform:translateX(26px);background:#fff;color:#2B1D14}}
#v .q summary{{font:900 23px/1.3 var(--head);padding:20px 26px;list-style:none}}
#v .q summary::-webkit-details-marker{{display:none}}
#v .q p{{margin:0;padding:0 26px 26px}}
#v .join{{display:grid;grid-template-columns:1fr 1.2fr;background:#EBCB97}}
#v .join img{{width:100%;height:100%;object-fit:cover;object-position:60% 30%}}
#v .join>div{{padding:90px clamp(28px,6vw,96px)}}
#v .strip{{height:118px;background:#16100b url(/a/splityard/strip.webp) 0 0/960px}}
#v footer{{background:#2B1D14;color:#F6E8CF;padding:54px 0}}
#v footer .wrap{{display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap}}
#v footer svg{{width:240px;height:auto}}
#v footer nav a{{display:inline-flex;min-height:46px;align-items:center;font-weight:700;margin-right:26px}}
@media(max-width:820px){{
#v .hero{{background:#16100b url(/a/splityard/hero-m.webp) 50% 0/100% auto;min-height:211vw}}#v h1{{margin-top:34px;font-size:11.4vw}}#v .lead{{font-size:19px;margin-top:10px}}#v .hero .btn{{margin-top:12px}}#v .hero .top .btn{{display:none}}#v .hero .wrap{{padding-bottom:0;padding-top:20px}}
#v .job{{padding:60px 0}}#v .stack{{grid-template-columns:1fr 1fr}}#v .stack div{{min-height:118px;padding:13px 14px;font-size:17px}}#v .stack div small{{font-size:16px}}#v .stack b{{font-size:44px}}
#v .unit,#v .join{{grid-template-columns:minmax(0,1fr)}}#v .unit img{{min-height:0;height:330px}}#v .unit>div,#v .join>div{{padding:54px 20px}}#v .join img{{height:330px}}
#v .worth{{padding:64px 0 90px}}#v .ask{{padding:110px 0 60px}}#v .q[open]{{transform:translateX(8px)}}#v .unit li{{font-size:18px}}#v .unit li span{{font-size:17px}}
}}
'''
L=[('Joists','14 pc 2x8x12','B'),('Beam','6 pc 2x10x12','B'),('Posts','6 pc 6x6x8','A'),('Decking','40 pc 5/4x6x16','C'),('Rim board','4 pc 2x8x16','B'),('Stringers','4 pc 2x12x12','B'),('Rail posts','8 pc 4x4x8','A'),('Rail cap','6 pc 2x6x12','A')]
body=f'''<header class="hero"><div class="wrap"><div class="top">{k.svg('logo-white.svg','','Splityard')}</div>
<h1>Three quotes.<br>Three units.<br>Which yard?</h1><p class="lead">For small deck and fence crews. Put lumber quotes in one unit, add delivery, and see who to buy from.</p><a class="btn" href="/splityard/app">Compare my quotes</a></div></header>
<section class="job"><div class="wrap"><div class="head"><h2>One 12 x 16 deck,<br>bought two ways</h2><div class="pick" role="group" aria-label="Way to buy"><button type="button" data-m="s" aria-pressed="true">Split it</button><button type="button" data-m="b" aria-pressed="false">All from Yard B</button></div></div>
<div class="stack" id="st">{''.join(f'<div class="{y}" data-y="{y}"><span>{n}<small>{z}</small></span><b>{y}</b></div>' for n,z,y in L)}</div>
<div class="sum" aria-live="polite"><strong id="tot">$1,828.25</strong><p id="why"></p></div><p class="fine">Example prices, not market prices. Before tax, delivery included.</p></div></section>
<section class="unit">{im(k,'two-boards.webp','Two rough-sawn board ends with green end paint on one side')}<div><h2>The same board, four prices</h2><p>One yard writes a price for each piece. The next writes it per foot, or per thousand board feet. Here is one 2x8, 12 feet long, at an example price of $13.76.</p><ul><li>Each <span>$13.76</span></li><li>Per linear foot <span>$1.1467</span></li><li>Per board foot <span>$0.86</span></li><li>Per thousand board feet <span>$860.00</span></li></ul><p class="fine">A 2x8x12 holds 16 board feet: 2 times 8 times 12, divided by 12. Board feet use the nominal size.</p></div></section>
<section class="worth"><div class="wrap"><h2>Is a second yard worth the drive?</h2><p>You decide. Type the least you would have to save before you bother with one more yard. If a split saves less than that, Splityard tells you to stay with one.</p><p>Bundles are counted whole. In the example deck you need 40 deck boards and they come in 24s, so you buy two bundles and have 8 left over.</p></div></section>
<section class="ask"><div class="wrap"><h2>Before you call the yard</h2>{faq([("What if one yard did not quote a line?","Leave it blank. That yard cannot be a one-stop choice, and the missing line is named. It can still be part of a split."),("Does it know lumber prices?","No. You type what your yards quoted. There are no market prices in it."),("Does it check grade or moisture?","No. Ask each yard to quote the same grade first, or the cheapest line may not be the same wood."),("Is tax included?","No. Totals are before tax. Delivery is one flat amount per yard."),("Can it read a PDF quote?","No. You type the prices in. Plywood and hardware are not covered either."),("Where is my data?","In this browser on this device. There is no account. Export a backup file to keep a copy.")])}</div></section>
<section class="join" id="join">{im(k,'wet-paint.webp','Fresh green end paint dripping down a stack of boards')}<div><h2>Small crew, big stack of quotes?</h2><p>We are testing this. Leave your email to hear what changes.</p>{form('How do your yards write their prices? (optional)')}</div></section>
<div class="strip" aria-hidden="true"></div>
<footer><div class="wrap"><div>{k.svg('logo-white.svg')}<p class="fine">The photos are made with AI.</p></div><nav><a href="/splityard/app">Compare my quotes</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></nav></div></footer>'''
js='''var s=[].slice.call(document.querySelectorAll('#st div')),b=[].slice.call(document.querySelectorAll('#v .pick button')),t=document.getElementById('tot'),w=document.getElementById('why');
function set(m){b.forEach(function(x){x.setAttribute('aria-pressed',x.dataset.m===m)});s.forEach(function(x,i){setTimeout(function(){var y=m==='b'?'B':x.dataset.y;x.className=y;x.lastChild.textContent=y},i*45)});
t.textContent=m==='b'?'$2,034.18':'$1,828.25';w.textContent=m==='b'?'One order, one delivery. This is the cheapest single yard.':'Three orders, three deliveries. That is $205.93 less than buying it all from Yard B.'}
b.forEach(function(x){x.addEventListener('click',function(){set(x.dataset.m)})});set('s')'''
site(k,'Chivo:wght@400;700;900&family=Chivo+Mono:wght@500',"--ink:#2B1D14;--bg:#F6E8CF;--bar:#F6E8CF;--head:Chivo,'Arial Black',sans-serif;--hw:900;--hl:1.06;--ht:-.015em;--body:Chivo,Arial,sans-serif;--mono:'Chivo Mono',monospace;--r:0",css,body,js)
if __name__=='__main__':
    def act(pg): pg.click('[data-m="b"]');pg.wait_for_timeout(600);r=pg.inner_text('.sum')+pg.inner_text('#st').replace('\n',' ');pg.click('[data-m="s"]');pg.wait_for_timeout(600);return r
    print(k.preview(act=act))
