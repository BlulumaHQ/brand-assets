import json,asyncio,cv2,numpy as np
from playwright.async_api import async_playwright
S=json.load(open('slides.json'))
F="node_modules/@fontsource/"
CSS=f"""
@font-face{{font-family:IT;font-weight:700;src:url({F}inter-tight/files/inter-tight-latin-700-normal.woff2)}}
@font-face{{font-family:IT;font-weight:400;src:url({F}inter-tight/files/inter-tight-latin-400-normal.woff2)}}
@font-face{{font-family:IS;font-style:italic;src:url({F}instrument-serif/files/instrument-serif-latin-400-italic.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1350px;overflow:hidden;background:#0E1220;position:relative;color:#fff}}
.p{{position:absolute;inset:0;background-size:cover}}
.g{{position:absolute;left:0;right:0;height:620px}}.t .g{{top:0;background:linear-gradient(#0E1220d9,#0E1220b0 55%,#0E122000)}}.b .g{{bottom:0;background:linear-gradient(#0E122000,#0E1220c0 35%,#0E1220ee)}}
.f{{position:absolute;left:0;right:0;bottom:0;height:200px;background:linear-gradient(#0E122000,#0E1220e6)}}
.x{{position:absolute;left:76px;right:76px}}.t .x{{top:88px}}.b .x{{bottom:176px}}
h1{{font:700 112px/1.2 'Noto Serif CJK TC';letter-spacing:.01em}}
p{{font:400 39px/1.55 'Noto Sans CJK TC';margin-top:22px;color:#e9ecf4}}
.en h1{{font:700 118px/1.02 IT;letter-spacing:-.035em}}.en h1 i{{font:italic 400 1.1em/0.9 IS;letter-spacing:-.02em}}
.en p{{font:400 39px/1.42 IT;margin-top:28px}}
mark{{background:#D7F25C;color:#0E1220;font-weight:700;padding:2px 18px 4px;margin:0 10px}}
.c .g{{height:430px}}.c .x{{top:76px}}.c h1{{font-size:98px}}.en.c h1{{font-size:104px}}
.l{{position:absolute;right:72px;bottom:52px;height:62px}}
"""
def phone(lang):
    im=cv2.imread('photos/4.png'); return im
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1350})
        # phone screens
        for lang,t in(('zh',('想請問明天還有位子嗎？','新訊息')),('en',('Hi, any opening tomorrow?','New message'))):
            open('ph.html','w').write(f"""<meta charset=utf8><body style="margin:0;width:390px;height:844px;background:linear-gradient(160deg,#c9d8f2,#8fa9d8 60%,#e8eefb);font-family:'Noto Sans CJK TC';color:#0E1220;text-align:center"><div style="font-size:104px;font-weight:500;padding-top:70px">11:04</div><div style="margin:60px 18px;background:#fff;border-radius:28px;padding:30px 24px;text-align:left;font-size:46px;line-height:1.3"><b>{t[1]}</b><br>{t[0]}</div></body>""")
            await pg.set_viewport_size({'width':390,'height':844}); await pg.goto('file:///home/claude/work/ph.html'); await pg.screenshot(path='ph.png')
            im=cv2.imread('photos/4.png'); hsv=im.max(2)
            # screen quad = bright region hull
            r=np.zeros_like(hsv); r[900:1130,260:640]=(im[900:1130,260:640].min(2)>120)*255
            r=cv2.morphologyEx(r,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); c=max(cv2.findContours(r,0,2)[0],key=cv2.contourArea)
            ap=cv2.approxPolyDP(cv2.convexHull(c),12,True)[:,0].astype(np.float32); print('quad',ap.tolist())
            L=ap[ap[:,0].argmin()];R=ap[ap[:,0].argmax()];T=ap[ap[:,1].argmin()];B=ap[ap[:,1].argmax()]
            ph=cv2.imread('ph.png'); M=cv2.getPerspectiveTransform(np.float32([[0,0],[390,0],[390,844],[0,844]]),np.float32([L,T,R,B]))
            M=np.diag([4.,4.,1.])@M; W=cv2.resize(cv2.warpPerspective(cv2.resize(ph,(390,844)),M,(4320,5400),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),(1080,1350),interpolation=cv2.INTER_AREA)
            m=cv2.GaussianBlur(cv2.dilate(cv2.drawContours(np.zeros_like(hsv),[c],-1,255,-1),np.ones((3,3))),(5,5),0)[...,None]/255.
            cv2.imwrite(f'photos/4{lang}.png',(im*(1-m)+W*m*.96).astype(np.uint8))
        await pg.set_viewport_size({'width':1080,'height':1350})
        import os
        for lang in('zh','en'):
            os.makedirs(f'out/{lang}',exist_ok=True)
            for i,(pos,h,s) in enumerate(S[lang]):
                ph=f'4{lang}' if i==4 else i
                open('s.html','w').write(f"<!doctype html><html lang='{'zh-Hant' if lang=='zh' else 'en'}'><meta charset=utf8><style>{CSS}</style><body class='{pos} {lang} {"c" if i==0 else ""}'><div class=p style='background-image:url(photos/{ph}.png)'></div><div class=g></div><div class=f></div><div class=x><h1>{h}</h1><p>{s}</p></div><img class=l src=logo-white.svg></body>")
                await pg.goto('file:///home/claude/work/s.html'); await pg.evaluate('document.fonts.ready')
                await pg.screenshot(path=f'out/{lang}/{i+1:02d}.png')
            ims=[cv2.imread(f'out/{lang}/{k:02d}.png') for k in range(1,9)]
            cv2.imwrite(f'out/sheet-{lang}.jpg',cv2.resize(np.vstack([np.hstack(ims[:4]),np.hstack(ims[4:])]),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
        await b.close()
asyncio.run(main())
