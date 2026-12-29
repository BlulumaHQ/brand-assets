"""Independent reference, written from spec.md only: rule checker, exhaustive solver, running late, numbers.
The solver is a plain forward search over 5-minute steps: at every step each free artist either starts
any allowed job or waits. It is exhaustive (memoised), so 'no' is a proof."""
from itertools import product

FLOOR = 240

def D_of(w): return w['readyBy'] - w['buffer']

def jobs_of(w):
    out = []
    for p in w['people']:
        for s, m, lk, pin in (('H', 'hair', 'hairWith', 'hairAt'), ('M', 'makeup', 'makeupWith', 'makeupAt')):
            if p[m]:
                out.append(dict(p=p['id'], s=s, d=p[m], lock=p[lk], pin=p[pin]))
    return out

def can(a, j): return (a['skill'] == 'B' or a['skill'] == j['s']) and (not j['lock'] or j['lock'] == a['id'])

def brk_of(w, a):
    b = w['brk']
    return (b['start'], b['start'] + b['length']) if b and b['who'] in ('all', a['id']) else None

def rule_ok(w, finish):
    brides = [p['id'] for p in w['people'] if p['role'] == 'bride']
    others = [p['id'] for p in w['people'] if p['role'] != 'bride']
    if w['rule'] == 'none': return True
    early = min(finish[b] for b in brides)
    later = sum(1 for o in others if finish[o] > early)
    return later == (0 if w['rule'] == 'last' else 1)

def check(w, sched, floor=FLOOR):
    """Return list of broken rules ([] = valid). sched = [{p,s,a,start,end}]"""
    bad = []
    D, jobs = D_of(w), {(j['p'], j['s']): j for j in jobs_of(w)}
    arts = {a['id']: a for a in w['artists']}
    people = {p['id']: p for p in w['people']}
    keys = [(x['p'], x['s']) for x in sched]
    if sorted(keys) != sorted(jobs): return ['jobs missing or doubled']
    fin = {}
    for x in sched:
        j, a, p = jobs[x['p'], x['s']], arts[x['a']], people[x['p']]
        fin[x['p']] = max(fin.get(x['p'], 0), x['end'])
        if x['start'] % 5 or x['start'] < floor or x['end'] > D: bad.append('grid/day')
        if x['end'] - x['start'] != j['d']: bad.append('length')
        if not can(a, j): bad.append('skill/lock')
        if x['start'] < a['arrive']: bad.append('arrival')
        b = brk_of(w, a)
        if b and x['start'] < b[1] and x['end'] > b[0]: bad.append('break')
        if p['doneBy'] is not None and x['end'] > p['doneBy']: bad.append('doneBy')
        if j['pin'] is not None and x['start'] != j['pin']: bad.append('pin')
    for i, x in enumerate(sched):
        for y in sched[i + 1:]:
            if x['p'] == y['p'] and x['start'] < y['end'] and y['start'] < x['end']: bad.append('person in two chairs')
            if x['a'] == y['a']:
                g = 0 if x['p'] == y['p'] else w['gap']
                if x['start'] < y['end'] + g and y['start'] < x['end'] + g: bad.append('artist/changeover')
    if not rule_ok(w, fin): bad.append('bride rule')
    return bad

def feasible(w, floor=FLOOR, limit=3_000_000):
    """True / False, or None when the search grew too large to finish."""
    D, jobs, arts, gap = D_of(w), jobs_of(w), w['artists'], w['gap']
    people = {p['id']: p for p in w['people']}
    n = len(jobs)
    due = [min(D, people[j['p']]['doneBy'] or D) for j in jobs]
    start0 = max(floor, FLOOR)
    brides = [p for p in people if people[p]['role'] == 'bride']
    mine = {p: sum(1 << i for i, j in enumerate(jobs) if j['p'] == p) for p in people}
    full = (1 << n) - 1
    seen = set()
    count = [0]
    class Big(Exception): pass

    def done_people(done, st):
        running = {a[1] for a in st if a[0] > 0}
        return {p for p in people if done & mine[p] == mine[p] and p not in running}

    def go(t, done, st, finished):
        # st[k] = (minutes still busy, person of current/last chair, idle minutes capped at gap)
        if done == full and all(a[0] == 0 for a in st): return True
        key = (t, done, st, finished)
        if key in seen: return False
        seen.add(key)
        count[0] += 1
        if count[0] > limit: raise Big
        for i, j in enumerate(jobs):
            if not done >> i & 1:
                if t + j['d'] > due[i]: return False
                if j['pin'] is not None and t > j['pin']: return False
        busy = {a[1] for a in st if a[0] > 0}
        options = []
        for k, a in enumerate(arts):
            opt = [None]
            rem, last, idle = st[k]
            if rem == 0 and t >= a['arrive']:
                b = brk_of(w, a)
                for i, j in enumerate(jobs):
                    if done >> i & 1 or not can(a, j) or j['p'] in busy: continue
                    if j['pin'] is not None and j['pin'] != t: continue
                    if last is not None and last != j['p'] and idle < gap: continue
                    if b and t < b[1] and t + j['d'] > b[0]: continue
                    opt.append(i)
            options.append(opt)
        for combo in product(*options):
            used = [i for i in combo if i is not None]
            if len({jobs[i]['p'] for i in used}) != len(used): continue
            nd = done
            cur = []
            for k, i in enumerate(combo):
                rem, last, idle = st[k]
                if i is not None:
                    nd |= 1 << i
                    rem, last, idle = jobs[i]['d'], jobs[i]['p'], 0
                cur.append((rem, last, idle))
            # advance one step
            nxt = []
            for rem, last, idle in cur:
                if rem > 0: nxt.append((rem - 5, last, 0))
                else: nxt.append((0, last, min(gap, idle + 5) if last is not None else 0))
            nxt = tuple(nxt)
            fin2 = done_people(nd, nxt)
            newly = fin2 - finished
            # bride rule, judged at the moment a bride is finished (time t+5)
            if w['rule'] != 'none' and any(p in newly for p in brides) and not any(p in finished for p in brides):
                unfinished = [p for p in people if people[p]['role'] != 'bride' and p not in fin2]
                if len(unfinished) != (0 if w['rule'] == 'last' else 1): continue
            if go(t + 5, nd, nxt, frozenset(fin2)): return True
        return False

    if any(j['pin'] is not None and (j['pin'] < start0) for j in jobs): return False
    try:
        return go(start0, 0, tuple((0, None, 0) for _ in arts), frozenset())
    except Big:
        return None

def late(w, sched, marks):
    order_a = {a['id']: i for i, a in enumerate(w['artists'])}
    extra = {}
    for m in marks: extra[m['job']] = extra.get(m['job'], 0) + m['minutes']
    a_prev, p_end, out = {}, {}, []
    for x in sorted(sched, key=lambda x: (x['start'], order_a[x['a']])):
        d = x['end'] - x['start']
        s = x['start']
        if x['a'] in a_prev:
            q = a_prev[x['a']]
            s = max(s, q['end'] + (0 if q['p'] == x['p'] else w['gap']))
        s = max(s, p_end.get(x['p'], 0)) + extra.get(x['p'] + ':' + x['s'], 0)
        b = brk_of(w, next(a for a in w['artists'] if a['id'] == x['a']))
        if b and s < b[1] and s + d > b[0]: s = b[1]
        y = dict(p=x['p'], s=x['s'], a=x['a'], start=s, end=s + d, planned=x['start'])
        out.append(y); a_prev[x['a']] = y; p_end[x['p']] = y['end']
    fin = {}
    for y in out: fin[y['p']] = max(fin.get(y['p'], 0), y['end'])
    D = D_of(w)
    over = {p: f - w['readyBy'] for p, f in fin.items() if f > w['readyBy']}
    buf = {p for p, f in fin.items() if D < f <= w['readyBy']}
    missed = []
    for p in w['people']:
        if p['doneBy'] is not None and fin[p['id']] > p['doneBy']: missed.append((p['id'], 'done', fin[p['id']] - p['doneBy']))
        for y in out:
            pin = p['hairAt' if y['s'] == 'H' else 'makeupAt']
            if y['p'] == p['id'] and pin is not None and y['start'] != pin: missed.append((p['id'], 'pin', y['start'] - pin))
    return out, over, buf, sorted(missed), not rule_ok(w, fin)

def summary(w, sched):
    fin = {}
    for x in sched: fin[x['p']] = max(fin.get(x['p'], 0), x['end'])
    arts = []
    for a in w['artists']:
        m = [x for x in sched if x['a'] == a['id']]
        arts.append(dict(a=a['id'], first=min((x['start'] for x in m), default=None), last=max((x['end'] for x in m), default=None),
                         busy=sum(x['end'] - x['start'] for x in m), n=len(m)))
    done = max(fin.values())
    return dict(first=min(x['start'] for x in sched), done=done, spare=w['readyBy'] - done,
                chair=sum(p['hair'] + p['makeup'] for p in w['people']), people=len(w['people']), finish=fin, artists=arts)

def due_of(w, p):
    t = D_of(w) if p['doneBy'] is None else min(D_of(w), p['doneBy'])
    if w['rule'] == 'last' and p['role'] != 'bride':
        for b in w['people']:
            if b['role'] == 'bride' and b['doneBy'] is not None: t = min(t, b['doneBy'])
    return t

def shortfalls(w, floor=FLOOR):
    """the 'person' and 'chair time' blocking facts, as {key: (need, have)}"""
    out = {}
    js = jobs_of(w)
    for p in w['people']:
        mine = [j for j in js if j['p'] == p['id'] and any(can(a, j) for a in w['artists'])]
        if not mine: continue
        frm = min(max(floor, a['arrive']) for j in mine for a in w['artists'] if can(a, j))
        need, have = sum(j['d'] for j in mine), max(0, due_of(w, p) - frm)
        if need > have: out['person', p['id']] = (need, have)
    dues = sorted({due_of(w, p) for p in w['people']})
    people = {p['id']: p for p in w['people']}
    for kind in ('H', 'M', 'all'):
        for T in dues:
            sel = [j for j in js if (kind == 'all' or j['s'] == kind) and due_of(w, people[j['p']]) <= T]
            if not sel: continue
            mins = sum(j['d'] for j in sel)
            faces = len(sel) if kind != 'all' else len({j['p'] for j in sel})
            have, stretches = 0, 0
            for a in w['artists']:
                if kind != 'all' and a['skill'] not in ('B', kind): continue
                b = brk_of(w, a)
                inside = False
                for m in range(max(floor, a['arrive']), T, 5):
                    if b and b[0] <= m < b[1]: inside = False; continue
                    if not inside: stretches += 1; inside = True
                    have += 5
            if mins + w['gap'] * faces > have + w['gap'] * stretches:
                need = mins + w['gap'] * max(0, faces - stretches)
                out['time', kind, T] = (need, have); break
    return out
