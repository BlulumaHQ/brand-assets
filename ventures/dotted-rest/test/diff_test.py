"""Random studios over consecutive months: the engine cut out of app.html vs reference.py.
usage: python3 diff_test.py [studios] [seed]"""
import sys, json, random, copy, re, pathlib, csv, io
from datetime import date, timedelta
from playwright.sync_api import sync_playwright
import reference as R

HERE = pathlib.Path(__file__).resolve().parent
ENGINE = (HERE.parent / "app.html").read_text().split("/*ENGINE-START*/")[1].split("/*ENGINE-END*/")[0]
N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 2000
SEED = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 1
checks = 0
fails = []

def eq(a, b, what):
    global checks
    checks += 1
    if a != b:
        fails.append(f"{what}: app={a!r} ref={b!r}")
        raise AssertionError(fails[-1])

def iso(d): return d.isoformat()
def month_add(m, k):
    for _ in range(k): m = R.next_month(m)
    return m
def rday(m, rnd): return f"{m}-{rnd.randint(1, 28):02d}"
def shift(day, n): return iso(R.D(day) + timedelta(days=n))

class Gen:
    def __init__(s, rnd):
        s.r = rnd; s.n = 0
    def id(s, p):
        s.n += 1; return f"{p}{s.n}"
    def cents(s): return s.r.choice([0, 1, 99, 2500, 3000, 3333, 4050, 6000, 10000000, s.r.randint(1, 20000)]) if s.r.random() < .9 else s.r.randint(0, 100)
    def slot(s, m):
        r = s.r
        return dict(id=s.id("t"), wd=r.randint(0, 6), time=r.choice(["", "09:00", "16:30"]), len=r.choice([30, 45, 60]),
                    **{"from": rday(month_add(m, r.randint(0, 4)), r) if r.random() < .2 else "", "until": ""})
    def student(s, fid, m):
        r = s.r
        first = shift(m + "-01", r.randint(-40, 45))
        x = dict(id=s.id("s"), fam=fid, name=r.choice(["Ava", "Ben", "=SUM(A1)", 'Q "x", y', "Zoë <b>"]) + str(s.n), first=first,
                 last=shift(first, r.randint(0, 200)) if r.random() < .2 else "", every=r.choice([1, 1, 1, 2]),
                 slots=[s.slot(m) for _ in range(r.choice([1, 1, 1, 2, 3]))], rates=[{"from": "", "cents": s.cents()}])
        if r.random() < .3: x["rates"].append({"from": rday(month_add(m, r.randint(0, 4)), r), "cents": s.cents()})
        return x
    def studio(s):
        r = s.r
        year = r.choice([2026, 2027, 2028, 2099])
        m = f"{year}-{r.randint(1, 12 if year < 2099 else 6):02d}"
        st = dict(v=1, settings=dict(cur="$", mode=r.choice(["advance", "arrears"]), studio=""), families=[], students=[], off=[], marks=[], extras=[], pays=[], bills=[])
        for i in range(r.randint(1, 3)):
            f = dict(id=s.id("f"), name=f"Fam{i}", start=m if r.random() < .85 else month_add(m, 1), opening=r.choice([0, 0, 5000, -2500]))
            st["families"].append(f)
            for _ in range(r.randint(1, 3)): st["students"].append(s.student(f["id"], m))
        for _ in range(r.randint(0, 3)): s.dayoff(st, month_add(m, r.randint(0, 3)))
        return st, m
    def dayoff(s, st, m):
        a = rday(m, s.r)
        o = {"id": s.id("o"), "name": "Break", "from": a, "to": shift(a, s.r.choice([0, 0, 1, 6, 14]))}
        if st["students"] and s.r.random() < .15: o["only"] = [x["id"] for x in s.r.sample(st["students"], s.r.randint(1, len(st["students"])))]
        st["off"].append(o)

def edit(g, st, m0, cur):
    """one random teacher action on the data; returns a label"""
    r = g.r
    around = month_add(m0, max(0, r.randint(cur - 3, cur + 1)))
    op = r.choice(["mark"] * 6 + ["extra", "off", "unoff", "rate", "slot", "pay", "pay", "unpay", "unextra", "last", "newstudent", "every"])
    fam = r.choice(st["families"])
    if op == "mark":
        les = R.month_lessons(st, fam, around)
        les = [e for e in les if e["k"][:2] != "x|"]
        if not les: return "none"
        e = r.choice(les); sid, d, slot = e["k"].split("|")
        st["marks"] = [x for x in st["marks"] if not (x["sid"] == sid and x["date"] == d and x["slot"] == slot)]
        status = r.choice(["", "credit", "nocredit", "teacher"])
        to = shift(d, r.choice([-40, -7, -1, 1, 2, 9, 35, 70])) if r.random() < .3 else ""
        if status or to: st["marks"].append(dict(sid=sid, slot=slot, date=d, status=status, to=to))
    elif op == "extra":
        kids = [s for s in st["students"] if s["fam"] == fam["id"]]
        if kids: st["extras"].append(dict(id=g.id("x"), sid=r.choice(kids)["id"], date=rday(around, r), time="", len=30, cents=g.cents(), note=""))
    elif op == "off": g.dayoff(st, around)
    elif op == "unoff" and st["off"]: st["off"].remove(r.choice(st["off"]))
    elif op == "unextra" and st["extras"]: st["extras"].remove(r.choice(st["extras"]))
    elif op == "rate":
        s = r.choice(st["students"]); d = rday(around, r)
        s["rates"] = [x for x in s["rates"] if x["from"] != d] + [{"from": d, "cents": g.cents()}]
        if r.random() < .15: [x for x in s["rates"] if x["from"] == ""][0]["cents"] = g.cents()
    elif op == "slot":
        s = r.choice(st["students"]); d = rday(around, r)
        how = r.random()
        if how < .5 and len(s["slots"]) < 7:
            old = r.choice(s["slots"])
            if not old["from"] or old["from"] < d: old["until"] = shift(d, -1)
            new = g.slot(m0); new["from"] = d; s["slots"].append(new)
        elif how < .75: r.choice(s["slots"])["wd"] = r.randint(0, 6)
        elif len(s["slots"]) > 1: s["slots"].remove(r.choice(s["slots"]))
    elif op == "pay":
        st["pays"].append(dict(id=g.id("p"), fam=fam["id"], date=rday(around, r), cents=r.choice([100, 2500, 12000, 100000000, -500, r.randint(1, 30000)]), note=""))
    elif op == "unpay":
        used = {p["id"] for b in st["bills"] for p in b["snap"]["pays"]}
        free = [p for p in st["pays"] if p["id"] not in used]
        if free: st["pays"].remove(r.choice(free))
    elif op == "last":
        s = r.choice(st["students"])
        s["last"] = max(s["first"], rday(around, r)) if r.random() < .7 else ""
    elif op == "newstudent": st["students"].append(g.student(fam["id"], around))
    elif op == "every": r.choice(st["students"])["every"] = r.choice([1, 2])
    return op

SNAP = ("entries", "adj", "pays", "prev", "count", "lessons", "credits", "adjust", "paid", "due")
def norm(s):
    out = {k: s[k] for k in SNAP}
    out["entries"] = [{k: e[k] for k in ("k", "sid", "name", "date", "to", "kind", "charge", "credit")} for e in s["entries"]]
    out["pays"] = [{k: p[k] for k in ("id", "date", "cents")} for p in s["pays"]]
    return out

JS = ENGINE + """
window.q=function(st,month){
  var out={fam:{},valid:E.validate(st),csv:E.csv(st,month),call:E.callouts(st,month)};
  st.families.forEach(function(f){var v=E.view(st,f.id,month);
    out.fam[f.id]={status:v.status,snap:v.snap||null,pending:E.pending(st,f.id).adj,balance:E.balanceNow(st,f.id),
      moved:E.movedIn(st,f.id,month).map(function(e){return E.lessonState(st,f.id,e,'$')}),
      skipped:v.status==='skipped'?E.skippedText(st,f.id,month):'',
      text:v.snap?E.statement({month:month,snap:v.snap,cur:'$',studio:'',mode:st.settings.mode,draft:v.status==='draft'}):''}});
  return out};
window.doSend=function(st,f,m,today,id){try{return E.send(st,f,m,today,id)}catch(e){return null}};
"""

def money(c):
    return ("-" if c < 0 else "") + "$" + f"{abs(c)//100:,}.{abs(c)%100:02d}"

def check_view(page, st, m, label):
    got = page.evaluate("([s,m])=>q(s,m)", [st, m])
    eq(got["valid"], "", label + " validate")
    five, notes = R.callouts(st, m)
    DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    eq(got["call"]["five"], [DAYS[w] + "s" for w in five], label + " five weekdays")
    eq(len(got["call"]["notes"]), len(notes), label + " five notes")
    eq([n["sid"] for n in got["call"]["notes"]], [n[0] for n in notes], label + " note students")
    rows = list(csv.reader(io.StringIO(got["csv"])))
    eq(rows[0], "Family,Month,Status,Type,Student,Date,Detail,Amount".split(","), "csv head")
    byfam = {}
    for row in rows[1:]:
        for cell in (row[0], row[4], row[6]): eq(cell[:1] not in "=+-@" or cell == "", True, "formula guard " + cell)
        byfam.setdefault(row[0], []).append(row)
    cents = lambda t: round(float(t) * 100)
    for f in st["families"]:
        g = got["fam"][f["id"]]
        status, s = R.view(st, f["id"], m)
        eq(g["status"], status, label + " status " + f["id"])
        eq([(x["tag"], x["detail"]) for x in g["moved"]], [R.moved_tag(st, f["id"], e, money) for e in R.moved_into(st, f["id"], m)], label + " moved-in texts")
        eq(g["skipped"], R.skipped_text(st, f["id"], m) if status == "skipped" else "", label + " skipped text")
        eq(g["balance"], R.balance_now(st, f["id"]), label + " balance")
        eq([(a["k"], a["delta"], a["was"], a["kind"], a["wasMonth"]) for a in g["pending"]], [(a["k"], a["delta"], a["was"], a["kind"], a["wasMonth"]) for a in R.pending(st, f["id"])], label + " pending")
        if s is None:
            eq(f["name"] in byfam, False, "csv extra family")
            continue
        eq(norm(g["snap"]), norm(s), label + " " + status + " " + f["id"] + " " + m)
        mine = byfam[f["name"]]
        eq(sum(cents(r[7]) for r in mine if r[3] != "Amount due"), s["due"], "csv sum")
        eq([cents(r[7]) for r in mine if r[3] == "Amount due"], [s["due"]], "csv due")
        eq(len([r for r in mine if r[3] == "Lesson"]), len(s["entries"]), "csv lesson rows")
        text = g["text"].split("\n")
        for want in (f"Lessons total: {money(s['lessons'])}", f"Credits: {money(-s['credits'])}", f"Previous balance: {money(s['prev'])}", f"Payments received: {money(-s['paid'])}",
                     (f"Nothing due. Credit carried forward: {money(-s['due'])}" if s["due"] < 0 else f"Amount due: {money(s['due'])}")):
            eq(want in text, True, "statement line " + want)
        head = [l for l in text if l.startswith("Lessons counted:")][0]
        eq(int(head.split(":")[1].split()[0]), s["count"], "statement count")
        groups = re.findall(r"(\d+) × \$([\d,]+\.\d\d)", head)
        want = {}
        for e in s["entries"]:
            if e["kind"] not in ("off", "teacher"): want[e["charge"]] = want.get(e["charge"], 0) + 1
        eq(sorted((int(a.replace(",", "").replace(".", "")), int(n)) for n, a in groups), sorted(want.items()), "rate groups")
        sent = status == "sent"
        for a in s["adj"]:
            eq(f"  {R.nice_date(a['date'])} {a['name']}, {R.why_text(a, money, sent)}: {money(a['delta'])}" in text, True, "change wording " + R.why_text(a, money, sent))
        # every lesson line, word for word (a sent snapshot keeps the words of the day it was sent)
        for e in s["entries"]:
            eq(R.statement_line(e, sent, money) in text, True, f"lesson line {status} {R.statement_line(e, sent, money)!r}")
        eq([r[6] for r in mine if r[3] == "Lesson"], [R.kind_text(e, sent) for e in s["entries"]], label + " csv detail")
        eq([r[6].lstrip("'") for r in mine if r[3] == "Change"], [R.why_text(a, money, sent) for a in s["adj"]], label + " csv change text")
        lines = [l for l in text if re.match(r"  \w{3} \d", l)]
        eq(len(lines), len(s["entries"]) + len(s["adj"]) + len(s["pays"]), "statement detail lines")
    return got

def main():
    rnd = random.Random(SEED)
    stats = dict(studios=0, months=0, sends=0, unsends=0, edits=0, undos=0, adj=0, moved=0, views=0)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"]); page = b.new_page(); page.set_content("<p>x</p>"); page.add_script_tag(content=JS)
        for n in range(N):
            g = Gen(rnd); st, m0 = g.studio(); stats["studios"] += 1
            nmonths = rnd.randint(3, 5); history = []
            label = f"seed{SEED} studio{n}"
            try:
                for cur in range(nmonths):
                    month = month_add(m0, cur); today = rday(month, rnd); stats["months"] += 1
                    for _ in range(rnd.randint(2, 9)):
                        x = rnd.random()
                        if x < .55:
                            history.append(copy.deepcopy(st)); edit(g, st, m0, cur); stats["edits"] += 1
                        elif x < .82:
                            f = rnd.choice(st["families"]); sm = month_add(m0, max(0, cur + rnd.choice([-1, 0, 0, 0, 1, 2])))
                            ok = R.can_send(st, f["id"], sm, today)
                            bid = g.id("b")
                            res = page.evaluate("([s,f,m,t,i])=>doSend(s,f,m,t,i)", [st, f["id"], sm, today, bid])
                            eq(res is not None, ok, label + " can send " + sm)
                            if ok:
                                history.append(copy.deepcopy(st))
                                R.send(st, f["id"], sm, today, bid); stats["sends"] += 1
                                mine = [z for z in res["bills"] if z["id"] == bid][0]
                                eq(norm(mine["snap"]), norm(st["bills"][-1]["snap"]), label + " sent snapshot")
                                stats["adj"] += len(mine["snap"]["adj"])
                                st = res
                        elif x < .88 and st["bills"]:
                            f = rnd.choice(st["bills"])["fam"]; last = R.bills_of(st, f)[-1]
                            history.append(copy.deepcopy(st))
                            res = page.evaluate("([s,i])=>E.unsend(s,i)", [st, last["id"]])
                            R.unsend(st, last["id"]); eq([z["id"] for z in res["bills"]], [z["id"] for z in st["bills"]], "unsend"); st = res; stats["unsends"] += 1
                        elif history:
                            st = history.pop(); stats["undos"] += 1
                    frozen = copy.deepcopy(st["bills"])
                    check_view(page, st, month, label); stats["views"] += 1
                    check_view(page, st, month_add(m0, rnd.randint(0, cur + 1)), label); stats["views"] += 1
                    eq(st["bills"], frozen, "looking changes nothing")
                stats["moved"] += sum(1 for x in st["marks"] if x["to"])
                # closing: bill every family for a month after everything, then nothing may be missing or doubled
                end = month_add(m0, nmonths + 1)
                for f in st["families"]:
                    end_f = max([end, f["start"]] + [R.next_month(z["month"]) for z in R.bills_of(st, f["id"])])
                    today = end_f + "-01"
                    if R.can_send(st, f["id"], end_f, today):
                        bid = g.id("b"); st = page.evaluate("([s,f,m,t,i])=>doSend(s,f,m,t,i)", [st, f["id"], end_f, today, bid]); stats["sends"] += 1
                    total, _ = R.billed(R.bills_of(st, f["id"]))
                    now = {}
                    x = f["start"]
                    while x <= end_f:
                        for e in R.month_lessons(st, f, x): now[e["k"]] = e["charge"] - e["credit"]
                        x = R.next_month(x)
                    eq({k: v for k, v in total.items() if v}, {k: v for k, v in now.items() if v}, label + " billed once")
                    paid = sum(q["cents"] for q in st["pays"] if q["fam"] == f["id"])
                    eq(R.balance_now(st, f["id"]), f["opening"] + sum(now.values()) - paid, label + " final balance")
                    used = [q["id"] for z in R.bills_of(st, f["id"]) for q in z["snap"]["pays"]]
                    eq(len(used), len(set(used)), "payment counted once")
                eq(page.evaluate("s=>E.validate(s)", st), "", label + " final valid")
            except AssertionError as e:
                print("FAIL", str(e)[:900])
                if len(fails) >= 5: break
        b.close()
    print(stats)
    print(f"{checks} checks, {len(fails)} failures")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
