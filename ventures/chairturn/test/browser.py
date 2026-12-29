"""Browser regression for app.html. python3 browser.py  (Playwright for Python, chromium)"""
import json, pathlib, re, sys, tempfile, datetime as dt
from playwright.sync_api import sync_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'app.html').as_uri()
KEY = 'chairturn.v1'
passed, failed = [], []

def ok(name, cond, extra=''):
    (passed if cond else failed).append(name)
    if not cond: print('FAIL', name, str(extra)[:400])

def fmt(t): return f"{(t // 60) % 12 or 12}:{t % 60:02d} {'AM' if t < 720 else 'PM'}"
def rng(a, b): return (fmt(a)[:-3] if (a < 720) == (b < 720) else fmt(a)) + '\u2013' + fmt(b)

def page(b, when=dt.datetime(2026, 12, 29, 12, 0), w=1440, h=900, init=None):
    ctx = b.new_context(viewport={'width': w, 'height': h}, accept_downloads=True)
    pg = ctx.new_page()
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.clock.install(time=when)
    if init: pg.add_init_script(init)
    pg.goto(APP)
    return pg

def step(pg, ms=800): pg.clock.run_for(ms)
def tap(pg, sel): step(pg); pg.click(sel)
def setf(pg, f, v):
    pg.fill(f'[id="f-{f}"]', v); step(pg, 500)
def sel(pg, f, v):
    pg.select_option(f'[id="f-{f}"]', v); step(pg, 500)
def stored(pg): 
    raw = pg.evaluate(f'localStorage.getItem("{KEY}")')
    return json.loads(raw) if raw else None
def text(pg, s): return pg.inner_text(s)

def wedding(**k):
    P = lambda i, n, r, h, m: dict(id=f'p{i}', name=n, role=r, hair=h, makeup=m, doneBy=None, hairWith='', makeupWith='', hairAt=None, makeupAt=None)
    d = dict(id='w1', name='Test', date='2027-01-09', readyBy=600, buffer=15, gap=5, rule='last', brk=None, late=None,
             artists=[dict(id='a1', name='Ana', skill='B', arrive=360)], people=[P(1, 'Bri', 'bride', 60, 45), P(2, 'Mai', 'bridesmaid', 30, 30)])
    d.update(k); return d, P

def with_data(b, weddings, **k):
    payload = json.dumps(dict(app='chairturn', v=1, sampleGone=True, currentId=weddings[0]['id'], weddings=weddings))
    return page(b, init=f'if(!sessionStorage.getItem("seeded")){{localStorage.setItem("{KEY}",{json.dumps(payload)});sessionStorage.setItem("seeded","1")}}', **k)

def short(t): return t[:15] + '\u2026' if len(t) > 16 else t

def screen_matches(pg, label):
    """every number on screen against the engine run on the same data"""
    data = pg.evaluate("""()=>{const s=JSON.parse(localStorage.getItem('chairturn.v1'));return s.weddings.find(w=>w.id===s.currentId)||s.weddings[0]}""")
    r = pg.evaluate('w=>CT.schedule(w)', data)
    jobs = r['jobs']
    if data['late']: jobs = pg.evaluate('([w,j,m])=>CT.late(w,j,m).jobs', [data, jobs, data['late']['marks']])
    first, done = min(x['start'] for x in jobs), max(x['end'] for x in jobs)
    ok(label + ' headline', text(pg, '#first') == 'First face in the chair at ' + fmt(first), text(pg, '#first'))
    chair = sum(p['hair'] + p['makeup'] for p in data['people'])
    spare = data['readyBy'] - done
    s = text(pg, '#summary')
    ok(label + ' summary', s == f"Last chair done {fmt(done)}. Ready-by {fmt(data['readyBy'])} (buffer {data['buffer']} min). " + (f'{spare} min to spare. ' if spare >= 0 else f'{-spare} min past ready-by. ') + f"{len(data['people'])} faces, {chair} min of chair time.", s)
    P = {p['id']: p for p in data['people']}; A = {a['id']: a for a in data['artists']}
    lanes = pg.locator('.lanes .job').all()
    ok(label + ' chair count', len(lanes) == len(jobs), (len(lanes), len(jobs)))
    for x in jobs:
        t = pg.inner_text(f'.lanes .job[data-job="{x["p"]}:{x["s"]}"]')
        ok(label + ' chair card', rng(x['start'], x['end']) in t and P[x['p']]['name'] in t and ('Hair' if x['s'] == 'H' else 'Makeup') in t, t)
    heads = text(pg, '.lanes')
    for a in data['artists']:
        m = [x for x in jobs if x['a'] == a['id']]
        if m: ok(label + ' artist head', f"first chair {fmt(min(x['start'] for x in m))}, last done {fmt(max(x['end'] for x in m))}, {sum(x['end']-x['start'] for x in m)} min" in heads, heads[:300])
    sheet = pg.evaluate("document.getElementById('sheet').textContent")
    ok(label + ' sheet headline', 'First face in the chair at ' + fmt(first) in sheet)
    trs = pg.evaluate("[...document.querySelectorAll('#sheet tbody tr')].map(t=>[...t.cells].map(c=>c.textContent))")
    got = sorted((t[0], t[1].replace(' (bride)', ''), t[2], t[3]) for t in trs if not t[1].startswith('Break'))
    last = {}
    for x in jobs: last[x['p']] = max(last.get(x['p'], 0), x['end'])
    want = sorted((rng(x['start'], x['end']), P[x['p']]['name'], ('Hair' if x['s'] == 'H' else 'Makeup') + ', ' + short(A[x['a']]['name']), fmt(x['end'])[:-3] if last[x['p']] == x['end'] else '') for x in jobs)
    ok(label + ' sheet rows', got == want, (got[:3], want[:3]))
    tap(pg, '#copyBtn'); copy = pg.input_value('#copyArea'); pg.keyboard.press('Escape')
    ok(label + ' esc closes dialog', not pg.evaluate("document.getElementById('dlg').open"))
    for x in jobs:
        ok(label + ' chat text line', f"{rng(x['start'], x['end'])}  {P[x['p']]['name']}" in copy, copy)
    ok(label + ' chat text start', 'First face in the chair at ' + fmt(first) in copy)
    tap(pg, '#vP')
    cards = text(pg, '.people')
    for p in data['people']: ok(label + ' person done', f"Done at {fmt(last[p['id']])}" in cards and p['name'] in cards)
    tap(pg, '#vA')
    return data, jobs

with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--no-sandbox'])

    # first open
    pg = page(b)
    ok('one h1', pg.locator('h1').count() == 1)
    ok('sample banner', pg.is_visible('#sampleBanner') and '(sample)' in text(pg, '#pick'))
    ok('boot writes nothing', pg.evaluate('localStorage.length') == 0)
    ok('sample date follows today', pg.input_value('[id="f-w.date"]') == '2027-01-12' and 'in 14 days' in text(pg, '#result'))
    first = text(pg, '#first'); pg.reload()
    ok('sample survives reload untouched', pg.is_visible('#sampleBanner') and text(pg, '#first') == first and pg.evaluate('localStorage.length') == 0)
    ok('proof label', text(pg, '#proof') == 'Latest possible start')
    pg.close()

    # clock: midnight, New Year, month end
    pg = page(b, when=dt.datetime(2026, 12, 31, 23, 59))
    ok('NYE sample', pg.input_value('[id="f-w.date"]') == '2027-01-14')
    pg.fill('[id="f-w.name"]', ''); step(pg, 300)
    pg.clock.run_for(130000)
    ok('past midnight: date moves, half typed text kept', pg.input_value('[id="f-w.date"]') == '2027-01-15' and pg.input_value('[id="f-w.name"]') == '', pg.input_value('[id="f-w.date"]'))
    ok('past midnight: days away still right', '2027' in text(pg, '#pick') and '15 Jan 2027' in text(pg, '#pick'))
    pg.close()
    w, P = wedding(date='2027-03-01')
    pg = with_data(b, [w], when=dt.datetime(2027, 2, 27, 23, 59))
    ok('month end days', 'in 2 days' in text(pg, '#result'), text(pg, '#result'))
    pg.clock.run_for(130000)
    ok('month end after midnight', 'tomorrow' in text(pg, '#result'), text(pg, '#result'))
    pg.clock.run_for(2 * 86400000)
    ok('passed date', 'this date has passed' in text(pg, '#result'))
    pg.close()

    # clear sample, undo, never deletes own work
    pg = page(b)
    tap(pg, '#newW'); tap(pg, '#clearSample')
    ok('clear sample hides banner', pg.is_hidden('#sampleBanner') and '(sample)' not in text(pg, '#pick'))
    ok('own wedding kept', len(stored(pg)['weddings']) == 1)
    pg.reload()
    ok('cleared stays cleared', pg.is_hidden('#sampleBanner'))
    pg.close()
    pg = page(b)
    tap(pg, '#clearSample'); ok('empty state', 'No wedding' in text(pg, '#result'))
    tap(pg, '#undoBtn'); ok('undo clear sample', pg.is_visible('#sampleBanner'))
    setf(pg, 'w.name', 'Mine now')
    ok('edited sample is mine', pg.is_hidden('#sampleBanner') and '(sample)' not in text(pg, '#pick') and stored(pg)['weddings'][0]['name'] == 'Mine now')
    screen_matches(pg, 'edited sample')
    pg.close()

    # worked example and screen numbers, with break, lock and pin
    w, P = wedding()
    pg = with_data(b, [w])
    ok('worked example', text(pg, '#first').endswith('6:55 AM') and text(pg, '#proof') == 'Latest possible start', text(pg, '#first'))
    screen_matches(pg, 'worked')
    tap(pg, 'label:has-text("Add a break") input'); setf(pg, 'brk.start', '08:00'); setf(pg, 'brk.length', '30')
    screen_matches(pg, 'break')
    pg.click('summary >> nth=1'); sel(pg, 'p.p2.hairWith', 'a1'); setf(pg, 'p.p2.hairAt', '06:00')
    data, jobs = screen_matches(pg, 'pinned')
    ok('pin honoured', [x for x in jobs if x['p'] == 'p2' and x['s'] == 'H'][0]['start'] == 360)
    setf(pg, 'p.p2.hairAt', '05:00')
    ok('pin before arrival explained', 'pinned at 5:00 AM, 60 min before' in text(pg, '#result') and pg.locator('.job').count() == 0, text(pg, '#result'))
    ok('no sheet when no schedule', pg.locator('#sheet table').count() == 0)
    pg.close()

    # impossible: blocks and fixes
    w, P = wedding(readyBy=540)
    w['artists'][0]['arrive'] = 450
    pg = with_data(b, [w])
    t = text(pg, '#result')
    ok('impossible said with shortfall', 'No schedule fits' in t and 'short 95 min' in t and 'Move ready-by 95 min later, to 10:35 AM' in t, t)
    ok('impossible prints nothing', pg.locator('#printBtn').count() == 0 and pg.locator('.job').count() == 0)
    setf(pg, 'w.readyBy', '10:35'); ok('suggested fix works', pg.locator('#first').count() == 1, text(pg, '#result'))
    pg.close()

    # bad input
    w, P = wedding()
    pg = with_data(b, [w])
    for f, v, msg in [('p.p1.hair', '', 'or 0 for none'), ('p.p1.hair', 'abc', 'digits'), ('p.p1.hair', '-5', 'digits'), ('p.p1.hair', '99999', '9999'[:0] or '0 to 240'),
                      ('p.p1.hair', '37', 'steps of 5'), ('w.buffer', '', 'Enter minutes'), ('w.gap', '500', '0 to 60'), ('w.name', '   ', 'Enter a name'),
                      ('p.p1.name', '', 'Enter a name'), ('w.readyBy', '03:00', '4:00 AM'), ('w.readyBy', '10:03', 'steps of 5'), ('w.readyBy', '', 'Enter a time'),
                      ('a.a1.arrive', '02:00', '4:00 AM'), ('w.date', '1999-12-31', 'real date'), ('w.date', '2101-01-01', 'real date')]:
        before = stored(pg)
        setf(pg, f, v)
        err = text(pg, f'[id="e-{f}"]')
        ok(f'bad {f}={v!r}', msg in err and pg.locator('#first').count() == 0 and 'Fix the highlighted' in text(pg, '#result') and stored(pg) == before, err)
        good = {'p.p1.hair': '60', 'w.buffer': '15', 'w.gap': '5', 'w.name': 'Test', 'p.p1.name': 'Bri', 'w.readyBy': '10:00', 'a.a1.arrive': '06:00', 'w.date': '2027-01-09'}[f]
        setf(pg, f, good)
        ok(f'recovers {f}', pg.locator('#first').count() == 1 and text(pg, f'[id="e-{f}"]') == '', text(pg, '#result'))
    setf(pg, 'p.p1.hair', '0'); setf(pg, 'p.p1.makeup', '0')
    ok('both zero refused', 'both be 0' in text(pg, '[id="e-p.p1.makeup"]'))
    setf(pg, 'p.p1.hair', '60')
    ok('both zero recovers', pg.locator('#first').count() == 1 and stored(pg)['weddings'][0]['people'][0]['makeup'] == 0, text(pg, '#result'))
    ok('no script errors (bad input)', not pg.errors, pg.errors)
    sel(pg, 'p.p1.role', 'other')
    ok('rule needs a bride', 'needs someone with the role Bride' in text(pg, '#result'))
    pg.close()

    # typing must not move the field under the finger
    w, P = wedding()
    pg = with_data(b, [w], w=390, h=844)
    top = lambda: pg.evaluate("document.getElementById('f-p.p2.hair').getBoundingClientRect().top")
    pg.locator('[id="f-p.p2.hair"]').scroll_into_view_if_needed(); a0 = top()
    pg.fill('[id="f-p.p2.hair"]', '35'); mid = top(); step(pg)
    ok('field stays put while working and after', abs(mid - a0) < 2 and abs(top() - a0) < 80, (a0, mid, top()))
    pg.close()

    # running late
    w, P = wedding()
    pg = with_data(b, [w])
    plan = screen_matches(pg, 'before late')[1]
    tap(pg, '.lanes .job[data-job="p2:H"]')
    ok('late button wording', text(pg, '#lateGo') == 'Running 15 min late from here')
    pg.keyboard.press('Escape'); ok('late dialog esc', not pg.evaluate("document.getElementById('dlg').open") and pg.locator('#latebox').count() == 0)
    tap(pg, '.lanes .job[data-job="p2:H"]'); pg.fill('#lateMin', '7'); tap(pg, '#lateGo')
    ok('late bad minutes', 'steps of 5' in text(pg, '#lateErr'))
    pg.fill('#lateMin', '30'); ok('late wording follows', text(pg, '#lateGo') == 'Running 30 min late from here')
    tap(pg, '#lateGo')
    t = text(pg, '#latebox')
    ok('late over', 'Bri finishes 10:15 AM, 15 min after ready-by.' in t, t)
    data, jobs = screen_matches(pg, 'late')
    ok('plan kept', stored(pg)['weddings'][0]['late']['marks'] == [{'job': 'p2:H', 'minutes': 30}] and 'planned ' + fmt([x for x in plan if x['p'] == 'p2' and x['s'] == 'H'][0]['start']) in text(pg, '.lanes'), text(pg, '.lanes'))
    tap(pg, '#clearLate'); ok('back to plan', pg.locator('#latebox').count() == 0 and text(pg, '#first').endswith('6:55 AM'))
    tap(pg, '#undoBtn'); ok('undo clear late', pg.locator('#latebox').count() == 1)
    setf(pg, 'w.buffer', '20')
    ok('stale marks set aside', pg.locator('#latebox').count() == 0 and 'marks are not applied' in text(pg, '#result'))
    pg.close()

    # tap guard, undo after newer work, delete/duplicate
    w, P = wedding()
    pg = with_data(b, [w])
    step(pg); pg.dblclick('#addP'); step(pg)
    ok('double tap adds one person', len(stored(pg)['weddings'][0]['people']) == 3)
    step(pg); pg.dblclick('button[data-rm="p"] >> nth=0'); step(pg)
    ok('double tap removes one row only', [p['id'] for p in stored(pg)['weddings'][0]['people']][0] == 'p2' and len(stored(pg)['weddings'][0]['people']) == 2)
    tap(pg, '#addP'); setf(pg, 'p.p2.name', 'Renamed after')
    tap(pg, '#undoBtn')
    names = [p['name'] for p in stored(pg)['weddings'][0]['people']]
    ok('undo keeps newer work', names[0] == 'Bri' and 'Renamed after' in names and len(names) == 4, names)
    tap(pg, 'button[data-rm="p"] >> nth=0'); step(pg); pg.dblclick('#undoBtn'); step(pg)
    ok('double tap undo restores once, no error', len(stored(pg)['weddings'][0]['people']) == 4 and not pg.evaluate("document.getElementById('dlg').open"))
    tap(pg, '#addA'); n = stored(pg)['weddings'][0]['artists']; ok('add artist', len(n) == 2)
    pg.click('summary >> nth=0'); sel(pg, 'p.p1.hairWith', n[1]['id'])
    tap(pg, 'button[data-rm="a"] >> nth=1'); ok('removing artist clears lock', all(p['hairWith'] == '' for p in stored(pg)['weddings'][0]['people']))
    tap(pg, '#undoBtn'); ok('undo restores artist and lock', len(stored(pg)['weddings'][0]['artists']) == 2 and any(p['hairWith'] == n[1]['id'] for p in stored(pg)['weddings'][0]['people']))
    tap(pg, '#dupW'); s = stored(pg)
    ok('duplicate', [x['name'] for x in s['weddings']] == ['Test', 'Copy of Test'] and s['weddings'][0]['id'] != s['weddings'][1]['id'])
    step(pg); pg.click('#delW'); pg.click('#dlg button.primary')
    ok('fresh confirm needs a second look (guard)', len(stored(pg)['weddings']) == 2)
    tap(pg, '#dlg button.primary'); ok('delete', [x['name'] for x in stored(pg)['weddings']] == ['Test'])
    tap(pg, '#newW'); tap(pg, '#undoBtn')
    ok('undo delete keeps newer', sorted(x['name'] for x in stored(pg)['weddings']) == ['Copy of Test', 'New wedding', 'Test'])
    ok('no script errors (actions)', not pg.errors, pg.errors)

    # export / import
    step(pg)
    with pg.expect_download() as d: pg.click('#expBtn')
    path = d.value.path(); exported = json.loads(pathlib.Path(path).read_text())
    ok('export holds all', len(exported['weddings']) == 3)
    tmp = pathlib.Path(tempfile.mkdtemp())
    def imp(obj, raw=False):
        f = tmp / 'in.json'; f.write_text(obj if raw else json.dumps(obj))
        step(pg); pg.set_input_files('#impFile', str(f)); pg.wait_for_function("document.getElementById('dlg').open||document.getElementById('impMsg').textContent", polling=50)
    before = stored(pg)
    bad = []
    for mutate in [lambda x: x['weddings'][0].update(date='2027-02-30'), lambda x: x['weddings'][0].update(readyBy=100), lambda x: x['weddings'][0]['people'][0].update(hair=7),
                   lambda x: x['weddings'][2]['people'][0].update(name=''), lambda x: x['weddings'][0].update(rule='zzz'), lambda x: x.update(app='other'),
                   lambda x: x['weddings'][1].update(id=x['weddings'][0]['id']), lambda x: x['weddings'][0]['people'][0].update(hairWith='nobody')]:
        c = json.loads(json.dumps(exported)); mutate(c); imp(c)
        ok('bad import rejected', 'Nothing was changed' in text(pg, '#impMsg') and stored(pg) == before and not pg.evaluate("document.getElementById('dlg').open"), text(pg, '#impMsg'))
        pg.evaluate("document.getElementById('impMsg').textContent=''")
    imp('not json', raw=True); ok('junk import rejected', 'not valid JSON' in text(pg, '#impMsg') and stored(pg) == before)
    one = dict(app='chairturn', v=1, weddings=[exported['weddings'][0]])
    imp(one); ok('import asks first', stored(pg) == before and 'Replace' in text(pg, '#dlgTitle'))
    pg.keyboard.press('Escape'); ok('esc cancels import', stored(pg) == before)
    imp(exported); tap(pg, '#dlg button.primary'); ok('own export imports', stored(pg)['weddings'] == exported['weddings'])
    imp(one); tap(pg, '#dlg button.primary'); ok('import replaces', len(stored(pg)['weddings']) == 1)
    setf(pg, 'w.name', 'Edited after import'); tap(pg, '#undoBtn')
    names = sorted(x['name'] for x in stored(pg)['weddings'])
    ok('undo import keeps newer', names == sorted([x['name'] for x in exported['weddings']] + ['Edited after import']), names)
    pg.close()

    # new year export / import
    w, P = wedding(date='2026-12-31')
    pg = with_data(b, [w], when=dt.datetime(2026, 12, 31, 23, 59, 30))
    step(pg, 40000)
    with pg.expect_download() as d: pg.click('#expBtn')
    ok('export after New Year', '2027-01-01' in d.value.suggested_filename and json.loads(pathlib.Path(d.value.path()).read_text())['weddings'][0]['date'] == '2026-12-31', d.value.suggested_filename)
    pg.close()

    # escaping, save failure, corrupt storage
    w, P = wedding(); w['name'] = '<img src=x onerror=window.pwned=1>'; w['people'][0]['name'] = '"><b>x</b>'; w['artists'][0]['name'] = '<script>x</script>'
    pg = with_data(b, [w]); tap(pg, '#vP'); tap(pg, '#vA'); tap(pg, '#copyBtn'); pg.keyboard.press('Escape')
    ok('user text escaped', pg.evaluate('window.pwned') is None and pg.locator('#result img, #views b, #sheet img, #sheet b').count() == 0 and '"><b>x</b>' in text(pg, '.lanes'))
    pg.evaluate("()=>{Storage.prototype.setItem=function(){throw new Error('full')}}")
    setf(pg, 'w.name', 'x'); ok('save failure warned', pg.is_visible('#storeWarn') and 'Saving failed' in text(pg, '#storeWarn'))
    pg.close()
    pg = page(b, init=f'if(!sessionStorage.getItem("s")){{localStorage.setItem("{KEY}","{{oops");sessionStorage.setItem("s","1")}}')
    ok('corrupt storage warned, untouched on boot', pg.is_visible('#storeWarn') and pg.evaluate(f'localStorage.getItem("{KEY}")') == '{oops')
    tap(pg, '#newW'); ok('corrupt copy kept aside', pg.evaluate(f'localStorage.getItem("{KEY}.unreadable")') == '{oops')
    pg.close()

    # maximum data: widths, speed, one printed page
    long = 'Wilhelmina-Alexandrina Featherstonehaugh'[:40]
    for label, names, anames, rule, brk in [('long words', [('M' * 36 + f'{i:02d}')[:40] for i in range(16)], ['W' * 30] * 4, 'last', True),
                                            ('long names', [(long[:37] + f' {i:02d}') for i in range(16)], [f'Anastasia Konstantinidou {i}' for i in range(4)], 'second', True)]:
        for n in (14, 16):
            w, P = wedding(readyBy=780, rule=rule, name=(long + ' and Bartholomew Wedding')[:60])
            w['artists'] = [dict(id=f'a{i}', name=anames[i], skill='B', arrive=300) for i in range(4)]
            w['people'] = [P(i, names[i], 'bride' if i == 0 else 'bridesmaid', 45, 40) for i in range(n)]
            if brk: w['brk'] = dict(start=540, length=15, who='all')
            for W in (390, 1440):
                pg = with_data(b, [w], w=W, h=844)
                for v in ('#vA', '#vP'):
                    tap(pg, v)
                    ok(f'{label} {n}: no sideways scroll {W} {v}', pg.evaluate('document.documentElement.scrollWidth') <= W, pg.evaluate('document.documentElement.scrollWidth'))
                if W == 1440:
                    tap(pg, '#vA'); tap(pg, '.lanes .job >> nth=0'); pg.fill('#lateMin', '240'); tap(pg, '#lateGo')
                    for fmt_ in ('Letter', 'A4'):
                        pdf = pg.pdf(format=fmt_, prefer_css_page_size=False, margin={'top': '9mm', 'bottom': '9mm', 'left': '9mm', 'right': '9mm'})
                        pages = len(re.findall(rb'/Type\s*/Page[^s]', pdf))
                        ok(f'{label} {n}: sheet lists every chair', pg.locator('#sheet tbody tr').count() >= 2 * n)
                        ok(f'{label} {n}: mirror sheet one page {fmt_} (with late line)', pages == 1, pages)
                pg.close()

    # speed, 4 artists 12 people, in the browser
    w, P = wedding(readyBy=720, rule='last')
    w['artists'] = [dict(id=f'a{i}', name=f'A{i}', skill='HMBB'[i], arrive=300) for i in range(4)]
    w['people'] = [P(i, f'P{i}', 'bride' if i == 0 else 'bridesmaid', 75 if i == 0 else 45, 60 if i == 0 else 45) for i in range(12)]
    pg = with_data(b, [w])
    pg.close()
    pg = b.new_page(); pg.goto(APP)
    ms, same = pg.evaluate("w=>{const t=performance.now();const a=CT.schedule(w);const m=performance.now()-t;return [m, JSON.stringify(a)===JSON.stringify(CT.schedule(w))]}", w)
    ok('12 people 4 artists under 1 s', ms < 1000, ms); ok('deterministic', same)
    print('browser schedule time ms', round(ms))
    b.close()

print(f'{len(passed)} passed, {len(failed)} failed')
sys.exit(1 if failed else 0)
