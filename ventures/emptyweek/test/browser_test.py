import json, random, pathlib, sys, copy, multiprocessing
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import reference as ref
ROOT = pathlib.Path(__file__).parent.parent
SHOTS = pathlib.Path('/tmp/claude-0/-home-claude/75dc5205-a565-578c-92d9-4422bdf64a6e/scratchpad/emptyweek')
html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + (ROOT/'app.html').read_text() + '</body></html>'
URL = 'https://app.test/'
KEY = 'emptyweek.v1'
passed = []; failed = []
def check(name, cond, info=''):
    (passed if cond else failed).append(name)
    if not cond: print('FAIL', name, info)

def money(c):
    s = '-' if c < 0 else ''; a = abs(c); return f'{s}${a//100:,}.{a%100:02d}'
def nice(d):
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return f'{d:%b} {d.day}, {d.year}'
def weeks(d):
    w, r = divmod(d, 7); return f"{w} week{'' if w==1 else 's'}" + (f" {r} day{'' if r==1 else 's'}" if r else '')
def gap(d):
    return f'{money(d)} more than the offer in hand' if d > 0 else f'{money(-d)} less than the offer in hand' if d < 0 else 'the same as the offer in hand, to the cent'

# ---------- random cases ----------
def rdate(rng):
    r = rng.random()
    if r < .2: return date(rng.choice([2024, 2027, 2028, 2096, 2100]), 2, rng.choice([1, 27, 28]))
    if r < .35: return date(rng.choice([2024, 2028]), 2, 29)
    if r < .5: y = rng.randint(2000, 2099); m = rng.randint(1, 12); return ref.add_months(date(y, m, 1), 1) - timedelta(days=rng.randint(1, 3))
    if r < .6: return date(rng.randint(2000, 2099), 12, rng.randint(25, 31))
    if r < .7: return date(rng.choice([2027, 2028]), rng.choice([3, 11]), rng.randint(1, 15))
    return date(2000, 1, 1) + timedelta(days=rng.randint(0, 36800))
def rmoney(rng, lo, hi):
    x = rng.randint(lo, hi); return x - x % rng.choice([1, 100, 5000]) if x >= 5000 else x
def rcase(rng, i):
    A = rdate(rng)
    months = rng.choice([1, 2, 3, 6, 12, 12, 12, 12, rng.randint(1, 36)])
    base = rmoney(rng, 50000, 600000)
    offs = []
    for k in range(rng.choice([1, 2, 2, 2, 3, 4])):
        r = max(100, base + rng.choice([0, 0, 1, -1, rng.randint(-40000, 60000)]))
        o = dict(id=f'o{k}', name=f'P{k}', rent=r, lease=rng.choice([12, 12, 12, 24, months, rng.randint(1, 36)]),
                 free=rng.choice([0, 0, 0, 1, 4, rng.randint(0, 26)]), cost=rng.choice([0, 0, rmoney(rng, 0, 200000)]))
        if k == 0: o['movein'] = min(date(2100, 12, 31), A + timedelta(days=rng.choice([0, 0, rng.randint(0, 45), rng.randint(0, 500)]))).isoformat()  # typed dates stop at 2100
        else: o['weeks'] = rng.choice([0, rng.randint(0, 8), rng.randint(0, 8), rng.randint(0, 156)])
        offs.append(o)
    if len(offs) > 1 and rng.random() < .05:  # exact ties
        c = copy.deepcopy(offs[0]); del c['movein']; c['id'] = 'o1'; c['name'] = 'P1'; c['weeks'] = 0; offs[0]['movein'] = A.isoformat(); offs[1] = c
    return dict(id='u1', name='Case', ready=A.isoformat(), months=months, holding=rng.choice([0, rmoney(rng, 0, 300000)]),
                emptyWeekly=rng.choice([0, 3500, rmoney(rng, 0, 50000), rng.randint(0, 999)]), offers=offs)

def expected_headline(u, R):
    o = R['offers']; n = lambda i: f'"{u["offers"][i]["name"]}"'
    over = f"Over {R['N']} month{'' if R['N']==1 else 's'}, "
    if len(o) == 1: return over + f'{n(0)} collects {money(o[0]["net"])} after the costs you entered. Add a waiting option to compare.'
    w = R['winners']
    if len(w) > 1:
        who = 'all offers collect' if len(w) == len(o) else ' and '.join(n(i) for i in w) + ' collect'
        rest = ' and '.join(f'{money(o[w[0]]["net"]-o[k]["net"])} more than {n(k)}' for k in range(len(o)) if k not in w)
        return over + f'{who} the same to the cent: {money(o[w[0]]["net"])}.' + (f' That is {rest}.' if rest else '')
    i = w[0]
    other = max(range(1, len(o)), key=lambda k: (o[k]['net'], -k)) if i == 0 else 0
    return over + f'{n(i)} collects {money(o[i]["net"]-o[other]["net"])} more than {n(other)}.'
def expected_be(u, R, i):
    be = R['offers'][i]['be']; n = f'"{u["offers"][i]["name"]}"'; h = f'"{u["offers"][0]["name"]}"'
    if be == 'never': return f'{n} collects less than {h} even if it were rented on the ready date. No wait breaks even ' + ('with these terms.' if any(u['offers'][k]['free'] or u['offers'][k]['cost'] for k in (0, i)) else 'at this rent.')
    if be == 'open': return f'{n} does not fall behind {h} for any move-in date inside the comparison period.'
    A = date.fromisoformat(u['ready']); d = A + timedelta(days=be)
    rel = (d - date.fromisoformat(u['offers'][0]['movein'])).days
    r = 'the same day as the offer in hand would move in' if rel == 0 else f"{abs(rel)} day{'' if abs(rel)==1 else 's'} {'after' if rel>0 else 'before'} the offer-in-hand move-in"
    return f'Latest move-in for {n} to collect at least as much: {nice(d)} ({weeks(be)} after the ready date; {r}). One day later, it collects less.'
def expected_need(u, R, i):
    need = R['offers'][i]['need']; w = u['offers'][i]['weeks']; at = f"At {w} week{'' if w==1 else 's'}, "
    A = date.fromisoformat(u['ready']); E = ref.add_months(A, R['N']); M = A + timedelta(days=7*w)
    if M >= E: return at + f'the lease would start after the comparison period ends ({nice(E - timedelta(days=1))}), so no rent is counted for it.'
    if M + timedelta(days=7*u['offers'][i]['free']) >= E: return at + 'the free weeks last past the end of the comparison period, so no rent is counted for it.'
    if need is None: return at + 'no monthly rent up to $1,000,000 would be enough.'
    if need == 0: return at + 'any rent would collect at least as much.'
    if need > 10**7: return at + 'it would take more than $100,000 a month.'
    return at + f'it needs at least {money(need)} a month to collect as much as the offer in hand.'

DOM = '''()=>({head:document.getElementById('headline').textContent, period:document.getElementById('periodtext').textContent,
 res:[...document.querySelectorAll('.res')].map(c=>{const t=s=>{const e=c.querySelector(s);return e?e.textContent:null};return{sub:t('p.mute'),rent:t('.r-rent'),empty:t('.r-empty'),cost:t('.r-cost'),hold:t('.r-hold'),net:t('.r-net'),gap:t('.r-gap'),be:t('.r-be'),need:t('.r-need')}}),
 rows:[...document.querySelectorAll('#tbl tbody tr')].map(r=>[...r.cells].map(c=>c.textContent)), foot:[...document.querySelectorAll('#tbl tfoot td')].map(c=>c.textContent),
 week:document.getElementById('weektext')?document.getElementById('weektext').textContent:null, wk:document.getElementById('week')?+document.getElementById('week').value:null})'''

def make_cases(N):
    rng = random.Random(20261229)
    return [rcase(rng, i) for i in range(N)], rng
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
cases, rng = make_cases(N)
with multiprocessing.Pool(2) as pool:  # reference answers, computed before the browser starts
    REFS = pool.map(ref.solve, cases, chunksize=10)
print('reference done', flush=True)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    errors = []
    def context(w=390, h=844, now=None, tz='America/Toronto'):
        c = b.new_context(viewport={'width': w, 'height': h}, timezone_id=tz, accept_downloads=True)
        c.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url == URL else r.abort())
        return c
    def page(c, now=None):
        pg = c.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
        if now: pg.clock.install(time=now)
        pg.goto(URL); return pg
    def stored(pg): return json.loads(pg.evaluate(f"localStorage.getItem('{KEY}')") or 'null')
    def put(pg, units, current=None):
        d = dict(app='emptyweek', version=1, current=current or (units[0]['id'] if units else ''), units=units)
        pg.evaluate(f"d=>localStorage.setItem('{KEY}',JSON.stringify(d))", d); pg.reload(); return d
    def fill(pg, sel, v): pg.locator(sel).fill(v); pg.locator(sel).blur()  # values are saved on leaving the field
    def click(pg, sel): pg.wait_for_timeout(380); pg.locator(sel).click()

    # ---- A. 6000 random cases, app numbers vs day-by-day reference ----
    c = context(); pg = page(c)
    mism = 0; stats = dict(never=0, open=0, day=0, tie=0, short=0, neednone=0, sliders=0)
    for s in range(0, N, 200):
        chunk = cases[s:s+200]
        got = pg.evaluate('cs=>cs.map(u=>EW.compute(u))', chunk)
        for u, g, R in zip(chunk, got, REFS[s:s+200]):
            same = (g['N'] == R['N'] and g['last'] == R['last'] and g['winners'] == R['winners'] and
                    all(all(g['offers'][i].get(k) == R['offers'][i].get(k) for k in ('M','net','months','rent','empty','be','need')) for i in range(len(u['offers']))) and
                    all(sum(x['months']) == x['net'] for x in g['offers']))
            if not same:
                mism += 1
                if mism < 4: print('MISMATCH', json.dumps(u), g, R)
            stats['tie'] += len(R['winners']) > 1; stats['short'] += R['N'] < u['months']
            for x in R['offers'][1:]:
                stats['never' if x['be']=='never' else 'open' if x['be']=='open' else 'day'] += 1
                stats['neednone'] += x['need'] is None
            if len(u['offers']) > 1:
                w = rng.randint(0, 156); stats['sliders'] += 1
                if pg.evaluate('([u,w])=>EW.diffAt(u,1,w)', [u, w]) != ref.solve_one(u, 1, w): mism += 1
    check(f'random {N} cases match reference', mism == 0, mism)
    print('random coverage', stats)

    # ---- B. every number and status sentence on screen, 400 cases ----
    bad = 0; shown_cases = [u for u in cases if len(u['offers']) > 1][:370] + [u for u in cases if len(u['offers']) == 1][:30]
    for u in shown_cases:
        put(pg, [u]); R = REFS[cases.index(u)]; d = pg.evaluate(DOM)
        A = date.fromisoformat(u['ready']); E = ref.add_months(A, R['N'])
        per = f"{R['N']} month{'' if R['N']==1 else 's'}, {nice(A)} through {nice(E - timedelta(days=1))}" + (f". Shortened from {u['months']} months because the lease for " + ' and '.join(f'"{o["name"]}"' for o in u['offers'] if o['lease'] == R['N']) + f" is {R['N']} month{'' if R['N']==1 else 's'}, the shortest here." if R['N'] < u['months'] else '')
        ok = d['head'] == expected_headline(u, R) and d['period'] == per
        for i, (o, x) in enumerate(zip(u['offers'], R['offers'])):
            r = d['res'][i]
            ok &= r['sub'] == f"{money(o['rent'])} a month, moves in {nice(x['M'])}" and r['rent'] == money(x['rent']) and r['empty'] == money(x['empty']) and r['cost'] == money(o['cost']) and r['hold'] == money(u['holding']*R['N']) and r['net'] == money(x['net'])
            if i:
                g = gap(x['net'] - R['offers'][0]['net'])
                ok &= r['gap'] == g[0].upper() + g[1:] + '.' and r['be'] == expected_be(u, R, i) and r['need'] == expected_need(u, R, i)
        two = len(u['offers']) > 1; run = 0
        for k, row in enumerate(d['rows']):
            a = R['offers'][0]['months'][k]; exp = [nice(ref.add_months(A, k)), money(a)]
            if two:
                bb = R['offers'][1]['months'][k]; run += bb - a; exp += [money(bb), money(run)]
            ok &= row == exp
        foot = ['Total', money(R['offers'][0]['net'])] + ([money(R['offers'][1]['net']), money(R['offers'][1]['net']-R['offers'][0]['net'])] if two else [])
        ok &= d['foot'] == foot and len(d['rows']) == R['N']
        if two:
            w = d['wk']; mx = min(156, -(-(E - A).days // 7))
            ok &= w == min(mx, u['offers'][1]['weeks']) and d['week'] == f"Rented {w} week{'' if w==1 else 's'} after the ready date ({nice(A+timedelta(days=7*w))}), \"P1\" collects {gap(ref.solve_one(u,1,w))}."
        if not ok:
            bad += 1
            if bad < 3: print(json.dumps(u), d, R['offers'])
    check(f'screen text and numbers match reference in {len(shown_cases)} cases', bad == 0, bad)

    mono = pg.evaluate('''cs=>cs.every(u=>u.offers.length<2||[0,1,2,3,5,9,14,20,27].every(w=>EW.diffAt(u,1,w)>=EW.diffAt(u,1,w+1)))''', cases[:1500])
    check('a later move-in never collects more (weekly steps, 1500 cases)', mono)
    # worked example and public example
    ex = dict(id='u1', name='Ex', ready='2027-01-01', months=12, holding=0, emptyWeekly=0, offers=[
        dict(id='a', name='Now', rent=235000, movein='2027-01-01', lease=12, free=0, cost=0),
        dict(id='b', name='Wait', rent=250000, weeks=0, lease=12, free=0, cost=0)])
    g = pg.evaluate('u=>EW.compute(u)', ex)
    check('worked example: 28,200 and break-even day 22', g['offers'][0]['net'] == 2820000 and g['offers'][1]['be'] == 22, g['offers'][1]['be'])
    for tz in ['America/Vancouver', 'Pacific/Apia', 'Australia/Lord_Howe', 'America/Santiago']:
        c2 = context(tz=tz); q = page(c2)
        sample = cases[:300]
        check('same results in time zone ' + tz, q.evaluate('cs=>cs.map(u=>EW.compute(u))', sample) == pg.evaluate('cs=>cs.map(u=>EW.compute(u))', sample))
        c2.close()
    c.close()

    # ---- 1. sample data ----
    c = context(); pg = page(c, '2026-12-29T12:00:00')
    check('sample shown on first open', pg.locator('#sample').is_visible() and stored(pg) is None)
    check('sample ready = today', pg.input_value('#f-u-ready') == '2026-12-29' and pg.input_value('#f-s0-movein') == '2027-01-05')
    sh = pg.inner_text('#headline')
    pg.locator('#week').fill('3'); 
    pg.screenshot(path=str(SHOTS/'sample-390.png'), full_page=True)
    pg.reload(); pg.clock.set_system_time('2027-01-03T09:00:00'); pg.reload()
    check('untouched sample follows today', pg.input_value('#f-u-ready') == '2027-01-03' and pg.locator('#sample').is_visible(), pg.input_value('#f-u-ready'))
    click(pg, '#clearsample')
    check('clear sample removes banner and data', not pg.locator('#sample').is_visible() and pg.locator('#empty').is_visible() and stored(pg)['units'] == [])
    pg.reload(); check('cleared stays cleared', pg.locator('#empty').is_visible() and not pg.locator('#sample').is_visible())
    click(pg, '#undobtn') if pg.locator('#undo').is_visible() else None
    c.close()
    c = context(); pg = page(c)
    click(pg, '#addunit'); fill(pg, '#f-u-name', 'Mine')
    click(pg, '#clearsample'); d = stored(pg)
    check('clear sample keeps what user added', [u['name'] for u in d['units']] == ['Mine'] and not pg.locator('#sample').is_visible())
    c.close()
    c = context(); pg = page(c, '2026-12-29T12:00:00')
    fill(pg, '#f-s1-rent', '2600'); fill(pg, '#f-s1-rent', '2500')
    check('edit back to same value still counts as touched', not pg.locator('#sample').is_visible() and 'sample' not in stored(pg)['units'][0])
    pg.clock.set_system_time('2027-02-01T09:00:00'); pg.reload()
    check('touched sample keeps its dates', pg.input_value('#f-u-ready') == '2026-12-29')
    check('passed move-in is flagged', 'has already passed' in pg.inner_text('#result'))
    check('no clear button once it is theirs', not pg.locator('#clearsample').is_visible())
    c.close()

    # ---- 2. clock: midnight, year end, month end ----
    c = context(); pg = page(c, '2026-12-31T23:59:00-05:00')
    check('before midnight', pg.input_value('#f-u-ready') == '2026-12-31')
    pg.clock.run_for(100000)
    check('open page rolls over midnight and year', pg.input_value('#f-u-ready') == '2027-01-01', pg.input_value('#f-u-ready'))
    c.close()
    c = context(); pg = page(c, '2027-01-31T12:00:00')
    click(pg, '#addunit'); fill(pg, '#f-u-name', 'Month end')
    check('month end start: month rows clamp', pg.locator('#tbl tbody tr td:first-child').nth(1).inner_text() == 'Feb 28, 2027')
    y = '2027-01-30'; fill(pg, '#f-u-ready', y)
    check('back-dated ready date (yesterday) accepted', stored(pg)['units'][1]['ready'] == y and pg.locator('#periodtext').count() == 1)
    fill(pg, '#f-u-months', '1'); fill(pg, '#f-u-ready', '2027-05-01'); 
    check('ready after move-in refused with message', 'move-in date first' in pg.inner_text('#f-u-ready-e') and stored(pg)['units'][1]['ready'] == y)
    fill(pg, f"#f-{stored(pg)['units'][1]['offers'][0]['id']}-movein", '2027-05-02')
    check('fixing move-in applies the waiting ready date', stored(pg)['units'][1]['ready'] == '2027-05-01' and pg.inner_text('#f-u-ready-e') == '' and 'May 1, 2027' in pg.inner_text('#periodtext'))
    with pg.expect_download() as dl: click(pg, '#export')
    f = SHOTS/'backup.json'; dl.value.save_as(str(f)); before = stored(pg)
    pg.clock.set_system_time('2028-02-29T12:00:00'); pg.evaluate('localStorage.clear()'); pg.reload()
    pg.locator('#file').set_input_files(str(f)); pg.wait_for_timeout(200)
    after = stored(pg)
    check('cross-year import: user vacancy identical', after['units'][1] == before['units'][1])
    check('cross-year import: untouched sample moved to today', after['units'][0]['ready'] == '2028-02-29')

    # ---- 5. export / import ----
    pg.locator('#file').set_input_files(str(f)); pg.wait_for_timeout(100)
    cur = stored(pg)
    with pg.expect_download() as dl: click(pg, '#export')
    dl.value.save_as(str(SHOTS/'b2.json')); pg.locator('#file').set_input_files(str(SHOTS/'b2.json')); pg.wait_for_timeout(100)
    check('export then import is identical', stored(pg) == cur and json.loads((SHOTS/'b2.json').read_text()) == cur)
    txt = (SHOTS/'b2.json').read_text()
    bads = {'garbage': 'hello', 'truncated': txt[:len(txt)//2], 'other app': json.dumps({'app':'chairturn','version':1,'weddings':[]}), 'array': '[]', 'empty': ''}
    def mut(fn):
        d = json.loads(txt); fn(d); return json.dumps(d)
    bads.update({'bad date': mut(lambda d: d['units'][1].update(ready='2027-02-30')), 'year 1999': mut(lambda d: d['units'][1].update(ready='1999-01-01')),
        'string rent': mut(lambda d: d['units'][1]['offers'][0].update(rent='2000')), 'huge rent': mut(lambda d: d['units'][1]['offers'][0].update(rent=10**12)),
        'extra key': mut(lambda d: d['units'][1].update(x=1)), 'dup id': mut(lambda d: d['units'].append(d['units'][1])),
        'movein early': mut(lambda d: d['units'][1]['offers'][0].update(movein='2027-01-01')), 'five offers': mut(lambda d: d['units'][1].update(offers=d['units'][1]['offers']*3)),
        'bad id': mut(lambda d: d['units'][1].update(id='"><img>'))})
    snap = stored(pg)
    for name, content in bads.items():
        (SHOTS/'bad.json').write_text(content); pg.evaluate("document.getElementById('iomsg').textContent=''")
        pg.locator('#file').set_input_files(str(SHOTS/'bad.json')); pg.wait_for_timeout(80)
        check('rejects ' + name, stored(pg) == snap and 'Nothing was changed' in pg.inner_text('#iomsg'), pg.inner_text('#iomsg'))
    evil = '<img src=x onerror=alert(1)> & "q\''
    fill(pg, '#f-u-name', evil); oid = stored(pg)['units'][0]['offers'][1]['id']
    sel = stored(pg)['current']
    fill(pg, f"#f-{[u for u in stored(pg)['units'] if u['id']==sel][0]['offers'][1]['id']}-name", '<b>x</b>&amp;')
    check('special characters shown as typed', evil in pg.inner_text('#result') and '<b>x</b>&amp;' in pg.inner_text('#result') and pg.locator('#result img, #result b').count() == 0 and pg.input_value('#f-u-name') == evil)
    check('special characters in picker', pg.locator('#unitsel option:checked').inner_text() == evil)
    c.close()

    # ---- errors clear old answer ----
    c = context(); pg = page(c, '2026-12-29T12:00:00')
    good = stored(pg)
    for sel, val in [('#f-s0-rent',''), ('#f-s0-rent','0'), ('#f-s0-rent','-5'), ('#f-s0-rent','abc'), ('#f-s0-rent','1e9'), ('#f-s0-rent','100001'), ('#f-s0-rent','99999999999999'), ('#f-s0-rent','12.345'),
                     ('#f-u-name','  '), ('#f-u-months','0'), ('#f-u-months','37'), ('#f-u-months','1.5'), ('#f-s1-weeks',''), ('#f-s1-weeks','157'), ('#f-s1-lease','0'), ('#f-s0-free','27'),
                     ('#f-u-holding','-1'), ('#f-u-emptyWeekly','x'), ('#f-u-ready',''), ('#f-u-ready','1999-12-31'), ('#f-u-ready','2101-01-01'), ('#f-s0-movein','2026-12-01')]:
        pg.evaluate('localStorage.clear()'); pg.reload(); fill(pg, sel, val)
        ok = pg.inner_text(sel + '-e').endswith('Not saved.') and 'Fix the marked field' in pg.inner_text('#result') and pg.locator('.res').count() == 0 and pg.locator('#tbl').count() == 0 and pg.locator('#copy').is_disabled() and stored(pg) is None
        check(f'bad input {sel} {val!r} clears the answer', ok, pg.inner_text(sel + '-e'))
    pg.reload()
    for sel, val in [('#f-s0-rent','$2,350.50'), ('#f-s0-rent','100000'), ('#f-u-holding',''), ('#f-u-months','36'), ('#f-s1-weeks','156')]:
        fill(pg, sel, val); check(f'good input {sel} {val!r}', pg.inner_text(sel+'-e') == '' and pg.locator('.res').count() == 2)
    check('shortened period is stated', 'Shortened from 36 months' in pg.inner_text('#periodtext'))
    check('move-in after period is stated', 'after the comparison ends' in pg.inner_text('#result'))
    c.close()

    # ---- 3. double clicks, quick action, undo ----
    c = context(); pg = page(c)
    pg.locator('#addunit').dblclick()
    check('double click adds one vacancy', len(stored(pg)['units']) == 2)
    pg.wait_for_timeout(380); pg.locator('#addoffer').dblclick()
    check('double click adds one offer', len(stored(pg)['units'][1]['offers']) == 3)
    fill(pg, '#f-u-name', 'Quick'); check('typing right after opening is saved', stored(pg)['units'][1]['name'] == 'Quick')
    oid = stored(pg)['units'][1]['offers'][2]['id']
    click(pg, f'[data-del="{oid}"]'); check('offer removed', len(stored(pg)['units'][1]['offers']) == 2)
    fill(pg, '#f-u-name', 'Renamed after delete'); click(pg, '#undobtn')
    u = stored(pg)['units'][1]
    check('undo brings offer back and keeps later edit', len(u['offers']) == 3 and u['name'] == 'Renamed after delete')
    click(pg, f'[data-del="{oid}"]'); pg.wait_for_timeout(1300); click(pg, '#delunit'); 
    check('delete vacancy', len(stored(pg)['units']) == 1)
    click(pg, '#undobtn'); d = stored(pg)
    check('undo vacancy restores exactly it; removed offer not reattached elsewhere', len(d['units']) == 2 and len(d['units'][0]['offers']) == 2 and len(d['units'][1]['offers']) == 2)
    for _ in range(3): click(pg, '#addoffer') if pg.locator('#addoffer').is_enabled() else None
    check('four offers max', len(stored(pg)['units'][1]['offers']) == 4 and pg.locator('#addoffer').is_disabled())
    check('picker lists three waiting options', pg.locator('#picks option').count() == 3)
    pg.screenshot(path=str(SHOTS/'four-390.png'), full_page=True)
    pg.select_option('#picks', '3'); check('slider follows picker', 'Wait option 3' in pg.inner_text('#weektext') and pg.locator('#pickt').input_value() == '3')
    for _ in range(10): click(pg, '#addunit') if pg.locator('#addunit').is_enabled() else None
    check('ten vacancies max', len(stored(pg)['units']) == 10 and pg.locator('#addunit').is_disabled())
    f = SHOTS/'ten.json'; f.write_text(json.dumps(stored(pg))); 
    click(pg, '#delunit'); pg.locator('#file').set_input_files(str(f)); pg.wait_for_timeout(100)
    check('import restores ten', len(stored(pg)['units']) == 10)
    click(pg, '#undobtn'); check('undo import', len(stored(pg)['units']) == 9)
    pg.locator('#file').set_input_files(str(f)); pg.wait_for_timeout(100); fill(pg, '#f-u-name', 'new work')
    check('new work after import removes the import undo', not pg.locator('#undo').is_visible())
    c.close()

    # ---- 6. two tabs ----
    c = context(); a = page(c); a_ = page(c)
    click(a, '#addunit'); fill(a, '#f-u-name', 'From A')
    fill(a_, '#f-u-holding', '123') 
    names = [u['name'] for u in stored(a)['units']]
    check('old tab does not erase the new tab vacancy', 'From A' in names and stored(a)['units'][0]['holding'] == 12300, stored(a))
    # stale tab without storage events
    a_.evaluate("window.addEventListener('storage',e=>e.stopImmediatePropagation(),true)")
    c2 = context(); x = page(c2); y = c2.new_page(); y.add_init_script("window.addEventListener('storage',e=>e.stopImmediatePropagation(),true)"); y.goto(URL)
    fill(x, '#f-s1-rent', '2999'); fill(y, '#f-s0-rent', '2111')
    u = stored(x)['units'][0]
    check('stale tab changes only its own field', u['offers'][1]['rent'] == 299900 and u['offers'][0]['rent'] == 211100, u)
    click(x, '#delunit'); fill(y, '#f-s0-rent', '2222')
    check('editing a deleted vacancy does not revive it', stored(x)['units'] == [] and 'removed in another tab' in y.inner_text('#savewarn'))
    c.close(); c2.close()

    # ---- storage failures, copy, print, form ----
    c = context(); pg = c.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.add_init_script("Storage.prototype.setItem=function(){throw new Error('full')}"); pg.goto(URL)
    fill(pg, '#f-s0-rent', '2000'); fill(pg, '#f-u-name', 'kept')
    check('storage full: told, and edits kept on screen', 'NOT SAVED' in pg.inner_text('#savewarn') and pg.input_value('#f-s0-rent') == '2000' and pg.evaluate('EW.data().units[0].offers[0].rent') == 200000)
    c.close()
    c = context(); pg = c.new_page(); pg.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})"); pg.on('pageerror', lambda e: errors.append(str(e))); pg.goto(URL)
    fill(pg, '#f-s0-rent', '2000')
    check('storage blocked: told and still works', pg.locator('#savewarn').is_visible() and pg.locator('.res').count() == 2)
    c.close()
    c = context(); pg = page(c); pg.evaluate(f"localStorage.setItem('{KEY}','{{broken')"); pg.reload()
    check('unreadable saved data is set aside', pg.evaluate(f"localStorage.getItem('{KEY}.unreadable')") == '{broken' and 'could not be read' in pg.inner_text('#savewarn'))
    c.close()
    c = context(); c.grant_permissions(['clipboard-read','clipboard-write'], origin=URL.rstrip('/')); pg = page(c)
    click(pg, '#copy'); pg.wait_for_timeout(150); t = pg.evaluate('navigator.clipboard.readText()')
    check('copy summary', t.startswith('Emptyweek: Maple St') and pg.inner_text('#headline') in t and 'Arithmetic only' in t, t)
    check('no forbidden words', not any(w in pg.inner_text('body').lower() for w in ['best', 'guarantee']))
    pg.evaluate('window.print=()=>window.__p=1'); click(pg, '#print'); check('print button', pg.evaluate('window.__p') == 1)
    pg.emulate_media(media='print'); check('print hides editor, keeps answer and table', not pg.locator('#editor').is_visible() and pg.locator('#answer').is_visible() and pg.locator('#tbl').is_visible())
    pg.set_viewport_size({'width':816,'height':1056}); pg.pdf(path=str(SHOTS/'print.pdf'), format='Letter'); pg.emulate_media(media='screen')
    check('feedback form parts', pg.locator('form[data-signup][data-ok] input[name=email][required]').count() == 1 and pg.locator('input[name=consent][value="1"][required]').count() == 1 and pg.locator('input[name=website]').count() == 1 and pg.locator('textarea[name=note]').count() == 1)
    c.close()

    # ---- acceptance round 2 ----
    c = context(); pg = page(c)
    pg.locator('#f-s0-rent').fill('2400')
    check('typing is previewed but not saved', stored(pg) is None and '$2,400.00 a month' in pg.inner_text('#result'))
    pg.locator('#f-s0-rent').blur()
    d = stored(pg)['units'][0]
    everywhere = pg.inner_text('#result') + pg.inner_text('#unitsel') + pg.input_value('#f-u-name')
    click(pg, '#copy'); pg.wait_for_timeout(150)
    everywhere += pg.input_value('#summarytext')
    check('first change removes (sample) from the name everywhere', d['name'] == 'Maple St unit' and '(sample)' not in everywhere and not pg.locator('#sample').is_visible(), d['name'])
    for keys_ in ['Backspace']*4:
        pg.locator('#f-s0-rent').press('End'); pg.locator('#f-s0-rent').press(keys_)
    check('emptied rent stores no in-between value', stored(pg)['units'][0]['offers'][0]['rent'] == 240000 and 'Not saved' in pg.inner_text('#f-s0-rent-e'))
    pg.reload(); check('reload after emptying shows the old rent', pg.input_value('#f-s0-rent') == '2400')
    pg.locator('#f-s0-rent').fill(''); pg.locator('#f-s0-rent').press_sequentially('31'); pg.reload()
    check('a valid value on screen is kept when the page is left', pg.input_value('#f-s0-rent') == '31')
    fill(pg, '#f-s0-rent', '2400')
    pg.locator('#f-s0-rent').fill('31'); other = page(c); fill(other, '#f-s1-rent', '2777'); pg.wait_for_timeout(200)
    u = stored(pg)['units'][0]
    check('half-typed value in old tab never lands when the other tab saves', u['offers'][0]['rent'] == 240000 and u['offers'][1]['rent'] == 277700, u)
    # leaving the page without leaving the field keeps what was on screen; invalid text is still refused
    lc = context(390, 844); lp = page(lc)
    lp.locator('#f-s0-rent').click(); lp.locator('#f-s0-rent').press('Control+a'); lp.keyboard.type('3000')
    lp.reload(); check('typed value survives reload without blur', lp.input_value('#f-s0-rent') == '3000', lp.input_value('#f-s0-rent'))
    lp.locator('#f-s0-rent').click(); lp.locator('#f-s0-rent').press('Control+a'); lp.keyboard.type('abc')
    lp.reload(); check('invalid text on reload keeps the old value', lp.input_value('#f-s0-rent') == '3000', lp.input_value('#f-s0-rent'))
    for _ in range(2): lp.locator('#addoffer').click(); lp.wait_for_timeout(450)
    r = lp.locator('[data-del]').first; r.scroll_into_view_if_needed(); bx = r.bounding_box(); n0 = lp.locator('[data-del]').count()
    lp.mouse.click(bx['x']+20, bx['y']+20); lp.wait_for_timeout(700); lp.mouse.click(bx['x']+20, bx['y']+20); lp.wait_for_timeout(200)
    check('slow double tap removes only one option', lp.locator('[data-del]').count() == n0-1, (n0, lp.locator('[data-del]').count()))
    lc.close()
    other.close()
    fill(pg, '#f-s0-rent', '2350'); pg.locator('#f-s0-rent').fill('2360'); click(pg, '#addoffer')
    check('typing then pressing a button saves and the button works', stored(pg)['units'][0]['offers'][0]['rent'] == 236000 and len(stored(pg)['units'][0]['offers']) == 3)
    click(pg, '#addoffer'); gone = stored(pg)['units'][0]['offers'][2]['id']; click(pg, f'[data-del="{gone}"]'); click(pg, '#addoffer')
    ns = [o['name'] for o in stored(pg)['units'][0]['offers']]
    titles = pg.locator('.offer h2').all_inner_texts()
    check('default names never repeat', len(set(ns)) == len(ns), ns)
    check('card titles equal the names', titles[1:] == ns[1:], (titles, ns))
    pg.evaluate('localStorage.clear()'); pg.reload()
    click(pg, '#addoffer')  # hand, Wait for more, Wait option 2
    last = stored(pg)['units'][0]['offers'][-1]['id']; click(pg, f'[data-del="{last}"]'); click(pg, '#addoffer'); click(pg, '#undobtn')
    ns = [o['name'] for o in stored(pg)['units'][0]['offers']]
    check('remove, add, undo gives no repeated name', len(ns) == 4 and len(set(ns)) == 4, ns)
    c.close()
    c = context(); pg = page(c)
    mk = lambda i, rent, **k: dict(id=f'o{i}', name=f'P{i}', rent=rent, lease=12, free=0, cost=0, **k)
    base = dict(id='u1', name='T', ready='2027-01-01', months=12, holding=0, emptyWeekly=0)
    a, b_, cc = mk(0, 200000, movein='2027-01-01'), mk(1, 200000, weeks=0), mk(2, 100000, weeks=0)
    put(pg, [dict(base, offers=[a, b_, cc])])
    check('two-way tie says lead over the third', 'That is $12,000.00 more than "P2".' in pg.inner_text('#headline'), pg.inner_text('#headline'))
    put(pg, [dict(base, offers=[a, dict(b_, name='Same'), dict(cc, name='Same')])])
    txt = pg.inner_text('#result') + pg.inner_text('#picks') + pg.inner_text('#tbl thead') if False else pg.inner_text('#result') + ' '.join(pg.locator('#picks option').all_inner_texts())
    check('same names typed by user are numbered', '"Same (#2)"' in txt and 'Same (#3)' in txt, txt[:300])
    put(pg, [dict(base, offers=[a, dict(b_, weeks=60)])])
    check('start after period says so', 'would start after the comparison period ends' in pg.inner_text('.r-need') and '1,000,000' not in pg.inner_text('.r-need'), pg.inner_text('.r-need'))
    put(pg, [dict(base, offers=[a, dict(cc, id='o1', cost=500)])])
    check('never with a one-time cost says these terms', 'with these terms' in pg.inner_text('.r-be'))
    put(pg, [dict(base, offers=[a, dict(b_, lease=6)])])
    check('shortened period names the lease and headline says months', 'because the lease for "P1" is 6 months' in pg.inner_text('#periodtext') and pg.inner_text('#headline').startswith('Over 6 months, '))
    rules = pg.inner_text('#rules')
    check('how it counts lists the four rules', all(x in rules for x in ['from the move-in date', 'month of the move-in', 'divided by 7', 'start on the ready date']), rules)
    c.close()

    # ---- layout at 390 and 1440 with large values ----
    for w, h in [(390,844), (1440,900), (320,640)]:
        c = context(w, h); pg = page(c)
        big = dict(id='u1', name='W'*60, ready='2027-01-31', months=36, holding=10**7, emptyWeekly=10**7, offers=[
            dict(id='a', name='M'*40, rent=10**7, movein='2029-12-31', lease=36, free=26, cost=10**7),
            dict(id='b', name='N'*40, rent=10**7, weeks=156, lease=36, free=26, cost=10**7)])
        put(pg, [big])
        m = pg.evaluate('''()=>{const W=innerWidth,out=[];for(const e of document.querySelectorAll('body *:not(option)')){const r=e.getBoundingClientRect();if(r.width&&(r.right>W+1||r.left<-1)&&!e.closest('.hp')&&!e.classList.contains('hp'))out.push(e.tagName+e.id)}
          const small=[...document.querySelectorAll('button,select,input:not([type=checkbox]):not([type=file]):not(.hp),textarea,label.check')].filter(x=>{const r=x.getBoundingClientRect();return r.width&&r.height<43.5}).map(x=>x.id||x.tagName);
          const clip=[...document.querySelectorAll('td,th,dd,dt')].filter(x=>x.scrollWidth>x.clientWidth+1&&x.clientWidth>0).length;
          return{sw:document.documentElement.scrollWidth,out:out.slice(0,5),small,clip}}''')
        check(f'layout {w}px: no sideways scroll, nothing outside, 44px controls', m['sw'] <= w and not m['out'] and not m['small'] and not m['clip'], m)
        pg.screenshot(path=str(SHOTS/f'big-{w}.png'), full_page=True); c.close()
    b.close()
check('no page errors', not errors, errors[:3])
print(f'{len(passed)} passed, {len(failed)} failed')
sys.exit(1 if failed else 0)
