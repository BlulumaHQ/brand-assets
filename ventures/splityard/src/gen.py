import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
G,P,K='#0A9B4B','#EBCB97','#2B1D14'
k=Kit('splityard',[('A','chivo',900,'Chivo'),('B','chivo',400,'Chivo'),('M','chivo-mono',500,'Chivo Mono')],K,P)
def t(s,l,y,w,z,c='#fff',x='',d='',tag='div',f='A',lh=1.1): return f'<{tag} class="a" {d} style="left:{l}px;top:{y}px;width:{w}px;font:{dict(A=900,B=400,M=500)[f]} {z}px/{lh} {f};color:{c};{x}">{s}</{tag}>'
def ph(n,w,l,y,x=''): return f'<img class="a" src="{n}" alt="" style="width:{w}px;left:{l}px;top:{y}px;max-width:none;{x}">'
full=lambda n:f'<img class="a" src="{n}" alt="" style="inset:0;width:100%;height:100%">'
# ---- board ends cut out of the photographed stack
TG,TW=[],[]
if 'img' in sys.argv:
    a=cv2.imread(str(k.ph/'y_wall.jpg'));cx=[(6,206),(211,408),(413,610),(616,813),(821,1018)]
    for r in range(10):
        for x0,x1 in cx:
            y0=3+r*75.5;z=a[int(y0+2):int(y0+73),x0+1:x1-1];hs=cv2.cvtColor(z,cv2.COLOR_BGR2HSV);m=((hs[...,0]>55)&(hs[...,0]<95)&(hs[...,1]>110)).mean();(TG if m>.55 else TW).append(z)
    TW=[z for z in TW if z.mean()>120];print(len(TG),len(TW))
def boards(out,w,h,tw,th,x0,y0,fn,photo=None,pos=None,seed=3,q=90):
    """fn(row,col) -> g green, w raw wood, None hole showing the photo"""
    rng=np.random.default_rng(seed);im=np.full((h,w,3),(18,24,34),np.uint8);hole=np.zeros((h,w),np.uint8)
    for r in range(-1,int((h-y0)/th)+2):
        for c in range(-1,int((w-x0)/tw)+2):
            v=fn(r,c);X0,Y0=x0+c*tw,y0+r*th;a0,b0,a1,b1=max(0,int(X0)),max(0,int(Y0)),min(w,int(X0+tw)),min(h,int(Y0+th))
            if a1<=a0 or b1<=b0: continue
            if v is None: hole[b0:b1,a0:a1]=255;continue
            L=TG if v=='g' else TW;z=L[rng.integers(len(L))]
            if rng.random()<.5:z=z[:,::-1]
            if v=='w' and rng.random()<.5:z=z[::-1]
            g=max(3,int(th*.03));tW,tH=int(tw)-g,int(th)-g;z=cv2.resize(z,(tW,tH),interpolation=cv2.INTER_CUBIC);ix,iy=int(X0)+g//2,int(Y0)+g//2
            sx,sy=max(0,-ix),max(0,-iy);ex,ey=min(tW,w-ix),min(tH,h-iy)
            if ex>sx and ey>sy: im[iy+sy:iy+ey,ix+sx:ix+ex]=z[sy:ey,sx:ex]
    if photo is not None:
        px,py,pw=pos;p=cv2.imread(str(photo));p=cv2.resize(p,(pw,int(p.shape[0]*pw/p.shape[1])),interpolation=cv2.INTER_AREA if pw<p.shape[1] else cv2.INTER_CUBIC)
        p=cv2.copyMakeBorder(p,0,0,300,300,cv2.BORDER_REFLECT);px-=300;lay=np.zeros_like(im);x1,y1=min(w,px+p.shape[1]),min(h,py+p.shape[0]);lay[max(0,py):y1,max(0,px):x1]=p[max(0,-py):max(0,-py)+y1-max(0,py),max(0,-px):max(0,-px)+x1-max(0,px)]
        sh=cv2.GaussianBlur(np.roll(np.roll(255-hole,16,0),10,1),(0,0),12).astype(np.float32)/255;lay=(lay*(1-.62*sh[...,None])).astype(np.uint8);im=np.where(hole[...,None]>0,lay,im)
    if out.endswith('.webp'): k.webp(None,out,q,im=im)
    else: cv2.imwrite(str(k.d/out),im,[cv2.IMWRITE_JPEG_QUALITY,q])
B=k.ph/'y_beaver.jpg'
if 'img' in sys.argv:
    edge=[3,3,3,3,3,3,3,4,3];eh=[3,3,3,3,3,3,3,3,4]
    boards('src/cover-bg.jpg',1640,924,328,120,0,-36,lambda r,c:'g' if c<edge[r%9] else (None if 0<r<8 and (c<4 or r in(1,2,3,4,5,6,7)) else 'w'),B,(880,-60,790))
    boards('src/og-bg.jpg',1200,630,266,98,0,-20,lambda r,c:'g' if c<(4 if r==6 else 3) else None,B,(690,-50,560))
    boards('hero.webp',1920,1040,320,118,0,-20,lambda r,c:'g' if c<eh[r%9] else (None if 0<r<9 else 'w'),B,(900,-130,1040),q=86)
    boards('hero-m.webp',900,1900,300,110,0,-6,lambda r,c:'g' if r<10 or (r==10 and c!=1) else None,B,(-40,930,980),q=84)
    boards('src/p2.jpg',1080,1350,600,225,-60,0,lambda r,c:'g' if r==5 else 'w',seed=8)
    boards('src/p4.jpg',1080,1350,270,112,0,2,lambda r,c:'w' if r>=10 else 'g',seed=5)
    boards('src/p7.jpg',1080,1350,360,133,0,-14,lambda r,c:'g' if r<4 else None,B,(-60,440,1200))
    boards('src/p6.jpg',1080,1350,216,79,0,-36,lambda r,c:'w' if (r*3+c*7)%5 else 'g',seed=2)
    boards('strip.webp',1920,236,216,79,0,0,lambda r,c:'w' if (r*3+c*7)%5 else 'g',seed=2)
    for i,(z,n) in enumerate([(TG[2],'board-green'),(TW[1],'board-raw'),(TW[4],'board-raw-2')]): k.webp(None,n+'.webp',88,im=cv2.resize(z,(900,320),interpolation=cv2.INTER_CUBIC))
    for a,b in(('y_two','two-boards'),('y_post','post-end'),('y_drip','wet-paint'),('y_beaver','beaver')): k.webp(a+'.jpg',b+'.webp')
    def f(pg):
        h=pg.locator('h2').filter(has_text='Cheapest way').first.bounding_box();pg.screenshot(path=str(k.d/'src/ans.png'),clip={'x':h['x']-10,'y':h['y']-10,'width':h['width']+20,'height':206});return h
    print(k.app(f,620,1000));k.webp(None,'app-answer.webp',93,im=cv2.imread(str(k.d/'src/ans.png')))
    lg,mo,wh,st,sw_=k.art('logo.svg'),k.art('logo-mono.svg'),k.art('logo-white.svg'),k.art('logo-stacked.svg'),k.art('logo-stacked-white.svg')
    s=k.scene('y_post.jpg');k.save(k.ink_on(s,k.warp(s,st,c=(515,440),w=560,rot=-2),'stamp',.96),'scene-1.jpg')
    s=k.scene('y_tape.jpg');h=cv2.cvtColor(s.astype(np.float32),cv2.COLOR_BGR2HSV);m=((h[...,0]>85)&(h[...,0]<150)&(h[...,1]>.4));h[...,0]=np.where(m,146,h[...,0]);h[...,2]=np.where(m,h[...,2]*.84,h[...,2]);s=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    k.save(k.ink_on(s,k.warp(s,sw_,c=(425,345),w=330),'print',.96),'scene-2.jpg')
    s=k.scene('y_pouch.jpg');k.save(k.ink_on(s,k.warp(s,lg,c=(495,375),w=430,rot=1.5),'thread'),'scene-3.jpg')
    k.save(k.scene('y_beaver.jpg'),'scene-4.jpg');k.save(k.scene('y_drip.jpg'),'scene-5.jpg')
def hole(n,l,y,w,h,pos,z='cover'): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;background:url(../{n}) {pos}/{z};box-shadow:inset 12px 16px 26px rgba(0,0,0,.6),0 0 0 4px #1b1410"></div>'
if 'img' in sys.argv:
    boards('src/wb.jpg',1080,1350,180,67.5,0,0,lambda r,c:'g' if (r*5+c*3)%7<2 else 'w',seed=9);boards('src/wbw.jpg',1640,924,205,77,0,0,lambda r,c:'g' if (r*5+c*3)%7<2 else 'w',seed=9)
def W(n,out,w,h,b): k.w(n,k.page(w,h,b).replace('fonts/','../fonts/'));k.shot(n,out,w,h)
W('src/wall.html','wall.jpg',1080,1350,full('wb.jpg')+hole('scene-4.jpg',0,68,540,675,'50% 60%')+hole('scene-1.jpg',540,135,540,540,'50% 50%','620px')+hole('scene-2.jpg',180,810,540,405,'50% 50%')+hole('scene-3.jpg',720,743,360,473,'48% 50%')+hole('scene-5.jpg',0,945,180,270,'60% 50%'))
W('src/wallw.html','wall-wide.jpg',1640,924,full('wbw.jpg')+hole('scene-4.jpg',0,77,615,770,'50% 60%')+hole('scene-1.jpg',615,77,410,462,'50% 50%','540px')+hole('scene-2.jpg',1025,154,615,385,'50% 40%')+hole('scene-3.jpg',820,539,615,308,'48% 46%')+hole('scene-5.jpg',615,616,205,231,'60% 50%'))
k.w('cover.html',k.page(1640,924,full('src/cover-bg.jpg')+''.join(t(s,208,y,700,92,'#fff','','data-t="headline"',lh=1) for s,y in(('Three quotes.',216),('Three units.',336),('Which yard?',456)))+t('Put lumber quotes in one unit.',208,577,280,36,'#fff','font-weight:700','data-t="sub"',f='B',lh=1.2)))
k.w('og.html',k.page(1200,630,full('src/og-bg.jpg')+k.lg('logo-white.svg',50,80,300)+''.join(t(s,50,y,600,76,'#fff','',lh=1) for s,y in(('Three quotes.',284),('Three units.',382),('Which yard?',480)))))
k.w('post-1.html',k.page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
k.w('post-2.html',k.page(1080,1350,full('src/p2.jpg')+''.join(t(a,100,(225*i+42 if 0<i<5 else (114 if i==0 else 1126)),860,(150 if 0<i<5 else 104),K if i<5 else '#fff','mix-blend-mode:'+('multiply' if i<5 else 'normal'),f='M' if 0<i<5 else 'A',lh=1) for i,a in enumerate(['2 in thick','&times; 8 in','&times; 12 ft','&divide; 12','=','16 board ft']) if i!=4)+t('= one 2x8, 12 ft long',100,225*4+84,900,56,K,'mix-blend-mode:multiply',f='B')))
k.w('post-3.html',k.page(1080,1350,ph('two-boards.webp',1350,-20,0)+t('$860',90,180,700,230,K,'mix-blend-mode:multiply',lh=1)+t('per 1,000 board feet',98,420,700,54,K,'mix-blend-mode:multiply',f='B')+t('$13.76',90,860,800,230,K,'mix-blend-mode:multiply',lh=1)+t('each, for a 2x8x12',98,1100,700,54,K,'mix-blend-mode:multiply',f='B')+t('Example price',98,1196,500,32,K,f='B')))
k.w('post-4.html',k.page(1080,1350,full('src/p4.jpg')+f'<div class="a" style="left:0;top:666px;width:1080px;height:16px;background:#15100c"></div>'+t('Bundle 1',84,120,800,90,'#fff',lh=1)+t('Bundle 2',84,792,800,90,'#fff',lh=1)+t('8 left over.',84,1124,920,112,K,lh=1) ))
Z='polygon(0 0,52% 0,47% 24%,54% 42%,46% 62%,53% 82%,49% 100%,0 100%)';Z2='polygon(54% 0,100% 0,100% 100%,51% 100%,55% 82%,48% 62%,56% 42%,49% 24%)'
bd=lambda cl,tr:f'<div class="a" data-screen style="left:-60px;top:420px;width:1200px;height:430px;clip-path:{cl};transform:{tr};background:url(board-raw.webp) 0 0/100% 100%"><div style="position:absolute;left:96px;top:86px;font:900 250px/1 A;color:{K};white-space:nowrap;letter-spacing:-6px">1,529px</div></div>'
k.w('post-5.html',k.page(1080,1350,f'<div style="filter:drop-shadow(0 26px 22px rgba(0,40,15,.5))">'+bd(Z,'rotate(-5deg) translate(-14px,20px)')+bd(Z2,'rotate(4deg) translate(14px,30px)')+'</div>'+t('One long name.',84,140,920,110)+t('The whole page went wide.',84,1050,920,66),G))
k.w('post-6.html',k.page(1080,1350,full('src/p6.jpg')+f'<div class="a" style="left:0;top:122px;width:1080px;height:395px;background:url(board-green.webp) 0 0/100% 100%;box-shadow:0 0 0 5px #15100c"></div>'+t('Split it<br>three ways.',84,176,920,138,'#fff',lh=1.02)+f'<div class="a" style="left:40px;top:640px;width:1000px;background:#F4E1C1;box-shadow:0 0 0 8px {G},0 30px 40px rgba(0,0,0,.5);padding:26px 20px"><img src="app-answer.webp" style="width:960px"></div>'+f'<div class="a" style="left:0;top:1142px;width:1080px;height:82px;background:{K}"></div>'+t('Example prices, not market prices',84,1162,920,36,'#fff',f='B')))
k.w('post-7.html',k.page(1080,1350,full('src/p7.jpg')+t('Got two',84,134,900,124,'#fff',lh=1).replace('134px;width','128px;width')+t('quotes?',84,261,900,124,'#fff',lh=1)))
sw=lambda l,n,h,c,i:f'<div class="a" style="left:{l}px;top:930px;width:320px;height:270px;background:{c};color:{i};font:500 21px/1.5 M;padding:26px">{n}<br>{h}</div>'
k.w('brand.html',k.page(1600,1200,ph('scene-4.jpg',900,0,-180)+f'<div class="a" style="left:800px;top:0;width:800px;height:500px;background:#F6E8CF"></div>'+k.lg('logo.svg',880,110,620)+t('A beaver bites the order in two. Every vertical in the name is a board.',884,330,620,26,K,f='B',lh=1.45)
 +f'<div class="a" style="left:800px;top:500px;width:400px;height:430px;background:{G}"></div>'+k.lg('logo-stacked-white.svg',880,600,240)+f'<div class="a" style="left:1200px;top:500px;width:400px;height:430px;background:{P}"></div>'+k.lg('logo-mono.svg',1244,650,310)
 +f'<div class="a" style="left:0;top:930px;width:1600px;height:270px;background:{K}"></div>'+sw(0,'End-paint green',G,G,'#fff')+sw(320,'Spruce',P,P,K)+sw(640,'Bark',K,K,'#fff')+t('Three yards',1000,968,560,84)+t('Chivo Black. Chivo Mono for 2x8 and $13.76.',1004,1080,540,26,'#fff',f='B',lh=1.4),'#F6E8CF'))
