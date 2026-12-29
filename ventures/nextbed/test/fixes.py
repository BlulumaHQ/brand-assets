"""Regression tests for: amounts actually paid, touched-not-compared settings, new-season confirm, two tabs.
python3 fixes.py [path/to/app.html]"""
import json, os, pathlib, datetime as dt, tempfile, re, sys
from playwright.sync_api import sync_playwright
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent / "app.html").resolve()
TMP = pathlib.Path(tempfile.mkdtemp())
PAGE = TMP / "p.html"
PAGE.write_text('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + APP.read_text())
KEY = "nextbed.v1"
results = []

def check(name, cond, info=""):
    results.append((name, bool(cond)))
    if not cond:
        print("FAIL", name, str(info)[:300])

def old_state(fee_each, season=2026, garden_fee=3550):
    """Data exactly as the previous version saved it: paid date only, no amount."""
    s = {"app": "nextbed", "v": 1, "n": 0, "sample": False, "trying": False,
         "settings": {"gardenName": "G", "replyDays": 7, "onDecline": "keep", "onNoReply": "keep", "fee": garden_fee, "reqQ": 8, "season": season},
         "plots": [], "people": [], "offers": [], "history": []}
    for i, (name, fee, paid_on) in enumerate(fee_each, 1):
        s["n"] += 1; l = "L%d" % s["n"]
        s["plots"].append({"id": l, "n": s["n"], "label": str(i), "size": "full", "openSince": "2026-01-01", "retired": False})
        s["n"] += 1
        s["people"].append({"id": "P%d" % s["n"], "n": s["n"], "name": name, "contact": "", "note": "", "joined": "2025-01-01", "accepts": ["full"],
                            "status": "gardener", "hold": None, "movedOn": None, "moveN": 0, "plotId": l, "since": "2026-01-01", "fee": fee,
                            "paidOn": paid_on, "reqQ": 8, "hours": [], "renewedSeason": season})
    return s

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None, args=["--no-sandbox"])

    def open_(state=None, ctx=None, w=1440, when="2026-12-29T10:00:00", init=None):
        ctx = ctx or b.new_context(viewport={"width": w, "height": 900}, accept_downloads=True)
        pg = ctx.new_page(); pg.set_default_timeout(4000)
        pg.errors = []
        pg.on("pageerror", lambda x: pg.errors.append(str(x)))
        pg.clock.install(time=dt.datetime.fromisoformat(when))
        if init:
            pg.add_init_script(init)
        pg.goto(PAGE.as_uri())
        if state is not None:
            pg.evaluate("([k,v])=>localStorage.setItem(k,v)", [KEY, json.dumps(state)])
            pg.reload()
        return pg

    later = lambda pg: pg.clock.run_for(800)
    stored = lambda pg: pg.evaluate("k=>localStorage.getItem(k)", KEY)
    data = lambda pg: json.loads(stored(pg) or "null")
    text = lambda pg, s="main": pg.inner_text(s)
    def click(pg, sel):
        later(pg); pg.locator(sel).first.click()
    def tab(pg, t):
        click(pg, f'nav button[data-tab="{t}"]')
    def submit(pg, **vals):
        for k, v in vals.items():
            pg.fill(f"#dlg [name={k}]", v)
        click(pg, "#dlg button[type=submit]")
    card = lambda pg, n: pg.locator("#v-gardeners article", has_text=n).inner_text()
    on = lambda pg, n, a: click(pg, f"#v-gardeners article:has-text('{n}') [data-act={a}]")
    person = lambda pg, n: next(x for x in data(pg)["people"] if x["name"] == n)

    def section(name, fn):
        try:
            fn()
        except Exception as e:
            check(name + " (ran to the end)", False, str(e).split("\n")[0])

    # ---------------- 1. amounts actually paid
    def payments():
        pg = open_(old_state([("Ann", 3550, "2026-03-01"), ("Ben", 3550, None)])); tab(pg, "gardeners")
        check("upgrade: old paid record reads as paid 35.50", "Fee $35.50: paid $35.50 on Mar 1, 2026" in card(pg, "Ann"), card(pg, "Ann"))
        check("upgrade: old unpaid record stays owed", "Fee $35.50: owed" in card(pg, "Ben"))
        on(pg, "Ann", "editgardener"); submit(pg, fee="50")
        check("fee raised: paid stays 35.50", "Fee $50.00: paid $35.50 on Mar 1, 2026, $14.50 still owed" in card(pg, "Ann"), card(pg, "Ann"))
        check("fee raised: stored as integer cents", person(pg, "Ann").get("paid") == 3550 and person(pg, "Ann")["paidOn"] == "2026-03-01")
        check("fee raised: totals", "2 owe the fee ($50.00)" in text(pg).replace("\n", " ").replace("2owe", "2 owe"), text(pg)[:200])
        tab(pg, "history"); check("fee change writes no new payment line", "paid the season fee of $50.00" not in text(pg))
        tab(pg, "gardeners")
        on(pg, "Ann", "editgardener"); submit(pg, fee="30")
        check("fee lowered: overpaid shown", "Fee $30.00: paid $35.50 on Mar 1, 2026, $5.50 overpaid" in card(pg, "Ann"), card(pg, "Ann"))
        t = re.sub(r"\s+", " ", text(pg))
        check("overpaid total, not netted against owed", "1 owe the fee ($35.50)" in t.replace("1owe", "1 owe") and "overpaid ($5.50)" in t, t[:200])
        check("no mark-paid button when nothing owed", pg.locator("#v-gardeners article:has-text('Ann') [data-act=paid]").count() == 0)
        on(pg, "Ben", "paid")
        check("payment dialog prefills what is owed", pg.input_value("#d-amount") == "35.50")
        for bad in ("", "0", "-1", "1.234", "100000.01"):
            submit(pg, amount=bad)
            check(f"amount {bad!r} refused", pg.is_visible("#dlg [data-err=amount]") and person(pg, "Ben")["paid" if "paid" in person(pg, "Ben") else "paidOn"] in (0, None))
        submit(pg, amount="10")
        check("part payment text", "Fee $35.50: paid $10.00 on Dec 29, 2026, $25.50 still owed" in card(pg, "Ben"), card(pg, "Ben"))
        on(pg, "Ben", "paid")
        check("second payment prefills the rest", pg.input_value("#d-amount") == "25.50")
        submit(pg, amount="30", paidOn="2026-12-01")
        check("payments add up, latest date kept", "paid $40.00 on Dec 29, 2026, $4.50 overpaid" in card(pg, "Ben"), card(pg, "Ben"))
        tab(pg, "history")
        check("history says part and total", "Ben paid $10.00 on Dec 29, 2026 (season 2026 total $10.00 of $35.50)" in text(pg) and "Ben paid $30.00 on Dec 1, 2026 (season 2026 total $40.00 of $35.50)" in text(pg), text(pg)[:400])
        tab(pg, "gardeners")
        on(pg, "Ben", "editgardener"); submit(pg, paidOn="")
        check("amount without date refused", pg.is_visible("#dlg [data-err=paidOn]"))
        submit(pg, paid="0", paidOn="2026-01-05")
        check("date without amount refused", pg.is_visible("#dlg [data-err=paid]"))
        submit(pg, paid="0", paidOn="")
        check("payment can be taken back", "Fee $35.50: owed" in card(pg, "Ben") and person(pg, "Ben")["paid"] == 0)
        tab(pg, "history")
        check("take-back in history", "payment of $40.00 by Ben" in text(pg))
        with pg.expect_download() as dl:
            tab(pg, "settings"); later(pg); pg.click("#export")
        out = pathlib.Path(dl.value.path()).read_text()
        q = open_(); tab(q, "settings"); later(q)
        q.set_input_files("#import", files=[{"name": "b.json", "mimeType": "application/json", "buffer": out.encode()}])
        q.wait_for_function("document.getElementById('dlg').open"); submit(q)
        check("export/import identical", data(q) == json.loads(out))
        # old backup file
        old = old_state([("Old Ann", 1234, "2025-05-05"), ("Old Zed", 0, "2025-06-06"), ("Old Bo", 999, None)])
        old["history"].append({"n": 1, "date": "2025-05-05", "kind": "paid", "plotId": "L1", "plot": "1", "personId": "P2", "person": "Old Ann", "fee": 1234, "paidOn": "2025-05-05"})
        q = open_(); tab(q, "settings"); later(q)
        q.set_input_files("#import", files=[{"name": "old.json", "mimeType": "application/json", "buffer": json.dumps(old).encode()}])
        q.wait_for_function("document.getElementById('dlg').open"); submit(q)
        d = data(q)
        check("old backup: amounts upgraded", [x.get("paid") for x in d["people"]] == [1234, 0, 0], d["people"])
        strip = json.loads(json.dumps(d)); [x.pop("paid", None) for x in strip["people"]]
        check("old backup: nothing else lost or changed", strip == old, strip)
        tab(q, "gardeners"); on(q, "Old Zed", "editgardener"); submit(q, note="kept")
        check("old zero-fee paid date survives an edit", person(q, "Old Zed")["paidOn"] == "2025-06-06" and person(q, "Old Zed")["note"] == "kept")
        for label, mut in (("negative", -1), ("float", 1.5), ("text", "5"), ("amount without date", 5)):
            bad = json.loads(json.dumps(old)); bad["people"][2]["paid"] = mut
            later(q); tab(q, "settings"); before = stored(q)
            q.set_input_files("#import", files=[{"name": "x.json", "mimeType": "application/json", "buffer": json.dumps(bad).encode()}])
            q.wait_for_function("!document.getElementById('imperr').hidden")
            check(f"bad amount ({label}) rejected", stored(q) == before)
    section("payments", payments)

    # ---------------- 2. settings the user typed, equal to the sample values
    def touched():
        def own(pg):
            later(pg); pg.locator("#own").click()
        for field, val, key, want in (("#s-fee", "40.00", "fee", 4000), ("#s-hours", "8", "reqQ", 32), ("#s-name", "Sample Street Garden", "gardenName", "Sample Street Garden"), ("#s-days", "7", "replyDays", 7)):
            pg = open_(); tab(pg, "settings"); pg.fill(field, val); click(pg, "#setform button"); own(pg)
            s = data(pg)["settings"]
            check(f"typed {field}={val} (same as sample) is kept", s[key] == want, s)
            check(f"{field}: recorded as touched in the data", len(s.get("touched", [])) == 1, s)
            check(f"{field}: other fields are empty defaults", sum(1 for k, v in (("gardenName", ""), ("fee", 0), ("reqQ", 0)) if k != key and s[k] != v) == 0, s)
        pg = open_(); tab(pg, "settings"); pg.fill("#s-fee", "40"); click(pg, "#clearsample")
        check("banner clear keeps the typed, unsaved fee in the form", pg.input_value("#s-fee") == "40" and pg.input_value("#s-name") == "" and pg.input_value("#s-hours") == "0")
        click(pg, "#setform button")
        check("and saving it stores 40", data(pg)["settings"]["fee"] == 4000)
        pg = open_(); tab(pg, "settings"); click(pg, "#setform button"); own(pg)
        s = data(pg)["settings"]
        check("untouched form carries nothing", s["fee"] == 0 and s["reqQ"] == 0 and s["gardenName"] == "" and not s.get("touched"), s)
        with pg.expect_download() as dl:
            later(pg); tab(pg, "settings"); pg.fill("#s-fee", "1"); click(pg, "#setform button"); later(pg); pg.click("#export")
        out = pathlib.Path(dl.value.path()).read_text()
        check("touched survives export", json.loads(out)["settings"]["touched"] == ["fee"])
    section("touched", touched)

    # ---------------- 3. new season says what it resets
    def season():
        st = old_state([("Ann", 3550, "2026-03-01"), ("Ben", 5000, None), ("Cat", 2000, None), ("Dan", 3550, "2026-04-01")])
        st["people"][0]["paid"] = 3550; st["people"][1]["paid"] = 1000; st["people"][2]["paid"] = 0; st["people"][3]["paid"] = 4000
        st["people"][1]["paidOn"] = "2026-03-15"
        st["people"][0]["hours"] = [{"id": "H90", "date": "2026-05-01", "q": 10}]; st["people"][1]["reqQ"] = 4
        pg = open_(st); tab(pg, "gardeners"); before = stored(pg)
        click(pg, "#v-gardeners [data-act=newseason]")
        t = re.sub(r"\s+", " ", pg.inner_text("#dlg"))
        for want in ("4 gardeners", "Unpaid for season 2026: $60.00 from 2 gardeners", "$85.50 recorded from 3 gardeners", "Overpaid $4.50 from 1 gardener",
                     "2 gardeners have a different season fee now", "1 gardener has different required hours now", "4 gardeners will owe $35.50 each, $142.00 in total",
                     "2.5 hours logged by 1 gardener", "Undo"):
            check(f"confirm says: {want}", want in t, t)
        click(pg, "#dlg [data-close]")
        check("cancel changes nothing", stored(pg) == before and pg.locator("#undo:visible").count() == 0)
        click(pg, "#v-gardeners [data-act=newseason]"); submit(pg)
        d = data(pg); g = [x for x in d["people"] if x["status"] == "gardener"]
        check("result matches confirm: 4 owe 35.50", len(g) == 4 and all(x["fee"] == 3550 and x["paid"] == 0 and x["paidOn"] is None for x in g))
        t = re.sub(r"\s+", " ", text(pg))
        check("result matches confirm: total", "($142.00)" in t and "Fee $35.50: owed" in t, t[:300])
        # newer work after the reset is undone first, never skipped
        on(pg, "Ann", "paid"); submit(pg, amount="5")
        click(pg, "#undo")
        check("first undo removes only the later payment", data(pg)["settings"]["season"] == 2027 and person(pg, "Ann")["paid"] == 0)
        check("undo names what it undid", "Fee marked paid" in pg.inner_text("#toast"))
        click(pg, "#undo")
        d = data(pg)
        check("second undo restores the old season exactly", d["settings"]["season"] == 2026 and [x["paid"] for x in d["people"]] == [3550, 1000, 0, 4000] and [x["fee"] for x in d["people"]] == [3550, 5000, 2000, 3550], d)
        pg = open_(old_state([])); tab(pg, "gardeners"); click(pg, "[data-act=newseason]")
        check("no gardeners: says so", "no gardeners" in pg.inner_text("#dlg").lower())
        pg = open_(st, w=390); tab(pg, "gardeners"); click(pg, "[data-act=newseason]")
        check("confirm fits at 390", pg.evaluate("(()=>{const d=document.getElementById('dlg');return d.scrollWidth<=d.clientWidth+1&&document.documentElement.scrollWidth<=390})()"))
    section("season", season)

    # ---------------- 4. two tabs
    base = lambda: old_state([("Ann", 3550, None), ("Ben", 3550, None)])
    NOEVENT = "addEventListener('storage',function(e){e.stopImmediatePropagation()},true)"
    def pair(st, stale_has_event=True):
        ctx = b.new_context()
        a = open_(st, ctx=ctx, init=None)
        if not stale_has_event:
            a.close(); a = open_(ctx=ctx, init=NOEVENT)
        c = open_(ctx=ctx)
        return a, c
    def addplot(pg, label):
        tab(pg, "plots"); click(pg, "[data-act=addplot]"); submit(pg, label=label)
    labels = lambda pg: [x["label"] for x in data(pg)["plots"]]

    def tabs_revision():
        # the event never arrives: only the revision check protects
        a, c = pair(base(), False); tab(a, "plots"); click(a, "[data-act=addplot]"); a.fill("#d-label", "OLD")
        addplot(c, "NEW")
        click(a, "#dlg button[type=submit]")
        check("stale tab does not overwrite", "NEW" in labels(c) and "OLD" not in labels(c), labels(c))
        check("stale tab says so and keeps the typed label", "another tab" in a.inner_text("body") and a.input_value("#d-label") == "OLD")
        click(a, "#dlg button[type=submit]")
        check("second save keeps both", {"NEW", "OLD"} <= set(labels(c)), labels(c))
        a, c = pair(base(), False); addplot(c, "NEW")
        click(a, 'nav button[data-tab="plots"]'); click(a, "[data-act=addplot]")
        check("first click in a stale tab only refreshes it", not a.is_visible("#dlg") and "NEW" in text(a))
        a, c = pair(base(), False); tab(a, "gardeners"); tab(c, "gardeners")
        on(c, "Ann", "paid"); submit(c)
        on(a, "Ben", "paid")
        check("stale one-tap action keeps the other payment", person(c, "Ann")["paid"] == 3550)
        a, c = pair(base(), False); addplot(a, "A1"); addplot(c, "C1")
        click(a, "#undo")
        check("stale undo does not wipe newer work", "C1" in labels(c) and "A1" in labels(c), labels(c))
        a, c = pair(base(), False); tab(a, "gardeners"); click(a, "[data-act=newseason]"); tab(c, "gardeners"); on(c, "Ann", "paid"); submit(c)
        submit(a)
        check("stale season confirm does nothing", data(c)["settings"]["season"] == 2026 and person(c, "Ann")["paid"] == 3550)
        t = a.inner_text("#dlg") if a.is_visible("#dlg") else ""
        check("season confirm rebuilt with new numbers", "$35.50 from 1 gardener" in re.sub(r"\s+", " ", t), t)
    section("tabs revision", tabs_revision)

    def tabs_typing():
        a, c = pair(base()); tab(a, "waitlist"); click(a, "[data-act=addperson]"); a.fill("#d-name", "Half typed na"); a.fill("#d-note", "my note")
        addplot(c, "NEW"); a.wait_for_timeout(200)
        check("open form keeps typed text", a.is_visible("#dlg") and a.input_value("#d-name") == "Half typed na" and a.input_value("#d-note") == "my note")
        check("open form explains", "another tab" in a.inner_text("#dlg"))
        a.keyboard.type("!")
        check("cursor stays in the field being typed in", a.input_value("#d-note") == "my note!" and a.input_value("#d-name") == "Half typed na", a.input_value("#d-note"))
        submit(a)
        check("then saving keeps both", "NEW" in labels(c) and any(x["name"] == "Half typed na" for x in data(c)["people"]))
        a, c = pair(base()); tab(a, "gardeners"); click(a, "#v-gardeners article:has-text('Ann') [data-act=personhist]")
        addplot(c, "H1"); a.wait_for_timeout(200)
        t = a.inner_text("#dlg")
        check("read-only box refreshes without claiming typed text", "newer data" in t and "you typed" not in t, t)
        a, c = pair(base()); tab(a, "gardeners"); on(a, "Ann", "editgardener"); a.fill("#d-note", "from A")
        tab(c, "gardeners"); on(c, "Ann", "editgardener"); submit(c, contact="from C")
        a.wait_for_timeout(200); submit(a)
        x = person(c, "Ann")
        check("edit form: untouched fields do not overwrite the other tab", x["contact"] == "from C" and x["note"] == "from A", x)
        a, c = pair(base()); tab(a, "gardeners"); on(a, "Ann", "paid"); a.fill("#d-amount", "12")
        tab(c, "gardeners"); on(c, "Ann", "paid"); submit(c)
        a.wait_for_timeout(200)
        check("payment dialog blocked after other tab paid, text kept", a.input_value("#d-amount") == "12" and a.is_disabled("#dlg button[type=submit]"))
        a, c = pair(base()); tab(a, "waitlist"); click(a, "[data-act=addperson]"); a.fill("#d-name", "W1"); submit(a)
        click(a, "#v-waitlist [data-act=editperson]"); a.fill("#d-note", "for W1")
        click(c, "#undo") if c.locator("#undo:visible").count() else None
        tab(c, "waitlist"); click(c, "#v-waitlist [data-act=remove]"); submit(c)
        a.wait_for_timeout(200)
        check("record removed elsewhere: typed text kept, save off", a.input_value("#d-note") == "for W1" and a.is_disabled("#dlg button[type=submit]"))
        a, c = pair(base()); tab(a, "settings"); a.fill("#s-days", "12")
        tab(c, "settings"); c.fill("#s-name", "Renamed by C"); click(c, "#setform button")
        a.wait_for_timeout(200)
        check("settings: typed field kept, others refreshed", a.input_value("#s-days") == "12" and a.input_value("#s-name") == "Renamed by C")
        click(a, "#setform button")
        s = data(c)["settings"]
        check("settings: stale tab save keeps the other tab's name", s["gardenName"] == "Renamed by C" and s["replyDays"] == 12, s)
        a, c = pair(base()); addplot(a, "A1"); addplot(c, "C1"); a.wait_for_timeout(200)
        check("lost undo is announced", not a.is_visible("#undo") and "Undo" in a.inner_text("#toast") and "another tab" in a.inner_text("#toast"))
        for x in (a, c):
            check("no script errors", not x.errors, x.errors)
    section("tabs typing", tabs_typing)
    # ---------------- 5. history shows each payment, not the running total
    def pay_history():
        st = old_state([("Cy Park", 6000, None)], garden_fee=6000)
        pg = open_(st); tab(pg, "gardeners")
        for amt in ("50", "10"):
            on(pg, "Cy Park", "paid"); submit(pg, amount=amt)
        tab(pg, "history"); t = text(pg)
        check("each payment shows its own amount and the total", "Cy Park paid $10.00 on Dec 29, 2026 (season 2026 total $60.00 of $60.00)" in t and "Cy Park paid $50.00 on Dec 29, 2026 (season 2026 total $50.00 of $60.00)" in t, t)
        check("running total never worded as one payment", "paid the season fee of $60.00" not in t, t)
        tab(pg, "gardeners"); on(pg, "Cy Park", "editgardener"); submit(pg, paid="45")
        tab(pg, "history"); t = text(pg)
        check("lowering is a correction", "Correction for Cy Park: recorded amount lowered by $15.00 (season 2026 total $45.00 of $60.00). Not a payment." in t, t)
        sums = lambda: sum(h.get("amt", 0) for h in data(pg)["history"] if h.get("season") == 2026)
        check("amounts add up after correction", sums() == 4500 == person(pg, "Cy Park")["paid"], sums())
        tab(pg, "gardeners"); on(pg, "Cy Park", "editgardener"); submit(pg, paidOn="2026-12-01")
        tab(pg, "history")
        check("date change is a correction", "Correction for Cy Park: payment date changed to Dec 1, 2026" in text(pg) and sums() == 4500, text(pg))
        tab(pg, "gardeners"); on(pg, "Cy Park", "editgardener"); submit(pg, paid="0", paidOn="")
        check("take-back adds up to zero", sums() == 0)
        old = old_state([("Old Ann", 6000, "2026-03-01")], garden_fee=6000)
        old["history"].append({"n": 1, "date": "2026-03-01", "kind": "paid", "plotId": "L1", "plot": "1", "personId": "P2", "person": "Old Ann", "fee": 6000, "paidOn": "2026-03-01"})
        pg = open_(old); tab(pg, "history")
        check("old line is neutral about a single payment", "Old Ann: $60.00 recorded as paid in total, dated Mar 1, 2026 (older record; single payment amounts were not saved)" in text(pg), text(pg))
    section("payment history", pay_history)

    # ---------------- 6. offer window open across midnight
    def midnight():
        def start(copy):
            pg = open_(old_state([], garden_fee=0), when="2026-12-29T23:58:00")
            tab(pg, "plots"); click(pg, "[data-act=addplot]"); submit(pg, label="1")
            tab(pg, "waitlist"); click(pg, "[data-act=addperson]"); submit(pg, name="Wai")
            tab(pg, "next"); click(pg, "[data-act=offer]")
            if copy:
                click(pg, "#copymsg")
            msg = pg.input_value("#d-msg")
            pg.clock.run_for(3 * 60 * 1000)
            click(pg, "#dlg button[type=submit]")
            return pg, msg
        for copy in (True, False):
            pg, msg = start(copy)
            check(f"midnight (copied={copy}): asks before recording", pg.is_visible("#datebox") and not data(pg)["offers"])
            check(f"midnight (copied={copy}): message dates kept by default", pg.input_value("#d-made") == "2026-12-29" and pg.input_value("#d-replyBy") == "2027-01-05" and pg.input_value("#d-msg") == msg)
            click(pg, "#dlg button[type=submit]")
            o = data(pg)["offers"]
            check(f"midnight (copied={copy}): records the message dates", len(o) == 1 and o[0]["made"] == "2026-12-29" and o[0]["replyBy"] == "2027-01-05", o)
        pg, msg = start(True)
        pg.check("#datebox input[value=new]")
        check("new dates chosen: message follows", pg.input_value("#d-replyBy") == "2027-01-06" and "Jan 6, 2027" in pg.input_value("#d-msg"))
        click(pg, "#dlg button[type=submit]")
        o = data(pg)["offers"]
        check("new dates recorded", o and o[0]["made"] == "2026-12-30" and o[0]["replyBy"] == "2027-01-06", o)
    section("midnight", midnight)

    # ---------------- 7. give up with money owed; declined is for good
    def words():
        pg = open_(old_state([("Cy Park", 6000, None), ("Zoe", 6000, "2026-01-01")], garden_fee=6000)); tab(pg, "gardeners")
        on(pg, "Cy Park", "giveup")
        check("give up states the unpaid amount", "$60.00 of the season 2026 fee is still unpaid" in pg.inner_text("#dlg"), pg.inner_text("#dlg"))
        click(pg, "#dlg [data-close]"); on(pg, "Zoe", "giveup")
        check("nothing owed: no unpaid line", "unpaid" not in pg.inner_text("#dlg"), pg.inner_text("#dlg"))
        pg = open_()
        check("offer card says decline is for good", "will not suggest this same plot to them again, even after it changes gardener" in pg.locator("#v-next article").first.inner_text())
    section("words", words)
    b.close()

bad = [n for n, ok in results if not ok]
print("fix checks", len(results), "failed", len(bad))
raise SystemExit(bool(bad))
