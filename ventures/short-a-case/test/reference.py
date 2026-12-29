"""Brute-force oracle for quantity, total, shortfall across cutoffs (hand expiry), against the engine in app.html. TZ America/Vancouver."""
import datetime as dt, json, math, os, pathlib, random, re, subprocess, sys
from fractions import Fraction as F
from zoneinfo import ZoneInfo
Z = ZoneInfo('America/Vancouver')
def ms(d, hm):  # local wall time; gap moves forward, repeated time takes the first
    return int(dt.datetime.combine(d, dt.time(*map(int, hm.split(':'))), tzinfo=Z).timestamp() * 1000)
random.seed(7); cases = []; want = []
for n in range(4000):
    day = random.choice([dt.date(2026, 12, 29), dt.date(2026, 12, 31), dt.date(2027, 3, 14), dt.date(2027, 11, 7), dt.date(2027, 6, 1)])
    slots = [{'dow': w, 'time': random.choice(['00:00', '01:30', '02:30', '17:00', '23:59']), 'next': (nx := random.random() < .3), 'lead': 1 if nx else 0}
             for w in random.sample(range(7), random.randint(1, 7))]
    cuts = []
    for k in range(-9, 10):
        d = day + dt.timedelta(k)
        for s in slots:
            if s['dow'] == (d.weekday() + 1) % 7: cuts.append(ms(d + dt.timedelta(int(s['next'])), s['time']))
    now = ms(day, '12:00') + random.randint(-43200000, 43200000)
    if random.random() < .4: now = random.choice(cuts) + random.choice([-1, 0, 1, 5000]) if cuts else now
    today = dt.datetime.fromtimestamp(now / 1000, Z).date()
    around = [ms(today + dt.timedelta(k + int(s['next'])), s['time']) for k in range(-9, 10) for s in slots if s['dow'] == ((today + dt.timedelta(k)).weekday() + 1) % 7]
    prev = max([c for c in around if c <= now], default=None)
    since = now - 30 * 86400000 if random.random() < .9 else now
    cut = prev if prev is not None and prev >= since else None
    items = []; counts = {}; hand = {}; total = boxes = 0; lines = []
    for i in range(random.randint(1, 3)):
        it = {'id': 'i%d' % i, 'sid': 's', 'name': 'n%d' % i, 'unit': 'case', 'pack': random.choice([.5, 1, 3, 10]), 'cu': 'lb', 'par': random.randint(0, 60) / 2, 'busy': None, 'price': random.randint(0, 9000), 'loc': 'x'}
        items.append(it); q = None
        if random.random() < .7: q = random.randint(0, 60) / 2; counts[it['id']] = {'q': q, 'at': now - 1000}
        h = None
        if random.random() < .7:
            at = (random.choice([prev - 1, prev, prev + 1]) if prev is not None and random.random() < .6 else now - random.randint(0, 9 * 86400000))
            v = random.choice([0, 1, 9, 93, 9999]); hand[it['id']] = {'n': v, 'at': at}
            if not (cut is not None and at < cut): h = v
        sug = None if q is None else max(0, math.ceil((F(it['par']) - F(q)) / F(it['pack'])))
        k = h if h is not None else sug
        lines.append(k)
        if k: total += k * it['price']; boxes += k
    mn = random.randint(0, 50000)
    cases.append({'now': now, 'sup': {'id': 's', 'name': 's', 'min': mn, 'since': since, 'slots': slots}, 'st': {'items': items, 'counts': counts, 'hand': hand, 'sent': [], 'dismissed': [], 'busy': False}})
    want.append([cut, lines, total, boxes, max(0, mn - total) if boxes else 0])
src = pathlib.Path(__file__).resolve().parent.parent.joinpath('app.html').read_text()
eng = src[src.index('/* ---------- calculation'):src.index('/* ---------- demo')].replace('window.__calc=', 'globalThis.__calc=')
js = eng + ";const c=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(c.map(x=>{const m=__calc.summary(x.st,x.sup,x.now);return [m.cut,m.lines.map(l=>l.n),m.total,m.boxes,m.short]})))"
got = json.loads(subprocess.run(['node', '-e', js], input=json.dumps(cases), capture_output=True, text=True, check=True, env={**os.environ, 'TZ': 'America/Vancouver'}).stdout)
bad = [i for i in range(len(want)) if got[i] != want[i]]
print(len(want), 'cases', len(bad), 'mismatches', [(got[i], want[i]) for i in bad[:3]])
sys.exit(1 if bad else 0)
