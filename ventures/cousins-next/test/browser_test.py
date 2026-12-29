"""Behaviour tests A-H in real Chrome. usage: python3 browser_test.py"""
import sys, json, pathlib, os, tempfile
from playwright.sync_api import sync_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / 'app.html').as_uri()
K = 'cousins-next.v1'
ok = 0; fails = []
def check(c, name):
    global ok
    if c: ok += 1
    else: fails.append(name); print('FAIL', name)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox'])
    errs = []
    def page(w=390, ctx=None):
        c = ctx or b.new_context(viewport={'width': w, 'height': 844}, accept_downloads=True)
        g = c.new_page(); g.on('pageerror', lambda x: errs.append(str(x))); g.goto(APP); return g, c
    T = lambda g, i: g.locator('#' + i).text_content()
    st = lambda g: json.loads(g.evaluate(f"localStorage.getItem('{K}')") or 'null')
    wait = lambda g: g.wait_for_timeout(1300)
    def click(g, sel): wait(g); g.locator(sel).first.click()
    def openg(g, n=0):
        d = g.locator('#groups details').nth(n)
        if not d.evaluate('e=>e.open'): d.locator('summary').click()
        return d

    g, c = page()
    head = T(g, 'headline')
    check('Ends about' in head and 'your 4:30 pm finish' in head, 'sample answer')
    check(g.locator('#steps .step').count() == 8, '8 sample steps')
    check(st(g) is None, 'untouched sample not written')
    g.reload(); check(T(g, 'headline') == head and g.locator('#samplebar').is_visible(), 'sample survives reload')
    check(g.locator('#headline').bounding_box()['y'] < 400, 'answer near top')
    for w in (375, 390):
        g.set_viewport_size({'width': w, 'height': 800})
        for i in range(8): openg(g, i)
        over = g.evaluate("w=>[...document.querySelectorAll('.wrap *, #bar *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.hp')&&(r.right>w+1||e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline'&&!['INPUT','SELECT','TEXTAREA'].includes(e.tagName))}).map(e=>e.tagName+'.'+e.className)", w)
        check(g.evaluate('document.documentElement.scrollWidth') <= w and not over, f'no sideways scroll {w} {over[:5]}')
        small = g.evaluate("[...document.querySelectorAll('button,select,input:not([type=checkbox]):not([type=radio]),summary,label.check')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&!e.closest('.hp')&&r.height<43.5}).length")
        check(small == 0, f'controls 44px {w}: {small}')
    check(g.evaluate("[...document.querySelectorAll('input,select,textarea')].every(e=>parseFloat(getComputedStyle(e).fontSize)>=16)"), 'inputs 16px')
    check(g.evaluate("[...document.querySelectorAll('input:not([type=hidden]),select,textarea')].every(e=>e.labels.length||e.getAttribute('aria-label'))"), 'every field labelled')

    # A: sample clearing keeps what the user changed or added
    g, c = page()
    g.locator('#p3').fill('Nana <script>x</script>'); check('Nana <script>x</script>' in T(g, 'steps'), 'html shown as text')
    check(g.locator('#steps script').count() == 0, 'no injected element')
    g.fill('#newperson', 'Uncle Bo'); click(g, '[data-act=addperson]')
    openg(g, 0); g.locator('#gm21').fill('4')
    click(g, '[data-act=clearsample]'); s = st(g)
    check([x['name'] for x in s['groups']] == ["Couple + Maya's parents"] and s['groups'][0]['min'] == '4', 'edited group kept')
    names = [x['name'] for x in s['people']]
    check('Uncle Bo' in names and 'Nana <script>x</script>' in names and len(names) == 6, f'kept people {names}')
    check(s['start'] == s['end'] == s['walk'] == '', 'untouched times blanked')
    check('No clock times yet' in T(g, 'headline') and 'Start time' in T(g, 'headline'), 'asks for blank times')
    check(not g.locator('#samplebar').is_visible(), 'sample notice gone')
    g.reload(); check(st(g) == s and not g.locator('#samplebar').is_visible(), 'cleared survives reload')
    check(g.locator('#undo').is_disabled(), 'history is per visit')
    g, c = page(); g.locator('#p1').fill('Q'); click(g, '[data-act=clearsample]'); click(g, '#undo'); check(len(st(g)['groups']) == 8 and st(g)['start'] == '16:00', 'undo clear')
    g, c = page()
    click(g, '[data-act=clearsample]')
    check(st(g)['people'] == [] and st(g)['groups'] == [] and not g.locator('#samplebar').is_visible(), 'full clear')
    check(T(g, 'headline') == 'Add people and groups to get an order.', 'empty state')
    g.locator('#newperson').fill('Ann'); g.locator('#newperson').press('Enter')
    click(g, '[data-act=addgroup]'); check('tick at least one person' in T(g, 'headline'), 'empty group')
    click(g, '#groups .people label.check'); check(g.locator('#steps .step').count() == 1 and 'Minutes for' in T(g, 'headline'), 'order without minutes')

    # E: invalid values
    g, c = page()
    for v in ['', 'abc', '-1', '121', '1.5', '99999999999', '<b>']:
        g.fill('#f-walk', v)
        check(T(g, 'e-walk') != '' and 'No clock times' in T(g, 'headline') and ' pm' not in T(g, 'steps') and ' pm' not in T(g, 'early') and ' pm' not in T(g, 'calllist'), f'bad walk {v!r}')
    g.fill('#f-walk', '0'); check(T(g, 'e-walk') == '' and 'Ends about' in T(g, 'headline'), 'walk 0')
    openg(g, 0)
    for v in ['', '0', '-2', '31', '1.25', 'x']:
        g.locator('#gm21').fill(v); check('No clock times' in T(g, 'headline') and ' pm' not in T(g, 'steps'), f'bad minutes {v!r}')
    g.locator('#gm21').fill('1.5')
    g.fill('#f-end', '15:00'); check('later than the start' in T(g, 'e-end') and 'No clock times' in T(g, 'headline'), 'finish before start')
    g.fill('#f-start', '23:50'); g.fill('#f-end', '23:59'); check('(next day)' in T(g, 'headline') and ' over ' in T(g, 'headline'), 'past midnight labelled')
    g.fill('#f-start', '10:00'); g.fill('#f-end', '09:00'); g.reload(); check(st(g)['end'] == '09:00' and g.input_value('#f-end') == '09:00', 'valid value saved though impossible')

    # must first / must last, mode
    g, c = page()
    openg(g, 2); g.select_option('#gp23', 'last')
    check(g.locator('#steps .step').last.text_content().startswith('8. Everyone'), 'must last')
    check('which must be last' in T(g, 'warns'), 'early-in-last warning')
    openg(g, 7); g.select_option('#gp28', 'first'); check(g.locator('#steps .step').first.text_content().startswith('1. Couple + siblings'), 'must first')
    openg(g, 0); g.select_option('#gp21', 'first'); s = st(g)
    check([x['pin'] for x in s['groups']].count('first') == 1 and s['groups'][0]['pin'] == 'first', 'only one first')
    click(g, '#m-few'); check(st(g)['mode'] == 'few' and T(g, 'other').startswith('With finish-early'), 'mode switch')

    # C: double taps, shot marks
    for gap in (50, 200, 500, 800, 1000):
        g, c = page(); wait(g)
        btn = g.locator('#steps [data-act=shot]').first; btn.evaluate("e=>e.scrollIntoView({block:'center'})"); bx = btn.bounding_box(); x, y = bx['x'] + 20, bx['y'] + 20
        g.mouse.click(x, y); g.wait_for_timeout(gap); g.mouse.click(x, y)
        check(len(st(g)['done']) == 1, f'double mark {gap}')
        wait(g); openg(g, 0); openg(g, 1)
        d = g.locator('#groups [data-act=delgroup]').first; d.evaluate("e=>e.scrollIntoView({block:'center'})"); bx = d.bounding_box(); x, y = bx['x'] + 20, bx['y'] + 20
        g.mouse.click(x, y); g.wait_for_timeout(gap); g.mouse.click(x, y)
        check(len(st(g)['groups']) == 7, f'double delete group {gap}')
        d = g.locator('[data-act=delperson]').first; d.evaluate("e=>e.scrollIntoView({block:'center'})"); wait(g); bx = d.bounding_box(); x, y = bx['x'] + 20, bx['y'] + 20
        g.mouse.click(x, y); g.wait_for_timeout(gap); g.mouse.click(x, y)
        check(len(st(g)['people']) == 10, f'double delete person {gap}')

    # shot marks re-order from who is standing
    g, c = page()
    second = g.locator('#steps .step').nth(1).text_content()
    click(g, '#steps [data-act=shot]')
    check(g.locator('#steps .step').count() == 7 and 'Already shot: 1.' in T(g, 'done'), 'mark shot')
    check(g.locator('#steps .step').first.text_content().startswith('2.'), 'numbering continues')
    click(g, '[data-act=now]'); check(st(g)['now'] != '', 'clock button')
    click(g, '[data-act=unshot]'); check(st(g)['done'] == [] and st(g)['now'] == '', 'unmark')
    for i in range(8): click(g, '#steps [data-act=shot]')
    check(T(g, 'headline') == 'All 8 groups shot.' and T(g, 'calllist') == 'Nothing left to call.', 'all shot')
    check('already done' in T(g, 'early'), 'early already done')

    # D: 20+ undo levels, delete parent
    g, c = page()
    before = T(g, 'answer')
    openg(g, 0)
    for i in range(25):
        g.locator('#gn21').fill(f'N{i}'); g.locator('#gn21').blur()
    for i in range(25): g.evaluate("document.querySelector('#undo').click()"); g.wait_for_timeout(1210)
    check(T(g, 'answer') == before, '25 undo levels')
    openg(g, 0); click(g, '[data-act=delgroup]'); click(g, '#undo'); check(len(st(g)['groups']) == 8, 'undo delete')
    click(g, '[data-act=delperson]'); check(all(1 not in x['members'] for x in st(g)['groups']), 'deleted person left no membership')
    click(g, '#undo'); check(sum(1 in x['members'] for x in st(g)['groups']) == 8, 'undo person')
    for i in range(12): 
        if len(st(g)['groups']) < 12: click(g, '[data-act=addgroup]')
    click(g, '[data-act=addgroup]'); check(len(st(g)['groups']) == 12 and '12' in T(g, 'e-group'), '12 group cap')

    # F: two tabs
    a, c = page(); z, _ = page(ctx=c)
    a.fill('#f-walk', '20'); z.wait_for_function("document.querySelector('#f-walk').value==='20'", timeout=5000); check(z.input_value('#f-walk') == '20', 'other tab shows change')
    z.fill('#p1', 'Zed'); a.wait_for_function("document.querySelector('#p1').value==='Zed'", timeout=5000)
    check(st(a)['walk'] == '20' and st(a)['people'][0]['name'] == 'Zed' and a.input_value('#p1') == 'Zed', 'no overwrite')

    # H + backup
    g, c = page()
    openg(g, 0); g.locator('#gn21').fill('Both "Mums" & <Dads>'); click(g, '#steps [data-act=shot]')
    wait(g)
    with g.expect_download() as d: g.click('[data-act=export]')
    f = d.value.path(); data = open(f).read()
    h, _ = page(); h.set_input_files('#import', f); h.wait_for_selector('#confirm', state='visible'); click(h, '[data-act=yes]')
    h.wait_for_timeout(100)
    for i in ('answer', 'calllist', 'groups', 'people'): check(T(h, i) == T(g, i), 'identical after import ' + i)
    click(h, '#undo'); check(len(st(h)['done']) == 0 if st(h) else False, 'import undoable')
    tmp = tempfile.mkdtemp()
    base = json.loads(data)
    bads = ['', 'nope', '{}', '[]', json.dumps({**base, 'mode': 'x'}), json.dumps({**base, 'done': [999]}), json.dumps({**base, 'groups': base['groups'] * 2}),
            json.dumps({**base, 'people': base['people'][:2]}), json.dumps({**base, 'walk': 5}), 'x' * 2000000]
    before = st(g)
    for i, t in enumerate(bads):
        q = os.path.join(tmp, f'{i}.json'); open(q, 'w').write(t); g.evaluate("document.querySelector('#e-import').textContent=''")
        g.set_input_files('#import', q); g.wait_for_timeout(250)
        check('Nothing was changed' in T(g, 'e-import') and st(g) == before and not g.locator('#confirm').is_visible(), f'bad file {i}')
    # damaged storage, blocked storage
    g.evaluate(f"localStorage.setItem('{K}','{{oops')"); g.reload()
    check(g.locator('#damaged').is_visible(), 'damaged shown'); g.fill('#f-walk', '9'); check(g.evaluate(f"localStorage.getItem('{K}')") == '{oops', 'damaged kept')
    cx = b.new_context(); cx.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})")
    q, _ = page(ctx=cx); check(q.locator('#storewarn').is_visible() and 'Ends about' in T(q, 'headline'), 'blocked storage works')

    # regressions from review: clock after shooting starts, empty group, damaged data, stale time
    import datetime
    def clocked(h, m):
        cx = b.new_context(viewport={'width': 390, 'height': 844}); cx.clock.install(time=datetime.datetime(2026, 12, 29, h, m)); return page(ctx=cx)[0], cx
    def tap(g, sel): g.clock.run_for(1300); g.locator(sel).first.click()
    def timeless(g): return all(' pm' not in T(g, i) for i in ('headline', 'steps', 'early', 'calllist')) and 'No clock times' in T(g, 'headline') and 'NO CLOCK TIMES' in T(g, 'calllist')
    g, _ = clocked(16, 30)
    tap(g, 'button[data-act=now]:visible')
    check('4:51 pm, 21 min over' in T(g, 'headline') and 'Time now set at 4:30 pm' in T(g, 'nowline'), 'clock sample ' + T(g, 'headline'))
    g.clock.run_for(4 * 60000); tap(g, '#steps [data-act=shot]')
    check(st(g)['now'] == '16:34' and st(g)['nowSrc'] == 'clock' and ' over ' in T(g, 'headline') and 'under' not in T(g, 'headline'), 'mark shot keeps clock ' + T(g, 'headline'))
    check('4:00 pm' not in T(g, 'steps') and T(g, 'calllist').startswith('Times counted from 4:34 pm.'), 'no past step times')
    g.clock.run_for(3 * 60000); tap(g, '#steps [data-act=shot]'); check(st(g)['now'] == '16:37', 'second mark reads clock')
    g.clock.run_for(60000); tap(g, '[data-act=unshot]'); check(st(g)['now'] == '16:38', 'unmark reads clock')
    check(not g.locator('#nowstale').is_visible(), 'fresh: no notice')
    g.clock.run_for(5 * 60000 + 30000); check(not g.locator('#nowstale').is_visible(), '5 min: no notice')
    g.clock.run_for(2 * 60000); check(g.locator('#nowstale').is_visible() and 'Time now set at 4:38 pm' in T(g, 'nowline'), 'stale notice appears by itself')
    tap(g, '[data-act=unshotall]'); check(st(g)['now'] == '' and '4:00 pm' in T(g, 'steps') and not g.locator('#nowstale').is_visible(), 'unmark all: planned start')
    for typed in (True, False):
        g, _ = clocked(16, 30)
        if typed: g.fill('#f-now', '16:30')
        tap(g, '#steps [data-act=shot]')
        check(st(g)['now'] == '' and timeless(g) and g.locator('#neednow').is_visible(), f'no time after mark, typed={typed}')
        g.emulate_media(media='print'); check('NO CLOCK TIMES' in g.locator('#calllist').inner_text(), 'print says so'); g.emulate_media(media='screen')
        tap(g, '#neednow button'); check('Ends about' in T(g, 'headline') and not g.locator('#neednow').is_visible(), 'use the clock restores')
        g.fill('#f-now', ''); check(timeless(g), 'blanked after shot')
        g.fill('#f-now', '16:40'); tap(g, '#steps [data-act=shot]'); check(timeless(g), 'typed then mark')
        tap(g, '[data-act=unshot]'); check(timeless(g), 'unmark without time')
    g, _ = clocked(0, 2); g.fill('#f-now', '23:59'); check(not g.locator('#nowstale').is_visible(), 'across midnight 3 min')
    g.fill('#f-now', '23:50'); check(g.locator('#nowstale').is_visible() and 'set at 11:50 pm' in T(g, 'nowline'), 'across midnight 12 min')
    g, c = page(); click(g, '[data-act=addgroup]')
    check('No order yet' in T(g, 'calllist') and 'tick at least one person' in T(g, 'calllist') and 'Nothing left' not in T(g, 'calllist'), 'empty group call list')
    click(g, '[data-act=copy]'); check('No order yet' in T(g, 'msg'), 'empty group copy')
    g, c = page(); g.evaluate(f"localStorage.setItem('{K}','{{oops')"); g.reload()
    def refused(n):
        check('Not saved' in T(g, 'msg') and g.evaluate(f"localStorage.getItem('{K}')") == '{oops', 'damaged refuses ' + n)
        g.evaluate("document.querySelector('#msg').textContent=''")
    g.fill('#newperson', 'Zoe'); click(g, '[data-act=addperson]'); refused('add person'); check(g.input_value('#newperson') == 'Zoe', 'typed name kept')
    click(g, '[data-act=addgroup]'); refused('add group')
    g.fill('#f-walk', '9'); refused('typing'); check(g.input_value('#f-walk') == '15', 'field restored')
    click(g, '#steps [data-act=shot]'); refused('mark shot')
    click(g, '[data-act=fresh]'); g.fill('#newperson', 'Zoe'); click(g, '[data-act=addperson]'); check(T(g, 'msg') == 'Person added.' and any(x['name'] == 'Zoe' for x in st(g)['people']), 'after fresh saves')

    # call list, print, form
    g, c = page(); c.grant_permissions(['clipboard-read', 'clipboard-write'])
    click(g, '[data-act=copy]'); g.wait_for_timeout(200)
    copied = g.locator('#msg').text_content() == 'Call list copied.' or g.input_value('#copybox') == T(g, 'calllist')
    check(copied, 'copy')
    check(float(g.evaluate("parseFloat(getComputedStyle(document.querySelector('#calllist')).fontSize)")) >= 22, 'large print')
    g.emulate_media(media='print')
    check(g.locator('#calllist').is_visible() and not g.locator('#answer').is_visible() and not g.locator('#people').is_visible() and not g.locator('#bar').is_visible(), 'print shows call list only')
    g.emulate_media(media='screen')
    check(g.locator('form[data-signup][data-ok] input[name=website]').count() == 1, 'form')
    text = g.locator('main').inner_text()
    check('Names stay on this device' in text and 'estimates' in text and 'does not find or book' in text, 'disclaimer')
    check(not errs, f'script errors {errs[:3]}')
    b.close()
print(f'{ok} passed, {len(fails)} failed'); sys.exit(1 if fails else 0)
