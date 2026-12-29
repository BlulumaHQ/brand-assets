"""python3 test/browser_test.py  (390x844 phone, Chromium)."""
import pathlib, json, sys, tempfile
from playwright.sync_api import sync_playwright
APP = pathlib.Path(__file__).resolve().parent.parent / 'app.html'
TMP = pathlib.Path(tempfile.mkdtemp())
PAGE = TMP / 'p.html'
PAGE.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body>' + APP.read_text() + '</body></html>')
ok = fail = 0
def check(name, cond, info=''):
    global ok, fail
    if cond: ok += 1
    else: fail += 1; print('FAIL', name, info)
def xmp(extra='crs:Exposure2012="+1"', head='crs:PresetType="Normal"'):
    return '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/" %s %s/></rdf:RDF></x:xmpmeta>' % (head, extra)
def f(name, body): return {'name': name, 'mimeType': 'application/octet-stream', 'buffer': body if isinstance(body, bytes) else body.encode()}
with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox'])
    def new(init=None, ctx=None, clock=None):
        c = ctx or br.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True, has_touch=False)
        pg = c.new_page(); pg.errors = []
        pg.on('pageerror', lambda e: pg.errors.append(str(e))); pg.on('console', lambda m: m.type == 'error' and pg.errors.append(m.text))
        if init: pg.add_init_script(init)
        if clock: pg.clock.install(time=clock)
        pg.goto(PAGE.as_uri()); return pg
    def add(pg, *files, wait=250):
        pg.set_input_files('#files', list(files)); pg.wait_for_timeout(wait)
    def n(pg): return pg.locator('#touch .card').count()
    def txt(pg, sel='body'): return pg.locator(sel).inner_text()
    def dl(pg, label):
        with pg.expect_download() as d: pg.get_by_role('button', name=label).click()
        return d.value.suggested_filename, pathlib.Path(d.value.path()).read_text(encoding='utf-8-sig')
    def dbl(pg, loc, gap):
        loc.scroll_into_view_if_needed(); b = loc.bounding_box(); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
        pg.mouse.click(x, y); pg.wait_for_timeout(gap); pg.mouse.click(x, y); pg.wait_for_timeout(150)
    # main flow with samples
    pg = new()
    s = txt(pg, '#summary')
    check('sample summary', 'Sample: 6 presets, 5 different sets' in s and 'Warm v2.xmp = Warm v2 FINAL.xmp' in s, s)
    check('counts', '2 replace exposure. 4 replace white balance.' in s, s)
    check('answer on first screen', pg.locator('#summary').bounding_box()['y'] < 700, pg.locator('#summary').bounding_box())
    check('near pair default compare', 'Temperature (+200 from A to B)' in txt(pg, '#cmp'), txt(pg, '#cmp')[:200])
    pg.select_option('#selB', label='Warm portrait.xmp'); t = txt(pg, '#cmp')
    check('absent text', "not in this preset (your photo's own value is left alone)" in t and 'Exposure' in t, t[:300])
    check('one h1', pg.locator('h1').count() == 1)
    pg.locator('input[data-id=sample0]').check(); name, csv = dl(pg, 'Download CSV')
    check('csv keep', '"1","Warm v2.xmp","Warm v2","Warm v2 FINAL.xmp","yes","no","yes","sample"' in csv, csv)
    check('txt', 'Warm v2.xmp = Warm v2 FINAL.xmp' in dl(pg, 'Download text')[1])
    pg.reload(); check('samples stay after reload', n(pg) == 6 and pg.locator('input[data-id=sample0]').is_checked())
    # clear samples: double taps, banner gone, undo
    for gap in (350, 600, 900):
        q = new(); dbl(q, q.get_by_role('button', name='Clear sample data'), gap)
        check('clear sample dbl %d' % gap, n(q) == 0 and q.locator('#samplebar').is_hidden() and q.locator('#dlg[open]').count() == 0 and txt(q, '#summary').startswith('No presets'))
        q.click('#undo'); check('one undo restores samples %d' % gap, n(q) == 6 and q.locator('#undo').is_disabled()); q.context.close()
    q = new(); q.get_by_role('button', name='Clear sample data').click(); q.reload(); check('cleared stays cleared', n(q) == 0); q.context.close()
    q = new(); add(q, f('a.xmp', xmp())); check('real load removes samples', n(q) == 1 and q.locator('#samplebar').is_hidden() and 'Sample' not in txt(q, '#summary'))
    # remove / clear all double taps
    for gap in (350, 600, 900):
        q = new(); add(q, *[f('p%d.xmp' % i, xmp('crs:Tint="%d"' % i)) for i in range(4)])
        dbl(q, q.get_by_role('button', name='Remove p0.xmp from list'), gap); check('remove dbl %d' % gap, n(q) == 3, n(q))
        dbl(q, q.get_by_role('button', name='Remove all from this list'), gap)
        check('clear-all dbl opens, no confirm %d' % gap, q.locator('#dlg[open]').count() == 1 and n(q) == 3, n(q))
        q.wait_for_timeout(1300); dbl(q, q.locator('#dyes'), gap); check('confirm dbl %d' % gap, n(q) == 0)
        q.click('#undo'); check('undo clear all %d' % gap, n(q) == 3)
        kb = q.locator('input[data-act=keep]').first; dbl(q, kb, gap); check('keep dbl stays ticked %d' % gap, q.locator('input[data-act=keep]').first.is_checked()); q.context.close()
    # 20 changes, 20 undos
    q = new()
    for i in range(20): add(q, f('s%02d.xmp' % i, xmp('crs:Tint="%d"' % i)), wait=60)
    check('20 adds', n(q) == 20, n(q))
    for i in range(20): q.click('#undo')
    check('20 undos back to samples', n(q) == 6 and q.locator('#samplebar').is_visible(), n(q))
    # different buttons quickly are not swallowed
    q = new(); add(q, f('a.xmp', xmp()), f('b.xmp', xmp('crs:Tint="3"')))
    q.get_by_role('button', name='Remove a.xmp from list').click(); q.locator('input[data-act=keep]').first.click()
    check('quick different actions', n(q) == 1 and q.locator('input[data-act=keep]').first.is_checked())
    # bad input
    q = new(); photo = xmp('crs:Exposure2012="1" xmlns:tiff="http://ns.adobe.com/tiff/1.0/" tiff:Make="X"', head='')
    add(q, f('broken.xmp', '<x:xmpmeta'), f('side.xmp', photo), f('dt.xmp', '<!DOCTYPE a [<!ENTITY x "y">]><a>&x;</a>'), f('old.lrtemplate', 's={}'), f('l.cube', 'LUT'), f('m.dng', 'II'), f('e.xmp', ''), f('n.xmp', xmp(head='')), f('bin.xmp', b'\xc3\x28'), f('big.xmp', 'a' * 2000001))
    t = txt(q, '#msg')
    for want in ('broken.xmp: Broken XML', 'side.xmp: This is a photo sidecar', 'dt.xmp: Refused', 'old.lrtemplate: Not supported', 'l.cube: Not supported', 'm.dng: Not supported', 'e.xmp: Broken', 'n.xmp: Not a preset', 'bin.xmp: Could not read', 'big.xmp: Too large'): check(want, want in t, t)
    check('samples remain after bad', n(q) == 6)
    add(q, f('a.xmp', xmp())); add(q, f('a.xmp', xmp())); check('same file twice', n(q) == 1 and 'already loaded' in txt(q, '#msg'))
    add(q, f('a.xmp', xmp('crs:Tint="2"'))); check('same name', n(q) == 2 and q.locator('#touch h3', has_text='a.xmp (2)').count() == 1)
    add(q, f('a.xmp', xmp('crs:Tint="2"'))); check('same name copy again skipped', n(q) == 2)
    add(q, f('u16.xmp', '\ufeff'.encode('utf-16-le') + xmp('crs:Tint="9"').encode('utf-16-le'))); check('utf16', n(q) == 3)
    add(q, f('=cmd <img>.xmp', xmp('crs:Zed="1" crs:__proto__="5"')))
    check('unknown names listed', 'Not recognised (raw names): Zed, __proto__' in txt(q, '#touch'), txt(q, '#touch')[-600:])
    check('no html injection', q.locator('#touch img').count() == 0)
    check('csv formula', '"\'=cmd <img>.xmp"' in dl(q, 'Download CSV')[1])
    # 500 files
    q = new(); add(q, *[f('f%03d.xmp' % i, xmp('crs:Tint="%d" crs:Contrast2012="%d"' % (i % 50, i))) for i in range(501)], wait=100)
    q.wait_for_function("document.querySelectorAll('#touch .card').length==500", timeout=60000)
    check('500 limit', 'limit is 500' in txt(q, '#msg')); q.reload(); check('500 persisted', n(q) == 500 and q.locator('#warn').is_hidden())
    check('500 no sideways', q.evaluate('document.documentElement.scrollWidth') <= 390)
    # export / import
    q = new(); add(q, f('a.xmp', xmp()), f('b.xmp', xmp()), f('c.xmp', xmp('crs:Tint="1"'))); q.locator('input[data-act=keep]').first.check()
    before = txt(q, 'main'); bk = dl(q, 'Download backup (JSON)')[1]
    r = new(); r.set_input_files('#restore', [f('k.json', '{"app":"which-warm","data":{"files":1}}')]); r.wait_for_timeout(200); check('bad json', 'Nothing changed' in txt(r, '#msg') and n(r) == 6)
    r.set_input_files('#restore', [f('k.json', 'nope{')]); r.wait_for_timeout(200); check('bad json 2', n(r) == 6 and r.locator('#dlg[open]').count() == 0)
    r.set_input_files('#restore', [f('k.json', bk)]); r.wait_for_timeout(1400); check('confirm says replace', 'Replace the 6' in txt(r, '#dlg')); r.click('#dyes'); r.wait_for_timeout(200)
    check('roundtrip identical', txt(r, 'main') == before); r.click('#undo'); check('undo restore', n(r) == 6)
    # storage full / off / broken
    for label, js in (('full', "Storage.prototype.setItem=function(){throw new DOMException('q','QuotaExceededError')}"), ('off', "Object.defineProperty(window,'localStorage',{get(){throw new Error('off')}})")):
        q = new(init=js); add(q, f('a.xmp', xmp())); add(q, f('b.xmp', xmp('crs:Tint="1"')))
        check('storage ' + label, n(q) == 2 and q.locator('#warn').is_visible() and not q.errors, (n(q), q.errors))
    q = new(); add(q, f('a.xmp', xmp()))
    q.evaluate("()=>{Storage.prototype.setItem=function(){throw new Error('full')}}"); add(q, f('b.xmp', xmp('crs:Tint="1"'))); add(q, f('c.xmp', xmp('crs:Tint="2"')))
    check('full after good save keeps new', n(q) == 3 and q.locator('#warn').is_visible(), n(q))
    c = br.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True); q = new(ctx=c); q.evaluate("localStorage.setItem('which-warm:v1','{bad')"); q.reload()
    add(q, f('a.xmp', xmp())); check('broken kept', q.locator('#broken').is_visible() and q.evaluate("localStorage.getItem('which-warm:v1')") == '{bad' and n(q) == 1)
    check('broken download', dl(q, 'Download the broken save')[1] == '{bad')
    q.get_by_role('button', name='Discard broken save').click(); q.wait_for_timeout(1300); q.click('#dyes'); q.reload(); check('discarded', n(q) == 1 and q.locator('#broken').is_hidden())
    # two tabs
    c = br.new_context(viewport={'width': 390, 'height': 844}); a = new(ctx=c); b = new(ctx=c)
    add(a, f('a.xmp', xmp())); b.wait_for_timeout(200); check('tab b follows', n(b) == 1)
    add(b, f('b.xmp', xmp('crs:Tint="1"'))); a.wait_for_timeout(200); check('both kept', n(a) == 2 and n(b) == 2)
    a.click('#undo') if a.locator('#undo').is_enabled() else None; check('old tab cannot undo over newer', n(b) == 2)
    # midnight and new year: only export names depend on the date
    q = new(clock='2026-12-31T23:59:50'); check('before midnight', '2026-12-31' in dl(q, 'Download CSV')[0]); q.clock.run_for(20000); check('new year', '2027-01-01' in dl(q, 'Download CSV')[0])
    # layout, keyboard, form
    q = new(); check('form', q.locator('form[data-signup][data-ok="Thanks. We got it."] input[name=consent][required]').count() == 1)
    check('form submit not blocked', q.evaluate("(()=>{const f=document.querySelector('form[data-signup]');f.email.value='a@b.co';f.consent.checked=true;let r;f.addEventListener('submit',e=>{r=!e.defaultPrevented;e.preventDefault()});f.querySelector('button').click();return r})()"))
    q.locator('[data-act=clearsample]').focus(); q.keyboard.press('Enter'); check('keyboard', n(q) == 0)
    for w, h in ((390, 844), (1440, 900)):
        q = new(); q.set_viewport_size({'width': w, 'height': h}); q.locator('details summary').first.click()
        add(q, f('x' * 200 + '.xmp', xmp('crs:' + 'Long' * 60 + '="' + 'v' * 400 + '"')), f('y.xmp', xmp()))
        q.locator('#touch summary').first.click()
        check('no sideways %d' % w, q.evaluate('document.documentElement.scrollWidth') <= w, q.evaluate('document.documentElement.scrollWidth'))
        check('no errors %d' % w, not q.errors, q.errors)
        check('tap height %d' % w, q.evaluate("[...document.querySelectorAll('button,select,.filebtn,summary,label.check')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<44).length") == 0)
    br.close()
print('passed %d failed %d' % (ok, fail)); sys.exit(1 if fail else 0)
