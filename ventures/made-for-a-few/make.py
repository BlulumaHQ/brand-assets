import cv2,numpy as np,pathlib
from playwright.sync_api import sync_playwright as P
D=pathlib.Path('/home/claude/brand-assets/ventures/made-for-a-few'); V=D.parent
INK='#1C1E3A';PINK='#FF7DB0'
svg=lambda n:(D/n).read_text()
CSS="*{box-sizing:border-box;margin:0}body{font-family:'Instrument Sans';color:%s;overflow:hidden}svg{display:block;width:100%%;height:auto}h1{font-weight:700;letter-spacing:-.028em;line-height:1}"%INK
def tabs(n,h,c,t='',torn=(),fs=20,mine=None):
    return f'<div style="display:grid;grid-template-columns:repeat({n},1fr);gap:3px;height:{h}px">'+''.join('<i></i>' if k in torn else f'<i style="background:{"#FFE27A" if k==mine else c};{"transform:translateY(34px);" if k==mine else ""}writing-mode:vertical-rl;display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:600;font-size:{fs}px">{t}</i>' for k in range(n))+'</div>'
with P() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files'])
    def render(html,out,w,h,trans=False,q=None):
        (D/'_t.html').write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{html}')
        g=b.new_page(viewport={'width':w,'height':h});g.goto((D/'_t.html').as_uri());g.wait_for_timeout(300)
        k=dict(path=str(out),omit_background=trans)
        if q:k.update(type='jpeg',quality=q)
        g.screenshot(**k);g.close()
    def onpaper(photo,quad,html,size,out,strength=.93):
        im=cv2.imread(str(D/photo));im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4)
        render(html,'/tmp/f/art.png',*size,trans=True);a=cv2.imread('/tmp/f/art.png',-1)
        w,h=size;M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad)*2)
        a=cv2.warpPerspective(a,M,(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA)
        al=cv2.GaussianBlur(a[...,3:].astype(np.float32)/255,(0,0),.7)[...,None]
        rgb=np.array([0x3A,0x1E,0x1C],np.float32)
        lum=im.astype(np.float32).mean(2,keepdims=True);tex=lum/np.maximum(cv2.GaussianBlur(lum,(0,0),25)[...,None],1)
        ink=np.clip(rgb*tex*1.1+8,0,255);r=im*(1-al*strength)+ink*al*strength
        r=cv2.resize(r.astype(np.float32),(1080,1350),interpolation=cv2.INTER_AREA);cv2.imwrite(str(out),np.clip(r,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,92])
    pole=[(167,82),(617,72),(621,506),(192,517)]; table=[(240,281),(610,277),(617,604),(232,603)]
    onpaper('photo-pole.jpg',pole,f'<div style="width:900px;height:870px;padding:120px 80px 0"><div style="width:740px">{svg("logo-stacked.svg")}</div></div>',(900,870),D/'wall.jpg')
    onpaper('photo-table.jpg',table,'<div style="width:900px;height:790px;padding:80px 70px"><h1 style="font-size:134px">What do you still work out on paper?</h1></div>',(900,790),D/'post-2.jpg')
    # post 3: Lidless photo + a torn strip
    import base64
    render(f'''<div style="position:absolute;inset:0;background:url(../lidless/photo-hand.jpg) 50% 30%/cover"></div>
     <div style="position:absolute;left:70px;top:92px;width:800px;background:{PINK};padding:44px 48px 58px;transform:rotate(-2deg);clip-path:polygon(0 0,100% 0,100% 90%,94% 97%,88% 89%,81% 98%,73% 90%,66% 97%,58% 89%,50% 98%,42% 90%,35% 97%,27% 89%,19% 98%,12% 90%,6% 97%,0 90%)"><h1 style="font-size:92px">Do I own this one already?</h1></div>''',D/'post-3.jpg',1080,1350,q=92)
    # post 4: honest scoreboard, one sheet, nobody tore anything
    render(f'''<div style="position:absolute;inset:0;background:#C6D6E0"></div>
     <div style="position:absolute;left:110px;top:110px;width:860px;transform:rotate(1.2deg)"><div style="background:{PINK};padding:78px 70px 60px;height:700px"><h1 style="font-size:150px">Day one.<br>Zero<br>sign&#8209;ups.</h1><p style="font-size:38px;font-weight:500;margin-top:44px;line-height:1.3">Please take one. It&#8217;s getting awkward.</p></div>{tabs(8,300,PINK,'take one',(),34,3)}</div>
     <div style="position:absolute;left:475px;top:78px;width:150px;height:46px;background:#E9E2C4;transform:rotate(-3deg)"></div>
     <div style="position:absolute;left:110px;bottom:64px;width:330px">{svg("logo.svg")}</div>''',D/'post-4.jpg',1080,1350,q=92)
    # cover: board, big sheet left, tool flyers bleeding right
    def fl(s,c,x,y,r,w=300,pin='#E0313F'):
        return f'<div data-screen style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)"><div style="background:{c};height:168px;padding:44px 26px 20px"><img src="../{s}/logo.svg" style="width:100%;height:100%;object-fit:contain"></div>{tabs(6,84,c,"",(hash(s)%6 if 0 else len(s)%6,))}<b style="position:absolute;left:50%;top:-6px;width:20px;height:20px;border-radius:50%;background:{pin};box-shadow:inset -3px -3px 0 rgba(0,0,0,.22),1px 5px 3px rgba(0,0,0,.35)"></b></div>'
    cork='#8A6237;background-image:radial-gradient(#7a552e 1.6px,transparent 2px),radial-gradient(#a47948 1.4px,transparent 1.9px);background-size:12px 14px,17px 9px'
    cover=f'''<div style="position:absolute;inset:0;background:{cork}"></div>
     {fl('halfpan','#FFE27A',1090,-60,2.2)}{fl('lidless','#fff',1420,20,-2)}{fl('burrlog','#CFE6F5',1080,236,-1.6)}{fl('toeboard','#FFCBA6',1405,322,1.8)}{fl('tentpeg','#fff',1095,528,1.4)}{fl('tubside','#CDEBD3',1420,622,-1.4)}{fl('last-one-out','#fff',1100,812,-1)}{fl('windowpass','#FFE27A',-190,90,2)}{fl('lastfew','#CDEBD3',-200,420,-2)}{fl('sendby-friday','#fff',-190,730,1.6)}
     <div style="position:absolute;left:150px;top:150px;width:890px;transform:rotate(-.6deg)"><div style="background:{PINK};height:440px;padding:62px 60px 0"><h1 data-t="headline" style="font-size:108px">Tell us the<br>annoying part.</h1><p data-t="sub" style="font-size:40px;font-weight:500;line-height:1.25;margin-top:26px">Every week we pick one and build it.</p></div>{tabs(9,250,PINK,'',(),20,2)}</div>'''
    (D/'cover.html').write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{cover}')
    og=f'''<div style="position:absolute;inset:0;background:{cork}"></div><div style="position:absolute;left:90px;top:56px;width:1020px;transform:rotate(-.8deg)"><div style="background:{PINK};height:400px;padding:56px 64px"><div style="width:400px">{svg('logo.svg')}</div><h1 style="font-size:112px;margin-top:44px">Tell us the annoying part.</h1></div>{tabs(9,130,PINK,'',(),20,4)}</div>'''
    (D/'og.html').write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{og}')
    sw=''.join(f'<div style="background:{c};height:150px;display:flex;align-items:end;padding:14px;font-weight:600;font-size:18px;color:{t}">{n}<br>{c}</div>' for n,c,t in(('Flyer pink',PINK,INK),('Pen ink',INK,'#fff'),('Laundromat wall','#C6D6E0',INK),('Copy yellow','#FFE27A',INK),('Copy green','#CDEBD3',INK),('Copy peach','#FFCBA6',INK)))
    (D/'brand.html').write_text(f'''<!doctype html><meta charset="utf-8"><style>{CSS}</style><div style="position:absolute;inset:0;background:#C6D6E0"></div>
     <div style="position:absolute;left:60px;top:60px;width:900px;transform:rotate(-.5deg)"><div style="background:{PINK};height:420px;padding:120px 70px">{svg('logo.svg')}</div>{tabs(9,180,PINK,'',(),20,4)}</div>
     <div style="position:absolute;left:1010px;top:60px;width:530px;height:330px;background:{INK};padding:80px 90px">{svg('logo-stacked.svg').replace(INK,PINK)}</div>
     <div style="position:absolute;left:1010px;top:410px;width:255px;height:255px">{svg('avatar.svg')}</div><div style="position:absolute;left:1285px;top:410px;width:255px;height:255px;background:#fff;padding:112px 24px">{svg('logo-mono.svg')}</div>
     <img src="wall.jpg" style="position:absolute;right:60px;top:690px;width:530px;height:450px;object-fit:cover;object-position:50% 20%">
     <div style="position:absolute;left:60px;top:716px;width:900px"><div style="display:grid;grid-template-columns:repeat(6,1fr);gap:4px">{sw}</div>
     <div style="display:flex;gap:44px;margin-top:34px;align-items:end"><h1 style="font-size:150px;line-height:.8">Aa</h1><div style="font-size:22px;line-height:1.4"><b>Instrument Sans</b>, Bold for headlines, Regular for text.<br>The logo letters are drawn: solid paper, one scissor cut.</div></div>
     <p style="font-size:26px;line-height:1.35;margin-top:34px;font-weight:500">The m is cut like a flyer: three strips, and the middle one is already being pulled.</p></div>''')
    (D/'_t.html').unlink()
