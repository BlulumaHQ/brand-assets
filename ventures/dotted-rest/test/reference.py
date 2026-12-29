"""Second implementation of spec.md, written from the spec only (day-by-day walk, datetime.date)."""
from datetime import date, timedelta

def D(s): return date.fromisoformat(s)
def month_of(s): return s[:7]
def next_month(m):
    y, mo = int(m[:4]), int(m[5:])
    return f"{y+1:04d}-01" if mo == 12 else f"{y:04d}-{mo+1:02d}"
def days_of(m):
    d = D(m + "-01")
    while d.isoformat()[:7] == m:
        yield d
        d += timedelta(days=1)
def sunday0(d): return d.isoweekday() % 7

def price_on(student, day):
    dated = [r for r in student["rates"] if r["from"] and r["from"] <= day]
    if dated:
        return max(dated, key=lambda r: r["from"])["cents"]
    return [r for r in student["rates"] if r["from"] == ""][0]["cents"]

def has_lesson(s, slot, d):
    i = d.isoformat()
    if sunday0(d) != slot["wd"] or i < s["first"]: return False
    if s["last"] and i > s["last"]: return False
    if slot["from"] and i < slot["from"]: return False
    if slot["until"] and i > slot["until"]: return False
    if s["every"] == 2 and ((d - D(s["first"])).days // 7) % 2 == 1: return False
    return True

def day_off(st, day):
    for o in st["off"]:
        if o["from"] <= day <= o["to"]: return o
    return None

def month_lessons(st, fam, m):
    """every lesson and extra of the family that month m bills"""
    if m < fam["start"]: return []
    out = []
    mine = [s for s in st["students"] if s["fam"] == fam["id"]]
    marks = {(x["sid"], x["date"], x["slot"]): x for x in st["marks"]}
    for d in days_of(m):
        day = d.isoformat()
        for s in mine:
            for slot in s["slots"]:
                if not has_lesson(s, slot, d): continue
                mark = marks.get((s["id"], day, slot["id"]))
                status = mark["status"] if mark else ""
                actual = (mark["to"] if mark and mark["to"] else day)
                price = price_on(s, day)
                off = day_off(st, actual)
                if off: kind, ch, cr = "off", 0, 0
                elif status == "teacher": kind, ch, cr = "teacher", 0, 0
                elif status == "credit": kind, ch, cr = "credit", price, price
                elif status == "nocredit": kind, ch, cr = "nocredit", price, 0
                else: kind, ch, cr = "lesson", price, 0
                out.append(dict(k=f'{s["id"]}|{day}|{slot["id"]}', sid=s["id"], name=s["name"], date=day, kind=kind, charge=ch, credit=cr,
                                to=(mark["to"] if mark else "")))
    ids = {s["id"]: s for s in mine}
    for x in st["extras"]:
        if x["sid"] in ids and month_of(x["date"]) == m:
            out.append(dict(k="x|" + x["id"], sid=x["sid"], name=ids[x["sid"]]["name"], date=x["date"], kind="extra", charge=x["cents"], credit=0, to=""))
    out.sort(key=lambda e: (e["date"], e["k"]))
    return out

def bills_of(st, fid): return sorted([b for b in st["bills"] if b["fam"] == fid], key=lambda b: b["month"])

def billed(bills):
    total, info = {}, {}
    for b in bills:
        for e in b["snap"]["entries"]:
            v = e["charge"] - e["credit"]
            if v:
                total[e["k"]] = total.get(e["k"], 0) + v; info[e["k"]] = e
        for a in b["snap"]["adj"]:
            total[a["k"]] = total.get(a["k"], 0) + a["delta"]; info[a["k"]] = a
    return total, info

def draft(st, fam, m):
    bills = bills_of(st, fam["id"])
    total, info = billed(bills)
    entries = month_lessons(st, fam, m)
    here = {e["k"] for e in entries}
    older = {}
    x = fam["start"]
    while x < m:
        for e in month_lessons(st, fam, x): older[e["k"]] = e
        x = next_month(x)
    adj = []
    for k in set(older) | {k for k in total if k not in here}:
        cur = older.get(k)
        was = total.get(k, 0)
        delta = (cur["charge"] - cur["credit"] if cur else 0) - was
        if delta == 0: continue
        src = cur or info[k]
        if not cur: why = "removed"
        elif cur["kind"] in ("off", "teacher", "credit"): why = cur["kind"]
        elif was == 0: why = "charged"
        else: why = "changed"
        adj.append(dict(k=k, sid=src["sid"], name=src["name"], date=src["date"], delta=delta, why=why))
    adj.sort(key=lambda a: (a["date"], a["k"]))
    used = {p["id"] for b in bills for p in b["snap"]["pays"]}
    pays = sorted([p for p in st["pays"] if p["fam"] == fam["id"] and p["id"] not in used], key=lambda p: (p["date"], p["id"]))
    r = dict(entries=entries, adj=adj, pays=[dict(id=p["id"], date=p["date"], cents=p["cents"]) for p in pays])
    r["prev"] = bills[-1]["snap"]["due"] if bills else fam["opening"]
    r["count"] = sum(1 for e in entries if e["kind"] not in ("off", "teacher"))
    r["lessons"] = sum(e["charge"] for e in entries)
    r["credits"] = sum(e["credit"] for e in entries)
    r["adjust"] = sum(a["delta"] for a in adj)
    r["paid"] = sum(p["cents"] for p in pays)
    r["due"] = r["prev"] + r["lessons"] - r["credits"] + r["adjust"] - r["paid"]
    return r

def view(st, fid, m):
    fam = [f for f in st["families"] if f["id"] == fid][0]
    bills = bills_of(st, fid)
    for b in bills:
        if b["month"] == m: return "sent", b["snap"]
    if m < fam["start"]: return "before", None
    if bills and m < bills[-1]["month"]: return "skipped", None
    return "draft", draft(st, fam, m)

def can_send(st, fid, m, today):
    status, s = view(st, fid, m)
    if status != "draft" or m > next_month(today[:7]): return False
    return bool(s["entries"] or s["adj"] or s["pays"] or s["prev"])

def send(st, fid, m, today, bid):
    assert can_send(st, fid, m, today)
    snap = view(st, fid, m)[1]
    st["bills"].append(dict(id=bid, fam=fid, month=m, sentOn=today, snap=snap))

def unsend(st, bid):
    b = [x for x in st["bills"] if x["id"] == bid][0]
    assert bills_of(st, b["fam"])[-1]["id"] == bid
    st["bills"].remove(b)

def pending(st, fid):
    bills = bills_of(st, fid)
    if not bills: return []
    fam = [f for f in st["families"] if f["id"] == fid][0]
    return draft(st, fam, next_month(bills[-1]["month"]))["adj"]

def balance_now(st, fid):
    bills = bills_of(st, fid)
    fam = [f for f in st["families"] if f["id"] == fid][0]
    base = bills[-1]["snap"]["due"] if bills else fam["opening"]
    used = {p["id"] for b in bills for p in b["snap"]["pays"]}
    return base - sum(p["cents"] for p in st["pays"] if p["fam"] == fid and p["id"] not in used)

def callouts(st, m):
    days = list(days_of(m))
    five = [w for w in range(7) if sum(1 for d in days if sunday0(d) == w) == 5]
    notes = []
    for s in st["students"]:
        for slot in s["slots"]:
            n = sum(1 for d in days if has_lesson(s, slot, d))
            if (s["every"] == 1 and n == 5) or (s["every"] == 2 and n == 3): notes.append((s["id"], slot["wd"]))
    return five, notes
