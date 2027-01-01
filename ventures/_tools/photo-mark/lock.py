from geo import *;from marks import *
from fontTools.ttLib import TTFont
import json,io
from PIL import Image
def word(font,text,cap=100,track=0):
    f=TTFont(f'fonts/{font}.woff2');gs=f.getGlyphSet();cm=f.getBestCmap();o=f['OS/2']
    b=gs[cm[ord('H')]];from fontTools.pens.boundsPen import BoundsPen;bp=BoundsPen(gs);b.draw(bp);s=cap/bp.bounds[3];x=0;out=[]
    for ch in text:
        g=cm[ord(ch)];p=Path();gs[g].draw(TransformPen(p.getPen(glyphSet=gs),(s,0,0,-s,x,0)));
        if ch!=' ': p=U(p,p); 
        out.append(p if ch!=' ' else None);x+=gs[g].width*s+track*cap/100
    return out
def fill(p): # drop counters: keep only outer contours
    a=None
    for c in P0(p).contours:
        q=Path(c) if not isinstance(c,Path) else c
        a=q if a is None else OP(a,q,pathops.PathOp.UNION)
    return a
def UU(L): return U(*[p for p in L if p is not None])
def bb(p): return p.bounds
def dome(x,y,w,h): return P(f'M{x-w/2} {y+h/2}V{y}C{x-w/2} {y-h*.75} {x+w/2} {y-h*.75} {x+w/2} {y}V{y+h/2}Z')
def place(parts,x,y,h=None):
    b=[p.bounds for p,_ in parts];x0=min(v[0] for v in b);y0=min(v[1] for v in b);y1=max(v[3] for v in b);s=h/(y1-y0) if h else 1
    return [(T(p,s,0,0,s,x-x0*s,y-y0*s),c) for p,c in parts]
def size(parts): 
    b=[p.bounds for p,_ in parts];return min(v[0] for v in b),min(v[1] for v in b),max(v[2] for v in b),max(v[3] for v in b)
def horiz(mark,wd,mh,gap):
    m=place(mark,0,0,mh);x0,y0,x1,y1=size(m);a=size(wd);cy=(a[1]+a[3])/2
    return m+[(T(p,1,0,0,1,x1+gap-a[0],mh/2-cy),c) for p,c in wd]
def stack(mark,wd,mh,gap):
    m=place(mark,0,0,mh);x0,y0,x1,y1=size(m);a=size(wd)
    return m+[(T(p,1,0,0,1,x1/2-(a[0]+a[2])/2,mh+gap-a[1]),c) for p,c in wd]
def two(l1,l2,dy): return l1+[(T(p,1,0,0,1,0,dy),c) for p,c in l2]
LK={}
def w_dogs():
    L=word('bowlby-one-400','bothbowls',100,1);o=[]
    for i,p in enumerate(L):
        if i in(1,5):
            a=fill(p);b=bb(a);cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;w=(b[2]-b[0])*.27;t=cy-10;p=X(a,P(f'M{cx-w} {t}H{cx+w}C{cx+w} {t+22} {cx+w*.62} {t+31} {cx+w*.45} {t+32}H{cx-w*.45}C{cx-w*.62} {t+31} {cx-w} {t+22} {cx-w} {t}Z'))
        o.append(p)
    return [(UU(o[:4]),'#1D1A1B'),(UU(o[4:]),'#F2542D')]
def w_ferry():
    F=UU(word('lilita-one-400','Ferry',100,1));m=UU(word('lilita-one-400','Small',52,2));b=bb(F);a=bb(m)
    return [(T(m,1,0,0,1,b[0]-a[0]+2,b[1]-16),'#B5176F'),(F,'#16233A')]
def w_tank():
    L=word('special-gothic-expanded-one-400','Tankline',100,1);return [(UU(L[:4]),'#23272B'),(UU(L[4:]),'#C2122F')]
def w_rest():
    L=word('golos-text-900','dotted rest',100,0)
    a=fill(L[1]);b=bb(a);cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;r=(b[2]-b[0])
    L[1]=X(a,S(f'M{cx-r*.24} {cy-3}Q{cx} {cy+18} {cx+r*.24} {cy-3}',10))
    e=bb(L[-1])[2];return [(UU(L),'#0B4F5C')]
def w_rest2():
    p=w_rest()[0][0];L=word('golos-text-900','dotted rest',100,0);c=(bb(L[5])[2]+bb(L[7])[0])/2;b=bb(p)
    a=I(p,R(b[0]-5,b[1]-5,c-b[0]+5,300));q=I(p,R(c,b[1]-5,b[2]-c+5,300));return [(a,'#0B4F5C'),(T(q,1,0,0,1,bb(a)[0]-bb(q)[0],124),'#0B4F5C')]
def w_split():
    L=word('chivo-900','splityard',100,0);l,i=bb(L[2]),bb(L[3]);w=l[2]-l[0]
    L[2]=R(l[0],l[1]-4,w,-l[1]+4+22,2)
    return [(UU(L[:5]),'#2B1D14'),(UU(L[5:]),'#0A9B4B')]
def w_slab():
    a=UU(word('hanken-grotesk-800','Slabday',100,0));L=word('hanken-grotesk-800','Slabday',100,0);l=bb(L[1]);
    for k,q in ((3,0),(4,1)):
        b=bb(L[k]);st=bb(I(L[k],R(b[0]-5,b[1]+4,200,6)));w=st[2]-st[0];x=st[0]
        L[k]=U(I(L[k],R(b[0]-9,-76,200,120)),R(x,b[1]-16,w,60,w/2))
    return [(UU(L),'#2E343A')]
def w_tenth():
    f='m-plus-rounded-1c-900';L=word(f,"Tenth's",100,0);M_=word(f,'Ours',100,0);a=fill(M_[0]);b=bb(a);cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;r=(b[2]-b[0])*.29
    M_[0]=X(a,P(f'M{cx-r} {cy-7}H{cx+r}C{cx+r} {cy+r*1.15} {cx-r} {cy+r*1.15} {cx-r} {cy-7}Z'))
    r2=r-5;y=cy-2;bw=P(f'M{cx-r2} {y}H{cx+r2}C{cx+r2} {y+r2*1.1} {cx-r2} {y+r2*1.1} {cx-r2} {y}Z')
    return [(UU(L),'#3A1C10')],[(UU(M_),'#3A1C10'),(bw,'#D9A514')]
def w_cuts():
    L=word('darker-grotesque-900','Cuts a Day',100,0)
    a=fill(L[5]);b=bb(a);a=X(a,dome((b[0]+b[2])/2-2,b[3]-24,(b[2]-b[0])*.42,20)) if 0 else L[5]
    return [(UU([p for i,p in enumerate(L) if i!=5]),'#211A1D'),(a,'#8C1C2E')]
def w_buzz():
    L=word('league-gothic-400','Buzzerslide',100,3);i=8;cs=list(P0(L[i]).contours);b=bb(L[i]);st=min(cs,key=lambda c:-Path(c).bounds[3] if not isinstance(c,Path) else -c.bounds[3]);sb=st.bounds
    cx=(sb[0]+sb[2])/2;y=sb[1]-5
    L[i]=Path(st) if not isinstance(st,Path) else st
    bt=U(P(f'M{cx-11} {y-7}A11 11 0 0 1 {cx+11} {y-7}Z'));bs=R(cx-13,y-5,26,5,1.5)
    return [(UU(L),'#1D1D1F'),(T(bt,1.15,0,0,1.15,-.15*cx,4-.15*y),'#E5173F')]
def build():
    d={}
    d['bothbowls']=(dogs(),horiz(dogs(),w_dogs(),225,42),stack(dogs(),w_dogs(),330,60))
    d['small-ferry']=(ferry(),horiz(ferry(),w_ferry(),185,40),stack(ferry(),w_ferry(),190,42))
    d['tankline']=(snail(),horiz(snail(),w_tank(),170,48),stack(snail(),w_tank(),280,60))
    d['dotted-rest']=(bird(),horiz(bird(),w_rest2(),240,56),stack(bird(),w_rest(),310,60))
    d['splityard']=(beaver(),horiz(beaver(),w_split(),190,40),stack(beaver(),w_split(),220,50))
    d['slabday']=(slab(),horiz(slab(),w_slab(),200,46),stack(slab(),w_slab(),280,60))
    a,b=w_tenth();t=two(a,b,122);d['tenths-ours']=(bow(),horiz(bow(),t,205,46),stack(bow(),t,270,52))
    d['cuts-a-day']=(barber(),horiz(barber(),w_cuts(),200,42),stack(barber(),w_cuts(),300,52))
    d['buzzerslide']=(slide(),horiz(slide(),w_buzz(),175,36),stack(slide(),w_buzz(),250,48))
    return d
def ras(f,w,bg=None):
    return Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-w',str(w),f]+(['-b',bg] if bg else []),capture_output=True).stdout)).convert('RGBA')
if __name__=='__main__':
    c=Image.new('RGB',(1500,1500),'white')
    for i,(k,(m,h,s)) in enumerate(build().items()):
        save(k+'-mark',m);save(k+'-h',h,2);save(k+'-v',s,2)
        x,y=i%2*750,i//2*300;im=ras(f'm/{k}-h.svg',480);c.paste(im,(x+20,y+30),im)
        im=ras(f'm/{k}-v.svg',400);im.thumbnail((190,250));c.paste(im,(x+530,y+20),im)
        im=ras(f'm/{k}-h.svg',110);c.paste(im,(x+20,y+255),im)
    c.save('m/lock.png')
