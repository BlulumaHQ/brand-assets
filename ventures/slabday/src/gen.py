import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
S,W_,K='#5B7896','#F1F0EB','#2E343A'
k=Kit('slabday',[('A','marcellus',400,'Marcellus'),('B','hanken-grotesk',400,'Hanken Grotesk'),('B','hanken-grotesk',700,'Hanken Grotesk'),('C','covered-by-your-grace',400,'Covered By Your Grace')],K,S)
CUT='text-shadow:-1px -3px 2px rgba(18,28,38,.62),1px 2px 1px rgba(255,255,255,.34);'
def t(s,l,y,w,z,c=W_,x=CUT,d='',tag='div',f='A',lh=1.06): return f'<{tag} class="a" {d} style="left:{l}px;top:{y}px;width:{w}px;font:400 {z}px/{lh} {f};color:{c};{x}">{s}</{tag}>'
def cr(s,l,y,w,z,c=W_,rot=0,x=''): return t(s,l,y,w,z,c,f'transform:rotate({rot}deg);filter:url(#wax);{x}',f='C',lh=1)
WAX='<svg width="0" height="0" class="a"><filter id="wax" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="3" result="n"/><feColorMatrix in="n" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 -7 5" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter></svg>'
def ph(n,w,l,y,x=''): return f'<img class="a" src="{n}" alt="" style="width:{w}px;left:{l}px;top:{y}px;max-width:none;{x}">'
def ring(x,w=62,h=150): return f'<div class="a" style="left:{x}px;top:-50px;width:{w}px;height:{h}px;border-radius:{w}px;background:linear-gradient(90deg,#1d2226,#4a525a 45%,#22282d);box-shadow:0 0 0 {w*.22}px rgba(241,240,235,.95),6px 16px 22px {w*.2}px rgba(20,30,40,.5)"></div>'
def line(d,wd=12,c=W_): return f'<svg class="a" style="left:0;top:0;filter:url(#wax)" width="1080" height="1350"><path d="{d}" fill="none" stroke="{c}" stroke-width="{wd}" stroke-linecap="round"/></svg>'
if 'img' in sys.argv:
    for a,b in(('s_cabs','cabinets-no-counter'),('s_edges','slab-edges'),('s_offcut','offcuts'),('s_edge','wet-edge'),('s_tag','tag')): k.webp(a+'.jpg',b+'.webp')
    a=cv2.imread(str(k.ph/'s_tex.jpg'));k.webp(None,'stone-vein.webp',88,im=cv2.resize(a,(1536,1152),interpolation=3));k.webp(None,'stone-vein-up.webp',88,im=cv2.resize(a[::-1],(1536,1152),interpolation=3))
    b=cv2.imread(str(k.ph/'s_slab.jpg'))[165:775,80:640];k.webp(None,'stone.webp',88,im=cv2.resize(b,None,fx=2,fy=2,interpolation=3))
    def f(pg):
        pg.screenshot(path=str(k.d/'src/wk.png'),full_page=True);h=pg.locator('h2').filter(has_text='Order this week').bounding_box();return h
    (h,e)=k.app(f,390,900,at='2027-01-04T09:00:00-08:00');print(h,e);im_=cv2.imread(str(k.d/'src/wk.png'));y=int(h['y']*2-24)
    crop=im_[y:y+1500,int(h['x']*2-22):int(h['x']*2-22)+640];cv2.imwrite(str(k.d/'src/week.png'),crop);k.webp(None,'app-week.webp',92,im=crop)
    wl,mo,lg,mk,sw_=k.art('logo-white.svg'),k.art('logo-mono.svg'),k.art('logo.svg'),k.art('mark-white.svg'),k.art('logo-stacked-white.svg')
    s=k.scene('s_slab.jpg');k.save(k.ink_on(s,k.warp(s,sw_,c=(390,455),w=262),'emboss',.9,W_),'scene-1.jpg')
    s=k.scene('s_tile.jpg');k.save(k.ink_on(s,k.warp(s,sw_,c=(408,514),w=184),'emboss',.85,W_),'scene-2.jpg')
    s=k.scene('s_tag.jpg');k.save(k.ink_on(s,k.warp(s,k.art('logo-stacked.svg'),c=(379,520),w=150),'stamp',.95),'scene-3.jpg')
    s=k.scene('s_offcut.jpg');k.save(k.ink_on(s,k.warp(s,wl,c=(395,500),w=440,rot=-3),'chalk',.95),'scene-4.jpg')
    k.save(k.scene('s_edge.jpg'),'scene-5.jpg')
    s=k.scene('s_tag.jpg');a=np.clip(crop.astype(np.float32)/np.array([244,249,248],np.float32),0,1);a=np.dstack([a,np.ones(a.shape[:2],np.float32)])[:1500];L=k.warp(s,a,[(238,150),(520,150),(518,786),(237,786)])
    k.save(s*(1-L[...,3:])+s*L[...,:3]*L[...,3:],'tag-app.jpg')
def strips(w,h,it):
    o=''
    for n,l,wd,pos,z in it: o+=f'<div class="a" style="left:{l}px;top:0;width:{wd}px;height:{h}px;background:url(../{n}) {pos}/{z};box-shadow:inset -10px 0 14px rgba(0,0,0,.35),inset 4px 0 0 rgba(255,255,255,.3),0 0 20px #000"></div>'
    return o
def wall(n,out,w,h,it): k.w(n,k.page(w,h,strips(w,h,it),'#15181b').replace('fonts/','../fonts/'));k.shot(n,out,w,h)
wall('src/wall.html','wall.jpg',1080,1350,[('scene-3.jpg',-14,206,'49% 50%','auto 1400px'),('scene-1.jpg',206,452,'50% 30%','auto 1390px'),('scene-5.jpg',672,92,'52% 50%','auto 1390px'),('scene-2.jpg',778,314,'54% 50%','auto 1400px')])
wall('src/wallw.html','wall-wide.jpg',1640,924,[('scene-3.jpg',-14,260,'49% 50%','auto 1000px'),('scene-1.jpg',260,520,'50% 40%','auto 1000px'),('scene-5.jpg',794,110,'52% 50%','auto 960px'),('scene-2.jpg',918,330,'54% 50%','auto 960px'),('scene-4.jpg',1262,400,'52% 50%','auto 980px')])
k.w('cover.html',k.page(1640,924,ph('stone-vein-up.webp',2000,-100,0)+ring(330)+ring(1248)+t('Know the last<br>day to order.',208,222,800,112,d='data-t="headline"',tag='h1')+t('For one-person kitchen remodelers.',210,486,640,40,d='data-t="sub"',f='B',x='text-shadow:0 1px 2px rgba(18,28,38,.5)')))
k.w('og.html',k.page(1200,630,ph('stone-vein-up.webp',1500,0,0)+ring(900,52,120)+ring(1060,52,120)+k.lg('logo-white.svg',56,52,300)+t('Know the last<br>day to order.',56,200,760,104)))
k.w('post-1.html',k.page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
k.w('post-2.html',k.page(1080,1350,ph('cabinets-no-counter.webp',1080,0,0)+t('Nothing<br>to measure<br>yet.',352,112,500,82,K,'')))
k.w('post-3.html',k.page(1080,1350,WAX+ph('slab-edges.webp',1080,0,0)+''.join(f'<div class="a" style="left:{x-400}px;top:{y-60}px;width:800px;height:120px;transform:rotate(-90deg);font:400 {z}px/120px C;color:{c};text-align:center;filter:url(#wax)">{s}</div>' for s,x,y,z,c in(('Cabinets',169,760,128,W_),('Counter',347,640,128,K),('Sink',489,860,92,W_),('Range hood',640,700,128,K),('Tile',787,560,128,W_),('Doors',921,840,110,K)))))
k.w('post-4.html',k.page(1080,1350,WAX+ph('stone.webp',1260,-60,-10)+ring(260,84,200)+ring(736,84,200)+t('Day 1',80,430,920,368,lh=1)+line('M70 690 C 300 600 560 660 780 590 S 980 600 1016 560',20)+cr('Thursday',350,880,640,200,rot=-5)))
def wk(y,a,b,n,ln): return t(a,84,y,300,140)+t(b,690,y,300,140)+line(f'M360 {y+88} C 450 {y+70} 560 {y+102} 660 {y+84} M622 {y+54} L 664 {y+84} L 626 {y+118}',11)+cr(n,345,y+118,340,76,rot=-3,x='text-align:center')
k.w('post-5.html',k.page(1080,1350,WAX+ph('stone-vein.webp',1900,-420,-60)+t('Same three days.',84,112,920,104)+wk(560,'Tue','Fri','2 idle days',3)+wk(880,'Fri','Mon','none',1)+t('Example: counter ready 3 calendar days after measuring',86,1190,920,32,f='B',x='text-shadow:0 1px 3px #14202b')))
k.w('post-6.html',k.page(1080,1350,ph('tag-app.jpg',1620,-262,-140)))
k.w('post-7.html',k.page(1080,1350,WAX+ph('offcuts.webp',1080,0,0)+cr('Which day?',170,620,760,188,rot=-3,x='text-align:center')))
sw=lambda y,n,h,c,i:f'<div class="a" style="left:1180px;top:{y}px;width:420px;height:200px;background:{c};color:{i};font:700 20px/1.4 B;padding:24px">{n}<br>{h}</div>'
k.w('brand.html',k.page(1600,1200,WAX+ph('stone-vein.webp',1600,-420,0)+ring(250,76,190)+ring(820,76,190)+f'<div class="a" style="left:0;top:800px;width:1180px;height:400px;background:{W_}"></div>'+k.lg('logo.svg',80,900,600)+k.lg('mark-mono.svg',790,880,150)+k.lg('mark.svg',980,880,150)+t('A calendar cut from stone. The white vein is the cut.',82,1092,1040,30,K,'',f='B')
 +sw(0,'Blue slab',S,S,W_)+sw(200,'Vein',W_,W_,K)+sw(400,'Rack grey',K,K,W_)+f'<div class="a" style="left:1180px;top:600px;width:420px;height:600px;background:{K}"></div>'+k.lg('logo-stacked-white.svg',1290,660,200)+t('Marcellus, cut in',1214,920,370,46,W_,'')+cr('wax crayon for dates',1214,985,370,42)+t('Hanken Grotesk for reading.',1214,1080,370,24,W_,'',f='B')))
