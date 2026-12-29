"""Independent reference (lxml, Decimal, flattened leaf sets) vs the engine inside app.html run in Chromium.
Usage: python3 test/reference.py [pairs=3000] [seed]"""
import sys, re, random, json, pathlib, csv, io
from decimal import Decimal
from lxml import etree
from playwright.sync_api import sync_playwright
assert etree.LXML_VERSION[:3] == (6, 1, 3), etree.LXML_VERSION
HERE = pathlib.Path(__file__).resolve().parent.parent
R = 'http://www.w3.org/1999/02/22-rdf-syntax-ns#'; C = 'http://ns.adobe.com/camera-raw-settings/1.0/'
XM = 'http://ns.adobe.com/xap/1.0/'; PSN = 'http://ns.adobe.com/photoshop/1.0/'; XL = 'http://www.w3.org/XML/1998/namespace'
IGNORE = {'{%s}%s' % (C, n) for n in 'Name ShortName SortName Group UUID Cluster Description Copyright ContactInfo'.split()} | {'{%s}%s' % (XM, n) for n in ('CreateDate', 'ModifyDate', 'MetadataDate')} | {'{%s}DateCreated' % PSN}
DEC = re.compile(r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)', re.A)
def short(t): return t[len(C) + 2:] if t.startswith('{' + C + '}') else t
def cn(s):
    s = s.strip(' \t\r\n')
    if DEC.fullmatch(s):
        d = Decimal(s); t = format(d, 'f')
        if '.' in t: t = t.rstrip('0').rstrip('.')
        return '0' if d == 0 else t
    if s.lower() in ('true', 'false'): return s.lower().title()
    p = s.split(',')
    if len(p) == 2 and all(DEC.fullmatch(x.strip(' \t\r\n')) for x in p): return cn(p[0]) + ', ' + cn(p[1])
    return s
def attrs(e): return [(k, v) for k, v in e.attrib.items() if not k.startswith('{%s}' % R) and not k.startswith('{%s}' % XL) and k != 'about']
def leaves(e, path, out):
    """Add (path, canonical, raw) for every leaf below a property element."""
    kids = [k for k in e if isinstance(k.tag, str)]
    if len(kids) == 1 and kids[0].tag in ('{%s}Seq' % R, '{%s}Bag' % R):
        out.append((path + ('#' + kids[0].tag[-3:],), str(len(kids[0])), ''))
        for i, li in enumerate(kids[0]): leaves(li, path + (i,), out)
        return
    if len(kids) == 1 and kids[0].tag == '{%s}Alt' % R:
        out.append((path + ('#Alt',), '', ''))
        for li in kids[0]: leaves(li, path + ('@' + li.get('{%s}lang' % XL, '').lower(),), out)
        return
    holders = [e]
    if len(kids) == 1 and kids[0].tag == '{%s}Description' % R: holders.append(kids[0]); kids = [k for k in kids[0]]
    elif len(holders) == 1 and not kids and not attrs(e) and e.get('{%s}parseType' % R) != 'Resource':
        raw = (e.text or '').strip(' \t\r\n'); out.append((path + ('=',), cn(raw), raw)); return
    out.append((path + ('#obj',), '', ''))
    for h in holders:
        for k, v in attrs(h): out.append((path + (short(k), '='), cn(v), v.strip(' \t\r\n')))
    for k in kids: leaves(k, path + (short(k.tag),), out)
def parse(xml):
    root = etree.fromstring(xml.encode(), etree.XMLParser(resolve_entities=False, no_network=True, remove_comments=True))
    s = {}
    for d in root.iter('{%s}Description' % R):
        if d.getparent().tag != '{%s}RDF' % R: continue
        for k, v in attrs(d): s[k] = [((('=',)), cn(v), v.strip(' \t\r\n'))]
        for k in d:
            out = []; leaves(k, (), out); s[k.tag] = out
    return {short(k): v for k, v in s.items() if k not in IGNORE}
IDS = ('CorrectionSyncID', 'CorrectionID', 'MaskSyncID', 'MaskID')
def canon(v): return frozenset((p, c) for p, c, _ in v if not any(x in IDS for x in p))
def diff(a, b): return sorted(k for k in set(a) | set(b) if k not in a or k not in b or canon(a[k]) != canon(b[k]))
def number(v):
    if v and len(v) == 1 and v[0][0] == ('=',) and DEC.fullmatch(v[0][1]): return Decimal(v[0][1])
def delta(a, b):
    x, y = number(a), number(b)
    if x is None or y is None: return None
    d = y - x
    if d == 0: return '0'
    return ('+' if d > 0 else '') + cn(format(d, 'f'))
GROUPS = {
 'Exposure': 'Exposure Exposure2012 AutoExposure',
 'White balance': 'WhiteBalance Temperature Tint IncrementalTemperature IncrementalTint AutoWhiteBalance',
 'Tone': 'Contrast Contrast2012 Highlights2012 Shadows Shadows2012 Whites2012 Blacks2012 Brightness HighlightRecovery FillLight AutoTone AutoContrast AutoBrightness AutoShadows',
 'Presence and color': 'Texture Clarity Clarity2012 Dehaze Vibrance Saturation',
 'Tone curve': 'ToneCurve* Parametric* CurveRefineSaturation',
 'Color mixer and black & white': 'HueAdjustment* SaturationAdjustment* LuminanceAdjustment* GrayMixer* PointColors ConvertToGrayscale',
 'Color grading': 'ColorGrade* SplitToning*',
 'Detail': 'Sharpness Sharpen* LuminanceSmoothing LuminanceNoiseReduction* ColorNoiseReduction*',
 'Lens corrections': 'LensProfile* LensManual* AutoLateralCA Defringe* VignetteAmount VignetteMidpoint',
 'Transform': 'Perspective* Upright*', 'Crop': 'Crop* HasCrop', 'Effects': 'Grain* PostCropVignette*',
 'Calibration': 'ShadowTint RedHue RedSaturation GreenHue GreenSaturation BlueHue BlueSaturation',
 'Masks and local edits': 'MaskGroupBasedCorrections GradientBasedCorrections CircularGradientBasedCorrections PaintBasedCorrections RetouchAreas RetouchInfo RedEyeInfo',
 'Profile and look': 'CameraProfile CameraProfileDigest Look ProcessVersion',
 'File info (not a photo slider)': 'PresetType Version HasSettings Supports* Requires* CameraModelRestriction'}
def touches(p):
    cats, other = {}, []
    for k in sorted(p):
        for g, words in GROUPS.items():
            if any(k.startswith(w[:-1]) if w.endswith('*') else k == w for w in words.split()): cats.setdefault(g, []).append(k); break
        else: other.append(k)
    on = lambda k: k in p and p[k][0][1] == 'True' and len(p[k]) == 1
    n = note(p, 'Exposure2012')
    exp = dict(s='may', why=n) if n and n.startswith('may') else dict(s='yes' if 'Exposure2012' in p else 'no', why='')
    wb = dict(s='may', why='may be recalculated by Auto White Balance') if on('AutoWhiteBalance') else dict(s='yes' if set(WB5) & set(p) else 'no', why='')
    return dict(cats=cats, other=other, exp=exp, wb=wb)
WB5 = 'WhiteBalance Temperature Tint IncrementalTemperature IncrementalTint'.split()
AUTOS = {'AutoTone': ('Auto Tone', 'Exposure Exposure2012 Contrast Contrast2012 Highlights2012 Shadows Shadows2012 Whites2012 Blacks2012 Vibrance Saturation Brightness HighlightRecovery FillLight'),
 'AutoExposure': ('Auto Exposure', 'Exposure Exposure2012'), 'AutoContrast': ('Auto Contrast', 'Contrast Contrast2012'), 'AutoBrightness': ('Auto Brightness', 'Brightness'),
 'AutoShadows': ('Auto Shadows', 'Shadows Shadows2012 Blacks2012'), 'AutoWhiteBalance': ('Auto White Balance', ' '.join(WB5)), 'AutoGrayscaleMix': ('Auto black and white mix', 'GrayMixerRed GrayMixerBlue')}
NAMES = {'Exposure': 'Exposure (old process)', 'Exposure2012': 'Exposure', 'Contrast2012': 'Contrast', 'Contrast': 'Contrast (old process)', 'Shadows2012': 'Shadows', 'Shadows': 'Shadows (old process)', 'Clarity2012': 'Clarity', 'Clarity': 'Clarity (old process)',
 'ToneCurvePV2012': 'Tone curve', 'ToneCurve': 'Tone curve (old process)', 'ToneCurveName2012': 'Tone curve name', 'ToneCurveName': 'Tone curve name (old process)', 'Temperature': 'Temperature', 'Tint': 'Tint', 'IncrementalTemperature': 'Temperature offset', 'IncrementalTint': 'Tint offset'}
OLD = {'Exposure': 'Exposure2012', 'Contrast': 'Contrast2012', 'Shadows': 'Shadows2012', 'Clarity': 'Clarity2012', 'ToneCurve': 'ToneCurvePV2012', 'ToneCurveName': 'ToneCurveName2012'}
for _c, _n in (('Red', 'red'), ('Green', 'green'), ('Blue', 'blue')): OLD['ToneCurve' + _c] = 'ToneCurvePV2012' + _c; NAMES['ToneCurve' + _c] = 'Tone curve, %s (old process)' % _n; NAMES['ToneCurvePV2012' + _c] = 'Tone curve, ' + _n
PARTNER = dict(list(OLD.items()) + [(v, k) for k, v in OLD.items()])
OFFSET = {'Temperature': 'IncrementalTemperature', 'Tint': 'IncrementalTint'}
OFFSET.update({v: k for k, v in list(OFFSET.items())})
CURVES = [a + c for a in ('ToneCurve', 'ToneCurvePV2012') for c in ('', 'Red', 'Green', 'Blue')]
def val(p, k): return p[k][0][1] if k in p and len(p[k]) == 1 and p[k][0][0] == ('=',) else ''
def note(p, k):
    here = k in p; found = []
    for key, (name, keys) in AUTOS.items():
        if val(p, key) == 'True' and k in keys.split(): found.append('may be recalculated by ' + name)
    mode = val(p, 'WhiteBalance')
    if k in OFFSET and 'WhiteBalance' in p:
        if not here: found.append(('' if mode in ('As Shot', 'Auto') else 'may be ') + 'set by the white balance mode (%s)' % (mode or 'empty'))
        elif mode != 'Custom': found.append('the file also sets white balance mode %s, which may override this number' % (mode or '(empty)'))
    if not here:
        if k == 'WhiteBalance' and any(x in p for x in WB5[1:]): found.append('may be changed by the temperature or tint written in this file')
        if OFFSET.get(k) in p: found.append('may be affected by %s written in this file' % NAMES[OFFSET[k]])
        if PARTNER.get(k) in p: found.append('may be set by %s written in this file' % NAMES[PARTNER[k]])
    elif k in ('Exposure', 'Contrast', 'Shadows', 'Clarity') and OLD[k] not in p: found.append('old-process setting, may work differently on a newer photo')
    pv = val(p, 'ProcessVersion')
    if not here and pv and DEC.fullmatch(pv) and Decimal(pv) < Decimal('6.7') and k in [x + '2012' for x in 'Exposure Contrast Highlights Shadows Whites Blacks Clarity'.split()]:
        found.append('may be affected by the old process version in this file')
    bw = val(p, 'ConvertToGrayscale') == 'True' or any(path == ('Parameters', 'ConvertToGrayscale', '=') and c == 'True' for path, c, _ in p.get('Look', []))
    if bw and (k in ('Vibrance', 'Saturation') or re.match(r'(Hue|Saturation|Luminance)Adjustment|GrayMixer', k)):
        if not here: found.append('may be changed by black and white in this file')
        elif not k.startswith('GrayMixer'): found.append('may have no effect, the file turns on black and white')
    if not here:
        names = [n for n in ('ToneCurveName2012', 'ToneCurveName') if n in p]
        if k in CURVES and names: found.append('may be set by the tone curve name (%s)' % val(p, names[0]))
        if k.startswith('ToneCurveName') and any(c in p for c in CURVES): found.append('may be changed by the tone curve in this file')
        if (k.startswith('LensProfile') or k == 'VignetteAmount') and ('LensProfileEnable' in p or 'LensProfileSetup' in p): found.append('may be set by the lens profile setting in this file')
        if k.startswith('Crop') or k == 'HasCrop':
            if 'HasCrop' in p or 'CropEnable' in p: found.append('may be set by the crop switch in this file')
            elif any(x.startswith('Crop') for x in p): found.append('may be changed by the crop values in this file')
        if k in ('CameraProfile', 'CameraProfileDigest', 'ConvertToGrayscale') and 'Look' in p: found.append('may be changed by the Look (profile) in this file')
        if k == 'Look' and 'CameraProfile' in p: found.append('may be changed by the camera profile in this file')
    elif k.startswith('Crop') and val(p, 'HasCrop') == 'False': found.append('may not be used, the file says no crop')
    return found[0] if found else None
def profile(p): return val(p, 'PresetType') == 'Look'
# ---------- generator ----------
NUMS = ['0', '1', '-1', '10', '-30', '0.5', '0.35', '5900', '6100', '12.25', '0.1', '100']
KEYS = 'Highlights Whites Blacks ToneCurveRed Exposure2012 Temperature Tint Contrast2012 Shadows2012 Highlights2012 Vibrance WhiteBalance AutoTone AutoExposure AutoWhiteBalance CropTop HasCrop LensProfileEnable GrainAmount Sharpness RedHue ProcessVersion Version SupportsAmount IncrementalTint Exposure FutureSlider99 MysteryMode ParametricDarks ColorGradeBlending HueAdjustmentRed PerspectiveScale CameraProfile AutoContrast AutoBrightness AutoShadows ConvertToGrayscale Saturation Vibrance SaturationAdjustmentRed GrayMixerRed Contrast Shadows Clarity Clarity2012 Blacks2012 Whites2012 IncrementalTemperature ToneCurveName2012 ToneCurveName LensProfileSetup VignetteAmount CropEnable CropLeft AutoGrayscaleMix'.split()
def spell(rng, v):
    if v in ('True', 'False'): return rng.choice([v, v.lower(), v.upper()])
    if not DEC.fullmatch(v): return v
    neg = v.startswith('-'); b = v.lstrip('-')
    if rng.random() < .4: b += ('0' * rng.randint(1, 2)) if '.' in b else '.' + '0' * rng.randint(1, 2)
    if rng.random() < .15: b = '0' + b
    sign = '-' if neg else rng.choice(['', '', '+'])
    if Decimal(v) == 0: sign = rng.choice(['', '+', '-'])
    return sign + b
def value(rng, k):
    if k.startswith('Auto') or k.startswith('Has') or k.startswith('Supports'): return rng.choice(['True', 'False'])
    if k == 'WhiteBalance': return rng.choice(['Custom', 'As Shot', 'Auto', 'Daylight', ''])
    if k == 'ProcessVersion': return rng.choice(['5.0', '5.7', '6.7', '11.0', '15.4'])
    if k == 'ConvertToGrayscale' or k == 'CropEnable': return rng.choice(['True', 'False'])
    if k.startswith('ToneCurveName'): return rng.choice(['Linear', 'Custom'])
    if k in ('WhiteBalance', 'MysteryMode', 'CameraProfile'): return rng.choice(['Custom', 'As Shot', 'Adobe Color', 'x & <y>', ''])
    return rng.choice(NUMS)
def model(rng):
    m = {k: value(rng, k) for k in rng.sample(KEYS, rng.randint(0, 9))}
    if rng.random() < .5: m['ToneCurvePV2012'] = ['%s, %s' % (rng.choice(['0', '64']), rng.choice(['0', '12'])), '255, %s' % rng.choice(['250', '255'])]
    if rng.random() < .3: m['MaskGroupBasedCorrections'] = [{'What': 'Correction', 'LocalExposure2012': rng.choice(NUMS), 'Inner': {'Amount': rng.choice(NUMS)}} for _ in range(rng.randint(0, 2))]
    if rng.random() < .2: m['Look'] = {'Name': rng.choice(['Adobe Color', 'Modern 01']), 'Amount': rng.choice(NUMS), 'Group': {'alt': rng.choice(['Profiles', '暖色'])}}
    for k, q, vs in (('WhiteBalance', .35, None), ('AutoTone', .2, None), ('ConvertToGrayscale', .1, None), ('HasCrop', .1, None)):
        if rng.random() < q: m[k] = value(rng, k)
    if 'Look' in m and rng.random() < .4: m['Look']['Parameters'] = {'ConvertToGrayscale': rng.choice(['True', 'False'])}
    return m
def mutate(rng, m):
    m = json.loads(json.dumps(m))
    for _ in range(rng.choice([0, 0, 1, 1, 2, 3, 3, 4, 6])):
        r = rng.random()
        if r < .3 and m: del m[rng.choice(list(m))]
        elif r < .65: k = rng.choice(KEYS); m[k] = value(rng, k)
        elif 'ToneCurvePV2012' in m and r < .75: m['ToneCurvePV2012'] = m['ToneCurvePV2012'][::-1]
        elif r < .85: m['MaskGroupBasedCorrections'] = [{'What': 'Correction', 'LocalExposure2012': rng.choice(NUMS)}]
        for c in m.get('MaskGroupBasedCorrections', []):
            if rng.random() < .5: c['CorrectionSyncID'] = 'id%d' % rng.randint(0, 9999)
            if rng.random() < .2: c['MaskSyncID'] = 'm%d' % rng.randint(0, 9999)
        else: m['Exposure2012'] = rng.choice(['0', '0.5'])
    return m
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
def emit(rng, name, v):
    """name already has its prefix; returns (attribute or None, element or None)."""
    if isinstance(v, str):
        t = esc(spell(rng, v))
        if rng.random() < .5: return '%s="%s"' % (name, t), None
        return None, '<%s>%s</%s>' % (name, t, name)
    if isinstance(v, list):
        items = ''
        for x in v:
            if isinstance(x, str): items += '<rdf:li>%s</rdf:li>' % ', '.join(spell(rng, p) for p in x.split(', '))
            else: items += struct(rng, 'rdf:li', x)
        return None, '<%s><rdf:Seq>%s</rdf:Seq></%s>' % (name, items, name)
    if set(v) == {'alt'}: return None, '<%s><rdf:Alt><rdf:li xml:lang="x-default">%s</rdf:li></rdf:Alt></%s>' % (name, v['alt'], name)
    return None, struct(rng, name, v)
def body(rng, d):
    a, e = [], []
    items = list(d.items()); rng.shuffle(items)
    for k, v in items:
        x, y = emit(rng, 'crs:' + k, v)
        (a if x else e).append(x or y)
    return ' '.join(a), rng.choice(['', '\n  ']).join(e)
def struct(rng, tag, d):
    a, e = body(rng, d); form = rng.randrange(3)
    if form == 0: return '<%s><rdf:Description %s>%s</rdf:Description></%s>' % (tag, a, e, tag)
    if form == 1 and not a: return '<%s rdf:parseType="Resource">%s</%s>' % (tag, e, tag)
    return '<%s %s>%s</%s>' % (tag, a, e, tag) if (a or e) else '<%s rdf:parseType="Resource"></%s>' % (tag, tag)
def xml(rng, m):
    d = dict(m); d['PresetType'] = 'Look' if rng.random() < .08 else 'Normal'
    d['UUID'] = '%032X' % rng.getrandbits(128); d['Name'] = {'alt': rng.choice(['Warm', 'Warm FINAL', '暖 2'])}
    if rng.random() < .5: d['Group'] = {'alt': rng.choice(['A', 'B'])}
    a, e = body(rng, d)
    extra = ' xmp:CreateDate="2026-0%d-01"' % rng.randint(1, 9) if rng.random() < .3 else ''
    return '<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="%s"><rdf:Description rdf:about="" xmlns:crs="%s" xmlns:xmp="%s"%s %s>%s</rdf:Description></rdf:RDF></x:xmpmeta>' % (R, C, XM, extra, a, e)
# ---------- group numbers on screen and in both exports ----------
def numbers(P):
    """file index -> number of its set; only sets of 2+ files are numbered, in order of first file."""
    seen, out, n = [], {}, 0
    for i in range(len(P)):
        if i in out: continue
        same = [j for j in range(len(P)) if not diff(P[i], P[j])]
        if len(same) > 1: n += 1
        for j in same: out[j] = str(n) if len(same) > 1 else 'single'
    return out
def from_exports(csv_text, txt):
    c = {row[1]: row[0] for row in list(csv.reader(io.StringIO(csv_text.lstrip('\ufeff'))))[1:]}
    t = {m[2]: m[1] or 'single' for m in re.finditer(r'^(?:group (\d+)|single) \| (\S+) \|', txt, re.M)}
    return c, t
TEXTS = """sets=>sets.map(xs=>{const L=xs.map((x,i)=>({id:'i'+i,file:'f'+i+'.xmp',...E.parse(x)})),A=E.analyse(L);return[E.csvText(L,A,{},false),E.listText(L,A,{},false,'d'),A.near.length]})"""
def group_check(pg, rng, total=3000):
    bad = 0; groups = 0
    for start in range(0, total, 200):
        sets = []
        for _ in range(200):
            pool = [model(rng) for _ in range(rng.randint(1, 4))]
            sets.append([xml(rng, rng.choice(pool)) for _ in range(rng.randint(1, 9))])
        for xs, (c, t, near) in zip(sets, pg.evaluate(TEXTS, sets)):
            want = {'f%d.xmp' % i: n for i, n in numbers([parse(x) for x in xs]).items()}
            a, b = from_exports(c, t); groups += len(set(want.values()) - {'single'})
            listed = t.split('Near pairs:\n')[1].count(' / ')
            if a != want or b != want or listed != min(near, 200): bad += 1; print('GROUP', want, a, b) if bad < 3 else None
    print('export batches=%d numbered_groups=%d mismatches=%d' % (total, groups, bad)); return bad
# ---------- run ----------
JS = '''([xs,U0])=>{const P=xs.map(E.parse),a=P[0],b=P[1],A=E.analyse(P),d=E.diffKeys(a,b,Infinity);
const dl={};for(const k of d)dl[k]=E.delta(a.s[k],b.s[k]);
const U=[...new Set([...U0,...Object.keys(a.s),...Object.keys(b.s)])];return{notes:P.map(p=>U.sort().map(k=>[k,E.note(p,k)])),prof:P.map(E.isProfile),keys:P.map(p=>Object.keys(p.s).sort()),diff:d,delta:dl,groups:A.groups,near:A.near.map(n=>[n.a,n.b,n.d]),touch:P.map(E.touches),
show:P.map(p=>Object.fromEntries(Object.entries(p.s).filter(([k,v])=>v[0][0]==='"').map(([k,v])=>[k,v[1]])))}}'''
def ui(br, rng, batches=60):
    """Numbers shown on screen for random sets of files, loaded through the real page."""
    bad = 0
    for i in range(batches):
        base = model(rng); xs = [xml(rng, mutate(rng, base)) for _ in range(rng.randint(2, 9))]
        P = [parse(x) for x in xs]; groups = []
        for j, q in enumerate(P):
            for g in groups:
                if not diff(P[g[0]], q): g.append(j); break
            else: groups.append([j])
        near = sum(1 for x in range(len(groups)) for y in range(x + 1, len(groups)) if len(diff(P[groups[x][0]], P[groups[y][0]])) <= 3)
        T = [touches(q) for q in P]
        near = sum(1 for x in range(len(groups)) for y in range(x + 1, len(groups)) if len(diff(P[groups[x][0]], P[groups[y][0]])) <= 3 and profile(P[groups[x][0]]) == profile(P[groups[y][0]]))
        pg = br.new_page(); pg.set_content('x'); pg.goto((HERE / 'app.html').as_uri())
        pg.set_input_files('#files', [{'name': 'f%d.xmp' % j, 'mimeType': 'text/xml', 'buffer': x.encode()} for j, x in enumerate(xs)])
        pg.wait_for_function('document.getElementById("samplebar").hidden && document.querySelectorAll("#touch .card").length==%d' % len(xs))
        t = pg.inner_text('#summary')
        np_ = sum(not profile(q) for q in P); ns = sum(not profile(P[g[0]]) for g in groups); nl = len(P) - np_
        count = lambda k, v: sum(x[k]['s'] == v for x, q in zip(T, P) if not profile(q))
        want = ['%d preset%s, %d different set%s of settings.' % (np_, '' if np_ == 1 else 's', ns, '' if ns == 1 else 's'),
                '%d write exposure. %d write white balance. %d near pair%s.' % (count('exp', 'yes'), count('wb', 'yes'), near, '' if near == 1 else 's')]
        if nl: want.append('%d profile file' % nl)
        if count('exp', 'may'): want.append('%d more may change exposure' % count('exp', 'may'))
        if count('wb', 'may'): want.append('%d more may change white balance' % count('wb', 'may'))
        dup = [g for g in groups if len(g) > 1]
        ok = all(w in t for w in want) and pg.locator('#groups .card').count() == len(dup) and pg.locator('#near .card').count() == min(near, 100)
        if len(dup) > 1: ok = ok and '(and %d more groups)' % (len(dup) - 1) in t
        screen = {}
        for card in pg.locator('#groups .card').all():
            no = re.match(r'Group (\d+)', card.locator('h3').text_content())[1]
            for name in card.locator('label span').all_text_contents(): screen[name[5:]] = no
        texts = []
        for label in ('Download CSV', 'Download text'):
            pg.wait_for_timeout(1150)
            with pg.expect_download() as dl: pg.get_by_role('button', name=label).click()
            texts.append(pathlib.Path(dl.value.path()).read_text(encoding='utf-8-sig'))
        c_, t_ = from_exports(*texts); want_no = {'f%d.xmp' % j: v for j, v in numbers(P).items()}
        ok = ok and c_ == want_no and t_ == want_no and screen == {k: v for k, v in want_no.items() if v != 'single'}
        a, b = rng.sample(range(len(xs)), 2)
        pg.select_option('#selA', label='f%d.xmp' % a); pg.select_option('#selB', label='f%d.xmp' % b)
        d = diff(P[a], P[b]); c = pg.locator('#cmp').text_content()
        ok = ok and c.startswith('%d difference%s' % (len(d), 's' if len(d) > 1 else '') if d else 'Same written settings.')
        same = len(set(P[a]) | set(P[b])) - len(d)
        ok = ok and (('Same in both (%d)' % same) in c) == (same > 0)
        shown = sorted(x for x in (delta(P[a].get(k), P[b].get(k)) for k in d) if x not in (None, '0'))
        ok = ok and sorted(re.findall(r'\(([+-][0-9.]+) from A to B\)', ''.join(pg.locator('#cmp > .diff h3').all_text_contents()))) == shown
        if not ok: bad += 1; print('UI MISMATCH', i, t, want) if bad < 3 else None
        pg.context.close()
    print('ui batches=%d mismatches=%d' % (batches, bad)); return bad
def flagtext(a, name): return 'File writes ' + name.lower() if a['s'] == 'yes' else name + ' ' + a['why']
ROWS = '''([i,j])=>{const A=document.getElementById('selA'),B=document.getElementById('selB');A.selectedIndex=i;A.onchange({target:A});B.selectedIndex=j;B.onchange({target:B});
const d=document.querySelector('#cmp details');if(d)d.open=true;
return[...document.querySelectorAll('#cmp .diff')].map(r=>[...r.querySelectorAll('.vals > div')].map(x=>x.textContent))}'''
CARDS = '''()=>[...document.querySelectorAll('#touch .card')].map(c=>({flags:[...c.querySelectorAll(':scope > .flag')].map(e=>e.textContent),none:c.textContent.includes('No exposure or white balance written'),profile:c.textContent.includes('profile, not a regular preset'),
every:(c.querySelector('details').open=true,0)}))'''
def rows_check(br, rng, pairs):
    bad = 0; done = 0; rows = 0; notes = 0
    while done < pairs:
        xs = []
        for _ in range(200):
            m = model(rng); xs += [xml(rng, m), xml(rng, mutate(rng, m) if rng.random() < .8 else model(rng))]
        P = [parse(x) for x in xs]
        pg = br.new_page(); pg.goto((HERE / 'app.html').as_uri())
        pg.set_input_files('#files', [{'name': 'f%d.xmp' % j, 'mimeType': 'text/xml', 'buffer': x.encode()} for j, x in enumerate(xs)])
        pg.wait_for_function('document.getElementById("samplebar").hidden && document.querySelectorAll("#touch .card").length==400', timeout=60000)
        cards = pg.evaluate(CARDS)
        for q, c in zip(P, cards):
            T = touches(q); want = [flagtext(T[k], n) for k, n in (('exp', 'Exposure'), ('wb', 'White balance')) if T[k]['s'] != 'no']
            if c['flags'] != want or c['none'] != (not want) or c['profile'] != profile(q):
                bad += 1
                if bad < 4: print('CARD', c, want)
        for n in range(200):
            i, j = 2 * n, 2 * n + 1; a, b = P[i], P[j]; d = diff(a, b); keys = d + sorted(k for k in set(a) | set(b) if k not in d)
            got = pg.evaluate(ROWS, [i, j]); done += 1; wrong = len(got) != len(keys)
            for k, cells in zip(keys, got):
                for side, (q, cell) in enumerate(zip((a, b), cells)):
                    rows += 1; nt = note(q, k); notes += bool(nt); head = 'AB'[side]
                    if k not in q: ok = cell == head + 'not written in this file' + (': ' + nt if nt else '')
                    else:
                        tail = ' (%s)' % nt if nt else ''
                        if len(q[k]) == 1 and q[k][0][0] == ('=',): ok = cell == head + q[k][0][2] + tail
                        else: ok = cell.startswith(head) and cell.endswith(tail)
                    # a card that says nothing about an area must not sit next to a row that says it changes
                    for area, ks in (('exp', ('Exposure', 'Exposure2012')), ('wb', tuple(WB5))):
                        if k in ks and touches(q)[area]['s'] == 'no' and (k in q or nt): ok = ok and k == 'Exposure'
                    if not ok:
                        wrong = True
                        if bad < 4: print('ROW', k, cell, nt)
            bad += wrong
        pg.close()
    print('screen pairs=%d cells=%d with_note=%d mismatches=%d' % (done, rows, notes, bad)); return bad
def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261229
    rng = random.Random(seed)
    engine = (HERE / 'app.html').read_text().split('/*ENGINE-START*/')[1].split('/*ENGINE-END*/')[0]
    bad = 0; stats = {'same': 0, 'near': 0, 'far': 0}
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--no-sandbox']); pg = br.new_page()
        pg.set_content('<script>%s;window.E=E</script>' % engine)
        for i in range(n):
            m = model(rng); xs = [xml(rng, m), xml(rng, mutate(rng, m) if rng.random() < .9 else model(rng))]
            a, b = map(parse, xs); d = diff(a, b)
            stats['same' if not d else 'near' if len(d) <= 3 else 'far'] += 1
            U = sorted(set(KEYS + list(NAMES) + CURVES + 'Highlights2012 LensProfileName CropBottom SaturationAdjustmentBlue GrayMixerBlue CameraProfileDigest Look'.split()) | set(a) | set(b))
            exp_notes = [[[k, note(q, k)] for k in U] for q in (a, b)]
            exp = dict(keys=[sorted(a), sorted(b)], diff=d, delta={k: delta(a.get(k), b.get(k)) for k in d},
                       groups=[[0, 1]] if not d else [[0], [1]], near=[[0, 1, d]] if 0 < len(d) <= 3 and profile(a) == profile(b) else [], touch=[touches(a), touches(b)],
                       notes=exp_notes, prof=[profile(a), profile(b)],
                       show=[{k: v[0][2] for k, v in s.items() if v[0][0] == ('=',)} for s in (a, b)])
            got = pg.evaluate(JS, [xs, U])
            wrong = [k for k in exp if exp[k] != got[k]]
            if wrong:
                bad += 1
                if bad <= 3: print('MISMATCH', i, wrong, [(exp[k], got[k]) for k in wrong][:2], xs)
        bad += ui(br, rng)
        bad += rows_check(br, rng, n)
        pg.set_content('<script>%s;window.E=E</script>' % engine); bad += group_check(pg, rng, n)
        br.close()
    print('pairs=%d seed=%d mismatches=%d %s' % (n, seed, bad, stats))
    sys.exit(1 if bad else 0)
main()
