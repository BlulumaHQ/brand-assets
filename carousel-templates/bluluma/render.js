const {chromium}=require('playwright');const fs=require('fs');const D=require('./data.js');
const R=require('path').resolve(__dirname,'..');
const pick=['zh','en'].filter(l=>!process.argv[2]||process.argv[2].includes(l));
const ph=t=>t?t.split('|').map(x=>x).join('|'):'';
const css=`
@import url('../node_modules/@fontsource/instrument-serif/400.css');@import url('../node_modules/@fontsource/instrument-serif/400-italic.css');
@import url('../node_modules/@fontsource/noto-serif-tc/700.css');@import url('../node_modules/@fontsource/noto-serif-tc/900.css');
@import url('../node_modules/@fontsource/noto-sans-tc/400.css');@import url('../node_modules/@fontsource/noto-sans-tc/700.css');
@import url('../node_modules/@fontsource/inter/400.css');@import url('../node_modules/@fontsource/inter/600.css');
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;background:#0E1220;color:#fff;overflow:hidden;position:relative;-webkit-font-smoothing:antialiased}
.ph{position:absolute;inset:0 0 auto 0;height:800px;overflow:hidden;background:#1C2748}
.ph img{width:100%;height:100%;object-fit:cover;filter:saturate(.68) contrast(1.16) brightness(var(--b,.68))}
.ph i{position:absolute;inset:0;background:#22397a;mix-blend-mode:soft-light;opacity:.5}
.ph b{position:absolute;inset:0;background:linear-gradient(180deg,rgba(14,18,32,.86) 0,rgba(14,18,32,.62) 12%,rgba(14,18,32,.06) 25%,rgba(14,18,32,0) 40%,rgba(14,18,32,.72) 74%,#0E1220 99%)}
.top{position:absolute;left:84px;right:84px;top:66px;display:flex;align-items:center;justify-content:space-between;height:74px}
.who{display:flex;align-items:center;gap:26px}.who img{height:82px;display:block}.who span{border-left:1px solid rgba(255,255,255,.45);padding-left:26px;font-size:28px;line-height:44px}
.pg{font-size:28px;font-variant-numeric:tabular-nums;letter-spacing:.02em}
.main{position:absolute;left:84px;right:84px;bottom:138px}
.lab{display:flex;align-items:flex-end;gap:26px;margin-bottom:14px}
.num{font:italic 400 168px/.82 'Instrument Serif';color:#D7F25C;letter-spacing:-.03em;padding-right:8px}
.lab p{font-size:36px;font-weight:600;line-height:1.2;padding-bottom:4px}
h1{font-weight:400;text-wrap:balance}h1 em{font-style:normal;color:#D7F25C}
.rule{width:132px;height:6px;background:#D7F25C;margin:28px 0 24px}
.sub{font-weight:600;color:#D7F25C;text-wrap:balance}
.body{color:#DDE2EE;text-wrap:balance;margin-top:16px}
.item .main{display:flex;flex-direction:column;align-items:stretch}.item.en .main{top:504px}.item.zh .main{top:518px}.item .step{margin-top:auto!important}
.p09.en h1{font-size:94px;white-space:nowrap;line-height:1.05}.p12 .num{padding-left:10px}.cta li span{text-wrap:balance}.grp{font-size:34px;font-weight:700;color:#D7F25C;margin-top:26px}.grp+.cats{margin-top:14px}
.p01{--b:1.25}.p03{--b:1.0}.p07{--b:1.0}.p10{--b:.95}.p11{--b:.85}.p12{--b:.88}.p05{--b:.74}.p06{--b:.78}.p13{--b:.82}
.step{display:flex;align-items:stretch;background:#1C2748;margin-top:32px;min-height:142px}
.step b{background:#D7F25C;color:#0E1220;display:flex;align-items:center;justify-content:center;flex:none;width:176px;font-size:34px;font-weight:700;line-height:1.15;text-align:center}
.step p{padding:20px 30px;font-size:36px;line-height:1.36;align-self:center;text-wrap:balance}
.foot{position:absolute;left:84px;right:84px;bottom:62px;display:flex;justify-content:space-between;align-items:center;font-size:30px;line-height:40px;color:#C3CADB}
.foot .sw{display:flex;align-items:center;gap:16px;color:#fff}
.w{display:inline-block}
/* en */
.en{font-family:Inter}.en h1{font-family:'Instrument Serif';font-size:104px;line-height:.98;letter-spacing:-.015em}.en h1 em{font-style:italic}
.en .sub{font-size:42px;line-height:1.24;letter-spacing:-.01em}.en .body{font-size:36px;line-height:1.42}
/* zh */
.zh{font-family:Inter,'Noto Sans TC'}.zh h1{font-family:'Instrument Serif','Noto Serif TC';font-weight:900;font-size:104px;line-height:1.16}
.zh .num{font-size:168px}.zh .sub{font-size:48px;font-weight:700;line-height:1.32}.zh .body{font-size:38px;line-height:1.52}.zh .lab p,.zh .who span{font-weight:700}.zh .who span{font-weight:400}
.zh .step p{font-size:38px}
.cover .ph,.cta .ph{height:1120px}
.cover .ph b{background:linear-gradient(180deg,rgba(14,18,32,.8) 0,rgba(14,18,32,0) 18%,rgba(14,18,32,0) 36%,rgba(14,18,32,.82) 72%,#0E1220 100%)}
.cover.en h1{font-size:178px;line-height:.9}.cover.zh h1{font-size:136px;line-height:1.16}
.cover .tag,.cta .tag,.why .tag{display:inline-block;font-size:34px;font-weight:700;line-height:1.3;margin-bottom:26px}
.cover .tag{background:#D7F25C;color:#0E1220;padding:12px 22px}
.cover .sub{color:#fff;font-size:44px}.cover .rule{margin:36px 0 26px}
.why .ph{height:660px}.why .tag{color:#D7F25C;margin-bottom:18px}.why.en h1{font-size:108px}.why.zh h1{font-size:84px;line-height:1.24}
.why .body{margin-top:0}.cats{display:grid;grid-template-columns:repeat(3,1fr);margin-top:34px;border-top:2px solid rgba(255,255,255,.35)}
.cats div{padding:22px 0 0;font-family:'Instrument Serif','Noto Serif TC';font-size:46px;line-height:1.2}.zh .cats div{font-size:38px;font-weight:700}
.cats div+div{border-left:1px solid rgba(255,255,255,.25);padding-left:28px}
.cta .ph{height:760px}.cta .tag{color:#fff;margin-bottom:12px}.cta.en h1{font-size:150px;line-height:.92}.cta.zh h1{font-size:128px}.cta .rule{margin:26px 0 20px}
.cta ul{list-style:none;padding:0;margin-top:18px}.cta li{display:flex;gap:22px;font-size:37px;line-height:1.36;padding:13px 0}.cta li svg{flex:none;margin-top:6px}.zh.cta li{font-size:38px}
.cta .foot .k{background:#D7F25C;color:#0E1220;font-weight:700;padding:14px 26px;font-size:34px;line-height:1.25}
.cta .main{bottom:176px}.cta .foot{bottom:74px}
`;
const ck=`<svg width="38" height="38" viewBox="0 0 38 38" fill="none" stroke="#D7F25C" stroke-width="5"><path d="M5 20l9 10L33 8"/></svg>`;
const ar=`<svg width="54" height="24" viewBox="0 0 54 24" fill="none" stroke="#D7F25C" stroke-width="4"><path d="M0 12h49M39 2l11 10-11 10"/></svg>`;
function t(x,l){ if(!x)return''; if(l=='en')return x; return x.replace(/<em>(.*?)<\/em>/g,(m,a)=>'\u0001'+a+'\u0002').split('|').map(s=>`<span class="w">${s.replace(/ $/,'&nbsp;')}</span>`).join('').replace(/\u0001/g,'<em>').replace(/\u0002/g,'</em>')}
function page(d,i,l){const T=x=>t(x,l),k=d.k||'item';const p=String(i+1).padStart(2,'0');
 let m='';
 if(k=='cover')m=`<div class="tag">${T(d.label)}</div><h1>${T(d.h)}</h1><div class="rule"></div><p class="sub">${T(d.s)}</p>`;
 else if(k=='why')m=`<div class="tag">${T(d.label)}</div><h1>${T(d.h)}</h1><div class="rule"></div><p class="body">${T(d.b)}</p><p class="grp">${d.cl}</p><div class="cats">${d.cats.map(c=>`<div>${c}</div>`).join('')}</div>`;
 else if(k=='cta')m=`<div class="tag">${T(d.label)}</div><h1>${T(d.h)}</h1><div class="rule"></div><p class="sub">${T(d.s)}</p><ul>${d.list.map(c=>`<li>${ck}<span>${T(c)}</span></li>`).join('')}</ul>`;
 else m=`<div class="lab"><span class="num">${d.n}</span><p>${T(d.label)}</p></div><h1>${T(d.h)}</h1><div class="rule"></div><p class="sub">${T(d.s)}</p><p class="body">${T(d.b)}</p><div class="step"><b>${l=='en'?'First<br>step':'第一步'}</b><p>${T(d.f)}</p></div>`;
 const foot=k=='cta'?`<span>Bluluma Design</span><span class="k">${d.end}</span>`:`<span>Bluluma Design</span><span class="sw">${l=='en'?'Swipe':'往左滑'}${ar}</span>`;
 return `<!doctype html><html lang="${l=='en'?'en':'zh-Hant-TW'}"><meta charset="utf-8"><style>${css}</style><body class="${l} ${k} p${p}"><div class="ph"><img src="../photos/${p}.webp" style="object-position:${D.pos[i]}"><i></i><b></b></div><div class="top"><div class="who"><img src="logo-white.svg"><span>Sony Lin</span></div><div class="pg">${p}/13</div></div><div class="main">${m}</div><div class="foot">${foot}</div></body></html>`}
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
for(const l of pick){fs.mkdirSync(`${R}/out/${l}`,{recursive:true});for(let i=0;i<13;i++){const p=String(i+1).padStart(2,'0');const f=`${R}/src/_p.html`;fs.writeFileSync(f,page(D[l][i],i,l));await pg.goto('file://'+f,{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);
const r=await pg.evaluate(()=>{const m=document.querySelector('.main').getBoundingClientRect();const o=[...document.querySelectorAll('.main *,.foot *')].filter(e=>{const q=e.getBoundingClientRect();return q.right>998||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!='inline'}).map(e=>e.className||e.tagName);
const lines={};for(const s of ['h1','.sub','.body','.step p','li>span']){lines[s]=[...document.querySelectorAll(s)].map(e=>{const R=document.createRange();const L={};const w=document.createTreeWalker(e,4);let n;while(n=w.nextNode())for(let c=0;c<n.length;c++){R.setStart(n,c);R.setEnd(n,c+1);const q=R.getBoundingClientRect();if(q.width){const y=Math.round(q.bottom/24);L[y]=(L[y]||'')+n.data[c]}}return Object.values(L).join(' / ')}).join(' ; ')}
return {top:Math.round(m.top),o,lines,bad:[...document.fonts].filter(f=>f.status=='error').length}});
console.log(l,p,r.top,r.o.join(','),r.bad||'',JSON.stringify(r.lines));
await pg.screenshot({path:`${R}/out/${l}/${p}.jpg`,type:'jpeg',quality:88})}}
await b.close()})()
