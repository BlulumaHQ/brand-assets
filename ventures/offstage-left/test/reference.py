"""Second implementation of test/spec.md (dates from the standard library). Not a port of the app code."""
from datetime import date

def person(a):
    return " ".join(a.split()).lower()

def written(p):
    return "A:" + person(p["a"]) if p["t"] == "A" else p["t"]

RANK = {"L": 0, "R": 1, "ON": 2, "A": 3, "OFF": 4, "STOCK": 5}

def tracked_units(show, prop):
    """yield (unit, [(scene position, [entries in list order])])"""
    where = {s["id"]: i for i, s in enumerate(show["scenes"])}
    for unit in range(1, 100):
        scenes = {}
        for e in prop["uses"]:
            if e["unit"] == unit and e["scene"] in where:
                scenes.setdefault(where[e["scene"]], []).append(e)
        if scenes:
            yield unit, sorted(scenes.items())

def compute(show):
    scenes = show["scenes"]
    S = len(scenes)
    moves, flags, stays, preset, reset = [], [], [], [], []

    def flag(kind, pid, unit, ref):
        flags.append(dict(type=kind, pid=pid, unit=unit, ref=ref))

    for index, prop in enumerate(show["props"]):
        pid, per = prop["id"], prop["per"]
        for unit, used in tracked_units(show, prop):
            mine = []

            def move(key, kind, frm, to, a, b):
                mine.append(dict(key=key, pid=pid, unit=unit, kind=kind, to=to, a=a, b=b, **{"from": frm}))

            for pos, entries in used:
                if len(entries) > 1:
                    flag("TWICE", pid, unit, scenes[pos]["id"])
                for e in entries:
                    if e["e"]["t"] == "U":
                        flag("NOEND", pid, unit, e["id"])
                    if e["e"]["t"] == "X" and per == 0:
                        flag("USEDUP", pid, unit, e["id"])
            first_pos = used[0][0]
            first = used[0][1][0]
            start = written(first["s"])
            opening = start
            if start == "ON" and first_pos > 0:
                opening = "OFF"
                move("I|" + first["id"], "set", "OFF", "ON", -1, first_pos)
            preset.append(dict(pid=pid, unit=unit, loc=opening))

            for (i, before), (j, after) in zip(used, used[1:]):
                d = before[-1]["e"]
                arrive = after[0]
                w = written(arrive["s"])
                if d["t"] == "U":
                    continue
                if d["t"] == "X":
                    if per > 0:
                        move(f"F|{arrive['id']}|{w}", "fresh", "STOCK", w, i, j)
                    continue
                dep = written(d)
                if dep == w:
                    if dep == "ON" and j > i + 1:
                        stays.append(dict(pid=pid, unit=unit, a=i, b=j, n=j - i - 1))
                    continue
                move(f"M|{arrive['id']}|{dep}>{w}", "move", dep, w, i, j)

            last_pos, last_entries = used[-1]
            last = last_entries[-1]
            close = written(last["e"])
            if close == "ON" and last_pos < S - 1:
                home = start if start in ("L", "R") else "OFF"
                move(f"S|{last['id']}|{home}", "strike", "ON", home, last_pos, last_pos + 1)
                close = home

            row = None
            if close == "U":
                row = ("U", opening)
            elif close == "X":
                row = ("STOCK" if per > 0 else "X", opening)
            elif opening == "OFF":
                if close == "ON" or close.startswith("A:"):
                    row = (close, "OFF")
            elif close != opening:
                row = (close, opening)
            if row:
                reset.append({"pid": pid, "unit": unit, "from": row[0], "to": row[1]})

            for m in mine:
                lo = max(m["a"], 0)
                m["breaks"] = m["b"] if m["a"] < 0 else m["b"] - m["a"]
                m["inter"] = any(scenes[k]["inter"] for k in range(lo, m["b"]) if k < S - 1)
                m["quick"] = ({m["from"], m["to"]} == {"L", "R"} and m["b"] == m["a"] + 1 and not m["inter"])
                m["who"] = show["assign"].get(m["key"], "")
                if m["quick"]:
                    flag("QUICK", pid, unit, m["key"])
                if m["from"] == "ON" and not m["who"]:
                    flag("NOSTRIKE", pid, unit, m["key"])
                m["_order"] = (m["a"], RANK["A" if m["from"].startswith("A:") else m["from"]], m["b"], index, unit)
                moves.append(m)

    moves.sort(key=lambda m: m["_order"])
    for m in moves:
        del m["_order"]
    remaining = show["perfs"] - len(show["done"])
    uses = remaining + (show["rehLeft"] if show["useReh"] else 0)
    buy = []
    for p in show["props"]:
        if p["per"] > 0:
            need = p["per"] * uses
            buy.append(dict(pid=p["id"], per=p["per"], stock=p["stock"], uses=uses, need=need,
                            buy=need - p["stock"] if need > p["stock"] else 0, covers=p["stock"] // p["per"]))
    counts = dict(moves=len(moves), unassigned=sum(not m["who"] for m in moves),
                  quick=sum(m["quick"] for m in moves), flags=len(flags))
    return dict(moves=moves, flags=flags, stays=stays, preset=preset, reset=reset, buy=buy,
                remaining=remaining, counts=counts)

def days_between(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days

def returns(show, today):
    rows = []
    for i, p in enumerate(show["props"]):
        if not p["returned"] and (p["from"] or p["due"] or p["status"] == "borrowed"):
            rows.append((p["due"] == "", p["due"], i, p["id"]))
    rows.sort()
    return dict(list=[dict(pid=pid, due=due, days=days_between(today, due) if due else None) for _, due, _, pid in rows],
                toOpening=days_between(today, show["opening"]))

def diff(before, after):
    A, B = compute(before), compute(after)
    a = {m["key"]: m for m in A["moves"]}
    b = {m["key"]: m for m in B["moves"]}
    def label(show, i):
        return "" if i < 0 else show["scenes"][i]["label"]
    def timing(show, m):
        return (label(show, m["a"]), label(show, m["b"]), m["inter"])
    ident = lambda f: f"{f['type']}|{f['pid']}|{f['unit']}|{f['ref']}"
    fa, fb = {ident(f) for f in A["flags"]}, {ident(f) for f in B["flags"]}
    removed = [k for k in a if k not in b]
    return dict(added=sorted(k for k in b if k not in a), removed=sorted(removed),
                retimed=sorted(k for k in b if k in a and timing(before, a[k]) != timing(after, b[k])),
                dropped=sorted(k for k in removed if a[k]["who"]),
                flagsNew=sorted(fb - fa), flagsGone=sorted(fa - fb))
