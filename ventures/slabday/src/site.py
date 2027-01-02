import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
k=Kit('slabday',[('A','marcellus',400,'Marcellus'),('B','hanken-grotesk',400,'Hanken Grotesk'),('B','hanken-grotesk',700,'Hanken Grotesk'),('C','covered-by-your-grace',400,'Covered By Your Grace')])
css='''
#v .cut{text-shadow:-1px -2px 2px rgba(18,28,38,.62),1px 2px 1px rgba(255,255,255,.3)}
#v .hero{position:relative;overflow:hidden;background:#5B7896 url(/a/slabday/stone-vein-up.webp) 50% 0/cover;color:#F1F0EB;padding:0 0 90px}
#v .rings{position:absolute;left:0;right:0;top:-40px;height:120px;pointer-events:none}
#v .rings i{position:absolute;top:0;width:52px;height:120px;border-radius:52px;background:linear-gradient(90deg,#1d2226,#4a525a 45%,#22282d);box-shadow:0 0 0 11px #F1F0EB,6px 14px 20px 10px rgba(20,30,40,.5)}
#v .rings i:first-child{left:calc(50% - min(20vw,260px))}#v .rings i:last-child{right:calc(50% - min(20vw,260px))}
#v .hero .top{padding-top:30px}
#v .top svg{width:clamp(180px,20vw,250px);height:auto}
#v h1{font-size:clamp(50px,7.4vw,112px);margin-top:84px}
#v h2{font-size:clamp(38px,5vw,74px)}
#v .lead{font-size:23px;max-width:34ch;text-shadow:0 1px 3px rgba(18,28,38,.6)}
#v .calc{margin-top:54px;display:grid;grid-template-columns:330px 1fr;background:#2E343A;box-shadow:inset 0 10px 24px rgba(0,0,0,.7),0 2px 0 rgba(255,255,255,.35);border-radius:14px;padding:34px 38px;gap:20px 56px;align-items:center}
#v .calc label{font-weight:700;display:block;margin-bottom:10px}
#v .calc output{display:block}
#v .calc ol{list-style:none;margin:0;padding:0}
#v .calc li{display:flex;justify-content:space-between;align-items:baseline;gap:16px;padding:7px 0}
#v .calc li span{font-size:19px}
#v .calc li b{font:400 44px/1 'Covered By Your Grace',cursive;white-space:nowrap}
#v .calc .fine{grid-column:1/-1;margin:0;color:#d5dae0;max-width:none}
#v .photo{position:relative;background:#cfc4b2}
#v .photo img{width:100%;height:min(900px,80vw);object-fit:cover;object-position:50% 0}
#v .photo h2{position:absolute;left:35%;top:11%;max-width:8.6em;color:#2E343A;font-size:clamp(28px,4.4vw,66px)}
#v .gap{background:#F1F0EB;padding:90px 0}
#v .days{display:grid;grid-template-columns:repeat(8,1fr);margin:54px 0 20px;min-height:190px}
#v .days div{background:linear-gradient(rgba(38,54,72,.5),rgba(38,54,72,.5)),url(/a/slabday/stone.webp) 0 0/900px;color:#F1F0EB;padding:18px;font:400 24px/1.2 var(--head);text-shadow:0 1px 3px #14202b}
#v .days div small{display:block;font:700 16px/1.3 var(--body);margin-top:6px}
#v .days div:nth-child(5){margin-left:36px}#v .days .no{background:none;color:#2E343A;text-shadow:none;border-top:3px dashed #5B7896;border-bottom:3px dashed #5B7896}
#v .move{background:#2E343A;color:#F1F0EB}
#v .move .wrap{display:grid;grid-template-columns:1fr 420px;gap:80px;align-items:start;padding-top:100px}
#v .move .tag{position:relative;background:#EEE6D3;border-radius:60px 60px 0 0/48px 48px 0 0;padding:110px 24px 0;height:640px;overflow:hidden;box-shadow:0 0 50px rgba(0,0,0,.6)}
#v .move .tag:before{content:"";position:absolute;left:50%;top:28px;width:50px;height:50px;margin-left:-25px;border-radius:50%;background:#2E343A;box-shadow:0 0 0 9px #8d8674}
#v .move .tag img{mix-blend-mode:multiply}
#v .old{background:linear-gradient(90deg,rgba(38,54,72,.15) 20%,rgba(38,54,72,.82) 62%),url(/a/slabday/stone-vein.webp) 50% 50%/cover;color:#F1F0EB;padding:110px 0}
#v .old .wrap{display:flex;flex-direction:column;align-items:flex-end}
#v .old .in{max-width:690px}#v .old h2{font-size:clamp(36px,4.4vw,62px)}
#v .old p{text-shadow:0 1px 3px rgba(18,28,38,.7);font-size:21px}
#v .ask{background:#15181b;color:#F1F0EB;padding:100px 0}
#v .ask h2{margin-bottom:40px}
#v .q{margin:0 0 5px;background:linear-gradient(rgba(38,54,72,.55),rgba(38,54,72,.55)),url(/a/slabday/stone.webp) 0 0/1100px;box-shadow:inset 0 2px 0 rgba(255,255,255,.35),inset 0 -8px 10px rgba(0,0,0,.35);transition:margin .2s}
#v .q:nth-of-type(even){background-color:#d9d7cf;background-image:none;color:#2E343A}
#v .q[open]{margin-left:clamp(0px,4vw,60px);margin-right:calc(-1*clamp(0px,2vw,30px))}
#v .q summary{font:400 27px/1.25 var(--head);padding:18px 26px;list-style:none}
#v .q summary::-webkit-details-marker{display:none}
#v .q p{margin:0;padding:0 26px 26px}
#v .q:nth-of-type(odd){text-shadow:0 1px 3px #14202b}
#v .join{background:#F1F0EB}
#v .join .wrap{display:grid;grid-template-columns:1fr 1fr;gap:70px;padding-top:100px;padding-bottom:100px;align-items:center}
#v .join img{width:100%;height:640px;object-fit:cover;clip-path:polygon(3% 0,100% 2%,97% 97%,62% 100%,0 96%)}
#v footer{background:#2E343A;color:#F1F0EB;padding:54px 0}
#v footer .wrap{display:flex;justify-content:space-between;align-items:center;gap:30px;flex-wrap:wrap}
#v footer svg{width:210px;height:auto}
#v footer nav a{display:inline-flex;min-height:46px;align-items:center;font-weight:700;margin-right:26px}
@media(max-width:820px){
#v h1{margin-top:60px}#v .rings i{width:34px;height:96px}#v .rings i:first-child{left:22%}#v .rings i:last-child{right:22%}
#v .hero .top{padding-top:74px}#v .hero{background-position:70% 0;padding-bottom:50px;background-image:linear-gradient(rgba(38,54,72,.45),rgba(38,54,72,.45)),url(/a/slabday/stone-vein-up.webp)}#v .old{background:linear-gradient(rgba(38,54,72,.72),rgba(38,54,72,.72)),url(/a/slabday/stone-vein.webp) 50% 50%/cover;color:#F1F0EB}
#v .calc{grid-template-columns:minmax(0,1fr);padding:24px 20px}#v .calc li{flex-direction:column;gap:2px}
#v .photo img{height:118vw;object-position:60% 0}#v .photo h2{left:34%;top:8%;font-size:6vw;max-width:41vw}
#v .gap,#v .old,#v .ask{padding:60px 0}
#v .days{grid-template-columns:1fr;min-height:0}#v .days div:nth-child(5){margin:26px 0 0}#v .days div{min-height:68px;display:flex;justify-content:space-between;align-items:center;gap:10px}#v .days .no{border:0;border-left:4px dashed #5B7896}
#v .move .wrap,#v .join .wrap{grid-template-columns:minmax(0,1fr);gap:40px;padding-top:60px}#v .join .wrap{padding-bottom:60px}#v .join img{height:340px}#v .move .tag{height:520px}
}
'''
D=[('Tue','Measured',0),('Wed','No counter',1),('Thu','No counter',1),('Fri','Counter in',0)]
body=f'''<header class="hero"><div class="rings" aria-hidden="true"><i></i><i></i></div><div class="wrap"><div class="top">{k.svg('logo-white.svg','','Slabday')}<a class="btn" href="/slabday/app">Plan a job</a></div>
<h1 class="cut">Know the last<br>day to order.</h1><p class="lead">For one-person kitchen remodelers. Put in the day work starts and count back to the day each thing has to be ordered.</p>
<div class="calc"><div><label for="d">Work starts</label><input type="date" id="d"></div><ol id="o" aria-live="polite"></ol><p class="fine">Example lead times: hood 7 weeks, cabinets 6, appliances 8. Three spare days each. Ask your own supplier for theirs. Holidays are not counted.</p></div></div></header>
<section class="photo">{im(k,'cabinets-no-counter.webp','Blue base cabinets in a half-finished kitchen, open on top with no countertop yet')}<h2>You can&rsquo;t order the counter yet</h2></section>
<section class="gap"><div class="wrap"><p style="margin-top:0;font-size:22px">The cabinets have to be in before anyone can measure. So a counter has no order date weeks ahead. It has a wait instead, and Slabday names the days you will have nothing to work on top of.</p>
<div class="days">{''.join(f'<div class="{"no" if n else ""}">{a}<small>{b}</small></div>' for a,b,n in D)}{''.join(f'<div class="{"no" if n else ""}">{a}<small>{b}</small></div>' for a,b,n in [('Fri','Measured',0),('Sat',' ',1),('Sun',' ',1),('Mon','Counter in',0)])}</div>
<p class="fine">Both examples use the same 3 calendar days after measuring. Measure on Tuesday and two working days sit empty. Measure on Friday and the weekend does the waiting.</p></div></section>
<section class="move"><div class="wrap"><div><h2>The start moves. So does everything else.</h2><p>Change one start date and see the old and new order-by day for every item before you accept it. You can undo it.</p><p>The top of the page lists what to order or measure this week, across all your jobs.</p><p>If you missed the day, it says how late you are and when the item would land if you ordered today.</p><p><a class="btn" href="/slabday/app">See the example jobs</a></p></div><div class="tag">{im(k,'app-week.webp','Slabday list of things to order this week for made-up example jobs')}</div></div></section>
<section class="old"><div class="wrap"><div class="in"><h2 class="cut">One job: the order date</h2><p>Full remodeling software also does quotes, invoices and crews. A calendar holds dates but does not count back when one of them moves.</p><p>Slabday only does the counting. It sends no reminders, so open it on Monday with your coffee.</p></div></div></section>
<section class="ask"><div class="wrap"><h2>Before you plan a job</h2>{faq([("Where do the lead times come from?","From you. Ask your supplier and type what they say. Slabday does not check or supply lead times."),("Does it count holidays?","No. Work days are Monday to Friday, every week. Move the date yourself around a holiday."),("What is the 3-day cushion?","Three calendar days kept free before you need the item. You can change it. If the order day lands on a weekend, it moves back to Friday."),("Will it remind me?","No. There are no notifications. Open it and read the list for this week."),("Where is my data?","In this browser on this device. There is no account and no sync. Export a backup file to keep a copy.")])}</div></section>
<section class="join" id="join"><div class="wrap">{im(k,'wet-edge.webp','A wet dark stone counter edge with a white crayon line along it')}<div><h2>Do you run kitchen jobs alone?</h2><p>We are testing this. Leave your email to hear what changes.</p>{form('What do you always wait for? (optional)')}</div></div></section>
<footer><div class="wrap"><div>{k.svg('logo-white.svg')}<p class="fine">The photos are made with AI.</p></div><nav><a href="/slabday/app">Plan a job</a><a href="#join">Send us a note</a><a href="#top">Back to the top</a></nav></div></footer>'''
js='''var d=document.getElementById('d'),o=document.getElementById('o'),I=[['Range hood',10,49],['Cabinets',8,42],['Appliances',12,56]],W=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'],M=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
function add(x,n){return new Date(x.getFullYear(),x.getMonth(),x.getDate()+n)}
function iso(x){return x.getFullYear()+'-'+('0'+(x.getMonth()+1)).slice(-2)+'-'+('0'+x.getDate()).slice(-2)}
function draw(){var p=d.value.split('-'),s=new Date(+p[0],p[1]-1,+p[2]);o.textContent='';
function row(a,b){var l=document.createElement('li'),x=document.createElement('span'),y=document.createElement('b');x.textContent=a;y.textContent=b;l.appendChild(x);l.appendChild(y);o.appendChild(l)}
if(isNaN(s)){row('Pick a start date.','');return}if(s.getDay()%6===0){row('Work days are Monday to Friday. Pick a weekday.','');return}
I.forEach(function(i){var n=1,x=s;while(n<i[1]){x=add(x,1);if(x.getDay()%6)n++}x=add(x,-3-i[2]);while(x.getDay()%6===0)x=add(x,-1);row('Order the '+i[0].toLowerCase()+' by',W[x.getDay()]+' '+M[x.getMonth()]+' '+x.getDate())})}
var t=add(new Date(),70);while(t.getDay()!==1)t=add(t,1);d.value=iso(t);d.addEventListener('input',draw);draw()'''
site(k,'Marcellus&family=Hanken+Grotesk:wght@400;700&family=Covered+By+Your+Grace',"--ink:#2E343A;--bg:#F1F0EB;--bar:#F1F0EB;--head:Marcellus,Georgia,serif;--hl:1.08;--body:'Hanken Grotesk',Verdana,sans-serif;--r:6px;--btn:#F1F0EB;--btnt:#2E343A",css.replace("#v .join{background:#F1F0EB}","#v .join{background:#F1F0EB;--btn:#2E343A;--btnt:#F1F0EB}"),body,js)
if __name__=='__main__':
    def act(pg): pg.fill('#d','2027-02-15');return pg.inner_text('#o').replace('\n',' | ')
    print(k.preview(act=act))
