import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('buzzerslide',[('A','league-gothic',400,'League Gothic'),('B','work-sans',400,'Work Sans'),('B','work-sans',700,'Work Sans')])
PATH='M330 166 C 420 168 448 222 510 288 C 590 380 640 462 760 480 C 830 488 880 486 1400 488'
css='''
#v .hero{position:relative;background:#BFD3E8;min-height:min(860px,92vh);overflow:hidden}
#v .hero .wrap{position:relative;z-index:2;padding-top:26px;padding-bottom:60px}
#v .top svg{width:clamp(190px,21vw,270px);height:auto}
#v h1{font-size:clamp(76px,9vw,150px);margin-top:54px}
#v h2{font-size:clamp(56px,7vw,112px)}
#v .lead{font-size:22px;max-width:23ch}
#v .toy{position:absolute;right:-2vw;bottom:0;width:min(60vw,1020px);z-index:1}
#v .toy img{width:100%}
#v .toy svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
#v .toy text{font:400 56px var(--head);fill:#1D1D1F;letter-spacing:1px}
#v .try{position:relative;background:#F5B800 url(/a/buzzerslide/studio.webp) 40% 20%/cover;padding:100px 0 120px}
#v .card{background:#F7F7F5;box-shadow:0 20px 40px rgba(70,45,0,.35),0 2px 3px rgba(0,0,0,.25);padding:clamp(22px,4vw,54px)}
#v .try .card{margin-top:40px;transform:rotate(-1deg)}
#v .opts{display:flex;gap:12px;margin:0 0 18px;flex-wrap:wrap}
#v .opts button{font:400 32px/1 var(--head);min-height:56px;padding:8px 24px;background:#fff;color:#1D1D1F;border:2px solid #1D1D1F;cursor:pointer}
#v .opts button[aria-pressed=true]{background:#1D1D1F;color:#fff}
#v .read{font:400 clamp(30px,3.8vw,54px)/1.12 var(--head);margin:26px 0 0;max-width:none;overflow-wrap:anywhere}
#v .read mark{background:#E5173F;color:#fff;padding:0 .12em}
#v .read s{color:#6c6a66;text-decoration-thickness:3px}
#v .verdict{font-weight:700;font-size:22px;margin-top:20px;max-width:none}
#v .line{background:#1D1D1F;color:#F7F7F5;padding:110px 0}
#v .bar{display:flex;gap:6px;margin-top:80px;position:relative}
#v .bar div{background:#F5B800;color:#1D1D1F;padding:20px 16px;min-height:260px;min-width:0;display:flex;flex-direction:column;justify-content:space-between;transition:transform .25s}
#v .bar div:hover{transform:translateY(-10px)}
#v .bar b{font:400 110px/.85 var(--head)}
#v .bar span{font-weight:700;font-size:17px}
#v .bar i{position:absolute;left:92%;top:-46px;bottom:-26px;width:6px;background:#E5173F}
#v .bar i:before{content:"1:00";position:absolute;bottom:100%;left:50%;transform:translateX(-50%);font:400 40px/1.1 var(--head);color:#fff}
#v .line .wrap>p:last-child{margin-top:54px}
#v .say{display:grid;grid-template-columns:1.1fr 1fr;background:#F7F7F5}
#v .say>div{padding:90px clamp(28px,6vw,100px);align-self:center}
#v .pic{position:relative;overflow:hidden;min-height:560px}
#v .pic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 12%}
#v .ask{background:#BFD3E8;padding:110px 0 130px}
#v .ask .wrap{display:grid;grid-template-columns:.8fr 1.2fr;gap:60px;align-items:start}
#v .q{background:#F7F7F5;margin:0 0 -6px;box-shadow:0 8px 18px rgba(30,50,80,.24);padding:0 26px}
#v .q:nth-of-type(odd){transform:rotate(.6deg)}#v .q:nth-of-type(even){transform:rotate(-.5deg) translateX(-10px)}
#v .q summary{font:400 32px/1.15 var(--head);padding:20px 0;list-style:none}
#v .q summary::-webkit-details-marker{display:none}
#v .q p{margin:0;padding-bottom:26px}
#v .join{background:#E5173F;color:#fff;padding:110px 0}
#v .join .wrap{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}
#v .join .card{color:#1D1D1F;transform:rotate(1.2deg)}
#v .join p{font-size:21px}#v .join .card .consent{font-size:16px}
#v footer{background:#1D1D1F;color:#F7F7F5;padding:80px 0 50px;overflow:hidden}
#v .last{font:400 clamp(64px,12.9vw,230px)/1 var(--head);white-space:nowrap;margin:0;max-width:none;padding-left:28px}
#v footer .wrap{display:flex;justify-content:space-between;flex-wrap:wrap;gap:30px;margin-top:60px;align-items:center}
#v footer svg{width:210px;height:auto}
#v footer nav a{display:inline-flex;min-height:46px;align-items:center;font-weight:700;margin-right:26px}
@media(max-width:820px){
#v .hero{min-height:0;padding-bottom:70vw}#v h1{margin-top:30px}#v .hero .wrap{padding-bottom:10px}
#v .toy{width:104vw;right:-10vw}
#v .say,#v .ask .wrap,#v .join .wrap{grid-template-columns:minmax(0,1fr)}
#v .ask .wrap,#v .join .wrap{gap:30px}
#v .try,#v .line,#v .ask,#v .join{padding:64px 0}
#v .bar{flex-direction:column;margin-top:34px}#v .bar div{width:auto!important;min-height:0;flex-direction:row;align-items:center;padding:10px 16px}
#v .bar b{font-size:64px}#v .bar i{display:none}
#v .say>div{padding:54px 20px}#v .pic{min-height:420px}
}
'''
bars=''.join(f'<div style="width:{w/61.2*100:.1f}%"><span>{n}<br>{w} s</span><b>{c}</b></div>' for n,w,c in(('Problem',13.6,8),('Solution',12.0,4),('How it works',12.8,6),('Traction',11.6,3),('The ask',11.2,0)))
body=f'''<header class="hero"><div class="wrap"><div class="top">{k.svg('logo.svg','','Buzzerslide')}<a class="btn" href="/buzzerslide/app">Time my pitch</a></div>
<h1>Time&rsquo;s called.<br>Which word<br>are you on?</h1><p class="lead">Paste your pitch. See the slide and the word where time runs out, and how many words to cut.</p></div>
<div class="toy" aria-hidden="true">{im(k,'slide.webp','','fetchpriority="high"')}<svg viewBox="0 0 1024 768"><path id="run" d="{PATH}" fill="none"/><text><textPath id="tp" href="#run" startOffset="0">and that&rsquo;s why we built a</textPath></text></svg></div></header>
<section class="try"><div class="wrap"><h2>Try one slide</h2><div class="card"><div class="opts" role="group" aria-label="Time limit"><button type="button" data-s="10" aria-pressed="true">10 seconds</button><button type="button" data-s="20" aria-pressed="false">20 seconds</button><button type="button" data-s="60" aria-pressed="false">1 minute</button></div>
<label for="t"><b>Your words</b></label><textarea id="t" rows="3">Hi, I'm Sam. Every week, small bakeries throw out bread they baked for people who never came. I watched my aunt do it for 10 years, and she still does it on slow days.</textarea>
<p class="read" id="out"></p><p class="verdict" id="ver" aria-live="polite"></p><p class="fine">A rough estimate at 150 words a minute. Your text stays on this page. The full tool lets you measure your own pace and counts numbers the way you say them.</p></div></div></section>
<section class="line"><div class="wrap"><h2>Twenty-one words too many</h2><p>This is our sample pitch against a one-minute limit. Each block is as wide as the slide is long. The number is how many words to cut.</p><div class="bar">{bars}<i></i></div><p>The last slide is marked &ldquo;must say&rdquo;, so nothing is cut from it. Cuts come one word at a time from the longest slide you have not marked. Your script is never changed.</p></div></section>
<section class="say"><div class="pic">{im(k,'crew.webp','A crew member in a yellow studio holds up a blank cue card')}</div><div><h2>Pick the line you have to finish</h2><p>Is it the ask, the number, or the thanks? Mark that slide first. Then trim the others until it fits.</p><p>Numbers take longer than they look. $1.2M is five spoken words: one point two million dollars.</p><p>Each slide can have its own demo or video seconds, and you can keep a few seconds spare.</p></div></section>
<section class="ask"><div class="wrap"><h2>Before you step up</h2><div>{faq([("Does it listen to me?","No. There is no microphone and no recording. It works from the words you paste."),("Will it be exact on the day?","No. It is an estimate at a steady pace. Nerves, laughs and long words are not counted, so keep some spare time."),("Can I upload my slides?","No. It does not read PowerPoint, Keynote or PDF files. Paste the script, with a blank line between slides."),("Who can see my script?","It stays in this browser on this device. There is no account. Save a file if you want to move it."),("Does it rewrite my pitch?","No. It tells you how many words to cut and from which slides. You choose the words.")])}</div></div></section>
<section class="join" id="join"><div class="wrap"><div><h2>Pitching soon?</h2><p>We are testing this. Leave your email to hear what changes, and tell us your time limit.</p></div><div class="card">{form('What is your time limit? (optional)')}</div></div></section>
<footer><p class="last">And the last thing we wanted to say is that</p><div class="wrap"><div>{k.svg('logo-white.svg')}<p class="fine">The photos are made with AI.</p></div><nav><a href="/buzzerslide/app">Time my pitch</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></nav></div></footer>'''
js='''var t=document.getElementById('t'),o=document.getElementById('out'),v=document.getElementById('ver'),b=[].slice.call(document.querySelectorAll('#v .opts button')),s=10;
function draw(){var w=t.value.trim().split(/\\s+/).filter(Boolean),n=Math.floor(s*2.5),i,m;o.textContent='';
if(!w.length){v.textContent='Type or paste a few sentences.';return}
if(w.length<=n){o.textContent=w.join(' ');v.textContent='You finish with about '+Math.round(s-w.length/2.5)+' seconds to spare.';return}
o.appendChild(document.createTextNode(w.slice(0,n-1).join(' ')+' '));m=document.createElement('mark');m.textContent=w[n-1];o.appendChild(m);o.appendChild(document.createTextNode(' '));
m=document.createElement('s');m.textContent=w.slice(n,n+60).join(' ')+(w.length>n+60?' ...':'');o.appendChild(m);
v.textContent="Time's called on word "+n+' of '+w.length+'. Cut '+(w.length-n)+' words to finish.'}
b.forEach(function(x){x.addEventListener('click',function(){s=+x.dataset.s;b.forEach(function(y){y.setAttribute('aria-pressed',y===x)});draw()})});t.addEventListener('input',draw);draw();
var p=document.getElementById('tp'),h=document.querySelector('#v .hero');
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){addEventListener('scroll',function(){p.setAttribute('startOffset',Math.max(0,Math.min(760,scrollY*1.1)))},{passive:true});h.addEventListener('pointermove',function(e){if(scrollY<20)p.setAttribute('startOffset',Math.max(0,(e.clientX/innerWidth-.45)*560))})}'''
site(k,'League+Gothic&family=Work+Sans:wght@400;700',"--ink:#1D1D1F;--bg:#F7F7F5;--bar:#F5B800;--head:'League Gothic',Impact,sans-serif;--hl:.96;--body:'Work Sans',Verdana,sans-serif;--r:0",css,body,js)
if __name__=='__main__':
    def act(pg): r=pg.inner_text('#ver');pg.click('[data-s="20"]');r+=pg.inner_text('#ver');pg.click('[data-s="10"]');return r
    print(k.preview(act=act))
