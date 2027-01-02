import sys,os,subprocess,shutil
sys.path.insert(0,'/home/claude/w');os.chdir('/home/claude/w')
from PIL import Image
import io
V='/home/claude/brand-assets/ventures/'
sh=lambda f,o,w:subprocess.run(['rsvg-convert','-w',str(w),f,'-o',o],check=True)
import re
S=['tenths-ours','dotted-rest','small-ferry','slabday','bothbowls','splityard','buzzerslide']
for s in S:
    d=V+s+'/';m=d+'logo-photo-mid/'
    if s=='bothbowls':
        os.makedirs(d+'logo-old',exist_ok=True)
        for f in('logo.svg','logo.png','logo-white.svg','logo-white.png','avatar.svg','avatar.png','favicon.svg','favicon.ico','icon-512.png','apple-touch-icon.png'):
            if not os.path.exists(d+'logo-old/'+f): shutil.copy(d+f,d+'logo-old/'+f)
    for f in('logo.svg','logo-white.svg','logo-mono.svg','logo-stacked.svg','mark.svg','avatar.svg','favicon.svg'): shutil.copy(m+f,d+f)
    rec=lambda a,b,c:open(d+b,'w').write(re.sub(r'fill="#[0-9A-Fa-f]{6}"',f'fill="{c}"',open(m+a).read()))
    rec('logo-stacked.svg','logo-stacked-white.svg','#FFFFFF');rec('mark.svg','mark-white.svg','#FFFFFF');rec('mark.svg','mark-mono.svg','#111111')
    sh(d+'logo.svg',d+'logo.png',1200);sh(d+'logo-white.svg',d+'logo-white.png',1200);sh(d+'avatar.svg',d+'avatar.png',1024);sh(d+'avatar.svg',d+'icon-512.png',512);sh(d+'avatar.svg',d+'apple-touch-icon.png',180)
    sh(d+'favicon.svg','/tmp/f.png',256);Image.open('/tmp/f.png').save(d+'favicon.ico',sizes=[(16,16),(32,32),(48,48)])
c=Image.new('RGB',(1800,1500),'white')
for i,s in enumerate(S):
    x,y=i%2*900,i//2*370
    c.paste('#26282c',(x+460,y+185,x+890,y+345))
    for f,w,h,a,b in(('logo.png',420,160,20,20),('logo-white.png',390,140,480,195),('icon-512.png',150,150,480,20),('favicon.ico',48,48,660,20),('apple-touch-icon.png',90,90,730,20)):
        im=Image.open(V+s+'/'+f).convert('RGBA');im.thumbnail((w,h));c.paste(im,(x+a,y+b),im)
    for j,f in enumerate(('logo-stacked.svg','mark-mono.svg')):
        im=Image.open(io.BytesIO(subprocess.run(['rsvg-convert','-w','400',V+s+'/'+f],capture_output=True).stdout)).convert('RGBA');im.thumbnail((200,150));c.paste(im,(x+20+j*215,y+195),im)
c.save('logo-final-7.png')
