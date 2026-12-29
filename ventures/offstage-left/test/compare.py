"""Random shows (with scene reorder, delete, insert) through the logic extracted from app.html and through reference.py."""
import json, pathlib, random, subprocess, sys, copy
from datetime import date, timedelta
here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import reference as ref

core = (here.parent / "app.html").read_text().split("/*CORE-START*/")[1].split("/*CORE-END*/")[0]
runner = core + r"""
const cases=JSON.parse(require('fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(cases.map(c=>({a:compute(c.before),b:compute(c.after),r:returnsList(c.after,c.today),d:diffShows(c.before,c.after),k:carry(c.before,c.after),del:c.before.scenes.map(x=>{const s=JSON.parse(JSON.stringify(c.before));return {n:removeScene(s,x.id),s:s.scenes}}),fix:(()=>{const s=JSON.parse(JSON.stringify(c.after.scenes)),n=[];fixInter(s,n);return {n,s}})()}))));
"""
ACTORS = ["Maria", "  maria ", "Joe", "JOE", "Ana Lu", "ana   lu", "Zoë"]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000

def place(rng, allowed):
    t = rng.choices(allowed, weights=[4 if x in ("L", "R") else 3 if x == "ON" else 2 if x == "A" else 1 for x in allowed])[0]
    return {"t": t, "a": rng.choice(ACTORS) if t == "A" else ""}

def rand_day(rng):
    return (date(2026, 1, 1) + timedelta(days=rng.randrange(900))).isoformat()

def make(rng, n):
    S = rng.choice([0, 1, 2, 3, 4, 5, 6, 8, 12]) if n % 50 else 60
    scenes = [{"id": f"s{i}", "label": f"Sc {i}", "inter": rng.random() < .18} for i in range(S)]
    props, k = [], 0
    for p in range(rng.randrange(0, 7) if n % 97 else 40):
        qty = rng.choice([1, 1, 1, 2, 3])
        uses = []
        for _ in range(rng.randrange(0, 9) if S else 0):
            k += 1
            e = place(rng, ["L", "R", "ON", "A", "X", "U"])
            uses.append({"id": f"u{k}", "scene": f"s{rng.randrange(S)}", "unit": rng.randint(1, qty), "s": place(rng, ["L", "R", "ON", "A"]), "e": e})
        props.append({"id": f"p{p}", "name": f"Prop {p}", "qty": qty, "note": "", "status": rng.choice(["find", "borrowed", "bought", "made", "ready"]),
                      "from": rng.choice(["", "", "Ann"]), "due": rng.choice(["", rand_day(rng), "2027-01-01"]), "returned": rng.random() < .2,
                      "wing": rng.choice(["", "L", "R"]), "per": rng.choice([0, 0, 1, 2, 7, 99]), "stock": rng.choice([0, 1, 3, 10, 50, 9999]), "uses": uses})
    perfs = rng.choice([1, 2, 4, 8, 500])
    done = {str(i): {} for i in rng.sample(range(1, perfs + 1), rng.randrange(0, min(perfs, 5) + 1))}
    return {"id": "show", "title": "T", "opening": rand_day(rng), "perfs": perfs, "rehLeft": rng.choice([0, 1, 5, 500]), "useReh": rng.random() < .5,
            "sample": False, "perf": 1, "scenes": scenes, "props": props, "assign": {}, "done": done, "ticks": {}}

def change(rng, show):
    s = copy.deepcopy(show)
    ops = []
    for _ in range(rng.randrange(1, 4)):
        op = rng.choice(["reorder", "swap", "delete", "insert", "inter", "rename", "entry", "drop"])
        sc = s["scenes"]
        if op == "insert":
            sc.insert(rng.randrange(len(sc) + 1), {"id": f"n{len(sc)}{rng.randrange(999)}", "label": "New", "inter": False})
        elif op in ("entry", "drop"):
            have = [p for p in s["props"] if p["uses"]]
            if not have:
                continue
            p = rng.choice(have)
            u = rng.choice(p["uses"])
            if op == "drop":
                p["uses"].remove(u)
            else:
                u["s"], u["e"] = place(rng, ["L", "R", "ON", "A"]), place(rng, ["L", "R", "ON", "A", "X", "U"])
        elif not sc:
            continue
        elif op == "reorder":
            rng.shuffle(sc)
        elif op == "swap" and len(sc) > 1:
            i = rng.randrange(len(sc) - 1); sc[i], sc[i + 1] = sc[i + 1], sc[i]
        elif op == "delete":
            gone = sc.pop(rng.randrange(len(sc)))["id"]
            for p in s["props"]:
                p["uses"] = [u for u in p["uses"] if u["scene"] != gone]
        elif op == "inter":
            x = rng.choice(sc); x["inter"] = not x["inter"]
        elif op == "rename":
            rng.choice(sc)["label"] += "b"
        ops.append(op)
    return s, ops

rng = random.Random(68)
cases, ops_seen = [], {}
for n in range(N):
    before = make(rng, n)
    moves = ref.compute(before)["moves"]
    for m in moves:
        if rng.random() < .4:
            before["assign"][m["key"]] = rng.choice(["Sam", "Kit", "Ro"])
    after, ops = change(rng, before)
    for o in ops:
        ops_seen[o] = ops_seen.get(o, 0) + 1
    cases.append({"before": before, "after": after, "today": rand_day(rng)})
out = json.loads(subprocess.run(["node", "-e", runner], input=json.dumps(cases), capture_output=True, text=True, check=True).stdout)

def canon(c):
    """keep the fields the spec defines; order only where the spec orders"""
    mv = [{k: m[k] for k in ("key", "pid", "unit", "kind", "from", "to", "a", "b", "breaks", "inter", "quick", "who")} for m in c["moves"]]
    rs = [{k: r[k] for k in ("pid", "unit", "from", "to")} for r in c["reset"]]
    ps = [{k: r[k] for k in ("pid", "unit", "loc")} for r in c["preset"]]
    bag = lambda l: sorted(json.dumps(x, sort_keys=True) for x in l)
    return dict(moves=mv, flags=bag(c["flags"]), stays=bag(c["stays"]), unlisted=c["unlisted"], preset=ps, reset=rs, buy=c["buy"], remaining=c["remaining"], counts=c["counts"])

fails = 0
tally = {}
for i, (case, got) in enumerate(zip(cases, out)):
    want = dict(a=ref.compute(case["before"]), b=ref.compute(case["after"]), r=ref.returns(case["after"], case["today"]), d=ref.diff(case["before"], case["after"]))
    for part in ("a", "b"):
        w, g = canon(want[part]), canon(got[part])
        for k in w:
            if w[k] != g[k]:
                fails += 1
                if fails < 4: print("case", i, part, k, "\n ref", w[k], "\n app", g[k])
        for m in w["moves"]: tally[m["kind"]] = tally.get(m["kind"], 0) + 1
        for f in want[part]["flags"]: tally[f["type"]] = tally.get(f["type"], 0) + 1
    want["k"] = ref.carry(case["before"], case["after"])
    want["del"] = []
    for x in case["before"]["scenes"]:
        c2 = copy.deepcopy(case["before"])
        want["del"].append({"n": ref.remove_scene(c2, x["id"]), "s": c2["scenes"]})
    sc, notes = copy.deepcopy(case["after"]["scenes"]), []
    ref.fix_inter(sc, notes)
    want["fix"] = {"n": notes, "s": sc}
    for k in ("r", "d", "k", "del", "fix"):
        if want[k] != got[k]:
            fails += 1
            if fails < 4: print("case", i, k, "\n ref", want[k], "\n app", got[k])
    for k, v in want["d"].items(): tally["diff_" + k] = tally.get("diff_" + k, 0) + len(v)
    tally["names_lost"] = tally.get("names_lost", 0) + len(want["k"]["lost"])
    # property: final place (worked out here from the entries) + reset row == preset place, every unit, both implementations
    for part in ("a", "b"):
        show = case["before" if part == "a" else "after"]
        for c in (want[part], got[part]):
            rows = {(r["pid"], r["unit"]): r for r in c["reset"]}
            for x in c["preset"]:
                prop = next(p for p in show["props"] if p["id"] == x["pid"])
                pos = {s_["id"]: n for n, s_ in enumerate(show["scenes"])}
                mine = sorted((pos[u_["scene"]], n, u_) for n, u_ in enumerate(prop["uses"]) if u_["unit"] == x["unit"] and u_["scene"] in pos)
                end = ref.written(mine[-1][2]["e"])
                strike = [m for m in c["moves"] if m["kind"] == "strike" and (m["pid"], m["unit"]) == (x["pid"], x["unit"])]
                if strike: end = strike[0]["to"]
                row = rows.get((x["pid"], x["unit"]))
                if row:
                    ok = row["from"] == end or (row["from"] == "STOCK" and end == "X" and prop["per"] > 0)
                    end = row["to"] if ok else "WRONG-FROM"
                tally["reset_property"] = tally.get("reset_property", 0) + 1
                if end != x["loc"]:
                    fails += 1
                    if fails < 4: print("case", i, "reset property", x, end)

# hand-worked example from spec.md
def u(i, sc, s, e, a="", b=""): return {"id": i, "scene": sc, "unit": 1, "s": {"t": s, "a": a}, "e": {"t": e, "a": b}}
ex = make(random.Random(1), 1)
ex.update(perfs=4, rehLeft=2, useReh=False, done={}, assign={},
          scenes=[{"id": f"s{i}", "label": l, "inter": i == 1} for i, l in enumerate(["1.1", "1.2", "2.1", "2.2"])],
          props=[{"id": "p0", "name": "Letter", "qty": 1, "note": "", "status": "ready", "from": "", "due": "", "returned": False, "per": 2, "stock": 3,
                  "uses": [u("e1", "s0", "L", "R"), u("e2", "s1", "L", "X"), u("e3", "s3", "A", "ON", "Maria")]}])
for impl, c in (("ref", ref.compute(ex)), ("app", json.loads(subprocess.run(["node", "-e", runner], input=json.dumps([{"before": ex, "after": ex, "today": "2026-12-29"}]), capture_output=True, text=True, check=True).stdout)[0]["a"])):
    m = c["moves"]
    ok = [(x["from"], x["to"], x["a"], x["b"], x["breaks"], x["inter"], x["quick"]) for x in m] == [("R", "L", 0, 1, 1, False, True), ("STOCK", "A:maria", 1, 3, 2, True, False)]
    ok = ok and [(r["from"], r["to"]) for r in c["reset"]] == [("ON", "L")] and c["preset"][0]["loc"] == "L" and (c["buy"][0]["need"], c["buy"][0]["buy"], c["buy"][0]["covers"]) == (8, 5, 1)
    ex2 = ref.compute(dict(ex, useReh=True))["buy"][0]
    ok = ok and (ex2["uses"], ex2["need"], ex2["buy"]) == (6, 12, 9)
    if not ok: fails += 1; print("worked example wrong:", impl, c)
print("seen:", tally, ops_seen)
print(f"random cases: {N} (each computed before and after a change, plus returns and change report), failures: {fails}")
sys.exit(1 if fails else 0)
