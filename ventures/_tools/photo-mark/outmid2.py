from mid2 import *
import re,os
V='/home/claude/brand-assets/ventures/'
BG={'bothbowls':'#E9E4DC','small-ferry':'#F3E2B3','dotted-rest':'#F6E7A8','splityard':'#2B1D14','slabday':'#F1F0EB','tenths-ours':'#FBF6E6','buzzerslide':'#1D1D1F'}
def svg(parts,pad,col=None):
    b=size(parts);x,y,w,h=b[0]-pad,b[1]-pad,b[2]-b[0]+2*pad,b[3]-b[1]+2*pad
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {w:.1f} {h:.1f}">'+''.join(f'<path fill="{col or c}" fill-rule="evenodd" d="{D(p)}"/>' for p,c in parts)+'</svg>'
def tile(parts,bg,frac,r=0):
    parts=[(p,'#FFFFFF' if c==bg else c) for p,c in parts];b=size(parts);w,h=b[2]-b[0],b[3]-b[1];k=512*frac/max(w,h);q=[(T(p,k,0,0,k,256-k*(b[0]+w/2),256-k*(b[1]+h/2)),c) for p,c in parts]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="{r}" fill="{bg}"/>'+''.join(f'<path fill="{c}" fill-rule="evenodd" d="{D(p)}"/>' for p,c in q)+'</svg>'
d={'bothbowls':(dogs2(),horiz(dogs2(),w_dogs(),225,42),stack(dogs2(),w_dogs(),330,60)),'small-ferry':(ferry2(),horiz(ferry2(),w_f('b'),230,40),stack(ferry2(),w_f('a'),300,56)),'buzzerslide':(slide2(),horiz(slide2(),w_buzz(),185,40),stack(slide2(),w_buzz(),250,48))}
for k,(m,h,s) in d.items():
    ok=k in BG;o=V+k+('/logo-photo-mid/' if ok else '/logo-photo-candidate/');os.makedirs(o,exist_ok=True)
    pad=8;F={'logo.svg':svg(h,pad),'logo-stacked.svg':svg(s,pad),'logo-white.svg':svg(h,pad,'#FFFFFF'),'logo-mono.svg':svg(h,pad,'#111111'),'mark.svg':svg(m,pad)}
    if ok: F|={'avatar.svg':tile(m,BG[k],.64),'favicon.svg':tile(m,BG[k],.8,96)}
    for n,t in F.items(): open(o+n,'w').write(t)
    subprocess.run(['rsvg-convert','-w','1600',o+'logo.svg','-o',o+'logo.png'],check=True)
    if ok: subprocess.run(['rsvg-convert','-w','512',o+'avatar.svg','-o',o+'avatar.png'],check=True)
