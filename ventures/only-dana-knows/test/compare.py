"""Random shops through the real page; every visible answer and count compared with reference.py."""
import json,random,datetime,pathlib,sys
from playwright.sync_api import sync_playwright
from reference import expect
import os
APP=pathlib.Path(os.environ.get('APP') or pathlib.Path(__file__).parent.parent/'app.html').resolve().as_uri()
def days(r,atleast=0):
    while True:
        p=r.choice([.2,.5,.75,1]); d=[r.random()<p for _ in range(7)]
        if sum(d)>=atleast:return d
def case(r,i):
    big=i%100==0
    np_=15 if big else r.choice([0,1,2,3,3,4,5,6]); nj=60 if big else r.choice([0,1,2,3,5,7,9])
    allex=r.random()<.1
    ex=lambda: True if allex else r.random()<.15
    P=[{'id':f'p{i}x{k}','name':f'N{k}'+r.choice(['',' Lee',' <b>',' & "q"']),'days':days(r),'ex':ex()} for k in range(np_)]
    J=[{'id':f'j{i}x{k}','name':f'Job {k}','days':days(r,1),'level':r.choice(['stop','wait']),'howto':r.choice(['','a\n\nb  c','<img src=x onerror=alert(1)>']),'where':r.choice(['','Top shelf']),'ex':ex()} for k in range(nj)]
    pc=r.choice([.15,.35,.6,.9]); S={}
    for p in P:
        for j in J:
            x=r.random()
            if x<pc:S[p['id']+'|'+j['id']]={'s':'can','ex':ex()}
            elif x<pc+.15:S[p['id']+'|'+j['id']]={'s':'learning','ex':ex()}
    date=(datetime.date(2000,1,1)+datetime.timedelta(r.randrange(36890))).isoformat()
    out=[p['id'] for p in P if r.random()<.3]
    return {'app':'only-dana-knows','v':1,'people':P,'jobs':J,'skills':S},date,out
JS=r'''([state,date,out])=>{
 const K='only-dana-knows:v1'; const $=i=>document.getElementById('odk-'+i);
 localStorage.setItem(K,JSON.stringify(state)); window.dispatchEvent(new StorageEvent('storage',{key:K}));
 $('date').value=date; $('date').dispatchEvent(new Event('change'));
 const want=new Set(out);
 for(const id of [...$('ticks').querySelectorAll('input')].map(c=>c.value)){const c=$('ticks').querySelector(`input[value="${id}"]`); if(c.checked!==want.has(id))c.click()}
 const q=(e,s)=>[...e.querySelectorAll(s)], t=e=>e?e.textContent:null;
 const own=h=>h.firstChild.textContent; const rows=l=>q(l,':scope>li').map(li=>[own(li.querySelector('h4')),q(li,'h4>.tag').map(t),q(li,':scope>p').map(t)]);
 const ans=$('answer'), h=q(ans,'h3:not(.day)'), head=s=>t(h.find(x=>x.textContent.startsWith(s)))||null;
 const L=(box,s)=>{const x=box.querySelector(s);return x?rows(x):[]};
 window.dispatchEvent(new Event('beforeprint')); const sheet=q($('sheet'),':scope>*').map(t); window.dispatchEvent(new Event('afterprint'));
 return {sheet, day:t(ans.querySelector('.day')), roll:t(ans.querySelector('.roll')), sum:t(ans.querySelector('.sum')), off:t($('ticks').querySelector('.off')),
  ticks:q($('ticks'),'label').map(l=>[l.querySelector('span').firstChild.textContent,l.querySelector('input').checked]),
  none:L(ans,'ul.none'), one:L(ans,'ul.one'), noneHead:head('Nobody'), oneHead:head('Only one'),
  teach:L($('teach'),'ol'), teachMsg:t($('teach').querySelector(':scope>p:not(.mix)')), only:L($('only'),'ul'), onlyMsg:t($('only').querySelector(':scope>p:not(.mix)')),
  mix:!!ans.querySelector('.mix'), demo:!$('demo').hidden, pcount:t($('pcount')), jcount:t($('jcount')),
  people:q($('people'),':scope>.box').map(b=>[own(b.querySelector('h4')),t(b.querySelector('p'))]),
  jobs:q($('jobs'),':scope>.box').map(b=>[own(b.querySelector('h4')),t(b.querySelector(':scope>p')),t(b.querySelector('summary')),q(b,'select').map(s=>s.value)]),
  mixAll:[!!$('teach').querySelector('.mix'),!!$('only').querySelector('.mix')], bad:!$('bad').hidden, imgs:q(document.getElementById('odk'),'img').length+q($('sheet'),'img').length}
}'''
def main(n):
    r=random.Random(20261229); fails=0; stats=dict(none=0,one=0,teach=0,only=0)
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:(errs.append('dialog '+d.message),d.dismiss())); pg.goto(APP)
        for i in range(n):
            s,date,out=case(r,i); got=pg.evaluate(JS,[s,date,out]); want=expect(s,date,set(out))
            exp_mix=want['mix']
            assert not got.pop('bad'),('bad data',i); assert got.pop('imgs')==0
            mixAll=got.pop('mixAll')
            if mixAll!=[exp_mix,exp_mix]: fails+=1; print('case',i,'mix',mixAll)
            for k in want:
                if got[k]!=want[k]:
                    fails+=1; print('case',i,k,'\n got ',str(got[k])[:400],'\n want',str(want[k])[:400]); break
            for k in ('none','one','teach','only'): stats[k]+=len(want[k])
            if fails>5:break
        b.close()
    print('cases',i+1,'mismatches',fails,'page errors',len(errs),errs[:3],'rows checked',stats)
    sys.exit(1 if fails or errs else 0)
main(int(sys.argv[1]) if len(sys.argv)>1 else 3000)
