import json, random, pathlib, sys, copy, os, re
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import reference as ref
ROOT = pathlib.Path(__file__).parent.parent
TMP = pathlib.Path('/tmp/claude-0/-home-claude/75dc5205-a565-578c-92d9-4422bdf64a6e/scratchpad/last-bid-down'); TMP.mkdir(parents=True, exist_ok=True)
html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + (ROOT/'app.html').read_text() + '</body></html>'
URL = 'https://app.test/'; KEY = 'last-bid-down.v1'
passed = []; failed = []
def check(n, c, info=''):
    (passed if c else failed).append(n)
    if not c: print('FAIL', n, str(info)[:400])
def money(c):
    s = '-' if c < 0 else ''; a = abs(c); return f'{s}${a//100:,}.{a%100:02d}'

def rcase(rng):
    nos = rng.sample(range(1, 30), rng.randint(0, 8))
    base = rng.choice([1, 500, 2000, 99999999])
    items = []
    for k in range(rng.randint(0, 12)):
        start = rng.choice([0, base, rng.randint(0, 5000)]); inc = rng.choice([0, 1, 100, 500, rng.randint(0, 2000)])
        entered = rng.random() < .85; bids = []; a = max(1, start + rng.choice([-100, -1, 0, 0, 100]))
        if entered:
            for _ in range(rng.choice([0, 1, 2, 3, 4, 5, 5])):
                no = rng.choice(nos) if nos and rng.random() < .85 else rng.randint(1, 40)
                bids.append(dict(no=no, amt=min(10**8, max(1, a))))
                a += rng.choice([0, inc, inc, inc-1, inc+1, -inc, -1, 1, rng.randint(-300, 900)])
        items.append(dict(id=f'i{k}', num=str(k+1), name=f'Item {k+1}', start=min(start, 10**8), inc=inc, entered=entered, bids=bids, checked='', sample=False))
    bidders = [dict(no=n, name=rng.choice(['', f'P{n}', '<b>&"x\'</b>']), sample=False) for n in nos]
    d = dict(app='last-bid-down', version=1, items=items, bidders=bidders, payments=[])
    pid = 0
    for p in ref.compute(d)['people']:
        r = rng.random()
        if r < .55:
            amts = {0: [p['owed']], 1: [p['owed']//2], 2: [p['owed']+rng.randint(1, 900)], 3: [p['owed'], -rng.randint(1, 500)], 4: [500, -500]}[rng.randrange(5)]
            for a in amts:
                if a == 0: continue
                d['payments'].append(dict(id=f'p{pid}', no=p['no'], amt=a, method=rng.choice(['cash', 'check', 'other']), date='2026-12-29', due=p['owed'], sample=False)); pid += 1
    return d

def norm_app(R):
    return dict(items=[dict(state=r['state'], reasons=[l['why'] for l in r['lines']], gaps=[l['gap'] for l in r['lines']], winner=[r['win']['no'], r['win']['amt']] if r['win'] else None, check=r['check']) for r in R['items']],
        totals=R['totals'], people=[dict(no=p['no'], name=p['name'], won=[[w['i'], w['amt']] for w in p['won']], owed=p['owed'], paid=p['paid'], balance=p['balance'], status=p['status'], pays=p['pays']) for p in R['people']])

def who(d, no):
    b = next((b for b in d['bidders'] if b['no'] == no), None); return f'#{no}' + (f' {b["name"]}' if b and b['name'] else '')
def state_text(d, r):
    return {'untyped': 'Not typed in yet', 'nobids': 'No bids on the sheet', 'none': 'No line counts'}.get(r['state']) or f"Winner {who(d, r['winner'][0])} · {money(r['winner'][1])}"
def line_text(it, r, k):
    l = it['bids'][k]; why = r['reasons'][k]
    t = {'unknown': f"number #{l['no']} is not on your list", 'low': f"below the {money(it['start'])} starting bid", 'tie': 'same amount as a line above; the first one written wins',
         'lower': 'lower than a line above that counts', 'raise': f"raises by only {money(r['gaps'][k])}; the minimum is {money(it['inc'])}", '': ''}[why]
    return f"Line {k+1}: #{l['no']}, {money(l['amt'])}: " + (f'skipped, {t}' if why else 'counts')
def status_text(p):
    return {'unpaid': f"Not paid. Owes {money(p['balance'])}", 'part': f"Paid {money(p['paid'])}, still owes {money(p['balance'])}", 'paid': 'Paid in full',
            'over': f"Paid {money(-p['balance'])} more than the total. Give back the difference or check the sheets.", 'nothing': 'Nothing to pay'}[p['status']]

READ = '''()=>{const t=e=>e.textContent;const q=(s,r=document)=>[...r.querySelectorAll(s)];
return {status:t(document.querySelector('#status')),dd:Object.fromEntries(q('#summary dd').map(e=>[e.id,t(e)])),
chk:q('.chk').map(e=>({head:t(e.querySelector('strong')),state:t(e.querySelector('p')),lines:q('li',e).map(t)})),
win:q('.winrow').map(e=>[t(e.querySelector('strong')),t(e.querySelector('p'))]),none:q('#nowin li').map(t),un:q('#untyped li').map(t),
still:q('#stilllist li').map(t),back:q('#backlist li').map(t),
slips:q('.slip').map(e=>({h:t(e.querySelector('h3')),li:q('.li:not(.pay)',e).map(x=>[...x.children].map(t)),pay:q('.li.pay',e).map(x=>[x.children[0].childNodes[0].textContent.trim(),t(x.children[1])]),st:t(e.querySelector('.st'))}))}}'''

def expected_ui(d):
    R = ref.compute(d); T = R['totals']; its = d['items']
    head = lambda i: f"{i['num']}. {i['name']}"
    u = sum(not i['entered'] for i in its); k = sum(r['check'] for r in R['items'])
    pl = lambda n, w: f"{n} {w}" + ('' if n == 1 else 's')
    c = ([pl(u, 'sheet') + ' not typed in yet'] if u else []) + ([pl(k, 'item') + ' to check first'] if k else [])
    status = 'No items yet.' if not its else 'Not final: ' + '; '.join(c) + '.' if c else 'All sheets typed in; nothing left to check.'
    dd = {'t-winners': f"{sum(1 for r in R['items'] if r['winner'])} of {len(its)}", **{f't-{x}': money(T[x]) for x in ['won', 'received', 'cash', 'check', 'other', 'still', 'back']}}
    chk = [dict(head=head(i), state=state_text(d, r) + ('. If the paper has earlier lines, look at them.' if r['state'] == 'none' else ''), lines=[line_text(i, r, n) for n in range(len(i['bids']))]) for i, r in zip(its, R['items']) if r['check']]
    win = [[head(i), state_text(d, r) + (' · check first' if r['check'] else '')] for i, r in zip(its, R['items']) if r['winner']]
    none = [f"{head(i)}: {state_text(d, r)}" for i, r in zip(its, R['items']) if r['state'] in ('nobids', 'none')]
    un = [head(i) for i, r in zip(its, R['items']) if r['state'] == 'untyped']
    still = []; back = []; slips = []
    for p in R['people']:
        if p['status'] == 'nothing' and not p['pays']: continue
        t = f"#{p['no']}" + (f" {p['name']}" if p['name'] else '')
        if p['balance'] > 0: still.append(f"{t}: {money(p['balance'])}" + (' left (part paid)' if p['status'] == 'part' else ''))
        if p['balance'] < 0: back.append(f"{t}: {money(-p['balance'])}")
        li = [[head(its[n]) + (' (check first)' if R['items'][n]['check'] else ''), money(a)] for n, a in p['won']] + [['Total', money(p['owed'])]]
        pay = [[('Given back' if x['amt'] < 0 else 'Paid') + ' Dec 29, 2026, ' + x['method'].title() + (f" (total was {money(x['due'])} then)" if x['due'] != p['owed'] else ''), money(abs(x['amt']))] for x in p['pays']]
        slips.append(dict(h=t, li=li, pay=pay, st=status_text(p)))
    return dict(status=status, dd=dd, chk=chk, win=win, none=none, un=un, still=still, back=back, slips=slips)

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox'])
    errors = []
    def context(w=390, when='2026-12-29T12:00:00', clock=True):
        c = b.new_context(viewport={'width': w, 'height': 844}, accept_downloads=True, timezone_id='America/Vancouver')
        c.route('**/*', lambda r: r.fulfill(body=html, content_type='text/html') if r.request.url.startswith(URL) else r.abort())
        if clock: c.clock.install(time=when + '-07:00')
        return c
    def page(c):
        p = c.new_page(); p.on('pageerror', lambda e: errors.append(str(e))); p.on('dialog', lambda d: d.accept()); p.goto(URL); return p
    data = lambda p: p.evaluate('LBD.data()')
    def wait(p): p.clock.run_for(400)
    def click(p, s): wait(p); p.click(s)
    def put(p, d): p.evaluate('([k,v])=>{localStorage.setItem(k,v);dispatchEvent(new StorageEvent("storage",{key:k}))}', [KEY, json.dumps(d)])

    # A. random calculation and on-screen text
    c = context(); p = page(c); rng = random.Random(7)
    cases = [rcase(rng) for _ in range(5000)]
    got = p.evaluate('cs=>cs.map(c=>LBD.compute(c))', cases)
    bad = [(i, norm_app(g), ref.compute(x)) for i, (x, g) in enumerate(zip(cases, got)) if json.loads(json.dumps(ref.compute(x))) != norm_app(g)]
    check('random compute 5000', not bad, bad[:1])
    cnt = {}
    for x in cases:
        for r in ref.compute(x)['items']:
            for y in r['reasons'] + [r['state']]: cnt[y] = cnt.get(y, 0) + 1
    print('case coverage', cnt)
    nbad = []
    for i in range(300):
        put(p, cases[i]); g = p.evaluate(READ); e = expected_ui(cases[i])
        diff = {k: (g[k], e[k]) for k in e if g[k] != e[k]}
        if diff: nbad.append((i, diff))
    check('UI text on 300 random cases', not nbad, nbad[:1])
    c.close()

    # 1. sample data
    c = context(); p = page(c)
    check('sample shown', p.is_visible('#sample') and len(data(p)['items']) == 4)
    p.reload(); check('sample stays after reload', p.is_visible('#sample'))
    click(p, '#clearsample'); d = data(p); check('clear sample', not p.is_visible('#sample') and not d['items'] and not d['bidders'] and not d['payments'])
    click(p, '#undobtn'); check('undo clear', len(data(p)['items']) == 4)
    # edit a sample item with same values: action marks it own, with its bidders
    p.click('#itemsbox summary'); click(p, '[data-edit=s1]'); click(p, '#itemsave'); d = data(p)
    check('same-value save makes it own', not d['items'][0]['sample'] and not any(x['sample'] for x in d['bidders']), d)
    click(p, '#clearsample'); d = data(p)
    check('clear keeps edited item and its bidders', [i['id'] for i in d['items']] == ['s1'] and sorted(x['no'] for x in d['bidders']) == [901, 902, 903] and not d['payments'])
    c.close()
    c = context(); p = page(c)
    p.fill('#b-num', '1-5'); click(p, '#bidsave'); d = data(p)
    check('own add removes untouched sample', not d['items'] and [x['no'] for x in d['bidders']] == [1, 2, 3, 4, 5] and not d['payments'])
    click(p, '#undobtn'); check('undo restores sample', len(data(p)['items']) == 4 and len(data(p)['bidders']) == 3)
    c.close()

    # typing flow, keyboard
    c = context(); p = page(c); p.fill('#b-num', '1-20'); click(p, '#bidsave')
    p.click('#pastebox summary')
    p.fill('#paste', '1, Basket, 20, 5\n2,,3,4\nx\n3, Big, 1,000, 5\n1, Dup, 1, 1'); click(p, '#pasteadd'); t = p.inner_text('#pasteerr')
    check('paste errors by line, nothing added', all(f'Line {n}:' in t for n in (2, 3, 4, 5)) and 'Line 1:' not in t and not data(p)['items'], t)
    p.fill('#paste', 'x'); check('edit clears paste error', p.inner_text('#pasteerr') == '')
    p.fill('#paste', '1, Basket, 20, 5\n002\t<i>"Tom & Jo\'s"</i>, gift\t$1,000\t0\n3; Third; 0; 0'); click(p, '#pasteadd'); d = data(p)
    check('paste added', [(i['num'], i['start'], i['inc']) for i in d['items']] == [('1', 2000, 500), ('2', 100000, 0), ('3', 0, 0)], d['items'])
    check('html shown as text', '<i>"Tom & Jo\'s"</i>, gift' in p.inner_text('#results') and p.locator('#results i').count() == 0)
    for label, bad in [('neg', '-5'), ('huge', '1000000.01'), ('text', 'abc'), ('3dp', '1.005'), ('blank', '')]:
        p.fill('#i-num', '9'); p.fill('#i-name', 'n'); p.fill('#i-start', bad); p.fill('#i-inc', '1'); click(p, '#itemsave')
        check('item input rejected ' + label, 'Starting bid' in p.inner_text('#itemerr') and len(data(p)['items']) == 3)
    p.fill('#i-start', '5'); check('edit clears item error', p.inner_text('#itemerr') == '')
    p.fill('#i-num', '001'); click(p, '#itemsave'); check('duplicate number refused', 'already used' in p.inner_text('#itemerr'))
    for bad in ['0', '10000', 'a', '5-2', '1-600']:
        p.fill('#b-num', bad); click(p, '#bidsave'); check('bidder rejected ' + bad, p.inner_text('#biderr') != '' and len(data(p)['bidders']) == 20)
    wait(p); p.select_option('#itemsel', data(p)['items'][0]['id'])
    p.focus('#n0'); p.keyboard.press('Enter'); check('Enter on empty sheet records nothing', not data(p)['items'][0]['entered'])
    p.keyboard.type('4'); p.keyboard.press('Enter'); p.keyboard.type('2')
    check('half typed not stored', data(p)['items'][0]['bids'] == [] and 'typed but not saved' in p.inner_text('#status'))
    p.keyboard.type('0'); p.keyboard.press('Enter'); p.keyboard.type('7'); p.keyboard.press('Enter'); p.keyboard.type('25'); p.keyboard.press('Enter'); wait(p); p.keyboard.press('Enter'); d = data(p)
    check('keyboard entry saves and moves on', d['items'][0]['bids'] == [{'no': 4, 'amt': 2000}, {'no': 7, 'amt': 2500}] and p.input_value('#itemsel') == d['items'][1]['id'] and p.evaluate('document.activeElement.id') == 'n0', d['items'][0])
    wait(p); p.keyboard.press('Enter'); check('second Enter does not mark next as no bids', not data(p)['items'][1]['entered'])
    p.fill('#n0', '4'); click(p, '#savesheet'); check('half row refused', 'Line 1: amount' in p.inner_text('#sheeterr') and not data(p)['items'][1]['entered'])
    p.fill('#a0', '99999999'); check('typing clears sheet error', p.inner_text('#sheeterr') == ''); click(p, '#savesheet'); check('huge bid refused', 'amount must be' in p.inner_text('#sheeterr'))
    click(p, '#dropdraft'); click(p, '#savesheet'); check('empty save by button = no bids', data(p)['items'][1]['entered'] and data(p)['items'][1]['bids'] == [])
    # payment, changed bid shows difference
    click(p, '[data-pay="7"]'); click(p, '#paysave')  # quick save right after opening
    d = data(p); check('quick save after open works', len(d['payments']) == 1 and d['payments'][0]['amt'] == 2500)
    wait(p); p.select_option('#itemsel', d['items'][0]['id']); p.fill('#a1', '40'); click(p, '#savesheet')
    st = p.inner_text('.slip[data-no="7"]')
    check('paid then changed shows difference', 'Paid $25.00, still owes $15.00' in st and 'total was $25.00 then' in st, st)
    click(p, '[data-pay="7"]'); check('default = balance', p.input_value('#p-amt') == '15')
    p.fill('#p-date', '2027-01-05'); click(p, '#paysave'); check('future date refused', 'future' in p.inner_text('.payform') and len(data(p)['payments']) == 1)
    p.fill('#p-date', '1999-01-01'); click(p, '#paysave'); check('year below 2000 refused', '2000 to 2100' in p.inner_text('.payform'))
    p.fill('#p-date', '2026-12-28'); p.select_option('#p-method', 'check'); click(p, '#paysave'); d = data(p)
    check('backdated payment is its own amount', d['payments'][1]['amt'] == 1500 and d['payments'][1]['date'] == '2026-12-28' and 'Dec 28, 2026, Check' in p.inner_text('.slip[data-no="7"]') and '$15.00' in p.inner_text('.slip[data-no="7"]'))
    wait(p); p.select_option('#itemsel', d['items'][0]['id']); p.fill('#a1', '30'); click(p, '#savesheet')
    check('over-paid shown', 'Paid $10.00 more than the total' in p.inner_text('.slip[data-no="7"]'))
    click(p, '[data-pay="7"]'); click(p, '#paysave'); check('give back recorded', data(p)['payments'][2]['amt'] == -1000 and 'Paid in full' in p.inner_text('.slip[data-no="7"]'))
    # undo after new action
    wait(p); p.select_option('#itemsel', d['items'][0]['id']); p.fill('#a1', '35'); click(p, '#savesheet'); check('undo offered on replace', p.is_visible('#undo'))
    p.fill('#b-num', '50'); click(p, '#bidsave'); check('new action drops undo', not p.is_visible('#undo'))
    # delete bidder with payment blocked; delete item drops draft; delete bidder
    p.click('#biddersbox summary'); click(p, '[data-delbid="7"]'); check('bidder with payment kept', any(x['no'] == 7 for x in data(p)['bidders']) and 'payment record' in p.inner_text('#msg'))
    click(p, '[data-delbid="4"]'); check('deleted bidder lines skipped', 'number #4 is not on your list' in p.inner_text('#checkfirst'))
    click(p, '[data-addno="4"]'); check('add back from check list', any(x['no'] == 4 for x in data(p)['bidders']))
    d = data(p); third = d['items'][2]['id']; wait(p); p.select_option('#itemsel', third); p.fill('#n0', '4')
    if not p.is_visible('[data-delitem]'): p.click('#itemsbox summary')
    click(p, f'[data-delitem="{third}"]'); check('delete item drops its draft', 'not saved' not in p.inner_text('#status') and not p.locator('#dropdraft').is_visible() and len(data(p)['items']) == 2)
    c.close()

    # check mark
    c = context(); p = page(c)
    click(p, '[data-ok=s1]'); check('marked checked', 'Marked as checked' in p.inner_text('#checkfirst') and 'check first' not in p.inner_text('#results') and '1 item to check' not in p.inner_text('#status'))
    d = data(p); d['items'][0]['inc'] = 600; put(p, d); check('change drops checked mark', 'I checked the sheet' in p.inner_text('#checkfirst'))
    c.close()

    # 2. dates with mocked clock
    c = context(when='2026-12-31T23:59:30'); p = page(c)
    check('starts before midnight', data(p)['payments'][0]['date'] == '2026-12-31'); p.clock.run_for(60000); check('open past midnight: sample follows', data(p)['payments'][0]['date'] == '2027-01-01' and 'Jan 1, 2027' in p.inner_text('#slips'))
    click(p, '[data-pay="902"]'); check('default date is new day', p.input_value('#p-date') == '2027-01-01')
    p.fill('#p-date', '2026-12-31'); click(p, '#paysave'); check('yesterday accepted across year', data(p)['payments'][1]['date'] == '2026-12-31')
    with p.expect_download() as dl: click(p, '#export')
    f = TMP/'y.json'; dl.value.save_as(f); before = data(p); c.close()
    c = context(when='2027-01-02T09:00:00'); p = page(c); p.set_input_files('#file', str(f)); p.wait_for_function('LBD.data().payments.length==2')
    after = data(p); check('cross-year import keeps real date, sample follows', after['payments'][1] == before['payments'][1] and after['payments'][0]['date'] == '2027-01-02')
    c.close()
    for when in ['2027-01-02T10:00:00', '2027-01-31T23:00:00', '2028-02-29T08:00:00']:  # weekend, month end, leap day
        c = context(when=when); p = page(c); click(p, '[data-pay="902"]'); click(p, '#paysave'); check('pay on ' + when[:10], data(p)['payments'][-1]['date'] == when[:10], (data(p)['payments'], p.inner_text('#slips'), p.evaluate('new Date().toString()'))); c.close()

    # 5. export/import
    c = context(); p = page(c); p.fill('#b-num', '8'); p.fill('#b-name', '<img src=x onerror=1> & "q"'); click(p, '#bidsave'); before = data(p)
    with p.expect_download() as dl: click(p, '#export')
    f = TMP/'b.json'; dl.value.save_as(f); good = f.read_text()
    p.fill('#b-num', '9'); click(p, '#bidsave'); p.set_input_files('#file', str(f)); p.wait_for_function('LBD.data().bidders.length==1')
    check('round trip identical', data(p) == before); check('special chars as text', p.locator('#bidders img').count() == 0 and '<img src=x' in p.text_content('#bidders'))
    dd = json.loads(good)
    bads = {'trunc': good[:len(good)//2], 'junk': 'hello', 'other': '{"app":"emptyweek","version":1,"units":[]}', 'array': '[]', 'null': 'null',
            'extra': json.dumps({**dd, 'x': 1}), 'orphanpay': json.dumps({**dd, 'payments': [dict(id='q', no=55, amt=1, method='cash', date='2026-01-01', due=1, sample=False)]}),
            'dupbidder': json.dumps({**dd, 'bidders': dd['bidders']*2}), 'year': json.dumps({**dd, 'payments': [dict(id='q', no=8, amt=1, method='cash', date='1999-01-01', due=1, sample=False)]}), 'float': json.dumps({**dd, 'bidders': [dict(no=1.5, name='', sample=False)]})}
    for n, t in bads.items():
        g = TMP/(n + '.json'); g.write_text(t); p.evaluate('document.getElementById("iomsg").textContent=""'); p.set_input_files('#file', str(g)); p.wait_for_function('document.getElementById("iomsg").textContent!=""')
        check('reject ' + n, 'Nothing was changed' in p.inner_text('#iomsg') and data(p) == before)
    c.close()

    # 6. two tabs
    c = context(); a = page(c); a.fill('#b-num', '1-3'); click(a, '#bidsave'); a.fill('#i-num', '1'); a.fill('#i-name', 'A'); a.fill('#i-start', '1'); a.fill('#i-inc', '1'); click(a, '#itemsave')
    z = page(c); a.fill('#n0', '1'); a.fill('#a0', '5')
    z.fill('#n0', '2'); z.fill('#a0', '9'); click(z, '#savesheet'); click(a, '#savesheet')
    check('old tab draft cannot overwrite', data(z)['items'][0]['bids'] == [{'no': 2, 'amt': 900}] and 'another tab' in a.inner_text('#sheeterr'))
    z.fill('#b-num', '10'); click(z, '#bidsave'); a.fill('#b-num', '11'); click(a, '#bidsave')
    z.reload(); check('both tabs adds kept', [x['no'] for x in data(z)['bidders']] == [1, 2, 3, 10, 11])
    click(a, '[data-pay="2"]'); d = data(z); d['items'][0]['bids'][0]['amt'] = 1200; put(z, d); wait(a); a.evaluate('(k)=>dispatchEvent(new StorageEvent("storage",{key:k}))', KEY); click(a, '#paysave')
    check('payment refused when due changed', not data(a)['payments'] and 'amount due changed' in a.inner_text('.payform'))
    c.close()

    # storage failure
    c = context(); c.add_init_script('Storage.prototype.setItem=function(){throw new Error("full")}'); p = page(c); p.fill('#b-num', '5'); click(p, '#bidsave')
    check('save failure told', 'NOT SAVED' in p.inner_text('#savewarn') and any(x['no'] == 5 for x in data(p)['bidders']))
    c.close()

    # layout, targets, print
    c = context(); p = page(c)
    long = 'W'*60
    d = data(p); d['items'][1]['name'] = long; d['items'][0]['start'] = 10**8; d['items'][0]['bids'] = [dict(no=902, amt=10**8)]; d['bidders'][0]['name'] = 'M'*40; put(p, d)
    for s in ['#pastebox', '#itemsbox', '#biddersbox']: p.click(s + ' summary')
    click(p, '[data-pay="902"]') if p.locator('[data-pay="902"]').count() else click(p, '[data-pay="901"]')
    for w in (390, 1440):
        p.set_viewport_size({'width': w, 'height': 844})
        over = p.evaluate('w=>[...document.querySelectorAll("body *:not(.hp)")].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>w+.5||r.left<-.5)}).map(e=>e.tagName+" "+e.id+e.className).slice(0,5)', w)
        check(f'nothing outside {w}', not over and p.evaluate('document.documentElement.scrollWidth') <= w, over)
    p.set_viewport_size({'width': 390, 'height': 844})
    small = p.evaluate('[...document.querySelectorAll("button,summary,select,textarea,input:not([type=checkbox]):not([type=file]):not(.hp),label.check")].filter(e=>{const r=e.getBoundingClientRect();return r.height&&r.height<44}).map(e=>e.tagName+e.id)')
    check('targets 44px', not small, small)
    p.screenshot(path=str(TMP/'long-390.png'), full_page=True)
    p.emulate_media(media='print')
    for cls, n in (('p-slips p-one', 'one'), ('p-slips', 'many')):
        p.evaluate('c=>{document.body.className=c}', cls); p.set_viewport_size({'width': 720, 'height': 900})
        vis = p.evaluate('({slips:[...document.querySelectorAll(".slip")].filter(e=>e.offsetHeight).length,h1:!!document.querySelector("h1").offsetHeight,btn:[...document.querySelectorAll("button")].filter(e=>e.offsetHeight).length,clip:[...document.querySelectorAll(".slip *")].filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0).length,text:document.querySelector("#slips").innerText})')
        check('print ' + n, vis['slips'] == 2 and not vis['h1'] and not vis['btn'] and not vis['clip'] and 'M'*40 in vis['text'].replace('\n', '') and long in vis['text'].replace('\n', ''), vis)
        p.pdf(path=str(TMP/f'{n}.pdf'), format='Letter')
    # Print winners prints only the winners list; unsaved typing marks winners and slips as not final at once
    p.evaluate("()=>{document.body.className='';window.print=()=>{window.__cls=document.body.className}}")
    p.emulate_media(media='screen'); p.locator('#printwin').click()
    check('print winners uses its own layout', p.evaluate('window.__cls') == 'p-winners', p.evaluate('window.__cls'))
    p.emulate_media(media='print')
    vis = p.evaluate('[...document.querySelectorAll(".wrap>*")].filter(e=>e.offsetHeight).map(e=>e.id)')
    check('print winners shows only winners', vis == ['results'], vis)
    p.evaluate("document.body.className=''"); p.emulate_media(media='screen')
    drop = p.locator('#dropdraft'); was = drop.is_visible()
    p.locator('#a4').fill('9'); t = p.inner_text('#results') + p.inner_text('#checkout')
    check('typing shows Discard and Not final on winners and slips', not was and drop.is_visible() and 'typed but not saved' in p.inner_text('#winstate') and p.inner_text('#checkout').count('Not final') == p.locator('.slip').count(), t[:200])
    p.locator('#dropdraft').click(); check('discard hides it again', not p.locator('#dropdraft').is_visible())
    c.close()
    check('one per page really makes 2 pages', len(re.findall(rb'/Type\s*/Page[^s]', (TMP/'one.pdf').read_bytes())) == 2 and len(re.findall(rb'/Type\s*/Page[^s]', (TMP/'many.pdf').read_bytes())) == 1)
    check('no script errors', not errors, errors[:3])
    b.close()
print(f'{len(passed)} passed, {len(failed)} failed'); sys.exit(1 if failed else 0)
