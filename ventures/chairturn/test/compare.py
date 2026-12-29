"""python3 compare.py [small_cases] [typical_cases] [harsh_cases]
Compares the engine cut out of app.html with reference.py."""
import json, random, subprocess, sys, pathlib, collections
from multiprocessing import Pool
import reference as ref

HERE = pathlib.Path(__file__).parent
N_SMALL, N_TYP, N_HARSH = (int(x) for x in (sys.argv[1:4] if len(sys.argv) > 3 else (2600, 2000, 250)))

def person(i, role, h, m, done=None):
    return dict(id=f'p{i}', name=f'P{i}', role=role, hair=h, makeup=m, doneBy=done, hairWith='', makeupWith='', hairAt=None, makeupAt=None)

def small(rng):
    """few people, short windows: every answer can be settled exhaustively"""
    unit = rng.choice([5, 10, 15, 15, 30])
    na = rng.choice([1, 2, 2, 3])
    np_ = rng.randint(1, 4 if na < 3 else 3)
    ready = 540 + 5 * rng.randint(0, 24)
    buf = rng.choice([0, 5, 15, 30])
    arts = [dict(id=f'a{i}', name=f'A{i}', skill=rng.choice('BBBHM'), arrive=max(240, ready - 5 * rng.randint(16, 66))) for i in range(na)]
    ppl = []
    for i in range(np_):
        h = rng.choice([0, 1, 2, 3, 4]) * unit
        m = rng.choice([0, 1, 2, 3]) * unit
        if unit == 5: h, m = h * 2, m * 3
        h, m = min(h, 90), min(m, 90)
        if not h and not m: m = unit
        role = 'bride' if i == 0 else rng.choice(['bridesmaid', 'bridesmaid', 'mother', 'bride' if rng.random() < .15 else 'junior'])
        done = ready - 5 * rng.randint(0, 30) if rng.random() < .15 else None
        ppl.append(person(i, role, h, m, done))
    w = dict(id='x', name='x', date='2027-01-09', readyBy=ready, buffer=buf, gap=rng.choice([0, 5, 5, 10, 15]),
             rule=rng.choice(['last', 'second', 'none']), brk=None, late=None, artists=arts, people=ppl)
    if rng.random() < .25:
        w['brk'] = dict(start=ready - 5 * rng.randint(8, 40), length=rng.choice([10, 15, 30]), who=rng.choice(['all', 'all', 'a0']))
    for p in ppl:
        for m, lk, pin, s in (('hair', 'hairWith', 'hairAt', 'H'), ('makeup', 'makeupWith', 'makeupAt', 'M')):
            if p[m] and rng.random() < .06: p[lk] = rng.choice(arts)['id']
            if p[m] and rng.random() < .05: p[pin] = ready - buf - p[m] - 5 * rng.randint(0, 20)
    if w['rule'] == 'second' and (sum(p['role'] == 'bride' for p in ppl) != 1 or len(ppl) < 2): w['rule'] = 'none'
    return w

def big(rng, harsh):
    na = rng.randint(1, 4)
    np_ = rng.randint(2, 5) if na == 1 else rng.randint(3, 14)
    if harsh: na, np_ = 4, rng.choice([12, 14, 16])
    ready = 660 + 5 * rng.randint(0, 36)
    skills = ['B'] if na == 1 else [rng.choice('BHM') for _ in range(na)]
    if 'B' not in skills: skills[0] = 'B'
    arts = [dict(id=f'a{i}', name=f'A{i}', skill=s, arrive=240 + 5 * rng.randint(0, 36 if harsh else 24)) for i, s in enumerate(skills)]
    bh, bm = rng.choice([45, 45, 30, 60]), rng.choice([45, 30, 45, 40])
    ppl = []
    for i in range(np_):
        if harsh:
            h, m = rng.choice([0, 30, 35, 40, 45, 60]), rng.choice([25, 30, 40, 45, 60])
        else:
            h, m = (rng.choice([60, 75, 90]), rng.choice([60, 75, 45])) if i == 0 else (bh, bm)
        done = ready - 5 * rng.randint(3, 40) if rng.random() < (.08 if harsh else .03) else None
        ppl.append(person(i, 'bride' if i == 0 else 'bridesmaid', h, m, done))
    w = dict(id='x', name='x', date='2027-01-09', readyBy=ready, buffer=rng.choice([0, 15, 15, 30]), gap=rng.choice([0, 5, 5, 10]),
             rule=rng.choice(['last', 'second', 'none']), brk=None, late=None, artists=arts, people=ppl)
    if rng.random() < .15: w['brk'] = dict(start=ready - 5 * rng.randint(12, 50), length=rng.choice([15, 30]), who='all')
    if rng.random() < .1: ppl[-1]['makeupWith'] = next(a['id'] for a in arts if a['skill'] in 'BM') if ppl[-1]['makeup'] else ''
    if rng.random() < .12:
        p = rng.choice(ppl)
        if p['makeup']: p['makeupAt'] = ready - w['buffer'] - p['makeup'] - 5 * rng.randint(0, 30)
    return w

def shuffled(w, rng):
    c = json.loads(json.dumps(w)); rng.shuffle(c['people']); rng.shuffle(c['artists']); return c

def engine(cases):
    r = subprocess.run(['node', str(HERE / 'engine.js')], input=json.dumps(cases), capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def common(w, o, tally, fails):
    """checks that apply to every case, large or small"""
    r = o['r']
    def fail(t): fails.append((t, w, r))
    if o['valid']: fail('input rejected by validate: ' + o['valid'])
    if r['ok']:
        tally['schedules checked'] += 1
        bad = ref.check(w, r['jobs'])
        if bad: fail('broken schedule ' + ','.join(sorted(set(bad))))
        if r['firstStart'] != min(x['start'] for x in r['jobs']): fail('headline start')
        if o['sum'] != ref.summary(w, r['jobs']): fail('summary numbers')
        if 'late' in o:
            tally['late cases'] += 1
            out, over, buf, missed, broken = ref.late(w, r['jobs'], o['marks'])
            l = o['late']
            key = lambda x: (x['p'], x['s'])
            if sorted(l['jobs'], key=key) != sorted(out, key=key): fail('late times')
            if {x['p']: x['min'] for x in l['over']} != over: fail('late over')
            if {x['p'] for x in l['buffer']} != buf: fail('late buffer')
            if sorted((m['p'], m['type'], m['min']) for m in l['missed']) != missed: fail('late missed')
            if l['brideBroken'] != broken: fail('late bride rule')
    elif r['kind'] == 'none':
        want = ref.shortfalls(w)
        got = {}
        for b in r['blocks']:
            if b['type'] == 'person': got['person', b['p']] = (b['need'], b['have'])
            if b['type'] == 'time': got['time', b['kind'], b['t']] = (b['need'], b['have'])
            if b['type'] in ('person', 'time'):
                tally['shortfall figures checked'] += 1
                if b['min'] != b['need'] - b['have'] or str(b['min']) not in b['text']: fail('shortfall text')
        if got != want: fail(f'shortfalls differ {got} != {want}')

def apply_fix(w, f):
    c = json.loads(json.dumps(w))
    t, x = f['type'], f.get('min', 0)
    if t == 'ready': c['readyBy'] += x
    if t == 'early':
        for a in c['artists']: a['arrive'] = max(240, a['arrive'] - x)
    if t == 'done':
        for p in c['people']:
            if p['doneBy'] is not None: p['doneBy'] = min(1435, p['doneBy'] + x)
    for p in c['people']:
        if t == 'pins': p['hairAt'] = p['makeupAt'] = None
        if t == 'locks': p['hairWith'] = p['makeupWith'] = ''
        if t == 'nodone': p['doneBy'] = None
    if t == 'rule': c['rule'] = 'none'
    if t == 'break': c['brk'] = None
    return c

def small_one(arg):
    w, o = arg
    tally, fails = collections.Counter(), []
    common(w, o, tally, fails)
    r = o['r']
    def fail(t): fails.append((t, w, r))
    def ask(x, floor=240):
        a = ref.feasible(x, floor, 600_000)
        if a is None: tally['reference gave up'] += 1
        return a
    if r['ok']:
        f = r['firstStart']
        if ask(w, f) is False: fail('solver says no schedule at engine start')
        later = ask(w, f + 5)
        if r['proven']:
            tally['"latest possible" claims'] += 1
            if later is True: fail('FALSE latest-possible claim')
            elif later is False: tally['"latest possible" claims proved by reference'] += 1
        else:
            tally['"a schedule that works"'] += 1
            if later is True: tally['...of which a later start existed'] += 1
    elif r['kind'] == 'none':
        a = ask(w)
        if r['proven']:
            tally['"impossible" claims'] += 1
            if a is True: fail('FALSE impossible claim')
            elif a is False: tally['"impossible" claims proved by reference'] += 1
        else:
            tally['"could not find"'] += 1
            if a is True: tally['...of which a schedule existed'] += 1
        for fx in r['fixes']:
            tally['fix suggestions'] += 1
            if ask(apply_fix(w, fx)) is False: fail('fix does not work: ' + fx['type'])
            if fx.get('exact') and fx['min'] > 5:
                tally['"smallest change" claims'] += 1
                if ask(apply_fix(w, dict(fx, min=fx['min'] - 5))) is True: fail('not the smallest: ' + fx['type'])
    else:
        tally['input problems'] += 1
    return tally, fails

def run(name, cases, small_check):
    tally, fails = collections.Counter(), []
    with Pool() as pool:
        chunks = [cases[i:i + 40] for i in range(0, len(cases), 40)]
        outs = [o for part in pool.map(engine, chunks) for o in part]
        pairs = [(c['w'], o) for c, o in zip(cases, outs)]
        if small_check:
            for t, f in pool.imap_unordered(small_one, pairs, 4):
                tally += t; fails += f
        else:
            # large cases are beyond the exhaustive solver: re-ask with people and artists shuffled and
            # look for an answer that contradicts a "latest possible" or "impossible" claim
            rng = random.Random(5)
            again = [dict(w=shuffled(w, rng)) for w, o in pairs]
            second = [o for part in pool.map(engine, [again[i:i + 40] for i in range(0, len(again), 40)]) for o in part]
            for (w, o), o2 in zip(pairs, second):
                common(w, o, tally, fails)
                r, r2 = o['r'], o2['r']
                tally['shuffled re-asks'] += 1
                if r['ok'] and r['proven'] and r2['ok'] and r2['firstStart'] > r['firstStart']: fails.append(('shuffle found a later start', w, r))
                if not r['ok'] and r.get('proven') and r2['ok']: fails.append(('shuffle found a schedule', w, r))
                if r['ok'] and not r2['ok'] and r2.get('proven'): fails.append(('shuffle says impossible', w, r))
                tally['ok proven' if r['ok'] and r['proven'] else 'ok works' if r['ok'] else r['kind'] + (' proven' if r.get('proven') else ' unproven')] += 1
    ms = sorted(o['ms'] for o in outs) or [0]
    print(f'--- {name}: {len(cases)} cases, {len(fails)} failures')
    for k, v in sorted(tally.items()): print(f'    {k}: {v}')
    print(f'    engine ms (node, {len(ms)} runs): median {ms[len(ms)//2]} p95 {ms[int(len(ms)*.95)]} max {ms[-1]}')
    for t, w, r in fails[:4]: print('FAIL', t, json.dumps(w), json.dumps(r)[:600])
    return len(fails)

def edges():
    base = lambda **k: dict(dict(id='x', name='x', date='2027-01-09', readyBy=600, buffer=15, gap=5, rule='last', brk=None, late=None,
        artists=[dict(id='a0', name='A', skill='B', arrive=360)], people=[person(0, 'bride', 60, 45), person(1, 'bridesmaid', 30, 30)]), **k)
    worked = base()
    noskill = base(artists=[dict(id='a0', name='A', skill='H', arrive=360)])
    early = base(readyBy=360, buffer=0, rule='none', artists=[dict(id='a0', name='A', skill='B', arrive=240)], people=[person(0, 'bride', 60, 65)])
    exact4am = base(readyBy=360, buffer=0, rule='none', artists=[dict(id='a0', name='A', skill='B', arrive=240)], people=[person(0, 'bride', 60, 60)])
    twobr = base(people=[person(0, 'bride', 60, 0), person(1, 'bride', 60, 0), person(2, 'bridesmaid', 30, 0)],
                 artists=[dict(id=f'a{i}', name='A', skill='B', arrive=360) for i in range(2)])
    lateArr = base(artists=[dict(id='a0', name='A', skill='B', arrive=900)])
    split = base(rule='none', brk=dict(start=480, length=30, who='all'))
    full = base(readyBy=780, people=[person(i, 'bride' if i == 0 else 'bridesmaid', 45, 40) for i in range(16)],
                artists=[dict(id=f'a{i}', name='A', skill='B', arrive=240) for i in range(4)])
    twins = base(rule='second', people=[person(i, 'bride' if i == 0 else 'bridesmaid', 30, 30) for i in range(5)],
                 artists=[dict(id=f'a{i}', name='A', skill='B', arrive=240) for i in range(2)])
    cases = [worked, noskill, early, exact4am, twobr, lateArr, split, full, twins]
    outs = engine([dict(w=w) for w in cases])
    fails = []
    tally = collections.Counter()
    for w, o in zip(cases, outs): common(w, o, tally, fails)
    r = [o['r'] for o in outs]
    expect = [('worked example 6:55 and proven', r[0]['ok'] and r[0]['firstStart'] == 415 and r[0]['proven']),
              ('no makeup artist is impossible', not r[1]['ok'] and r[1]['proven']),
              ('before 4 AM is refused', not r[2]['ok'] and r[2]['proven']),
              ('exactly 4 AM is allowed', r[3]['ok'] and r[3]['firstStart'] == 240),
              ('two brides', r[4]['ok']), ('arrival after D', not r[5]['ok']), ('break', r[6]['ok']), ('16 people', r[7]['ok']), ('twins', r[8]['ok'])]
    bad = [n for n, ok in expect if not ok] + [f[0] for f in fails]
    print(f'--- edge cases: {len(cases)} cases, {len(bad)} failures', bad)
    return len(bad)

if __name__ == '__main__':
    rng = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
    n = edges()
    n += run('small (exhaustive reference)', [dict(w=small(rng), lateSeed=i) for i in range(N_SMALL)], True)
    n += run('typical parties (checker)', [dict(w=big(rng, False), lateSeed=i) for i in range(N_TYP)], False)
    n += run('harsh: 4 artists, 12-16 people, uneven minutes (checker)', [dict(w=big(rng, True), lateSeed=i) for i in range(N_HARSH)], False)
    print('TOTAL FAILURES', n)
    sys.exit(1 if n else 0)
