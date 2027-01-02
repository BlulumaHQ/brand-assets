"""Shared helpers for venture brand kits: pages, logo inlining, logo-on-photo compositing, previews.
usage: from brandkit import Kit; k=Kit('slug',{'HD':('font-file',800,'Google Name')...})"""
import re,pathlib,io,cv2,numpy as np
from playwright.sync_api import sync_playwright
V=pathlib.Path(__file__).resolve().parent.parent
def _b(p): return p.chromium.launch(executable_path='/usr/bin/google-chrome' if pathlib.Path('/usr/bin/google-chrome').exists() else None,args=['--no-sandbox','--allow-file-access-from-files'])
class Kit:
    def __init__(s,slug,fonts,ink='#111',bg='#fff',photos='/home/claude/w/ph'):
        s.slug=slug;s.d=V/slug;s.fonts=fonts;s.ink=ink;s.bg=bg;s.ph=pathlib.Path(photos);s._art={}
        s.ff=''.join(f"@font-face{{font-family:{f};font-weight:{w};src:url(fonts/{n}-{w}.woff2)}}" for f,n,w,g in fonts)
        s.gf=''.join(f"@font-face{{font-family:'{g}';font-weight:{w};src:url({(s.d/'fonts').as_uri()}/{n}-{w}.woff2)}}" for f,n,w,g in fonts)
    def svg(s,n,style='',label=None):
        t=(s.d/n).read_text();t=re.sub(r'<\?xml.*?\?>','',t).strip()
        a=f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
        return t.replace('<svg ',f'<svg {a} style="display:block;{style}" ',1)
    def lg(s,n,l,t,w,x=''): return f'<div style="position:absolute;left:{l}px;top:{t}px;width:{w}px;{x}">{s.svg(n,"width:100%;height:auto")}</div>'
    def page(s,w,h,body,bg=None,css=''):
        return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>{s.slug}</title><style>{s.ff}*{{box-sizing:border-box;margin:0}}body{{position:relative;overflow:hidden;width:{w}px;height:{h}px;background:{bg or s.bg};color:{s.ink}}}.a{{position:absolute}}img{{display:block}}{css}</style><body>{body}</body></html>'''
    def w(s,n,t): (s.d/n).write_text(t)
    def webp(s,src,name,q=88,size=None,im=None):
        im=cv2.imread(str(s.ph/src),-1) if im is None else im
        if size: im=cv2.resize(im,size,interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(s.d/name),im,[cv2.IMWRITE_WEBP_QUALITY,q])
    # ---- compositing
    def scene(s,n,S=1.5): i=cv2.imread(str(s.ph/n));return cv2.resize(i,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    def art(s,n,w=1400):
        if (n,w) not in s._art:
            with sync_playwright() as p:
                b=_b(p);pg=b.new_page(viewport={'width':w,'height':w});pg.set_content(f'<body style="margin:0;background:transparent"><div style="width:{w}px">{(s.d/n).read_text()}</div><style>svg{{width:100%;height:auto;display:block}}</style>')
                r=pg.locator('svg').first.screenshot(omit_background=True);b.close()
            s._art[(n,w)]=cv2.imdecode(np.frombuffer(r,np.uint8),-1).astype(np.float32)/255
        return s._art[(n,w)]
    @staticmethod
    def warp(im,a,quad=None,c=None,w=None,rot=0,S=1.5,sag=0,sagw=1):
        """quad = 4 corners in source-photo px, or c=(cx,cy) + width w"""
        H,W=im.shape[:2];h0,w0=a.shape[:2]
        if quad is None:
            h=w*h0/w0;cx,cy=c;r=np.deg2rad(rot);R=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]])
            quad=[(R@np.array([x*w/2,y*h/2])+[cx,cy]) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
        q=np.float32(quad)*S
        k=max(1,w0/(np.linalg.norm(q[1]-q[0])+1))
        if k>1.3: a=cv2.resize(a,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA);h0,w0=a.shape[:2]
        pm=a.copy();pm[...,:3]*=pm[...,3:]
        M=cv2.getPerspectiveTransform(np.float32([[0,0],[w0,0],[w0,h0],[0,h0]]),q)
        o=cv2.warpPerspective(pm,M,(W,H),flags=cv2.INTER_LINEAR)
        if sag:
            X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));u=np.clip((X-c[0]*S)/(sagw*S),-.99,.99)
            o=cv2.remap(o,X,(Y+sag*S*(1-np.sqrt(1-u*u))).astype(np.float32),cv2.INTER_LINEAR)
        o[...,:3]=np.where(o[...,3:]>.004,o[...,:3]/np.maximum(o[...,3:],.004),0);return o
    @staticmethod
    def ink_on(im,L,mode='print',op=.94,tint=None):
        """print: follows light and texture; emboss: cut in; thread: stitched; chalk: dry, broken"""
        al=L[...,3];col=L[...,:3] if tint is None else np.ones_like(L[...,:3])*np.array([int(tint[i:i+2],16) for i in(5,3,1)],np.float32)/255
        g=cv2.cvtColor(im.astype(np.float32),cv2.COLOR_BGR2GRAY);b=cv2.GaussianBlur(g,(0,0),25);m=al>.5
        med=np.median(b[m]) if m.any() else .5;sh=np.clip(b/med,.55,1.25);tx=np.clip(1+(g-cv2.GaussianBlur(g,(0,0),3))*1.4,.6,1.4)
        rng=np.random.default_rng(4)
        if mode=='print': a=al*op;c=col*(sh*tx)[...,None]
        elif mode=='thread':
            H,W=g.shape;X,Y=np.meshgrid(np.arange(W),np.arange(H));st=.88+.12*np.sin((X*.9+Y*1.9)*.95)
            s2=np.clip(cv2.GaussianBlur(np.roll(np.roll(al,4,0),3,1),(0,0),2.5)-al,0,1);im=im*(1-s2[...,None]*.5);a=al;c=col*(sh*st)[...,None]
        elif mode=='chalk':
            n=cv2.GaussianBlur(rng.random(g.shape).astype(np.float32),(0,0),1.3);n=(n-n.mean())/n.std();a=al*np.clip(.86+n*.28-(g-b)*2,0,1)*op;c=col
        elif mode=='stamp':
            n=cv2.GaussianBlur(rng.random(g.shape).astype(np.float32),(0,0),2.2);n=(n-n.mean())/n.std();a=al*np.clip(.9+n*.16,0,1)*op;c=col*np.clip(g/ b,.5,1.2)[...,None];c=np.minimum(c,1);im2=im*(1-a[...,None])+(im*(.25+.75*c))*0+(c)*a[...,None];return im2
        elif mode=='emboss':
            e=cv2.GaussianBlur(al,(0,0),1.1);s1=np.roll(np.roll(e,4,0),3,1);hi=np.clip(s1-e,0,1)[...,None];dk=np.clip(e-s1,0,1)[...,None]
            base=im*(1-op*e[...,None])+(col*tx[...,None])*op*e[...,None] if tint else im*(1-.34*e[...,None])
            return base*(1-dk*.62)+hi*.32
        return im*(1-a[...,None])+c*a[...,None]
    def save(s,im,n,q=92): cv2.imwrite(str(s.d/n),(im.clip(0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
    def shot(s,html,out,w,h,jpg=True):
        with sync_playwright() as p:
            b=_b(p);pg=b.new_page(viewport={'width':w,'height':h});pg.goto((s.d/html).as_uri());pg.wait_for_timeout(400);r=pg.screenshot();b.close()
        im=cv2.imdecode(np.frombuffer(r,np.uint8),1);cv2.imwrite(str(s.d/out),im,[cv2.IMWRITE_JPEG_QUALITY,92])
    # ---- site preview with local fonts and files
    def preview(s,out='/tmp',act=None):
        h=(s.d/'index.html').read_text().replace(f'/a/{s.slug}/',s.d.as_uri()+'/').replace('loading="lazy"','')
        f=pathlib.Path(f'/home/claude/w/prev-{s.slug}.html');f.write_text('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><style>body{margin:0}'+s.gf+'</style>'+h);R=[]
        with sync_playwright() as p:
            b=_b(p)
            for w,hh in((1440,900),(390,844)):
                pg=b.new_page(viewport={'width':w,'height':hh});e=[];pg.on('pageerror',lambda x:e.append(str(x)));pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(('file:','data:')) else r.abort())
                pg.goto(f.as_uri());pg.wait_for_timeout(1500)
                if act: R.append(act(pg))
                pg.screenshot(path=f'{out}/{s.slug}-{w}.png',full_page=True);R.append((pg.evaluate('[document.documentElement.scrollWidth,document.documentElement.scrollHeight]'),e))
            b.close()
        return R
    def app(s,fn,w=900,h=1100,tz='America/Vancouver',at=None):
        import datetime
        with sync_playwright() as p:
            b=_b(p);c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,timezone_id=tz);pg=c.new_page();e=[];pg.on('pageerror',lambda x:e.append(str(x)))
            if at: pg.clock.install(time=at)
            pg.goto((s.d/'app.html').as_uri());pg.add_style_tag(content=s.gf);pg.wait_for_timeout(500);r=fn(pg);b.close();return r,e
def sheet(slug,out='/tmp/a.png'):
    from PIL import Image
    d=V/slug;c=Image.new('RGB',(1960,1570),'#888')
    def p(n,x,y,w,h):
        if (d/n).exists(): i=Image.open(d/n).convert('RGB');i.thumbnail((w,h));c.paste(i,(x,y))
    p('cover.jpg',0,0,960,541);p('cover-check.jpg',968,0,500,541);p('og.png',1475,0,480,260)
    for k in range(7): p(f'post-{k+1}.png',(k%4)*410,548+(k//4)*512,402,505)
    p('brand.png',1235,1062,720,500);c.save(out)
BASE='''#v{background:var(--bg);color:var(--ink);font:400 19px/1.55 var(--body);overflow:hidden}
#v *{box-sizing:border-box}
#v h1,#v h2,#v h3,#v .h{font-family:var(--head);font-weight:var(--hw,400);margin:0;line-height:var(--hl,1.06);letter-spacing:var(--ht,0)}
#v p{margin:16px 0 0;max-width:58ch}
#v img{display:block;max-width:100%;height:auto}
#v a{color:inherit}
#v .wrap{max-width:1240px;margin:0 auto;padding:0 28px}
#v .test{background:var(--ink);color:var(--bar,#fff);font-weight:700;font-size:15px;text-align:center;padding:8px 14px}
#v .top{display:flex;justify-content:space-between;align-items:center;gap:20px}
#v .btn{display:inline-flex;align-items:center;justify-content:center;min-height:58px;padding:13px 30px;border-radius:var(--r,10px);background:var(--btn,var(--ink));color:var(--btnt,#fff);font:700 20px/1.2 var(--body);text-decoration:none;border:0;cursor:pointer}
#v .btn:hover{filter:brightness(1.12)}
#v .btn:active{transform:translateY(2px)}
#v :focus-visible{outline:4px solid var(--focus,var(--ink));outline-offset:3px}
#v form label{display:block;font-weight:700;margin:18px 0 6px}
#v input[type=email],#v input[type=date],#v input[type=text],#v textarea,#v select{width:100%;font:400 18px var(--body);padding:13px;min-height:54px;border:2px solid var(--ink);border-radius:var(--r,10px);background:#fff;color:#1c1c1c}
#v .consent{display:flex;gap:12px;font-weight:400;font-size:17px}
#v .consent input{width:24px;height:24px;flex:none}
#v form .btn{margin-top:18px}
#v .hp{position:absolute;left:-9999px}
#v summary{cursor:pointer;min-height:54px}
#v .fine{font-size:16px}
@media(max-width:820px){#v{font-size:18px}#v .wrap{padding:0 20px}#v .top .btn{font-size:17px;padding:10px 16px;min-height:50px;white-space:nowrap}}
@media(prefers-reduced-motion:reduce){#v *{animation:none!important;transition:none!important}}
'''
def form(msg='What gets in your way? (optional)'): return f'''<form data-signup data-ok="Thanks. You are on the list.">
<label for="e">Email</label><input id="e" type="email" name="email" required autocomplete="email">
<label for="n">{msg}</label><textarea id="n" name="note" rows="3"></textarea>
<label class="consent"><input type="checkbox" name="consent" value="1" required><span>I agree to receive email updates about this project from Bluluma Design. I can unsubscribe at any time.</span></label>
<input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn" type="submit">Send</button>
</form>'''
def faq(qs,cls='q'): return ''.join(f'<details class="{cls}"{" open" if i==0 else ""}><summary>{a}</summary><p>{b}</p></details>' for i,(a,b) in enumerate(qs))
def site(k,google,vars_,css,body,js=''):
    k.w('index.html',f"<style>\n@import url('https://fonts.googleapis.com/css2?family={google}&display=swap');\n#v{{{vars_}}}\n{BASE}{css}</style>\n<div id=\"v\" >\n<div class=\"test\" id=\"top\">Early test. Free to use while we test.</div>\n{body}\n</div>"+(f'\n<script>\n(function(){{{js}}})();\n</script>' if js else ''))
def im(k,n,alt,x='loading="lazy"'):
    from PIL import Image
    w,h=Image.open(k.d/n).size;return f'<img src="/a/{k.slug}/{n}" width="{w}" height="{h}" alt="{alt}" {x}>'
def circle(k,src,out,c,r,size=640):
    a=cv2.imread(str(k.ph/src));H,W=a.shape[:2];Y,X=np.mgrid[:H,:W];al=np.clip(r-np.hypot(X-c[0],Y-c[1])+.5,0,1)
    o=np.dstack([a,(al*255).astype(np.uint8)]);R=r+2;o=o[int(c[1]-R):int(c[1]+R),int(c[0]-R):int(c[0]+R)];k.webp(None,out,90,(size,size),im=o)
def key(k,src,out,lo=7,hi=42,crop=None,border=None):
    """cut a subject out of a flat paper background"""
    import sys;sys.path.insert(0,'/home/claude/w')
    im_=cv2.imread(str(k.ph/src)).astype(np.float32);h,w=im_.shape[:2]
    bd=np.concatenate([im_[:30].reshape(-1,3),im_[:,:30].reshape(-1,3),im_[:,-30:].reshape(-1,3)]);med=np.median(bd,0)
    lab=cv2.cvtColor(im_/255,cv2.COLOR_BGR2LAB);ml=cv2.cvtColor((med/255).reshape(1,1,3).astype(np.float32),cv2.COLOR_BGR2LAB)[0,0]
    m=(np.linalg.norm((lab-ml)*[.45,1,1],axis=2)<16).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(m);keep=np.zeros_like(m)
    for i in range(1,n):
        if st[i,4]>1500: keep[l==i]=1
    idx=cv2.erode(keep,np.ones((5,5)))>0;yy,xx=np.mgrid[:h,:w];X=np.stack([np.ones_like(xx),xx/w,yy/h,(xx/w)**2,(yy/h)**2,xx*yy/w/h],-1).astype(np.float32)
    C=np.linalg.lstsq(X[idx],im_[idx],rcond=None)[0];bg=(X@C).clip(0,255).astype(np.float32);bl=cv2.cvtColor(bg/255,cv2.COLOR_BGR2LAB)
    d=np.linalg.norm((lab-bl)*[.45,1,1],axis=2);a=np.clip((d-lo)/(hi-lo),0,1);inner=cv2.erode(1-cv2.dilate(keep,np.ones((3,3))),np.ones((11,11)));a=np.maximum(a,inner);a[cv2.erode(keep,np.ones((9,9)))>0]=0
    al=a[...,None];fg=np.where(al>.03,(im_-(1-al)*bg)/np.maximum(al,.03),im_).clip(0,255);o=np.dstack([fg,a*255]).astype(np.uint8)
    if crop: o=o[crop[1]:crop[3],crop[0]:crop[2]]
    k.webp(None,out,92,im=o);return o.shape
def kit(slug,ink,posts,ai,name_note,**f):
    """posts: list of (english, chinese, hashtags). the first-comment line is added here."""
    import json,re
    d=pathlib.Path(__file__).resolve().parents[1]/slug;out=[]
    for i,(en,zh,tags) in enumerate(posts,1):
        for t in(en,zh): assert '\n' in t,(slug,i)
        e=en.rsplit('\n',1);z=zh.rsplit('\n',1)
        p={'img':f'post-{i}.png','text':f"{e[0]}\nThe link is in the first comment. {e[1]}\n\n{z[0]}\n連結放在第一則留言。{z[1]}\n\n{tags}",'first_comment':f'https://ventures.designpreview.dev/{slug}?utm_source=facebook&utm_medium=organic&utm_campaign=post-{i}'}
        assert e[1].rstrip().endswith('?') and z[1].rstrip().endswith('？'),(slug,i)
        if i in ai: p['ai_photo']=True
        out.append(p)
    assert len(out)==7 and len(f['bio'])<=101,len(f['bio'])
    k={**f,'usernames':f.get('usernames') or [slug.replace('-',''),slug.replace('-','')+'app','try'+slug.replace('-','')],'avatar':'avatar.png','cover':'cover.jpg','cover_check':'cover-check.jpg','brand':'brand.png','wall':'wall.jpg',
       'name_check':name_note+'\n有 AI 照片的貼文：第 '+'、'.join(map(str,ai))+' 篇；封面和這些貼文發佈時要開 AI 標示','posts':out,
       'logos':[{'label':'主要 logo','file':'logo.svg'},{'label':'直排','file':'logo-stacked.svg'},{'label':'單色','file':'logo-mono.svg'},{'label':'深色底','file':'logo-white.svg','bg':ink}]}
    (d/'kit.json').write_text(json.dumps(k,ensure_ascii=False,indent=1));print('kit ok',slug)
