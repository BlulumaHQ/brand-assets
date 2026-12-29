"""Regressions from the last review. python3 test/regress_test.py"""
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
    wb = 'crs:WhiteBalance="Custom" crs:Temperature="5900" crs:Tint="8"'
    for mode in ('As Shot', 'Auto'):
        q = pair(wb, 'crs:WhiteBalance="%s"' % mode)
        for k in ('Temperature', 'Tint'):
            t = row(q, k, 1); check('%s %s row' % (mode, k), 'set by the white balance mode (%s)' % mode in t and 'left alone' not in t, t)
        q.context.close()
    q = pair('crs:Exposure2012="1" crs:Contrast2012="5" crs:Vibrance="3"', 'crs:AutoTone="True"')
    for k in ('Exposure', 'Contrast', 'Vibrance'):
        t = row(q, k, 1); check('autotone %s row' % k, 'may be recalculated by Auto Tone' in t and 'left alone' not in t, t)
    check('autotone card', 'Exposure may be recalculated by Auto Tone' in card(q, 'b.xmp') and 'Replaces' not in card(q, 'b.xmp'), card(q, 'b.xmp'))
    check('autotone csv', 'may be recalculated by Auto Tone' in dl(q, 'Download CSV'))
    check('autotone txt', 'may be recalculated by Auto Tone' in dl(q, 'Download text'))
    check('autotone summary', 'may change exposure' in q.locator('#summary').text_content(), q.locator('#summary').text_content())
    q = pair('crs:Exposure2012="1"', 'crs:ProcessVersion="5.0" crs:Exposure="0.35"')
    check('old exposure', 'may' in row(q, 'Exposure', 1) and 'left alone' not in row(q, 'Exposure', 1))
    q = pair('crs:Saturation="3" crs:ToneCurveName2012="Linear"', 'crs:ConvertToGrayscale="True"')
    check('bw', 'may be changed by black and white' in row(q, 'Saturation', 1), row(q, 'Saturation', 1))
    check('lay sentence', 'We read what is written in the file. We have not checked it inside Lightroom, so try the preset on a copy first.' in q.locator('header').inner_text())
    mk = lambda i: 'crs:Tint="1"><crs:MaskGroupBasedCorrections><rdf:Seq><rdf:li rdf:parseType="Resource"><crs:CorrectionSyncID>%s</crs:CorrectionSyncID><crs:LocalExposure2012>0.2</crs:LocalExposure2012></rdf:li></rdf:Seq></crs:MaskGroupBasedCorrections></rdf:Description></rdf:RDF></x:xmpmeta>' % i
    body = lambda i: xmp('X').split('X/>')[0] + mk(i)
    q = new(); add(q, f('m1.xmp', body('AAA')), f('m2.xmp', body('BBB')))
    check('mask id same', '1 different set of' in q.locator('#summary').text_content() and 'CorrectionSyncID' in q.locator('#groups').text_content(), q.locator('main').text_content()[:300])
    q = new(); add(q, f('n.xmp', xmp()), f('prof.xmp', xmp(head='crs:PresetType="Look"')))
    check('profile labelled', 'profile, not a regular preset' in card(q, 'prof.xmp'))
    check('profile not concluded', '1 preset, 1 different set' in q.locator('#summary').text_content() and '1 profile file' in q.locator('#summary').text_content() and q.locator('#near .card').count() == 0, q.locator('#summary').text_content())
    # dialog at 400 ms; slow double taps never confirm
    for which in ('#dno', '#dyes'):
        for size in ((390, 844), (1440, 900)):
            q = new(size=size); add(q, f('a.xmp', xmp())); q.get_by_role('button', name='Remove all from this list').click()
            q.wait_for_timeout(420); q.click(which); q.wait_for_timeout(100)
            check('dialog 400 %s %d' % (which, size[0]), q.locator('#dlg[open]').count() == 0 and q.locator('#touch .card').count() == (1 if which == '#dno' else 0)); q.context.close()
    for gap in (350, 600, 900):
        q = new(); add(q, f('a.xmp', xmp()))
        # put the opener exactly where the Yes button will appear
        b = q.get_by_role('button', name='Remove all from this list')
        b.click(); y = q.locator('#dyes').bounding_box(); q.wait_for_timeout(450); q.click('#dno')
        b.evaluate("(e,y)=>{e.style.position='fixed';e.style.left=y.x+'px';e.style.top=y.y+'px';e.style.zIndex=9}", y); q.wait_for_timeout(1200)
        x, yy = y['x'] + y['width'] / 2, y['y'] + y['height'] / 2
        q.mouse.click(x, yy); q.wait_for_timeout(gap); q.mouse.click(x, yy); q.wait_for_timeout(100)
        check('slow double on same spot %d' % gap, q.locator('#touch .card').count() == 1); q.context.close()
    q = new()
    for i in range(6): add(q, f('s%d.xmp' % i, xmp('crs:Tint="%d"' % i)))
    for i in range(6): q.click('#undo'); q.wait_for_timeout(300)
    check('undo every 300ms', q.locator('#samplebar').is_visible())
    # tab A fails to save while B adds
    c = br.new_context(viewport={'width': 390, 'height': 844}); a = new(ctx=c); add(a, f('base.xmp', xmp('crs:Tint="1"'))); b = new(ctx=c)
    a.evaluate("()=>{window.real=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw new Error('full')}}")
    add(a, f('fromA.xmp', xmp('crs:Tint="2"'))); add(b, f('fromB.xmp', xmp('crs:Tint="3"')))
    a.evaluate("()=>{Storage.prototype.setItem=window.real}"); add(a, f('later.xmp', xmp('crs:Tint="4"')))
    names = a.locator('#touch h3').all_text_contents()
    check('merge after failed save', sorted(names) == ['base.xmp', 'fromA.xmp', 'fromB.xmp', 'later.xmp'], names)
    b.reload(); check('merge persisted', b.locator('#touch .card').count() == 4)
    check('merge said', 'Another tab' in a.locator('#merged').text_content(), a.locator('#merged').text_content())
    # removal in the failing tab plus an addition in the other one
    c = br.new_context(viewport={'width': 390, 'height': 844}); a = new(ctx=c); add(a, f('x.xmp', xmp('crs:Tint="1"')), f('y.xmp', xmp('crs:Tint="2"'))); b = new(ctx=c)
    a.evaluate("()=>{window.real=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw new Error('full')}}")
    a.get_by_role('button', name='Remove x.xmp from list').click(); add(b, f('z.xmp', xmp('crs:Tint="3"')))
    a.evaluate("()=>{Storage.prototype.setItem=window.real}"); a.wait_for_timeout(1200); a.locator('input[data-act=keep]').first.check(); a.wait_for_timeout(200)
    names = sorted(a.locator('#touch h3').all_text_contents()); check('merge keeps removal', names == ['y.xmp', 'z.xmp'] and sorted(b.locator('#touch h3').all_text_contents()) == names, names)
    br.close()
print('passed %d failed %d' % (ok, fail)); sys.exit(1 if fail else 0)
