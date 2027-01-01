import pathops,subprocess,re
from pathops import Path,LineCap,LineJoin
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
def P(d,t=(1,0,0,1,0,0)):
    p=Path();parse_path(d,TransformPen(p.getPen(allow_open_paths=True) if 'allow_open_paths' in (Path.getPen.__doc__ or '') else p.getPen(),t));return p
def R(x,y,w,h,r=0):
    r=min(r,w/2,h/2)
    if r==0: return P(f'M{x} {y}H{x+w}V{y+h}H{x}Z')
    return P(f'M{x+r} {y}H{x+w-r}A{r} {r} 0 0 1 {x+w} {y+r}V{y+h-r}A{r} {r} 0 0 1 {x+w-r} {y+h}H{x+r}A{r} {r} 0 0 1 {x} {y+h-r}V{y+r}A{r} {r} 0 0 1 {x+r} {y}Z')
def E(cx,cy,rx,ry=None,rot=0):
    ry=ry or rx;p=P(f'M{cx-rx} {cy}A{rx} {ry} 0 0 1 {cx+rx} {cy}A{rx} {ry} 0 0 1 {cx-rx} {cy}Z')
    if rot:
        from fontTools.misc.transform import Identity;import math
        t=Identity.translate(cx,cy).rotate(math.radians(rot)).translate(-cx,-cy);p=P(D(p),tuple(t))
    return p
def S(d,w,cap='round',join='round'):
    p=P(d) if isinstance(d,str) else P(D(d))
    p.stroke(w,getattr(LineCap,cap.upper()+'_CAP'),getattr(LineJoin,join.upper()+'_JOIN'),8);return p
def OP(a,b,o):
    return P0(pathops.op(P0(a),P0(b),o))
def U(*a):
    o=a[0]
    for b in a[1:]: o=OP(o,b,pathops.PathOp.UNION)
    return o
def X(a,*bs):
    for b in bs: a=OP(a,b,pathops.PathOp.DIFFERENCE)
    return a
def I(a,b): return OP(a,b,pathops.PathOp.INTERSECTION)
def G(a,g): return U(a,S(a,2*g))   # grow
def T(p,*t): return P(D(p),t)
def M(p,ax): return T(p,-1,0,0,1,2*ax,0)
def D(p):
    p=P0(p);q=SVGPathPen(None,ntos=lambda v:f'{v:.2f}'.rstrip('0').rstrip('.'));p.draw(q);return q.getCommands()
def P0(p):
    q=Path(p);q.convertConicsToQuads(0.05);return q
def save(name,parts,pad=6):
    bs=[p.bounds for p,_ in parts];x0=min(b[0] for b in bs)-pad;y0=min(b[1] for b in bs)-pad;x1=max(b[2] for b in bs)+pad;y1=max(b[3] for b in bs)+pad
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {x1-x0:.1f} {y1-y0:.1f}">'+''.join(f'<path fill="{c}" fill-rule="evenodd" d="{D(p)}"/>' for p,c in parts)+'</svg>'
    open(f'm/{name}.svg','w').write(s)
