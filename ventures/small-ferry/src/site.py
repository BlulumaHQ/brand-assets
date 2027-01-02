import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('small-ferry',[('A','libre-franklin',900,'Libre Franklin'),('B','libre-franklin',400,'Libre Franklin'),('B','libre-franklin',700,'Libre Franklin'),('C','libre-caslon-text',400,'Libre Caslon Text')])
css='''
#v .hero{background:#EDF2F3 url(/a/small-ferry/chart.webp) 50% 0/cover;padding:28px 0 80px;border-bottom:5px solid #16233A}
#v .top svg{width:clamp(180px,19vw,250px);height:auto;background:#EDF2F3;box-shadow:0 0 0 12px #EDF2F3}
#v .row{display:grid;grid-template-columns:1.05fr 1fr;gap:60px;align-items:center;margin-top:40px}
#v .plate{background:#FBFAF4;border:5px solid #16233A;box-shadow:inset 0 0 0 9px #FBFAF4,inset 0 0 0 11px #16233A;padding:54px clamp(28px,4vw,60px)}
#v h1{font-size:clamp(42px,5.4vw,80px);white-space:nowrap}
#v h2{font-size:clamp(36px,4.8vw,72px)}
#v .lead{font:400 23px/1.5 var(--serif);max-width:30ch}
#v .deck{width:min(100%,430px);margin:0 auto}
#v .queue{display:flex;justify-content:center;gap:16px;min-height:92px;align-items:center;margin-top:20px}
#v .c{position:relative;width:66px;height:88px;border:5px solid #16233A;border-radius:18px;font:900 34px/1 var(--head);display:flex;align-items:flex-end;justify-content:center;padding-bottom:12px;background:#B5176F;color:#fff}
#v .c:before{content:"";position:absolute;left:9px;right:9px;top:13px;height:14px;background:#16233A;border-radius:10px 10px 4px 4px}
#v .c.two{background:#F3E2B3;color:#16233A}
#v .queue .c:first-child{outline:5px solid #16233A;outline-offset:6px}
#v .boat{background:#16233A;border-radius:50% 50% 20px 20px/190px 190px 20px 20px;padding:112px 30px 20px;position:relative}
#v .boat:before{content:"";position:absolute;left:33%;right:33%;top:46px;height:34px;background:#FBFAF4;border-radius:10px;box-shadow:inset 0 0 0 9px #FBFAF4,inset 0 0 0 20px #16233A}
#v .lanes{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
#v .lane{height:318px;border:0;border-radius:10px;background:#DCE5EA;color:#16233A;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:10px;padding:10px 0;position:relative;font:700 17px var(--body)}
#v .lane:hover{background:#fff}#v .lane>i{position:absolute;bottom:12px;font-style:normal}
#v .c.bad{outline:6px solid #E0261B;outline-offset:3px}
#v .c.off{transform:translateY(420px);opacity:0;transition:transform .8s ease-in,opacity .8s}
#v .ramp{height:40px;background:#B5176F;clip-path:polygon(9% 0,91% 0,100% 100%,0 100%);margin:-4px 10px 0}
#v .say{display:flex;align-items:center;gap:16px;justify-content:space-between;background:#FBFAF4;border:4px solid #16233A;padding:12px 16px;margin-top:16px;font-weight:700;min-height:92px}
#v .say .btn{min-height:50px;padding:10px 18px;font-size:18px;flex:none}
#v .rule{background:#F3E2B3;padding:110px 0}
#v .rule ol{list-style:none;margin:60px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:50px}
#v .rule li{border-top:5px dashed #B5176F;padding-top:26px;position:relative}
#v .rule li:before{content:"";position:absolute;top:-17px;left:0;width:28px;height:28px;border-radius:50%;background:#B5176F}
#v .rule li:last-child:before{background:#16233A}
#v .rule h3{font-size:32px}
#v .open{background:#EDF2F3 url(/a/small-ferry/sea.webp) 100% 50%/cover;padding:110px 0}
#v .open .plate{display:inline-block;max-width:640px}#v .open p{font:400 24px/1.55 var(--serif);max-width:34ch}
#v .help{background:#16233A;color:#FBFAF4;padding:110px 0}
#v .help .wrap{display:grid;grid-template-columns:1fr 1.15fr;gap:70px;align-items:center}
#v .help .inset{background:#FCF8E8;border:5px solid #16233A;box-shadow:0 0 0 5px #FBFAF4;padding:12px}
#v .ask{padding:110px 0;background:#FBFAF4}
#v .ask .wrap{display:grid;grid-template-columns:.7fr 1.3fr;gap:60px}
#v .leg{border:5px solid #16233A;box-shadow:inset 0 0 0 8px #FBFAF4,inset 0 0 0 10px #16233A;padding:22px 34px}
#v .q+.q{border-top:2px solid #16233A}
#v .q summary{font:900 22px/1.3 var(--head);padding:18px 0;list-style:none;display:flex;gap:18px;align-items:center}
#v .q summary::-webkit-details-marker{display:none}
#v .q summary:before{content:"";width:22px;height:22px;flex:none;background:#B5176F;border:4px solid #16233A;border-radius:50%}
#v .q:nth-child(3n+2) summary:before{border-radius:0;background:#F3E2B3}#v .q:nth-child(3n) summary:before{background:#CBDBE3;transform:rotate(45deg);border-radius:0}
#v .q p{margin:0;padding:0 0 22px 48px}
#v .join{position:relative}
#v .join>img{width:100%;height:860px;object-fit:cover;object-position:50% 52%}
#v .join .plate{position:absolute;right:6%;top:50%;transform:translateY(-50%);width:min(500px,88%);padding:44px 46px}
#v .join h2{font-size:clamp(34px,3.6vw,52px)}
#v footer{background:#16233A;color:#FBFAF4;padding:56px 0}
#v footer .wrap{display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap}
#v footer svg{width:210px;height:auto}
#v footer nav a{display:inline-flex;min-height:46px;align-items:center;font-weight:700;margin-right:26px}
@media(max-width:820px){
#v .row,#v .help .wrap,#v .ask .wrap,#v .rule ol{grid-template-columns:minmax(0,1fr);gap:34px}
#v .row{margin-top:24px}#v .plate{padding:34px 28px}#v .hero{padding-bottom:50px;background-position:22% 0}#v .leg{padding:14px 24px}
#v .lane{height:300px}#v .boat{padding-left:20px;padding-right:20px}
#v .rule,#v .help,#v .ask{padding:64px 0}#v .open{padding:60px 0}
#v .join>img{height:380px;object-position:50% 62%}#v .join .plate{position:static;transform:none;width:auto;border-left:0;border-right:0}
#v .q p{padding-left:0}
}
'''
body=f'''<header class="hero"><div class="wrap"><div class="top">{k.svg('logo.svg','','Small Ferry')}<a class="btn" href="/small-ferry/app">Play today&rsquo;s</a></div>
<div class="row"><div class="plate"><h1>One ferry.<br>One puzzle.<br>Every day.</h1><p class="lead">A short loading puzzle for people waiting in line. The first car on is the last car off, so think before you wave them aboard.</p></div>
<div class="deck"><div class="boat"><div class="lanes" id="l"><button class="lane" type="button" aria-label="Lane 1"></button><button class="lane" type="button" aria-label="Lane 2"></button><button class="lane" type="button" aria-label="Lane 3"></button></div></div><div class="ramp"></div><div class="queue" id="q"></div><div class="say"><span id="m" aria-live="polite"></span><button class="btn" id="r" type="button">Restart</button></div></div></div></div></header>
<section class="rule"><div class="wrap"><h2>Three lanes, one ramp</h2><ol><li><h3>Load in order</h3><p>Cars wait in a fixed line. You pick the lane for each one.</p></li><li><h3>Sail</h3><p>The ferry stops at each island in turn. The number on a car is where it gets off.</p></li><li><h3>Nobody blocked</h3><p>If a car is stuck behind another, the ferry stops and shows you which one is in the way.</p></li></ol></div></section>
<section class="open"><div class="wrap"><div class="plate"><h2>No ads.<br>No account.</h2><p>When today&rsquo;s puzzle is done, it&rsquo;s done. There is a practice box if the line is still not moving.</p></div></div></section>
<section class="help"><div class="wrap"><div><h2>Stuck at island one?</h2><p>Undo one car, start again, or ask for a hint. The hint tells you where the next car goes, or how many steps to take back.</p><p>Using a hint does not break your streak. Your shared result will say that you used one.</p><p><a class="btn" href="/small-ferry/app">Play today&rsquo;s puzzle</a></p></div><div class="inset">{im(k,'app-stuck.webp','A loaded ferry deck where a van for island 1 is marked stuck behind a car for island 4')}</div></div></section>
<section class="ask"><div class="wrap"><h2>Legend</h2><div class="leg">{faq([("Do I need an account?","No. Open the page and play."),("Can every puzzle be solved?","Yes. Before a puzzle is shown, a solver checks that there is a way to load it."),("Is today the same for everyone?","Yes, on the same date and the same version of the page."),("What if I miss a day?","You can play the last 30 days. Catching up does not count toward your streak."),("Does it work with no signal?","We do not promise that. Open it before you lose the connection."),("Where are my results?","In this browser on this device. You can export a backup.")])}</div></div></section>
<section class="join" id="join">{im(k,'next-sailing.webp','A small magenta car waits in the rain before an open car ferry')}<div class="plate"><h2>Still in line?</h2><p>We are testing this. Leave your email to hear what changes.</p>{form('Was anything hard to understand? (optional)')}</div></section>
<footer><div class="wrap"><div>{k.svg('logo-white.svg')}<p class="fine">The photo is made with AI.</p></div><nav><a href="/small-ferry/app">Play today&rsquo;s</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></nav></div></footer>'''
js='''var Q=[1,2,1],q=document.getElementById('q'),L=[].slice.call(document.querySelectorAll('#l .lane')),m=document.getElementById('m'),r=document.getElementById('r'),wait,deck,T=[];
function el(n){var c=document.createElement('span');c.className='c'+(n===2?' two':'');c.textContent=n;return c}
function reset(){T.forEach(clearTimeout);T=[];wait=Q.slice();deck=[[],[],[]];q.textContent='';wait.forEach(function(n){q.appendChild(el(n))});L.forEach(function(b){b.textContent=''});m.textContent='Next: a car for island 1. Tap a lane.'}
function later(f,t){T.push(setTimeout(f,t))}
function stop(i){var bad=null,out=[];deck.forEach(function(d){for(var j=d.length-1;j>=0;j--){if(d[j].n===i){var b=d.slice(j+1).filter(function(x){return x.n!==i})[0];if(b)bad=[d[j],b];else out.push(d[j])}}});
if(bad){bad[0].e.classList.add('bad');bad[1].e.classList.add('bad');m.textContent='Stuck at island '+i+'. Somebody is in the way.';return}
out.forEach(function(x){x.e.classList.add('off')});deck=deck.map(function(d){return d.filter(function(x){return x.n!==i})});
if(i===1){m.textContent='Island 1. Off they go.';later(function(){stop(2)},1100)}else m.textContent='Everybody is off. Now try today\\u2019s.'}
L.forEach(function(b,i){b.addEventListener('click',function(){if(!wait.length)return;var n=wait.shift(),e=el(n);q.removeChild(q.firstChild);b.appendChild(e);deck[i].push({n:n,e:e});
if(wait.length)m.textContent='Next: a car for island '+wait[0]+'. Tap a lane.';else{m.textContent='Sailing...';later(function(){stop(1)},900)}})});r.addEventListener('click',reset);reset()'''
site(k,'Libre+Franklin:wght@400;700;900&family=Libre+Caslon+Text:wght@400',"--ink:#16233A;--bg:#FBFAF4;--bar:#F3E2B3;--head:'Libre Franklin','Arial Black',sans-serif;--hw:900;--hl:1.02;--ht:-.025em;--body:'Libre Franklin',Arial,sans-serif;--serif:'Libre Caslon Text',Georgia,serif;--r:4px;--btn:#B5176F",css,body,js)
if __name__=='__main__':
    def act(pg):
        o=[]
        for s in((0,0,1),(0,1,1)):
            pg.click('#r')
            for i in s: pg.locator('.lane').nth(i).click();pg.wait_for_timeout(100)
            pg.wait_for_timeout(2600);o.append(pg.inner_text('#m'))
        pg.click('#r');pg.locator('.lane').nth(0).click();pg.wait_for_timeout(100);return o
    print(k.preview(act=act))
