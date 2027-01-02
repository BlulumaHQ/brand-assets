"""Puts the real logo files on the blank scene photos."""
import cv2,numpy as np,sys
W='/home/claude/w/';S=1.5
def scene(n): i=cv2.imread(W+n);return cv2.resize(i,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
def art(n,w): i=cv2.imread(W+n,-1).astype(np.float32)/255;h=round(i.shape[0]*w/i.shape[1]);return cv2.resize(i,(int(w),h),interpolation=cv2.INTER_AREA)
def put(im,rgba,cx,cy,sag=0,sagw=1):
    """rgba artwork centred at cx,cy on a full-size layer; sag bends it round a bowl"""
    H,Wd=im.shape[:2];h,w=rgba.shape[:2];X,Y=np.meshgrid(np.arange(Wd,dtype=np.float32),np.arange(H,dtype=np.float32))
    u=np.clip((X-cx)/sagw,-.99,.99);dy=sag*(1-np.sqrt(1-u*u)) if sag else 0
    ux=np.arcsin(u)*sagw if sag else X-cx
    return cv2.remap(rgba,(ux+w/2).astype(np.float32),(Y+dy-cy+h/2).astype(np.float32),cv2.INTER_LINEAR,borderValue=(0,0,0,0))
lum=lambda i:cv2.cvtColor(i.astype(np.float32),cv2.COLOR_BGR2GRAY)
def save(im,n): cv2.imwrite(n,(im.clip(0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,92])
# 1 magazine
im=scene('s_mag.jpg');q=np.float32([[157,156],[634,155],[639,877],[155,878]])*S;src=cv2.imread(W+'magcover.png').astype(np.float32)/255
M=cv2.getPerspectiveTransform(np.float32([[0,0],[1000,0],[1000,1440],[0,1440]]),q);a=cv2.warpPerspective(src,M,im.shape[1::-1],flags=cv2.INTER_AREA)
q2=np.float32([[138,156],[634,155],[639,877],[134,878]])*S
m=np.zeros(im.shape[:2],np.float32);cv2.fillConvexPoly(m,q2.astype(np.int32),1)
# spine strip takes the left cover colours
sp=np.zeros_like(a);top=int(878*S-440/1440*722*S)
sp[:top]=np.array([0x2D,0x54,0xF2])/255;sp[top:]=np.array([0xDC,0xE4,0xE9])/255
ma=np.zeros(im.shape[:2],np.float32);cv2.fillConvexPoly(ma,q.astype(np.int32),1);a=a*ma[...,None]+sp*(1-ma[...,None])
curl=cv2.GaussianBlur(im,(0,0),1.2);l=lum(curl);paper=np.clip((l-.55)/.2,0,1)
# keep the curled corner white
pts=np.int32(np.float32([[640,790],[630,826],[610,852],[585,868],[556,878],[645,884]])*S);cm=np.zeros_like(m);cv2.fillPoly(cm,[pts],1)
m=cv2.GaussianBlur(m*paper*(1-cm),(0,0),.8)[...,None]
s1=im*(1-m)+a*np.clip(im/.95,0,1.03)*m
save(s1,'scene-1.jpg')
# 2 bowls: glaze
im=scene('s_bowls.jpg');
for cx,cy in((262,428),(765,430)):
    L=put(im,art('r_logo-white.png',330*S),cx*S,cy*S,sag=52*S,sagw=246*S)
    al=cv2.GaussianBlur(L[...,3],(0,0),.7)[...,None]*.95;loc=lum(im);sh=np.clip(.62+.75*(loc-np.median(loc[int(cy*S-60):int(cy*S+60),int((cx-150)*S):int((cx+150)*S)])) +.28,.5,1)[...,None]
    im=im*(1-al)+np.array([.86,.92,.95])*sh*al
save(im,'scene-2.jpg')
# 3 brass tag: engraved
im=scene('s_tag.jpg');L=put(im,art('r_mark-mono.png',228*S),507*S,500*S)[...,3]
e=cv2.GaussianBlur(L,(0,0),1);sh=np.roll(np.roll(e,3,0),2,1);hi=np.clip(sh-e,0,1)[...,None];dk=np.clip(e-sh,0,1)[...,None]
im=im*(1-e[...,None]*.62)*(1-dk*.45)+hi*.42*np.array([.75,.95,1.]);save(im,'scene-3.jpg')
# 4 blanket: embroidered
im=scene('s_blanket.jpg');A=art('r_logo-white.png',590*S);l=lum(im);b=cv2.GaussianBlur(l,(0,0),9*S)
L=put(im,A,470*S,385*S);H,Wd=l.shape;X,Y=np.meshgrid(np.arange(Wd,dtype=np.float32),np.arange(H,dtype=np.float32));gx=cv2.Sobel(b,cv2.CV_32F,1,0);gy=cv2.Sobel(b,cv2.CV_32F,0,1)
L=cv2.remap(L,X+gx*260,Y+gy*260,cv2.INTER_LINEAR);al=L[...,3]
ed=al-cv2.GaussianBlur(np.roll(al,2,0),(0,0),1.6);st=.87+.13*np.sin((X*.9+Y*1.9)*.95)+np.random.default_rng(3).normal(0,.025,l.shape)
col=np.array([.80,.89,.93])*(st*np.clip(b/np.median(b),.7,1.2)*(1+ed*.35))[...,None]
shd=np.clip(cv2.GaussianBlur(np.roll(np.roll(al,4,0),3,1),(0,0),2.5)-al,0,1)[...,None];im=im*(1-shd*.5);im=im*(1-al[...,None])+col*al[...,None];save(im,'scene-4.jpg')
# 5 no logo: two noses
save(scene('p_noses.jpg'),'scene-5.jpg')
def crop(n,w,h,cx=.5,cy=.5,z=1):
    i=cv2.imread(n);H,Wd=i.shape[:2];k=max(w/Wd,h/H)*z;i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC);H,Wd=i.shape[:2];x=int((Wd-w)*cx);y=int((H-h)*cy);return i[y:y+h,x:x+w]
V,Z=np.vstack,np.hstack
w=Z([V([crop('scene-1.jpg',540,720),crop('scene-5.jpg',540,630,.5,.35)]),V([crop('scene-2.jpg',540,405),crop('scene-3.jpg',540,540,.5,.35,1.0),crop('scene-4.jpg',540,405)])])
cv2.imwrite('wall.jpg',w,[cv2.IMWRITE_JPEG_QUALITY,93])
w=Z([crop('scene-1.jpg',693,924),V([Z([crop('scene-2.jpg',616,462),crop('scene-5.jpg',331,462)]),Z([crop('scene-3.jpg',331,462,.5,.35),crop('scene-4.jpg',616,462)])])])
cv2.imwrite('wall-wide.jpg',w,[cv2.IMWRITE_JPEG_QUALITY,93])
