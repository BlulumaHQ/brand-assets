import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
Y,R,K,B='#F5B800','#E5173F','#1D1D1F','#BFD3E8'
F=[('A','league-gothic',400,'League Gothic'),('B','work-sans',400,'Work Sans'),('B','work-sans',700,'Work Sans')]
k=Kit('buzzerslide',F,K,Y)
def t(s,l,y,w,z,c=K,x='',d='',tag='div',f='A',lh=.98): return f'<{tag} class="a" {d} style="left:{l}px;top:{y}px;width:{w}px;font:400 {z}px/{lh} {f};color:{c};{x}">{s}</{tag}>'
def ph(n,w,l,y): return f'<img class="a" src="{n}" alt="" style="width:{w}px;left:{l}px;top:{y}px;max-width:none">'
def card(l,y,w,h,body='',rot=0,x=''): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;background:#F7F7F5;box-shadow:0 14px 26px rgba(70,45,0,.34),0 2px 3px rgba(0,0,0,.25);transform:rotate({rot}deg);overflow:hidden;{x}">{body}</div>'
PATH='M330 166 C 420 168 448 222 510 288 C 590 380 640 462 760 480 C 830 488 880 486 1000 488'
def slide(l,y,s,txt,z=46): return ph('slide.webp',1024*s,l,y)+f'<svg class="a" data-screen viewBox="0 0 1024 768" style="left:{l}px;top:{y}px;width:{1024*s}px;overflow:visible"><path id="p" d="{PATH}" fill="none"/><text font-family="A" font-size="{z}" letter-spacing="1" fill="{K}"><textPath href="#p">{txt}</textPath></text></svg>'
if 'img' in sys.argv:
    for a,b in(('b_card','held-card'),('b_crew','crew'),('b_crumple','crumpled-cards'),('b_thumb','thumb'),('b_wall','studio')): k.webp(a+'.jpg',b+'.webp')
    # slide photo: soften the backdrop edges into the flat blue so it can bleed anywhere
    a=cv2.imread(str(k.ph/'b_slide.jpg')).astype(np.float32);h,w=a.shape[:2];bg=np.array([0xE8,0xD3,0xBF],np.float32)
    Xx,Yy=np.meshgrid(np.arange(w),np.arange(h));m=np.clip(np.minimum.reduce([Xx/44,Xx*0+1,Yy/110,(h-1-Yy)/90]),0,1);m=(m*m*(3-2*m))[...,None]
    hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2HSV);obj=cv2.GaussianBlur(((hsv[...,1]>110)).astype(np.float32),(0,0),2)[...,None]
    a=a*np.maximum(m,np.clip(obj*1.2,0,1)*0+m)+bg*(1-m);k.webp(None,'slide.webp',92,im=a.clip(0,255).astype(np.uint8))
    def f(pg):
        pg.add_style_tag(content='#toast,.toast,.undo{display:none!important}');c=pg.locator('#slides > *').nth(4);c.scroll_into_view_if_needed();pg.wait_for_timeout(300);b=c.bounding_box()
        pg.screenshot(path=str(k.d/'src/s5.png'),clip={'x':b['x']+6,'y':b['y']+6,'width':b['width']-12,'height':146});return 1
    print(k.app(f,600,1100))
    for n in('s5',): k.webp(None,f'app-{n}.webp',95,im=cv2.imread(str(k.d/f'src/{n}.png')))
    lg,mo,wh,ms=k.art('logo.svg'),k.art('logo-mono.svg'),k.art('logo-white.svg'),k.art('mark.svg')
    s=k.scene('b_card.jpg');k.save(k.ink_on(s,k.warp(s,lg,c=(508,345),w=620),'print',.95),'scene-1.jpg')
    s=k.scene('b_bag.jpg');k.save(k.ink_on(s,k.warp(s,wh,c=(580,625),w=430),'thread'),'scene-2.jpg')
    s=k.scene('b_wall.jpg');k.save(k.ink_on(s,k.warp(s,mo,c=(500,330),w=600),'print',.9,K),'scene-3.jpg')
    s=k.scene('b_crew.jpg');k.save(k.ink_on(s,k.warp(s,lg,c=(449,281),w=245,rot=.4),'print',.95),'scene-4.jpg')
    k.save(k.scene('b_slide.jpg'),'scene-5.jpg')
def pc(n,l,y,w,h,rot,pos='50% 50%',z='cover'): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg);background:url({n}) {pos}/{z};border:14px solid #F7F7F5;box-shadow:0 18px 34px rgba(60,38,0,.42),0 2px 4px rgba(0,0,0,.3)"></div>'
def W(n,out,w,h,b): k.w(n,k.page(w,h,f'<div class="a" style="inset:0;background:url(../studio.webp) 30% 20%/{max(w,h)*1.5}px auto"></div>'+b).replace('fonts/','../fonts/'));k.shot(n,out,w,h)
W('src/wall.html','wall.jpg',1080,1350,pc('../scene-2.jpg',596,36,440,440,3)+pc('../scene-5.jpg',34,60,610,440,-3)+pc('../scene-4.jpg',50,930,400,410,-2,'50% 0','150%')+pc('../scene-3.jpg',420,880,860,500,2,'40% 45%')+pc('../scene-1.jpg',110,420,860,560,-1))
W('src/wallw.html','wall-wide.jpg',1640,924,pc('../scene-5.jpg',30,34,520,390,-2)+pc('../scene-2.jpg',930,30,400,400,2)+pc('../scene-4.jpg',60,420,400,470,2,'50% 20%','150%')+pc('../scene-3.jpg',1070,380,760,500,-2,'40% 45%')+pc('../scene-1.jpg',390,200,790,590,0))
k.w('cover.html',k.page(1640,924,slide(640,150,1.02,'and that&rsquo;s why we built a',58)+t('Time&rsquo;s called.<br>Which word<br>are you on?',208,212,620,118,K,'','data-t="headline"','h1',lh=1.0)+t('Time your pitch before the judges do.',208,606,270,38,K,'','data-t="sub"',f='B',lh=1.25),B))
k.w('og.html',k.page(1200,630,slide(440,80,.86,'and that&rsquo;s why we built a',58)+k.lg('logo.svg',56,52,310)+t('Time&rsquo;s called.<br>Which word<br>are you on?',56,210,560,118),B))
k.w('post-1.html',k.page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
s=2.15;ox,oy=-420,-60
k.w('post-2.html',k.page(1080,1350,ph('crew.webp',768*s,ox,oy)+f'<div class="a" style="left:{300*s+ox}px;top:{180*s+oy}px;width:{294*s}px;height:{196*s}px;overflow:hidden;transform:rotate(.3deg)">'+t('And that&rsquo;s<br>why we bui',26,46,900,186,K,'white-space:nowrap','data-screen',lh=.88)+'</div>'))
N=[('8','Problem'),('4','Solution'),('6','How it works'),('3','Traction'),('0','The ask')]
k.w('post-3.html',k.page(1080,1350,f'<div class="a" style="inset:0;background:url(studio.webp) 30% 0/2300px auto"></div>'+t('21 words<br>too many.',84,128,800,180)+''.join(card(70+i*176,540+i*82,330,470,t(a,26,40,280,300,R if a!='0' else K)+t(b,28,24,280,34,K,f='B',x='font-weight:700'),[-2,1,-1,2,-1][i]) for i,(a,b) in enumerate(N))))
k.w('post-4.html',k.page(1080,1350,t('$1.2M',84,176,900,450,'#fff',lh=.9)+''.join(t(a,x,y,520,150,K) for a,x,y in(('one',84,590),('point',210,714),('two',402,838),('million',530,962),('dollars',706,1086))),R))
k.w('post-5.html',k.page(1080,1350,ph('crumpled-cards.webp',1080,0,-90)+t('On slide 4<br>when the red<br>card went up.',84,976,420,82)))
k.w('post-6.html',k.page(1080,1350,f'<div class="a" style="inset:0;background:url(studio.webp) 30% 0/2300px auto"></div>'+t('Time&rsquo;s<br>called at<br>&ldquo;to&rdquo;.',84,140,900,210,K,lh=.95)+card(-40,745,1320,380,'<img src="app-s5.webp" alt="" style="width:1130px;margin:30px 0 0 110px">',-3)+t('Sample pitch from our app, 1-minute limit',84,1196,900,32,K,f='B')))
k.w('post-7.html',k.page(1080,1350,ph('thumb.webp',1080,0,0)+t('Read it<br>out loud.',84,190,900,330,K,lh=.95)))
sw=lambda l,n,h,c,i:f'<div class="a" style="left:{l}px;top:900px;width:200px;height:300px;background:{c};color:{i};font:700 19px/1.4 B;padding:20px">{n}<br>{h}</div>'
k.w('brand.html',k.page(1600,1200,f'<div class="a" style="left:0;top:0;width:1600px;height:900px;background:url(scene-1.jpg) 50% 30%/1600px auto"></div>'+''.join(sw(i*200,*q) for i,q in enumerate([('Slide yellow',Y,Y,K),('Buzzer red',R,R,'#fff'),('Marker black',K,K,'#fff'),('Backdrop blue',B,B,K)]))
 +f'<div class="a" style="left:800px;top:900px;width:260px;height:300px;background:{Y}"></div>'+k.lg('logo-mono.svg',832,1016,196)+f'<div class="a" style="left:1060px;top:900px;width:260px;height:300px;background:{K}"></div>'+k.lg('logo-stacked-white.svg',1116,962,148)
 +t('Out of ti',1344,930,300,92,K,'white-space:nowrap','data-screen')+t('League Gothic for cards, cut by the card edge. Work Sans for reading.',1346,1040,220,19,K,f='B',lh=1.4),'#F7F7F5'))
