"""Independent brute-force solver (every permutation) compared with the app's screen on random cases.
Cases are written into localStorage and announced with a storage event, so the app's real load, solve and render run.
usage: python3 reference.py [cases]"""
import sys, json, random, itertools, math, pathlib, os
from playwright.sync_api import sync_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'app.html').as_uri()

def clock(sec):
    m = -(-sec // 60); nxt = ' (next day)' if m >= 1440 else ''
    m %= 1440; h, mm = divmod(m, 60)
    return f"{h % 12 or 12}:{mm:02d} {'am' if h < 12 else 'pm'}{nxt}"
def dur(s):
    m, x = divmod(s, 60)
    return (f'{m} min' + (f' {x} s' if x else '')) if m else f'{x} s'
def secs(hhmm): h, m = hhmm.split(':'); return int(h) * 3600 + int(m) * 60

def walked(seq, spot):
    total = 0
    for members in seq:
        total += len(spot ^ members); spot = members
    return total

def brute(rest, spot, flagged, early):
    """rest: list of (members:set, pin). returns tuple of indexes"""
    n = len(rest)
    if not n: return ()
    lastg = [m for m, p in rest if p == 'last']
    counted = [f for f in flagged if not (lastg and f in lastg[0])]
    best = None
    for perm in itertools.permutations(range(n)):
        if any(rest[g][1] == 'first' and i != 0 for i, g in enumerate(perm)): continue
        if any(rest[g][1] == 'last' and i != n - 1 for i, g in enumerate(perm)): continue
        seq = [rest[g][0] for g in perm]
        def place(f): return max([i + 1 for i, m in enumerate(seq) if f in m], default=0)
        moves = walked(seq, spot) + len(seq[-1])
        key = (max([place(f) for f in counted], default=0) if early else 0, moves, moves - len(seq[-1]), sum(place(f) for f in flagged), perm)
        if best is None or key < best: best = key
    return best[-1]

def expect(st):
    ppl = st['people']; names = {p['id']: p['name'].strip() or f'Person {i+1}' for i, p in enumerate(ppl)}
    order_ids = [p['id'] for p in ppl]
    G = {g['id']: dict(name=g['name'].strip() or f'Group {i+1}', m=set(g['members']), pin=g['pin'], secs=int(round(float(g['min']) * 60))) for i, g in enumerate(st['groups'])}
    lst = lambda s: ', '.join(names[i] for i in order_ids if i in s) or 'nobody'
    done = [G[i] for i in st['done']]
    rest = [G[g['id']] for g in st['groups'] if g['id'] not in st['done']]
    spot = done[-1]['m'] if done else set()
    flagged = [p['id'] for p in ppl if p['early']]
    early = st['mode'] == 'early'
    pairs = [(g['m'], g['pin']) for g in rest]
    seq = [rest[i] for i in brute(pairs, spot, flagged, early)]
    alt = [rest[i] for i in brute(pairs, spot, flagged, not early)]
    walk = int(st['walk']); start, end = secs(st['start']), secs(st['end'])
    dm = walked([g['m'] for g in done], set())
    din = 0; cur = set()
    for g in done: din += len(g['m'] - cur); cur = g['m']
    ins, outs = din, dm - din
    timed = bool(st['now']) or not done
    at = secs(st['now']) if st['now'] else start
    cur = spot; steps = []; call = []; E = []
    for i, g in enumerate(seq):
        i_, o_, stay = g['m'] - cur, cur - g['m'], g['m'] & cur
        ins += len(i_); outs += len(o_)
        a = at; at += (len(i_) + len(o_)) * walk + g['secs']; E.append(at)
        no = len(done) + i + 1
        steps.append([f"{no}. {g['name']}" + (f' · {clock(a)} to {clock(at)}' if timed else ''), f'Walk in ({len(i_)}): {lst(i_)}', f'Walk out ({len(o_)}): {lst(o_)}', f'Stay ({len(stay)}): {lst(stay)}'])
        call.append(f"{no}. {g['name'].upper()}" + (f'  {clock(a)}' if timed else '') + f"\nCome in: {lst(i_)}\nStay: {lst(stay)}\nFree to go: {lst(o_)}")
        cur = g['m']
    outs += len(cur)
    moves = ins + outs
    restm = [g['m'] for g in rest]
    typed = dm + walked(restm, spot) + len(restm[-1] if restm else spot)
    altn = dm + walked([g['m'] for g in alt], spot) + len(alt[-1]['m'] if alt else spot)
    head = f"Next: {seq[0]['name']}. {len(seq)} group{'s' if len(seq)!=1 else ''} left." if seq else f"All {len(done)} group{'s' if len(done)!=1 else ''} shot."
    if seq and not timed:
        head += ' No clock times yet. Shooting has started, so give the time now: tap Use the clock, or type it under Times.'
    elif seq:
        d = at - end
        head += f" Ends about {clock(at)}, " + (f'{dur(d)} over' if d > 0 else f'{dur(-d)} under' if d < 0 else 'exactly on') + f' your {clock(end)} finish.'
    diff = typed - moves
    totals = f'People walking in or out: {moves} ({ins} in, {outs} out). In the order you typed: {typed}' + (f', so this saves {diff}.' if diff > 0 else f', which is {-diff} fewer than this order.' if diff < 0 else ', the same.')
    other = ('With finish-early people first instead: ' if not early else 'With fewest people walking instead: ') + f'{altn} walking.'
    warns = []
    if any((g['pin'] == 'first' and i) or (g['pin'] == 'last' and i != len(rest) - 1) for i, g in enumerate(rest)): warns.append('The typed order breaks your first/last mark.')
    early_lines = []
    for f in flagged:
        places = [i for i, g in enumerate(seq) if f in g['m']]
        if places:
            p = places[-1]; early_lines.append(f'{names[f]}: done {'at ' + clock(E[p]) + ' ' if timed else ''}(shot {len(done)+p+1} of {len(done)+len(seq)})')
        else:
            early_lines.append(f"{names[f]}: " + ('already done' if any(f in g['m'] for g in done) else 'not in any group'))
        l = [g for g in rest if g['pin'] == 'last' and f in g['m']]
        if l: warns.append(f"{names[f]} is in “{l[0]['name']}”, which must be last, so cannot finish early.")
    return dict(head=head, totals=totals, other=other, warns=' '.join(warns), early=early_lines, steps=steps,
                lastout=f'After the last shot, {len(cur)} walk out (counted above, not timed).' if seq else '',
                call=(('NO CLOCK TIMES: shooting has started and no time now is given.\n\n' if not timed else f"Times counted from {clock(secs(st['now']))}.\n\n" if st['now'] else '') + '\n\n'.join(call)) if call else 'Nothing left to call.',
                nowline=f"Time now set at {clock(secs(st['now']))}." if st['now'] else '',
                done='Already shot: ' + '; '.join(f"{i+1}. {g['name']}" for i, g in enumerate(done)) if done else '')

def case(rng, ng):
    np_ = rng.randint(1, rng.choice([5, 8, 14, 40]))
    people = [dict(id=i + 1, name=rng.choice(['', f'P{i}', f'<b>{i}</b>', f'Aunt {i}']), early=rng.random() < rng.choice([0, .15, .4]), sample=False) for i in range(np_)]
    groups = []
    for j in range(ng):
        k = rng.randint(1, np_)
        mem = rng.sample(range(1, np_ + 1), k)
        if groups and rng.random() < .1: mem = list(groups[-1]['members'])
        groups.append(dict(id=100 + j, name=rng.choice(['', f'G{j}', f'Side {j} & co']), members=mem, min=rng.choice(['0.1', '.5', '1', '1.5', '2.7', '30', str(rng.randint(1, 9))]), pin='', sample=False))
    if rng.random() < .3: rng.choice(groups)['pin'] = 'first'
    if rng.random() < .3:
        g = rng.choice(groups)
        if not g['pin']: g['pin'] = 'last'
    done = rng.sample([g['id'] for g in groups], rng.randint(0, ng)) if rng.random() < .3 else []
    s = rng.randint(0, 1438)
    e = rng.randint(s + 1, 1439)
    hh = lambda m: f'{m//60:02d}:{m%60:02d}'
    return dict(v=1, seq=500, mode=rng.choice(['early', 'few']), start=hh(s), end=hh(e), walk=str(rng.choice([0, 1, 10, 15, 25, 120, rng.randint(0, 120)])),
                now=hh(rng.randint(0, 1439)) if rng.random() < (.6 if done else .15) else '', touched=dict(start=True, end=True, walk=True), people=people, groups=groups, done=done)

READ = """raw=>{localStorage.setItem('cousins-next.v1',raw);window.dispatchEvent(new StorageEvent('storage',{key:'cousins-next.v1'}));
const t=i=>document.getElementById(i).textContent, ps=s=>[...document.querySelectorAll(s)].map(e=>e.textContent);
return {nowline:t('nowline'),head:t('headline'),totals:t('totals'),other:t('other'),warns:t('warns'),early:ps('#early p'),
steps:[...document.querySelectorAll('#steps .step')].map(s=>[...s.querySelectorAll('p')].map(p=>p.textContent)),
lastout:t('lastout'),call:t('calllist'),done:(document.querySelector('#done p')||{}).textContent||''}}"""

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2200
    rng = random.Random(7); bad = 0; values = 0
    sizes = [rng.choice([1, 2, 3, 4, 5, 5, 6, 6, 7]) for _ in range(N)] + [8] * (N // 55) + [9] * (N // 275) + [10] * (N // 1100)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox'])
        pg = b.new_page(); errs = []; pg.on('pageerror', lambda x: errs.append(str(x))); pg.goto(APP)
        for i, ng in enumerate(sizes):
            st = case(rng, ng); st['seq'] += i % 2
            want = expect(st); got = pg.evaluate(READ, json.dumps(st))
            values += len(want['steps']) * 4 + len(want['early']) + 7
            if want != got:
                bad += 1
                if bad < 4: print('MISMATCH', i, json.dumps(st), {k: (want[k], got[k]) for k in want if want[k] != got[k]})
        # 12 groups, 40 people: too big to brute force; time it and check it beats 3000 random orders
        worst = 0
        for i in range(20):
            st = case(rng, 12); st['done'] = []; st['mode'] = 'few'
            for g in st['groups']: g['pin'] = ''
            ms = pg.evaluate("raw=>{const a=performance.now();localStorage.setItem('cousins-next.v1',raw);window.dispatchEvent(new StorageEvent('storage',{key:'cousins-next.v1'}));return performance.now()-a}", json.dumps(st))
            worst = max(worst, ms)
            txt = pg.locator('#totals').text_content(); shown = int(txt.split(': ')[1].split(' ')[0])
            sets = [set(g['members']) for g in st['groups']]
            for _ in range(3000):
                rng.shuffle(sets); assert walked(sets, set()) + len(sets[-1]) >= shown, 'random order beats app'
        b.close()
    print(f'{len(sizes)} brute-force cases, {bad} mismatches, about {values} screen lines compared; script errors {len(errs)}; 12-group renders: 20, slowest {worst:.0f} ms')
    sys.exit(1 if bad or errs else 0)
main()
