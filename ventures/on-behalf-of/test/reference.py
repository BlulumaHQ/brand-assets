"""Independent reading of SPEC.md for call order / last talk / tried / follow / old-data rule,
compared with the engine inside app.html on random states. python3 test/reference.py"""
import random, sys, datetime as dt
from playwright.sync_api import sync_playwright
from harness import page_for

TODAY = dt.date.today()
def day(n): return (TODAY + dt.timedelta(days=n)).isoformat()

def gen(r):
    old = r.random() < 0.4
    st = {'v': 1, 'seq': 1, 'certTotal': None, 'accounts': [], 'calls': [], 'certs': []}
    if not old: st['na'] = 1
    seq = 1
    for i in range(r.randint(1, 6)):
        st['accounts'].append({'id': f'a{i}', 'seq': seq, 'company': f'C{i}', 'status': r.choice(['new', 'them', 'us', 'closed']),
            'charging': r.random() < .5, 'amountCents': r.choice([None, 0, 500, 500, 999]), 'cycle': r.choice(['month', 'year'])}); seq += 1
    nexts = ['them', 'us', 'closed', 'none', 'none'] + ([] if old else ['noanswer'] * 3)
    for j in range(r.randint(0, 14)):
        full = r.random() < .5
        pick = lambda v: v if full and r.random() < .45 else ''
        st['calls'].append({'id': f'c{j}', 'seq': seq, 'aid': r.choice(st['accounts'])['id'], 'kind': 'sent' if r.random() < .1 else 'call',
            'at': day(r.randint(-5, 0)) + r.choice(['T09:00', 'T15:30']), 'who': pick('Ann'), 'caseNo': pick('K-1'), 'said': pick('text'),
            'asked': ['cert'] if full and r.random() < .2 else [], 'sent': ['form'] if full and r.random() < .2 else [],
            'next': r.choice(nexts), 'follow': day(r.randint(-4, 4)) if r.random() < .35 else ''}); seq += 1
    st['seq'] = seq
    return st

def ref(st):
    old = 'na' not in st
    def nobody(c):
        if c['kind'] != 'call': return False
        if c['next'] == 'noanswer': return True
        return old and c['next'] == 'none' and not any([c['who'], c['caseNo'], c['said'], c['asked'], c['sent']])
    rows, t = [], day(0)
    for a in st['accounts']:
        cs = sorted((c for c in st['calls'] if c['aid'] == a['id'] and c['kind'] == 'call'), key=lambda c: (c['at'], c['seq']))
        talked = [c for c in cs if not nobody(c)]
        last = talked[-1] if talked else None
        tried = cs[-1] if cs and nobody(cs[-1]) else None
        follow = ''
        for c in reversed(cs):  # newest entry that decides the date
            if c['follow']: follow = c['follow']; break
            if not nobody(c) and c['next'] != 'none': break
        rows.append((a, follow, last['id'] if last else None, tried['id'] if tried else None))
    def place(row):
        a, f = row[0], row[1]
        if a['status'] == 'closed': return ('closed', (a['seq'],))
        if f and f < t: return ('queue', (1, f, a['seq']))
        if f == t: return ('queue', (2, '', a['seq']))
        if a['status'] == 'new' and not f:
            if a['charging'] and a['cycle'] == 'month': return ('queue', (3, -(a['amountCents'] or 0), a['seq']))
            return ('queue', (4, '', a['seq']))
        if a['status'] == 'us' and not f: return ('queue', (5, '', a['seq']))
        name = {'new': 'later', 'us': 'us', 'them': 'them'}[a['status']]
        return (name, (not f, f, a['seq']))
    out = {n: [] for n in ('queue', 'later', 'us', 'them', 'closed')}
    for row in sorted(rows, key=lambda x: place(x)[1]):
        name, key = place(row)
        out[name].append([row[0]['id'], key[0] if name == 'queue' else 0, row[1], row[2], row[3]])
    return out

JS = """states=>states.map(o=>{const s=window.__calc.normalize(o).state,d=new Date(),p=n=>String(n).padStart(2,'0');
 const r=window.__calc.rank(s,d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())),out={};
 for(const k of ['queue','later','us','them','closed'])out[k]=r[k].map(x=>[x.a.id,k==='queue'?x.tier:0,x.follow,x.i.last&&x.i.last.id,x.i.tried&&x.i.tried.id]);
 const again=window.__calc.normalize(JSON.parse(JSON.stringify(s))).state;
 out.stable=JSON.stringify(again.calls)===JSON.stringify(s.calls);
 out.text=JSON.stringify(s.calls.map(c=>[c.who,c.caseNo,c.said]))===JSON.stringify(o.calls.map(c=>[c.who,c.caseNo,c.said]));
 return out})"""

r = random.Random(280)
states = [gen(r) for _ in range(6000)]
with sync_playwright() as pw:
    b = pw.chromium.launch(); ctx, p = page_for(b)
    got = p.evaluate(JS, states); b.close()
bad = 0
for s, g in zip(states, got):
    want = dict(ref(s), stable=True, text=True)
    if g != want:
        bad += 1
        if bad < 3: print(s, '\nwant', want, '\ngot ', g)
print(f'{len(states)} random states, {bad} wrong;', sum('na' not in s for s in states), 'old-format;',
      sum(c['next'] == 'noanswer' for s in states for c in s['calls']), 'No answer entries')
sys.exit(1 if bad else 0)
