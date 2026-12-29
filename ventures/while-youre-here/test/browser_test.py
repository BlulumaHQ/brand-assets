"""Behaviour checks (brief A-H) on the real app in Chromium. python3 test/browser_test.py"""
import json, os, pathlib, sys, tempfile
from playwright.sync_api import sync_playwright

HTML = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + (pathlib.Path(__file__).resolve().parent.parent / 'app.html').read_text()
URL, KEY = 'https://app.test/', 'while-youre-here.v1'
results = []


def check(name, ok, info=''):
    results.append(bool(ok))
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f'  {str(info)[:300]}'))


with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox'])
    errs = []

    def context(width=390, now=None, **kw):
        c = br.new_context(viewport={'width': width, 'height': 844}, accept_downloads=True, timezone_id='America/Vancouver', **kw)
        c.route('**/*', lambda r: r.fulfill(content_type='text/html; charset=utf-8', body=HTML) if r.request.url.startswith(URL) else r.abort())
        if now: c.clock.install(time=now)
        return c

    def page(c):
        g = c.new_page(); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(URL); return g

    def fresh(**kw):
        return page(context(**kw))

    wait = lambda g: g.wait_for_timeout(1300)
    ans = lambda g: g.inner_text('#answer')
    st = lambda g: json.loads(g.evaluate(f'localStorage.getItem("{KEY}")') or 'null')
    val = lambda g, i: g.input_value('#' + i)

    def tap(g, sel):
        wait(g); g.click(sel)

    def add(g, name, mins='30', trade='Handyman', pri='1'):
        g.fill('#a-name', name); g.fill('#a-trade', trade); g.fill('#a-mins', mins); g.select_option('#a-pri', pri); tap(g, '[data-act=add]')

    def jid(g, name):
        return [j for j in st(g)['jobs'] if j['name'] == name][0]['id']

    def tick(g, i):
        wait(g); g.click(f'#job{i} .ismain')

    # sample and layout
    g = fresh(now='2026-12-29T12:00:00')
    check('sample answer is the worked example', '3 more jobs fit' in ans(g) and '$205.00' in ans(g) and '$245.00 (+$40.00' in ans(g) and '5 min still unused' in ans(g), ans(g))
    check('sample visit date follows today (+10, crosses year end)', val(g, 't-date') == '2027-01-08', val(g, 't-date'))
    g.evaluate('localStorage.clear()'); tick(g, 2); tick(g, 2)
    check('ticking a sample job keeps its mark', st(g)['jobs'][1]['sample'] is True and g.is_visible('#job2 .tag'))
    for w in (375, 390):
        m = fresh(width=w)
        m.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        add(m, 'W' * 80, '1440', 'T' * 40)
        m.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        over = m.evaluate("[document.documentElement.scrollWidth,[...document.querySelectorAll('.box,article')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.id||e.className)]")
        check(f'no sideways scroll at {w}px with longest text', over[0] <= w and not over[1], over)
        small = m.evaluate("[...document.querySelectorAll('button,summary,select,input:not([type=checkbox]):not([name=website]),label.check')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.height<44||(e.matches('input,select')&&parseFloat(getComputedStyle(e).fontSize)<16))}).map(e=>e.outerHTML.slice(0,80))")
        check(f'controls 44px and inputs 16px at {w}px', not small, small)
    check('one h1, disclaimer on screen', g.locator('h1').count() == 1 and 'does not find or book anyone' in g.inner_text('#disclaimer') and 'gas, electrical or structural' in g.inner_text('#disclaimer'))

    # A sample
    g = fresh(now='2026-12-29T12:00:00')
    g.reload(); check('untouched sample survives a reload', '(sample)' in ans(g))
    tap(g, '[data-act=clearsample]')
    check('clear removes sample and notice, guesses nothing', st(g)['jobs'] == [] and st(g)['terms'] == [] and not g.is_visible('#samplebar') and all(val(g, i) == '' for i in ('t-fee', 't-rate', 't-min', 't-step', 't-date')), st(g))
    g = fresh()
    add(g, 'My own job', '30')
    check('adding to a sample trade blanks sample prices', val(g, 't-fee') == '' and val(g, 't-min') == '' and st(g)['terms'][0]['rate'] == '')
    check('untouched sample jobs stop counting', 'sample, not counted' in g.inner_text('#job1'))
    tick(g, jid(g, 'My own job'))
    check('asks for prices rather than guessing', 'Add what this pro charges: call-out fee, hourly rate' in ans(g), ans(g))
    g.fill('#t-fee', '50'); tap(g, '[data-act=clearsample]')
    s = st(g)
    check('clear keeps own job and typed fee', [j['name'] for j in s['jobs']] == ['My own job'] and s['terms'][0]['fee'] == '50' and not g.is_visible('#samplebar'), s)
    g = fresh(); g.fill('#t-rate', '90'); wait(g); g.click('#job1 summary'); g.fill('#j1-mins', '50'); tap(g, '[data-act=clearsample]')
    s = st(g)
    check('clear keeps a changed sample job and typed rate only', [j['id'] for j in s['jobs']] == [1] and s['terms'] == [dict(s['terms'][0], rate='90', fee='', min='', step='', date='')], s)

    # regression: tick/untick and done/not done never turn made-up jobs into the user's
    g = fresh(); tick(g, 2); tick(g, 2); tick(g, 3); tap(g, '#job4 [data-act=done]'); tap(g, '#job5 [data-act=done]'); tap(g, '#job5 [data-act=reopen]')
    tap(g, '#job8 [data-act=reopen]'); tap(g, '[data-act=clearsample]'); s = st(g)
    check('clear after tick, untick, done, undone leaves no sample job or pick', s['jobs'] == [] and s['terms'] == [] and not g.is_visible('#samplebar') and 'No open jobs' in ans(g) and g.input_value('#protext') == '' and g.locator('article').count() == 0, s)
    tap(g, '#undo'); s = st(g)
    check('undo after that clear brings back the samples, still marked, with picks', len(s['jobs']) == 10 and all(j['sample'] for j in s['jobs']) and s['jobs'][2]['main'] and s['jobs'][3]['done'] != '', s)
    g = fresh(); add(g, 'Mine', '30'); tick(g, 2); tap(g, '[data-act=clearsample]')
    check('a ticked sample beside an own job is cleared, own job not ticked', [(j['name'], j['main']) for j in st(g)['jobs']] == [('Mine', False)])
    for sel, v in (('#j2-name', 'x'), ('#j2-mins', '41'), ('#j2-trade', 'Tiler'), ('#j2-pri', '2')):
        g = fresh(); wait(g); g.click('#job2 summary')
        g.select_option(sel, v) if sel.endswith('pri') else g.fill(sel, v)
        check(f'editing {sel[4:]} removes the sample mark', st(g)['jobs'][1]['sample'] is False)

    # B dates
    g = fresh(now='2026-12-31T23:59:00')
    add(g, 'Door', '30', 'Painter'); i = jid(g, 'Door'); tap(g, f'#job{i} [data-act=done]')
    check('done date is the local date', st(g)['jobs'][-1]['done'] == '2026-12-31' and 'Dec 31, 2026' in g.inner_text('#done'), g.inner_text('#done'))
    g.select_option('#f-trade', 'handyman'); g.clock.run_for(120000)
    check('page open past midnight moves sample dates', val(g, 't-date') == '2027-01-11' and 'Jan 11, 2027' in g.input_value('#protext'), val(g, 't-date'))
    g.fill('#t-date', '1999-05-05')
    check('year outside 2000-2100 refused, old date gone from copy text', 'years 2000 to 2100' in g.inner_text('#e-date') and '1999' not in g.input_value('#protext') and '2027' not in g.input_value('#protext'), g.inner_text('#e-date'))
    g.reload(); check('state still loads after a refused date', not g.is_visible('#damaged') and 'Door' in g.inner_text('#done'))

    # C clicks
    for gap in (50, 300, 600, 1000):
        g = fresh(); g.click('#job2 summary'); g.click('#job3 summary'); wait(g)
        g.locator('#job2 [data-act=del]').scroll_into_view_if_needed()
        box = g.locator('#job2 [data-act=del]').bounding_box(); x, y = box['x'] + 20, box['y'] + 20
        n = len(st(g)['jobs']) if st(g) else 10
        g.mouse.click(x, y)
        # put the next Delete under the finger, as a collapsing list would
        g.evaluate("([x,y])=>{const b=document.querySelector('#job3 [data-act=del]');b.closest('details').open=true;window.scrollBy(0,b.getBoundingClientRect().top+20-y)}", [x, y])
        g.wait_for_timeout(gap); g.mouse.click(x, y)
        check(f'double tap {gap} ms on Delete removes one job', len(st(g)['jobs']) == n - 1, len(st(g)['jobs']))
        g = fresh(); g.fill('#a-name', 'Once'); g.fill('#a-trade', 'Handyman'); g.dblclick('[data-act=add]', delay=10)
        g.wait_for_timeout(gap); g.click('[data-act=add]')
        check(f'repeat tap on Add ({gap} ms) adds one; works right after opening', [j['name'] for j in st(g)['jobs']].count('Once') == 1)
        g = fresh(); wait(g); g.click('#job2 .ismain'); g.wait_for_timeout(gap); g.click('#job2 .ismain')
        check(f'double tap {gap} ms on main tick ticks once', st(g)['jobs'][1]['main'] is True and g.is_checked('#job2 .ismain'))

    # D undo
    g = fresh(); base = None
    for n in range(22):
        add(g, f'N{n}', '10')
    for n in range(22):
        tap(g, '#undo')
    check('22 levels of undo return to the start', len(st(g)['jobs']) == 10 and st(g)['terms'][0]['fee'] == '45', len(st(g)['jobs']))
    add(g, 'First', '10'); add(g, 'Second', '10'); tap(g, '#undo')
    check('undo takes only the newest change', [j['name'] for j in st(g)['jobs']][-1] == 'First')

    # E input
    g = fresh()
    for bad in ('', 'abc', '-5', '1.5', '999999', '<b>'):
        g.fill('#t-min', bad)
        check(f'minimum "{bad}": no stale figures', '$' not in ans(g) and g.input_value('#protext') == '' and (bad == '' or g.inner_text('#e-min') != ''), ans(g))
    for bad in ('-1', 'x', '1.234', '10001', '1,00'):
        g.fill('#t-rate', bad)
        check(f'rate "{bad}" refused next to the field', g.inner_text('#e-rate') != '' and '$' not in ans(g))
    g.fill('#t-min', '120'); g.fill('#t-rate', '$1,000.00'); check('"$1,000.00" accepted', '$2,045.00' in ans(g), ans(g))
    g.click('#job2 summary'); g.fill('#j2-mins', '0')
    check('job minutes 0 refused', 'No answer' not in ans(g) and 'Fix the minutes' in ans(g) and g.inner_text('#job2 .em') != '')
    g.fill('#j2-mins', '1440'); check('a job too long to fit is a result, not an error', 'Re-caulk the bathtub' in ans(g) and '1440 min' in ans(g))
    x = '<img src=x onerror=window.pwned=1>'; g.fill('#j2-name', x)
    check('HTML in a name is shown as text', x in ans(g) and g.locator('#answer img').count() == 0 and not g.evaluate('window.pwned'))
    g.fill('#t-fee', '77'); g.close(run_before_unload=True)
    g = fresh(); g.fill('#t-fee', '77'); c = g.context; g.close(); g = page(c)
    check('typed value saved when the page closes', val(g, 't-fee') == '77')
    g.fill('#a-name', 'half typed'); g.reload(); check('unfinished add form is kept', val(g, 'a-name') == 'half typed')
    add(g, 'Outlet', '', 'Electrician')
    check('new trade starts blank and asks', val(g, 't-fee') == '' and 'Tick the main job' in ans(g))
    i = jid(g, 'Outlet'); tick(g, i); check('blank main minutes asks', 'Add the minutes for your main job' in ans(g))

    # trade edit
    g = fresh(); wait(g); g.click('#job2 summary'); g.fill('#j2-trade', ''); check('empty type of pro not saved', st(g) is None or st(g)['jobs'][1]['trade'] == 'Handyman')
    g.fill('#j2-trade', 'Tiler'); g.press('#j2-trade', 'Tab'); g.wait_for_timeout(100)
    check('moving a job to another pro switches to it', g.input_value('#f-trade') == 'tiler' and val(g, 't-fee') == '' and g.locator('#jobs article').count() == 1, g.input_value('#f-trade'))

    # F two tabs
    c = context(); a = page(c); b = page(c)
    a.fill('#t-fee', '61'); b.wait_for_timeout(200)
    check('change in one tab shows in the other', val(b, 't-fee') == '61')
    b.fill('#t-rate', '99'); a.wait_for_timeout(200)
    check('writing one field keeps the other', st(a)['terms'][0]['fee'] == '61' and st(a)['terms'][0]['rate'] == '99' and val(a, 't-rate') == '99')

    # G figures
    g = fresh(); g.fill('#t-fee', '0'); g.fill('#t-rate', '0.01'); g.fill('#t-min', '31'); g.fill('#t-step', '1'); g.fill('#t-fee', '0.00')
    g.click('#job1 summary'); g.fill('#j1-mins', '30')
    check('labour rounded half up once, and said so', '$0.01 = $0.00 call-out + $0.01 for 31 billed minutes (rounded to the cent)' in ans(g), ans(g))

    # H backup
    g = fresh(); add(g, 'Gate latch', '25', 'Carpenter', '2'); i = jid(g, 'Gate latch'); tick(g, i)
    for k, v in (('t-fee', '40'), ('t-rate', '75.50'), ('t-min', '90'), ('t-step', '15'), ('t-date', '2026-12-31')):
        g.fill('#' + k, v)
    screen = lambda q: (ans(q), q.input_value('#protext'), q.inner_text('#jobs'), q.inner_text('#done'), [val(q, k) for k in ('t-fee', 't-rate', 't-min', 't-step', 't-date')])
    wait(g)
    with g.expect_download() as dl:
        g.click('[data-act=export]')
    f = dl.value.path(); before = screen(g)
    h = fresh(); h.set_input_files('#import', f); tap(h, '[data-act=yes]')
    check('export then import into a clean browser gives the same screen', screen(h) == before, (screen(h), before))
    tap(h, '#undo'); check('import can be undone', '(sample)' in ans(h))
    good = json.loads(pathlib.Path(f).read_text())
    bads = ['', '{', 'null', '[]', json.dumps(dict(good, v=2)), json.dumps(dict(good, jobs=[{}])), json.dumps(dict(good, jobs=good['jobs'] + good['jobs'])),
            json.dumps(dict(good, terms=[dict(good['terms'][0], date='1999-01-01')])), json.dumps(dict(good, jobs=[dict(good['jobs'][0], pri=4)]))]
    w0 = st(h); refused = 0
    for n, body in enumerate(bads):
        bf = pathlib.Path(tempfile.gettempdir()) / f'bad{n}.json'; bf.write_text(body)
        h.set_input_files('#import', str(bf)); h.wait_for_timeout(100)
        refused += h.inner_text('#e-import') != '' and not h.is_visible('#confirm') and st(h) == w0
    check(f'{len(bads)} bad files change nothing', refused == len(bads), refused)

    # storage
    g = fresh(); g.evaluate(f'localStorage.setItem("{KEY}","{{oops")'); g.reload()
    check('damaged data is kept and offered for download', g.is_visible('#damaged') and g.evaluate(f'localStorage.getItem("{KEY}")') == '{oops')
    c = context(); c.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})"); g = page(c)
    check('blocked storage: app still works and says so', g.is_visible('#storewarn') and '$205.00' in ans(g))
    g = fresh(permissions=['clipboard-read', 'clipboard-write']); tap(g, '#copybtn'); g.wait_for_timeout(200)
    check('copy puts the list on the clipboard', g.evaluate('navigator.clipboard.readText()') == g.input_value('#protext') and 'If time allows' in g.input_value('#protext'))
    check('no script errors', not errs, errs)
    br.close()

print(f'{sum(results)}/{len(results)} passed')
sys.exit(0 if all(results) else 1)
