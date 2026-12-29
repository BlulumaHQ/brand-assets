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
def tab(pg, t): wait(pg); pg.click(f"[data-tab={t}]")
def msg(pg): return pg.inner_text("#msg")
def click(pg, sel): wait(pg); pg.click(sel)
def esc(pg): pg.keyboard.press("Escape"); wait(pg)
def undo(pg): pg.locator("#undo").scroll_into_view_if_needed(); click(pg, "#undo")
def confirm(pg): wait(pg); pg.click("#yes"); wait(pg)
def money(c): return T.money(c)
def cents(t):
    return int(re.sub(r"[^\d]", "", t)) * (-1 if "-" in t else 1)

def base():
    return dict(v=1, settings=dict(cur="$", mode="advance", studio="Test Studio"),
        families=[dict(id="f1", name="Lee", start="2027-03", opening=0)],
        students=[dict(id="s1", fam="f1", name="Ava", first="2027-01-04", last="", every=1, slots=[dict(id="t1", wd=1, time="16:00", len=30, **{"from": "", "until": ""})], rates=[{"from": "", "cents": 4000}])],
        off=[], marks=[], extras=[], pays=[], bills=[])

def add(pg, name, fam, rate, first, wd):
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", name); pg.select_option("#sFam", ""); pg.fill("#sNew", fam); pg.fill("#sRate", rate); pg.fill("#sFirst", first); pg.select_option(".slot .s-wd", str(wd)); pg.click("#sf .primary"); wait(pg)
def fam(pg, name): return pg.locator("#families article", has=pg.locator("h3", has_text=name))
def send_fam(pg, name):
    tab(pg, "month"); wait(pg); fam(pg, name).locator("[data-act=send]").click(); confirm(pg)
def zed_ok(pg, label):
    s = [x for x in stored(pg)["bills"] if x["snap"]["name"] == "Zed family"][-1]["snap"]
    ok((s["count"], s["due"]) == (4, 20000), f"{label}: Zed {s['count']} lessons {s['due']}")

def review_tests(b):
    T0 = "2026-12-29T12:00:00"
    # 1 sample data never touches own students: add, CSV import, edit sample, send, clear
    pg = new(b, T0); add(pg, "Zed", "Zed family", "50", "2027-01-06", 3)
    send_fam(pg, "Zed family"); zed_ok(pg, "add then send")
    ok("sample families not included" in pg.inner_text("#totals") and pg.inner_text("#totals").startswith("Due on January 2027 bills: $200.00"), "totals leave sample out " + pg.inner_text("#totals"))
    click(pg, "#clearSample"); confirm(pg); ok(fam(pg, "Zed family").locator("[data-due]").inner_text() == "$200.00" and stored(pg)["off"] == [], "after clear"); pg.context.close()
    pg = new(b, T0); tab(pg, "students"); pg.fill("#imp", "Family,Student,Weekday,Rate,First lesson\nZed family,Zed,Wed,50,2027-01-06"); wait(pg); pg.click("#impPreview"); wait(pg); pg.click("#impGo")
    send_fam(pg, "Zed family"); zed_ok(pg, "csv import")
    tab(pg, "students"); pg.fill("#imp", "Family,Student,Weekday,Rate,First lesson\nRivera (sample),Q,Wed,50,2027-01-06"); wait(pg); pg.click("#impPreview"); ok("is a sample family" in pg.inner_text("#impOut"), "no import into sample family")
    click(pg, "#addStudent"); ok(pg.locator("#sFam option").all_inner_texts() == ["New family", "Zed family"], "sample families not offered " + str(pg.locator("#sFam option").all_inner_texts())); pg.context.close()
    pg = new(b, T0); tab(pg, "students"); wait(pg); pg.click("[data-sid=ss2] [data-act=editStu]"); wait(pg); pg.fill("#sName", "Zed"); pg.fill("#sRate", "50"); pg.click("#sf .primary"); wait(pg)
    tab(pg, "month"); ok(fam(pg, "Rivera").locator("[data-k^='ss2|2027-01-20'] b").inner_text() == "$50.00", "edited sample student leaves the sample day off"); ok(stored(pg)["off"][0]["only"] == ["ss1", "ss3"], "scope"); pg.context.close()
    pg = new(b, T0); send_fam(pg, "Rivera"); due = stored(pg)["bills"][-1]["snap"]["due"]; ok(len(stored(pg)["bills"]) == 2, "sample Jan bill sent")
    ok("Studio closed" in fam(pg, "Rivera").text_content(), "sent sample keeps its day off"); add(pg, "Zed", "Zed family", "50", "2027-01-06", 3); send_fam(pg, "Zed family"); zed_ok(pg, "after sending sample")
    click(pg, "#clearSample"); confirm(pg); s = stored(pg)
    ok([f["name"] for f in s["families"]] == ["Rivera", "Zed family"] and s["off"][0]["only"] == ["ss1", "ss2"] and not pg.is_visible("#sampleBar"), "used sample family and its day off kept, limited")
    ok(fam(pg, "Zed family").locator("[data-due]").inner_text() == "$200.00" and "Changed since" not in fam(pg, "Rivera").inner_text() and s["bills"][1]["snap"]["due"] == due, "clear changes no amount")
    tab(pg, "off"); ok("Never to students you add" in pg.inner_text("#offList"), "scope shown"); pg.context.close()

    # 2 change lines say what really happened
    for how in ("credit", "off"):
        st = base(); st["families"][0]["start"] = "2027-05"; st["students"][0]["first"] = "2027-05-03"
        if how == "credit": st["marks"] = [dict(sid="s1", slot="t1", date="2027-05-17", status="credit", to="")]
        else: st["off"] = [dict(id="o1", name="Holiday", **{"from": "2027-05-17", "to": "2027-05-17"})]
        pg = new(b, "2027-05-10T12:00:00", st); send_fam(pg, "Lee")
        if how == "credit":
            click(pg, "details[data-d=f1-live] summary"); click(pg, "details[data-d=f1-live] button[data-k='s1|2027-05-17|t1']"); wait(pg); pg.check("input[value='']"); pg.click("#lf .primary"); wait(pg)
        else:
            tab(pg, "off"); click(pg, "[data-act=delOff]"); tab(pg, "month")
        wait(pg); pg.click("#nextM"); click(pg, "[data-act=statement]"); t = pg.inner_text("#stmt")
        want = {"credit": "was credited", "off": "was a day off"}[how] + " on the May 2027 bill, now to be charged: $40.00"
        ok(want in t and "not on an earlier bill" not in t, f"label {how}: {t}"); pg.context.close()

    # 3 moving onto a day off: warned, billed, and said so; listed in the month moved into
    st = base(); st["off"] = [dict(id="o1", name="Holiday", **{"from": "2027-03-10", "to": "2027-03-10"}), dict(id="o2", name="Spring", **{"from": "2027-04-07", "to": "2027-04-07"})]
    pg = new(b, "2027-03-02T12:00:00", st); click(pg, "button[data-k='s1|2027-03-08|t1']"); wait(pg); pg.fill("#lTo", "2027-03-10"); pg.click("#lf .primary"); wait(pg)
    ok("marked closed" in pg.inner_text("#lf") and "still be charged" in pg.inner_text("#lf") and stored(pg) is not None and stored(pg)["marks"] == [], "warn before saving")
    wait(pg); pg.click("#lf .primary"); ok(len(stored(pg)["marks"]) == 1 and pg.inner_text("[data-due]") == "$200.00", "still billed")
    ok("studio marked closed that day, still to be charged" in pg.inner_text("#families"), "card says so")
    click(pg, "[data-act=statement]"); ok("still to be charged" in pg.inner_text("#stmt"), "statement says so"); esc(pg)
    click(pg, "button[data-k='s1|2027-03-15|t1']"); wait(pg); pg.fill("#lTo", "2027-04-06"); pg.click("#lf .primary"); wait(pg)
    wait(pg); pg.click("#nextM"); t = pg.inner_text("#families"); ok("Moved into this month" in t and "will be on the March 2027 bill" in t and "billed in" not in t and pg.inner_text("[data-due]") == "$360.00", "moved-in listed, not counted twice: " + pg.inner_text("[data-due]"))
    # 4 days off wording and extra lesson warning
    tab(pg, "off"); ok("Weekly lessons on these dates are not billed" in pg.inner_text("#tab-off"), "wording"); tab(pg, "month")
    click(pg, "[data-act=extra]"); wait(pg); pg.fill("#xD", "2027-04-07"); pg.fill("#xP", "30"); pg.click("#xf .primary")
    ok("marked closed" in pg.inner_text("#xf") and stored(pg)["extras"] == [], "extra warns"); wait(pg); pg.click("#xf .primary"); ok(len(stored(pg)["extras"]) == 1, "extra added after confirming"); pg.context.close()

    # 5 double taps: "Record payment" at the bottom edge, the Undo bar appears under the finger
    st = base(); st["pays"] = [dict(id=f"p{i}", fam="f1", date="2027-03-01", cents=100 + i, note="") for i in range(30)]
    pg = new(b, "2027-03-10T12:00:00", st, w=390, h=844); tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "10")
    r = pg.locator("#payForm .primary").bounding_box()
    pg.set_viewport_size({"width": 390, "height": int(r["y"] + r["height"]) + 2}); x, y = r["x"] + 20, r["y"] + 3
    wait(pg); pg.mouse.click(x, y); pg.clock.run_for(100)
    ok(pg.evaluate(f"document.elementFromPoint({x},{y}).id") == "undo", "Undo itself is under the finger (test is meaningful)")
    pg.mouse.click(x, y); ok(len(stored(pg)["pays"]) == 31, "payment not undone by second tap"); pg.context.close()
    # Undo also ignores a tap that closely follows a tap on anything else (no data change, so the shared guard is not involved)
    pg = new(b, "2027-03-10T12:00:00", base()); tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "10"); wait(pg); pg.click("#payForm .primary")
    pg.locator("#undo").scroll_into_view_if_needed(); wait(pg); pg.click("h1"); pg.clock.run_for(100); pg.click("#undo"); ok(len(stored(pg)["pays"]) == 1, "undo ignores the second of two quick taps")
    pg.context.close()
    pg = new(b, "2027-03-10T12:00:00", base()); tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "10"); wait(pg); pg.click("#payForm .primary")
    pg.locator("#undo").scroll_into_view_if_needed(); pg.clock.run_for(100); pg.click("#undo"); ok(len(stored(pg)["pays"]) == 1, "undo ignores a tap right after it appears")
    wait(pg); pg.click("#undo"); ok(stored(pg)["pays"] == [], "undo works later")
    tab(pg, "month"); click(pg, "[data-act=statement]"); box = pg.locator("#dlg [data-close]").bounding_box(); under = pg.locator("[data-tab=students]").bounding_box()
    wait(pg); pg.mouse.click(box["x"] + 5, box["y"] + 5); pg.clock.run_for(100); pg.mouse.click(under["x"] + 5, under["y"] + 5)
    ok(pg.is_visible("#tab-month") and not pg.is_visible("#tab-students"), "second tap does not reach the page under a closed dialog"); pg.context.close()

    # 6 nothing typed is ever read as HTML
    x = "<i>\"'&"
    st = base(); st["settings"] = dict(cur="<i>", mode="advance", studio=x); st["families"][0]["name"] = x + "fam"; st["students"][0]["name"] = x + "kid"
    st["off"] = [dict(id="o1", name=x, **{"from": "2027-03-08", "to": "2027-03-08"})]; st["pays"] = [dict(id="p1", fam="f1", date="2027-03-01", cents=100, note=x)]
    st["extras"] = [dict(id="x1", sid="s1", date="2027-03-09", time="", len=30, cents=500, note=x)]
    pg = new(b, "2027-03-10T12:00:00", st)
    def clean(where): ok(pg.locator("i").count() == 0, "markup injected: " + where)
    clean("month"); ok("<i>40.00" in pg.inner_text("#families") and x + "fam" in pg.inner_text("#families"), "shown as typed")
    for sel in ("button[data-k='x|x1']", "button[data-k='s1|2027-03-15|t1']", "[data-act=statement]", "[data-act=extra]", "[data-act=send]"):
        click(pg, sel); clean(sel); esc(pg)
    send_fam(pg, x + "fam"); clean("sent card"); pg.evaluate("()=>{window.print=()=>{}}"); click(pg, "[data-act=print]"); clean("print")
    for t in ("students", "off", "pay", "set"): tab(pg, t); clean(t)
    tab(pg, "students")
    for sel in ("[data-act=editStu]", "[data-act=editFam]", "[data-act=delStu]", "#addStudent"):
        click(pg, sel); clean(sel); esc(pg)
    pg.fill("#imp", "Family,Student,Weekday,Rate,First lesson\n<i>x,<i>y,Mon,5,2027-03-01"); wait(pg); pg.click("#impPreview"); clean("import preview"); ok("<i>5.00" in pg.inner_text("#impOut"), "preview shows symbol")
    ok(not pg.errs, str(pg.errs)); pg.context.close()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])

    # ---- the worked example, through the screen
    st = base(); st["off"] = [dict(id="o1", name="Easter Monday", **{"from": "2027-03-29", "to": "2027-03-29"})]
    pg = new(b, "2027-02-28T10:00:00", st)
    ok(pg.inner_text("#monthName") == "March 2027", "advance default month")
    ok("5 Mondays" in pg.inner_text("#callouts"), "five mondays banner")
    ok("Ava: 5 Mondays in this month" in pg.inner_text("#families"), "five mondays per family")
    click(pg, "button[data-k='s1|2027-03-08|t1']"); wait(pg); pg.check("input[value=credit]"); pg.click("#lf .primary"); wait(pg)
    ok(pg.inner_text("[data-due]") == "$120.00", "example due before payment")
    tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "100"); wait(pg); pg.click("#payForm .primary"); tab(pg, "month")
    ok(pg.inner_text("[data-due]") == "$20.00", "example due 20")
    click(pg, "[data-act=send]"); confirm(pg); wait(pg)
    ok(len(stored(pg)["bills"]) == 1, "sent")
    frozen = stored(pg)["bills"][0]
    click(pg, "details[data-d=f1-live] summary")
    click(pg, "details[data-d=f1-live] button[data-k='s1|2027-03-15|t1']"); wait(pg); pg.check("input[value=credit]"); pg.click("#lf .primary"); wait(pg)
    ok("next bill" in msg(pg) and "-$40.00" in msg(pg), "toast tells about sent bill: " + msg(pg))
    click(pg, "details[data-d=f1-live] button[data-k='s1|2027-03-01|t1']"); wait(pg); pg.fill("#lTo", "2027-04-06"); pg.click("#lf .primary"); wait(pg)
    ok(stored(pg)["bills"][0] == frozen, "sent bill frozen")
    ok("Changed since sending: 1 lesson, -$40.00" in pg.inner_text("#families"), "pending banner")
    tab(pg, "students"); wait(pg); pg.click("[data-act=editStu]"); wait(pg); pg.click("#addRate")
    pg.fill(".rate .r-from", "2027-04-01"); pg.fill(".rate .r-cents", "45"); wait(pg); pg.click("#sf .primary"); wait(pg); tab(pg, "month")
    ok(pg.inner_text("[data-due]") == "$20.00", "March unchanged by rate")
    pg.click("#nextM")
    row = lambda k: pg.inner_text(f"tr[data-row={k}] td:last-child")
    ok([row("lessons"), row("adjust"), row("prev"), row("due")] == ["$180.00", "-$40.00", "$20.00", "$160.00"], "April numbers " + str([row("lessons"), row("adjust"), row("prev"), row("due")]))
    ok(not pg.errs, "errors " + str(pg.errs))
    # statement and copy, csv, print
    click(pg, "[data-act=statement]"); t = pg.inner_text("#stmt"); ok("Amount due: $160.00" in t and "DRAFT" in t, "statement"); esc(pg); ok(not pg.is_visible("#dlg"), "esc closes")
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
    undo(pg); ok(stored(pg) == before, "import undone")
    wait(pg); pg.set_input_files("#impFile", files=[dict(name="b.json", mimeType="application/json", buffer=pathlib.Path(path).read_bytes())]); confirm(pg); ok(stored(pg) == before, "own export imports")
    # reload keeps everything
    pg.reload(); ok(stored(pg) == before, "reload"); ok(not pg.errs, "errors " + str(pg.errs)); pg.context.close()

    # ---- payments on sent bills, unsend, deletes
    pg = new(b, "2027-03-10T12:00:00", base())
    tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "50"); wait(pg); pg.click("#payForm .primary"); tab(pg, "month"); click(pg, "[data-act=send]"); confirm(pg)
    tab(pg, "pay"); ok(pg.is_disabled("[data-act=delPay]"), "payment on bill locked"); tab(pg, "students")
    click(pg, "[data-act=delStu]"); ok("sent bill" in msg(pg) and len(stored(pg)["students"]) == 1, "billed student kept")
    click(pg, "[data-act=editStu]"); ok(pg.is_disabled("#sFam"), "family locked"); esc(pg)
    click(pg, "[data-act=editFam]"); ok(pg.is_disabled("#fStart") and pg.is_disabled("#fOpen"), "start locked"); esc(pg)
    tab(pg, "month"); click(pg, "[data-act=unsend]"); confirm(pg); ok(stored(pg)["bills"] == [] and pg.inner_text("[data-due]") == "$150.00", "unsent")
    tab(pg, "students"); click(pg, "[data-act=delStu]"); confirm(pg); ok(stored(pg)["students"] == [], "deleted")
    click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Zed"); pg.select_option("#sFam", ""); pg.fill("#sNew", "Zed family"); pg.fill("#sRate", "20"); pg.click("#sf .primary"); wait(pg)
    s2 = stored(pg); ok(len(s2["students"]) == 1 and s2["marks"] == [], "new student takes nothing over")
    undo(pg); ok(stored(pg)["students"] == [], "undo add"); undo(pg); ok(len(stored(pg)["students"]) == 1, "undo delete"); pg.context.close()

    # ---- double taps
    pg = new(b, "2027-03-10T12:00:00", base())
    tab(pg, "pay"); pg.select_option("#payFam", "f1"); pg.fill("#payAmt", "10"); wait(pg); pg.click("#payForm .primary"); pg.fill("#payAmt", "10"); pg.click("#payForm .primary")
    ok(len(stored(pg)["pays"]) == 1, "double payment swallowed"); ok(pg.is_visible("#undo") and pg.inner_text(".err[data-for=payForm]") == "", "swallow is silent")
    wait(pg); pg.click("#payForm .primary"); ok(len(stored(pg)["pays"]) == 2, "later tap works")
    wait(pg); pg.click("[data-act=delPay]"); pg.click("[data-act=delPay]"); ok(len(stored(pg)["pays"]) == 1, "rows shifting up: one removed")
    pg.locator("#undo").scroll_into_view_if_needed(); wait(pg); pg.click("#undo"); pg.click("#undo"); ok(len(stored(pg)["pays"]) == 2, "double undo = one")
    tab(pg, "month"); wait(pg); pg.click("[data-act=send]"); pg.click("#yes"); ok(stored(pg)["bills"] == [], "fresh confirm button ignores instant tap"); confirm(pg); ok(len(stored(pg)["bills"]) == 1, "confirm later"); pg.context.close()

    # ---- input errors
    pg = new(b, "2027-03-10T12:00:00", base())
    tab(pg, "pay")
    for val, date in [("", "2027-03-01"), ("abc", "2027-03-01"), ("1.234", "2027-03-01"), ("99999999999", "2027-03-01"), ("0", "2027-03-01"), ("5", ""), ("5", "1999-12-31"), ("5", "2027-03-11")]:
        pg.select_option("#payFam", "f1"); pg.fill("#payDate", date); pg.fill("#payAmt", val); wait(pg); pg.click("#payForm .primary")
        ok(stored(pg)["pays"] == [] and any(x.strip() for x in pg.locator("#payForm .err").all_inner_texts()), f"payment refused {val} {date}")
    pg.fill("#payAmt", "7"); ok(pg.inner_text(".err[data-for=payAmt]") == "", "error clears on typing")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sRate", "-5"); pg.click(".slot .s-len"); pg.fill(".slot .s-len", "1000"); pg.click("#sf .primary"); wait(pg)
    errs = [x for x in pg.locator("#sf .err").all_inner_texts() if x]; ok(len(errs) >= 4 and len(stored(pg)["students"]) == 1, "student form errors " + str(errs))
    esc(pg); click(pg, "[data-act=editStu]"); wait(pg); pg.fill("#sRate", ""); pg.click("#sf .primary"); ok(stored(pg)["students"][0]["rates"][0]["cents"] == 4000 and pg.inner_text(".err[data-for=sRate]") != "", "blank is not 0"); esc(pg)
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
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Mine"); pg.fill("#sNew", "My family"); pg.fill("#sRate", "25"); pg.click("#sf .primary"); wait(pg)
    wait(pg); pg.click("[data-fam=sf2] [data-act=editStu]"); wait(pg); pg.fill("#sName", "Ada edited"); pg.click("#sf .primary"); wait(pg)
    tab(pg, "month"); click(pg, "#clearSample"); confirm(pg); s = stored(pg)
    ok(sorted(x["name"] for x in s["students"]) == ["Ada edited", "Mine"], "clear keeps mine " + str([x["name"] for x in s["students"]])); ok(not pg.is_visible("#sampleBar"), "banner gone")
    ok(len(s["families"]) == 2 and s["off"] == [], "sample rest gone"); pg.context.close()
    # late in the month: a new family is billed from next month, sample data has nothing unbilled
    pg = new(b, "2026-12-29T12:00:00"); ok("not on an earlier bill" not in pg.inner_text("#families"), "sample clean")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "N"); pg.fill("#sNew", "Nf"); pg.fill("#sRate", "25"); pg.click("#sf .primary"); wait(pg)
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
        tab(pg, "month"); click(pg, "[data-act=statement]"); ok(pg.evaluate("(d=>d.scrollWidth<=d.clientWidth+1)(document.querySelector('#dlg'))"), f"dialog fits {w}"); esc(pg)
        ok(pg.locator("#families img").count() == 0, "escaped")
        small = pg.evaluate("[...document.querySelectorAll('button,select,input:not([type=checkbox]):not([type=radio]):not([hidden]),summary')].map(e=>[e.outerHTML.slice(0,60),e.getBoundingClientRect()]).filter(([h,r])=>r.width&&(r.height<44||r.width<44)&&!h.startsWith('<summary')).map(x=>x[0])")
        ok(not small, f"targets 44px {w}: {small}"); ok(not pg.errs, str(pg.errs)); pg.context.close()

    review_tests(b)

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
                        e.setdefault("si", 0)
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
                ok(card.locator("[data-due]").count() == 0, "no amount")
                ok(card.locator("button[data-moved]").all_inner_texts() == [R.moved_line(st, f["id"], e, money) for e in R.moved_into(st, f["id"], view_m)], f"moved rows {n} no amount")
                if status == "skipped": ok(card.locator("p.mute").first.inner_text() == R.skipped_text(st, f["id"], view_m), "skipped words")
                continue
            total += max(s["due"], 0); credit += max(-s["due"], 0); count += s["count"]
            want = {"lessons": s["lessons"], "credits": -s["credits"], "prev": s["prev"], "paid": -s["paid"], "due": abs(s["due"])}
            if s["adj"]: want["adjust"] = s["adjust"]
            got = {k: cents(card.locator(f"tr[data-row={k}] td").last.inner_text()) for k in want}
            ok(got == want and cents(card.locator("[data-due]").inner_text()) == s["due"], f"screen {n} {f['id']} {view_m}: {got} {want}")
            ok(card.locator("table.sum tr").count() == 5 + (1 + len(s["adj"]) if s["adj"] else 0), "row count")
            if s["adj"]:
                amounts = [cents(x) for x in card.locator("table.sum tr:not([data-row]) td:last-child").all_inner_texts()]
                ok(amounts == [a["delta"] for a in s["adj"]], "adjustment rows")
            moved = R.moved_into(st, f["id"], view_m)
            got_moved = card.locator("button[data-moved]").all_inner_texts()
            ok(got_moved == [R.moved_line(st, f["id"], e, money) for e in moved], f"moved rows {n} {got_moved}")
            words = card.locator(("details[data-d$='-sent'] .lesson" if status == "sent" else ".lesson:not([data-moved])") + " span .mute").all_text_contents()
            ok(sorted(words) == sorted(R.kind_text(e, status == "sent") for e in s["entries"]), f"lesson words {n} {words}")
            if status == "sent":
                live = card.locator("details[data-d$='-live'] .lesson span .mute").all_text_contents()
                if live:
                    fam_ = [x for x in st["families"] if x["id"] == f["id"]][0]
                    now = R.month_lessons(st, fam_, view_m)
                    ok(sorted(live) == sorted(R.kind_text(e, R.on_sent_bill(st, f["id"], e["k"])[0] > 0) for e in now), f"live words {n} {live}")
            head = card.locator("tr[data-row=lessons] td").first.inner_text()
            ok(int(head.split(":")[1].split()[0]) == s["count"], "count")
            sel = "details[data-d$='-sent'] .lesson" if status == "sent" else ".lesson"
            amts = card.locator(sel.replace(".lesson", ".lesson:not([data-moved])") + " b").all_text_contents()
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
