import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
M,B,K,P='#B5176F','#F3E2B3','#16233A','#FBFAF4'
k=Kit('small-ferry',[('A','libre-franklin',900,'Libre Franklin'),('B','libre-franklin',400,'Libre Franklin'),('B','libre-franklin',700,'Libre Franklin'),('C','libre-caslon-text',400,'Libre Caslon Text')],K,P)
def t(s,l,y,w,z,c=K,x='',d='',tag='div',f='A',lh=1.04): return f'<{tag} class="a" {d} style="left:{l}px;top:{y}px;width:{w}px;font:{900 if f=="A" else 400} {z}px/{lh} {f};letter-spacing:{"-.025em" if f=="A" else 0};color:{c};{x}">{s}</{tag}>'
H=lambda c:[int(c[i:i+2],16) for i in(5,3,1)]
def chart(out,w,h,isl,seed=1,keep=(),q=88,nums=True,rock=.0):
    """a drawn sea chart: islands, depth bands, contour lines and soundings"""
    rng=np.random.default_rng(seed);s=2;W,Hh=w*s,h*s;small=(Hh//8+2,W//8+2);Y,X=np.mgrid[:small[0],:small[1]].astype(np.float32);X*=8/s;Y*=8/s
    f=np.zeros(small,np.float32)
    for (x,y,r,a,rot) in isl:
        c,sn=np.cos(rot),np.sin(rot);u=((X-x)*c+(Y-y)*sn)/a;v=(-(X-x)*sn+(Y-y)*c)*a;f=np.maximum(f,0)+np.exp(-((u*u+v*v)/(2*(r*.85)**2)))*1.0
    n=sum(cv2.resize(rng.normal(size=(int(small[0]/g)+3,int(small[1]/g)+3)).astype(np.float32),(small[1],small[0]),interpolation=cv2.INTER_CUBIC)*a for g,a in((44,.11),(20,.055),(9,.022)))
    f=cv2.resize(f+n,(W,Hh),interpolation=cv2.INTER_CUBIC);im=np.zeros((Hh,W,3),np.uint8);im[:]=H('#EDF2F3')
    for lv,c in((.16,'#DFE9ED'),(.32,'#CBDBE3'),(.5,B)): im[f>lv]=H(c)
    for lv,c,t_ in((.05,'#9fb0bd',2),(.16,'#8499a9',2),(.32,'#6b8194',3),(.5,K,7),(.66,'#b79d5d',2),(.82,'#b79d5d',2)):
        cs,_=cv2.findContours((f>lv).astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE);cs=[z for z in cs if len(z)>160];cv2.polylines(im,cs,True,H(c),t_,cv2.LINE_AA)
    k._f=cv2.resize(f,(w,h));im=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA);o='/home/claude/w/_c.png';cv2.imwrite(o,im);sn=''
    if nums:
        pts=[]
        for _ in range(4000):
            x,y=rng.uniform(20,w-20),rng.uniform(20,h-20);v=k._f[int(y),int(x)]
            if v>.42 or any(a<x<c and b<y<d for a,b,c,d in keep) or any((x-p)**2+(y-q_)**2<92**2 for p,q_ in pts): continue
            pts.append((x,y));dep=max(2,int((.5-v)*62));sn+=f'<text x="{x:.0f}" y="{y:.0f}">{dep}</text>'
    html=f'<!doctype html><style>@font-face{{font-family:C;src:url({(k.d/"fonts/libre-caslon-text-400.woff2").as_uri()})}}body{{margin:0}}</style><div style="width:{w}px;height:{h}px;background:url(file://{o})"><svg width="{w}" height="{h}" font-family="C" font-size="19" fill="#5b7083" text-anchor="middle">{sn}</svg></div>'
    p=pathlib.Path('/home/claude/w/_c.html');p.write_text(html)
    with sync_playwright() as pw:
        from brandkit import _b
        b=_b(pw);pg=b.new_page(viewport={'width':w,'height':h});pg.goto(p.as_uri());pg.wait_for_timeout(300);r=pg.screenshot();b.close()
    r=cv2.imdecode(np.frombuffer(r,np.uint8),1)
    if out.endswith('.webp'): k.webp(None,out,q,im=r)
    else: cv2.imwrite(str(k.d/out),r,[cv2.IMWRITE_JPEG_QUALITY,93])
CAR={1:(M,'#fff'),2:(B,K),3:('#fff',K),0:('#9fb3c2',K)}
def car(x,y,n,L=1,lab=True,w=86):
    """seen from above, nose up. L = length in spaces"""
    c,i=CAR[n];h=[0,128,190,300][L]*w/86;s=w/86;g=f'<g transform="translate({x},{y}) scale({s})">';hh=h/s
    g+=f'<rect x="2" y="4" width="82" height="{hh-8}" rx="{20 if L<3 else 10}" fill="{c}" stroke="{K}" stroke-width="5"/>'
    if L==3: g+=f'<rect x="10" y="20" width="66" height="22" rx="5" fill="{K}"/><path d="M4 66 H82" stroke="{K}" stroke-width="6"/>'
    else: g+=f'<path d="M14 42 Q43 26 72 42 L66 58 H20 Z" fill="{K}"/>'+(f'<path d="M20 {hh-34} H66 L70 {hh-22} H16 Z" fill="{K}"/>' if L>1 else '')
    if lab: g+=f'<text x="43" y="{hh*.66+10 if L==3 else (hh*.5+18 if L==2 else 104)}" text-anchor="middle" font-family="A" font-size="42" fill="{i}">{n}</text>'
    return g+'</g>'
def ferry(w,h,lanes,cw=86,x=''):
    """deck from above: front at the top, ramp at the bottom"""
    gap=16;lw=cw+gap;sx=(w-3*lw+gap)/2;bow=w*.42
    g=f'<path d="M{w/2} 6 C {w*.86} 10 {w-8} {bow*.55} {w-8} {bow} L{w-8} {h-40} Q{w-8} {h-16} {w-34} {h-16} H34 Q8 {h-16} 8 {h-40} V{bow} C 8 {bow*.55} {w*.14} 10 {w/2} 6Z" fill="{K}"/>'
    g+=f'<rect x="{w*.3}" y="{bow*.42}" width="{w*.4}" height="{bow*.26}" rx="12" fill="{P}"/><rect x="{w*.34}" y="{bow*.48}" width="{w*.32}" height="{bow*.08}" rx="4" fill="{K}"/>'
    for i in range(3): g+=f'<rect x="{sx+i*lw-4}" y="{bow}" width="{cw+8}" height="{h-bow-46}" rx="8" fill="#DCE5EA"/>'
    g+=f'<path d="M{sx-6} {h-44} H{w-sx+6} L{w-sx+26} {h+34} H{sx-26} Z" fill="{M}"/>'
    for i,L in enumerate(lanes):
        y=bow+10
        for (n,l) in L: g+=car(sx+i*lw,y,n,l,w=cw);y+=[0,128,190,300][l]*cw/86+8
    return f'<svg class="a" data-screen viewBox="0 0 {w} {h+36}" style="width:{w}px;height:{h+36}px;overflow:visible;{x}">{g}</svg>'
def box(l,y,w,h): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;background:{P};border:5px solid {K};box-shadow:inset 0 0 0 9px {P},inset 0 0 0 11px {K}"></div>'
def dash(d,w,h,c=M,sw=7,da='26 18'): return f'<svg class="a" style="left:0;top:0" width="{w}" height="{h}"><path d="{d}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{da}"/></svg>'
bg=lambda n:f'<img class="a" src="{n}" alt="" style="left:0;top:0">'
if 'img' in sys.argv:
    for a,b in(('f_dock','next-sailing'),('f_ramp','ramp'),('f_bag','bag')): k.webp(a+'.jpg',b+'.webp')
    chart('src/c-cover.jpg',1640,924,[(1560,60,190,1.3,.5),(1050,40,110,1.5,-.3),(1600,860,150,1.2,1),(60,900,170,1.4,.2),(930,900,130,1.5,.1)],4,[(150,170,820,620)])
    chart('src/c-og.jpg',1200,630,[(1150,20,150,1.3,.5),(1170,620,120,1.2,1),(40,660,140,1.4,.2)],5,[(30,20,700,560)])
    chart('src/c-2.jpg',1080,1350,[(20,80,150,1.3,.5),(1090,520,150,.8,0),(-20,1200,170,1,.2)],6)
    chart('src/c-3.jpg',1080,1350,[(190,560,175,1.15,.4),(870,600,185,1.1,-.5)],7,[(40,80,1040,330)])
    chart('src/c-5.jpg',1080,1350,[(1110,40,160,1,.5),(-20,1360,170,1,1)],8,[(60,190,1020,1160)])
    chart('src/c-6.jpg',1080,1350,[(980,160,200,1.2,.3),(60,1290,200,1.2,.5)],9,[(40,80,700,420)])
    chart('src/c-w.jpg',1080,1350,[(320,305,250,1.1,0),(850,265,190,.9,0),(280,1020,245,.9,0),(815,765,200,1.15,0),(805,1160,165,1,0)],11,nums=True)
    chart('src/c-ww.jpg',1640,924,[(345,275,245,1.15,0),(875,245,175,.95,0),(1350,280,235,1,0),(560,740,190,1.3,0),(1160,725,180,1.15,0)],12)
    chart('chart.webp',1920,1080,[(1840,80,200,1.3,.5),(60,1010,190,1.4,.2),(1900,1000,170,1,.2),(1000,-30,110,1.5,0)],14,[(300,200,1620,860)],84)
    chart('sea.webp',1400,700,[(1480,350,150,.8,0)],15,q=84)
    lg,st,wh=k.art('logo.svg'),k.art('logo-stacked.svg'),k.art('logo-stacked-white.svg')
    s=k.scene('f_sign.jpg');k.save(k.ink_on(s,k.warp(s,lg,c=(515,370),w=560),'print',.95),'scene-1.jpg')
    s=k.scene('f_chart.jpg');k.save(k.ink_on(s,k.warp(s,st,c=(302,440),w=205),'print',.95),'scene-2.jpg')
    s=k.scene('f_ticket.jpg');k.save(k.ink_on(s,k.warp(s,lg,c=(562,365),w=330,rot=.3),'print',.93),'scene-3.jpg')
    s=k.scene('f_bag.jpg');k.save(k.ink_on(s,k.warp(s,wh,c=(502,560),w=300),'thread'),'scene-4.jpg')
    k.save(k.scene('f_dock.jpg'),'scene-5.jpg')
def isle(n,l,y,w,h,r,pos='50% 50%',z='cover'): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r};background:url(../{n}) {pos}/{z};box-shadow:0 0 0 5px {K},0 0 0 20px {B},0 0 0 23px {K}"></div>'
R1,R2,R3,R4='46% 54% 58% 42%/52% 44% 56% 48%','56% 44% 45% 55%/48% 55% 45% 52%','50% 50% 42% 58%/44% 52% 48% 56%','42% 58% 52% 48%/56% 48% 52% 44%'
def W(n,out,w,h,b): k.w(n,k.page(w,h,b).replace('fonts/','../fonts/'));k.shot(n,out,w,h)
W('src/wall.html','wall.jpg',1080,1350,bg('c-w.jpg')+dash('M-20 700 C 200 640 420 700 560 520 S 900 480 1100 560',1080,1350)+dash('M560 1380 C 500 1200 620 1060 540 900 S 480 640 560 520',1080,1350)+isle('scene-1.jpg',40,70,560,470,R1,'50% 47%','780px')+isle('scene-4.jpg',676,60,350,410,R2,'50% 62%','560px')+isle('scene-5.jpg',60,740,440,560,R3,'50% 72%')+isle('scene-3.jpg',600,600,430,330,R4,'64% 32%','780px')+isle('scene-2.jpg',640,1010,330,300,R1,'34% 45%','560px'))
W('src/wallw.html','wall-wide.jpg',1640,924,bg('c-ww.jpg')+dash('M-20 560 C 300 520 560 520 820 520 S 1300 560 1680 540',1640,924)+isle('scene-1.jpg',50,50,590,450,R1,'50% 47%','800px')+isle('scene-4.jpg',710,50,330,390,R2,'50% 62%','540px')+isle('scene-5.jpg',1120,50,460,460,R3,'50% 78%')+isle('scene-3.jpg',300,590,520,300,R4,'62% 34%','820px')+isle('scene-2.jpg',960,570,400,310,R1,'32% 46%','620px'))
LN=[[(3,1),(1,1)],[(2,3)],[(2,1),(1,2)]]
k.w('cover.html',k.page(1640,924,bg('src/c-cover.jpg')+dash('M-20 690 C 260 800 640 790 860 770 S 1110 762 1168 704',1640,924)+f'<div class="a" style="left:1175px;top:90px;width:400px;transform:rotate(38deg);transform-origin:50% 50%">{ferry(400,660,LN)}</div>'+box(168,188,640,402)
 +''.join(t(s,208,y,580,90,d='data-t="headline"') for s,y in(('One ferry.',214),('One puzzle.',312),('Every day.',410)))+t('For people waiting in line.',210,518,540,36,d='data-t="sub"',f='C',lh=1.2)))
k.w('og.html',k.page(1200,630,bg('src/c-og.jpg')+dash('M-20 600 C 300 640 560 620 720 590 S 830 540 866 506',1200,630)+f'<div class="a" style="left:862px;top:50px;width:330px;transform:rotate(38deg)">{ferry(330,500,LN,70)}</div>'+box(40,36,610,520)+k.lg('logo.svg',76,72,250)+''.join(t(s,76,y,560,86) for s,y in(('One ferry.',252),('One puzzle.',344),('Every day.',436)))))
k.w('post-1.html',k.page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
k.w('post-2.html',k.page(1080,1350,bg('src/c-2.jpg')+f'<div class="a" style="left:160px;top:60px">{ferry(760,1500,[[(3,1),(2,1),(1,2)],[(3,3),(1,2)],[(2,2),(1,1)]],196)}</div>'+box(60,1010,960,270)+t('First on,',100,1034,860,104)+t('last off.',100,1128,860,104,M)))
k.w('post-3.html',k.page(1080,1350,bg('src/c-3.jpg')+dash('M452 860 C 440 760 340 720 280 660',1080,1350)+dash('M628 860 C 650 770 740 740 800 690',1080,1350,K)+f'<div class="a" style="left:330px;top:800px">{ferry(420,760,[[(1,1),(1,1),(1,1)],[],[(2,1),(2,1),(2,1)]],96)}</div>'
 +f'<svg class="a" data-screen style="left:0;top:0" width="1080" height="1350"><circle cx="190" cy="555" r="62" fill="{M}"/><text x="190" y="582" font-family="A" font-size="76" fill="#fff" text-anchor="middle">1</text><path d="M870 520 L948 656 H792 Z" fill="{K}"/><text x="870" y="642" font-family="A" font-size="64" fill="#fff" text-anchor="middle">2</text></svg>'+t('Same island?<br>Same lane.',84,128,940,124)))
import math
def spath():
    P_=[];
    for i in range(0,1001):
        u=i/1000;y=-40+u*1430;x=540+330*math.sin(u*math.pi*3.0+.5);P_.append((x,y))
    return P_
pts=spath();D=[0]
for a,b in zip(pts,pts[1:]): D.append(D[-1]+math.dist(a,b))
def at(d):
    i=min(range(len(D)),key=lambda j:abs(D[j]-d));j=min(i+6,1000);h=max(i-6,0);return pts[i],math.degrees(math.atan2(pts[j][1]-pts[h][1],pts[j][0]-pts[h][0]))
q='';d=70;seq=[1,2,1,1,3,1,2,1,1,'T',1,2,1,1,1,2];nn=[1,2,3,2,1,3,1,2,3,2,1,1,2,3,1,2]
for a,n in zip(seq,nn):
    L=3 if a=='T' else (2 if a==2 else 1);ln=[0,128,190,300][L]*.92
    (x,y),r=at(d+ln/2);q+=f'<g transform="rotate({r+90} {x} {y})">{car(x-40,y-ln/2,n if L<3 else 1,L,False,79)}</g>'
    if L==3: tr=(x,y)
    d+=ln+16
    if d>D[-1]: break
k.w('post-4.html',k.page(1080,1350,f'<svg class="a" width="1080" height="1350" style="left:0;top:0"><polyline points="{" ".join(f"{a:.0f},{b:.0f}" for a,b in pts[::12]+pts[-1:])}" fill="none" stroke-linejoin="round" stroke="{K}" stroke-width="156"/>{q}<circle cx="{tr[0]:.0f}" cy="{tr[1]:.0f}" r="196" fill="none" stroke="{M}" stroke-width="16"/></svg>'+t('Spot the<br>truck.',84,124,520,104),B))
tk=''.join(f'<path d="M540 {676-430+(0 if i%10 else -26)} V{676-384}" stroke="{M if i%10==0 else K}" stroke-width="{7 if i%10==0 else 3}" transform="rotate({i*.9} 540 676)"/>' for i in range(400))
k.w('post-5.html',k.page(1080,1350,bg('src/c-5.jpg')+f'<svg class="a" style="left:0;top:0" width="1080" height="1350"><circle cx="540" cy="676" r="478" fill="{P}" stroke="{K}" stroke-width="5"/>{tk}</svg>'+t('400 days.',190,540,700,122,x='text-align:center')+t('All solvable.',190,680,700,100,M,x='text-align:center')))
k.w('post-6.html',k.page(1080,1350,bg('src/c-6.jpg')+t('Stuck.<br>Who&rsquo;s in<br>the way?',84,126,800,112)+f'<div class="a" style="left:70px;top:560px;width:940px;height:610px;background:#FCF8E8;border:6px solid {K};box-shadow:0 0 0 12px {P},0 0 0 16px {K};overflow:hidden"><img src="app-stuck.webp" style="width:928px"></div>'))
k.w('post-7.html',k.page(1080,1350,f'<img class="a" src="next-sailing.webp" alt="" style="left:0;top:-90px;width:1080px">'+t('Next sailing:<br>today&rsquo;s puzzle.',84,1004,920,110,'#fff','text-shadow:0 2px 18px rgba(10,16,28,.8)')))
sw=lambda l,n,h,c,i:f'<div class="a" style="left:{l}px;top:980px;width:300px;height:220px;background:{c};color:{i};font:700 20px/1.4 B;padding:26px">{n}<br>{h}</div>'
k.w('brand.html',k.page(1600,1200,f'<div class="a" style="left:0;top:0;width:1600px;height:980px;background:url(src/c-cover.jpg) 0 0/1740px"></div>'+box(70,70,780,500)+k.lg('logo.svg',140,140,620)+t('An open bow, a ramp down and one small car. Loading is the whole game.',140,420,640,28,f='C',lh=1.45)+f'<div class="a" style="left:1110px;top:90px;transform:rotate(38deg)">{ferry(420,690,LN,92)}</div>'
 +f'<div class="a" style="left:70px;top:620px;width:330px;height:300px;background:{M}"></div>'+k.lg('logo-stacked-white.svg',125,680,220)+f'<div class="a" style="left:420px;top:620px;width:430px;height:300px;background:{B};box-shadow:inset 0 0 0 5px {K}"></div>'+k.lg('logo-mono.svg',480,700,310)
 +sw(0,'Buoy magenta',M,M,'#fff')+sw(300,'Chart land',B,B,K)+sw(600,'Chart ink',K,K,'#fff')+f'<div class="a" style="left:900px;top:980px;width:700px;height:220px;background:{P}"></div>'+t('Libre Franklin Black',940,1015,640,54)+t('Libre Caslon for the names of the water',942,1092,640,30,f='C',lh=1.4)))
