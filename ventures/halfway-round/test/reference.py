"""Independent expected screen text (exact fractions and brute force, not the app's formulas)."""
import math, random
from fractions import Fraction as F
IN=254000; MM=10000
PAPER={'letter':(2159000,2794000),'a4':(2100000,2970000)}
def fl(x): return math.floor(x)
def near(u,st): return fl(F(u)/st+F(1,2))
def down(u,st): return fl(F(u)/st)
def ceil_(u,st): return math.ceil(F(u)/st-F(1,10**7))
def cut(r,unit,style):
    st=15875 if unit=='in' else 1000
    return (ceil_ if style=='full' else down)(r['W'],st)*st, down(r['H'],st)*st
def shown(u,unit):
    if unit=='in': n=fl(F(u)*10000/IN+F(1,10**6)); return f'{n//10000}.{n%10000:04d} in'
    n=fl(F(u)/1000+F(1,10**6)); return f'{n//10}.{n%10} mm'
def typed(u,unit):
    n=fl(F(u)*(F(10000,IN) if unit=='in' else F(1,100))+F(1,2)); d=10000 if unit=='in' else 100
    t=f'{n//d}.{n%d:0{4 if unit=="in" else 2}d}'.rstrip('0').rstrip('.')
    return f'{t} {unit}'
def dec(u,unit,isH=False,how=None):
    st=254 if unit=='in' else 1000
    n=down(u,st) if isH or how=='down' else ceil_(u,st) if how=='up' else near(u,st)
    return f'{n//1000}.{n%1000:03d} in' if unit=='in' else f'{n//10}.{n%10} mm'
def frac(n):
    q=F(n,16); w=q.numerator//q.denominator; r=q-w
    if not r: return str(w)
    return (f'{w} ' if w else '')+f'{r.numerator}/{r.denominator}'
def tapered(j):
    extra=[j.get(k) for k in ('wtop','wbot') if j.get(k) is not None]
    if not extra: return False
    k=math.pi if j['mode']=='d' else 1
    v=[x*k for x in extra+[j['measure']]]
    return any(a-b>16000+1e-6 for a in v for b in v)
def calc(j,unit):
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
    xW,xH=W,H; W,H=cut(dict(W=W,H=H),unit,j['style'])
    D=C/math.pi
    look=D if W>=C/2 else D*math.sin(math.pi*W/C)
    zlook=D*math.sqrt(2)/2 if W>=C/4 else D*math.sin(math.pi*W/C)
    return dict(xW=xW,xH=xH,C=C,H=H,W=W,D=D,look=look,front=C/2 if W>C/2 else W,zone=C/4 if W>C/4 else W,zlook=zlook)
def place(space,size,gap):
    n=0;pos=0
    while pos+size<=space+0.001: n+=1; pos+=size+gap
    return n
def screen(s,j):
    r=calc(j,s['unit'])
    if not r or tapered(j) or not (r['W'] and r['H']): return None
    u=s['unit'];W=r['W'];H=r['H'];nh=down(r['xH'],15875)
    how='up' if j['style']=='full' else 'down'; nw=(ceil_ if how=='up' else down)(r['xW'],15875)
    out={'a-dec':shown(W,u)+' x '+shown(H,u),
      'a-16':('To the 1/16 in: ' if u=='in' else 'For an inch ruler only: ')+f'{frac(nw)} x {frac(nh)} in'+(' (the width is under 1/16 in)' if nw==0 else '')+(' (the height is under 1/16 in)' if nh==0 else '')+('. Sheet count, strip and dpi use the mm size above; inches mode cuts to 1/16 in, so its count can differ.' if u=='mm' else ''),
      'a-see':f"Seen straight on: the middle {shown(r['front'],u)} of the label shows. It looks {shown(r['look'],u)} wide.",
      'a-zone':f"Keep the name and key words in the middle {shown(r['zone'],u)} (looks {shown(r['zlook'],u)} wide). There the glass is turned 45 degrees or less from you."}
    out['a-how']={'full':'Width rounds up, so it is never shorter than the distance around plus the overlap.','gap':'Width rounds down, so the gap is never smaller than you asked.','front':'Width rounds down, so it is never wider than you asked.'}[j['style']]+' Height rounds down, so it is never taller than the space.'+f" Exact before rounding: {shown(r['xW'],u)} x {shown(r['xH'],u)}."
    if j['style']=='full': out['a-seam']=f"Seam: middle of the back. The ends overlap {typed(j['extra'],u)}."
    elif j['style']=='gap': out['a-seam']=f"Gap of {typed(j['extra'],u)} at the middle of the back."
    else: out['a-seam']=f"No seam. Each end is {fl(F(W)*180/F(r['C'])+F(1,2))} degrees round from the front."
    pw,ph=PAPER[s['paper']];m=s['margin'];g=s['space'];uw=pw-2*m;uh=ph-2*m
    up=place(uw,W,g)*place(uh,H,g);side=place(uw,H,g)*place(uh,W,g);best=max(up,side)
    out['sheet']=(f"{best} labels per sheet, {'turned sideways' if side>up else 'upright'} (upright {up}, sideways {side}), counted at {shown(W,u)} x {shown(H,u)}. Home printers may not print close to the edge." if best else 'This label does not fit on one sheet at this margin.')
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
    for k in ('wtop','wbot'):
        if rng.random()<.25: j[k]=max(1,m+rng.choice([0,0,15875,-15875,254,-254,int(rng.uniform(-6000,6000))])//(3 if mode=='d' else 1))
    s=dict(v=1,rev=0,unit=unit,paper=rng.choice(['letter','a4']),margin=L(0,1),space=L(0,.5),sel='r1',jars=[j])
    return s,j
def rat(v): return f'{float(v):#.3g}' if v<1 else f'{float(v):.2f}'
def svgsize(wa,ha,vb):
    k={'':1.0,'px':1.0,'mm':96/25.4,'cm':96/2.54,'in':96.0,'pt':96/72,'pc':16.0,'em':16.0}
    def one(t):
        if t is None: return None
        t=t.strip().lower(); unit=t[-2:] if t[-2:] in k else ''
        num=t[:len(t)-len(unit)].strip()
        if not num or any(c not in '0123456789.e+-' for c in num) or num[0] in '-e': return None
        try: v=float(num)*k[unit]
        except ValueError: return None
        return v if 0<v<math.inf else None
    w,h=one(wa),one(ha)
    if w and h: return [w,h]
    p=(vb or '').replace(',',' ').split()
    return [float(p[2]),float(p[3])] if len(p)==4 and float(p[2])>0 and float(p[3])>0 else None
def imgtext(iw,ih,W,H,u,how):
    s=(F(iw,ih)/(F(W)/F(H))-1)*100
    lim=min(F(iw)*IN/F(W),F(ih)*IN/F(H)); d=fl(lim)
    lvl='sharp enough (300 or more).' if d>=300 else 'may print a little soft (under 300).' if d>=200 else 'likely blurry (under 200). Use a bigger picture.'
    mt='Its shape matches the label.' if abs(s)<=2 else f"Shape does not match. Your picture is {rat(iw/ih)} times as wide as it is tall; the label is {rat(W/H)} times. To fill the label it would be stretched {'taller' if s>0 else 'wider'}. Make art {shown(W,u)} x {shown(H,u)}."
    return f'Picture: {iw} x {ih} pixels. {mt} {d} dpi at this size: {lvl}'
