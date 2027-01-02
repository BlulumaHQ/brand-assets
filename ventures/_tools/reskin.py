"""Re-dress each product page (app.html) in its brand: colours, fonts, logo. No logic is touched."""
import re,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent));from brandkit import Kit,V
SYS='system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'
C={
'tenths-ours':("Tenth's Ours","M+PLUS+Rounded+1c:wght@800&family=Onest:wght@400;700","--ink:#3A1C10;--mute:#6E4B3A;--paper:#FFFDF6;--accent:#0E7C70;--line:#E0D2B4;--soft:#FBF0D2;--head:'M PLUS Rounded 1c',sans-serif;--body:Onest,sans-serif","body{background:#FBF6E6}h1,h2,h3{font-weight:800}"),
'dotted-rest':('Dotted Rest','Syne:wght@800&family=Golos+Text:wght@400;700',"--font:'Golos Text',sans-serif;--mono:ui-monospace,Menlo,Consolas,monospace;--bg:#F6E7A8;--card:#FDFBF3;--ink:#0A3A44;--mute:#3F5F66;--line:#D9CD96;--edge:#5E8088;--accent:#0B4F5C;--accent-ink:#fff;--warn-bg:#FFF6CF;--warn-ink:#5c4400;--bad:#a11b1b;--ok:#17603a;--focus:#B04A00;--radius:6px","h2,h3{font-family:Syne,sans-serif;font-weight:800}"),
'small-ferry':('Small Ferry','Libre+Caslon+Text:wght@400&family=Libre+Franklin:wght@400;700',"--ink:#16233A;--paper:#FBF7EA;--accent:#B5176F;--line:#CFC4A2;--head:'Libre Franklin',sans-serif;--body:'Libre Franklin',sans-serif;--muted:#4B566B;--bad:#a3261b;--u:30px;--deck:#DFE8EE;--i1:#cfe3ee;--i2:#F3E2B3;--i3:#d6e8cf;--i4:#F2CDE0;--i5:#dcd6ee","body{background:#FBF7EA}"),
'slabday':('Slabday','Marcellus&family=Hanken+Grotesk:wght@400;700',"--ink:#2E343A;--mut:#4A5560;--line:#C9D0D7;--bg:#DCE2E8;--card:#F8F8F5;--acc:#3E5A75;--bad:#a3261c;--warn:#7a4b00;--ok:#1d5e38",".sd{font-family:'Hanken Grotesk',sans-serif!important}.sd h2,.sd h3{font-family:Marcellus,serif;font-weight:400}.sd h2{font-size:1.45rem}.sd h3{font-size:1.15rem}"),
'splityard':('Splityard','Chivo:wght@400;900&family=Chivo+Mono:wght@500',"--ink:#2B1D14;--paper:#FCF6EA;--accent:#087A3B;--line:#DCC7A3;--muted:#64503F;--bad:#a3231b;--head:Chivo,sans-serif;--body:Chivo,sans-serif","body{background:#F3E1C2}h2,h3{font-weight:900}"),
'buzzerslide':('Buzzerslide','League+Gothic&family=Work+Sans:wght@400;700',"--bg:#FFFEFA;--fg:#1D1D1F;--muted:#55524B;--line:#DDD3B4;--soft:#FFF1BF;--accent:#1D1D1F;--on-accent:#fff;--bad:#B80F31;--hit:#FFCF33","body{font-family:'Work Sans',sans-serif!important}h2{font-family:'League Gothic',sans-serif;font-weight:400;font-size:1.9rem;line-height:1.05;letter-spacing:.01em}"),
}
if __name__=='__main__':
    for sl,(name,g,vars_,css) in C.items():
        p=V/sl/'app.html';s=p.read_text()
        if 'brand-skin' in s: print('already',sl);continue
        k=Kit(sl,[])
        pat=r'(:root|\.sd)\{--[^}]*?(?=(;background:var\(--bg\)|\}))'
        s,n=re.subn(pat,lambda m:m.group(1)+'{'+vars_,s,count=1)
        s=s.replace('<style>',f"<style>/* brand-skin */\n@import url('https://fonts.googleapis.com/css2?family={g}&display=swap');\n",1)
        w={'small-ferry':190,'tenths-ours':220,'dotted-rest':230,'slabday':230,'splityard':290,'buzzerslide':250}[sl]
        L=k.svg('logo.svg',f'width:{w}px;max-width:70vw;height:auto',name)
        s,m=re.subn(r'(<h1[^>]*>(?:<a [^>]*>)?)'+re.escape(name)+r'((?:</a>)?</h1>)',lambda x:x.group(1)+L+x.group(2),s,count=1)
        i=s.index('</style>');s=s[:i]+css+'\n'+s[i:]
        p.write_text(s);print(sl,n,m)
