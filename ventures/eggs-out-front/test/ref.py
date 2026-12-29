# Independent reference: expected visible text computed from data only (shares no code with app.html).
import re, datetime as dt
DAYS="Mon Tue Wed Thu Fri Sat Sun".split()
PAY=[("cash","Cash box"),("venmo","Venmo"),("paypal","PayPal"),("cashapp","Cash App"),("zelle","Zelle"),("interac","Interac e-Transfer"),("check","Check")]
def norm(s): return " ".join(s.split())
def tidy(s): return re.sub('[\x00-\x1f\x7f\u2028\u2029]',' ',s).encode('utf-16','surrogatepass').decode('utf-16','replace').strip()
def date(s): d=dt.date.fromisoformat(s); return f"{d.strftime('%b')} {d.day}, {d.year}"
def clock(t):
    h,m=map(int,t.split(':')); suffix='am' if h<12 else 'pm'; h12=h-12 if h>12 else (12 if h==0 else h)
    return f"{h12}{'' if m==0 else ':%02d'%m} {suffix}"
def daytext(h): return {'closed':'Closed','dawn':'Dawn to dusk'}.get(h['m']) or clock(h['o'])+'–'+clock(h['c'])
def hours(hs):
    t=[daytext(h) for h in hs]; out=[]; i=0
    while i<7:
        j=i
        while j+1<7 and t[j+1]==t[i]: j+=1
        out.append((DAYS[i] if i==j else DAYS[i]+'–'+DAYS[j], t[i])); i=j+1
    return out
def unit(it): return tidy(it['custom']) if it['unit']=='custom' else ('each' if it['unit']=='each' else 'per '+it['unit'])
def price(it):
    if it['pwyl']: return f"Pay what you like ({unit(it)})"
    return f"${it['cents']/100:.2f} {unit(it)}"
def phone_ok(s):
    s=tidy(s)
    if not re.fullmatch(r'\+?[0-9 ().\-]+',s): return False
    depth=0
    for c in s:
        if c=='(':
            if depth: return False
            depth=1
        elif c==')':
            if not depth: return False
            depth=0
    return depth==0 and 10<=sum(c.isdigit() for c in s)<=15
def nprob(s):
    n=0
    if not tidy(s['name']): n+=1
    if tidy(s['phone']) and not phone_ok(s['phone']): n+=1
    for h in s['hours']:
        if h['m']=='open' and (not h['o'] or not h['c'] or h['c']<=h['o']): n+=1
    return n
def page(s,today):
    L=[s['name']]
    if tidy(s['intro']): L.append(s['intro'])
    L.append('Updated '+date(today))
    for key,head in (('in','In today · '+date(today)),('soon','Coming soon'),('out','Sold out')):
        g=[i for i in s['items'] if i['status']==key]
        if not g: continue
        L.append(head)
        for i in g:
            L+= [i['name'],price(i)]
            if key=='soon' and i['date'] and dt.date.fromisoformat(i['date'])>=dt.date.fromisoformat(today): L.append('Expected '+date(i['date']))
    if not s['items']: L.append('No items listed.')
    L.append('Hours')
    for a,b in hours(s['hours']): L+=[a,b]
    if tidy(s['find']): L+=['How to find us',s['find']]
    on=[(k,n) for k,n in PAY if s['pay'][k]['on']]
    if on:
        L.append('Payment')
        for k,n in on:
            L.append(n)
            if tidy(s['pay'][k]['note']): L.append(s['pay'][k]['note'])
    if tidy(s['phone']): L+=['Phone',s['phone']]
    return norm(' '.join(tidy(x) for x in L))
def sign(s,today):
    L=[s['name'],'In today · '+date(today)]
    g=[i for i in s['items'] if i['status']=='in']
    for i in g: L+=[i['name'],price(i)]
    if not g: L.append('Nothing is marked in today.')
    on=[(k,n) for k,n in PAY if s['pay'][k]['on']]
    if on:
        L.append('Payment')
        for k,n in on:
            note=tidy(s['pay'][k]['note']); L.append(n+(': '+note if note else ''))
    return norm(' '.join(tidy(x) for x in L))
