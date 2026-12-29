"""Second implementation of test/spec.md (dates from the standard library). Not a port of the app code."""
from datetime import date

def person(a):
    return " ".join(a.split()).lower()

def written(p):
    return "A:" + person(p["a"]) if p["t"] == "A" else p["t"]

RANK = {"L": 0, "R": 1, "ON": 2, "A": 3, "OFF": 4, "STOCK": 5}

def plain(p):
    return "OFF" if p.startswith("OFF") else p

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

            def move(anchor, kind, frm, to, a, b):
                group = f"{pid}|{unit}|{plain(frm)}>{plain(to)}"
                mine.append(dict(key=group + "|" + anchor, group=group, pid=pid, unit=unit, kind=kind, to=to, a=a, b=b, **{"from": frm}))

            for pos, entries in used:
                if len(entries) > 1:
                    flag("TWICE", pid, unit, scenes[pos]["id"])
                for e in entries:
                    if e["e"]["t"] == "U":
                        flag("NOEND", pid, unit, e["id"])
                    if e["e"]["t"] == "X" and per == 0:
                        flag("USEDUP", pid, unit, e["id"])
            wing = prop.get("wing", "")
            off, uses_off = "OFF" + wing, False
            first_pos = used[0][0]
            first = used[0][1][0]
            start = written(first["s"])
            opening = start
            if start == "ON" and first_pos > 0:
                opening, uses_off = off, True
                move(first["id"], "set", off, "ON", -1, first_pos)
            preset.append(dict(pid=pid, unit=unit, loc=opening))

            for (i, before), (j, after) in zip(used, used[1:]):
                d = before[-1]["e"]
                arrive = after[0]
                w = written(arrive["s"])
                if d["t"] == "U":
                    continue
                if d["t"] == "X":
                    if per > 0:
                        move(arrive["id"], "fresh", "STOCK", w, i, j)
                    continue
                dep = written(d)
                if dep == w:
                    if dep == "ON" and j > i + 1:
                        stays.append(dict(pid=pid, unit=unit, a=i, b=j, n=j - i - 1))
                    continue
                move(arrive["id"], "move", dep, w, i, j)

            last_pos, last_entries = used[-1]
            last = last_entries[-1]
            close = written(last["e"])
            if close == "ON" and last_pos < S - 1:
                home = start if start in ("L", "R") else off
                uses_off = uses_off or home == off
                move(last["id"] + ".s", "strike", "ON", home, last_pos, last_pos + 1)
                close = home

            if uses_off and not wing:
                flag("NOWING", pid, unit, pid)
            if close != opening:
                frm = "STOCK" if close == "X" and per > 0 else close
                reset.append({"pid": pid, "unit": unit, "from": frm, "to": opening})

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
                m["_order"] = (m["a"], RANK["A" if m["from"].startswith("A:") else plain(m["from"])], m["b"], index, unit)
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
    unlisted = []
    ids = {s["id"] for s in scenes}
    for p in show["props"]:
        placed = len({u["unit"] for u in p["uses"] if u["scene"] in ids})
        if placed < p["qty"]:
            unlisted.append(dict(pid=p["id"], placed=placed, qty=p["qty"]))
    return dict(moves=moves, flags=flags, stays=stays, unlisted=unlisted, preset=preset, reset=reset, buy=buy,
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

def pairs(A, B):
    """after key -> before move"""
    old = {m["key"]: m for m in A}
    out = {m["key"]: old[m["key"]] for m in B if m["key"] in old}
    taken = {m["key"] for m in out.values()}
    order = lambda m: (m["a"], m["b"])
    spare = {}
    for m in sorted(A, key=order):
        if m["key"] not in taken:
            spare.setdefault(m["group"], []).append(m)
    for m in sorted(B, key=order):
        if m["key"] not in out and spare.get(m["group"]):
            out[m["key"]] = spare[m["group"]].pop(0)
    return out

def carry(before, after):
    A, B = compute(before)["moves"], compute(after)["moves"]
    pr = pairs(A, B)
    names = after["assign"]
    assign = {}
    for m in B:
        k = pr[m["key"]]["key"] if m["key"] in pr else m["key"]
        if k in names:
            assign[m["key"]] = names[k]
    taken = {m["key"] for m in pr.values()}
    return dict(assign=assign, lost=[dict(key=m["key"], who=names[m["key"]]) for m in A if m["key"] not in taken and m["key"] in names])

def fix_inter(scenes, notes):
    if scenes and scenes[-1]["inter"]:
        scenes[-1]["inter"] = False
        if len(scenes) < 2:
            notes.append({"t": "removed"})
        else:
            notes.append({"t": "merged" if scenes[-2]["inter"] else "moved", "to": scenes[-2]["id"]})
            scenes[-2]["inter"] = True

def remove_scene(show, sid):
    notes = []
    at = [i for i, s in enumerate(show["scenes"]) if s["id"] == sid]
    if not at:
        return notes
    i = at[0]
    gone = show["scenes"].pop(i)
    for p in show["props"]:
        p["uses"] = [u for u in p["uses"] if u["scene"] != sid]
    if gone["inter"] and show["scenes"]:
        if i == 0:
            notes.append({"t": "removed"})
        else:
            prev = show["scenes"][i - 1]
            if i < len(show["scenes"]):
                notes.append({"t": "merged" if prev["inter"] else "moved", "to": prev["id"]})
            prev["inter"] = True
    fix_inter(show["scenes"], notes)
    return notes

def diff(before, after):
    A = compute(before)
    B = compute(dict(after, assign=carry(before, after)["assign"]))
    pr = pairs(A["moves"], B["moves"])
    renamed = {m["key"]: k for k, m in pr.items()}
    def label(show, i):
        return "" if i < 0 else show["scenes"][i]["label"]
    def timing(show, m):
        return (label(show, m["a"]), label(show, m["b"]), m["inter"])
    ident = lambda f, ref: f"{f['type']}|{f['pid']}|{f['unit']}|{ref}"
    fa = {ident(f, renamed.get(f["ref"], f["ref"]) if f["type"] in ("QUICK", "NOSTRIKE") else f["ref"]): ident(f, f["ref"]) for f in A["flags"]}
    fb = {ident(f, f["ref"]) for f in B["flags"]}
    gone = [m for m in A["moves"] if m["key"] not in renamed]
    return dict(added=sorted(m["key"] for m in B["moves"] if m["key"] not in pr),
                removed=sorted(m["key"] for m in gone),
                retimed=sorted(m["key"] for m in B["moves"] if m["key"] in pr and timing(before, pr[m["key"]]) != timing(after, m)),
                dropped=sorted(m["key"] for m in gone if m["who"]),
                flagsNew=sorted(fb - set(fa)), flagsGone=sorted(v for k, v in fa.items() if k not in fb))
