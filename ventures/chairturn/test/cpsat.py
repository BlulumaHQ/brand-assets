"""Exact independent reference with OR-Tools CP-SAT (pip install ortools==9.15.6755), written from spec.md.
python3 cpsat.py [parties] [seed]   Every "latest possible", "impossible" and "smallest" claim is checked."""
import json, random, sys, collections, pathlib
from multiprocessing import Pool
from ortools.sat.python import cp_model
import reference as ref
import compare as C

HERE = pathlib.Path(__file__).parent

def solve(w, floor=240, maximise=False, limit=6):
    """(status, first start) with status 'yes' / 'no' / 'unknown'"""
    D, gap, jobs, arts = ref.D_of(w), w['gap'], ref.jobs_of(w), w['artists']
    people = {p['id']: p for p in w['people']}
    m = cp_model.CpModel()
    S, on = [], []
    for i, j in enumerate(jobs):
        p, d = people[j['p']], j['d']
        due = D if p['doneBy'] is None else min(D, p['doneBy'])
        if due - d < floor: return 'no', None
        u = m.new_int_var((floor + 4) // 5, (due - d) // 5, f's{i}')  # units of 5 minutes
        s = 5 * u
        if j['pin'] is not None: m.add(s == j['pin'])
        choice = {}
        for k, a in enumerate(arts):
            if not ref.can(a, j): continue
            x = m.new_bool_var(f'x{i}_{k}'); choice[k] = x
            m.add(s >= a['arrive']).only_enforce_if(x)
            b = ref.brk_of(w, a)
            if b:
                before = m.new_bool_var('')
                m.add(s + d <= b[0]).only_enforce_if([x, before])
                m.add(s >= b[1]).only_enforce_if([x, before.negated()])
        if not choice: return 'no', None
        m.add_exactly_one(choice.values())
        S.append(s); on.append(choice)
    for i in range(len(jobs)):
        for h in range(i + 1, len(jobs)):
            di, dh = jobs[i]['d'], jobs[h]['d']
            first = m.new_bool_var('')
            if jobs[i]['p'] == jobs[h]['p']:
                m.add(S[i] + di <= S[h]).only_enforce_if(first)
                m.add(S[h] + dh <= S[i]).only_enforce_if(first.negated())
            else:
                for k in set(on[i]) & set(on[h]):
                    m.add(S[i] + di + gap <= S[h]).only_enforce_if([on[i][k], on[h][k], first])
                    m.add(S[h] + dh + gap <= S[i]).only_enforce_if([on[i][k], on[h][k], first.negated()])
    # redundant constraints (implied by the rules) so that proofs finish quickly
    for k, a in enumerate(arts):
        mine = [i for i in range(len(jobs)) if k in on[i]]
        if not mine: continue
        m.add_no_overlap([m.new_optional_fixed_size_interval_var(S[i], jobs[i]['d'], on[i][k], '') for i in mine])
        here = []
        for pid in people:
            y = m.new_bool_var('')
            for i in mine:
                if jobs[i]['p'] == pid: m.add_implication(on[i][k], y)
            here.append(y)
        span = max(0, D - max(floor, a['arrive'])) + gap
        m.add(sum(jobs[i]['d'] * on[i][k] for i in mine) + gap * sum(here) <= span)
    m.add_cumulative([m.new_fixed_size_interval_var(S[i], j['d'], '') for i, j in enumerate(jobs)], [1] * len(jobs), len(arts))
    # identical chairs can be swapped: the earlier one takes at least as many minutes
    if not any(j['lock'] or j['pin'] is not None for j in jobs):
        for k in range(len(arts)):
            for h in range(k + 1, len(arts)):
                a, b = arts[k], arts[h]
                if (a['skill'], a['arrive'], ref.brk_of(w, a)) != (b['skill'], b['arrive'], ref.brk_of(w, b)): continue
                m.add(sum(j['d'] * on[i][k] for i, j in enumerate(jobs) if k in on[i]) >= sum(j['d'] * on[i][h] for i, j in enumerate(jobs) if h in on[i]))
    if w['rule'] != 'none':
        fin = {}
        for pid in people:
            fin[pid] = m.new_int_var(0, 1440, '')
            m.add_max_equality(fin[pid], [S[i] + j['d'] for i, j in enumerate(jobs) if j['p'] == pid])
        brides = [p for p in people if people[p]['role'] == 'bride']
        early = m.new_int_var(0, 1440, '')
        m.add_min_equality(early, [fin[b] for b in brides])
        later = []
        for o in people:
            if people[o]['role'] == 'bride': continue
            z = m.new_bool_var('')
            m.add(fin[o] > early).only_enforce_if(z)
            m.add(fin[o] <= early).only_enforce_if(z.negated())
            later.append(z)
        m.add(sum(later) == (0 if w['rule'] == 'last' else 1))
    if maximise:
        f = m.new_int_var(floor, D, 'first')
        for s in S: m.add(f <= s)
        m.maximize(f)
    so = cp_model.CpSolver()
    so.parameters.num_workers = 1
    so.parameters.max_time_in_seconds = limit
    r = so.solve(m)
    if r == cp_model.INFEASIBLE: return 'no', None
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        if maximise and r != cp_model.OPTIMAL: return 'unknown', None
        return 'yes', so.value(f) if maximise else None
    return 'unknown', None

def party(rng):
    """5-10 people, 2-4 artists, uneven minutes, breaks, locks, pins, done-by times"""
    np_, na, unit = rng.randint(5, 10), rng.randint(2, 4), rng.choice([5, 5, 15])
    ready, buf = 660 + 5 * rng.randint(0, 24), rng.choice([0, 0, 5, 15])
    skills = [rng.choice('BBBHM') for _ in range(na)]
    if 'B' not in skills: skills[0] = 'B'
    arts = [dict(id=f'a{i}', name=f'A{i}', skill=s, arrive=240 + 5 * rng.randint(0, 48)) for i, s in enumerate(skills)]
    ppl = []
    for i in range(np_):
        h, mk = unit * rng.randint(0, 90 // unit), unit * rng.randint(0, 75 // unit)
        if not h and not mk: mk = 30
        role = 'bride' if i == 0 else ('bride' if rng.random() < .03 else 'bridesmaid')
        done = ready - 5 * rng.randint(0, 36) if rng.random() < .05 else None
        ppl.append(C.person(i, role, h, mk, done))
    w = dict(id='x', name='x', date='2027-01-09', readyBy=ready, buffer=buf, gap=rng.choice([0, 5, 10, 15, 15, 30]),
             rule=rng.choice(['last', 'last', 'second', 'none']), brk=None, late=None, artists=arts, people=ppl)
    if rng.random() < .2: w['brk'] = dict(start=ready - 5 * rng.randint(10, 50), length=rng.choice([15, 30]), who=rng.choice(['all', 'all', 'a0']))
    for p in ppl:
        for key, lk, pin in (('hair', 'hairWith', 'hairAt'), ('makeup', 'makeupWith', 'makeupAt')):
            if p[key] and rng.random() < .04:
                p[lk] = rng.choice([a['id'] for a in arts if a['skill'] in ('B', 'H' if key == 'hair' else 'M')] or ['a0'])
            if p[key] and rng.random() < .025: p[pin] = ready - buf - p[key] - 5 * rng.randint(0, 36)
    if w['rule'] == 'second' and sum(p['role'] == 'bride' for p in ppl) != 1: w['rule'] = 'last'
    return w

def judge(arg):
    w, o = arg
    tally, fails = collections.Counter(), []
    C.common(w, o, tally, fails)
    r = o['r']
    def fail(t): fails.append((t, w, r))
    def ask(x, **k):
        a = solve(x, **k)
        if a[0] == 'unknown': tally['CP-SAT gave up'] += 1
        return a
    if r['ok']:
        # the schedule itself was checked rule by rule; a claim is false if anything can start 5 minutes later
        if r['proven']:
            tally['"latest possible" claims'] += 1
            st, _ = ask(w, floor=r['firstStart'] + 5)
            if st == 'no': tally['"latest possible" confirmed'] += 1
            if st == 'yes': fail('FALSE latest: a later first start exists')
        else:
            tally['"a schedule that works"'] += 1
            if solve(w, r['firstStart'] + 5, limit=1)[0] == 'yes': tally['...where a later start existed'] += 1
    elif r['kind'] == 'none':
        st, _ = ask(w)
        if r['proven']:
            tally['"nothing fits" claims'] += 1
            if st == 'yes': fail('FALSE nothing fits')
            elif st == 'no': tally['"nothing fits" confirmed'] += 1
        else:
            tally['"could not find in time"'] += 1
        for fx in r['fixes']:
            tally['fix suggestions'] += 1
            if ask(C.apply_fix(w, fx))[0] == 'no': fail('fix does not work: ' + fx['type'])
            if fx.get('exact') and fx['min'] > 5:
                tally['"smallest change" claims'] += 1
                if ask(C.apply_fix(w, dict(fx, min=fx['min'] - 5)))[0] == 'yes': fail('not the smallest: ' + fx['type'])
    return tally, fails

def main(n, seed):
    rng = random.Random(seed)
    reg = json.loads((HERE / 'regressions.json').read_text())
    cases = [dict(w=c['w'], lateSeed=i) for i, c in enumerate(reg)] + [dict(w=party(rng), lateSeed=i) for i in range(n)]
    tally, fails = collections.Counter(), []
    with Pool(2) as pool:
        outs = [o for part in pool.map(C.engine, [cases[i:i + 25] for i in range(0, len(cases), 25)]) for o in part]
        for t, f in pool.imap_unordered(judge, [(c['w'], o) for c, o in zip(cases, outs)], 5):
            tally += t; fails += f
    ms = sorted(o['ms'] for o in outs)
    print(f'--- CP-SAT: {len(cases)} parties ({len(reg)} regressions), {len(fails)} false claims or failures')
    for k, v in sorted(tally.items()): print(f'    {k}: {v}')
    print(f'    engine ms: median {ms[len(ms)//2]} p95 {ms[int(len(ms)*.95)]} max {ms[-1]}')
    for t, w, r in fails[:5]: print('FAIL', t, json.dumps(w), json.dumps(r)[:300])
    return len(fails)

if __name__ == '__main__':
    sys.exit(1 if main(*(int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (3200, 7)) else 0)
