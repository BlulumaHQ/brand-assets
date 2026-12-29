"""Independent day-by-day simulation written from spec.md. Uses exact fractions; never reads app.html."""
import calendar, math
from datetime import date, timedelta
from fractions import Fraction as Fr

def add_months(d, k):
    y, m = divmod(d.year * 12 + d.month - 1 + k, 12)
    return date(y, m + 1, min(d.day, calendar.monthrange(y, m + 1)[1]))

def rnd(x):  # half away from zero, cents
    s = -1 if x < 0 else 1
    return s * math.floor(abs(x) + Fr(1, 2))

def simulate(v, o, rent, M):
    """v: dict(A, N, H, W) with N already capped; money in cents. Returns month totals (Fraction) of (net, rent, empty)."""
    A, N = v['A'], v['N']
    rows = []
    free_end = M + timedelta(days=7 * o['free'])
    for k in range(N):
        d, end = add_months(A, k), add_months(A, k + 1)
        got = Fr(0); empty = 0
        by_len = {}
        while d < end:
            if d < M:
                empty += 1
            elif d >= free_end:
                L = calendar.monthrange(d.year, d.month)[1]
                by_len[L] = by_len.get(L, 0) + 1
            d += timedelta(days=1)
        for L, n in by_len.items(): got += Fr(rent * n, L)
        ec = Fr(v['W'] * empty, 7)
        one = o['cost'] if (add_months(A, k) <= M < end) or (k == N - 1 and M >= end) else 0
        rows.append((got - ec - one - v['H'], got, ec))
    return rows

def net(v, o, rent, M):
    return rnd(sum(r[0] for r in simulate(v, o, rent, M)))

def solve(u):
    """u: the vacancy as stored (dates as ISO strings, money in cents)."""
    A = date.fromisoformat(u['ready'])
    N = min([u['months']] + [o['lease'] for o in u['offers']])
    E = add_months(A, N)
    v = dict(A=A, N=N, H=u['holding'], W=u['emptyWeekly'])
    offs = []
    for i, o in enumerate(u['offers']):
        M = date.fromisoformat(o['movein']) if i == 0 else A + timedelta(days=7 * o['weeks'])
        rows = simulate(v, o, o['rent'], M)
        cum = [Fr(0)]
        for r in rows: cum.append(cum[-1] + r[0])
        offs.append(dict(M=M.isoformat(), net=rnd(cum[-1]),
            months=[rnd(cum[k + 1]) - rnd(cum[k]) for k in range(N)],
            rent=rnd(sum(r[1] for r in rows)), empty=rnd(sum(r[2] for r in rows))))
    hand = offs[0]['net']
    top = max(x['net'] for x in offs)
    res = dict(N=N, last=(E - timedelta(days=1)).isoformat(), offers=offs, winners=[i for i, x in enumerate(offs) if x['net'] == top])
    span = (E - A).days
    for i in range(1, len(offs)):
        o = u['offers'][i]
        # break-even: walk the days
        be = None
        if net(v, o, o['rent'], A) < hand:
            be = 'never'
        else:
            for d in range(1, span + 1):
                if net(v, o, o['rent'], A + timedelta(days=d)) < hand:
                    be = d - 1; break
            if be is None: be = 'open'
        offs[i]['be'] = be
        # needed rent: net is linear in rent
        M = date.fromisoformat(offs[i]['M'])
        base = sum(r[0] for r in simulate(v, o, 0, M))
        coef = sum(r[1] for r in simulate(v, o, 10**6, M)) / 10**6
        TOP = 10**8
        if rnd(base) >= hand: need = 0
        elif coef == 0: need = None
        else:
            need = max(0, math.ceil((hand - Fr(1, 2) - base) / coef) - 2)
            while rnd(base + coef * need) < hand: need += 1
            if need > TOP: need = None
        offs[i]['need'] = need
    return res

def solve_one(u, i, w):
    """Slider value: option i moving in w weeks after ready, minus the offer in hand."""
    A = date.fromisoformat(u['ready'])
    N = min([u['months']] + [o['lease'] for o in u['offers']])
    v = dict(A=A, N=N, H=u['holding'], W=u['emptyWeekly'])
    h, o = u['offers'][0], u['offers'][i]
    return net(v, o, o['rent'], A + timedelta(days=7 * w)) - net(v, h, h['rent'], date.fromisoformat(h['movein']))
