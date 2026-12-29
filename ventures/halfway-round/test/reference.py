"""Independent expected screen text (exact fractions and brute force, not the app's formulas)."""
import math, random
from fractions import Fraction as F
IN=254000; MM=10000
PAPER={'letter':(2159000,2794000),'a4':(2100000,2970000)}
def fl(x): return math.floor(x)
def near(u,st): return fl(F(u)/st+F(1,2))
def down(u,st): return fl(F(u)/st)
def dec(u,unit,isH=False):
    st=254 if unit=='in' else 1000
    n=down(u,st) if isH else near(u,st)
    return f'{n//1000}.{n%1000:03d} in' if unit=='in' else f'{n//10}.{n%10} mm'
def frac(n):
    q=F(n,16); w=q.numerator//q.denominator; r=q-w
    if not r: return str(w)
    return (f'{w} ' if w else '')+f'{r.numerator}/{r.denominator}'
def calc(j):
    C=math.pi*j['measure'] if j['mode']=='d' else j['measure']
    H=j['height']-j['top']-j['bottom']; x=j['extra']
    if not (0.5*IN<=C<=60*IN) or not (0<j['height']<=40*IN) or H<=0: return None
    if j['style']=='full':
        if x>C/2: return None
        W=C+x
    elif j['style']=='gap':
        if not 0<x<C: return None
        W=C-x
    else:
        if not 0<x<=C: return None
        W=x
    D=C/math.pi
    look=D if W>=C/2 else D*math.sin(math.pi*W/C)
    zlook=D*math.sqrt(2)/2 if W>=C/4 else D*math.sin(math.pi*W/C)
    return dict(C=C,H=H,W=W,D=D,look=look,front=C/2 if W>C/2 else W,zone=C/4 if W>C/4 else W,zlook=zlook)
def place(space,size,gap):
    n=0;pos=0
    while pos+size<=space+0.001: n+=1; pos+=size+gap
    return n
def screen(s,j):
    r=calc(j)
    if not r: return None
    u=s['unit'];W=r['W'];H=r['H'];nh=down(H,15875)
    out={'a-dec':dec(W,u)+' x '+dec(H,u,True),
      'a-16':f'To the 1/16 in: {frac(near(W,15875))} x {frac(nh)} in'+(' (the height is under 1/16 in)' if nh==0 else ''),
      'a-see':f"Seen straight on: the middle {dec(r['front'],u)} of the label shows. It looks {dec(r['look'],u)} wide.",
      'a-zone':f"Keep the name and key words in the middle {dec(r['zone'],u)} (looks {dec(r['zlook'],u)} wide). There the glass is turned 45 degrees or less from you."}
    if j['style']=='full': out['a-seam']=f"Seam: middle of the back. The ends overlap {dec(j['extra'],u)}."
    elif j['style']=='gap': out['a-seam']=f"Gap of {dec(j['extra'],u)} at the middle of the back."
    else: out['a-seam']=f"No seam. Each end is {fl(F(W)*180/F(r['C'])+F(1,2))} degrees round from the front."
    pw,ph=PAPER[s['paper']];m=s['margin'];g=s['space'];uw=pw-2*m;uh=ph-2*m
    up=place(uw,W,g)*place(uh,H,g);side=place(uw,H,g)*place(uh,W,g);best=max(up,side)
    out['sheet']=(f"{best} labels per sheet, {'turned sideways' if side>up else 'upright'} (upright {up}, sideways {side}). Home printers may not print close to the edge." if best else 'This label does not fit on one sheet at this margin.')
    sm=max(m,5*MM);L=pw-2*sm
    if H>ph-2*sm-45*MM or L<=20*MM: out['stripnote']='No strip: the label is too tall for this paper, or the margin is too wide.';out['parts']=0
    else:
        n=1
        if W>L+0.001:
            end=L
            while end<W-1e-6: end+=L-10*MM; n+=1
        out['parts']=n
        out['stripnote']=f'Longer than the page: prints in {n} parts with join lines.' if n>1 else 'Prints in one piece.'
    return out
def rand(rng):
    unit=rng.choice(['in','mm'])
    step=rng.choice([15875,254,1000,100,1])
    def L(lo,hi): return max(int(lo*IN), round(rng.uniform(lo,hi)*IN/step)*step)
    mode=rng.choice('cd'); m=L(.5,19) if mode=='d' else L(.5,60)
    if rng.random()<.6: m=L(1,5) if mode=='d' else L(3,16)
    C=math.pi*m if mode=='d' else m
    h=L(.3,12); style=rng.choice(['full','gap','front'])
    ex=L(0,min(1,C/IN/2)) if style=='full' else L(.02,C/IN*.95)
    j=dict(id='r1',name='R',mode=mode,measure=m,height=h,top=L(0,h/IN*.45),bottom=L(0,h/IN*.45),style=style,extra=ex)
    s=dict(v=1,rev=0,unit=unit,paper=rng.choice(['letter','a4']),margin=L(0,1),space=L(0,.5),sel='r1',jars=[j])
    return s,j
def imgtext(iw,ih,W,H,u):
    s=(F(iw,ih)/(F(W)/F(H))-1)*100
    lim=min(F(iw)*IN/F(W),F(ih)*IN/F(H)); d=fl(lim)
    lvl='sharp enough (300 or more).' if d>=300 else 'may print a little soft (under 300).' if d>=200 else 'likely blurry (under 200). Use a bigger picture.'
    mt='Its shape matches the label.' if abs(s)<=2 else f"Shape does not match. To fill the label it is {'squeezed narrower' if s>0 else 'stretched wider'} (difference {abs(float(s)):.1f}%). Make art {dec(W,u)} x {dec(H,u,True)}."
    return f'Picture: {iw} x {ih} pixels. {mt} {d} dpi at this size: {lvl}'
