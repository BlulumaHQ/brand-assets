import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('dotted-rest',[('A','golos-text',900,'Golos Text'),('B','golos-text',400,'Golos Text'),('B','golos-text',700,'Golos Text')])
LN='repeating-linear-gradient(180deg,transparent 0 calc(var(--g) - 4px),#0B4F5C calc(var(--g) - 4px) var(--g))'
css=f'''
#v .hero{{padding:28px 0 90px}}
#v .top svg{{width:clamp(190px,20vw,260px);height:auto}}
#v h1{{font-size:clamp(46px,7.6vw,118px);margin-top:54px}}
#v h2{{font-size:clamp(36px,5vw,76px)}}
#v .lead{{font-size:23px;max-width:40ch}}
#v .score{{--g:88px;position:relative;margin-top:56px;height:calc(var(--g)*5);background:{LN}}}
#v .score .wrap{{position:relative;height:100%;display:grid;grid-template-columns:repeat(5,1fr) 1.9fr;padding-top:0;padding-bottom:0}}
#v .nt{{position:relative;border:0;background:none;padding:0;cursor:pointer;height:100%}}
#v .nt span{{position:absolute;left:50%;width:calc(var(--g)*1.42);height:calc(var(--g)*1.42);margin-left:calc(var(--g)*-.71);top:calc(var(--g)*var(--p));border-radius:50%;background:#0B4F5C;color:#F6E7A8;font:900 40px/1.05 var(--head);display:flex;flex-direction:column;align-items:center;justify-content:center;transition:transform .3s cubic-bezier(.3,1.6,.5,1)}}
#v .nt small{{font:700 16px/1 var(--body)}}
#v .nt img{{position:absolute;left:50%;width:calc(var(--g)*1.9);margin-left:calc(var(--g)*-.95);bottom:0;transform:translateY(30px) scale(0);transform-origin:50% 100%;transition:transform .35s cubic-bezier(.3,1.5,.5,1)}}
#v .nt[aria-pressed=true] span{{transform:scale(0)}}
#v .nt[aria-pressed=true] img{{transform:none}}
#v .nt em{{position:absolute;left:0;right:0;top:calc(100% + 8px);font:700 17px/1.2 var(--body);color:#0B4F5C;text-align:center}}
#v .nt:hover span{{transform:translateY(-8px)}}#v .nt[aria-pressed=true]:hover span{{transform:scale(0)}}
#v .end{{border-left:5px solid #0B4F5C;box-shadow:inset 9px 0 0 #F6E7A8,inset 23px 0 0 #0B4F5C;padding-left:46px;display:flex;flex-direction:column;justify-content:center}}
#v .end b{{font:900 clamp(60px,7.6vw,118px)/1 var(--head);letter-spacing:-.04em;background:#F6E7A8;align-self:flex-start;padding-right:14px}}
#v .end i{{font-style:normal;font-weight:700;background:#F6E7A8;align-self:flex-start;padding:4px 14px 4px 0}}
#v .hint{{margin-top:58px}}
#v .full{{position:relative}}
#v .full img{{width:100%;height:min(860px,100vw);object-fit:cover;object-position:50% 70%}}
#v .full h2{{position:absolute;right:5%;top:24%;max-width:5.4em;color:#0B4F5C}}
#v .next{{background:#0B4F5C;color:#F6E7A8;padding:110px 0}}
#v .rows{{margin:50px 0 0}}
#v .rows div{{display:flex;justify-content:space-between;align-items:baseline;gap:20px;border-top:3px solid #F6E7A8;padding:20px 0;font-size:22px}}
#v .rows dt{{max-width:30em}}#v .rows dd{{margin:0;font:900 clamp(30px,3.6vw,54px)/1 var(--head);white-space:nowrap}}
#v .rows .sum{{border-top-width:9px;color:#F2C84B}}
#v .made{{background:#FDFBF3;padding:110px 0}}
#v .made .wrap{{display:grid;grid-template-columns:1fr 1.05fr;gap:70px;align-items:center}}
#v .made .sheet{{border:6px solid #0B4F5C;padding:22px;background:#FFFCF5}}
#v .ask{{padding:110px 0}}
#v .ask h2{{margin-bottom:40px}}
#v .q{{border-top:4px solid #0B4F5C}}#v .q:last-child{{border-bottom:4px solid #0B4F5C}}
#v .q summary{{font:900 26px/1.25 var(--head);padding:22px 0;list-style:none;display:flex;justify-content:space-between;gap:20px;align-items:center}}
#v .q summary::-webkit-details-marker{{display:none}}
#v .q summary:after{{content:"";width:26px;height:26px;border-radius:50%;background:#0B4F5C;flex:none;transition:transform .2s}}
#v .q[open] summary:after{{transform:translateY(12px) scale(1.25);background:#F2C84B;box-shadow:inset 0 0 0 4px #0B4F5C}}
#v .q p{{margin:0;padding:0 60px 28px 0}}
#v .join{{display:grid;grid-template-columns:1fr 1.1fr;background:#F2C84B}}
#v .join img{{width:100%;height:100%;object-fit:cover;object-position:50% 80%}}
#v .join>div{{padding:90px clamp(28px,6vw,96px)}}
#v footer{{background:#0B4F5C;color:#F6E7A8;padding:60px 0}}
#v footer .wrap{{display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap}}
#v footer svg{{width:230px;height:auto}}
#v footer nav a{{display:inline-flex;min-height:46px;align-items:center;font-weight:700;margin-right:26px}}
@media(max-width:820px){{
#v .hero{{padding:20px 0 50px}}#v h1{{margin-top:34px;font-size:12.2vw}}
#v .score{{--g:56px;margin-top:36px;margin-bottom:150px}}#v .score .wrap{{grid-template-columns:repeat(5,1fr);padding:0 6px}}
#v .nt span{{width:58px;height:58px;margin-left:-29px;font-size:23px}}#v .nt small{{font-size:16px;display:none}}#v .nt img{{width:88px;margin-left:-44px}}#v .nt em{{font-size:16px}}
#v .end{{position:absolute;left:20px;right:20px;top:calc(100% + 42px);border:0;box-shadow:none;padding:0;flex-direction:row;justify-content:space-between;align-items:center}}#v .end b,#v .end i{{align-self:center}}
#v .hint{{margin-top:20px}}
#v .full img{{height:120vw;object-position:60% 60%}}#v .full h2{{right:3%;top:20%;font-size:8.4vw;max-width:4.6em}}
#v .next,#v .made,#v .ask{{padding:64px 0}}#v .rows div{{font-size:18px}}
#v .made .wrap,#v .join{{grid-template-columns:minmax(0,1fr);gap:36px}}#v .join{{gap:0}}#v .join img{{height:330px}}#v .join>div{{padding:54px 20px}}#v .made .sheet{{padding:10px}}#v .q p{{padding-right:0}}#v .q summary{{font-size:21px}}
}}
'''
N=[(1,2.79),(8,2.29),(15,1.79),(22,1.29),(29,.79)]
ns=''.join(f'<button class="nt" type="button" aria-pressed="{"true" if d==29 else "false"}" aria-label="Monday {d} March" style="--p:{p}"><span>{d}<small>Mon</small></span><img src="/a/dotted-rest/bird.webp" width="607" height="530" alt=""><em>{"rest" if d==29 else "$40"}</em></button>' for d,p in N)
body=f'''<header class="hero"><div class="wrap"><div class="top">{k.svg('logo.svg','','Dotted Rest')}<a class="btn" href="/dotted-rest/app">Open the month</a></div>
<h1>Bill the lessons,<br>not the rests.</h1><p class="lead">For private music teachers who bill by the lesson. See what each family owes this month, after days off and credits.</p></div>
<div class="score"><div class="wrap">{ns}<div class="end" aria-live="polite"><i id="cnt"></i><b id="amt"></b></div></div></div>
<div class="wrap"><p class="hint">An example: one student, $40 a lesson, March 2027. It has five Mondays. Tap a lesson to make it a rest.</p></div></header>
<section class="full">{im(k,'asleep-on-the-stand.webp','A small blue and yellow bird asleep on a music stand beside a blank sheet')}<h2>Moved lesson. Same price.</h2></section>
<section class="next"><div class="wrap"><h2>A sent bill stays as you sent it</h2><p>You mark a March lesson as absent with credit after the March bill has gone out. The March bill does not change. April shows the change on its own line, with the reason.</p><dl class="rows"><div><dt>April lessons, at the new $45 rate</dt><dd>$180.00</dd></div><div><dt>Monday 15 March, now credited</dt><dd>&minus;$40.00</dd></div><div><dt>Still owed from March</dt><dd>$20.00</dd></div><div class="sum"><dt>April bill (example)</dt><dd>$160.00</dd></div></dl></div></section>
<section class="made"><div class="wrap"><div><h2>One bill for each family</h2><p>Two children, two weekly times, two prices: one amount, with every date behind it.</p><p>Months with five of the same weekday are pointed out, so you can warn parents before the bill arrives.</p><p>Copy the statement or print it. Dotted Rest sends nothing to families. You do.</p></div><div class="sheet">{im(k,'app-statement.webp','A made-up family bill for March 2027 with lessons, a change and the amount due')}</div></div></section>
<section class="ask"><div class="wrap"><h2>Before the first of the month</h2>{faq([("Does it work for a flat monthly fee?","No. It bills by the lesson. Flat fees, packages and discounts are not covered."),("What if a student is away?","You choose for each lesson: absent with credit, absent without credit, cancelled by you, or moved to another date."),("Does moving a lesson change the bill?","No. It keeps its price and counts in the month it was first planned for."),("Can parents pay through it?","No. It takes no payments and sends no reminders. You write down what you were paid, including part payments."),("Does it work out tax?","No. It adds up lessons and payments. It is not tax or accounting advice."),("Where is my data?","In this browser on this device. There is no account. Export a backup, because clearing the browser erases it.")])}</div></section>
<section class="join" id="join">{im(k,'empty-bench.webp','An empty teal velvet piano bench beside an upright piano')}<div><h2>Do you teach from home?</h2><p>We are testing this. Leave your email to hear what changes.</p>{form('How do you make your bills today? (optional)')}</div></section>
<footer><div class="wrap"><div>{k.svg('logo-white.svg')}<p class="fine">The photos are made with AI.</p></div><nav><a href="/dotted-rest/app">Open the month</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></nav></div></footer>'''
js='''var n=[].slice.call(document.querySelectorAll('#v .nt')),a=document.getElementById('amt'),c=document.getElementById('cnt');
function draw(){var k=n.filter(function(x){return x.getAttribute('aria-pressed')!=='true'}).length;a.textContent='$'+k*40;c.textContent=k+(k===1?' lesson':' lessons')}
n.forEach(function(x){x.addEventListener('click',function(){var r=x.getAttribute('aria-pressed')!=='true';x.setAttribute('aria-pressed',r);x.querySelector('em').textContent=r?'rest':'$40';draw()})});draw()'''
site(k,'Golos+Text:wght@400;700;900',"--ink:#0B4F5C;--bg:#F6E7A8;--bar:#F6E7A8;--head:'Golos Text','Arial Black',sans-serif;--hw:900;--hl:1.04;--ht:-.025em;--body:'Golos Text',Verdana,sans-serif;--r:0;--btnt:#F6E7A8",css,body,js)
if __name__=='__main__':
    def act(pg): r=pg.inner_text('.end');pg.click('.nt:nth-child(2)');pg.wait_for_timeout(600);return r+'>'+pg.inner_text('.end')
    print(k.preview(act=act))
