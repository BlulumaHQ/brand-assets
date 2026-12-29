"""Regression: only an explicit "No answer" means nobody was reached. python3 test/test_noanswer.py"""
import json, datetime as dt, sys
from playwright.sync_api import sync_playwright
from harness import page_for

TODAY = dt.date.today()
def day(n): return (TODAY + dt.timedelta(days=n)).isoformat()
def nice(n): d = TODAY + dt.timedelta(days=n); return d.strftime('%a, %b ') + f'{d.day}, {d.year}'
KEY = 'on-behalf-of.v1'
results = []
def check(name, ok, extra=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {extra!r}'))

def call(i, at, next_, who='', case='', said='', asked=(), follow=''):
    return {'id': f'c{i}', 'seq': i + 1, 'aid': 'a1', 'kind': 'call', 'at': at + 'T10:00', 'who': who, 'caseNo': case,
            'said': said, 'asked': list(asked), 'sent': [], 'next': next_, 'follow': follow}
def state(calls, status='them', **extra):
    return dict({'v': 1, 'seq': 50, 'certTotal': None, 'certs': [], 'calls': calls, 'accounts': [
        {'id': 'a1', 'seq': 1, 'company': 'Test Bank', 'status': status, 'charging': False}]}, **extra)
def put(p, s):
    p.evaluate('([k,v])=>{localStorage.clear();localStorage.setItem(k,v)}', [KEY, json.dumps(s)]); p.reload()
def stored(p): return json.loads(p.evaluate('k=>localStorage.getItem(k)', KEY))
def open_call(p): p.locator('[data-act=open][data-id=a1]').first.click()
def save(p): p.locator('#callForm button.go').click()
def is_open(p): return p.evaluate("document.getElementById('callDlg').open")
def download(p, sel):
    with p.expect_download() as d: p.locator(sel).click()
    return open(d.value.path(), encoding='utf-8-sig', newline='').read()
BASE = [call(1, day(-9), 'them', who='Ann', said='Old words', follow=day(-2))]

with sync_playwright() as pw:
    b = pw.chromium.launch(); ctx, p = page_for(b)

    # 1 said only + No change is a real call, everywhere
    put(p, state(BASE, na=1)); open_call(p)
    p.fill('#kSaid', 'Freeze is lifted'); p.select_option('#kNext', 'none'); save(p)
    main = p.inner_text('#next')
    check('screen: last talked to is today', f'name not noted {nice(0)}' in main, main)
    check('screen: not shown as no answer', 'no answer' not in main, main)
    check('screen: overdue account still first', 'was due 2 days ago' in main, main)
    open_call(p)
    br = p.inner_text('#brief'); hi = p.inner_text('#history')
    check('brief: what they said is the new text', 'Freeze is lifted' in br.split('Still to send')[0] and 'Old words' not in br and 'no answer' not in br, br)
    check('history: not tried/no answer', 'no answer' not in hi.lower(), hi)
    p.locator('#callDlg [data-act=close]').click()
    acc = download(p, '[data-act=csvA]'); log = download(p, '[data-act=csvC]')
    check('csv accounts: last call today, tried empty', f'"{day(0)} ' in acc and f'"{day(0)} ' in acc.split('\r\n')[1] and acc.split('\r\n')[1].split(',')[11] == '""', acc)
    check('csv log: keeps text, not no answer', 'Freeze is lifted' in log and 'no answer' not in log, log)
    pr = p.evaluate('window.__calc.summaryHtml()')
    check('print: last call today', f'Last call: {nice(0)}' in pr and 'no answer' not in pr, pr)

    # 2 explicit No answer: overdue account stays, last talk kept
    put(p, state(BASE, na=1)); open_call(p)
    check('select has a No answer option', p.locator('#kNext option[value=noanswer]').count() == 1)
    if p.locator('#kNext option[value=noanswer]').count():
        p.select_option('#kNext', 'noanswer'); save(p)
        main = p.inner_text('#next')
        check('no answer: saved with nothing else filled', not is_open(p) and stored(p)['calls'][-1]['next'] == 'noanswer', main)
        check('no answer: overdue account does not disappear', 'Test Bank' in main and 'was due 2 days ago' in main, main)
        check('no answer: last talk kept, tried shown', f'Ann {nice(-9)}' in main and f'{nice(0)}, no answer' in main, main)
        check('no answer: status unchanged', stored(p)['accounts'][0]['status'] == 'them')
        log = download(p, '[data-act=csvC]')
        check('no answer: csv says no answer', '"no answer"' in log, log)
        # with text and a name: still no answer, text kept
        open_call(p); p.fill('#kSaid', 'Voicemail full'); p.fill('#kWho', 'Recording'); p.select_option('#kNext', 'noanswer'); save(p)
        open_call(p); br = p.inner_text('#brief'); hi = p.inner_text('#history')
        check('no answer with text: text and name kept', 'Voicemail full' in br and 'Recording' in br and 'Recording' in hi and 'Old words' in br, br + hi)
        p.locator('#callDlg [data-act=close]').click()
        # draft survives backup and import as No answer
        open_call(p); p.select_option('#kNext', 'noanswer'); p.locator('#callDlg [data-act=close]').click()
        bk = download(p, 'button.quiet[data-act=backup]')
        p.evaluate('localStorage.clear()'); p.reload()
        p.set_input_files('#file', files=[{'name': 'b.json', 'mimeType': 'application/json', 'buffer': bk.encode()}])
        p.locator('[data-act=importDo]').click()
        open_call(p)
        check('import: No answer draft stays No answer', p.input_value('#kNext') == 'noanswer', p.input_value('#kNext'))
        p.locator('#callDlg [data-act=close]').click()
        check('import: stored no answer stays', [c['next'] for c in stored(p)['calls']][-2:] == ['noanswer', 'noanswer'])

    # 3 nothing chosen, nothing filled: ask
    for status in ('them', 'closed'):
        for nxt in (None, 'none'):
            put(p, state(BASE, status=status, na=1)); open_call(p)
            if nxt: p.select_option('#kNext', nxt)
            save(p)
            check(f'blank {status}/{nxt}: asks, saves nothing', is_open(p) and len(stored(p)['calls']) == 1 and 'No answer' in p.inner_text('#callErr'), p.inner_text('#callErr') if is_open(p) else stored(p)['calls'])

    # 4 old saves and backups (no marker)
    old = state(BASE + [call(2, day(-3), 'none', said='Old no-change text')])
    blank = state(BASE + [call(2, day(-3), 'none')])
    put(p, old); main = p.inner_text('#next')
    check('old save with text: counts as last call', f'name not noted {nice(-3)}' in main and 'no answer' not in main, main)
    put(p, blank); main = p.inner_text('#next')
    check('old blank save: still no answer, last talk kept', f'Ann {nice(-9)}' in main and f'{nice(-3)}, no answer' in main, main)
    for label, s, want in (('text', old, f'name not noted {nice(-3)}'), ('blank', blank, f'{nice(-3)}, no answer')):
        p.evaluate('localStorage.clear()'); p.reload()
        p.set_input_files('#file', files=[{'name': 'o.json', 'mimeType': 'application/json', 'buffer': json.dumps(s).encode()}])
        p.locator('[data-act=importDo]').click()
        main = p.inner_text('#next'); p.reload()
        check(f'old backup ({label}): read right, same after reload', want in main and want in p.inner_text('#next'), main)
        if label == 'text': check('old backup: text not lost', stored(p)['calls'][-1]['said'] == 'Old no-change text')

    # 5 a new No change with only a date is not re-read as no answer after reload
    put(p, state(BASE, na=1)); open_call(p); p.fill('#kFollow', day(3)); p.select_option('#kNext', 'none'); save(p); p.reload()
    check('new No change stays No change after reload', stored(p)['calls'][-1]['next'] == 'none' and 'no answer' not in p.inner_text('#lists'), p.inner_text('#lists'))
    # same, starting from an old save that gets rewritten by the new app
    put(p, state(BASE)); open_call(p); p.fill('#kFollow', day(3)); p.select_option('#kNext', 'none'); save(p); p.reload()
    check('old save then new No change stays No change', 'no answer' not in p.inner_text('#lists'), p.inner_text('#lists'))
    check('no console errors', not p.errors, p.errors)
    b.close()
print(f'{sum(results)}/{len(results)} passed'); sys.exit(0 if all(results) else 1)
