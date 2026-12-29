"""Independent brute-force solver (all subsets, billing by stepping, Fraction rounding) compared with every
figure the real app puts on screen. python3 test/reference.py [cases]"""
import json, os, pathlib, random, sys, itertools
from fractions import Fraction
from datetime import date, timedelta
from playwright.sync_api import sync_playwright

APP = 'http://app.test/'  # served from memory: file:// storage can lag behind a reload
HTML = '<!doctype html><meta charset="utf-8">' + (pathlib.Path(__file__).resolve().parent.parent / 'app.html').read_text()
KEY = 'while-youre-here.v1'
PRI = {1: 'Must', 2: 'Soon', 3: 'Someday'}


def usd(c): return '${:,}.{:02d}'.format(c // 100, c % 100)


def billed(w, mn, step):
    b = mn
    while b < w: b += step
    return b


def cost(fee, rate, b):
    x = Fraction(rate * b, 60)
    n = x.numerator // x.denominator
    return fee + n + (1 if x - n >= Fraction(1, 2) else 0)


def best(jobs, cap):
    win, key = (), None
    for r in range(len(jobs) + 1):
        for c in itertools.combinations(range(len(jobs)), r):
            m = sum(jobs[i]['m'] for i in c)
            if m > cap: continue
            k = (*(sum(jobs[i]['p'] == p for i in c) for p in (1, 2, 3)), m, tuple(i in c for i in range(len(jobs))))
            if key is None or k > key: win, key = c, k
    return win


def make(rng):
    n = rng.randint(1, 12)
    small = rng.random() < .5
    jobs = []
    for i in range(n):
        m = rng.choice([5, 10, 15, 20, 30]) if small else rng.randint(1, rng.choice([60, 240, 1440]))
        jobs.append(dict(id=i + 1, name=f'Job {i+1}', trade='Handyman', mins=str(m), pri=rng.randint(1, 3),
                         main=False, done='', sample=False, added=True))
        if rng.random() < .05: jobs[-1]['mins'] = ''
        if rng.random() < .05: jobs[-1]['done'] = '2026-05-05'
        if rng.random() < .05: jobs[-1]['trade'] = 'Plumber'
    for j in rng.sample(jobs, min(len(jobs), rng.choice([1, 1, 1, 2, 3]))):
        j['main'] = True
    jobs[0]['trade'] = 'Handyman'
    fee = rng.choice([0, 4500, rng.randint(0, 1000000)])
    rate = rng.choice([8000, 7999, 1, rng.randint(0, 1000000)])
    mn = rng.choice([0, 60, 90, 120, 240, rng.randint(0, 1440)])
    step = rng.choice([1, 15, 30, 60, rng.randint(1, 240)])
    d = lambda c: f'{c//100}.{c%100:02d}'
    t = dict(key='handyman', fee=d(fee), rate=d(rate), min=str(mn), step=str(step), date='',
             s=dict.fromkeys(['fee', 'rate', 'min', 'step', 'date'], False))
    return dict(v=1, seq=n, cur='handyman', jobs=jobs, terms=[t]), (fee, rate, mn, step)


def expect(state, nums):
    fee, rate, mn, step = nums
    jobs = [j for j in state['jobs'] if not j['done'] and j['trade'] == 'Handyman']
    main = [j for j in jobs if j['main']]
    none = lambda why: dict(lines=[why], pro='')
    if not jobs: return none('No open jobs here. Add one below.')
    if not main: return none('Tick the main job you are booking this visit for.')
    if any(not j['mins'] for j in main): return none('Add the minutes for your main job. Ask the pro if you do not know.')
    others = [dict(j, m=int(j['mins']), p=j['pri']) for j in jobs if not j['main'] and j['mins']]
    blank = [j for j in jobs if not j['main'] and not j['mins']]
    w = sum(int(j['mins']) for j in main)
    b = billed(w, mn, step); spare = b - w
    win = best(others, spare)
    fit = [others[i] for i in win]; left = [j for i, j in enumerate(others) if i not in win]
    used = sum(j['m'] for j in fit); total = cost(fee, rate, b)
    L = []
    if fit: L.append(f"{len(fit)} more job{'' if len(fit)==1 else 's'} {'fits' if len(fit)==1 else 'fit'} in time you are already paying for.")
    elif spare: L.append(f'No other job on your list fits in the {spare} spare minutes.')
    else: L.append('No spare minutes: your main work fills the billed time.')
    L.append(f'Billed: {b} min. Main work: {w} min. Spare already paid for: {spare} min.')
    bp = sorted(fit, key=lambda j: j['p'])
    if fit:
        L += [f"{j['name']} - {j['m']} min, {PRI[j['p']]}" for j in bp]
        L.append(f'These use {used} of the {spare} spare minutes; {spare-used} min still unused. No added cost by these numbers.')
    r = ' (rounded to the cent)' if Fraction(rate * b, 60).denominator != 1 else ''
    L.append(f'This visit: {usd(total)} = {usd(fee)} call-out + {usd(total-fee)} for {b} billed minutes{r}. Parts and tax not included.')
    if left:
        L.append('Left over')
        for j in left:
            nb = billed(w + used + j['m'], mn, step); c = cost(fee, rate, nb)
            L.append(f"{j['name']} - {j['m']} min, {PRI[j['p']]}. Adding only this one: visit {usd(c)} (+{usd(c-total)}, {nb-b} more billed min).")
        lm = sum(j['m'] for j in left); sb = billed(lm, mn, step)
        L.append(f"All {len(left)} left-over job{'' if len(left)==1 else 's'} as a second separate visit: {usd(cost(fee,rate,sb))} ({lm} min of work, {sb} billed, call-out fee included).")
    else: L.append('Nothing with a time is left over.')
    if blank: L.append('No time yet, so not counted: ' + '; '.join(j['name'] for j in blank) + '.')
    pro = ['Handyman visit', '', 'Main:'] + [f"- {j['name']} (about {j['mins']} min)" for j in main]
    if fit: pro += ['', 'If time allows, in this order:'] + [f"- {j['name']} (about {j['m']} min)" for j in bp]
    pro += ['', f'Total about {w+used} min. Please tell me if this will not fit, or if a job needs a different pro.']
    return dict(lines=L, pro='\n'.join(pro))


def main(n):
    rng = random.Random(20261229); bad = 0; kinds = dict(figures=0, fit=0, left=0, rounded=0, noanswer=0)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox'])
        pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.route('http://app.test/**', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=HTML)); pg.goto(APP)
        for case in range(n):
            state, nums = make(rng)
            pg.evaluate('([k,v])=>localStorage.setItem(k,v)', [KEY, json.dumps(state)]); pg.reload()
            got = pg.evaluate("""()=>({lines:[...document.querySelectorAll('#answer>p,#answer>h2,#answer li')].map(e=>e.textContent),
              pro:document.getElementById('protext').value,
              info:[...document.querySelectorAll('#jobs article')].map(c=>c.querySelector('.info').textContent)})""")
            want = expect(state, nums)
            want['info'] = [(f"{j['mins']} min" if j['mins'] else 'no time yet') + ' · ' + PRI[j['pri']]
                            for j in state['jobs'] if not j['done'] and j['trade'] == 'Handyman']
            if got != want:
                bad += 1
                if bad < 4: print('CASE', case, json.dumps(state), '\nGOT ', got, '\nWANT', want)
            t = '\n'.join(want['lines'])
            kinds['figures'] += 'This visit' in t; kinds['noanswer'] += 'This visit' not in t
            kinds['fit'] += 'These use' in t; kinds['left'] += 'Left over' in t; kinds['rounded'] += 'rounded to the cent' in t
        b.close()
    print(f'{n} cases, {bad} mismatches, {len(errs)} script errors; {kinds}')
    sys.exit(1 if bad or errs else 0)


main(int(sys.argv[1]) if len(sys.argv) > 1 else 2500)
