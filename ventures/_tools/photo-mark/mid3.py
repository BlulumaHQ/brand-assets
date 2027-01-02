import mid2
from mid2 import *
def bowl(cx,top,w,r=.03):
    "one bowl for everything: flat rim, body, foot. total height .64w"
    b=P('M-.47 0H.47Q.5 0 .5 .035C.49 .28 .36 .46 .19 .515V.6Q.19 .625 .165 .625H-.165Q-.19 .625 -.19 .6V.515C-.36 .46 -.49 .28 -.5 .035Q-.5 0 -.47 0Z')
    return T(b,w,0,0,w,cx,top)
def dogs3():
    k,o,_=dogs2();k=k[0];o=o[0]
    mz=lambda x,y,w,h:P(f'M{x-w} {y+h*.2}C{x-w} {y-h*.5} {x-w*.5} {y-h} {x} {y-h}C{x+w*.5} {y-h} {x+w} {y-h*.5} {x+w} {y+h*.2}C{x+w} {y+h*.8} {x+w*.55} {y+h} {x} {y+h}C{x-w*.55} {y+h} {x-w} {y+h*.8} {x-w} {y+h*.2}Z')
    k=U(X(k,mz(345,408,102,72)),bowl(345,368,112));return [(k,'#1D1A1B'),(o,'#F2542D'),(bowl(644,370,112),'#1D1A1B')]
def w_dogs3():
    L=word('bowlby-one-400','bothbowls',100,1)
    for i in (1,5):
        a=fill(L[i]);b=bb(a);w=(b[2]-b[0])*.6;L[i]=X(a,bowl((b[0]+b[2])/2,(b[1]+b[3])/2-w*.32,w))
    return [(UU(L[:4]),'#1D1A1B'),(UU(L[4:]),'#F2542D')]
def slide3():
    y=slide2()[0][0];c=362
    return [(y,'#F5B800'),(P(f'M{c-50} 112C{c-48} 76 {c-26} 56 {c} 56C{c+26} 56 {c+48} 76 {c+50} 112Z'),'#E5173F'),(R(c-62,122,124,31,11),'#1D1D1F')]
DY=6
def tenth3():
    f='m-plus-rounded-1c-900';L=word(f,"Tenth's",100,0);O=word(f,'Ours',100,0);a=fill(O[0]);b=bb(a);cx=(b[0]+b[2])/2;cy=(b[1]+b[3])/2;w=(b[2]-b[0])*.6
    q=bow()[0][0];z=bb(q);k=w/(z[2]-z[0]);h=(z[3]-z[1])*k;q=I(q,R(z[0]-9,z[1]+28,z[2]-z[0]+18,999));z=bb(q);k=w/(z[2]-z[0]);h=(z[3]-z[1])*k;q=T(q,k,0,0,k,cx-k*(z[0]+z[2])/2,cy-h/2-k*z[1]+DY);O[0]=X(a,G(q,5));return two([(UU(L),'#3A1C10')],[(UU(O),'#3A1C10'),(q,'#D9A514')],122)
def build3():
    d=dogs3();w=w_dogs3();s=slide3();t=tenth3()
    return {'bothbowls':(d,horiz(d,w,225,42),stack(d,w,330,60)),'buzzerslide':(s,horiz(s,w_buzz(),185,40),stack(s,w_buzz(),250,48)),'tenths-ours':(bow(),horiz(bow(),t,205,46),stack(bow(),t,270,52))}
