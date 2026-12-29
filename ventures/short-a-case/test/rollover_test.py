"""Cursor in a quantity box while the cutoff passes (simulated clock)."""
import datetime as dt, json, pathlib, sys
from playwright.sync_api import sync_playwright
APP = pathlib.Path(__file__).resolve().parent.parent / 'app.html'
HTML = '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + APP.read_text() + '</body></html>'
KEY = 'short-a-case:v1'
fails, passed = [], 0

def check(name, cond, extra=''):
    global passed
    if cond: passed += 1
    else: fails.append(name + ' ' + str(extra))

def state(start, cut_a, cut_b):
    ms = int(start.timestamp() * 1000)
    def sup(i, name, c):
        return {'id': i, 'name': name, 'min': 10000, 'note': '', 'since': ms - 10 * 86400000, 'demo': False,
                'slots': [{'dow': d, 'time': c, 'next': False, 'lead': 1} for d in range(7)]}
    def item(i, s, name):
        return {'id': i, 'sid': s, 'name': name, 'unit': 'case', 'pack': 10, 'cu': 'lb', 'par': 20, 'busy': None, 'price': 1000, 'loc': 'Walk-in', 'demo': False}
    return {'v': 1, 'suppliers': [sup('a', 'Alpha', cut_a), sup('b', 'Beta', cut_b)], 'items': [item('x', 'a', 'Apples'), item('y', 'b', 'Beans')],
            'counts': {'x': {'q': 0, 'at': ms}, 'y': {'q': 0, 'at': ms}}, 'hand': {}, 'sent': [], 'dismissed': [], 'busy': False,
            'locs': ['Walk-in'], 'shop': '', 'pristine': False, 'demoDay': start.strftime('%Y-%m-%d'), 'mine': {}}

# name, start, cutoff A, cutoff B, which box the cursor is in
WHEN = [('this', dt.datetime(2026, 12, 29, 16, 59, 30), '17:00', '22:00', 'x'),
        ('other', dt.datetime(2026, 12, 29, 16, 59, 30), '22:00', '17:00', 'x'),
        ('midnight', dt.datetime(2026, 12, 29, 23, 58, 30), '23:59', '22:00', 'x'),
        ('newyear', dt.datetime(2026, 12, 31, 23, 58, 30), '23:59', '22:00', 'x')]
HOW = ['idle', 'partial', 'cleared', 'halftext']
AFTER = ['type', 'racetype', 'leave', 'enter', 'undo', 'reload']

def stored(p): return json.loads(p.evaluate('localStorage.getItem("%s")' % KEY))
def box(p, i='x'): return p.input_value('#q-' + i)
def card(p, s='a'): return p.inner_text('.sup[data-sid="%s"]' % s)

def consistent(p, tag, n):
    """verdict total, shortfall and copied text all come from quantity n for supplier a"""
    t = card(p)
    check(tag + ' total', '%d to order · $%d.00' % (n, n * 10) in t, t[:200])
    check(tag + ' short', ('$%d.00 short' % (100 - n * 10) in t) if n < 10 else 'Minimum met' in t, t[:200])
    p.click('.sup[data-sid="a"] [data-act="preview"]'); p.clock.run_for(700)
    if not p.is_visible('#otext'): check(tag + ' preview opens', False, (n, p.inner_text('#dlg'), card(p)[:300])); return
    txt = p.inner_text('#otext')
    check(tag + ' text', '%d case%s - Apples' % (n, '' if n == 1 else 's') in txt, txt)
    p.click('#dlg [data-act="close"]')

with sync_playwright() as pw:
    br = pw.chromium.launch()
    def page(start, ca, cb):
        ctx = br.new_context(viewport={'width': 390, 'height': 844})
        ctx.route('**/*', lambda r: r.fulfill(body=HTML, content_type='text/html') if r.request.url == 'http://test.local/app' else r.abort())
        p = ctx.new_page(); errs = []
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.clock.install(time=start - dt.timedelta(seconds=1)); p.clock.pause_at(start)
        p.goto('http://test.local/app')
        p.evaluate('([k,v])=>localStorage.setItem(k,v)', [KEY, json.dumps(state(start, ca, cb))]); p.reload()
        return ctx, p, errs
    for wname, start, ca, cb, _ in WHEN:
        for how in HOW:
            for after in AFTER:
                tag = '%s/%s/%s' % (wname, how, after)
                ctx, p, errs = page(start, ca, cb)
                p.click('#q-x'); p.press('#q-x', 'Control+a')
                if how == 'idle': p.keyboard.type('9'); 
                elif how == 'partial': p.keyboard.type('1')
                elif how == 'cleared': p.keyboard.type('9'); p.keyboard.press('Backspace')
                else: p.keyboard.type('2.5')
                before = box(p)
                crossed = wname != 'other'
                if after == 'racetype':
                    p.clock.set_system_time(start + dt.timedelta(seconds=40))  # past cutoff, no timer has run
                else:
                    p.clock.run_for(40000)
                    if crossed:
                        if how == 'halftext':
                            check(tag + ' keeps half text', box(p) == '2.5', box(p))
                            check(tag + ' labelled', 'closed at' in card(p) and 'Not saved' in card(p), card(p))
                        else:
                            check(tag + ' shows new suggestion', box(p) == '2', box(p))
                            check(tag + ' says so', 'cutoff passed' in card(p), card(p))
                    else:
                        check(tag + ' untouched', box(p) == before, (before, box(p)))
                    check(tag + ' focus', p.evaluate('document.activeElement.id') == 'q-x')
                old = {'idle': 9, 'partial': 1}.get(how)
                n = None
                if after in ('type', 'racetype'):
                    p.keyboard.type('3')
                    if crossed and how == 'halftext' and after == 'type':
                        check(tag + ' half text not saved to new order', 'x' not in stored(p)['hand'], stored(p)['hand'])
                        check(tag + ' half text stays', box(p) == '2.53', box(p))
                        n = 2
                        p.keyboard.press('Control+a'); p.keyboard.type('4')
                        check(tag + ' replace all is new input', stored(p)['hand'].get('x', {}).get('n') == 4)
                        n = 4
                    elif crossed:
                        # racetype + half text: the box rolls on the key, before the key lands
                        want = '2.53' if how == 'halftext' else '3'
                        check(tag + ' no glued digits', box(p) == want, box(p))
                        n = 2 if how == 'halftext' else 3
                        check(tag + ' stored', stored(p)['hand'].get('x', {}).get('n') == (None if how == 'halftext' else 3), stored(p)['hand'])
                    else:
                        want = before + '3'
                        check(tag + ' same order, keeps typing', box(p) == want, (box(p), want))
                        n = 2 if how == 'halftext' else int(want)
                elif after == 'leave':
                    p.click('h1', position={'x': 1, 'y': 1}) if False else p.evaluate('document.activeElement.blur()'); p.clock.run_for(100)
                elif after == 'enter': p.keyboard.press('Enter'); p.clock.run_for(100)
                elif after == 'undo': p.keyboard.press('Control+z')
                else:
                    p.reload()
                if n is None:
                    if crossed: n = 2
                    else: n = old if old is not None else 2
                    if after == 'undo':
                        rec = stored(p)['hand'].get('x', {}); cut = start.replace(hour=int(ca[:2]), minute=int(ca[3:]), second=0)
                        h = rec.get('n') if not crossed or rec.get('at', 0) >= cut.timestamp() * 1000 else None
                        if crossed: check(tag + ' undo does not revive old value', h is None, h)
                        n = h if h is not None else 2
                    if after in ('leave', 'enter', 'reload'):
                        check(tag + ' box', box(p) == str(n), (box(p), n))
                    elif box(p).isdigit():
                        check(tag + ' box', box(p) == str(n), (box(p), n))
                consistent(p, tag, n)
                check(tag + ' no errors', not errs, errs)
                ctx.close()

    start = WHEN[0][1]
    # other focused fields: typed text survives the cutoff
    ctx, p, errs = page(start, '17:00', '22:00')
    p.click('[data-tab="count"]'); p.fill('#c-x', ''); p.type('#c-x', '2.'); p.clock.run_for(40000)
    check('count keeps text', box(p, 'x') if False else p.input_value('#c-x') == '2.', p.input_value('#c-x'))
    p.keyboard.type('5'); check('count goes on', stored(p)['counts']['x']['q'] == 2.5)
    p.click('[data-tab="setup"]'); p.fill('#shop', 'My '); p.clock.run_for(40000); p.keyboard.type('Cafe')
    check('shop', p.input_value('#shop') == 'My Cafe' and stored(p)['shop'] == 'My Cafe', p.input_value('#shop'))
    p.click('[data-act="editsup"][data-id="a"]'); p.fill('#s-note', 'call '); p.clock.run_for(86400000); p.type('#s-note', 'Sam')
    check('supplier form', p.input_value('#s-note') == 'call Sam', p.input_value('#s-note'))
    ctx.close()
    # another tab changes things while the cursor is in a box
    for typed, other, want in [('9', 7, '7'), ('2.5', None, '2.5'), ('2.5', 7, '7'), ('9', None, '9')]:
        ctx, p, errs = page(start, '17:00', '22:00')
        p.click('#q-x'); p.press('#q-x', 'Control+a'); p.keyboard.type(typed)
        p2 = ctx.new_page(); p2.goto('http://test.local/app')
        p2.evaluate('([k,n])=>{const s=JSON.parse(localStorage.getItem(k));if(n!==null)s.hand.x={n:n,at:Date.now()};s.shop="Z";localStorage.setItem(k,JSON.stringify(s))}', [KEY, other])
        p.wait_for_timeout(200)
        check('tab %s/%s' % (typed, other), box(p) == want, box(p))
        if other: check('tab %s/%s total' % (typed, other), '7 to order · $70.00' in card(p), card(p))
        ctx.close()
    # open preview, copy just after the cutoff, before any timer: old quantity must not go out
    ctx, p, errs = page(start, '17:00', '22:00')
    p.fill('#q-x', '9'); p.click('.sup[data-sid="a"] [data-act="preview"]')
    p.clock.set_system_time(start + dt.timedelta(seconds=40))
    p.click('#dlg [data-act="copy"]')
    check('copy after cutoff', '2 cases - Apples' in p.inner_text('#otext') and 'passed' in p.inner_text('#dlg'), p.inner_text('#dlg'))
    ctx.close()
    br.close()
print(passed, 'passed', len(fails), 'failed')
for f in fails[:25]: print('FAIL', f[:220].replace('\n', ' | '))
sys.exit(1 if fails else 0)
