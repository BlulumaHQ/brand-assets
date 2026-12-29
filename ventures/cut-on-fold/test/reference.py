"""Second implementation of spec.md, written with anchored regexes (the app uses scanning)."""
import re,unicodedata
WS='\t\n\x0b\x0c\r \xa0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'
ZW=dict.fromkeys(map(ord,'\u200b\u200c\u200d\u2060\ufeff'))
LEAD='<([{"\'*|`~\u201c\u2018\u300c\u300e\uff08\u3010\u300a\u3008\u3014\uff3b\uff5b'; TAIL=',;:!?"\'>*|`~'
SHORT={'bit.ly','tinyurl.com','t.co','rb.gy','cutt.ly','shorturl.at','is.gd','goo.gl','ow.ly','buff.ly','rebrand.ly','t.ly','surl.li'}
def trim(s): return re.sub(f'^[{WS}]+|[{WS}]+(?![\\s\\S])','',s)
MARKS='\u3001\u3002\uff0c\uff1b\uff1a\uff01\uff1f\uff08\uff09\u3010\u3011\u300c\u300d\u300e\u300f\u300a\u300b\u3008\u3009\u3014\u3015\uff3b\uff3d\uff5b\uff5d\u2014\u2013\u2015\u201c\u201d\u2018\u2019\uff5c\uff0a'
def clean(raw):
    s=trim(raw.translate(ZW))
    while True:
        before=s
        s=s.lstrip(LEAD)
        hit=[s.find(c) for c in MARKS if c in s]
        if hit and min(hit)>0: s=s[:min(hit)]
        s=re.sub('([?&]mode=preview)(?![A-Za-z0-9%&#/\u2026]|\\.\\.)[\\s\\S]+\\Z',r'\1',s)
        s=re.sub(r'([?&]mode=preview)[#&%/]+\Z',r'\1',s)
        s=re.sub(r'(?i)(&(nbsp|#160|#xa0);?)+\Z','',s)
        s=re.sub('(/view/?|utm_source=(?:sharebutton|uniquelinks|publishsharelink))[^\x00-\x7f\u2026]+\\Z',r'\1',s)
        s=re.sub('((?i:canva\\.link)/[A-Za-z0-9_-]+)[^\x00-\x7f\u2026]+\\Z',r'\1',s)
        head,sep,frag=s.rpartition('&')
        if sep and frag and all(ord(ch)>127 for ch in frag) and re.search(r'[?&]mode=preview[^#]*\Z',head): s=head
        if s:
            c=s[-1]; opener={')':'(',']':'[','}':'{'}.get(c)
            if c in TAIL or (opener and opener not in s) or (c=='.' and s[-2:-1]!='.') or (ord(c)>127 and c!='\u2026' and unicodedata.category(c)[0] in 'PSM'): s=s[:-1]
        s=trim(s)
        if s==before: break
    if not s: return ''
    m=re.match(r'(?i:https?)://',s)
    if m: s='https://'+s[m.end():]
    elif not re.match(r'[A-Za-z]+:(?![0-9])',s): s='https://'+s.lstrip('/')
    m=re.match(r'https://([^/\\?#]*)([\s\S]*)\Z',s)
    if m: s='https://'+''.join(c.lower() if 'A'<=c<='Z' else c for c in m[1])+m[2]
    return s
def decode(s):
    n=1
    while n: s,n=re.subn(r'(?:%[0-9a-fA-F]{2})+',lambda m:bytes.fromhex(m[0].replace('%','')).decode('utf-8','replace'),s)
    return s
NAMED=dict(amp='&',nbsp=' ',sol='/',colon=':',period='.',quest='?',num='#')
def unwrap(s):
    while True:
        b=s
        s=decode(re.sub(r'%u([0-9A-Fa-f]{4})',lambda m:chr(int(m[1],16)),s))
        def ent(m):
            if m[3]: return NAMED[m[3]]
            c=int(m[1]) if m[1] else int(m[2],16)
            return chr(c) if c<=0x10FFFF else m[0]
        s=re.sub(r'&(?:#([0-9]{1,7})|#[xX]([0-9A-Fa-f]{1,6})|(amp|nbsp|sol|colon|period|quest|num));',ent,s)
        if s==b: return s
def strip_gaps(d): return ''.join(c for c in d if not (re.match(f'[{WS}]',c) or unicodedata.category(c)=='Cf'))
def text_edit(t):
    d=unwrap(t)
    if any(is_edit(w) for w in re.split(f'[{WS}]+',d)): return True
    z=unwrap(strip_gaps(d))
    for v in (z,unicodedata.normalize('NFKC',z)):
        v=strip_gaps(v).replace('\\','/').lower()
        for m in re.finditer(r'canva\.com\.?(:\d+)?/+design/+',v):
            rest=v[m.end():]
            for skip in range(3):
                if re.match(r'[^a-z0-9/?#]*edit',rest): return True
                step=re.match('[a-z0-9_.\u2026-]+/+',rest)
                if not step: break
                rest=rest[step.end():]
    return False
def is_edit(u):
    d=unwrap(u)
    return reads(d) or reads(unicodedata.normalize('NFKC',d))
def reads(d):
    d=''.join('/' if c=='\\' else c for c in d if not (re.match(f'[{WS}]',c) or unicodedata.category(c)=='Cf')).lower()
    if 'canva.com' not in d: return False
    # walk every slash: what follows, after any leading marks, is the word
    for piece in d.split('/')[1:]:
        word=re.match(r'[^a-z0-9?#]*([a-z0-9]*)',piece)[1]
        if word=='edit': return True
    seg=re.search(r'/design/[^?#]*/[^a-z0-9/?#]*edit',d)
    return bool(seg)
def classify(u):
    if u and is_edit(u): return 'edit'
    if not u or '\u2026' in u or '...' in u: return 'broken'
    if re.search(f'[{WS}\\x00-\\x1f\\x7f-\\x9f\\\\]',u) or not u.startswith('https://'): return 'broken'
    auth,after=re.match(r'https://([^/?#]*)([\s\S]*)\Z',u).groups()
    if '@' in auth: return 'notcanva'
    m=re.match(r'([\s\S]*?)(:[^:]*)?\Z',auth) if auth.count(':')<2 else re.match(r'([\s\S]*)(:[^:]*)\Z',auth)
    host,port=m[1],m[2]
    h=host[:-1] if host.endswith('.') else host
    if '.' not in h or any(not x or x.startswith('-') or x.endswith('-') for x in h.split('.')): return 'broken'
    if re.search(r'[^a-z0-9.\-]',host): return 'notcanva'
    wide=any(ord(c)>127 for c in after)
    if wide and (h in ('canva.link','www.canva.link') or re.sub(r'^www\.','',h) in SHORT): return 'broken'
    v=_shape(h,host,port,after)
    if wide and v in ('view','unclear') and not (h=='canva.site' or h.endswith('.canva.site')): return 'broken'
    if any(ord(c)>127 for c in re.match(r'[^?#]*',after)[0]) and (h=='canva.com' or h.endswith('.canva.com')) and port is None and host in ('canva.com','www.canva.com'): return 'broken'
    return v
def _shape(h,host,port,after):
    if h in ('canva.link','www.canva.link'): return 'short' if re.match(r'/[^/?#]',after) else 'broken'
    if re.sub(r'^www\.','',h) in SHORT: return 'short'
    if h=='canva.site' or h.endswith('.canva.site'): return 'unclear'
    if h!='canva.com' and not h.endswith('.canva.com'): return 'notcanva'
    if port is not None or host not in ('canva.com','www.canva.com'): return 'unclear'
    path=re.match(r'[^?#]*',after)[0]
    if '%' in path or '//' in path or any(x in ('.','..') for x in path.split('/')): return 'unclear'
    if path in ('','/'): return 'broken'
    if not re.match(r'/design(/|\Z)',path): return 'unclear'
    seg=path.split('/')
    if seg[-1]=='': seg.pop()
    seg=seg[2:]
    if len(seg)<3 or len(seg[0])<11 or len(seg[1])<22: return 'broken'
    if len(seg)!=3 or not re.fullmatch(r'D[\w\-]{10}',seg[0],re.A) or not re.fullmatch(r'[\w\-]{22}',seg[1],re.A) or seg[2]!='view': return 'unclear'
    q=re.match(r'[^?#]*(?:\?([^#]*))?',after)[1] or ''
    pairs=[p.partition('=')[::2] for p in q.split('&')]
    mode=[v for k,v in pairs if k=='mode']; src=[v for k,v in pairs if k=='utm_source']
    if mode==['preview'] and src==['publishsharelink']: return 'template'
    if not mode and src in ([],['sharebutton'],['uniquelinks']): return 'view'
    return 'unclear'
def dupkey(u):
    if not u: return ''
    m=re.match(r'https://([^/?#]*)([\s\S]*)\Z',u)
    if m and re.search(r'(^|\.)canva\.com\Z',m[1]):
        d=re.search(r'/design/([^/?#]+)',m[2])
        if d: return 'd:'+d[1]
    return 'u:'+u
def paste(text):
    out=[]
    for line in re.split(r'\r\n|\r|\n',text):
        if not trim(line): continue
        urls=[];words=[]
        for t in re.split(f'[{WS}]+|(?<=[\u3001\u3002\uff0c\uff1b|\uff09\u300d\u3011])(?=https?://)',trim(line)):
            u=re.sub(r'^[<(\[{"\'*|`~\u201c\u2018\u300c\u300e\uff08\u3010]+','',t)
            if re.match(r'(?i)https?:',u) or re.match(r'(?i)htt?ps?//',u) or re.match(f'[^/{WS}]+\\.[^/{WS}.]{{2,}}/',u) or re.match(r'(?i)(www\.)?canva\.[a-z]+',u): urls.append(t); continue
            m=re.search(r'(?i)https?://',t)
            if m and m.start()>0: words.append(t[:m.start()]); urls.append(t[m.start():])
            else: words.append(t)
        n=' '.join(words)
        n=re.sub(f'^(\\d+[.)]|[-*\u2022])[{WS}]+','',n,flags=re.A)
        n=re.sub(f'[{WS}\\-\u2013\u2014:|=<(\\[\uff1a]+\\Z','',n)
        n=re.sub(f'^[{WS}\\-\u2013\u2014:|=>)\\]\uff1a.,]+','',n)
        if text_edit(line) and not any(is_edit(clean(u)) for u in urls):
            m=re.search(r'(?i)https?:|(www\.)?canva\.com',line)
            out.append({'name':'','url':clean(line[m.start() if m else 0:])})
        elif not urls: out.append({'name':'','url':clean(line)})
        else: out+=[{'name':n[:120],'url':clean(u)} for u in urls]
    return out
def evaluate(st):
    ls=st['links']; v=[classify(l['url']) for l in ls]; keys=[dupkey(l['url']) for l in ls]
    out=[]
    for i,l in enumerate(ls):
        other=[j+1 for j in range(len(ls)) if j!=i and keys[i] and keys[j]==keys[i]]
        d=other[0] if other else 0
        blocked=v[i] in('edit','notcanva','broken'); need=not blocked and (v[i]!='template' or d>0)
        sig=f"{l['url']}|{v[i]}|{1 if d else 0}"
        out.append(dict(id=l['id'],url=l['url'],verdict=v[i],sample=bool(l['sample']),dupOf=d,need=need,ticked=bool(need and l['tick'] and l['tick']['sig']==sig),blocked=blocked,sig=sig))
    c=dict(total=len(ls),**{k:v.count(k) for k in ['template','edit','view','short','unclear','notcanva','broken']},
        dup=sum(o['dupOf']>0 for o in out),blocked=sum(o['blocked'] for o in out),unticked=sum(o['need'] and not o['ticked'] for o in out),samples=sum(o['sample'] for o in out))
    sn,pn='Sample Paper Studio','Sample: Wedding Invitation Set'
    printed=[st.get(k,'') for k in ('shop','product','steps','contact')]+[l.get(k,'') for l in ls for k in ('name','note')]
    why=[k for k,f in [('none',not ls),('blocked',c['blocked']),('unticked',c['unticked']),('textedit',any(text_edit(x) for x in printed)),('shop',not trim(st['shop'])),('product',not trim(st['product'])),
        ('mixed',0<c['samples']<c['total']),('samplename',c['total'] and not c['samples'] and (st['shop']==sn or st['product']==pn))] if f]
    return dict(links=out,counts=c,why=why,canMake=not why)
