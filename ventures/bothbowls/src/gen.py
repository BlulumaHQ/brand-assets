from common import *
def dog(n,w,l,t): return f'<img class="a" src="{n}.webp" alt="" style="width:{w}px;left:{l}px;top:{t}px">'
def box(l,t,w,h,bg,inner='',x=''): return f'<div class="a" style="left:{l}px;top:{t}px;width:{w}px;height:{h}px;background:{bg};overflow:hidden;{x}">{inner}</div>'
def photo(n,w,l,t): return f'<img class="a" src="{n}.webp" alt="" style="width:{w}px;left:{l}px;top:{t}px">'
def B(t,l,y,w,s,c=K,tag='div',d='',x=''): return f'<{tag} class="a b" {d} style="left:{l}px;top:{y}px;width:{w}px;font-size:{s}px;color:{c};{x}">{t}</{tag}>'
def S(t,l,y,w,s=34,c=K,d='',x='',k='s'): return f'<div class="a {k}" {d} style="left:{l}px;top:{y}px;width:{w}px;font-size:{s}px;color:{c};{x}">{t}</div>'
def lg(n,l,y,w): return f'<div class="a" style="left:{l}px;top:{y}px;width:{w}px">{svg(n,"width:100%")}</div>'
def w(n,s): (D/n).write_text(s)
# cover
w('cover.html',page(1640,924,
  box(0,0,1190,924,O)+box(1190,0,450,924,T,dog('biscuit',660,-112,135))+f'<div class="a" style="left:0;top:0;width:1190px;height:924px;overflow:hidden">{dog("moose",660,615,45)}</div>'
  +S('Two old dogs, daily medicine',210,202,560,30,K,'data-t="eyebrow"')
  +B('did you<br>already<br>give her<br>the pill?',205,236,620,78,P,'h1','data-t="headline"')
  +S('One log for<br>both of you.',210,612,275,38,K,'data-t="sub"')))
# og
w('og.html',page(1200,630,box(0,0,560,630,G)+box(560,0,320,630,O,dog('moose',540,-105,60))+box(880,0,320,630,T,dog('biscuit',520,-104,90))
  +lg('logo.svg',52,56,400)+B('did you<br>already<br>give her<br>the pill?',56,196,500,78)+S('One log for both of you.',58,542,460,32)))
# 1 logo reveal
w('post-1.html',page(1080,1350,'<img src="wall.jpg" width="1080" height="1350" alt="">'))
# 2 the label
def row(y,a,b): return B(a,150,y,780,92)+f'<div class="a" style="left:150px;top:{y+112}px;width:780px;border-bottom:5px solid {K}"></div>'
w('post-2.html',page(1080,1350,box(0,0,540,1350,O)+box(540,0,540,1350,T)+box(90,110,900,1130,P,'','border-radius:26px')
  +box(90,110,900,190,K,'','border-radius:26px 26px 0 0')+S('Both dogs. Every bottle.',150,168,780,54,P)
  +''.join(row(372+i*178,t,'') for i,t in enumerate(('name','amount','times','with food?')))+S('Copy it word for word.',150,1114,780,54,K)))
# 3 portrait, headline half hidden behind the dog
w('post-3.html',page(1080,1350,box(770,0,310,1350,O,dog('moose',900,-85,395))+B('how has<br>she been?',80,152,930,146,P)+f'<div class="a" style="left:0;top:0;width:770px;height:1350px;overflow:hidden">{dog("biscuit",940,-88,390)}</div>',T))
# 4 photo on top, two columns below
def col(x,c,n,rows,ink): return B(n,x,826,420,62,ink)+''.join(S(t,x,930+i*104,190,40,ink,k='k',x='font-weight:700;font-family:KA')+f'<div class="a" style="left:{x+190}px;top:{914+i*104}px;width:200px;height:80px;border:4px solid {ink};font:700 36px/72px KA;text-align:center;color:{ink}">{v}</div>' for i,(t,v) in enumerate(rows))
w('post-4.html',page(1080,1350,box(0,0,1080,770,K,photo('who-gave-it',1080,0,-14))+box(0,770,540,580,O)+box(540,770,540,580,T)
  +col(80,O,'moose',(('7:30 am','Sam 7:42'),('1:00 pm',''),('7:30 pm','')),K)+col(600,T,'biscuit',(('7:30 am','Sam 7:42'),('1:00 pm',''),('7:30 pm','')),P)))
# 5 from behind, words on the cupboard door they stare at
w('post-5.html',page(1080,1350,box(0,0,1080,1350,K,photo('waiting',1080,0,0))+B('one screen<br>for both<br>of you.',322,156,440,54,K,x='line-height:1.02;mix-blend-mode:multiply;opacity:.93')))
# 6 the second tap
w('post-6.html',page(1080,1350,box(0,0,700,1350,O,dog('moose',1040,-140,-25))+box(700,0,380,1350,T,dog('biscuit',1010,-110,10))+'<div class="a" style="left:130px;top:728px;width:820px" data-screen><img src="shot-warn.png" alt="" style="width:820px"></div>'))
# 7 words in the bowls
w('post-7.html',page(1080,1350,box(0,0,1080,1350,K,photo('kitchen-floor',1080,0,-60))+B('your',240,1068,240,70,K,x='text-align:center;transform:rotate(-3deg);opacity:.9;mix-blend-mode:multiply')+B('two?',590,1106,240,70,K,x='text-align:center;transform:rotate(-3deg);opacity:.9;mix-blend-mode:multiply')))
# brand sheet: one magazine spread
sw=''.join(box(880+i*165,790,165,130,c)+S(f'{n}<br>{h}',880+i*165+14,806,150,19,ink,k='',x='font-weight:700;line-height:1.35') for i,(n,h,c,ink) in enumerate((('Collar orange',O,O,K),('Collar teal',T,T,'#fff'),('Linen',G,G,K),('Nose black',K,K,'#fff'))))
w('brand.html',page(1600,1200,box(0,0,400,860,O,dog('moose',690,-150,90))+box(400,0,400,860,T,dog('biscuit',680,-145,130))
  +B('did you already give her the pill?',56,908,700,62)+S('The line on the cover, and the question in the kitchen.',58,1054,690,24)
  +lg('logo.svg',880,70,660)
  +S('Two dogs, two noses, two bowls. The bowl inside each “o” is the same shape as the dogs’ noses.',882,222,650,27)
  +box(800,340,400,400,P)+lg('logo-stacked.svg',880,462,240)+box(1200,340,400,200,K)+lg('logo-white.svg',1260,406,280)+box(1200,540,400,200,O)+lg('logo-mono.svg',1260,606,280)
  +sw+f'<div class="a" style="left:800px;top:0;width:1px;height:1200px;background:{K}"></div>'
  +B('both bowls',880,972,420,46)+S('Bowlby One, lowercase, for headlines',880,1026,420,19,k='')
  +S('Whoever gives it taps once.',880,1078,420,30)+S('Hedvig Letters Serif, for short lines',880,1120,420,19,k='')
  +S('7:30 AM<br>Given 7:42 by Sam',1290,972,260,28,k='',x='font-weight:700')+S('Karla, for the app and reading text',1290,1060,250,19,k='')))
