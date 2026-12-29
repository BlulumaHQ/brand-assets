"""Regressions from review round 2. python3 test/regress2_test.py"""
import pathlib, tempfile, sys
exec(pathlib.Path(__file__).with_name('browser_test.py').read_text().split('with sync_playwright() as p:')[0])
with sync_playwright() as p:
    br = p.chromium.launch(args=['--no-sandbox'])
    def new(ctx=None, size=(390, 844)):
        c = ctx or br.new_context(viewport={'width': size[0], 'height': size[1]}, accept_downloads=True)
        pg = c.new_page(); pg.errors = []; pg.on('pageerror', lambda e: pg.errors.append(str(e))); pg.goto(PAGE.as_uri()); return pg
    def add(pg, *files): pg.set_input_files('#files', list(files)); pg.wait_for_timeout(250)
    def dl(pg, label):
        with pg.expect_download() as d: pg.get_by_role('button', name=label).click()
        return pathlib.Path(d.value.path()).read_text(encoding='utf-8-sig')
    def pair(a, b):
        pg = new(); add(pg, f('a.xmp', xmp(a)), f('b.xmp', xmp(b))); pg.select_option('#selA', label='a.xmp'); pg.select_option('#selB', label='b.xmp'); return pg
    def row(pg, title, side):
        r = pg.locator('#cmp .diff', has=pg.locator('h3', has_text=title)).first
        return r.locator('.vals > div').nth(side).text_content()
    def card(pg, name): return pg.locator('#touch .card', has=pg.locator('h3', has_text=name)).first.text_content()
    # 1 names
    pg = new()
    names = 'Exposure Contrast Highlights Shadows Whites Blacks Clarity'.split()
    names = names + [n + '2012' for n in names] + [a + c for a in ('ToneCurve', 'ToneCurvePV2012') for c in ('', 'Red', 'Green', 'Blue')] + ['ToneCurveName', 'ToneCurveName2012']
    names += 'Temperature Tint IncrementalTemperature IncrementalTint TemperatureOffset TintOffset WhiteBalance WhiteBalanceMode Look CameraProfile ProcessVersion ProcessVersion2012 MaskGroupBasedCorrections Masks ConvertToGrayscale BlackAndWhite BlackandWhite Version CameraRawVersion PresetType Zed Zed2012 tint LinearGradients Vibrance GrainAmount'.split()
    got = pg.evaluate("ns=>{const src=document.querySelector('script').textContent.split('/*ENGINE-START*/')[1].split('/*ENGINE-END*/')[0];const E=new Function(src+';return E')();return ns.map(E.label)}", names)
    low = [x.lower() for x in got]
    check('labels unique', len(set(low)) == len(low), sorted({x for x in low if low.count(x) > 1}))
    q = pair('crs:Exposure="+0.50" crs:Contrast="25"', 'crs:Exposure2012="+0.50" crs:Contrast2012="25"')
    titles = q.locator('#cmp h3').all_text_contents()
    check('row titles unique', len(set(titles)) == len(titles) and 'Contrast (old process)' in titles, titles)
    q.context.close(); q = pair('crs:Contrast="25"', 'crs:Contrast2012="25"'); q.locator('#touch summary').first.click(); q.wait_for_timeout(100)
    for where, t in (('rows', q.locator('#cmp').text_content()), ('near', q.locator('#near').text_content()), ('every', q.locator('#touch').text_content()), ('txt', dl(q, 'Download text'))):
        check('old process named in ' + where, 'Contrast (old process)' in t, t[:300])
    # 2 group numbers
    q = new(); add(q, f('b03.xmp', xmp('crs:Vibrance="1"')), f('a1.xmp', xmp()), f('a2.xmp', xmp()), f('a3.xmp', xmp()), f('z1.xmp', xmp('crs:Exposure2012="0"')), f('z2.xmp', xmp('crs:Exposure2012="0"')), f('c1.xmp', xmp('crs:Tint="4"')), f('c2.xmp', xmp('crs:Tint="4"')))
    cards = q.locator('#groups .card').all_text_contents()
    csv = dl(q, 'Download CSV'); t = dl(q, 'Download text')
    check('screen group 3', 'Group 3: 2 files' in cards[2] and 'c1.xmp' in cards[2], cards)
    check('csv numbers', '"3","c1.xmp"' in csv and '"single","b03.xmp"' in csv and '"1","a1.xmp"' in csv, csv)
    check('txt numbers', 'group 3 | c1.xmp' in t and 'single | b03.xmp' in t and 'Group 3: c1.xmp = c2.xmp' in t, t)
    # nested wording
    check('nested said', 'nested inside a Look or a mask' in q.locator('#groups').text_content())
    # sample Keep ticks: explain first
    q = new(); q.locator('input[data-id=sample0]').check(); q.wait_for_timeout(1200); add(q, f('a.xmp', xmp()))
    check('load asks', q.locator('#dlg[open]').count() == 1 and 'Keep' in q.locator('#dlg').inner_text() and q.locator('#touch .card').count() == 6)
    q.wait_for_timeout(400); q.click('#dno'); check('cancel keeps tick', q.locator('input[data-id=sample0]').is_checked() and 'Nothing loaded' in q.locator('#msg').text_content())
    add(q, f('a.xmp', xmp())); q.wait_for_timeout(1300); q.click('#dyes'); q.wait_for_timeout(200)
    check('yes loads', q.locator('#touch .card').count() == 1); q.click('#undo'); check('undo brings tick', q.locator('input[data-id=sample0]').is_checked())
    for gap in (350, 600, 900):
        q = new(); q.locator('input[data-id=sample0]').check(); q.wait_for_timeout(1200)
        b = q.get_by_role('button', name='Clear sample data').bounding_box(); x, y = b['x'] + 20, b['y'] + 20
        q.mouse.click(x, y); q.wait_for_timeout(gap); q.mouse.click(x, y); q.wait_for_timeout(100)
        check('clear asks %d' % gap, q.locator('#touch .card').count() == 6); q.context.close()
    # too many near pairs
    q = new(); add(q, *[f('n%02d.xmp' % i, xmp('crs:Tint="%d"' % i)) for i in range(30)])
    t = dl(q, 'Download text'); listed = t.split('Near pairs:\n')[1].count(' / ')
    check('txt caps', listed == 200 and '235 more near pairs are not listed' in t, listed)
    check('summary says', '235 more are not listed' in q.locator('#summary').text_content(), q.locator('#summary').text_content())
    br.close()
print('passed %d failed %d' % (ok, fail)); sys.exit(1 if fail else 0)
