import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
M,K,C,T='#D9A514','#3A1C10','#FBF6E6','#18A999'
k=Kit('tenths-ours',[('A','m-plus-rounded-1c',800,'M PLUS Rounded 1c'),('B','onest',400,'Onest'),('B','onest',700,'Onest')],K,M)
def t(s,l,y,w,z,c=K,x='',d='',tag='div',f='A'): return f'<{tag} class="a" {d} style="left:{l}px;top:{y}px;width:{w}px;font:{"800" if f=="A" else "400"} {z}px/1.08 {f};color:{c};{x}">{s}</{tag}>'
def bw(l,y,w,bow=0,rot=0): return f'<img class="a" src="bowl{"-bow" if bow else ""}.webp" alt="" style="left:{l}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);filter:drop-shadow({w*.03}px {w*.05}px {w*.045}px rgba(58,28,16,.42))">'
def front(l,y,w): return f'<img class="a" src="bow-front.webp" alt="" style="left:{l}px;top:{y}px;width:{w}px">'
def ph(n,w,l,y): return f'<img class="a" src="{n}" alt="" style="width:{w}px;left:{l}px;top:{y}px;max-width:none">'
if 'img' in sys.argv:
    circle(k,'t_top.jpg','bowl.webp',(511,512),390);circle(k,'t_bowtop.jpg','bowl-bow.webp',(511,512),390)
    key(k,'t_bow.jpg','bow-front.webp')
    for a,b in(('t_cook','to-the-counter'),('t_panel','button-panel'),('t_cards','old-cards'),('t_tablet','tablet')): k.webp(a+'.jpg',b+'.webp')
    # app screen for the tablet
    def f(pg):
        pg.add_style_tag(content='.top .tag{display:none}body{zoom:.9}');pg.screenshot(path='/home/claude/w/ph/t_app.png',clip={'x':0,'y':0,'width':1000,'height':627});pg.locator('.card,#card').first
        return 1
    print(k.app(f,1000,700))
    S=1.5;im_=k.scene('t_tablet.jpg');a=cv2.imread('/home/claude/w/ph/t_app.png').astype(np.float32)/255;a=np.dstack([a,np.ones(a.shape[:2],np.float32)])
    L=k.warp(im_,a,[(277,249),(744,249),(757,556),(266,556)]);im_=im_*(1-L[...,3:])+L[...,:3]*.97*L[...,3:];k.save(im_,'tablet-app.jpg');k.webp(None,'tablet.webp',88,im=cv2.resize(cv2.imread(str(k.d/'tablet-app.jpg')),(1280,960)))
    # wall scenes
    wl,mk,mm,lw=k.art('logo-white.svg'),k.art('mark-mono.svg'),k.art('logo-mono.svg'),k.art('logo-stacked-white.svg');col=k.art('logo-stacked.svg')
    s=k.scene('t_noren.jpg');s=k.ink_on(s,k.warp(s,lw,c=(506,300),w=215),'print',.93,C);k.save(s,'scene-1.jpg')
    s=k.scene('t_bag.jpg');s=k.ink_on(s,k.warp(s,col,c=(385,470),w=330),'print',.95);k.save(s,'scene-2.jpg')
    s=k.scene('t_panel.jpg')
    for i in range(9): x=(118,316,512,706,900)[i%5];y=(228,444)[i//5];s=k.ink_on(s,k.warp(s,mk,c=(x,y),w=98),'print',.8,K)
    k.save(s,'scene-3.jpg')
    s=k.scene('t_bow.jpg');k.save(k.ink_on(s,k.warp(s,wl,c=(512,735),w=205,sag=20,sagw=300),'print',.95,'#F2D9A0'),'scene-4.jpg')
    k.save(k.scene('t_cook.jpg'),'scene-5.jpg')
# wall: a ticket machine front with five windows
def win(n,l,y,w,h,pos='50% 50%',z='cover'): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;border-radius:22px;background:url({n}) {pos}/{z};box-shadow:0 0 0 9px #2a2522,0 0 0 13px rgba(255,255,255,.55),inset 0 0 0 2px rgba(0,0,0,.35)"></div>'
def scr(l,y): return f'<div class="a" style="left:{l-9}px;top:{y-9}px;width:18px;height:18px;border-radius:50%;background:radial-gradient(#8b8783,#4c4845);box-shadow:0 1px 0 #fff"></div>'
ST='linear-gradient(90deg,#b9b6b1,#d8d6d1 22%,#a9a6a1 48%,#d2cfca 74%,#b2afaa)'
def wall(w,h,ws,sc): return k.page(w,h,f'<div class="a" style="inset:0;background:{ST}"></div><div class="a" style="inset:0;opacity:.35;background:repeating-linear-gradient(0deg,rgba(255,255,255,.35) 0 1px,rgba(0,0,0,.08) 1px 3px)"></div>'+''.join(ws)+''.join(scr(*p) for p in sc))
k.w('src/wall.html',wall(1080,1350,[win('../scene-4.jpg',44,44,620,620),win('../scene-2.jpg',716,44,320,430),win('../scene-5.jpg',716,530,320,400,'60% 55%'),win('../scene-3.jpg',44,720,620,210,'50% 20%'),win('../scene-1.jpg',44,986,992,320,'50% 36%')],[(690,497),(690,690),(690,958),(22,690),(1058,500),(1058,958),(22,958)]).replace('fonts/','../fonts/'))
k.shot('src/wall.html','wall.jpg',1080,1350)
k.w('src/wallw.html',wall(1640,924,[win('../scene-4.jpg',40,40,844,844),win('../scene-2.jpg',936,40,300,400),win('../scene-5.jpg',1288,40,312,400,'60% 55%'),win('../scene-1.jpg',936,492,664,392,'50% 34%')],[(910,466),(1262,466),(1262,22),(22,22),(1618,466)]).replace('fonts/','../fonts/'));k.shot('src/wallw.html','wall-wide.jpg',1640,924)
# cover: the counter seen from above, nine plain bowls and one tied with a bow
g=[(1010,-170,12),(1330,-150,80),(1650,-120,0),(1030,640,200),(1345,655,140),(1660,560,30),(700,780,60),(380,800,100),(60,770,20)]
k.w('cover.html',k.page(1640,924,''.join(bw(a,b,300,0,r) for a,b,r in g)+bw(1068,140,520,1)+t('Buy nine.<br>The tenth&rsquo;s<br>ours.',208,222,640,98,K,'','data-t="headline"','h1')+t('A punch card that stays by the till.',212,566,270,38,K,'line-height:1.25','data-t="sub"',f='B')))
k.w('og.html',k.page(1200,630,bw(560,-150,290,0,30)+bw(900,-140,290,0,90)+bw(1000,470,290)+bw(690,500,290,0,50)+bw(700,90,440,1)+k.lg('logo-mono.svg',56,52,300)+t('Buy nine.<br>The tenth&rsquo;s<br>ours.',56,210,620,92)))
k.w('post-1.html',k.page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
Q=1.758;ox=720
bt=lambda s,x,y,z=74:f'<div class="a" style="left:{x*Q-ox-(100 if x<560 else 130)}px;top:{y*Q-60}px;width:{200 if x<560 else 260}px;height:120px;display:flex;align-items:center;justify-content:center;text-align:center;font:800 {z}px/1 A;color:{K}">{s}</div>'
k.w('post-2.html',k.page(1080,1350,ph('button-panel.webp',1024*Q,-ox,0)+bt('buy 9',512,228,66)+bt('get 1',706,228)+bt('that&rsquo;s',900,228,66)+bt('10%',512,444,84)+bt('off',706,444,84)))
k.w('post-3.html',k.page(1080,1350,bw(-110,330,1300,0,-20)+t('$3.90<br>in the bowl',84,160,900,112)+t('Example numbers',86,112,500,34,K,f='B')))
k.w('post-4.html',k.page(1080,1350,ph('old-cards.webp',1080,0,-20)+t('Bring the old',282,546,420,54,K,'transform:rotate(-4.5deg);opacity:.88;mix-blend-mode:multiply')+t('punches over.',96,836,420,54,K,'transform:rotate(5deg);opacity:.88;mix-blend-mode:multiply')))
k.w('post-5.html',k.page(1080,1350,t('Oops,<br>wrong person.',84,140,920,112,C)+front(-60,330,1200)+t('The free bowl stays free.',84,1180,900,52,C),T))
k.w('post-6.html',k.page(1080,1350,f'<div class="a" style="inset:0;background:url(tablet-app.jpg) 50% 100%/1800px auto"></div>'))
k.w('post-7.html',k.page(1080,1350,''.join(bw(60+(i%3)*330,70+(i//3)*-1+(i//3)*318,290,0,i*47) for i in range(9))+t('Who&rsquo;s on nine?',84,1076,920,112)))
def sw(l,n,h,c,i): return f'<div class="a" style="left:{l}px;top:830px;width:170px;height:170px;border-radius:26px;background:{c};box-shadow:inset 0 0 0 3px rgba(58,28,16,.25);color:{i};font:700 18px/1.35 B;padding:18px">{n}<br>{h}</div>'
k.w('brand.html',k.page(1600,1200,f'<div class="a" style="left:0;top:0;width:800px;height:1200px;background:{M}"></div>'+''.join(bw(40+(i%3)*250,40+(i//3)*250,220,0,i*50) for i in range(9))+bw(200,800,400,1)
 +k.lg('logo.svg',890,76,560)+t('A bowl of noodles, tied like a present. The same bowl is cut out of the O.',892,258,600,27,K,'line-height:1.4',f='B')
 +f'<div class="a" style="left:890px;top:380px;width:300px;height:300px;border-radius:26px;background:#fff"></div>'+k.lg('logo-stacked.svg',945,415,190)+f'<div class="a" style="left:1220px;top:380px;width:300px;height:138px;border-radius:26px;background:{K}"></div>'+k.lg('logo-white.svg',1262,420,216)+f'<div class="a" style="left:1220px;top:542px;width:300px;height:138px;border-radius:26px;background:{M}"></div>'+k.lg('logo-mono.svg',1262,582,216)
 +t('Colours',892,772,300,26)+sw(890,'Mustard',M,M,K)+sw(1080,'Soy',K,K,C)+sw(1270,'Broth',C,C,K)+f'<div class="a" style="left:1460px;top:830px;width:60px;height:170px;border-radius:20px;background:{T}"></div>'
 +t('This one&rsquo;s on the house',892,1050,640,46)+t('M PLUS Rounded 1c for headlines. Onest for reading. Lit teal #18A999 only for the tenth.',892,1118,620,20,K,'line-height:1.4',f='B'),C))
