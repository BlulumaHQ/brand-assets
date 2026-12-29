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

def day_off(st, sid, day):
    for o in st["off"]:
        if o["from"] <= day <= o["to"] and ("only" not in o or sid in o["only"]): return o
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
                moved = bool(mark and mark["to"])
                price = price_on(s, day)
                hit = None if moved else day_off(st, s["id"], day)
                off = hit is not None
                shut = day_off(st, s["id"], mark["to"]) if moved else None
                if off: kind, ch, cr = "off", 0, 0
                elif status == "teacher": kind, ch, cr = "teacher", 0, 0
                elif status == "credit": kind, ch, cr = "credit", price, price
                elif status == "nocredit": kind, ch, cr = "nocredit", price, 0
                else: kind, ch, cr = "lesson", price, 0
                out.append(dict(k=f'{s["id"]}|{day}|{slot["id"]}', sid=s["id"], name=s["name"], date=day, kind=kind, charge=ch, credit=cr,
                                to=(mark["to"] if mark else ""), time=slot["time"], off=(hit["name"] if hit else ""), closed=(shut["name"] if shut else "")))
    ids = {s["id"]: s for s in mine}
    for x in st["extras"]:
        if x["sid"] in ids and month_of(x["date"]) == m:
            out.append(dict(k="x|" + x["id"], sid=x["sid"], name=ids[x["sid"]]["name"], date=x["date"], kind="extra", charge=x["cents"], credit=0, to="", time=x["time"], off="", closed=""))
    out.sort(key=lambda e: (e["date"], e["k"]))
    return out

def bills_of(st, fid): return sorted([b for b in st["bills"] if b["fam"] == fid], key=lambda b: b["month"])

def billed(bills):
    """total per key, and what the latest bill listing it said"""
    total, info = {}, {}
    for b in bills:
        for e in b["snap"]["entries"]:
            total[e["k"]] = total.get(e["k"], 0) + e["charge"] - e["credit"]
            info[e["k"]] = dict(sid=e["sid"], name=e["name"], date=e["date"], kind=e["kind"], month=b["month"])
        for a in b["snap"]["adj"]:
            total[a["k"]] = total.get(a["k"], 0) + a["delta"]
            info[a["k"]] = dict(sid=a["sid"], name=a["name"], date=a["date"], kind=a["kind"], month=b["month"])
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
        net = cur["charge"] - cur["credit"] if cur else 0
        if net - was == 0: continue
        src = cur or info[k]
        h = info.get(k)
        adj.append(dict(k=k, sid=src["sid"], name=src["name"], date=src["date"], delta=net - was, net=net, wasNet=was,
                        was=h["kind"] if h else "", wasMonth=h["month"] if h else "", kind=cur["kind"] if cur else "removed"))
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

MONTHS = "January February March April May June July August September October November December".split()
def why_text(a, money, sent):
    if not a["was"]: return "not on an earlier bill"
    charged = ("lesson", "nocredit", "extra")
    was = "was charged " + money(a["wasNet"]) if a["was"] in charged else {"credit": "was credited", "off": "was a day off", "teacher": "was cancelled", "removed": "was removed from the schedule"}[a["was"]]
    if a["kind"] in charged: now = "now " + money(a["net"]) if a["was"] in charged else ("now charged" if sent else "now to be charged")
    else: now = {"credit": "now credited (absent)", "off": "now a day off", "teacher": "now cancelled by teacher", "removed": "now off the schedule"}[a["kind"]]
    return f'{was} on the {MONTHS[int(a["wasMonth"][5:]) - 1]} {a["wasMonth"][:4]} bill, {now}'

# ---- status texts, spec section 11
WD = "Sun Mon Tue Wed Thu Fri Sat".split()
def nice_date(s):
    d = D(s)
    return f"{WD[sunday0(d)]} {d.day} {MONTHS[d.month - 1][:3]} {d.year}"
def month_title(m): return f"{MONTHS[int(m[5:]) - 1]} {m[:4]}"

WORDS = dict(lesson="lesson", extra="extra lesson", teacher="cancelled by teacher, not charged", credit="absent, credit", nocredit="absent, no credit")
def kind_text(e, sent):
    t = f'no lesson ({e["off"]})' if e["kind"] == "off" else WORDS[e["kind"]]
    if e["to"]:
        t += ", moved to " + nice_date(e["to"])
        if e["closed"]:
            extra = "" if e["charge"] - e["credit"] == 0 else (", still charged" if sent else ", still to be charged")
            t += f" (studio marked closed that day{extra})"
    return t

def statement_line(e, sent, money):
    line = "  " + nice_date(e["date"]) + (" " + e["time"] if e["time"] else "") + "  " + kind_text(e, sent)
    if e["kind"] not in ("off", "teacher"): line += "  " + money(e["charge"])
    if e["credit"]: line += "  credit -" + money(e["credit"])
    return line

def on_sent_bill(st, fid, key):
    """(money now held by sent bills, month of the bill that last took it from nothing to something)"""
    running, since = 0, ""
    for b in bills_of(st, fid):
        d = sum(e["charge"] - e["credit"] for e in b["snap"]["entries"] if e["k"] == key) + sum(a["delta"] for a in b["snap"]["adj"] if a["k"] == key)
        if running <= 0 < running + d: since = b["month"]
        running += d
    return running, since

def moved_tag(st, fid, e, money):
    held, since = on_sent_bill(st, fid, e["k"])
    net = e["charge"] - e["credit"]
    month = e["date"][:7]
    bills = bills_of(st, fid)
    if net == 0:
        tag = "credit given" if e["kind"] == "credit" else "no charge" if e["kind"] in ("lesson", "nocredit", "extra") else "not charged"
        return tag, (f"{money(held)} was on the {month_title(since)} bill; it comes off the next bill" if held > 0 else "")
    if held > 0:
        return f"billed in {month_title(since)}", ("" if held == net else f"now {money(net)}; the difference goes on the next bill")
    if bills and bills[-1]["month"] >= month: return "will be on the next bill", ""
    return f"will be on the {month_title(month)} bill", ""

def moved_into(st, fid, month):
    fam = [f for f in st["families"] if f["id"] == fid][0]
    found = []
    for x in st["marks"]:
        src = x["date"][:7]
        if not x["to"] or x["to"][:7] != month or src == month or src < fam["start"]: continue
        key = f'{x["sid"]}|{x["date"]}|{x["slot"]}'
        found += [e for e in month_lessons(st, fam, src) if e["k"] == key]
    return sorted(found, key=lambda e: (e["to"], e["k"]))

def moved_line(st, fid, e, money):
    """the text of the month view's row for a lesson moved into the month, top to bottom"""
    tag, detail = moved_tag(st, fid, e, money)
    second = "moved from " + nice_date(e["date"]) + dict(teacher=", cancelled by teacher", credit=", absent", nocredit=", absent, no credit").get(e["kind"], "")
    if e["closed"]: second += " (studio marked closed that day)"
    rows = [nice_date(e["to"]) + " " + e["name"], second] + ([detail] if detail else []) + [tag]
    return "\n".join(rows)

def skipped_text(st, fid, month):
    fam = [f for f in st["families"] if f["id"] == fid][0]
    now = {e["k"]: e["charge"] - e["credit"] for e in month_lessons(st, fam, month)}
    total, info = billed(bills_of(st, fid))
    keys = set(now) | {k for k in total if info[k]["date"][:7] == month}
    went = any(total.get(k, 0) > 0 or (k not in now and total.get(k, 0)) for k in keys)
    waits = any(now.get(k, 0) != total.get(k, 0) for k in keys)
    return "No bill was sent for this month." + (" Its lessons went on a later bill." if went else "") + (" What is not on a bill yet will be on the next bill." if waits else "")
