"""Written from test/spec.md only. Piece by piece, day by day; shares nothing with app.html."""
from datetime import date, timedelta
ONE = timedelta(days=1)
D = date.fromisoformat
HORIZON = 3650

def jsday(d): return d.isoweekday() % 7

class Piece:
    __slots__ = ('order', 'stage', 'ready')
    def __init__(s, order, stage, ready=None): s.order, s.stage, s.ready = order, stage, ready

def prepare(orders, cfg):
    out = []
    for i, o in enumerate(orders):
        make = -(-o['qty'] * (100 + cfg['loss']) // 100)
        done = min(o['done'], make); bisq = min(o['bisqued'], make - done); thr = min(o['thrown'], make - done - bisq)
        out.append(dict(i=i, due=D(o['due']), make=make, dryby=o['dryby'], done=done, bisq=bisq, thr=thr, left=make - done - bisq - thr))
    return sorted(out, key=lambda x: (x['due'], x['i']))

def pack_day(u, cfg):
    if cfg['pack'] == 0: return u
    day, n = u, 0
    while True:
        if jsday(day) in cfg['days']:
            n += 1
            if n == cfg['pack']: return day
        day += ONE

def run(lst, cfg, today, start):
    free = max(today, D(cfg['kfree'])) if cfg['kfree'] else today
    pieces = []
    for rank, p in enumerate(lst):
        pieces += [Piece(rank, 'todo') for _ in range(p['left'])]
        pieces += [Piece(rank, 'wet', max(today, D(p['dryby'])) if p['dryby'] else today + timedelta(cfg['dry'])) for _ in range(p['thr'])]
        pieces += [Piece(rank, 'held_b') for _ in range(p['bisq'])]
        pieces += [Piece(rank, 'held_f') for _ in range(p['done'])]
    by_order = [[x for x in pieces if x.order == r] for r in range(len(lst))]
    finished = [None] * len(lst)
    kiln = None
    loads, days = [], {}
    for n in range(HORIZON):
        if all(f is not None for f in finished): break
        t = today + timedelta(n)
        if kiln and kiln[0] == t:
            for x in kiln[2]: x.stage = 'bisqued' if kiln[1] == 'bisque' else 'fin'
            kiln = None
        for x in pieces:
            if x.stage == 'wet' and x.ready <= t: x.stage = 'dry'
            if x.stage == 'glazed' and x.ready <= t: x.stage = 'loadable'
            if t == free and x.stage == 'held_b': x.stage = 'bisqued'
            if t == free and x.stage == 'held_f': x.stage = 'fin'
        for r, ps in enumerate(by_order):
            if finished[r] is None and all(x.stage == 'fin' for x in ps): finished[r] = t
        if jsday(t) not in cfg['days']: continue
        def note(kind, chosen):
            count = {}
            for x in chosen: count[x.order] = count.get(x.order, 0) + 1
            for r in sorted(count): days.setdefault(t, []).append([kind, lst[r]['i'], count[r]])
        if t >= start:
            chosen = [x for x in pieces if x.stage == 'todo'][:cfg['perDay']]
            for x in chosen: x.stage, x.ready = 'wet', t + timedelta(cfg['dry'])
            note('throw', chosen)
        chosen = [x for x in pieces if x.stage == 'bisqued'][:cfg['gpd']]
        for x in chosen: x.stage, x.ready = 'glazed', t + ONE
        note('glaze', chosen)
        if t < free or kiln: continue
        options = []
        for pref, kind, waiting, before, size, length in (
                (0, 'glaze', 'loadable', ('todo', 'wet', 'dry', 'bisqued', 'glazed', 'loadable', 'held_b'), cfg['gcap'], cfg['gdays']),
                (1, 'bisque', 'dry', ('todo', 'wet', 'dry'), cfg['bcap'], cfg['bdays'])):
            queue = [x for x in pieces if x.stage == waiting]
            if not queue: continue
            urgent = None
            for ps in by_order:
                need = [x for x in ps if x.stage in before]
                if need: urgent = need; break
            if len(queue) >= size or all(x.stage == waiting for x in urgent):
                options.append((queue[0].order, pref, kind, queue[:size], length))
        if options:
            _, _, kind, load, length = min(options, key=lambda o: o[:2])
            for x in load: x.stage = 'kiln'
            out = t + timedelta(length)
            kiln = (out, kind, load)
            count = {}
            for x in load: count[x.order] = count.get(x.order, 0) + 1
            loads.append(dict(date=t.isoformat(), out=out.isoformat(), kind=kind, c=[[lst[r]['i'], count[r]] for r in sorted(count)]))
    ready = [None if f is None else pack_day(f, cfg) for f in finished]
    return ready, loads, days

def good(p, r): return r is not None and r <= p['due']

def latest(lst, cfg, today):
    base = run(lst, cfg, today, today)[0]
    keep = [k for k, p in enumerate(lst) if good(p, base[k])]
    if not any(lst[k]['left'] > 0 for k in keep): return None
    last = None
    for n in range(HORIZON):
        s = today + timedelta(n)
        if jsday(s) not in cfg['days']: continue
        r = run(lst, cfg, today, s)[0]
        if any(not good(lst[k], r[k]) for k in keep): break
        last = s
    return last

def compute(cfg, orders, today_iso):
    today = D(today_iso)
    lst = prepare(orders, cfg)
    ready, loads, days = run(lst, cfg, today, today)
    iso = lambda d: None if d is None else d.isoformat()
    res = [None] * len(orders)
    for k, p in enumerate(lst):
        res[p['i']] = dict(make=p['make'], left=p['left'], ready=iso(ready[k]), late=None if ready[k] is None else (ready[k] - p['due']).days,
                           alone=iso(latest([p], cfg, today)), aloneReady=iso(run([p], cfg, today, today)[0][0]))
    return dict(start=iso(latest(lst, cfg, today)), orders=res, loads=loads, days=[[t.isoformat(), days[t]] for t in sorted(days)])
