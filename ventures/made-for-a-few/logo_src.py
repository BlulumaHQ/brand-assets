"""Cut-paper lettering for Made for a Few: solid blocks, one scissor-slit width, legs of the m are tear-off strips."""
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
from shapely.affinity import translate, rotate
S=9; ST=39; X=100; A=-46
def rr(x0,y0,x1,y1,tl=0,tr=0,br=0,bl=0):
    p=box(x0,y0,x1,y1)
    for r,cx,cy,sx,sy in((tl,x0,y0,1,1),(tr,x1,y0,-1,1),(br,x1,y1,-1,-1),(bl,x0,y1,1,-1)):
        if r: p=p.difference(box(min(cx,cx+sx*r),min(cy,cy+sy*r),max(cx,cx+sx*r),max(cy,cy+sy*r))).union(Point(cx+sx*r,cy+sy*r).buffer(r,quad_segs=24).intersection(box(min(cx,cx+sx*r),min(cy,cy+sy*r),max(cx,cx+sx*r),max(cy,cy+sy*r))))
    return p
def cut(p,*c):
    for q in c: p=p.difference(q)
    return p
W3=3*ST+2*S
def m():
    """m = a sheet with three tear-off strips; the middle strip is already being pulled, so it hangs lower."""
    return cut(rr(0,0,W3,X,tl=6,tr=24),box(ST,34,ST+S,X+1),box(2*ST+S,34,2*ST+2*S,X+1)).union(box(ST+S,50,2*ST+S,X+15))
W2=2*ST+S
def g_a(): return cut(rr(0,0,W2,X,tl=20,tr=26,bl=20),box(-1,28,W2-ST,28+S),box(ST-8,64,W2-ST,64+S))
def g_d(): return cut(unary_union([rr(0,0,W2,X,tl=26,bl=26),box(W2-ST,A,W2,X)]),box(ST,30,ST+S,70),box(ST,A-1,ST,0) if False else box(ST-.01,0,ST,0.01))
def g_e(): return cut(rr(0,0,W2,X,tl=26,tr=26,bl=26,br=16),box(ST-8,30,W2-ST+8,30+S),box(ST,62,W2+1,62+S))
def g_o(): return cut(rr(0,0,W2,X,26,26,26,26),box(ST,30,ST+S,70))
def g_r(): return unary_union([box(0,0,ST,X),rr(0,0,ST+26,40,tr=22)])
def g_f(): return unary_union([rr(11,A,11+ST+16,A+34,tl=26),box(11,A+20,11+ST,X),box(0,0,11+ST+16,30)])
def g_w(): return cut(rr(0,0,W3,X,bl=24,br=24),box(ST,-1,ST+S,66),box(2*ST+S,-1,2*ST+2*S,66))
G=dict(a=g_a,d=g_d,e=g_e,o=g_o,r=g_r,f=g_f,w=g_w,m=m)
def text(t,gap=S,space=34):
    x=0;o=[];prev=''
    for c in t:
        if c==' ': x+=space-gap; prev=''; continue
        q=G[c]()
        o.append(translate(q,x,0)); x+=q.bounds[2]+gap; prev=c
    return unary_union(o),x-gap
def path(p):
    ps=getattr(p,'geoms',[p]); d=''
    for q in ps:
        for r in [q.exterior,*q.interiors]:
            c=list(r.simplify(.02).coords)[:-1]; d+='M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in c)+'Z'
    return d
def svg(items,vb,bg=None):
    x,y,w,h=vb; b=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}">{b}'+''.join(f'<path fill="{c}" fill-rule="evenodd" d="{path(p)}"/>' for p,c in items)+'</svg>'
INK='#1C1E3A'; PINK='#FF7DB0'
if __name__=='__main__':
    t,w=text('made for a few')
    one=svg([(t,INK)],(-6,A-6,w+12,X-A+27))
    l1,w1=text('made for'); l2,w2=text('a few')
    st=unary_union([l1,translate(l2,0,X-A+14)]); 
    stack=svg([(st,INK)],(-6,A-6,max(w1,w2)+12,2*(X-A)+26))
    M=m(); H=X+15
    def icon(pad):
        sz=W3+2*pad; return svg([(M,INK)],(-pad,-(sz-H)/2,sz,sz),PINK)
    vb=(-6,A-6,w+12,X-A+27)
    out={'logo.svg':one,'logo-mono.svg':svg([(t,'#000000')],vb),'logo-white.svg':svg([(t,'#FFFFFF')],vb),'logo-pink.svg':svg([(t,PINK)],vb),
     'logo-stacked.svg':stack,'avatar.svg':icon(66),'favicon.svg':icon(16),'mark.svg':svg([(M,INK)],(-4,-4,W3+8,H+8))}
    for k,v in out.items(): open(k,'w').write(v)
    a1,a2,f=out['avatar.svg'],out['mark.svg'],out['favicon.svg']
    open('/tmp/f/l.html','w').write(f'<body style="margin:30px;background:#fff"><div style="width:900px">{one}</div><br><div style="display:flex;gap:36px;align-items:center"><div style="width:400px">{stack}</div><div style="width:240px;border-radius:50%;overflow:hidden">{a1}</div><div style="width:64px">{f}</div><div style="width:32px">{f}</div><div style="width:16px">{f}</div><div style="width:200px">{one}</div></div>')
