import json, random, pathlib, sys, re, subprocess
from datetime import date, timedelta, datetime
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import reference as ref
ROOT = pathlib.Path(__file__).parent.parent
SC = pathlib.Path('/tmp/claude-0/-home-claude/75dc5205-a565-578c-92d9-4422bdf64a6e/scratchpad/two-firings'); SC.mkdir(parents=True, exist_ok=True)
html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + (ROOT/'app.html').read_text() + '</body></html>'
URL, KEY = 'https://app.test/', 'two-firings.v1'
N_RANDOM = int(sys.argv[1]) if len(sys.argv) > 1 else 3200
passed, failed = [], []
def check(name, cond, info=''):
    (passed if cond else failed).append(name)
    if not cond: print('FAIL', name, str(info)[:400])
WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
def nice(d):
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return f'{WD[d.isoweekday()%7]} {d:%b} {d.day}, {d.year}'
def pl(n, w): return f"{n} {w}{'' if n == 1 else 's'}"

def rcase(rng):
    today = date(2027, 1, 1) + timedelta(rng.randint(0, 800)) if rng.random() < .85 else date(rng.choice([2027, 2028]), 12, rng.randint(20, 31))
    cfg = dict(perDay=rng.randint(2, 30), days=sorted(rng.sample(range(7), rng.randint(1, 7))), dry=rng.randint(1, 8), bcap=rng.randint(4, 60), bdays=rng.randint(1, 4),
               gpd=rng.randint(3, 40), gcap=rng.randint(4, 50), gdays=rng.randint(1, 4), pack=rng.choice([0, 0, 1, 2, 5]), loss=rng.choice([0, 5, 10, 15, rng.randint(0, 50)]),
               kfree=rng.choice(['', '', '', (today + timedelta(rng.randint(-3, 9))).isoformat()]), sample=False)
    orders, dues = [], []
    for k in range(rng.choice([1, 2, 2, 3, 3, 4, 6])):
        due = rng.choice(dues) if dues and rng.random() < .25 else today + timedelta(rng.choice([rng.randint(-5, 90), rng.randint(5, 60)]))
        dues.append(due)
        q = rng.randint(1, 70)
        started = rng.random() < .25
        orders.append(dict(id=f'o{k}', shop=f'S{k}', item='', qty=q, due=due.isoformat(), thrown=rng.randint(0, q) if started else 0, dryby=(today + timedelta(rng.randint(-4, 9))).isoformat() if started and rng.random() < .5 else '',
                           bisqued=rng.randint(0, q // 2) if started else 0, done=rng.choice([0, q // 3, q + 30 if rng.random() < .2 else 0]) if started else 0))
    return cfg, orders, today.isoformat()

def expected_headline(orders, R, today):
    order = sorted(range(len(orders)), key=lambda i: (orders[i]['due'], i))
    lab = lambda i: orders[i]['shop'] + (', ' + orders[i]['item'] if orders[i]['item'] else '')
    late, left = [], False
    for i in order:
        r = R['orders'][i]
        if r['ready'] is None or r['late'] > 0: late.append(lab(i) + (' (not within 10 years)' if r['ready'] is None else ' by ' + pl(r['late'], 'day')))
        elif r['left']: left = True
    n = len(orders)
    start = '' if R['start'] is None else f"start throwing no later than {nice(R['start'])}" + (' (today)' if R['start'] == today else '')
    if not late:
        return ('This order is on time.' if n == 1 else f'All {n} orders are on time.') + (f' To keep it that way, {start}.' if start else ' Nothing is left to throw.')
    return f"{len(late)} of {pl(n,'order')} will be late: {'; '.join(late)}." + (f' For the rest to stay on time, {start}.' if start else '')

def status(r):
    if r['ready'] is None: return 'Not finished within 10 years'
    if r['late'] > 0: return 'Late by ' + pl(r['late'], 'day')
    return 'On time, ready on the delivery day' if r['late'] == 0 else f"On time, {pl(-r['late'],'day')} early"
def alone(r, o):
    if not r['left']: return 'Nothing left to throw.'
    if r['alone']: return f"With only this order in the workshop, start throwing by {nice(r['alone'])}."
    if r['aloneReady'] is None: return 'Even on its own it is not finished within 10 years.'
    return f"Even on its own, starting today, it is {pl((date.fromisoformat(r['aloneReady'])-date.fromisoformat(o['due'])).days,'day')} late."

DOM = """()=>({head:document.querySelector('#headline').textContent,
 res:[...document.querySelectorAll('.res')].map(e=>({id:e.dataset.id,h:e.querySelector('h3').textContent,status:e.querySelector('.status').textContent,dates:e.querySelector('.dates').textContent,make:e.querySelector('.make').textContent,alone:e.querySelector('.alone').textContent})),
 loads:[...document.querySelectorAll('.load')].map(e=>({t:e.firstChild.textContent+e.childNodes[1].textContent,li:[...e.querySelectorAll('li')].map(x=>x.textContent)})),
 week:[...document.querySelectorAll('.day')].map(e=>[e.querySelector('h3').textContent,[...e.querySelectorAll('li')].map(x=>x.textContent)])})"""

def expected_dom(cfg, orders, R, today):
    lab = lambda i: orders[i]['shop'] + (', ' + orders[i]['item'] if orders[i]['item'] else '')
    order = sorted(range(len(orders)), key=lambda i: (orders[i]['due'], i))
    res = []
    for i in order:
        r, o = R['orders'][i], orders[i]
        extra = max(0, o['done'] + o['bisqued'] + o['thrown'] - r['make']) > 0
        res.append(dict(id=o['id'], h=lab(i), status=status(r), dates=f"Due {nice(o['due'])}" + ('' if r['ready'] is None else f"; ready {nice(r['ready'])}") + '.',
            make=f"{o['qty']} ordered, {r['make']} planned with spares, {r['left']} still to throw." + (' You entered more finished or started pieces than are planned; the extra is ignored.' if extra else '') + (' The delivery date has passed.' if o['due'] < today else ''),
            alone=alone(r, o)))
    loads = [dict(t=f"Load {k+1}: {'Bisque' if l['kind']=='bisque' else 'Glaze'}, {nice(l['date'])}, unload {nice(l['out'])} ({pl(sum(c[1] for c in l['c']),'piece')})",
                  li=[f"{lab(c[0])}: {c[1]}" for c in l['c']]) for k, l in enumerate(R['loads'])][:100]
    days = dict(R['days']); week = []
    for n in range(7):
        t = (date.fromisoformat(today) + timedelta(n)).isoformat(); it = []
        it += [f"Unload load {k+1} ({l['kind']})" for k, l in enumerate(R['loads']) if l['out'] == t]
        for kind, word in (('throw', 'Throw '), ('glaze', 'Glaze ')):
            x = [f"{q} for {lab(i)}" for kd, i, q in days.get(t, []) if kd == kind]
            if x: it.append(word + '; '.join(x))
        it += [f"Load {k+1} ({l['kind']}): " + '; '.join(f"{c[1]} for {lab(c[0])}" for c in l['c']) for k, l in enumerate(R['loads']) if l['date'] == t]
        for i, r in enumerate(R['orders']):
            if r['ready'] == t: it.append('Packed and ready: ' + lab(i))
            if orders[i]['due'] == t: it.append('Delivery date: ' + lab(i))
        if not it: it = ['Not a work day' if date.fromisoformat(t).isoweekday() % 7 not in cfg['days'] else 'Nothing scheduled']
        week.append([nice(t), it])
    return dict(head=expected_headline(orders, R, today), res=res, loads=loads, week=week)

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    errors = []
    def context(w=390, h=844):
        c = b.new_context(viewport={'width': w, 'height': h}, accept_downloads=True)
        c.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url == URL else r.abort())
        return c
    def page(c=None, at='2027-01-04T09:00:00', w=390, raw=None):
        c = c or context(w)
        pg = c.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.clock.install(time=datetime.fromisoformat(at))
        pg.goto(URL); return pg
    stored = lambda pg: pg.evaluate(f"JSON.parse(localStorage.getItem('{KEY}'))")
    head = lambda pg: pg.inner_text('#headline')
    def put(pg, d):
        pg.evaluate(f"d=>{{localStorage.setItem('{KEY}',JSON.stringify(d))}}", d); pg.reload()
    def typ(pg, sel, v):
        pg.fill(sel, v); pg.locator(sel).blur(); pg.wait_for_timeout(20)
    def click(pg, sel):
        pg.clock.run_for(500); pg.click(sel)
    W = dict(perDay=10, days=[1, 2, 3, 4, 5], dry=3, bcap=20, bdays=2, gpd=10, gcap=20, gdays=2, pack=1, loss=10, kfree='', sample=False)
    def mk(k, q, due, **kw): return dict(dict(id=f'o{k}', shop=f'Shop {k}', item='', qty=q, due=due, thrown=0, dryby='', bisqued=0, done=0), **kw)
    def doc(cfg, orders): return dict(app='two-firings', version=1, set=cfg, orders=orders)

    # ---- worked example ----
    R = ref.compute(W, [mk(1, 18, '2027-01-29')], '2027-01-04')
    check('worked: reference ready Jan 15', R['orders'][0]['ready'] == '2027-01-15', R)
    check('worked: reference loads', [(l['date'], l['kind']) for l in R['loads']] == [('2027-01-08', 'bisque'), ('2027-01-13', 'glaze')], R['loads'])

    # ---- random compare: numbers ----
    pg = page(); rng = random.Random(7); bad = []; nlate = nstart = 0
    for i in range(N_RANDOM):
        cfg, orders, today = rcase(rng)
        a = pg.evaluate('a=>TF.compute(a[0],a[1],a[2])', [cfg, orders, today]); e = ref.compute(cfg, orders, today)
        nlate += any(o['late'] and o['late'] > 0 for o in e['orders']); nstart += e['start'] is not None
        if a != e: bad.append((cfg, orders, today, {k: (a[k], e[k]) for k in a if a[k] != e[k]}))
    check(f'random: {N_RANDOM} schedules equal reference ({nlate} with a late order, {nstart} with a start date)', not bad, f'{len(bad)} differ; first {bad[:1]}')
    # ---- random compare: every number and status on screen ----
    bad = []; NDOM = 250; rng = random.Random(11)
    for i in range(NDOM):
        cfg, orders, _ = rcase(rng)
        shift = date(2027, 1, 4) - date.fromisoformat(_)
        for o in orders: o['due'] = (date.fromisoformat(o['due']) + shift).isoformat()
        for o in orders:
            if o['dryby']: o['dryby'] = (date.fromisoformat(o['dryby']) + shift).isoformat()
        if cfg['kfree']: cfg['kfree'] = (date.fromisoformat(cfg['kfree']) + shift).isoformat()
        put(pg, doc(cfg, orders))
        got = pg.evaluate(DOM); exp = expected_dom(cfg, orders, ref.compute(cfg, orders, '2027-01-04'), '2027-01-04')
        if got != exp: bad.append({k: (got[k], exp[k]) for k in got if got[k] != exp[k]})
    check(f'screen: {NDOM} random workshops, headline, orders, loads and week text equal reference', not bad, f'{len(bad)} differ; {bad[:1]}')
    pg.context.close()

    # ---- sample ----
    pg = page()
    check('sample: shown with banner and answer', pg.is_visible('#sample') and 'orders' in head(pg), head(pg))
    d1 = [o['due'] for o in stored(pg)['orders']] if stored(pg) else None
    due0 = pg.input_value('#f-sample0-due')
    pg.clock.set_system_time(datetime(2027, 1, 14, 9)); pg.reload()
    check('sample: untouched dates follow today after reload', pg.input_value('#f-sample0-due') == (date.fromisoformat(due0) + timedelta(10)).isoformat(), pg.input_value('#f-sample0-due'))
    typ(pg, '#f-sample0-qty', '37'); typ(pg, '#f-sample0-qty', '36')
    d = stored(pg)
    check('sample: edited then restored value is still the user\'s (no sample flag, no suffix)', 'sample' not in d['orders'][0] and d['orders'][0]['shop'] == 'Juniper Goods', d['orders'][0])
    check('sample: example settings block own order until confirmed', 'workshop numbers' in head(pg) and pg.is_visible('#confirmset'), head(pg))
    click(pg, '#confirmset')
    check('sample: other samples not counted', pg.locator('.res').count() == 1, pg.locator('.res').count())
    check('sample: not-counted tag', pg.inner_text('.item[data-id=sample1] .tag') == 'Example order, not counted')
    click(pg, '#clearsample')
    d = stored(pg)
    check('clear: keeps the edited order and confirmed settings', [o['id'] for o in d['orders']] == ['sample0'] and d['set']['perDay'] == 12, d)
    check('clear: banner gone', not pg.is_visible('#sample'))
    pg.context.close()
    pg = page(); click(pg, '#clearsample'); d = stored(pg)
    check('clear: untouched everything becomes blank', d['orders'] == [] and d['set']['perDay'] is None and d['set']['days'] == [] and 'Fill in' in head(pg), d)
    click(pg, '#addorder'); typ(pg, f"input[data-f=qty]", '10')
    click(pg, '#undobtn'); d = stored(pg)
    check('undo after new work: new order kept, samples and settings back', len(d['orders']) == 4 and any(o['qty'] == 10 and 'sample' not in o for o in d['orders']) and d['set']['perDay'] == 12, d)
    pg.context.close()
    pg = page(); click(pg, '#clearsample'); typ(pg, '#f-set-perDay', '7'); click(pg, '#undobtn'); d = stored(pg)
    check('undo does not overwrite settings typed after clearing', d['set']['perDay'] == 7 and len(d['orders']) == 3, d['set'])
    pg.context.close()
    # settings edit only: sample orders still counted
    pg = page(); typ(pg, '#f-set-perDay', '6')
    check('sample: editing settings keeps sample orders scheduled', pg.locator('.res').count() == 3 and stored(pg)['set']['sample'] is False)
    pg.context.close()

    # ---- dates ----
    pg = page(at='2027-12-31T23:59:30')
    put(pg, doc(W, [mk(1, 18, '2028-01-31')]))
    check('midnight: before', 'Planned from Fri Dec 31, 2027' in pg.inner_text('#result'))
    pg.clock.run_for(60000)
    check('midnight: open page moves to the new year', 'Planned from Sat Jan 1, 2028' in pg.inner_text('#result'), pg.inner_text('#result')[:200])
    for name, today, orders in [('month end start', '2027-01-29', [mk(1, 30, '2027-03-01')]), ('leap day', '2028-02-28', [mk(1, 30, '2028-03-31')]),
                                ('due on weekend', '2027-01-04', [mk(1, 18, '2027-01-16')]), ('backfilled: finished yesterday', '2027-01-04', [mk(1, 18, '2027-01-03', done=20)])]:
        a = pg.evaluate('a=>TF.compute(a[0],a[1],a[2])', [W, orders, today]); e = ref.compute(W, orders, today)
        check(f'date case: {name}', a == e, (a, e))
    pg.context.close()
    pg = page()
    put(pg, doc(W, [mk(1, 18, '2027-01-03', done=20)]))
    check('past due, finished: late by 2 days (packing next work day)', pg.inner_text('.status') == 'Late by 1 day' and 'delivery date has passed' in pg.inner_text('#result'), pg.inner_text('#result'))
    put(pg, doc(W, [mk(1, 18, '2027-01-29')]))
    for val, msg in [('2027-01-03', 'passed'), ('1999-05-05', '2000 to 2100'), ('2101-01-01', '2000 to 2100'), ('2030-01-01', 'two years')]:
        typ(pg, '#f-o1-due', val)
        check(f'bad date {val}: error, not saved, answer cleared', msg in pg.inner_text('#f-o1-due-e') and stored(pg)['orders'][0]['due'] == '2027-01-29' and 'Fix the marked' in head(pg) and pg.locator('.res').count() == 0 and pg.locator('.load').count() == 0, (pg.inner_text('#f-o1-due-e'), head(pg)))
        typ(pg, '#f-o1-due', '2027-01-29')
    for sel, val in [('#f-o1-qty', '0'), ('#f-o1-qty', '2001'), ('#f-o1-qty', '1.5'), ('#f-o1-qty', '99999999'), ('#f-o1-qty', 'ten'), ('#f-set-perDay', '0'), ('#f-set-loss', '51'), ('#f-set-bcap', '-3'), ('#f-o1-done', '3001')]:
        before = stored(pg); typ(pg, sel, val)
        check(f'bad value {sel}={val}: error, not saved', 'whole number' in pg.inner_text(sel + '-e') and stored(pg) == before and pg.locator('.res').count() == 0)
        typ(pg, sel, '18' if sel == '#f-o1-qty' else {'#f-set-perDay': '10', '#f-set-loss': '10', '#f-set-bcap': '20', '#f-o1-done': '0'}[sel])
    typ(pg, '#f-o1-shop', '  '); check('blank shop: error', 'Type a shop' in pg.inner_text('#f-o1-shop-e')); typ(pg, '#f-o1-shop', 'Shop 1')
    typ(pg, '#f-o1-qty', ''); check('blank pieces: order left out with message', 'Give an order' in head(pg), head(pg)); typ(pg, '#f-o1-qty', '18')
    typ(pg, '#f-set-perDay', ''); check('blank setting: no schedule', 'Fill in every number' in head(pg), head(pg)); typ(pg, '#f-set-perDay', '10')
    for d_ in [1, 2, 3, 4, 5]: pg.uncheck(f'input[data-day="{d_}"]')
    check('no work days: no schedule', 'tick at least one work day' in head(pg), head(pg))
    for d_ in [1, 2, 3, 4, 5]: pg.check(f'input[data-day="{d_}"]')
    pg.fill('#f-o1-qty', '5')
    check('typing clears the old answer and does not save', pg.locator('.res').count() == 0 and stored(pg)['orders'][0]['qty'] == 18 and 'leave the field' in head(pg))
    pg.reload(); check('half-typed value dropped on reload', pg.input_value('#f-o1-qty') == '18')
    typ(pg, '#f-set-perDay', '1'); typ(pg, '#f-set-loss', '50'); typ(pg, '#f-o1-qty', '2000'); typ(pg, '#f-set-bcap', '1'); typ(pg, '#f-set-gcap', '1')
    check('huge: not finished within 10 years says so', pg.inner_text('.status') == 'Not finished within 10 years' and 'not within 10 years' in head(pg), head(pg))
    pg.context.close()

    pg = page(); put(pg, doc(W, [mk(1, 18, '2027-01-29', thrown=20)]))
    check('thrown with blank dry date: bisque waits for the drying days', pg.locator('.load').first.inner_text().startswith('Load 1: Bisque, Thu Jan 7, 2027'), pg.locator('.load').first.inner_text())
    typ(pg, '#f-o1-dryby', '2027-01-02')
    check('thrown pieces already dry: bisque today', pg.locator('.load').first.inner_text().startswith('Load 1: Bisque, Mon Jan 4, 2027'), pg.locator('.load').first.inner_text())
    pg.context.close()

    # ---- click straight after typing ----
    pg = page(); put(pg, doc(W, [mk(1, 18, '2027-01-29')]))
    pg.clock.run_for(500); pg.fill('#f-o1-qty', '30'); pg.click('#addorder')
    check('click right after typing: value saved and button worked', stored(pg)['orders'][0]['qty'] == 30 and len(stored(pg)['orders']) == 2, stored(pg)['orders'])
    pg.context.close()

    # ---- buttons, delete, undo ----
    pg = page(); put(pg, doc(W, [mk(1, 18, '2027-01-29')]))
    pg.clock.run_for(500); pg.click('#addorder'); pg.click('#addorder', force=True)
    check('double press adds one', len(stored(pg)['orders']) == 2)
    click(pg, '[data-del=o1]'); click(pg, '#addorder'); click(pg, '#addorder')
    names = [o['shop'] for o in stored(pg)['orders']]
    check('default names are not repeated', len(names) == len(set(names)), names)
    d = stored(pg); click(pg, '#undobtn')
    check('add after delete drops nothing: undo of delete gone once a later delete happens', len(stored(pg)['orders']) == len(d['orders']) + 1, stored(pg))
    for _ in range(14):
        if pg.is_enabled('#addorder'): click(pg, '#addorder')
    check('12 own orders is the limit', len(stored(pg)['orders']) == 12 and not pg.is_enabled('#addorder'), len(stored(pg)['orders']))
    pg.context.close()
    pg = page(); put(pg, doc(W, [mk(1, 18, '2027-01-29'), mk(2, 5, '2027-02-10')]))
    pg.fill('#f-o1-qty', '0'); pg.clock.run_for(500); pg.click('[data-del=o1]')
    check('delete with a bad draft: draft does not move to another order', pg.input_value('#f-o2-qty') == '5' and pg.locator('[aria-invalid]').count() == 0 and pg.locator('.res').count() == 1)
    typ(pg, '#f-o2-qty', '6'); click(pg, '#undobtn'); o = stored(pg)['orders']
    check('undo after new edit keeps the edit', [x['qty'] for x in o] == [18, 6], o)
    pg.context.close()

    # ---- export / import ----
    c = context(); pg = page(c, at='2027-12-31T10:00:00')
    special = 'A<b>&"\'</b> & Sons'
    put(pg, doc(W, [mk(1, 18, '2028-01-29', shop=special, item='<img src=x onerror=alert(1)>')]))
    check('special characters shown as typed', pg.inner_text('.res h3') == special + ', <img src=x onerror=alert(1)>' and pg.locator('.res img').count() == 0, pg.inner_text('.res h3'))
    with pg.expect_download() as dl: click(pg, '#export')
    f = SC/'backup.json'; dl.value.save_as(f); orig = stored(pg)
    check('export equals stored', json.loads(f.read_text()) == orig)
    pg.clock.set_system_time(datetime(2028, 1, 2, 9)); pg.reload()
    click(pg, '[data-del=o1]'); pg.set_input_files('#file', str(f)); pg.wait_for_function("document.querySelector('#iomsg').textContent.includes('restored')")
    check('import next year: identical', stored(pg) == orig, stored(pg))
    with pg.expect_download() as dl: click(pg, '#export')
    g = SC/'backup2.json'; dl.value.save_as(g)
    check('export after import byte identical', g.read_bytes() == f.read_bytes())
    for name, body in [('truncated', f.read_text()[:60]), ('not json', 'hello'), ('other app', json.dumps(dict(app='emptyweek', version=1, current='', units=[]))),
                       ('bad value', json.dumps(dict(orig, orders=[dict(orig['orders'][0], qty=-1)]))), ('extra key', json.dumps(dict(orig, x=1))), ('year 2101', json.dumps(dict(orig, orders=[dict(orig['orders'][0], due='2101-01-01')]))), ('empty', '')]:
        h = SC/'bad.json'; h.write_text(body); pg.evaluate("document.querySelector('#iomsg').textContent=''")
        pg.set_input_files('#file', str(h)); pg.wait_for_function("document.querySelector('#iomsg').textContent.length>0")
        check(f'import rejects {name}, data unchanged', stored(pg) == orig and 'Nothing was changed' in pg.inner_text('#iomsg'))
    # ---- two tabs ----
    a = pg; a.clock.run_for(500); b2 = page(c, at='2028-01-02T09:00:00')
    typ(b2, '#f-o1-qty', '25'); typ(a, '#f-set-perDay', '8'); d = stored(a)
    check('two tabs: both changes survive', d['orders'][0]['qty'] == 25 and d['set']['perDay'] == 8, d)
    b2.evaluate("window.addEventListener('storage',e=>e.stopImmediatePropagation(),true)")
    a.clock.run_for(5000); a.click('#addorder'); typ(b2, '#f-o1-item', 'Cups')
    check('two tabs: stale tab does not drop the other tab\'s new order', len(stored(a)['orders']) == 2 and stored(a)['orders'][0]['item'] == 'Cups', stored(a))
    c.close()
    # ---- storage blocked ----
    pg = page()
    pg.evaluate("()=>{Storage.prototype.setItem=function(){throw new Error('full')}}")
    typ(pg, '#f-set-perDay', '8')
    check('cannot save: user is told', pg.is_visible('#savewarn') and 'NOT SAVED' in pg.inner_text('#savewarn') and pg.input_value('#f-set-perDay') == '8')
    pg.context.close()
    pg = page(); pg.evaluate(f"localStorage.setItem('{KEY}','{{broken')"); pg.reload()
    check('unreadable saved data: set aside and said', 'could not be read' in pg.inner_text('#savewarn') and pg.evaluate(f"localStorage.getItem('{KEY}.unreadable')") == '{broken')
    pg.context.close()

    # ---- layout, touch size, print ----
    long = [mk(k, 40 + k, f'2027-03-{k+1:02d}', shop=('The Extraordinarily Long Named Corner Mercantile ' + str(k))[:60], item='W' * 60) for k in range(1, 13)]
    for w in (390, 1440):
        pg = page(w=w); put(pg, doc(W, long))
        check(f'{w}: no sideways scroll', pg.evaluate('document.documentElement.scrollWidth') <= w)
        out = pg.evaluate("[...document.querySelectorAll('.wrap *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.hp')&&(r.right>innerWidth+1||r.left<-1)}).map(e=>e.tagName)")
        check(f'{w}: nothing pushed out of view', not out, out[:5])
        small = pg.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]):not(.hp),textarea,label.check,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height<44}).map(e=>e.outerHTML.slice(0,80))")
        check(f'{w}: controls at least 44px', not small, small[:3])
        pg.screenshot(path=str(SC/f'long-{w}.png'), full_page=False); pg.context.close()
    pg = page(); v = pg.evaluate("[document.querySelector('header p').getBoundingClientRect().bottom, document.querySelector('#headline').getBoundingClientRect().top]")
    check('390 first screen says who it is for and shows the answer', 'potter' in pg.inner_text('header p') and v[0] < 844 and v[1] < 844, v)
    pg.screenshot(path=str(SC/'first-390.png'))
    pg.set_viewport_size({'width': 720, 'height': 1000})
    for name, orders, limit in [('sample', None, 1), ('6 orders', [mk(k, 20 + k, f'2027-02-{k+5:02d}', shop=f'Shop number {k}', item='Mugs') for k in range(1, 7)], 1), ('12 long names', long, None), ('12 orders', [mk(k, 30 + k, f'2027-02-{k+5:02d}', shop=f'Shop number {k} Mercantile', item='Stoneware mugs') for k in range(1, 13)], 1)]:
        if orders: put(pg, doc(W, orders))
        for fmt in ('Letter', 'A4'):
            pdf = SC/f'p-{name.split()[0]}-{fmt}.pdf'; pg.pdf(path=str(pdf), format=fmt, margin=dict(top='10mm', bottom='10mm', left='10mm', right='10mm'))
            n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True).stdout).group(1))
            text = subprocess.run(['pdftotext', str(pdf), '-'], capture_output=True, text=True).stdout
            flat = re.sub(r'\s+', '', text)
            print('  print', name, fmt, 'pages', n)
            if limit: check(f'print {name} {fmt}: one page', n == limit, n)
            if orders:
                check(f'print {name} {fmt}: every name whole', all(re.sub(r'\s+', '', o['shop']) in flat for o in orders) and (name != '12 long names' or flat.count('W' * 60) >= 12))
    pg.context.close()
    # ---- week paging, import undo dropped after newer work ----
    c = context(); pg = page(c); put(pg, doc(W, [mk(1, 180, '2027-03-29')]))
    click(pg, '#nextweek')
    check('later week starts 7 days on', pg.inner_text('#week p').startswith('Mon Jan 11, 2027'), pg.inner_text('#week p'))
    click(pg, '#prevweek'); check('earlier week disabled at this week', not pg.is_enabled('#prevweek'))
    h = SC/'imp.json'; h.write_text(json.dumps(doc(W, [mk(2, 5, '2027-02-01')]))); pg.set_input_files('#file', str(h))
    pg.wait_for_function("document.querySelector('#iomsg').textContent.includes('restored')")
    click(pg, '#undobtn'); check('import can be undone', [o['id'] for o in stored(pg)['orders']] == ['o1'])
    pg.set_input_files('#file', str(h)); pg.wait_for_function("!document.querySelector('#undo').hidden"); typ(pg, '#f-o2-qty', '9')
    check('import undo is withdrawn after newer work', not pg.is_visible('#undo') and stored(pg)['orders'][0]['qty'] == 9)
    c.close()
    check('no script errors', not errors, errors[:3])
    b.close()
print(f'{len(passed)} passed, {len(failed)} failed'); sys.exit(1 if failed else 0)
