from common import *
import json
def img(n,w,h,alt,x=''): return f'<img src="/a/bothbowls/{n}" width="{w}" height="{h}" alt="{alt}" {x}>'
from PIL import Image
def shot(n,alt): w,h=Image.open(D/n).size; return img(n,w,h,alt,'loading="lazy"')
css='''
@import url('https://fonts.googleapis.com/css2?family=Bowlby+One&family=Hedvig+Letters+Serif&family=Karla:wght@400;700&display=swap');
#bl{--o:#F2542D;--t:#1F7A8C;--g:#E9E4DC;--k:#1D1A1B;--p:#FBF8F3;background:var(--g);color:var(--k);font:400 19px/1.55 Karla,Verdana,sans-serif;overflow:hidden}
#bl *{box-sizing:border-box}
#bl h1,#bl h2,#bl .b{font-family:'Bowlby One','Arial Black',sans-serif;font-weight:400;margin:0;line-height:1.02;letter-spacing:-.015em}
#bl h2{font-size:clamp(33px,4.5vw,62px)}
#bl p{margin:16px 0 0;max-width:56ch}
#bl .s{font:400 clamp(21px,2vw,27px)/1.35 'Hedvig Letters Serif',Georgia,serif}
#bl img{display:block;max-width:100%;height:auto}
#bl a{color:inherit}
#bl .wrap{max-width:1240px;margin:0 auto;padding:0 28px}
#bl .test{background:var(--k);color:var(--p);font-weight:700;font-size:15px;text-align:center;padding:8px 14px}
#bl .btn{display:inline-flex;align-items:center;justify-content:center;min-height:58px;padding:14px 30px;border-radius:12px;background:var(--k);color:var(--p);font:700 20px Karla,Verdana,sans-serif;text-decoration:none;border:0;cursor:pointer;transition:background .2s}
#bl .btn:hover{background:#3A3436}
#bl :focus-visible{outline:4px solid var(--k);outline-offset:3px}
#bl .hero :focus-visible,#bl .dark :focus-visible,#bl footer :focus-visible{outline-color:#fff}
#bl .hero{position:relative}
#bl .faces{display:grid;grid-template-columns:1fr 1fr;height:clamp(400px,58vh,540px)}
#bl .face{position:relative;overflow:hidden;background:var(--o)}
#bl .face+.face{background:var(--t)}
#bl .face img{position:absolute;max-width:none;width:clamp(400px,38vw,570px);left:50%;top:70px;transform:translate(-50%,0) rotate(var(--r,0deg)) translateX(var(--x,0px));transform-origin:50% 90%;transition:transform .5s cubic-bezier(.2,.7,.2,1)}
#bl .face .up{position:absolute;inset:0;animation:up .9s cubic-bezier(.2,.9,.25,1) both .15s}
#bl .face+.face .up{animation-delay:.4s}
@keyframes up{from{transform:translateY(70%)}to{transform:none}}
#bl .mast{position:absolute;z-index:2;top:26px;left:0;right:0;display:flex;justify-content:space-between;align-items:center;gap:20px;color:#fff}
#bl .mast svg{width:clamp(210px,25vw,350px);height:auto}
#bl .mast a.open{font-weight:700;min-height:46px;display:flex;align-items:center;padding:0 18px;background:var(--k);border-radius:10px;text-decoration:none}
#bl .strip{padding:34px 0 46px}
#bl .strip .wrap{display:grid;grid-template-columns:1.25fr 1fr;gap:28px 56px;align-items:center}
#bl h1{font-size:clamp(42px,5.3vw,76px)}
@media(max-width:820px){#bl h1 span{white-space:nowrap}}
#bl .strip p{margin:0 0 20px}
#bl .spread{display:grid;grid-template-columns:1.35fr 1fr;background:var(--p)}
#bl .spread>div{padding:64px clamp(28px,5vw,84px);align-self:center}
#bl .spread>img{width:100%;height:100%;object-fit:cover;min-height:420px}
#bl .times{display:grid;grid-template-columns:repeat(3,1fr)}
#bl .times>div{padding:38px clamp(24px,3.4vw,56px) 46px;background:var(--o)}
#bl .times>div:nth-child(2){background:var(--g)}
#bl .times>div:nth-child(3){background:var(--t);color:#fff}
#bl .times .b{font-size:clamp(44px,5vw,76px)}
#bl .made{font-size:16px;background:var(--p);margin:0;max-width:none;padding:12px 28px;text-align:center}
#bl .sec{padding:92px 0}
#bl .pair{display:grid;grid-template-columns:1fr 1fr;margin-top:46px}
#bl .pair>div{padding:54px clamp(20px,5vw,80px);background:var(--o)}
#bl .pair>div+div{background:var(--t);color:#fff}
#bl .pair .b{font-size:clamp(30px,3.4vw,46px);margin-bottom:22px}
#bl .card{background:var(--g);border-radius:12px;padding:18px;max-width:520px}
#bl .card img{width:100%}
#bl .dark{background:var(--k);color:var(--p);display:grid;grid-template-columns:1fr 1.2fr}
#bl .dark>img{width:100%;height:100%;object-fit:cover;object-position:50% 30%;max-height:760px}
#bl .dark>div{padding:72px clamp(28px,5vw,84px);align-self:center}
#bl .dark .scr{width:min(100%,420px);margin-top:32px}
#bl .two{display:grid;grid-template-columns:1fr 1fr;gap:64px;align-items:center}
#bl .paper{background:#fff;padding:26px;max-height:600px;overflow:hidden;transform:rotate(-1.2deg);box-shadow:0 2px 0 #cfc8bc,0 18px 36px rgba(29,26,27,.16)}
#bl .cmp{background:var(--p)}
#bl table{width:100%;border-collapse:collapse;margin-top:34px;font-size:18px}
#bl th,#bl td{text-align:left;vertical-align:top;padding:18px 22px 18px 0;border-top:2px solid var(--k)}
#bl thead th{border:0;padding-bottom:8px;font-size:16px}
#bl tbody tr:last-child th,#bl tbody tr:last-child td{background:var(--o);padding-left:18px}
#bl .qa{display:grid;grid-template-columns:1fr 1.5fr;gap:56px}
#bl details{border-top:2px solid var(--k)}
#bl details:last-child{border-bottom:2px solid var(--k)}
#bl summary{font:400 23px/1.3 'Hedvig Letters Serif',Georgia,serif;cursor:pointer;padding:18px 0;min-height:58px}
#bl details p{margin:0 0 22px}
#bl .join{display:grid;grid-template-columns:1fr 1.2fr;background:var(--p)}
#bl .join>img{width:100%;height:100%;object-fit:cover}
#bl .join>div{padding:72px clamp(28px,5vw,84px)}
#bl label{display:block;font-weight:700;margin:18px 0 6px}
#bl input[type=email],#bl textarea{width:100%;font:400 18px Karla,Verdana,sans-serif;padding:13px;min-height:54px;border:2px solid var(--k);border-radius:10px;background:#fff;color:var(--k)}
#bl .consent{display:flex;gap:12px;font-weight:400;font-size:17px}
#bl .consent input{width:24px;height:24px;flex:none;accent-color:var(--t)}
#bl button.btn{margin-top:18px}
#bl .hp{position:absolute;left:-9999px}
#bl footer{display:grid;grid-template-columns:1fr 1fr;background:var(--o)}
#bl footer>div{padding:60px clamp(28px,5vw,84px) 48px}
#bl footer>div+div{background:var(--t);color:#fff}
#bl footer svg{width:min(100%,380px);height:auto}
#bl footer a{display:flex;align-items:center;min-height:46px;font-weight:700;font-size:20px}
#bl footer p{font-size:16px}
@media(max-width:820px){
#bl{font-size:18px}
#bl .wrap{padding:0 20px}
#bl .mast{top:16px}
#bl .mast svg{width:176px}
#bl .faces{height:340px}
#bl .face img{width:330px;top:72px}
#bl .strip{padding:26px 0 36px}
#bl .strip .wrap,#bl .spread,#bl .dark,#bl .two,#bl .qa,#bl .join{grid-template-columns:minmax(0,1fr)}
#bl .strip .wrap{gap:18px}
#bl .strip .btn{width:100%}
#bl h1{font-size:clamp(40px,12.4vw,62px)}
#bl .spread>div,#bl .dark>div,#bl .join>div{padding:44px 20px 50px}
#bl .spread>img{min-height:0}
#bl .dark>img{max-height:420px}
#bl .join>img{max-height:430px;object-position:50% 40%}
#bl .times{grid-template-columns:minmax(0,1fr)}
#bl .times>div{padding:26px 20px 30px}
#bl .sec{padding:60px 0}
#bl .two{gap:36px}#bl .qa{gap:26px}
#bl .paper{max-height:420px}
#bl .pair{margin-top:30px;grid-template-columns:minmax(0,1fr)}
#bl .pair>div{padding:32px 20px 38px}
#bl .card{padding:12px}
#bl table,#bl tbody,#bl tr,#bl td,#bl th{display:block;border:0}
#bl thead{display:none}
#bl tr{border-top:3px solid var(--k);padding:16px 0}
#bl td,#bl th{padding:4px 0}
#bl tbody tr:last-child{background:var(--o);padding:16px}
#bl tbody tr:last-child th,#bl tbody tr:last-child td{padding-left:0}
#bl td:before{content:attr(data-h) ": ";font-weight:700}
#bl footer>div{padding:36px 20px 30px}
#bl footer{grid-template-columns:minmax(0,1fr)}
}
@media(prefers-reduced-motion:reduce){#bl .face .up{animation:none}#bl .face img{transition:none}}
'''
Lw=svg('logo-white.svg').replace('aria-hidden="true"','role="img" aria-label="Bothbowls"')
Lm=svg('logo-mono.svg')
def q(a,b,o=''): return f'<details {o}><summary>{a}</summary><p>{b}</p></details>'
def tr(n,g,s): return f'<tr><th>{n}</th><td data-h="Good at">{g}</td><td data-h="Where it slips">{s}</td></tr>'
html=f'''<style>{css}</style>
<div id="bl">
<div class="test" id="top">Early test. Free to use while we test.</div>
<header class="hero">
<div class="mast wrap">{Lw}<a class="open" href="/bothbowls/app">Open the log</a></div>
<div class="faces"><div class="face"><div class="up">{img('moose.webp',768,1024,'Old black dog with a grey muzzle, one ear up and one ear folded')}</div></div><div class="face"><div class="up">{img('biscuit.webp',768,1024,'Old reddish-tan dog with a white muzzle and long ears')}</div></div></div>
<div class="strip"><div class="wrap"><h1>did you already <span>give her</span> <span>the pill?</span></h1><div><p class="s">For two people with two old dogs on daily medicine. Whoever gives it taps once, and the other one sees who and when.</p><a class="btn" href="/bothbowls/app">Open the log</a></div></div></div>
</header>
<section class="spread">{img('who-gave-it.webp',1024,768,'Two people in a kitchen look at each other with open hands, a pill bottle on the counter, two dogs looking up at them','loading="lazy"')}
<div><h2>one dog is easy to remember. two get blurry.</h2><p>Mornings at home do not happen in order. One person feeds, the other comes downstairs ten minutes later and finds two licked bowls. Did the tablet go in?</p></div></section>
<section class="times" aria-label="One morning"><div><div class="b">7:30</div><p>Moose's tablet is due. Sam is holding the leash and the coffee.</p></div><div><div class="b">7:42</div><p>Sam gives it and taps Given on the kitchen tablet.</p></div><div><div class="b">7:55</div><p>Alex reaches for the bottle, looks at the screen, and puts it back.</p></div></section>
<p class="made">This is an example with made-up dogs and people.</p>
<section class="sec" style="padding-bottom:0"><div class="wrap"><h2>both dogs, side by side</h2><p>Each dog has a column. Each medicine has its times, copied from your vet's label.</p></div>
<div class="pair"><div><div class="b">moose</div><div class="card">{shot('shot-moose.png','The log for Moose: Morning tablet, 7:30 AM, given 7:42 AM by Sam')}</div></div><div><div class="b">biscuit</div><div class="card">{shot('shot-biscuit.png','The log for Biscuit: Joint chew, 7:30 AM, nothing logged, with Given and Skipped buttons')}</div></div></div></section>
<section class="dark">{img('two-noses.webp',768,1024,'Two old dogs, nose to nose, sniffing at one piece of cheese','loading="lazy"')}
<div><h2>the second tap asks first</h2><p>If that time already has an entry, or the medicine was given today before you changed its time, you see when and who before anything is added. Cancel is the easy button. Undo takes back a slip.</p><p>If nothing was logged, the screen tells you to ask your vet what to do about a missed dose. It will never work out a make-up dose.</p><div class="scr">{shot('shot-warn.png','Warning box: Already given at 7:42 AM by Sam')}</div></div></section>
<section class="sec"><div class="wrap two"><div class="paper">{shot('shot-sheet.png','Printable 30 day grid for Moose: each time shows given, skipped or no entry')}</div>
<div><h2>take the last 30 days to the vet</h2><p>Print a grid of the last 30 days: days down the side, medicine times across. Each box shows given with the time and name, skipped, or no entry. No-entry times are also listed by date, with your notes such as "ate little". With a list like the demo, each dog fits on one page.</p><p>It also counts pills. Type in how many are left and Bothbowls shows the first time you will be short, counting only times still to come. If you log a dose that was due before you counted, it asks whether you counted before or after giving it. Recount the bottle now and then.</p></div></div></section>
<section class="sec cmp"><div class="wrap"><h2>what you might be using now</h2>
<table><thead><tr><th></th><th>Good at</th><th>Where it slips</th></tr></thead><tbody>
{tr('Whiteboard or paper chart','Everyone walks past it',"Somebody forgets to wipe it, and yesterday's tick looks like today's")}
{tr('Phone alarms','Telling you it is time','An alarm you dismissed does not tell the other person anything')}
{tr('Pet care apps','Reminders, and some sync between phones','Often built for all of pet life, so there is more to set up. Some keep sharing or extra pets for paid plans')}
{tr('Bothbowls','Two dogs side by side, one tap, a warning on the second tap','No reminders and no sync. You both have to use the same device')}
</tbody></table></div></section>
<section class="sec"><div class="wrap qa"><h2>before you try it</h2><div>
{q('Can we each use our own phone?','Not yet. The log lives in one browser on one device, so pick a kitchen tablet or an old phone that stays by the food. Two phones would keep two separate logs.','open')}
{q('Will it remind us?','No. It has no alarms or notifications. Keep your phone alarms if you use them.')}
{q('Does it give any advice about medicine?',"No. You copy the name and amount from your vet's label. Bothbowls does not suggest doses, check whether medicines can go together, or say what is wrong with a dog.")}
{q('Where does our data go?','What you log stays in the browser on your device. Export a backup file from the app, because clearing browser data erases the log. The email form on this page is separate: what you type there is sent to us.')}
{q('Does it work for cats?','You can type any two names. We built it around two old dogs, so the words on screen say dog.')}
</div></div></section>
<section class="join" id="join">{img('waiting.webp',768,1024,'The two dogs from behind, sitting side by side and facing a closed cupboard','loading="lazy"')}
<div><h2>tell us about your two</h2><p>We are testing Bothbowls. Leave your email to hear what changes, and tell us what your mornings are like.</p>
<form data-signup data-ok="Thanks. You are on the list.">
<label for="e">Email</label><input id="e" type="email" name="email" required autocomplete="email">
<label for="n">What gets confusing? (optional)</label><textarea id="n" name="note" rows="3"></textarea>
<label class="consent"><input type="checkbox" name="consent" value="1" required><span>I agree to receive email updates about this project from Bluluma Design. I can unsubscribe at any time.</span></label>
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn" type="submit">Send</button>
</form></div></section>
<footer><div>{Lm}<p>Bothbowls is a record, not veterinary advice. For anything about your dog's medicine, ask your vet.</p><p>The dogs and people in the photos are made with AI.</p></div><div><a href="/bothbowls/app">Open the log</a><a href="/bothbowls/app#sheet">Print a vet sheet</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></div></footer>
</div>
<script>
(function(){{var h=document.querySelector('#bl .hero'),d=[].slice.call(document.querySelectorAll('#bl .face img'));
if(!h||!matchMedia('(hover:hover)').matches||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
h.addEventListener('mousemove',function(e){{d.forEach(function(i){{var r=i.parentNode.getBoundingClientRect(),k=Math.max(-1,Math.min(1,(e.clientX-(r.left+r.width/2))/r.width));i.style.setProperty('--r',(k*3.2).toFixed(2)+'deg');i.style.setProperty('--x',(k*16).toFixed(1)+'px')}})}});
h.addEventListener('mouseleave',function(){{d.forEach(function(i){{i.style.setProperty('--r','0deg');i.style.setProperty('--x','0px')}})}})}})();
</script>'''
(D/'index.html').write_text(html)
