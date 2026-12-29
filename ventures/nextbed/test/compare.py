"""Random gardens driven through random event sequences; app logic vs reference after every event.
python3 compare.py [scenarios] [seed]"""
import json, random, subprocess, sys, pathlib, datetime as dt, collections
from reference import Model, SIZES, from_legacy
HERE = pathlib.Path(__file__).parent
NAMES = ["Ana", "Bo Li", "Cy-Ann Fox", "Di", "Eve Marie de la Cruz", "Fay", "Gus O'Hara", "Hal", "Ida Noor", "Jo", "Kim", "Lu Van Dyke", "Mo", "Ned", "Oz", "Pia", "Quin", "Rae", "Sol", "Tam", "Ulf", "Vi", "Wen", "Xi"]
LABELS = ["1", "2", "3", "10", "A", "a", "B7", "north bed"]

def iso(d): return d.isoformat()

def gen(rng, model, today, used):
    g = model.g
    d = dt.date.fromisoformat(today)
    around = lambda lo, hi: iso(d + dt.timedelta(days=rng.randint(lo, hi)))
    def some_date(lo=-30):
        r = rng.random()
        if r < 0.03: return rng.choice(["2027-02-30", "", "1999-12-31", "2101-01-01", "2027-13-01", "nope"])
        return around(lo, 0) if r < 0.93 else around(1, 40)
    def plot():
        live = [p["label"] for p in g.plots if not p["retired"]]
        return rng.choice(live) if live and rng.random() < 0.95 else rng.choice(["nope", "zz"])
    def who(status):
        pool = [p["name"] for p in g.people if p["status"] == status]
        if pool and rng.random() < 0.93: return rng.choice(pool)
        return rng.choice([p["name"] for p in g.people] or ["ghost"])
    def fresh():
        left = [n for n in NAMES if n not in used]
        if not left: left = ["P%d" % len(used)]
        n = rng.choice(left); used.add(n); return n
    money = lambda: rng.choice(["0", "40", "40.5", "12.34", "0.01", "", "-1", "1.234", "abc", "100000", "100000.01", ".5"]) if rng.random() < .35 else "35"
    hours = lambda: rng.choice(["0", "0.25", "1.5", "8", "24", "24.25", "", "-2", "0.1", "2.75", "1000", "1001", ".5", ".25", "."]) if rng.random() < .45 else rng.choice(["1", "2.5", "3.75"])
    nplots = sum(not p["retired"] for p in g.plots)
    offered = [p["label"] for p in g.plots if not p["retired"] and g.live_for_plot(p)]
    sugg = [(r[0]["label"], r[1]["name"]) for r in g.suggestions() if r[1]]
    W = collections.OrderedDict(addPlot=8 if nplots < 6 else 1, editPlot=2, retirePlot=1, addPerson=14 if len(g.waitlist()) < 9 else 4, editPerson=3, hold=5,
                                release=4, removePerson=3, addGardener=4, offer=18, outcome=18 if offered else 1, giveUp=5, editGardener=4, logHours=5,
                                renew=3, markPaid=4, newSeason=1, settings=3, undo=6)
    t = rng.choices(list(W), list(W.values()))[0]
    e = {"type": t}
    if t == "addPlot": e.update(label=rng.choice(LABELS + [" ", "x" * 21]), size=rng.choice(SIZES))
    elif t == "editPlot": e.update(plot=plot(), label=rng.choice(LABELS), size=rng.choice(SIZES))
    elif t == "retirePlot": e.update(plot=plot())
    elif t in ("addPerson", "editPerson"):
        if t == "editPerson": e["person"] = who("waiting")
        name = fresh() if t == "addPerson" or rng.random() < .3 else e["person"]
        if rng.random() < .02: name = "  "
        e.update(name=name, contact="c@x.org", note="", joined=some_date(-400 if rng.random() < .7 else 0),
                 accepts=rng.sample(SIZES, rng.choice([0, 1, 1, 2, 2, 3]) if rng.random() < .1 else rng.randint(1, 3)))
    elif t == "hold": e.update(person=who("waiting"), reason=rng.choice(["away", "surgery  recovery", "", "moving"]))
    elif t == "release": e.update(person=who("waiting"))
    elif t == "removePerson": e.update(person=who("waiting"), reason=rng.choice(["", "moved"]))
    elif t == "addGardener": e.update(plot=plot(), name=fresh(), contact="", note="")
    elif t == "offer":
        if sugg and rng.random() < .9: pl, pe = rng.choice(sugg)
        else: pl, pe = plot(), who("waiting")
        made = some_date(-20)
        try: by = iso(dt.date.fromisoformat(made) + dt.timedelta(days=rng.choice([-1, 0, 1, 3, 7, 7, 7, 14, 365, 366] if rng.random() < .3 else [7, 3])))
        except ValueError: by = around(0, 7)
        e.update(plot=pl, person=pe, made=made, replyBy=by, pastOk=rng.random() < .6)
    elif t == "outcome": e.update(plot=rng.choice(offered) if offered and rng.random() < .93 else plot(), result=rng.choice(["accepted", "declined", "noreply", "noreply", "withdrawn"]))
    elif t == "giveUp": e.update(person=who("gardener"))
    elif t == "editGardener":
        p = who("gardener")
        cur = next((x for x in g.people if x["name"] == p), None)
        e.update(person=p, name=p, contact="", note="", fee=money(), hours=hours(),
                 paid=rng.choice(["0", "0", money(), money()]), paidOn=rng.choice(["", some_date(), some_date(), (cur or {}).get("paid") or ""]))
    elif t == "logHours": e.update(person=who("gardener"), date=some_date(), hours=hours())
    elif t == "renew": e.update(person=who("gardener"))
    elif t == "markPaid": e.update(person=who("gardener"), paidOn=some_date(), amount=rng.choice(["35", "10", "12.5", "40", money()]))
    elif t == "settings":
        e.update(gardenName="G", replyDays=rng.choice(["1", "7", "14", "60", "61", "0", "", "x"]), onDecline=rng.choice(["keep", "end"]),
                 onNoReply=rng.choice(["keep", "end"]), fee=money(), hours=hours())
    return e

def scenario(seed):
    rng = random.Random(seed)
    start = dt.date(2026, 12, 1) + dt.timedelta(days=rng.randint(0, 120))
    today, m, used, steps, want = start, Model(iso(start)), set(), [], []
    for _ in range(rng.randint(40, 140)):
        if rng.random() < .2: today += dt.timedelta(days=rng.choice([1, 1, 3, 7, 8, 9, 30, 200]))
        e = gen(rng, m, iso(today), used)
        ok = m.step(e, iso(today))
        steps.append([e, iso(today)])
        want.append({"ok": ok, "view": json.loads(json.dumps(m.g.view(iso(today))))})
    return {"start": iso(start), "steps": steps}, want

def legacy(seed):
    """Random data as the previous version saved it (paid date only)."""
    rng, n = random.Random(seed), 0
    season = rng.randint(2025, 2028)
    money = lambda: rng.choice([0, 0, 1, 3550, 4000, 5000, 10_000_000, rng.randint(0, 100000)])
    s = {"app": "nextbed", "v": 1, "n": 0, "sample": False, "trying": False,
         "settings": {"gardenName": "G", "replyDays": 7, "onDecline": "keep", "onNoReply": "keep", "fee": money(), "reqQ": rng.randint(0, 40), "season": season},
         "plots": [], "people": [], "offers": [], "history": []}
    for i in range(rng.randint(0, 12)):
        n += 1; pid = "L%d" % n
        s["plots"].append({"id": pid, "n": n, "label": str(i), "size": "full", "openSince": "2025-01-01", "retired": False})
        n += 1
        s["people"].append({"id": "P%d" % n, "n": n, "name": "G%d" % i, "contact": "", "note": "", "joined": "2025-01-01", "accepts": ["full"],
                            "status": "gardener", "hold": None, "movedOn": None, "moveN": 0, "plotId": pid, "since": "2025-01-01", "fee": money(),
                            "paidOn": rng.choice([None, "2026-03-01"]), "reqQ": rng.randint(0, 40), "hours": [], "renewedSeason": rng.choice([season, season - 1])})
    s["n"] = n
    return s

def run_legacy(count, base):
    olds = [legacy(base + i) for i in range(count)]
    got = json.loads(subprocess.run(["node", str(HERE / "harness.js")], input=json.dumps([{"legacy": o, "today": "2026-12-29"} for o in olds]), capture_output=True, text=True, check=True).stdout)
    fails = []
    for i, (o, r) in enumerate(zip(olds, got)):
        want = json.loads(json.dumps(from_legacy(o).view("2026-12-29")))
        bad = [k for k in ("gardeners", "totals", "preview", "plots") if want[k] != r["view"][k]]
        if bad or not r["stable"] or not r["kept"]:
            fails.append((base + i, bad, r["stable"], r["kept"]))
    return fails

def run(seeds):
    pairs = [scenario(s) for s in seeds]
    got = json.loads(subprocess.run(["node", str(HERE / "harness.js")], input=json.dumps([p[0] for p in pairs]), capture_output=True, text=True, check=True).stdout)
    fails, steps, stats = [], 0, collections.Counter()
    for seed, (sc, want), res in zip(seeds, pairs, got):
        for i, (w, g) in enumerate(zip(want, res)):
            steps += 1
            e = sc["steps"][i][0]
            if w["ok"]:
                stats[e["type"] + (":" + e["result"] if e["type"] == "outcome" else "")] += 1
            else: stats["refused"] += 1
            for x in w["view"]["sugg"]:
                for row in x[3]: stats["passed:" + row[2]] += 1
            bad = [k for k in w["view"] if w["view"][k] != g["view"][k]]
            if w["ok"] != g["ok"] or g["roundtrip"] is not True or bad:
                k = bad[0] if bad else None
                fails.append((seed, i, e, "ok", w["ok"], g["ok"], "roundtrip", g["roundtrip"], k, k and w["view"][k], k and g["view"][k]))
                break
    return steps, fails, stats

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 600
    base = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    total, fails, stats = 0, [], collections.Counter()
    for i in range(0, n, 50):
        a, b, c = run(range(base + i, base + min(n, i + 50)))
        total += a; fails += b; stats += c
    old = run_legacy(n, base)
    print("older-data upgrade cases", n, "failed", len(old), old[:3])
    fails += old
    print("scenarios", n, "events compared", total, "scenarios failed", len(fails))
    for f in fails[:3]: print(f)
    print(dict(sorted(stats.items())))
    sys.exit(bool(fails))
