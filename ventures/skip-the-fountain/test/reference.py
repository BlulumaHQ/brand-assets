#!/usr/bin/env python3
"""Second implementation of test/spec.md (recursive enumeration, sorted candidates, level-based trim), compared
with every line the real app.html puts on screen, on random tours. Usage: reference.py [cases] [seed]"""
import json, math, pathlib, random, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><body>" + (ROOT / "app.html").read_text()
URL, KEY = "http://app.test/", "skip-the-fountain.v1"

def clock(off, start):
    day, m = divmod(start + off, 1440); h, mm = divmod(m, 60)
    return f"{h % 12 or 12}:{mm:02d} {'am' if h < 12 else 'pm'}" + (" (next day)" if day > 0 else " (day before)" if day < 0 else "")
def late(x): return f"{x} min late" if x > 0 else f"{-x} min to spare" if x < 0 else "right on time"
def hm(s): return int(s[:2]) * 60 + int(s[3:])

def path(stops, L, keptset, factor):
    """walk the route stop by stop, collecting skipped walks"""
    out, pending, skipped_run = [], 0, 0
    for no in range(L + 1, len(stops) + 1):
        st = stops[no - 1]; pending += st["w"]
        if no not in keptset: skipped_run += 1; continue
        raw = st["d"] if skipped_run == 1 and st["d"] is not None else pending
        out.append(int(math.ceil(raw * factor / 100 - 1e-9))); pending = skipped_run = 0
    return out

def plans(stops, L, no=None):
    no = L + 1 if no is None else no
    if no > len(stops): yield []; return
    for rest in plans(stops, L, no + 1):
        yield [no] + rest
        if not stops[no - 1]["must"] and no != len(stops): yield rest

def expect(case):
    s = case["set"]; raw = case["stops"]
    used = [(i, x) for i, x in enumerate(raw) if any(x[k].strip() for k in ("name", "p", "s", "w", "d"))]
    stops = [{"p": int(x["p"]), "s": int(x["s"]), "w": int(x["w"]), "d": int(x["d"]) if x["d"] else None, "must": x["must"]} for _, x in used]
    start = hm(s["start"]); D = (hm(s["finish"]) - start) % 1440
    factor = 100 + int(s["pct"]) * (1 if s["dir"] == "slower" else -1)
    name = lambda no: used[no - 1][1]["name"].strip() or f"Stop {used[no-1][0] + 1}"
    q = case["pos"]; L = T = 0
    if q:
        L = [x["id"] for _, x in used].index(q["left"]) + 1 if q["left"] else 0
        t = hm(q["time"]) if q["time"] else None
        if t is None: return {"headline": "No plan yet.", "sub": "Tap Leaving now, or type the time you left.", "plan": []}
        allowed = {(start + k) % 1440: k for k in range(-60, D + 361)}
        if t not in allowed:
            c = lambda m: clock(m % 1440, 0)
            return {"headline": "No plan yet.", "sub": f"{c(t)} is not during this tour, which runs {c(start)} to {c(start + D)}. Use a time from 1 hour before the start to 6 hours after the finish.", "plan": []}
        T = allowed[t]
    n = len(stops)
    if L == n:
        return {"headline": "Tour over: finished " + (f"{T-D} min late." if T > D else f"{D-T} min early." if T < D else "right on time."), "sub": "", "plan": []}
    rem = list(range(L + 1, n + 1))
    finish0 = T + sum(path(stops, L, set(rem), factor)) + sum(stops[j-1]["p"] for j in rem)
    cands = []
    for kept in plans(stops, L):
        walk = sum(path(stops, L, set(kept), factor))
        P = sum(stops[j-1]["p"] for j in kept); S = sum(stops[j-1]["s"] for j in kept)
        skipped = [j for j in rem if j not in kept]
        fits = T + walk + S <= D
        cut = max(0, T + walk + P - D) if fits else P - S
        neg = tuple(-j for j in skipped)
        key = (0, len(skipped), cut, -(P - cut), neg) if fits else (1, walk + S, len(skipped), -P, neg)
        cands.append((key, kept, skipped, cut, fits))
    _, kept, skipped, cut, fits = min(cands, key=lambda c: c[0])
    cush = {j: stops[j-1]["p"] - stops[j-1]["s"] for j in kept}
    level = 0
    while sum(max(0, c - level) for c in cush.values()) > cut: level += 1
    take = {j: max(0, c - level) for j, c in cush.items()}
    extra = cut - sum(take.values())
    for j in sorted(kept, reverse=True):
        if extra and cush[j] >= level: take[j] += 1; extra -= 1
    assert extra == 0
    t, rows = T, {}
    for j, w in zip(kept, path(stops, L, set(kept), factor)):
        a = t + w; talk = stops[j-1]["p"] - take[j]; t = a + talk; rows[j] = (w, a, t, talk, take[j])
    todo = []
    if skipped:
        ns = [name(j) for j in skipped]
        todo.append("skip " + (" and ".join(ns) if len(ns) < 3 else ", ".join(ns[:-1]) + " and " + ns[-1]))
    if cut: todo.append(f"trim {cut} min of talk")
    joined = "; ".join(todo); joined = joined[:1].upper() + joined[1:]
    if fits: head = f"{joined or 'Keep everything'}. Finish {clock(t, start)}, {late(t - D)}."
    else: head = f"Even the shortest version is {t-D} min late. " + (joined + ". " if joined else "") + f"Finish {clock(t, start)}."
    items = []
    for j in rem:
        idx = used[j-1][0] + 1
        if j in skipped: items.append(f"{idx}. {name(j)}: SKIP"); continue
        w, a, lv, talk, tk = rows[j]
        items.append(f"{idx}. {name(j)}{' (must keep)' if stops[j-1]['must'] else ''}Walk {w} min. Arrive {clock(a, start)}, leave {clock(lv, start)}.Talk {talk} min{f' ({tk} less than planned)' if tk else ''}.")
    return {"headline": head, "sub": f"Fixed finish {clock(D, start)}. If you change nothing: finish {clock(finish0, start)}, {late(finish0 - D)}.", "plan": items}

def random_case(r, i):
    n = 15 if i % 25 == 0 else r.randint(1, 9)
    small = r.random() < 0.4   # small numbers produce many ties
    stops = []
    for k in range(n):
        p = r.choice([0, 2, 3, 4, 5]) if small else r.randint(0, 40)
        sh = r.randint(max(0, p - 3), p) if small else r.randint(0, p)
        w = r.randint(0, 3 if small else 15)
        d = str(r.randint(0, 6 if small else 25)) if r.random() < 0.35 else ""
        stops.append({"id": k + 1, "name": r.choice(["", f"S{k+1}", f"Old <b>{k+1}</b> & co"]), "p": str(p), "s": str(sh), "w": str(w), "d": d, "wf": "", "df": "", "must": r.random() < 0.25, "sample": False})
    start = r.choice([r.randrange(1440), r.randrange(1350, 1440)])
    D = r.randint(1, 720) if r.random() < 0.15 else None
    total = sum(int(x["p"]) + int(x["w"]) for x in stops)
    if D is None: D = min(720, max(1, total + r.randint(-20, 30)))
    hhmm = lambda m: f"{(m % 1440) // 60:02d}:{m % 60:02d}"
    dr = r.choice(["slower", "faster"]); pct = r.choice([0, 0, 10, 15, 33, r.randint(0, 200 if dr == "slower" else 50)])
    if dr == "faster": pct = min(pct, 50)
    pos = None
    if r.random() < 0.85:
        L = r.choice([0, r.randint(0, n), r.randint(0, max(0, n - 1))])
        planned = sum(int(x["p"]) + int(x["w"]) for x in stops[:L])
        off = max(-170, min(1250, planned + r.randint(-15, 45)))
        pos = {"left": L, "time": "" if r.random() < 0.02 else hhmm(start + off), "at": 0, "sample": False}
    return {"v": 1, "seq": 20, "set": {"name": "t", "start": hhmm(start), "finish": hhmm(start + D), "pct": str(pct), "dir": dr},
            "touched": {k: True for k in ("name", "start", "finish", "pct", "dir")}, "pos": pos, "stops": stops}

def main(N, seed):
    r = random.Random(seed); bad = 0; seen = {"skip": 0, "trim": 0, "late": 0, "over": 0, "next day": 0, "n15": 0, "refused": 0}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"]); c = b.new_context(viewport={"width": 390, "height": 844})
        c.route(URL + "*", lambda q: q.fulfill(body=HTML, content_type="text/html; charset=utf-8"))
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(URL)
        for i in range(N):
            case = random_case(r, i); want = expect(case)
            got = pg.evaluate("""([k,v])=>{localStorage.setItem(k,v);dispatchEvent(new StorageEvent('storage',{key:k}));
              const t=i=>document.getElementById(i).textContent;
              return {headline:t('headline'),sub:t('sub'),plan:[...document.querySelectorAll('#plan li')].map(e=>e.textContent)}}""", [KEY, json.dumps(case)])
            if got != want:
                bad += 1
                if bad < 4: print("DIFF", i, json.dumps(case), "\n got", got, "\n want", want)
            h = want["headline"]; seen["skip"] += "kip " in h; seen["trim"] += "rim " in h; seen["late"] += h.startswith("Even"); seen["over"] += h.startswith("Tour over")
            seen["next day"] += "next day" in json.dumps(want); seen["n15"] += len(case["stops"]) == 15; seen["refused"] += h == "No plan yet."
        b.close()
    print(f"{N} cases, seed {seed}, {bad} differences, script errors {len(errs)}; coverage {seen}")
    sys.exit(1 if bad or errs else 0)
main(int(sys.argv[1]) if len(sys.argv) > 1 else 3000, int(sys.argv[2]) if len(sys.argv) > 2 else 1)
