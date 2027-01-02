import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'_tools'))
from brandkit import *
B,T,W_,Y='#F6E7A8','#0B4F5C','#FDFBF3','#F2C84B'
k=Kit('dotted-rest',[('A','golos-text',900,'Golos Text'),('B','golos-text',400,'Golos Text'),('B','golos-text',700,'Golos Text')],T,B)
k.ff+="@font-face{font-family:A;src:url(fonts/golos-text-900.woff2)}"
def t(s,l,y,w,z,c=T,x='',d='',tag='div',f='A',lh=1.05): return f'<{tag} class="a" {d} style="left:{l}px;top:{y}px;width:{w}px;font:{900 if f=="A" else 400} {z}px/{lh} {f};letter-spacing:{"-.02em" if f=="A" else 0};color:{c};{x}">{s}</{tag}>'
def on(s,l,base,w,z,c=T,d='',tag='div',x='white-space:nowrap;',f='A'): return t(s,l,base-z*.86-5-z*.02,w,z,c,x,d,tag,f=f,lh=1)  # sits on a staff line
def staff(y,gap,w,c=T,th=5,n=5,l=0): return ''.join(f'<div class="a" style="left:{l}px;top:{y+i*gap-th/2}px;width:{w}px;height:{th}px;background:{c}"></div>' for i in range(n))
def note(x,y,d,c=T,lab='',lc=B): return f'<div class="a" style="left:{x-d/2}px;top:{y-d/2}px;width:{d}px;height:{d}px;border-radius:50%;background:{c};color:{lc};display:flex;align-items:center;justify-content:center;font:900 {d*.42}px/1 A">{lab}</div>'
BW,BH=620,560
def bird(l,foot,w,x=''): return f'<img class="a" src="bird.webp" alt="" style="left:{l}px;top:{foot-w*FR}px;width:{w}px;{x}">'
def ph(n,w,l,y): return f'<img class="a" src="{n}" alt="" style="width:{w}px;left:{l}px;top:{y}px;max-width:none">'
if 'img' in sys.argv:
    k.webp('d_bird.jpg','_b.webp');key(k,'d_bird.jpg','bird.webp',9,40)
    a=cv2.imread(str(k.d/'bird.webp'),-1);al=a[...,3]>40;n,l,st,_=cv2.connectedComponentsWithStats(al.astype(np.uint8));i=1+np.argmax(st[1:,4]);x,y,w,h,_=st[i];a[...,3]=np.where((l==i)|(a[...,3]<=40),a[...,3],0);a[y+h:,:,3]=0
    # kill leftover pink in the soft edge
    f=a.astype(np.float32);e=(a[...,3]<250)&(a[...,3]>0);pk=e&(f[...,2]>f[...,1]+18);f[...,2]=np.where(pk,f[...,1]+10,f[...,2]);a=f.clip(0,255).astype(np.uint8)
    a=a[max(0,y-4):y+h,max(0,x-4):x+w+4];k.webp(None,'bird.webp',92,im=a);(k.d/'_b.webp').unlink();print(a.shape)
    for a,b in(('d_stand','asleep-on-the-stand'),('d_bench','empty-bench'),('d_felt','felt')): k.webp(a+'.jpg',b+'.webp')
    def f(pg):
        c=pg.locator('h3').filter(has_text='Rivera').first;c.scroll_into_view_if_needed();b=c.bounding_box();d=pg.get_by_text('Amount due').first.bounding_box()
        pg.screenshot(path=str(k.d/'src/st.png'),full_page=True);s=pg.evaluate('scrollY');return b,d,s
    (b,d,s),e=k.app(f,520,1000,at='2027-03-02T09:00:00-08:00');print(b,d,s,e);im_=cv2.imread(str(k.d/'src/st.png'));im_=im_[int((b['y']+s-12)*2):int((d['y']+s+34)*2),44:-44];k.webp(None,'app-statement.webp',93,im=im_);print(im_.shape)
    sw_,wh,mo,ms=k.art('logo-stacked-white.svg'),k.art('logo-white.svg'),k.art('logo-stacked.svg'),k.art('mark-white.svg')
    s=k.scene('d_tote.jpg');k.save(k.ink_on(s,k.warp(s,sw_,c=(380,680),w=330),'print',.93,B),'scene-1.jpg')
    s=k.scene('d_back.jpg');k.save(k.ink_on(s,k.warp(s,wh,c=(505,330),w=520),'print',.94),'scene-2.jpg')
    s=k.scene('d_album.jpg');k.save(k.ink_on(s,k.warp(s,mo,c=(372,430),w=420),'print',.95),'scene-3.jpg')
    k.save(k.scene('d_stand.jpg'),'scene-4.jpg');k.save(k.scene('d_felt.jpg'),'scene-5.jpg')
_=cv2.imread(str(k.d/'bird.webp'),-1);FR=_.shape[0]/_.shape[1]
def pic(n,l,y,w,h,pos='50% 50%',z='cover'): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px;height:{h}px;background:url(../{n}) {pos}/{z};box-shadow:0 0 0 10px {B}"></div>'
def W(n,out,w,h,b): k.w(n,k.page(w,h,b).replace('fonts/','../fonts/'));k.shot(n,out,w,h)
W('src/wall.html','wall.jpg',1080,1350,staff(118,270,1080,th=7)+pic('scene-4.jpg',44,44,470,614,'30% 60%')+pic('scene-2.jpg',566,160,470,352,'50% 50%')+pic('scene-3.jpg',566,568,300,400,'46% 46%','430px')+pic('scene-1.jpg',110,716,404,540,'50% 62%')+pic('scene-5.jpg',566,1024,300,232,'50% 40%')+note(960,1198,110))
W('src/wallw.html','wall-wide.jpg',1640,924,staff(92,185,1640,th=6)+pic('scene-4.jpg',44,60,420,560,'30% 60%')+pic('scene-1.jpg',512,230,400,540,'50% 62%')+pic('scene-2.jpg',960,48,636,400,'50% 50%')+pic('scene-3.jpg',960,496,290,380,'46% 46%','410px')+pic('scene-5.jpg',1298,600,220,220,'50% 40%')+note(1590,740,70)+note(120,780,120)+note(330,740,120))
g=130;k.w('cover.html',k.page(1640,924,staff(220,g,1640)+on('Bill the lessons,',208,350,900,104,d='data-t="headline"',tag='h1')+on('not the rests.',208,480,900,104,d='data-t="headline"')+on('Month bills for',208,548,280,36,d='data-t="sub"',f='B')+on('music teachers.',208,600,280,36,d='data-t="sub"',f='B')+bird(1060,743,500)+note(1610,675,126)+note(100,545,126)+note(660,675,126)+note(880,610,126)))
k.w('og.html',k.page(1200,630,staff(150,100,1200,th=4)+k.lg('logo.svg',56,30,0)+on('Bill the lessons,',56,250,800,88)+on('not the rests.',56,350,800,88)+bird(760,553,390)+note(1150,500,96)+note(120,500,96)+note(300,450,96)+note(480,500,96)+k.lg('logo.svg',56,28,210)))
k.w('post-1.html',k.page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
k.w('post-2.html',k.page(1080,1350,on('Five',84,330,900,216)+on('Mondays.',84,540,920,190)+staff(640,130,1080,th=6)+''.join(note(150+i*195,y,188,T,n) for i,(y,n) in enumerate([(1095,'1'),(965,'8'),(900,'15'),(835,'22'),(705,'29')]))))
k.w('post-3.html',k.page(1080,1350,staff(210,130,1080,th=6,n=9)+bird(290,1250,760)+on('No lesson,',84,340,900,150)+on('no charge.',84,470,900,150)+f'<div class="a" style="left:0;top:1262px;width:1080px;height:0"></div>'+on('For days your studio is closed',86,588,620,40,f='B')))
k.w('post-4.html',k.page(1080,1350,ph('asleep-on-the-stand.webp',1080,0,-50)+t('Moved<br>lesson.<br>Same<br>price.',664,304,380,88,T,'transform:rotate(1.4deg);mix-blend-mode:multiply')))
bar=lambda y,a,n:staff(y,44,1080,th=4)+on(a,84,y+132,620,210)+on(n,700,y+88,340,38,f='B',x=f'background:{B};padding:0 10px;')
k.w('post-5.html',k.page(1080,1350,staff(160,48,1080,B,4)+staff(560,48,1080,B,4)+staff(960,48,1080,B,4)+''.join(t(a,84,y,760,230,c,f'text-shadow:0 0 0 {T};paint-order:stroke;-webkit-text-stroke:26px {T}',lh=1)+t(n,800,y+96,220,36,B,f'background:{T};padding:4px 8px',f='B',lh=1.2) for a,n,y,c in(('$160','4 lessons',142,B),('&minus;$40','1 credit',542,B),('$120','due (example)',942,Y))),T))
k.w('post-6.html',k.page(1080,1350,staff(150,130,1080,th=6,n=9)+on('Every date',84,280,920,140)+on('adds up.',84,410,920,140)+f'<div class="a" style="left:54px;top:520px;width:972px;background:{W_};padding:30px 32px;box-shadow:0 0 0 7px {T}"><img src="app-statement.webp" style="width:908px"></div>'+bird(770,420,210)))
k.w('post-7.html',k.page(1080,1350,ph('empty-bench.webp',1080,0,-40)+t('Who&rsquo;s<br>away this<br>month?',400,140,620,120,T,'mix-blend-mode:multiply')))
sw=lambda y,n,h,c,i:f'<div class="a" style="left:1240px;top:{y}px;width:360px;height:200px;background:{c};color:{i};font:700 20px/1.4 B;padding:24px">{n}<br>{h}</div>'
k.w('brand.html',k.page(1600,1200,staff(140,115,1240,th=5,n=5)+bird(90,605,560)+k.lg('mark.svg',740,290,420,f'background:{B};padding:10px')+f'<div class="a" style="left:0;top:800px;width:1240px;height:400px;background:{W_}"></div>'+k.lg('logo.svg',80,860,520)+t('A bird asleep on the line. The dot beside it makes the rest a little longer.',700,900,460,30,f='B',lh=1.45)
 +sw(0,'Old score cover',B,B,T)+sw(200,'Piano felt',T,T,B)+sw(400,'Breast yellow',Y,Y,T)+f'<div class="a" style="left:1240px;top:600px;width:360px;height:600px;background:{T}"></div>'+k.lg('logo-stacked-white.svg',1300,670,240)+t('Golos Text Black',1274,960,310,36,B)+t('Golos Text for dates and amounts. Tap a note and it becomes a rest.',1274,1020,300,22,B,f='B',lh=1.45)))
