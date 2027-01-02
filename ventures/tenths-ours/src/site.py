import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('tenths-ours',[('A','m-plus-rounded-1c',800,'M PLUS Rounded 1c'),('B','onest',400,'Onest'),('B','onest',700,'Onest')])
css='''
#v .hero{padding:26px 0 70px}
#v .top svg{width:clamp(200px,22vw,290px);height:auto}
#v .hero .wrap>.row{display:grid;grid-template-columns:1fr 1.18fr;gap:56px;align-items:center;margin-top:44px}
#v h1{font-size:clamp(46px,6.1vw,88px)}
#v h2{font-size:clamp(34px,4.3vw,60px)}
#v .lead{font-size:22px;max-width:32ch}
#v .till{background:linear-gradient(90deg,#b9b6b1,#d8d6d1 22%,#a9a6a1 48%,#d2cfca 74%,#b2afaa);border-radius:28px;padding:30px;box-shadow:0 22px 44px rgba(58,28,16,.32),inset 0 2px 0 #fff}
#v .spots{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
#v .spot{aspect-ratio:1;border-radius:50%;background:#8f8b85;box-shadow:inset 0 5px 12px rgba(0,0,0,.45);display:grid;place-items:center;overflow:visible}
#v .spot img{width:100%;transform:scale(0) rotate(-60deg);transition:transform .45s cubic-bezier(.2,1.5,.4,1)}
#v .spot.on img{transform:scale(1.04) rotate(var(--a,0deg))}
#v .spot.ten{box-shadow:inset 0 5px 12px rgba(0,0,0,.45),0 0 0 6px #18A999}
#v .spot.ten.on{box-shadow:0 0 0 8px #18A999,0 0 40px 10px rgba(24,169,153,.65)}
#v .spot.ten.on img{transform:scale(1.14)}
#v .say{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-top:24px;flex-wrap:wrap}
#v .say b{font:800 27px/1.2 var(--head)}
#v .say .btn{background:#0E7C70;min-width:170px}
#v .counter{display:grid;grid-template-columns:1.3fr 1fr;background:#3A1C10;color:#FBF6E6}
#v .counter img{width:100%;height:100%;object-fit:cover;min-height:420px}
#v .counter>div{padding:70px clamp(28px,5vw,84px);align-self:center}
#v .owe{background:#FBF6E6;padding:100px 0}
#v .owe .wrap{display:grid;grid-template-columns:auto 1fr;gap:70px;align-items:center}
#v .big{font:800 clamp(110px,18vw,250px)/.9 var(--head);letter-spacing:-.04em;color:#0E7C70}
#v .old{display:grid;grid-template-columns:1fr 1fr;background:#FBF6E6}
#v .old img{width:100%;height:100%;object-fit:cover;max-height:780px}
#v .old>div{padding:70px clamp(28px,5vw,84px);background:#F2D27A}
#v .old dl{margin:30px 0 0}
#v .old dt{font:800 23px/1.3 var(--head);margin-top:22px}
#v .old dd{margin:4px 0 0}
#v .ask{padding:100px 0}
#v .ask h2{margin-bottom:34px}
#v .q{background:#F2D27A;border-radius:18px;margin-bottom:12px;box-shadow:0 5px 0 #a87c05;transition:transform .12s,box-shadow .12s}
#v .q[open]{transform:translateY(5px);box-shadow:none;background:#FBF6E6}
#v .q summary{font:800 21px/1.3 var(--head);padding:18px 24px;list-style:none}
#v .q summary::-webkit-details-marker{display:none}
#v .q p{margin:0;padding:0 24px 22px}
#v .join{display:grid;grid-template-columns:1fr 1.15fr;background:#18A999;color:#1F0E07}
#v .join img{width:100%;height:100%;object-fit:cover}
#v .join>div{padding:70px clamp(28px,5vw,84px)}
#v footer{background:#3A1C10;color:#FBF6E6;padding:60px 0 70px}
#v footer .wrap{display:flex;justify-content:space-between;gap:40px;flex-wrap:wrap;align-items:flex-end}
#v footer svg{width:260px;height:auto}
#v footer a{display:inline-flex;min-height:46px;align-items:center;font-weight:700;margin-right:26px}
@media(max-width:820px){
#v .hero .wrap>.row,#v .counter,#v .old,#v .join,#v .owe .wrap{grid-template-columns:minmax(0,1fr)}
#v .hero .wrap>.row{gap:30px;margin-top:26px}
#v .till{padding:18px;border-radius:22px}#v .spots{gap:9px}
#v .say{margin-top:18px}#v .say .btn{width:100%}#v .hero{padding-bottom:44px}
#v .counter img{min-height:0}
#v .counter>div,#v .old>div,#v .join>div{padding:44px 20px 50px}
#v .owe,#v .ask{padding:60px 0}#v .owe .wrap{gap:20px}
#v .old img,#v .join img{max-height:400px}
}
'''
spots=''.join(f'<div class="spot{" ten" if i==9 else ""}" style="--a:{i*47}deg"><img src="/a/tenths-ours/bowl{"-bow" if i==9 else ""}.webp" width="640" height="640" alt=""></div>' for i in range(10))
body=f'''<header class="hero"><div class="wrap"><div class="top">{k.svg('logo-mono.svg','',"Tenth's Ours")}<a class="btn" href="/tenths-ours/app">Open the counter</a></div>
<div class="row"><div><h1>Buy nine. The tenth&rsquo;s ours.</h1><p class="lead">A punch card for small noodle and lunch counters. It stays on a tablet by the till, so nobody can lose it.</p></div>
<div class="till"><div class="spots">{spots}</div><div class="say"><b id="msg" aria-live="polite">0 of 9</b><button class="btn" id="add" type="button">+1 bowl</button></div></div></div></div></header>
<section class="counter">{im(k,'tablet.webp','A tablet on a noodle shop counter showing a made-up regular with a free bowl waiting')}<div><h2>They say their name. You tap.</h2><p>Type two letters, pick the person, add the bowl. When a card is full the screen says &ldquo;This one&rsquo;s on the house&rdquo;, and nothing comes off until you press Give the free bowl.</p><p>No app for the customer, no phone number needed. The people on this screen are made up.</p></div></section>
<section class="owe"><div class="wrap"><div class="big">3%</div><div><h2>What a free bowl really costs</h2><p>Example numbers: a bowl sells for $14.50 and the food in it costs $3.90. Nine paid bowls bring in $130.50. The free one costs you $3.90 of food, which is 3.0% of that.</p><p>Put in your own price and cost. The owner page shows how many free bowls you still owe, and what they would cost in food. Labour, rent and tax are not counted.</p></div></div></section>
<section class="old"><div><h2>Paper cards get soup on them</h2><dl><dt>Paper card</dt><dd>Cheap and friendly, until it is at home, in the wash or under the bowl.</dd><dt>Loyalty software</dt><dd>Does far more, often for a monthly fee, and may ask for a phone number.</dd><dt>Tenth&rsquo;s Ours</dt><dd>One list on one tablet. Bring the old punches over, so nobody starts again at zero.</dd></dl></div>{im(k,'old-cards.webp','Three worn blank punch cards on a noodle shop counter, one with a broth ring')}</section>
<section class="ask"><div class="wrap"><h2>Before you put it by the till</h2>{faq([("Does the customer need an app or a card?","No. They tell you their name."),("Where is the data?","In this browser on this device only. Save a backup every week, because clearing the browser erases it. Anyone holding the tablet can open the owner page."),("What if two people have the same name?","Add a nickname or the last 4 digits of their phone."),("What if I punch the wrong person?","Undo the last entry, or void it from their history. If the free bowl was already given, it stays free and the customer never owes you one."),("What happens if I change from buy 9 to buy 8?","Earned free bowls stay, unfinished punches carry over one for one, and you see who gets a free bowl before you confirm.")])}</div></section>
<section class="join" id="join">{im(k,'to-the-counter.webp','Two hands set a hot bowl of noodles on a worn wooden counter')}<div><h2>Run a small counter?</h2><p>We are testing this. Leave your email to hear what changes, and tell us how your cards work today.</p>{form('How do your cards work today? (optional)')}</div></section>
<footer><div class="wrap"><div>{k.svg('logo-white.svg')}<p class="fine">It does not connect to your till. The photos are made with AI.</p></div><nav><a href="/tenths-ours/app">Open the counter</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></nav></div></footer>'''
js='''var s=[].slice.call(document.querySelectorAll('#v .spot')),b=document.getElementById('add'),m=document.getElementById('msg'),n=0;
function draw(){s.forEach(function(x,i){x.classList.toggle('on',i<n)});m.textContent=n>9?"This one's on the house":n+' of 9';b.textContent=n>9?'Start again':n===9?'Give the free bowl':'+1 bowl'}
b.addEventListener('click',function(){n=n>9?0:n+1;draw()});
var t=setInterval(function(){if(n<6&&!b.dataset.u){n++;draw()}else clearInterval(t)},260);b.addEventListener('pointerdown',function(){b.dataset.u=1});draw()'''
site(k,'M+PLUS+Rounded+1c:wght@800&family=Onest:wght@400;700',"--ink:#3A1C10;--bg:#D9A514;--bar:#FBF6E6;--head:'M PLUS Rounded 1c','Arial Rounded MT Bold',sans-serif;--hw:800;--hl:1.08;--body:Onest,Verdana,sans-serif;--r:14px",css,body,js)
if __name__=='__main__':
    def act(pg):
        for i in range(4): pg.click('#add')
        pg.wait_for_timeout(700);return pg.inner_text('#msg')
    print(k.preview(act=act))
