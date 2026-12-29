"""Browser regression tests for app.html. usage: python3 browser_test.py [random_screens]"""
import sys, json, random, pathlib, datetime, re, csv, io
from playwright.sync_api import sync_playwright
import reference as R
import diff_test as T

APP = (pathlib.Path(__file__).resolve().parent.parent / "app.html").read_text()
URL = "https://dotted.test/app"
KEY = "dotted-rest:v1"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
n_ok = 0
bad = []

def ok(c, what):
    global n_ok
    if c: n_ok += 1
    else:
        bad.append(what); print("FAIL", what)

def new(b, when="2027-03-10T12:00:00", state=None, w=1440, h=900):
    ctx = b.new_context(viewport={"width": w, "height": h}, accept_downloads=True)
    ctx.route("**/*", lambda r: r.fulfill(body="<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><body>" + APP, content_type="text/html") if r.request.url == URL else r.abort())
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.errs = errs
    pg.clock.install(time=datetime.datetime.fromisoformat(when))
    if state is not None:
        pg.add_init_script(f"if(!sessionStorage.seeded){{localStorage.setItem('{KEY}',{json.dumps(json.dumps(state))});sessionStorage.seeded=1}}")
    pg.goto(URL); return pg

def wait(pg): pg.clock.run_for(800)
def stored(pg): 
    v = pg.evaluate(f"localStorage.getItem('{KEY}')"); return json.loads(v) if v else None
def tab(pg, t): pg.click(f"[data-tab={t}]")
def msg(pg): return pg.inner_text("#msg")
def click(pg, sel): wait(pg); pg.click(sel)
def confirm(pg): wait(pg); pg.click("#yes")
def money(c): return T.money(c)
def cents(t):
    return int(re.sub(r"[^\d]", "", t)) * (-1 if "-" in t else 1)

def base():
    return dict(v=1, settings=dict(cur="$", mode="advance", studio="Test Studio"),
        families=[dict(id="f1", name="Lee", start="2027-03", opening=0)],
        students=[dict(id="s1", fam="f1", name="Ava", first="2027-01-04", last="", every=1, slots=[dict(id="t1", wd=1, time="16:00", len=30, **{"from": "", "until": ""})], rates=[{"from": "", "cents": 4000}])],
        off=[], marks=[], extras=[], pays=[], bills=[])

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])

    # ---- the worked example, through the screen
    st = base(); st["off"] = [dict(id="o1", name="Easter Monday", **{"from": "2027-03-29", "to": "2027-03-29"})]
    pg = new(b, "2027-02-28T10:00:00", st)
    ok(pg.inner_text("#monthName") == "March 2027", "advance default month")
    ok("5 Mondays" in pg.inner_text("#callouts"), "five mondays banner")
    ok("Ava: 5 Mondays in this month" in pg.inner_text("#families"), "five mondays per family")
    click(pg, "button[data-k='s1|2027-03-08|t1']"); wait(pg); pg.check("input[value=credit]"); pg.click("#lf .primary")
    ok(pg.inner_text("[data-due]") == "$120.00", "example due before payment")
    tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "100"); wait(pg); pg.click("#payForm .primary"); tab(pg, "month")
    ok(pg.inner_text("[data-due]") == "$20.00", "example due 20")
    click(pg, "[data-act=send]"); confirm(pg)
    ok(len(stored(pg)["bills"]) == 1, "sent")
    frozen = stored(pg)["bills"][0]
    pg.click("details[data-d=f1-live] summary")
    click(pg, "details[data-d=f1-live] button[data-k='s1|2027-03-15|t1']"); wait(pg); pg.check("input[value=credit]"); pg.click("#lf .primary")
    ok("next bill" in msg(pg) and "-$40.00" in msg(pg), "toast tells about sent bill: " + msg(pg))
    click(pg, "details[data-d=f1-live] button[data-k='s1|2027-03-01|t1']"); wait(pg); pg.fill("#lTo", "2027-04-06"); pg.click("#lf .primary")
    ok(stored(pg)["bills"][0] == frozen, "sent bill frozen")
    ok("Changed since sending: 1 lesson, -$40.00" in pg.inner_text("#families"), "pending banner")
    tab(pg, "students"); wait(pg); pg.click("[data-act=editStu]"); wait(pg); pg.click("#addRate")
    pg.fill(".rate .r-from", "2027-04-01"); pg.fill(".rate .r-cents", "45"); wait(pg); pg.click("#sf .primary"); tab(pg, "month")
    ok(pg.inner_text("[data-due]") == "$20.00", "March unchanged by rate")
    pg.click("#nextM")
    row = lambda k: pg.inner_text(f"tr[data-row={k}] td:last-child")
    ok([row("lessons"), row("adjust"), row("prev"), row("due")] == ["$180.00", "-$40.00", "$20.00", "$160.00"], "April numbers " + str([row("lessons"), row("adjust"), row("prev"), row("due")]))
    ok(not pg.errs, "errors " + str(pg.errs))
    # statement and copy, csv, print
    click(pg, "[data-act=statement]"); t = pg.inner_text("#stmt"); ok("Amount due: $160.00" in t and "DRAFT" in t, "statement"); pg.keyboard.press("Escape"); ok(not pg.is_visible("#dlg"), "esc closes")
    with pg.expect_download() as d: pg.click("#csvBtn")
    txt = pathlib.Path(d.value.path()).read_text(encoding="utf-8")
    ok(txt.startswith("\ufeff") and "Amount due,,,,160.00" in txt.replace("\r", ""), "csv file")
    pg.evaluate("()=>{window.print=()=>{window.printed=1}}"); click(pg, "[data-act=print]"); ok(pg.evaluate("window.printed") == 1 and "Amount due: $160.00" in pg.inner_text("#print") or "Amount due: $160.00" in pg.text_content("#print"), "print content")
    # backup round trip
    tab(pg, "set")
    with pg.expect_download() as d: pg.click("#expBtn")
    path = d.value.path(); data = json.loads(pathlib.Path(path).read_text()); ok(data["data"] == stored(pg), "export equals stored")
    before = stored(pg)
    for blob, label in [("nope", "not json"), ('{"app":"x"}', "other app"), (json.dumps({"app": "dotted-rest", "data": dict(before, students=[dict(before["students"][0], first="2027-02-30")])}), "bad date"),
                        (json.dumps({"app": "dotted-rest", "data": dict(before, bills=[dict(before["bills"][0], snap=dict(before["bills"][0]["snap"], due=1))])}), "bill not adding up")]:
        wait(pg); pg.set_input_files("#impFile", files=[dict(name="a.json", mimeType="application/json", buffer=blob.encode())]); pg.wait_for_function("document.querySelector('.err[data-for=impFile]').textContent")
        ok(stored(pg) == before and "Nothing was changed" in pg.inner_text(".err[data-for=impFile]"), "bad import " + label)
    empty = dict(before, families=[], students=[], off=[], marks=[], extras=[], pays=[], bills=[])
    wait(pg); pg.set_input_files("#impFile", files=[dict(name="e.json", mimeType="application/json", buffer=json.dumps({"app": "dotted-rest", "data": empty}).encode())]); pg.wait_for_selector("#yes")
    ok(stored(pg) == before, "asks before replacing"); confirm(pg); ok(stored(pg) == empty, "replaced")
    click(pg, "#undo"); ok(stored(pg) == before, "import undone")
    wait(pg); pg.set_input_files("#impFile", files=[dict(name="b.json", mimeType="application/json", buffer=pathlib.Path(path).read_bytes())]); confirm(pg); ok(stored(pg) == before, "own export imports")
    # reload keeps everything
    pg.reload(); ok(stored(pg) == before, "reload"); ok(not pg.errs, "errors " + str(pg.errs)); pg.context.close()

    # ---- payments on sent bills, unsend, deletes
    pg = new(b, "2027-03-10T12:00:00", base())
    tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "50"); wait(pg); pg.click("#payForm .primary"); tab(pg, "month"); click(pg, "[data-act=send]"); confirm(pg)
    tab(pg, "pay"); ok(pg.is_disabled("[data-act=delPay]"), "payment on bill locked"); tab(pg, "students")
    click(pg, "[data-act=delStu]"); ok("sent bill" in msg(pg) and len(stored(pg)["students"]) == 1, "billed student kept")
    click(pg, "[data-act=editStu]"); ok(pg.is_disabled("#sFam"), "family locked"); pg.keyboard.press("Escape")
    click(pg, "[data-act=editFam]"); ok(pg.is_disabled("#fStart") and pg.is_disabled("#fOpen"), "start locked"); pg.keyboard.press("Escape")
    tab(pg, "month"); click(pg, "[data-act=unsend]"); confirm(pg); ok(stored(pg)["bills"] == [] and pg.inner_text("[data-due]") == "$150.00", "unsent")
    tab(pg, "students"); click(pg, "[data-act=delStu]"); confirm(pg); ok(stored(pg)["students"] == [], "deleted")
    click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Zed"); pg.select_option("#sFam", ""); pg.fill("#sNew", "Zed family"); pg.fill("#sRate", "20"); pg.click("#sf .primary")
    s2 = stored(pg); ok(len(s2["students"]) == 1 and s2["marks"] == [], "new student takes nothing over")
    click(pg, "#undo"); ok(stored(pg)["students"] == [], "undo add"); click(pg, "#undo"); ok(len(stored(pg)["students"]) == 1, "undo delete"); pg.context.close()

    # ---- double taps
    pg = new(b, "2027-03-10T12:00:00", base())
    tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "10"); wait(pg); pg.click("#payForm .primary"); pg.fill("#payAmt", "10"); pg.click("#payForm .primary")
    ok(len(stored(pg)["pays"]) == 1, "double payment swallowed"); ok(pg.is_visible("#undo") and pg.inner_text(".err[data-for=payForm]") == "", "swallow is silent")
    wait(pg); pg.click("#payForm .primary"); ok(len(stored(pg)["pays"]) == 2, "later tap works")
    wait(pg); pg.click("[data-act=delPay]"); pg.click("[data-act=delPay]"); ok(len(stored(pg)["pays"]) == 1, "rows shifting up: one removed")
    wait(pg); pg.click("#undo"); pg.click("#undo"); ok(len(stored(pg)["pays"]) == 2, "double undo = one")
    tab(pg, "month"); wait(pg); pg.click("[data-act=send]"); pg.click("#yes"); ok(stored(pg)["bills"] == [], "fresh confirm button ignores instant tap"); confirm(pg); ok(len(stored(pg)["bills"]) == 1, "confirm later"); pg.context.close()

    # ---- input errors
    pg = new(b, "2027-03-10T12:00:00", base())
    tab(pg, "pay")
    for val, date in [("", "2027-03-01"), ("abc", "2027-03-01"), ("1.234", "2027-03-01"), ("99999999999", "2027-03-01"), ("0", "2027-03-01"), ("5", ""), ("5", "1999-12-31"), ("5", "2027-03-11")]:
        pg.select_option("#payFam", "f1"); pg.fill("#payDate", date); pg.fill("#payAmt", val); wait(pg); pg.click("#payForm .primary")
        ok(stored(pg)["pays"] == [] and any(x.strip() for x in pg.locator("#payForm .err").all_inner_texts()), f"payment refused {val} {date}")
    pg.fill("#payAmt", "7"); ok(pg.inner_text(".err[data-for=payAmt]") == "", "error clears on typing")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sRate", "-5"); pg.click(".slot .s-len"); pg.fill(".slot .s-len", "1000"); pg.click("#sf .primary")
    errs = [x for x in pg.locator("#sf .err").all_inner_texts() if x]; ok(len(errs) >= 4 and len(stored(pg)["students"]) == 1, "student form errors " + str(errs))
    pg.keyboard.press("Escape"); click(pg, "[data-act=editStu]"); wait(pg); pg.fill("#sRate", ""); pg.click("#sf .primary"); ok(stored(pg)["students"][0]["rates"][0]["cents"] == 4000 and pg.inner_text(".err[data-for=sRate]") != "", "blank is not 0"); pg.keyboard.press("Escape")
    tab(pg, "off"); pg.fill("#offName", "x"); pg.fill("#offFrom", "2027-03-05"); pg.fill("#offTo", "2027-03-01"); wait(pg); pg.click("#offForm .primary"); ok(stored(pg)["off"] == [], "off backwards")
    pg.context.close()

    # ---- spreadsheet import
    pg = new(b, "2027-03-10T12:00:00", base()); tab(pg, "students")
    pg.fill("#imp", "Family\tStudent\tWeekday\tTime\tRate\tFirst lesson\nKim\tJo\tTue\t4:30 pm\t$35.50\t2027-03-02\nKim\tJo\tThursday\t17:00\t35.50\t2027-03-02\nKim\tAl\tFri\t\t30\t5 Mar 2027"); wait(pg); pg.click("#impPreview")
    ok("2 student(s), 1 new" in pg.inner_text("#impOut"), "preview " + pg.inner_text("#impOut")); ok(len(stored(pg)["students"]) == 1 if stored(pg) else True, "preview writes nothing")
    wait(pg); pg.click("#impGo"); s = stored(pg); ok(len(s["students"]) == 3 and len(s["students"][1]["slots"]) == 2 and s["students"][1]["slots"][0]["time"] == "16:30" and s["students"][1]["rates"][0]["cents"] == 3550, "imported")
    pg.fill("#imp", "Family,Student,Weekday,Rate,First lesson\nKim,Jo,Mon,30,2027-03-01\nNew,N,Funday,x,02/03/2027"); wait(pg); pg.click("#impPreview"); t = pg.inner_text("#impOut")
    ok("Row 2" in t and "Row 3" in t and not pg.is_visible("#impGo"), "row errors " + t); pg.context.close()

    # ---- sample data, storage, clock
    pg = new(b, "2027-12-31T23:59:00")
    ok(stored(pg) is None, "boot writes nothing"); ok(pg.is_visible("#sampleBar"), "sample labelled"); ok(pg.inner_text("#monthName") == "January 2028", "advance default after the 20th")
    pg.clock.run_for(120000); ok(pg.inner_text("#monthName") == "January 2028" and stored(pg) is None, "new year, still nothing stored")
    pg.reload(); ok(pg.is_visible("#sampleBar") and stored(pg) is None, "sample survives reload")
    tab(pg, "pay"); ok(pg.input_value("#payDate") == pg.evaluate("(d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'))(new Date())"), "pay date today")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Mine"); pg.fill("#sNew", "My family"); pg.fill("#sRate", "25"); pg.click("#sf .primary")
    wait(pg); pg.click("[data-fam=sf2] [data-act=editStu]"); wait(pg); pg.fill("#sName", "Ada edited"); pg.click("#sf .primary")
    tab(pg, "month"); click(pg, "#clearSample"); confirm(pg); s = stored(pg)
    ok(sorted(x["name"] for x in s["students"]) == ["Ada edited", "Mine"], "clear keeps mine " + str([x["name"] for x in s["students"]])); ok(not pg.is_visible("#sampleBar"), "banner gone")
    ok(len(s["families"]) == 2 and s["off"] == [], "sample rest gone"); pg.context.close()
    # late in the month: a new family is billed from next month, sample data has nothing unbilled
    pg = new(b, "2026-12-29T12:00:00"); ok("not on an earlier bill" not in pg.inner_text("#families"), "sample clean")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "N"); pg.fill("#sNew", "Nf"); pg.fill("#sRate", "25"); pg.click("#sf .primary")
    ok([f["start"] for f in stored(pg)["families"] if f["name"] == "Nf"] == ["2027-01"], "new family start"); pg.context.close()
    # midnight with a half typed field
    pg = new(b, "2027-03-31T23:59:30", base()); tab(pg, "pay"); pg.fill("#payAmt", "12."); pg.focus("#payAmt"); pg.clock.run_for(90000)
    ok(pg.input_value("#payDate") == "2027-04-01" and pg.input_value("#payAmt") == "12.", "midnight moves date, keeps typing"); tab(pg, "month"); ok(pg.inner_text("#monthName") == "April 2027", "month follows"); pg.context.close()
    pg = new(b, "2027-03-10T12:00:00", {"v": 9}); ok(pg.is_visible("#corrupt") and json.loads(pg.evaluate(f"localStorage.getItem('{KEY}')")) == {"v": 9}, "unreadable data kept"); pg.context.close()
    pg = new(b, "2027-03-10T12:00:00", base()); pg.evaluate("()=>{Storage.prototype.setItem=()=>{throw new Error('full')}}"); tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "5"); wait(pg); pg.click("#payForm .primary"); ok("Saving failed" in pg.inner_text("#saveWarn"), "save warning"); pg.context.close()

    # ---- hostile text, long words, 390px
    st = base(); st["families"][0]["name"] = "<img src=x onerror=alert(1)>" + "W" * 30; st["students"][0]["name"] = "=cmd" + "M" * 55; st["settings"]["studio"] = "S" * 60
    st["off"] = [dict(id="o1", name="N" * 60, **{"from": "2027-03-01", "to": "2027-03-01"})]
    for w in (390, 1440):
        pg = new(b, "2027-03-10T12:00:00", st, w=w, h=800)
        for t in ["month", "students", "off", "pay", "set"]:
            tab(pg, t); ok(pg.evaluate("document.documentElement.scrollWidth") <= w, f"no sideways scroll {t} {w}")
        tab(pg, "month"); click(pg, "[data-act=statement]"); ok(pg.evaluate("(d=>d.scrollWidth<=d.clientWidth+1)(document.querySelector('#dlg'))"), f"dialog fits {w}"); pg.keyboard.press("Escape")
        ok(pg.locator("#families img").count() == 0, "escaped")
        small = pg.evaluate("[...document.querySelectorAll('button,select,input:not([type=checkbox]):not([type=radio]):not([hidden]),summary')].map(e=>[e.outerHTML.slice(0,60),e.getBoundingClientRect()]).filter(([h,r])=>r.width&&(r.height<44||r.width<44)&&!h.startsWith('<summary')).map(x=>x[0])")
        ok(not small, f"targets 44px {w}: {small}"); ok(not pg.errs, str(pg.errs)); pg.context.close()

    # ---- every number on screen, random studios with history
    rnd = random.Random(77); shown = 0
    for n in range(N):
        g = T.Gen(rnd); st, m0 = g.studio()
        for f in st["families"]: f["name"] += "x"
        for cur in range(3):
            month = T.month_add(m0, cur); today = month + "-05"
            for _ in range(6): T.edit(g, st, m0, cur)
            for f in st["families"]:
                if rnd.random() < .7 and R.can_send(st, f["id"], month, today):
                    R.send(st, f["id"], month, today, g.id("b"))
                    bl = st["bills"][-1]; bl.update(mode="advance", studio="", cur="$")
                    for e in bl["snap"]["entries"]:
                        e.setdefault("time", ""); e.setdefault("off", ""); e.setdefault("si", 0)
                    for q in bl["snap"]["pays"]: q["note"] = ""
                    bl["snap"]["name"] = f["name"]
            for _ in range(3): T.edit(g, st, m0, cur)
        view_m = T.month_add(m0, rnd.randint(0, 3))
        pg = new(b, view_m + "-05T12:00:00", st, w=1440)
        if not pg.is_hidden("#corrupt"): ok(False, f"state {n} rejected"); pg.context.close(); continue
        if st["settings"]["mode"] == "arrears": pg.click("#nextM")
        total = credit = count = 0
        for f in st["families"]:
            status, s = R.view(st, f["id"], view_m)
            card = pg.locator(f"#families article[data-fam='{f['id']}']")
            if s is None:
                ok(card.locator("[data-due]").count() == 0, "no amount"); continue
            total += max(s["due"], 0); credit += max(-s["due"], 0); count += s["count"]
            want = {"lessons": s["lessons"], "credits": -s["credits"], "prev": s["prev"], "paid": -s["paid"], "due": abs(s["due"])}
            if s["adj"]: want["adjust"] = s["adjust"]
            got = {k: cents(card.locator(f"tr[data-row={k}] td").last.inner_text()) for k in want}
            ok(got == want and cents(card.locator("[data-due]").inner_text()) == s["due"], f"screen {n} {f['id']} {view_m}: {got} {want}")
            ok(card.locator("table.sum tr").count() == 5 + (1 + len(s["adj"]) if s["adj"] else 0), "row count")
            if s["adj"]:
                amounts = [cents(x) for x in card.locator("table.sum tr:not([data-row]) td:last-child").all_inner_texts()]
                ok(amounts == [a["delta"] for a in s["adj"]], "adjustment rows")
            head = card.locator("tr[data-row=lessons] td").first.inner_text()
            ok(int(head.split(":")[1].split()[0]) == s["count"], "count")
            sel = "details[data-d$='-sent'] .lesson" if status == "sent" else ".lesson"
            amts = card.locator(sel + " b").all_text_contents()
            wanted = sorted("rest" if e["kind"] in ("off", "teacher") else money(e["charge"]) + (" \u2212 " + money(e["credit"]) if e["credit"] else "") for e in s["entries"])
            ok(sorted(amts) == wanted, f"lesson amounts {n}")
            bills = R.bills_of(st, f["id"])
            if status == "sent" and bills[-1]["month"] == view_m:
                used = {q["id"] for x in bills for q in x["snap"]["pays"]}
                since = sum(q["cents"] for q in st["pays"] if q["fam"] == f["id"] and q["id"] not in used)
                line = card.locator("[data-row=since]").inner_text()
                ok(line == f"Paid since sending: {money(since)}. Balance now: {money(R.balance_now(st, f['id']))}", "since line " + line)
                pend = R.pending(st, f["id"])
                if pend: ok(f"{len(pend)} lesson{'s' if len(pend) > 1 else ''}, {money(sum(a['delta'] for a in pend))}." in card.locator("[data-row=pending]").inner_text(), "pending line")
                else: ok(card.locator("[data-row=pending]").count() == 0, "no pending")
            shown += 1
        t = pg.inner_text("#totals")
        ok(t == f"Due on {pg.inner_text('#monthName')} bills: {money(total)} \u00b7 lessons counted: {count}" + (f" \u00b7 credit held: {money(credit)}" if credit else ""), "totals " + t)
        tab(pg, "students")
        for f in st["families"]:
            ok(cents(pg.inner_text(f"#studentList [data-fam='{f['id']}'] [data-bal]")) == R.balance_now(st, f["id"]), "student tab balance")
        ok(not pg.errs, str(pg.errs)); pg.context.close()
    print("family cards checked:", shown)
    b.close()
print(f"{n_ok} browser checks passed, {len(bad)} failed")
sys.exit(1 if bad else 0)
