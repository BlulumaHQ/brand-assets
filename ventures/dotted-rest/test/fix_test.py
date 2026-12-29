"""Regression tests for the three acceptance failures and for two open tabs. usage: python3 fix_test.py"""
import sys, json, pathlib, datetime, re
from playwright.sync_api import sync_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / "app.html").read_text()
URL = "https://dotted.test/app"
KEY = "dotted-rest:v1"
n_ok = 0
bad = []

def ok(c, what):
    global n_ok
    if c: n_ok += 1
    else:
        bad.append(what); print("FAIL", what)

def context(b):
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    ctx.route("**/*", lambda r: r.fulfill(body="<!doctype html><meta charset=utf-8><body>" + APP, content_type="text/html") if r.request.url == URL else r.abort())
    return ctx

def page(ctx, when, state=None, deaf=False):
    pg = ctx.new_page(); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.clock.install(time=datetime.datetime.fromisoformat(when))
    if deaf:  # a tab that never gets the storage event (frozen or late)
        pg.add_init_script("window.addEventListener('storage',e=>e.stopImmediatePropagation(),true)")
    if state is not None:
        pg.add_init_script(f"if(!localStorage.getItem('seeded')){{localStorage.setItem('{KEY}',{json.dumps(json.dumps(state))});localStorage.setItem('seeded','1')}}")
    pg.goto(URL); return pg

def wait(pg): pg.clock.run_for(800)
def click(pg, sel): wait(pg); pg.click(sel)
def tab(pg, t): click(pg, f"[data-tab={t}]")
def stored(pg):
    v = pg.evaluate(f"localStorage.getItem('{KEY}')"); return json.loads(v) if v else None
def confirm(pg): wait(pg); pg.click("#yes"); wait(pg)
def cents(t): return int(re.sub(r"[^\d]", "", t)) * (-1 if "-" in t else 1)
def card(pg, name): return pg.locator("#families article", has=pg.locator("h3", has_text=name))
def moved(pg): return pg.locator("#families button[data-moved]").first.inner_text()

def base(status="", to="2027-02-10", off=()):
    return dict(v=1, settings=dict(cur="$", mode="advance", studio=""),
        families=[dict(id="f1", name="Lee", start="2027-01", opening=0)],
        students=[dict(id="s1", fam="f1", name="Ava", first="2027-01-04", last="", every=1, slots=[dict(id="t1", wd=1, time="16:00", len=30, **{"from": "", "until": ""})], rates=[{"from": "", "cents": 4000}])],
        off=list(off), marks=[dict(sid="s1", slot="t1", date="2027-01-25", status=status, to=to)] if (status or to) else [], extras=[], pays=[], bills=[])

def send_month(pg, month_clicks=0):
    for _ in range(abs(month_clicks)): click(pg, "#nextM" if month_clicks > 0 else "#prevM")
    click(pg, "#families [data-act=send]"); confirm(pg)

def change(pg, key, status, to=None):
    sel = f"#families button[data-k='{key}']"
    pg.evaluate("()=>document.querySelectorAll('#families details').forEach(d=>d.open=true)")
    wait(pg); pg.locator(sel).last.click(); wait(pg)
    pg.check(f"#lf input[value='{status}']")
    if to is not None: pg.fill("#lTo", to)
    pg.click("#lf .primary"); wait(pg)

def item1(b):
    for status, want in (("teacher", "not charged"), ("credit", "credit given")):
        ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base(status)); click(pg, "#nextM"); t = moved(pg)
        ok(want in t and "billed in" not in t, f"1 unsent {status}: {t!r}"); ctx.close()
        ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base(status)); send_month(pg); click(pg, "#nextM"); t = moved(pg)
        ok(want in t and "billed in" not in t, f"1 sent {status}: {t!r}"); ctx.close()
        # billed first, changed afterwards
        ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base()); send_month(pg); change(pg, "s1|2027-01-25|t1", status); click(pg, "#nextM"); t = moved(pg)
        ok(want in t and "billed in" not in t and "$40.00" in t and "comes off the next bill" in t, f"1 changed after sending {status}: {t!r}"); ctx.close()

def item2(b):
    ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base()); click(pg, "#nextM"); t = moved(pg)
    ok("will be on the January 2027 bill" in t and "billed" not in t, f"2 unsent: {t!r}")
    click(pg, "#prevM"); send_month(pg); click(pg, "#nextM"); t = moved(pg)
    ok("billed in January 2027" in t, f"2 sent: {t!r}")
    click(pg, "#prevM"); click(pg, "#families [data-act=unsend]"); confirm(pg); click(pg, "#nextM"); t = moved(pg)
    ok("billed" not in t and "will be on the January 2027 bill" in t, f"2 unsent again: {t!r}"); ctx.close()
    # January skipped: February is sent first without ever billing January, before the move existed
    ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base(to="", status="teacher")); send_month(pg, 1)
    click(pg, "#prevM"); t = card(pg, "Lee").inner_text()
    ok("went on a later bill" in t, f"2 skipped, all billed later: {t!r}")
    change(pg, "s1|2027-01-25|t1", "", "2027-02-10"); click(pg, "#nextM"); t = moved(pg)
    ok("will be on the next bill" in t and "billed in" not in t, f"2 skipped month: {t!r}"); ctx.close()
    # draft wording claims nothing as charged or billed
    off = [dict(id="o1", name="Holiday", **{"from": "2027-02-10", "to": "2027-02-10"})]
    ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base(off=off))
    click(pg, "#families [data-act=statement]"); t = pg.inner_text("#stmt")
    ok("to be charged" in t and "still charged" not in t and "Billed" not in t, f"2 draft statement: {t}"); pg.keyboard.press("Escape"); wait(pg)
    send_month(pg); click(pg, "#families [data-act=statement]"); t = pg.inner_text("#stmt")
    ok("still charged" in t and "Billed in advance" in t, f"2 sent statement: {t}"); ctx.close()
    # moved onto a day off, then cancelled: the dialog does not claim it is billed
    ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base("teacher", off=off)); click(pg, "#families button[data-k='s1|2027-01-25|t1']"); wait(pg); t = pg.inner_text("#dlg")
    ok("still billed" not in t and "stays on the bill" not in t and "not charged" in t, f"2 dialog: {t}"); ctx.close()

def totals_match(pg, label):
    text = pg.inner_text("#totals"); total = cents(re.search(r"bills: (-?\$[\d,.]+)", text).group(1))
    arts = pg.locator("#families article"); summed = 0; unlabelled = 0
    for i in range(arts.count()):
        a = arts.nth(i)
        if a.locator("[data-due]").count() == 0 or a.locator("h3 .chip").count(): continue
        summed += max(cents(a.locator("[data-due]").inner_text()), 0); unlabelled += 1
    ok(summed == total, f"3 {label}: cards without a sample label add to {summed}, total says {total} ({text})")

def item3(b):
    for how in ("send", "lesson", "payment"):
        ctx = context(b); pg = page(ctx, "2026-12-10T12:00:00")
        if how == "send": send_month_first(pg)
        elif how == "lesson":
            wait(pg); pg.locator("#families article[data-fam=sf1] button[data-k^='ss2|']").first.click(); wait(pg); pg.check("#lf input[value=teacher]"); pg.click("#lf .primary"); wait(pg)
        else:
            tab(pg, "pay"); pg.select_option("#payFam", "sf1"); pg.fill("#payAmt", "1"); click(pg, "#payForm .primary"); tab(pg, "month")
        totals_match(pg, how + " before own family")
        tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Zed"); pg.select_option("#sFam", ""); pg.fill("#sNew", "Zed family"); pg.fill("#sRate", "50"); click(pg, "#sf .primary"); tab(pg, "month")
        totals_match(pg, how + " with own family")
        click(pg, "#clearSample"); confirm(pg); s = stored(pg)
        ok([f["name"] for f in s["families"]] == ["Rivera", "Zed family"], f"3 {how}: kept family is converted {[f['name'] for f in s['families']]}")
        ok(not any(f.get("demo") or f.get("sample") for f in s["families"]) and not any(o.get("sample") or "sample" in o["name"] for o in s["off"]), f"3 {how}: nothing still marked sample")
        ok("sample" not in pg.inner_text("#tab-month").lower(), f"3 {how}: month view says sample: {pg.inner_text('#totals')}")
        totals_match(pg, how + " after clearing"); ok(not pg.errs, str(pg.errs)); ctx.close()
    # a name clash with an own family must not block using the sample
    ctx = context(b); pg = page(ctx, "2026-12-10T12:00:00")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Zed"); pg.select_option("#sFam", ""); pg.fill("#sNew", "Rivera"); pg.fill("#sRate", "50"); click(pg, "#sf .primary")
    tab(pg, "pay"); pg.select_option("#payFam", "sf1"); pg.fill("#payAmt", "1"); click(pg, "#payForm .primary")
    ok([f["name"] for f in stored(pg)["families"]] == ["Rivera 2", "Okafor (sample)", "Rivera"], f"3 name clash {[f['name'] for f in stored(pg)['families']]}"); ctx.close()

def send_month_first(pg):
    wait(pg); pg.locator("#families article[data-fam=sf1] [data-act=send]").click(); confirm(pg)

def two_tabs(b):
    T = "2027-01-10T12:00:00"
    # typing in a dialog while another tab saves
    ctx = context(b); a = page(ctx, T, base()); c = page(ctx, T)
    tab(a, "students"); click(a, "#families [data-act=editStu], [data-act=editStu]"); wait(a); a.fill("#sName", "Typed in old tab")
    tab(c, "students"); click(c, "[data-act=editStu]"); wait(c); c.fill("#sRate", "55"); click(c, "#sf .primary")
    a.wait_for_timeout(200)
    ok(a.is_visible("#dlg") and a.input_value("#sName") == "Typed in old tab", "tabs: typed text stays on screen")
    ok(a.is_visible("#dlg") and "another tab" in a.inner_text("#dlg").lower() and a.is_disabled("#sf .primary"), "tabs: stale dialog is told and cannot save")
    if a.is_visible("#dlg"): a.press("#sName", "Enter"); wait(a)
    s = stored(a); ok(s["students"][0]["rates"][0]["cents"] == 5500 and s["students"][0]["name"] == "Ava", "tabs: new tab's edit survives"); ctx.close()
    # no storage event at all: every writing action compares before writing
    ctx = context(b); a = page(ctx, T, base(), deaf=True); c = page(ctx, T)
    tab(a, "pay"); a.select_option("#payFam", "f1"); a.fill("#payAmt", "7")
    tab(c, "pay"); c.select_option("#payFam", "f1"); c.fill("#payAmt", "11"); click(c, "#payForm .primary")
    click(a, "#payForm .primary")
    ok([p["cents"] for p in stored(a)["pays"]] == [1100], f"tabs: stale tab did not overwrite {stored(a)['pays']}")
    ok("another tab" in a.inner_text("#msg").lower() and a.input_value("#payAmt") == "7", "tabs: says so and keeps what was typed")
    click(a, "#payForm .primary"); ok([p["cents"] for p in stored(a)["pays"]] == [1100, 700], "tabs: second tap saves on top of the new data"); ctx.close()
    # undo in a tab that missed the event
    ctx = context(b); a = page(ctx, T, base(), deaf=True); c = page(ctx, T)
    tab(a, "pay"); a.select_option("#payFam", "f1"); a.fill("#payAmt", "7"); click(a, "#payForm .primary")
    c.reload(); tab(c, "pay"); c.select_option("#payFam", "f1"); c.fill("#payAmt", "11"); click(c, "#payForm .primary")
    a.locator("#undo").scroll_into_view_if_needed(); click(a, "#undo")
    ok([p["cents"] for p in stored(a)["pays"]] == [700, 1100], f"tabs: stale undo refused {stored(a)['pays']}"); ctx.close()
    # half typed settings while another tab saves other settings
    ctx = context(b); a = page(ctx, T, base()); c = page(ctx, T)
    tab(a, "set"); a.fill("#setStudio", "Old tab studio")
    tab(c, "set"); c.fill("#setCur", "€"); c.select_option("#setMode", "arrears"); click(c, "#saveSet")
    a.wait_for_timeout(200)
    ok(a.input_value("#setStudio") == "Old tab studio" and a.input_value("#setCur") == "€", "tabs: typed setting kept, untouched ones refreshed")
    click(a, "#saveSet"); g = stored(a)["settings"]
    ok(g == dict(cur="€", mode="arrears", studio="Old tab studio"), f"tabs: settings merged {g}"); ctx.close()

def use(pg, fam, how):
    if how == "send":
        wait(pg); pg.locator(f"#families article[data-fam={fam}] [data-act=send]").click(); confirm(pg)
    else:
        tab(pg, "pay"); pg.select_option("#payFam", fam); pg.fill("#payAmt", "1"); click(pg, "#payForm .primary"); tab(pg, "month")

def clear_dialog(b):
    real = {"sf1": "Rivera", "sf2": "Okafor"}
    for used in ((), ("sf1",), ("sf2",), ("sf1", "sf2")):
        for also in ((False, True) if used else (False,)):
            label = f"clear used={used} also={also}"
            ctx = context(b); pg = page(ctx, "2026-12-10T12:00:00")
            for fam in used:
                use(pg, fam, "send" if fam == "sf1" else "payment")
                want = f"{real[fam]} now counts as your family and is in your totals."
                ok(want in pg.inner_text("#msg"), f"{label}: message on use {pg.inner_text('#msg')!r}")
            if not used:
                tab(pg, "pay"); pg.select_option("#payFam", "sf2"); tab(pg, "month")
            click(pg, "#clearSample")
            box = pg.locator("#alsoUsed")
            ok(box.count() == (1 if used else 0), label + ": option shown only when a sample family was changed")
            if used:
                ok(not box.is_checked(), label + ": option not ticked by default")
                n = len(used); ok(f"Also remove the {n} sample {'families' if n > 1 else 'family'} I changed" in pg.inner_text("#dlg"), label + ": option label " + pg.inner_text("#dlg"))
                if also: wait(pg); box.check()
            text = pg.inner_text("#dlg"); wait(pg)
            names_before = pg.locator("#families article h3").evaluate_all("l=>l.map(h=>h.firstChild.textContent.trim())")
            pg.click("#yes"); wait(pg); after = stored(pg)
            left = [f["name"] for f in after["families"]]
            gone = [x for x in names_before if x not in left]
            untouched = [x for x in gone if x.endswith("(sample)")]
            if untouched: ok(f"Removes {len(untouched)} untouched sample {'families' if len(untouched) > 1 else 'family'}: {', '.join(untouched)}." in text, f"{label}: {text!r} removed {untouched}")
            else: ok("Removes no untouched sample family." in text, f"{label}: {text!r}")
            kept = [real[f] for f in used if not also]
            ok(sorted(left) == sorted(kept), f"{label}: left {left}")
            if kept: ok(f"Stays and counts in your totals: {', '.join(kept)}." in text, f"{label}: {text!r} kept {kept}")
            else: ok("Stays and counts" not in text, f"{label}: {text!r}")
            if also:
                for f in used: ok(f"Also removes {real[f]} (" in text, f"{label}: names what goes {text!r}")
                ok(after["students"] == [] and after["bills"] == [] and after["pays"] == [] and after["marks"] == [], f"{label}: bills and payments go too")
            if after["off"]: ok("The day off “Studio closed (sample)” stays, for " in text, f"{label}: day off kept {text!r}")
            else: ok("The day off “Studio closed (sample)” is removed." in text, f"{label}: day off removed {text!r}")
            ok(bool(after["off"]) == bool(kept), f"{label}: day off {after['off']}")
            if also:
                wait(pg); pg.locator("#undo").scroll_into_view_if_needed(); click(pg, "#undo")
                u = stored(pg); ok(len(u["families"]) == 2 and len(u["bills"]) >= 1 and u["off"], label + ": undo brings everything back")
            ok(not pg.errs, str(pg.errs)); ctx.close()
    # own student added to a used sample family is named before it is removed
    ctx = context(b); pg = page(ctx, "2026-12-10T12:00:00"); use(pg, "sf2", "payment")
    tab(pg, "students"); click(pg, "#addStudent"); wait(pg); pg.fill("#sName", "Mine"); pg.select_option("#sFam", "sf2"); pg.fill("#sRate", "20"); click(pg, "#sf .primary"); tab(pg, "month")
    click(pg, "#clearSample"); wait(pg); pg.check("#alsoUsed"); t = pg.inner_text("#dlg")
    ok("Also removes Okafor (students Ada, Mine; 0 sent bills; 1 payment)." in t, "clear names own student: " + t); ctx.close()

def tap_height(b):
    ctx = context(b); pg = page(ctx, "2027-01-10T12:00:00", base()); pg.set_viewport_size({"width": 390, "height": 844}); send_month(pg)
    for s in pg.locator("#families summary").all():
        h = s.bounding_box()["height"]; ok(h >= 44, f"summary {s.inner_text()!r} is {h}px high")
    ok(pg.locator("#families summary").count() == 2, "both summaries present"); ctx.close()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    for fn in (item1, item2, item3, two_tabs, clear_dialog, tap_height):
        try: fn(b)
        except Exception as e: ok(False, f"{fn.__name__} crashed: {str(e)[:300]}")
    b.close()
print(f"{n_ok} fix checks passed, {len(bad)} failed")
sys.exit(1 if bad else 0)
