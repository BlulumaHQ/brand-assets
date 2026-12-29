"""Browser regression tests (fake clock). python3 browser.py"""
import json, os, pathlib, datetime as dt, tempfile
from playwright.sync_api import sync_playwright
APP = (pathlib.Path(__file__).parent.parent / "app.html").resolve()
TMP = pathlib.Path(tempfile.mkdtemp())
PAGE = TMP / "p.html"
PAGE.write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + APP.read_text())
KEY = "nextbed.v1"
results = []

def check(name, cond, info=""):
    results.append((name, bool(cond)))
    if not cond:
        print("FAIL", name, str(info)[:300])

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None, args=["--no-sandbox"])

    def open_(when="2026-12-29T10:00:00", w=1440, state=None, ctx=None, init=None):
        ctx = ctx or b.new_context(viewport={"width": w, "height": 900}, accept_downloads=True)
        pg = ctx.new_page()
        pg.errors = []
        pg.on("pageerror", lambda x: pg.errors.append(str(x)))
        pg.clock.install(time=dt.datetime.fromisoformat(when))
        if init:
            pg.add_init_script(init)
        pg.goto(PAGE.as_uri())
        if state is not None:
            pg.evaluate("([k,v])=>localStorage.setItem(k,v)", [KEY, state])
            pg.reload()
        return pg

    later = lambda pg: pg.clock.run_for(800)
    stored = lambda pg: pg.evaluate("k=>localStorage.getItem(k)", KEY)
    data = lambda pg: json.loads(stored(pg) or "null")
    text = lambda pg, s="main": pg.inner_text(s)

    def click(pg, sel, keep=True):
        later(pg); pg.locator(sel).first.click()
        if keep and pg.locator("#try").is_visible():   # the samples question: keep trying
            later(pg); pg.locator("#try").click()

    def start_trial(pg):
        tab(pg, "plots"); click(pg, "[data-act=addplot]"); pg.keyboard.press("Escape"); tab(pg, "next"); later(pg)

    def tab(pg, t):
        click(pg, f'nav button[data-tab="{t}"]')

    def submit(pg, **vals):
        for k, v in vals.items():
            pg.fill(f"#dlg [name={k}]", v)
        click(pg, "#dlg button[type=submit]")

    # sample data
    pg = open_()
    check("sample shown", pg.is_visible("#samplebar") and "Omar Haddad" in text(pg))
    check("boot writes nothing", pg.evaluate("localStorage.length") == 0)
    check("one h1", pg.locator("h1").count() == 1)
    pg.reload()
    check("sample still there after reload", "Omar Haddad" in text(pg) and pg.is_visible("#samplebar"))
    # sample dates follow today, and midnight
    check("lapsed sample shown", "Sunday, Dec 27, 2026" in text(pg))
    pg.clock.run_for(24 * 3600 * 1000)
    check("sample dates follow today past midnight", "Monday, Dec 28, 2026" in text(pg) and pg.evaluate("localStorage.length") == 0, text(pg)[:400])

    # lapse appears the day after reply-by, page left open over New Year
    pg = open_("2026-12-31T23:58:00")
    click(pg, '[data-act=offer]')
    check("offer dialog preview", "Please reply by Thursday, January" in pg.input_value("#d-msg") or "Please reply by Thursday, Jan 7, 2027." in pg.input_value("#d-msg"), pg.input_value("#d-msg"))
    pg.clock.run_for(3 * 60 * 1000)
    check("open dialog dates roll to new year", pg.input_value("#d-made") == "2027-01-01" and pg.input_value("#d-replyBy") == "2027-01-08", pg.input_value("#d-made"))
    pg.fill("#d-replyBy", "2027-01-03")
    check("preview follows edited date", "Jan 3, 2027" in pg.input_value("#d-msg"))
    pg.fill("#d-replyBy", "2026-12-01")
    check("stale preview cleared on bad date", pg.input_value("#d-msg") == "")
    click(pg, "#dlg button[type=submit]")
    check("reply-by before made rejected", "cannot be before" in pg.inner_text("#dlg"))
    pg.keyboard.press("Escape")
    check("Esc closes dialog", not pg.is_visible("#dlg"))
    click(pg, '[data-act=offer]'); submit(pg, replyBy="2027-01-03")
    d = data(pg)
    check("offer stored", d and d["offers"][-1]["replyBy"] == "2027-01-03")
    name = [x for x in d["people"] if x["id"] == d["offers"][-1]["personId"]][0]["name"]
    card = lambda: pg.locator("#v-next article", has_text=name).first.inner_text()
    pg.clock.run_for(2 * 24 * 3600 * 1000)  # Jan 3
    check("not lapsed on reply-by day", "Offered, waiting" in card(), card())
    pg.clock.run_for(24 * 3600 * 1000)
    check("lapsed the day after", "Lapsed" in card(), card())
    # month end
    pg2 = open_("2027-01-31T09:00:00")
    click(pg2, '[data-act=offer]')
    check("month end default reply-by", pg2.input_value("#d-replyBy") == "2027-02-07")

    # tap guard
    pg = open_()
    start_trial(pg)
    later(pg); pg.locator("[data-act=accepted]").first.click(); pg.locator("[data-act=accepted]").first.click()
    d = data(pg)
    check("double tap records one outcome", sum(o["outcome"] == "accepted" for o in d["offers"]) == 1)
    check("swallowed tap keeps Undo, shows no error", pg.is_visible("#undo") and "no longer" not in pg.inner_text("#toast"))
    pg.locator("#undo").click()
    check("undo right after action is guarded", sum(o["outcome"] == "accepted" for o in data(pg)["offers"]) == 1)
    click(pg, "#undo")
    check("undo works", sum(o["outcome"] == "accepted" for o in data(pg)["offers"]) == 0)
    tab(pg, "plots"); click(pg, "[data-act=addplot]"); pg.fill("#d-label", "99")
    later(pg); pg.locator("#dlg button[type=submit]").click()
    click(pg, "[data-act=retire]"); pg.locator("#dlg button[type=submit]").click()
    check("fresh confirm button ignores instant tap", pg.is_visible("#dlg") and not any(x["retired"] for x in data(pg)["plots"]))
    pg.keyboard.press("Escape")

    # undo never skips newer work
    pg = open_()
    tab(pg, "plots")
    for lab in ("A1", "A2"):
        click(pg, "[data-act=addplot]"); submit(pg, label=lab)
    click(pg, "#undo")
    labs = [x["label"] for x in data(pg)["plots"]]
    check("undo removes only newest", "A1" in labs and "A2" not in labs)

    # FIX 1+2: samples are all or nothing. Every entry point that changes data asks first.
    EMPTY = lambda d: d and d["sample"] is False and d["settings"]["gardenName"] == "" and d["settings"]["fee"] == 0 and d["settings"]["reqQ"] == 0 and not d["offers"] and not any(x["name"] in ("Rosa Delgado", "Omar Haddad") for x in d["people"]) and "Sample Street" not in json.dumps(d) and "Ben Carter" not in json.dumps(d)
    entries = {"next": ["offer", "accepted", "declined", "noreply", "withdrawn"], "waitlist": ["addperson", "editperson", "hold", "release", "remove"],
               "plots": ["addplot", "editplot", "addgardener", "retire"], "gardeners": ["hours", "editgardener", "paid", "giveup", "newseason", "renew"]}
    for t_, acts in entries.items():
        for a_ in acts:
            pg = open_(); tab(pg, t_)
            if not pg.locator(f"[data-act={a_}]").count():
                check(f"gate {a_}: button not on the sample screen", a_ in ("renew", "paid"))
                continue
            click(pg, f"[data-act={a_}]", keep=False)
            check(f"gate {a_}: asks first, nothing changed", "These are samples" in pg.inner_text("#dlg") and stored(pg) is None)
            click(pg, "#own")
            check(f"gate {a_}: own garden is empty", EMPTY(data(pg)) and not pg.is_visible("#samplebar"), stored(pg))
    pg = open_(); tab(pg, "plots")
    click(pg, "[data-act=addgardener]", keep=False); click(pg, "#own")
    click(pg, "[data-act=addplot]"); submit(pg, label="4"); click(pg, "[data-act=addgardener]"); submit(pg, name="My Gardener")
    tab(pg, "gardeners")
    check("reviewer case: no sample fee or hours on own gardener", "Fee $0.00: nothing owed" in text(pg) and "0 logged of 0 required" in text(pg), text(pg))
    tab(pg, "waitlist"); click(pg, "[data-act=addperson]"); submit(pg, name="My Waiter"); tab(pg, "plots"); click(pg, "[data-act=addplot]"); submit(pg, label="5")
    tab(pg, "next"); click(pg, "[data-act=offer]")
    msg = pg.input_value("#d-msg")
    check("own offer message has no sample name or fee", "Sample" not in msg and "$" not in msg and "TRIAL" not in msg and "our community garden" in msg, msg)
    for first, form in (("addplot", "#d-label"), ("addperson", "#d-name")):
        pg = open_(); tab(pg, "plots" if first == "addplot" else "waitlist"); click(pg, f"[data-act={first}]", keep=False); click(pg, "#own")
        check(f"{first}: form opens in own garden", pg.is_visible(form))
    pg = open_(); tab(pg, "settings"); pg.fill("#s-days", "10"); click(pg, "#setform button", keep=False)
    check("settings save asks first", "These are samples" in pg.inner_text("#dlg") and stored(pg) is None)
    click(pg, "#own"); s_ = data(pg)["settings"]
    check("settings: only changed field carried, no sample values", EMPTY(dict(data(pg))) and s_["replyDays"] == 10 and pg.input_value("#s-name") == "" and pg.input_value("#s-fee") == "0.00", s_)
    pg = open_(); tab(pg, "plots"); click(pg, "[data-act=addplot]", keep=False); click(pg, "#try")
    check("keep trying opens the same form", pg.is_visible("#d-label"))
    submit(pg, label="T9")
    check("trial is labelled", "Trial with sample data" in pg.inner_text("#samplebar") and data(pg)["sample"] and data(pg)["trying"])
    click(pg, "[data-act=addplot]")
    check("asked only once", pg.is_visible("#d-label"))
    pg.keyboard.press("Escape")
    tab(pg, "next"); click(pg, "[data-act=msg]")
    check("trial message marked do not send", pg.input_value("#d-msg").startswith("TRIAL with sample data. Do not send."))
    pg.keyboard.press("Escape")
    click(pg, "#clearsample")
    check("clearing a trial asks and says what goes", "everything you added or changed" in pg.inner_text("#dlg") and any(x["label"] == "T9" for x in data(pg)["plots"]))
    submit(pg)
    check("trial cleared completely", EMPTY(data(pg)) and data(pg)["plots"] == [] and data(pg)["history"] == [])
    click(pg, "#undo")
    check("trial clear can be undone", any(x["label"] == "T9" for x in data(pg)["plots"]))
    pg = open_(); click(pg, "#clearsample")
    check("pristine samples clear in one tap", EMPTY(data(pg)) and data(pg)["people"] == [])

    # second tap of a double tap
    pg = open_(); click(pg, "#clearsample")
    tab(pg, "plots"); click(pg, "[data-act=addplot]"); submit(pg, label="1"); click(pg, "[data-act=addgardener]"); submit(pg, name="Gail")
    later(pg); pg.locator('nav button[data-tab="gardeners"]').click()
    click(pg, "[data-act=editgardener]"); submit(pg, fee="25")
    later(pg); pg.locator("[data-act=paid]").click(); later(pg); pg.locator("#dlg button[type=submit]").click()
    pg.locator("[data-act=hours]").click()
    check("second tap does not open Log hours", not pg.is_visible("#dlg"))
    pg.locator('nav button[data-tab="waitlist"]').click()
    check("second tap does not switch section", pg.is_visible("#v-gardeners"))
    click(pg, "[data-act=personhist]")
    check("payment in history with amount", "Gail paid $25.00 on Dec 29, 2026 (season 2026 total $25.00 of $25.00)" in pg.inner_text("#dlg"), pg.inner_text("#dlg"))
    later(pg); pg.locator("#dlg [data-close]").click(); pg.locator("[data-act=hours]").click()
    check("double tap on Close opens nothing underneath", not pg.is_visible("#dlg"))

    # backdated hours and .5
    click(pg, "[data-act=hours]"); pg.fill("#dlg [name=date]", "2025-12-30")
    check("warns that an old date counts to that year", "counts toward season 2025, not the current season 2026" in pg.inner_text("#dlg"))
    submit(pg, hours="3")
    check("backdated hours not counted this season", "0 logged of 0" in text(pg), text(pg))
    click(pg, "[data-act=hours]"); submit(pg, hours=".5")
    check(".5 accepted", "0.5 logged" in text(pg), text(pg))

    # past reply-by
    pg = open_(); click(pg, "[data-act=offer]")
    pg.fill("#d-made", "2026-12-01"); pg.fill("#d-replyBy", "2026-12-08")
    before = stored(pg)
    check("past reply-by warns", pg.is_visible("#pastbox"))
    click(pg, "#dlg button[type=submit]")
    check("past reply-by needs confirming", pg.is_visible("#dlg") and stored(pg) == before)
    pg.check("#dlg [name=pastOk]"); click(pg, "#dlg button[type=submit]")
    check("confirmed past offer recorded as lapsed", not pg.is_visible("#dlg") and data(pg)["offers"][-1]["replyBy"] == "2026-12-08")

    # undo button and passed-over list at 390
    big = pg.evaluate("""()=>{const s={app:'nextbed',v:1,n:0,sample:false,trying:false,settings:{gardenName:'G',replyDays:7,onDecline:'keep',onNoReply:'keep',fee:0,reqQ:0,season:2026},plots:[],people:[],offers:[],history:[]};
      let n=++s.n;s.plots.push({id:'L'+n,n,label:'1',size:'full',openSince:'2026-12-01',retired:false});
      for(let i=1;i<=11;i++){n=++s.n;s.people.push({id:'P'+n,n,name:'Person '+i,contact:'',note:'',joined:'2025-01-01',accepts:[i<11?'half':'full'],status:'waiting',hold:null,movedOn:null,moveN:0,plotId:null,since:null,fee:0,paidOn:null,reqQ:0,hours:[],renewedSeason:0})}return JSON.stringify(s)}""")
    pg = open_(w=390, state=big)
    check("8 passed shown, rest folded", pg.locator("#v-next ul.why li:visible").count() == 8 and "Show 2 more passed over" in text(pg))
    click(pg, "#v-next summary")
    check("list expands to everyone", pg.locator("#v-next ul.why li:visible").count() == 10 and "Person 10" in text(pg))
    click(pg, "[data-act=offer]"); submit(pg)
    tab(pg, "plots"); click(pg, "[data-act=plothist]"); click(pg, "#dlg summary")
    check("history list expands too", pg.locator("#dlg ul.why li:visible").count() == 10)
    pg.keyboard.press("Escape")
    tab(pg, "waitlist"); click(pg, "[data-act=addperson]"); submit(pg, name="N" * 80)
    box = pg.locator("#undo").bounding_box()
    lines = pg.evaluate("(()=>{const r=document.createRange();r.selectNodeContents(document.getElementById('undo'));return r.getClientRects().length})()")
    check("Undo stays on one line at 390", lines == 1 and box["width"] >= 60 and box["x"] + box["width"] <= 390, (lines, box))
    check("privacy wording", "sends nothing to people on your list" in pg.inner_text("header"))

    # form errors and blank is not zero
    pg = open_()
    tab(pg, "gardeners")
    click(pg, "[data-act=hours]")
    for bad in ("", "-1", "0.1", "999", "abc", "0"):
        submit(pg, hours=bad)
        check(f"hours {bad!r} rejected next to field", pg.is_visible("#dlg [data-err=hours]"))
    pg.fill("#dlg [name=hours]", "1")
    check("typing clears stale error", not pg.is_visible("#dlg [data-err=hours]"))
    submit(pg, date="2027-06-01", hours="1")
    check("future hours date rejected", pg.is_visible("#dlg [data-err=date]"))
    submit(pg, date="2026-12-28", hours="1.25")
    check("yesterday accepted", any(h["date"] == "2026-12-28" and h["q"] == 5 for x in data(pg)["people"] for h in x["hours"]))
    check("hours total shown", "3.75 logged of 8 required, 4.25 short" in text(pg), text(pg))
    click(pg, "[data-act=editgardener]"); submit(pg, fee="")
    check("blank fee is not zero", pg.is_visible("#dlg [data-err=fee]"))
    submit(pg, fee="40.555")
    check("3 decimals rejected", pg.is_visible("#dlg [data-err=fee]"))
    pg.keyboard.press("Escape")
    click(pg, "[data-act=newseason]"); submit(pg)
    check("new season: not renewed list", data(pg)["settings"]["season"] == 2027 and "Rosa Delgado (plot 1)" in text(pg) and "0 logged" in text(pg))
    click(pg, "[data-act=renew]")
    check("renew", "Everyone listed has renewed" in text(pg))
    tab(pg, "settings")
    pg.fill("#s-days", "99"); click(pg, "#setform button")
    check("bad reply days error", pg.is_visible("#seterr"))
    pg.clock.run_for(24 * 3600 * 1000)
    check("half-typed settings survive redraw", pg.input_value("#s-days") == "99")

    # XSS, long words, widths, CSV guard, public list
    for w in (390, 1440):
        pg = open_(w=w)
        tab(pg, "waitlist"); click(pg, "[data-act=addperson]")
        submit(pg, name="=<img src=x onerror=window.pwn=1>" + "Z" * 45, contact="q" * 120, note="w" * 300)
        for t in ("next", "waitlist", "plots", "gardeners", "history", "settings"):
            tab(pg, t)
            sw = pg.evaluate("document.documentElement.scrollWidth")
            check(f"no sideways scroll {t} @{w}", sw <= w, sw)
        tab(pg, "plots"); click(pg, "[data-act=addplot]"); submit(pg, label="L" * 20)
        tab(pg, "waitlist"); click(pg, "[data-act=public]")
        t = pg.inner_text("#dlg")
        check(f"public list initials only @{w}", "Grace" not in t and "G.K." in t and "ZZZ" not in t and "qqq" not in t, t)
        check(f"dialog fits @{w}", pg.evaluate("(()=>{const d=document.getElementById('dlg');return d.scrollWidth<=d.clientWidth+1})()"))
        pg.keyboard.press("Escape")
        check(f"no script injection @{w}", not pg.evaluate("window.pwn") and pg.locator("main img").count() == 0)
        small = pg.evaluate("[...document.querySelectorAll('button,select,input:not([type=checkbox]):not([type=file]):not([tabindex])')].filter(x=>{const r=x.getBoundingClientRect();return r.height&&(r.height<44||r.width<44)}).length")
        check(f"44px targets @{w}", small == 0, small)
        check(f"no errors @{w}", not pg.errors, pg.errors)
    later(pg)
    with pg.expect_download() as dl:
        pg.click("[data-act=csv]")
    csv = pathlib.Path(dl.value.path()).read_text("utf-8-sig")
    check("csv formula guard", "\"'=<img" in csv, csv[-500:])

    # export / import across a year
    pg = open_("2026-12-31T12:00:00")
    click(pg, "[data-act=declined]"); tab(pg, "settings"); later(pg)
    with pg.expect_download() as dl:
        pg.click("#export")
    good = pathlib.Path(dl.value.path()).read_text()
    q = open_("2027-01-02T09:00:00")
    tab(q, "settings")
    def imp(page, body):
        later(page)
        page.set_input_files("#import", files=[{"name": "b.json", "mimeType": "application/json", "buffer": body.encode()}])
        page.wait_for_function("document.getElementById('dlg').open || !document.getElementById('imperr').hidden")
    imp(q, good)
    check("import asks first", q.is_visible("#dlg") and stored(q) is None)
    submit(q)
    check("export passes its own import", data(q) == json.loads(good))
    click(q, "#undo")
    check("import can be undone", data(q) != json.loads(good))
    base = stored(q)
    bad = [("junk", "{"), ("array", "[]"), ("other", '{"app":"x"}')]
    for label, mut in [("bad date", lambda d: d["offers"][0].__setitem__("made", "2026-02-30")),
                       ("two live offers", lambda d: d["offers"].append(dict(next(o for o in d["offers"] if o["outcome"] is None), id="O%d" % d["n"], n=d["n"]))),
                       ("bad plot ref", lambda d: d["offers"][0].__setitem__("plotId", "L999")),
                       ("negative fee", lambda d: d["settings"].__setitem__("fee", -1)),
                       ("float hours", lambda d: d["people"][0]["hours"].append({"id": "H1", "date": "2026-01-01", "q": 1.5, "season": 2026})),
                       ("bad passed", lambda d: next(h for h in d["history"] if h["kind"] == "offered").__setitem__("passed", [{"code": "<x>"}]))]:
        d = json.loads(good); mut(d); bad.append((label, json.dumps(d)))
    for label, body in bad:
        imp(q, body)
        check(f"invalid import ({label}) changes nothing", q.is_visible("#imperr") and not q.is_visible("#dlg") and stored(q) == base)

    # corrupt storage, blocked storage, second tab
    pg = open_(state="{not json")
    check("corrupt storage warns and is not overwritten", pg.is_visible("#savewarn") and stored(pg) == "{not json")
    tab(pg, "plots"); click(pg, "[data-act=addplot]"); submit(pg, label="1")
    check("unreadable copy kept", pg.evaluate("localStorage.getItem('nextbed.v1.unreadable')") == "{not json")
    pg = open_(init="Storage.prototype.setItem=function(){throw new Error('full')}")
    click(pg, "[data-act=accepted]")
    check("save failure warning", pg.is_visible("#savewarn") and "Not saved" in pg.inner_text("#savewarn"))
    ctx = b.new_context()
    a = open_(ctx=ctx); tab(a, "plots"); click(a, "[data-act=addplot]"); submit(a, label="T1")
    c = open_(ctx=ctx); tab(c, "plots"); click(c, "[data-act=addplot]"); submit(c, label="T2")
    a.wait_for_timeout(200)
    check("other tab picks up changes", "T2" in text(a) and not a.is_visible("#undo"))

    # history, back button
    pg = open_()
    click(pg, "[data-act=offer]"); submit(pg)
    tab(pg, "waitlist"); click(pg, "#v-waitlist article:has-text('Ben Carter') [data-act=personhist]")
    t = pg.inner_text("#dlg")
    check("person history shows why someone got a plot first", "offered to Omar Haddad" in t and "Ben Carter does not take a half plot" in t, t)
    pg.keyboard.press("Escape")
    pg.go_back()
    check("back button returns to previous section", pg.is_visible("#v-next"))

    # printing with many people
    pg = open_()
    s = pg.evaluate("""()=>{const s={app:'nextbed',v:1,n:0,sample:false,trying:false,settings:{gardenName:'W'.repeat(80),replyDays:7,onDecline:'keep',onNoReply:'keep',fee:0,reqQ:0,season:2026},plots:[],people:[],offers:[],history:[]};
      for(let i=0;i<300;i++){const n=++s.n;s.people.push({id:'P'+n,n,name:'Aaaa Bbbb Cccc',contact:'',note:'',joined:'2025-01-01',accepts:['full'],status:'waiting',hold:null,movedOn:null,moveN:0,plotId:null,since:null,fee:0,paidOn:null,reqQ:0,hours:[],renewedSeason:0})}return JSON.stringify(s)}""")
    pg = open_(state=s)
    pg.emulate_media(media="print")
    check("print shows only the public list", pg.is_visible("#printarea") and not pg.is_visible(".wrap"))
    check("table header repeats", pg.evaluate("getComputedStyle(document.querySelector('#printarea thead')).display") == "table-header-group")
    pages = pg.pdf(format="Letter").count(b"/Type /Page\n")
    check("300 people print over several pages", pages > 1, pages)
    print("printed pages for 300 people:", pages)
    b.close()

bad = [n for n, ok in results if not ok]
print("browser checks", len(results), "failed", len(bad), bad)
raise SystemExit(bool(bad))
