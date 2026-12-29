"""Regression tests: nothing removed by a change may be hidden in the report; an older tab may never overwrite a newer one.
Run: python3 test/report_tabs_test.py"""
import datetime as dt, json, os, pathlib, sys, tempfile
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
URL = (here.parent / "app.html").as_uri()
KEY = "offstage-left.v1"
passed, failed = 0, []

def check(name, cond, info=""):
    global passed
    if cond: passed += 1
    else:
        failed.append(name); print("FAIL", name, str(info)[:300])

def E(i, s, a, b):
    P = lambda t: {"t": "A", "a": t[2:]} if t.startswith("A:") else {"t": t, "a": ""}
    return {"id": i, "scene": s, "unit": 1, "s": P(a), "e": P(b)}
def P(i, name, uses, **kw):
    d = {"id": i, "name": name, "qty": 1, "note": "", "status": "ready", "from": "", "due": "", "returned": False, "wing": "", "per": 0, "stock": 0, "uses": uses}; d.update(kw); return d
def S(props, n=3, **kw):
    d = {"id": "sh", "title": "Review Show", "opening": "2027-01-20", "perfs": 4, "rehLeft": 0, "useReh": False, "sample": False, "perf": 1,
         "scenes": [{"id": f"s{i}", "label": f"Scene {i + 1}", "inter": False} for i in range(n)], "props": props, "assign": {}, "done": {}, "ticks": {}, "tickDay": {}}
    d.update(kw); return d
def state(*shows): return {"app": "offstage-left", "v": 1, "cur": shows[0]["id"], "shows": list(shows)}

NAMES = [f"Person{i:02d}" for i in range(18)]
def eighteen(**kw):
    sh = S([P(f"p{i}", f"Gadget {i:02d}", [E(f"a{i}", "s0", "L", "L"), E(f"b{i}", "s1", "R", "R")]) for i in range(18)], **kw)
    sh["assign"] = {f"p{i}|1|L>R|b{i}": NAMES[i] for i in range(18)}
    return sh
def two_props():
    sh = S([P("p1", "Letter", [E("a", "s0", "L", "L"), E("b", "s1", "R", "R")]), P("p2", "Cane", [E("c", "s1", "L", "L"), E("d", "s2", "R", "R")], **{"from": "Ann", "status": "borrowed"})])
    sh["assign"] = {"p1|1|L>R|b": "Sam"}
    return sh

# Blocks every signal an open tab gets about other tabs, like a frozen background tab.
DEAF = "for(const t of ['storage','focus','visibilitychange','pageshow'])window.addEventListener(t,e=>{if(t!=='focus'||e.target===window)e.stopImmediatePropagation()},true);"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None, args=["--no-sandbox"])
    errors = []
    def context(st, w=390, h=844):
        ctx = b.new_context(viewport={"width": w, "height": h}, accept_downloads=True)
        ctx.set_default_timeout(4000)
        # seeded by a throwaway page: writing storage from an init script leaves Chrome tabs unconnected about half the time
        x = ctx.new_page(); x.goto(URL); x.evaluate("([k,v])=>localStorage.setItem(k,v)", [KEY, json.dumps(st)]); x.close()
        return ctx
    def open_(ctx, deaf=False):
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.clock.install(time=dt.datetime(2026, 12, 29, 12, 0))
        if deaf: pg.add_init_script(DEAF)
        pg.goto(URL); return pg
    def one(st, **kw): return open_(context(st, **kw))
    def stored(pg): return json.loads(pg.evaluate("k=>localStorage.getItem(k)", KEY))["shows"][0]
    def wait(pg):
        pg.clock.run_for(800)
        # Chrome hands a write to the other tab a moment later; no person can switch tabs faster than that
        for _ in range(200):
            if len({x.evaluate("k=>localStorage.getItem(k)", KEY) for x in pg.context.pages}) == 1: return
            pg.wait_for_timeout(10)
        check("the two tabs share storage", False)
    def tab(pg, t): pg.click(f"nav [data-tab={t}]"); wait(pg)
    def report(pg): return pg.locator("#report").inner_text() if pg.is_visible("#report") else ""
    def lost(pg): return pg.locator("#report .lost li").all_text_contents()
    def onscreen(pg, sel):
        return pg.evaluate("""s=>{const e=document.querySelector(s);if(!e)return false;const r=e.getBoundingClientRect();if(!r.height||r.top<0||r.bottom>innerHeight)return false;
          const h=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !!h&&(h===e||e.contains(h))}""", sel)
    def case(fn):
        try: fn()
        except Exception as ex: check(fn.__name__ + " ran", False, str(ex).split("\n")[0])
        return fn

    # ---------- 1. change report ----------
    @case
    def r_eighteen():
        for w, h in ((390, 844), (390, 667), (1440, 900)):
            pg = one(state(eighteen()), w=w, h=h); tab(pg, "scenes")
            pg.click("[data-act=down][data-id=s0]"); wait(pg)
            rows = lost(pg); tag = f"{w}x{h}"
            check(f"18 names all in the removed list {tag}", len(rows) == 18 and all(sum(n in r for r in rows) == 1 for n in NAMES), (len(rows), report(pg)[:200]))
            check(f"each row gives prop, move and person {tag}", all(any(f"Person{i:02d}" in r and f"Gadget {i:02d}" in r and "Stage left table → Stage right table" in r and "Scene 2" in r for r in rows) for i in range(18)), rows[:2])
            check(f"removed list comes first {tag}", pg.evaluate("()=>{const l=document.querySelector('#report .lost'),o=document.querySelector('#report details');return !!l&&!!o&&!!(l.compareDocumentPosition(o)&4)}"))
            check(f"OK visible without scrolling {tag}", onscreen(pg, "#report [data-act=closereport]"))
            check(f"Undo visible without scrolling {tag}", onscreen(pg, "#undo button"))
            seen = 0
            for i, li in enumerate(pg.locator("#report .lost li").all()):
                li.evaluate("e=>e.scrollIntoView({block:'nearest'})")
                seen += li.evaluate("e=>{const r=e.getBoundingClientRect(),h=document.elementFromPoint(r.left+20,r.top+r.height/2);return r.top>=0&&r.bottom<=innerHeight&&!!h&&(h===e||e.contains(h))}")
            check(f"every removed name can be scrolled to {tag}", seen == 18, seen)
            summ = pg.locator("#report summary").inner_text(); n = pg.locator("#report details li").count()
            pg.click("#report summary")
            check(f"other changes state their total and all open {tag}", n > 15 and str(n) in summ and pg.locator("#report details li").nth(n - 1).is_visible(), (summ, n))
            check(f"no sideways scroll {tag}", pg.evaluate("document.documentElement.scrollWidth") <= w)
            # an unrelated action must not throw the list away
            tab(pg, "preset"); pg.locator("#v-preset input[data-tick]").first.check(); wait(pg)
            check(f"list stays after ticking a box {tag}", len(lost(pg)) == 18, len(lost(pg)))
            pg.click("#report [data-act=closereport]"); check(f"OK closes it {tag}", not pg.is_visible("#report"))
            pg.context.close()

    @case
    def r_two_actions_and_undo():
        sh = two_props(); sh["assign"]["p2|1|L>R|d"] = "Kit"
        pg = one(state(sh)); tab(pg, "props")
        pg.click("#prop-p1 [data-act=deluse][data-use=b]"); wait(pg)
        check("removing an entry reports the name", any("Sam" in r and "Letter" in r for r in lost(pg)), report(pg))
        pg.click("#prop-p2 [data-act=deluse][data-use=d]"); wait(pg)
        check("second loss is added to the first", len(lost(pg)) == 2 and any("Sam" in r for r in lost(pg)) and any("Kit" in r for r in lost(pg)), report(pg))
        pg.click("#undo button"); wait(pg)
        check("undo takes back only its own loss", len(lost(pg)) == 1 and "Sam" in lost(pg)[0], report(pg))
        pg.context.close()

    @case
    def r_many_without_scene_change():
        sh = S([P("p1", "Tray", [E(f"u{i}", f"s{i}", "L" if i % 2 == 0 else "R", "L" if i % 2 == 0 else "R") for i in range(19)])], n=19)
        sh["assign"] = {f"p1|1|{'L>R' if i % 2 else 'R>L'}|u{i}": f"Hand{i:02d}" for i in range(1, 19)}
        pg = one(state(sh)); tab(pg, "props"); pg.click("#prop-p1 [data-act=delprop]"); wait(pg); pg.click("#c-yes"); wait(pg)
        check("delete prop: all 18 names listed", len(lost(pg)) == 18 and all(any(f"Hand{i:02d}" in r for r in lost(pg)) for i in range(1, 19)), (len(lost(pg)), report(pg)[:200]))
        pg.context.close()

    def ticked_state():
        sh = two_props(); sh["ticks"] = {"1": {"m|p1|1|L>R|b": True, "p|p1|1|L": True, "r|p1|1|R>L": True}, "3": {"m|p1|1|L>R|b": True}}
        sh["tickDay"] = {"1": "2026-12-29"}; return sh

    @case
    def r_ticks():
        pg = one(state(ticked_state())); tab(pg, "scenes"); pg.click("[data-act=down][data-id=s0]"); wait(pg)
        t = " | ".join(lost(pg))
        check("scene move reports removed ticks on every sheet and performance", "running sheet" in t and "preset" in t and "reset" in t and "1, 3" in t, t)
        check("name still listed before ticks", bool(lost(pg)) and "Sam" in lost(pg)[0], lost(pg))
        pg.context.close()
        pg = one(state(ticked_state())); wait(pg); pg.click("[data-act=editshow]"); pg.fill("#s-perfs", "2"); wait(pg); pg.click("#d-show button[type=submit]"); wait(pg)
        check("fewer performances reports the dropped ticks", "performance 3" in " ".join(lost(pg)).lower(), report(pg))
        pg.context.close()
        pg = one(state(ticked_state())); tab(pg, "preset"); pg.locator("#v-preset input[data-tick='p|p1|1|L']").uncheck(); wait(pg)
        pg.click("#v-preset [data-act=clearticks]") if pg.locator("[data-act=clearticks]").is_visible() else None
        check("unticking on purpose is not reported", lost(pg) == [], report(pg))
        pg.context.close()

    @case
    def r_returned_mark():
        sh = two_props(); sh["props"][1]["returned"] = True
        pg = one(state(sh)); tab(pg, "props"); pg.click("[data-act=editprop][data-id=p2]"); pg.fill("#p-from", "Bea"); wait(pg); pg.click("#d-prop button[type=submit]"); wait(pg)
        check("cleared returned mark is reported", any("returned" in r.lower() and "Cane" in r for r in lost(pg)), report(pg))
        pg.context.close()

    @case
    def r_import():
        pg = one(state(ticked_state())); wait(pg)
        other = two_props(); other["assign"] = {}
        f = pathlib.Path(tempfile.mkdtemp()) / "b.json"; f.write_text(json.dumps(state(other)))
        pg.set_input_files("#file", str(f)); pg.wait_for_selector("#d-confirm[open]"); wait(pg); pg.click("#c-yes"); wait(pg)
        t = " | ".join(lost(pg))
        check("import reports the names and ticks the file does not have", "Sam" in t and "Letter" in t and "running sheet" in t, report(pg))
        check("import is stored unchanged", stored(pg) == other)
        pg.click("#undo button"); wait(pg); check("undo import clears the list", lost(pg) == [] and stored(pg)["assign"] != {}, report(pg))
        pg.context.close()

    # ---------- 2. two tabs ----------
    def pair(st, deaf):
        ctx = context(st); a = open_(ctx, deaf); c = open_(ctx); return ctx, a, c
    def rename(pg, sid, v): pg.fill(f"[data-label={sid}]", v); pg.locator(f"[data-label={sid}]").press("Enter"); wait(pg)
    def who(pg, k, v): x = pg.locator(f"[data-who='{k}']"); x.fill(v); x.press("Enter"); wait(pg)
    def told(pg): return pg.locator("#tabnote").inner_text() if pg.is_visible("#tabnote") else ""
    def labels(pg): return [s["label"] for s in stored(pg)["scenes"]]

    for deaf in (False, True):
        tag = "no events" if deaf else "events"

        @case
        def t_untouched_field_blur():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "scenes"); tab(c, "scenes")
            a.focus("[data-label=s0]"); rename(c, "s0", "Prologue"); a.focus("[data-label=s2]"); wait(a)
            check(f"untouched box never writes ({tag})", labels(c)[0] == "Prologue", labels(c))
            tab(a, "run"); tab(c, "run"); a.focus("[data-who='p1|1|L>R|b']"); who(c, "p1|1|L>R|b", "Kit"); a.locator("[data-who='p1|1|L>R|b']").blur(); wait(a)
            check(f"untouched who box never writes ({tag})", stored(c)["assign"]["p1|1|L>R|b"] == "Kit" and labels(c)[0] == "Prologue", stored(c)["assign"])
            ctx.close()

        @case
        def t_typing_other_field():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "run"); tab(c, "scenes")
            box = a.locator("[data-who='p2|1|L>R|d']"); box.click(); box.press_sequentially("Jo")
            rename(c, "s0", "Prologue"); box = a.locator("[data-who='p2|1|L>R|d']"); box.blur(); wait(a)
            st = stored(c)
            check(f"typing kept and other tab kept ({tag})", st["assign"].get("p2|1|L>R|d") == "Jo" and st["scenes"][0]["label"] == "Prologue", (st["assign"], st["scenes"][0]))
            ctx.close()

        @case
        def t_typing_same_field():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "scenes"); tab(c, "scenes")
            a.fill("[data-label=s0]", "Mine"); rename(c, "s0", "Theirs"); a.locator("[data-label=s0]").blur(); wait(a)
            check(f"same field: newer value kept ({tag})", labels(c)[0] == "Theirs", labels(c))
            check(f"same field: typed text shown to the user ({tag})", "Mine" in told(a) and "Theirs" in told(a) and a.input_value("[data-label=s0]") == "Theirs", told(a))
            ctx.close()

        @case
        def t_typing_on_removed_move():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "run"); tab(c, "props")
            box = a.locator("[data-who='p2|1|L>R|d']"); box.click(); box.press_sequentially("Zed")
            c.click("#prop-p2 [data-act=deluse][data-use=d]"); wait(c); a.bring_to_front(); a.evaluate("document.activeElement&&document.activeElement.blur()"); wait(a)
            check(f"move gone: typed name shown, entry stays removed ({tag})", "Zed" in told(a) and len(stored(c)["props"][1]["uses"]) == 1, told(a))
            ctx.close()

        @case
        def t_stale_buttons():
            acts = [("scenes", "[data-act=down][data-id=s1]"), ("scenes", "[data-act=addscene]"), ("scenes", "[data-inter=s0]"), ("preset", "#v-preset input[data-tick='p|p1|1|L']"),
                    ("preset", "#v-preset [data-act=finish]"), ("buy", "#usereh"), ("buy", "[data-act=returned]"), ("props", "#prop-p1 [data-act=deluse][data-use=a]")]
            for t, sel in acts:
                ctx, a, c = pair(state(two_props()), deaf); tab(a, t); tab(c, "scenes"); rename(c, "s0", "Prologue")
                a.click(sel); wait(a)
                check(f"stale {sel} keeps the other tab's change ({tag})", labels(c)[0] == "Prologue", labels(c))
                if deaf: check(f"stale {sel} says nothing was done ({tag})", "Nothing was done" in told(a) and a.input_value("[data-label=s0]") == "Prologue", told(a))
                ctx.close()

        @case
        def t_confirm_open():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "props"); tab(c, "scenes")
            a.click("#prop-p1 [data-act=delprop]"); wait(a); rename(c, "s0", "Prologue")
            if a.is_visible("#d-confirm"): a.click("#c-yes"); wait(a)
            check(f"delete confirmed on an old screen does nothing ({tag})", len(stored(c)["props"]) == 2 and labels(c)[0] == "Prologue" and "Nothing was done" in told(a), told(a))
            ctx.close()

        @case
        def t_undo():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "props"); tab(c, "scenes")
            a.click("#prop-p1 [data-act=deluse][data-use=a]"); wait(a); rename(c, "s0", "Prologue")
            if a.is_visible("#undo"): a.click("#undo button"); wait(a)
            st = stored(c)
            check(f"undo never reverts the other tab ({tag})", st["scenes"][0]["label"] == "Prologue" and len(st["props"][0]["uses"]) == 1 and not a.is_visible("#undo"), st["scenes"][0])
            ctx.close()

        @case
        def t_import_stale():
            ctx, a, c = pair(state(two_props()), deaf); wait(a); tab(c, "scenes")
            f = pathlib.Path(tempfile.mkdtemp()) / "b.json"; f.write_text(json.dumps(state(S([]))))
            a.set_input_files("#file", str(f)); a.wait_for_selector("#d-confirm[open]"); wait(a); rename(c, "s0", "Prologue")
            if a.is_visible("#d-confirm"): a.click("#c-yes"); wait(a)
            check(f"restore confirmed on an old screen does nothing ({tag})", len(stored(c)["props"]) == 2 and labels(c)[0] == "Prologue", labels(c))
            ctx.close()

        @case
        def t_dialog_prop():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "props"); tab(c, "props")
            a.click("[data-act=editprop][data-id=p1]"); wait(a); a.fill("#p-name", "Sealed letter")
            c.click("[data-act=editprop][data-id=p1]"); c.fill("#p-note", "torn"); wait(c); c.click("#d-prop button[type=submit]"); wait(c)
            a.click("#d-prop button[type=submit]"); wait(a)
            if a.is_visible("#d-prop"):
                check(f"form shows the other tab's note before saving ({tag})", a.input_value("#p-note") == "torn" and a.input_value("#p-name") == "Sealed letter")
                a.click("#d-prop button[type=submit]"); wait(a)
            pr = stored(c)["props"][0]
            check(f"edit form never writes untouched old fields ({tag})", pr["note"] == "torn" and pr["name"] == "Sealed letter", pr)
            ctx.close()

        @case
        def t_dialog_same_field():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "props"); tab(c, "props")
            a.click("[data-act=editprop][data-id=p1]"); wait(a); a.fill("#p-name", "Mine")
            c.click("[data-act=editprop][data-id=p1]"); c.fill("#p-name", "Theirs"); wait(c); c.click("#d-prop button[type=submit]"); wait(c)
            a.click("#d-prop button[type=submit]"); wait(a)
            check(f"same form field: first save is held and explained ({tag})", a.is_visible("#d-prop") and stored(c)["props"][0]["name"] == "Theirs" and "Theirs" in a.locator('#d-prop [data-e="all"]').inner_text() and a.input_value("#p-name") == "Mine")
            a.click("#d-prop button[type=submit]"); wait(a)
            check(f"same form field: second save is the user's choice ({tag})", stored(c)["props"][0]["name"] == "Mine")
            ctx.close()

        @case
        def t_dialog_hold_survives():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "props"); tab(c, "props")
            a.click("[data-act=editprop][data-id=p1]"); wait(a); a.fill("#p-name", "Mine")
            c.click("[data-act=editprop][data-id=p1]"); c.fill("#p-name", "Theirs"); wait(c); c.click("#d-prop button[type=submit]"); wait(c)
            tab(c, "scenes"); rename(c, "s0", "Prologue")
            a.click("#d-prop button[type=submit]"); wait(a)
            check(f"a later unrelated write does not release a held save ({tag})", a.is_visible("#d-prop") and stored(c)["props"][0]["name"] == "Theirs", stored(c)["props"][0]["name"])
            ctx.close()

        @case
        def t_search_box_is_not_a_write():
            ctx, a, c = pair(state(two_props()), deaf); tab(a, "props"); tab(c, "scenes")
            a.fill("#filter", "can"); rename(c, "s0", "Prologue"); a.locator("#filter").blur(); wait(a)
            check(f"leaving the search box raises no warning ({tag})", told(a) == "", told(a))
            ctx.close()

        @case
        def t_export():
            ctx, a, c = pair(state(two_props()), deaf); wait(a); tab(c, "scenes"); rename(c, "s0", "Prologue")
            with a.expect_download() as d: a.click("[data-act=export]")
            check(f"backup from the older tab has the latest data ({tag})", json.load(open(d.value.path()))["shows"][0]["scenes"][0]["label"] == "Prologue")
            ctx.close()

    @case
    def t_revision():
        pg = one(state(two_props())); tab(pg, "scenes"); rename(pg, "s0", "One")
        r1 = pg.evaluate("k=>JSON.parse(localStorage.getItem(k)).rev", KEY); rename(pg, "s0", "Two")
        r2 = pg.evaluate("k=>JSON.parse(localStorage.getItem(k)).rev", KEY)
        check("every save raises the revision", isinstance(r1, int) and isinstance(r2, int) and r2 > r1, (r1, r2)); pg.context.close()

    check("no script errors", not errors, errors[:3])
    b.close()
print(f"report and two-tab checks: {passed + len(failed)}, failures: {len(failed)}")
sys.exit(1 if failed else 0)
