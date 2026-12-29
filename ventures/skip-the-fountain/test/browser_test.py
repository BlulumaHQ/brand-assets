#!/usr/bin/env python3
"""Phone-size browser tests for app.html (chromium). Exit 1 on any failure."""
import json, pathlib, sys, tempfile
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><body>" + (ROOT / "app.html").read_text()
URL, KEY = "http://app.test/", "skip-the-fountain.v1"
ok, fail, errors = 0, [], []
def check(name, cond, info=""):
    global ok
    if cond: ok += 1
    else: fail.append(name); print("FAIL", name, info)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    def context(width=390, height=844, init=None):
        c = b.new_context(viewport={"width": width, "height": height}, accept_downloads=True)
        c.route(URL + "*", lambda r: r.fulfill(body=HTML, content_type="text/html; charset=utf-8"))
        if init: c.add_init_script(init)
        return c
    def open_(c):
        pg = c.new_page()
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(URL); return pg
    def fresh(**kw):
        c = context(**kw); return c, open_(c)
    wait = lambda pg: pg.wait_for_timeout(1300)
    n = lambda pg: pg.locator("#stops article").count()
    text = lambda pg, i: pg.locator("#" + i).text_content()
    saved = lambda pg: json.loads(pg.evaluate("k=>localStorage.getItem(k)", KEY) or "null")
    fld = lambda pg, i, k: pg.locator("#stops article").nth(i).locator(f"[data-f={k}]")
    delbtn = lambda pg, i: pg.locator("#stops article").nth(i).locator("[data-act=del]")
    def double(pg, loc, gap):
        loc.evaluate("e=>e.scrollIntoView({block:'center'})"); bb = loc.bounding_box()
        x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
        pg.mouse.click(x, y); pg.wait_for_timeout(gap); pg.mouse.click(x, y)
    screen = lambda pg: pg.evaluate("['headline','sub','plan','stops','posnote'].map(i=>document.getElementById(i).innerText).join('|')+[...document.querySelectorAll('input:not([type=file]):not([name]),select')].map(i=>i.type=='checkbox'?i.checked:i.value).join('|')")
    SAMPLE = "Skip Drummer's Fountain; trim 2 min of talk. Finish 12:30 pm, right on time."

    # main flow and worked example
    c, pg = fresh()
    check("worked example headline", text(pg, "headline") == SAMPLE, text(pg, "headline"))
    check("worked example change-nothing", text(pg, "sub") == "Fixed finish 12:30 pm. If you change nothing: finish 12:42 pm, 12 min late.", text(pg, "sub"))
    check("cathedral trimmed 2", "Talk 23 min (2 less than planned)" in text(pg, "plan"), text(pg, "plan"))
    check("answer on first screen", pg.locator("#headline").bounding_box()["y"] < 500, pg.locator("#headline").bounding_box())
    check("nothing saved before a change", saved(pg) is None)
    pg.reload(); check("untouched sample survives reload", n(pg) == 7 and text(pg, "headline") == SAMPLE and pg.locator("#samplebar").is_visible())
    pg.click("[data-act=clearsample]")
    check("clear: empty, blank, notice gone", n(pg) == 0 and pg.locator("#samplebar").is_hidden() and pg.input_value("#f-start") == "" and pg.input_value("#f-finish") == "" and pg.input_value("#f-pct") == "" and pg.input_value("#pos-time") == "")
    wait(pg); pg.click("#undo"); check("clear undone", n(pg) == 7 and text(pg, "headline") == SAMPLE); c.close()

    # sample editing keeps user's things
    c, pg = fresh(); fld(pg, 4, "name").fill("My Cathedral"); fld(pg, 4, "p").fill("30"); pg.fill("#f-finish", "13:00")
    pg.click("[data-act=clearsample]"); s = saved(pg)
    check("clear keeps changed stop and setting", [x["name"] for x in s["stops"]] == ["My Cathedral"] and s["stops"][0]["p"] == "30" and s["set"]["finish"] == "13:00" and s["set"]["start"] == "" and s["pos"] is None, s)
    check("walk emptied, not guessed, and told", s["stops"][0]["w"] == "" and s["stops"][0]["d"] == "" and "was 8 min" in text(pg, "msg"), text(pg, "msg"))
    check("notice gone", pg.locator("#samplebar").is_hidden()); c.close()

    # your own tour from scratch: blank and bad input
    c, pg = fresh(); pg.click("[data-act=clearsample]"); wait(pg); pg.click("[data-act=add]")
    check("blank stop not counted", text(pg, "headline") == "Add your stops to see a plan.")
    fld(pg, 0, "name").fill("<img src=x onerror=alert(1)>")
    check("no plan while blank", text(pg, "headline") == "No plan yet." and pg.locator("#plan li").count() == 0)
    pg.fill("#f-start", "23:30"); pg.fill("#f-finish", "00:30"); pg.fill("#f-pct", "0")
    fld(pg, 0, "p").fill("30"); fld(pg, 0, "s").fill("20"); fld(pg, 0, "w").fill("5")
    check("crosses midnight", text(pg, "headline") == "Keep everything. Finish 12:05 am (next day), 25 min to spare.", text(pg, "headline"))
    check("html escaped", pg.locator("#plan img").count() == 0 and "<img src=x" in text(pg, "plan"))
    for k, v in [("p", ""), ("p", "abc"), ("p", "-1"), ("p", "1.5"), ("p", "999999999"), ("s", "31"), ("s", "<b>"), ("w", ""), ("w", "121")]:
        before = fld(pg, 0, k).input_value(); fld(pg, 0, k).fill(v)
        err = pg.locator("#stops article .e-" + k).first.text_content()
        check(f"bad {k}={v!r}", err != "" and text(pg, "headline") == "No plan yet." and pg.locator("#plan li").count() == 0, (err, text(pg, "headline")))
        check(f"bad {k}={v!r} kept on reload", saved(pg)["stops"][0][k] == v[:12]); fld(pg, 0, k).fill(before)
    for k, v, e in [("f-pct", "", "e-pct"), ("f-pct", "201", "e-pct"), ("f-finish", "23:30", "e-times"), ("f-finish", "12:00", "e-times"), ("f-finish", "", "e-times")]:
        before = pg.input_value("#" + k); pg.fill("#" + k, v)
        check(f"bad {k}={v!r}", text(pg, e) != "" and text(pg, "headline") == "No plan yet." and pg.locator("#plan li").count() == 0); pg.fill("#" + k, before)
    fld(pg, 0, "p").fill("240"); fld(pg, 0, "s").fill("200")
    check("impossible result still saved", text(pg, "headline").startswith("Even the shortest version is 145 min late.") and saved(pg)["stops"][0]["p"] == "240", text(pg, "headline"))
    pg.reload(); check("impossible survives reload", fld(pg, 0, "p").input_value() == "240")
    c.close()

    # live position and midnight clock
    c = context(); pg = c.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.clock.install(time="2026-12-31T11:05:00"); pg.goto(URL); pg.click("[data-act=now]")
    check("leaving now uses local clock", pg.input_value("#pos-time") == "11:05" and saved(pg)["pos"]["left"] == 3 and "Skip" not in text(pg, "headline"), (pg.input_value("#pos-time"), text(pg, "headline")))
    h = text(pg, "headline"); pg.clock.run_for(15 * 3600 * 1000); pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    check("old position flagged after a day, plan unchanged", "more than 14 hours" in text(pg, "posnote") and text(pg, "headline") == h)
    with pg.expect_download() as d: pg.click("[data-act=export]")
    check("export name uses local date across new year", d.value.suggested_filename == "skip-the-fountain-2027-01-01.json", d.value.suggested_filename)
    wait(pg); pg.select_option("#pos-stop", "0"); check("choose stop", saved(pg)["pos"]["left"] == 0 and saved(pg)["pos"]["time"] == "")
    pg.click("[data-act=restart]"); check("back to start", saved(pg)["pos"] is None and pg.input_value("#pos-time") == "10:00")
    c.close()

    # review regressions: typed walks survive clear, move and delete
    note = lambda pg, i, k="w": pg.locator("#stops article").nth(i).locator(".chk-" + k)
    c, pg = fresh(); fld(pg, 2, "w").fill("4"); fld(pg, 2, "name").fill("Mine"); pg.click("[data-act=clearsample]"); s = saved(pg)["stops"]
    check("clear keeps typed walk", len(s) == 1 and s[0]["w"] == "4" and fld(pg, 0, "w").input_value() == "4", s)
    check("clear marks typed walk for checking", note(pg, 0).is_visible() and "Mine" in text(pg, "walkwarn") and "Check the walk you typed" in text(pg, "msg"))
    pg.reload(); check("mark survives reload", note(pg, 0).is_visible() and fld(pg, 0, "w").input_value() == "4")
    note(pg, 0).locator("button").click(); check("walk confirmed", note(pg, 0).is_hidden() and text(pg, "walkwarn") == "" and fld(pg, 0, "w").input_value() == "4"); c.close()
    c, pg = fresh(); fld(pg, 4, "w").fill("9"); fld(pg, 4, "d").fill("12"); delbtn(pg, 3).click(); s = saved(pg)["stops"]
    check("delete keeps both typed walks", s[3]["name"] == "Cathedral" and s[3]["w"] == "9" and s[3]["d"] == "12", s[3])
    check("delete marks them", note(pg, 3).is_visible() and note(pg, 3, "d").is_visible() and "Cathedral" in text(pg, "walkwarn"))
    wait(pg); fld(pg, 3, "w").fill("10"); check("retyping clears the mark", note(pg, 3).is_hidden()); c.close()
    c, pg = fresh(); fld(pg, 4, "d").fill("12"); delbtn(pg, 3).click(); s = saved(pg)["stops"]
    check("typed direct walk becomes the walk", s[3]["w"] == "12" and s[3]["d"] == "" and note(pg, 3).is_hidden(), s[3]); c.close()
    c, pg = fresh(); fld(pg, 2, "w").fill("4"); pg.locator("#stops article").nth(2).locator("[data-act=up]").click(); s = saved(pg)["stops"]
    check("move keeps typed walk and marks it", s[1]["w"] == "4" and note(pg, 1).is_visible() and s[2]["w"] == "", s[1])
    wait(pg); pg.locator("#stops article").nth(1).locator("[data-act=down]").click()
    check("moving back removes the mark", saved(pg)["stops"][2]["w"] == "4" and note(pg, 2).is_hidden()); c.close()

    # changing the stop asks for a new time
    c, pg = fresh(); pg.select_option("#pos-stop", "5")
    check("stop change clears time and plan", pg.input_value("#pos-time") == "" and text(pg, "headline") == "No plan yet." and pg.locator("#plan li").count() == 0 and "Leaving now" in text(pg, "sub"))
    pg.reload(); check("still asking after reload", text(pg, "headline") == "No plan yet.")
    pg.fill("#pos-time", "11:30"); check("typed time gives a plan", pg.locator("#plan li").count() == 2 and saved(pg)["pos"]["left"] == 5); c.close()

    # times before the start and overnight
    def at(now, start=None, finish=None):
        c = context(); pg = c.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.clock.install(time=now); pg.goto(URL)
        if start: pg.fill("#f-start", start); pg.fill("#f-finish", finish)
        pg.select_option("#pos-stop", "0"); pg.wait_for_timeout(10); pg.clock.run_for(1500); pg.click("[data-act=now]")
        r = (text(pg, "headline"), text(pg, "sub")); c.close(); return r
    h, sub = at("2026-12-29T06:00:00")
    check("06:00 for a 10:00 tour: clear message", h == "No plan yet." and sub.startswith("6:00 am is not during this tour") and "late" not in h, (h, sub))
    h, sub = at("2026-12-29T09:00:00"); check("1 h early is early", "to spare" in h and "late" not in h, (h, sub))
    h, sub = at("2026-12-29T08:58:00"); check("over 1 h early refused", h == "No plan yet.", h)
    h, sub = at("2026-12-29T00:10:00", "21:00", "23:30"); check("late past midnight on an evening tour", "min late" in h, (h, sub))
    h, sub = at("2026-12-29T22:45:00", "23:00", "01:00"); check("overnight: 15 min early is counted as early", "finish 1:10 am (next day), 10 min late" in sub, (h, sub))
    h, sub = at("2026-12-29T18:00:00", "23:00", "01:00"); check("overnight: afternoon refused", h == "No plan yet.", (h, sub))

    # double taps
    for gap in (50, 350, 600, 1000):
        c, pg = fresh()
        double(pg, pg.locator("[data-act=add]"), gap); check(f"add {gap}", n(pg) == 8, n(pg)); wait(pg)
        double(pg, pg.locator("#undo"), gap); check(f"undo {gap}", n(pg) == 7, n(pg)); wait(pg)
        double(pg, delbtn(pg, 1), gap); check(f"delete {gap}", n(pg) == 6, n(pg)); wait(pg)
        ids = [s["id"] for s in saved(pg)["stops"]]
        double(pg, pg.locator("#stops article").first.locator("[data-act=down]"), gap)
        check(f"move {gap}", [s["id"] for s in saved(pg)["stops"]][:2] == [ids[1], ids[0]]); wait(pg)
        box = pg.locator("#stops .must").nth(2); was = box.is_checked(); double(pg, box, gap); check(f"checkbox {gap}", box.is_checked() != was); wait(pg)
        left = sum(1 for s in saved(pg)["stops"] if not s["sample"])
        double(pg, pg.locator("[data-act=clearsample]"), gap); check(f"clear {gap}", n(pg) == left, (n(pg), left)); c.close()
    c, pg = fresh(); pg.click("[data-act=add]"); pg.click("#undo"); check("different buttons not swallowed", n(pg) == 7); c.close()

    # 25 actions, 25 undos; delete rules
    c, pg = fresh(); pg.click("[data-act=add]"); wait(pg); states = [saved(pg)]
    for i in range(25):
        if i % 5 == 4: delbtn(pg, 1).click()
        elif i % 5 == 2: pg.locator("#stops .must").first.click()
        elif i % 5 == 1: pg.locator("#stops article").first.locator("[data-act=down]").click()
        else: pg.click("[data-act=add]") if n(pg) < 15 else delbtn(pg, 14).click()
        wait(pg); states.append(saved(pg))
    good = True
    for i in range(24, -1, -1):
        pg.click("#undo"); wait(pg); good &= saved(pg) == states[i]
    check("25 actions then 25 undos", good); c.close()
    c, pg = fresh(); delbtn(pg, 3).click(); s = saved(pg)["stops"]
    check("delete uses typed direct walk", s[3]["name"] == "Cathedral" and s[3]["w"] == "11" and s[3]["d"] == ""); wait(pg)
    delbtn(pg, 1).click(); s = saved(pg)
    check("delete without direct empties walk", s["stops"][1]["name"] == "Fish Market" and s["stops"][1]["w"] == "" and text(pg, "headline") == "No plan yet."); wait(pg)
    delbtn(pg, 1).click(); check("deleting the stop being left resets position", saved(pg)["pos"] is None); c.close()
    c, pg = fresh()
    for i in range(8): pg.click("[data-act=add]"); wait(pg)
    pg.click("[data-act=add]"); check("15 stop limit", n(pg) == 15 and "most is 15" in text(pg, "e-add")); c.close()

    # storage full / blocked / damaged
    for name, init, want in [("full", "Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')}", "Not saved"),
                             ("blocked", "Object.defineProperty(window,'localStorage',{get(){throw new DOMException('no','SecurityError')}})", "blocked")]:
        c, pg = fresh(init=init); pg.click("[data-act=add]"); check(name + ": warns and works", want in text(pg, "storewarn") and n(pg) == 8); c.close()
    c, pg = fresh(); pg.evaluate("localStorage.setItem('%s','{broken')" % KEY); pg.reload(); pg.click("[data-act=add]")
    check("damaged kept", pg.locator("#damaged").is_visible() and pg.evaluate("localStorage.getItem('%s')" % KEY) == "{broken")
    wait(pg); pg.click("[data-act=fresh]"); check("start fresh", pg.locator("#damaged").is_hidden() and saved(pg)["v"] == 1); c.close()

    # backup
    c, pg = fresh(); tmp = pathlib.Path(tempfile.mkdtemp())
    fld(pg, 0, "name").fill("Héllo 我們"); pg.fill("#f-pct", "25"); pg.fill("#pos-time", "11:20"); wait(pg); before = screen(pg)
    with pg.expect_download() as d: pg.click("[data-act=export]")
    f = tmp / "copy.json"; f.write_bytes(pathlib.Path(d.value.path()).read_bytes()); t = f.read_text()
    for i, bad in enumerate(["{nope", "[]", "null", '{"v":1}', t.replace('"must": true', '"must": "yes"', 1), t.replace('"seq": ', '"seq": -'), t.replace('"11:20"', '"99:99"'), t.replace('"left": 3', '"left": 99'), t.replace('"wf": ""', '"wf": 1', 1)]):
        (tmp / f"b{i}.json").write_text(bad); pg.set_input_files("#import", str(tmp / f"b{i}.json")); pg.wait_for_timeout(200)
        check(f"bad import {i}", "Nothing was changed" in text(pg, "e-import") and pg.locator("#confirm").is_hidden() and screen(pg) == before)
    wait(pg); pg.click("[data-act=add]"); wait(pg); changed = screen(pg)
    pg.set_input_files("#import", str(f)); pg.wait_for_selector("#confirm", state="visible"); double(pg, pg.locator("[data-act=yes]"), 600)
    check("import restores screen", screen(pg) == before, (screen(pg), before)); wait(pg); pg.click("#undo"); check("import undo", screen(pg) == changed)
    c2, p2 = fresh(); p2.set_input_files("#import", str(f)); p2.wait_for_selector("#confirm", state="visible"); p2.click("[data-act=yes]")
    check("import into a clean browser", screen(p2) == before, (screen(p2), before)); c2.close(); c.close()

    # two tabs
    c, a = fresh(); a.click("[data-act=add]"); t2 = open_(c)
    fld(a, 0, "name").fill("from A"); t2.wait_for_timeout(200)
    check("B sees A", fld(t2, 0, "name").input_value() == "from A")
    t2.fill("#f-pct", "30"); a.wait_for_timeout(200); fld(a, 1, "p").fill("22"); s = saved(a)
    check("one field does not overwrite others", s["set"]["pct"] == "30" and s["stops"][0]["name"] == "from A" and s["stops"][1]["p"] == "22" and len(s["stops"]) == 8)
    wait(t2); delbtn(t2, 0).click(); a.wait_for_timeout(200)
    check("delete elsewhere shows here", n(a) == 7 and fld(a, 0, "name").input_value() == "Old Customs House"); c.close()

    # feedback form, layout
    c, pg = fresh()
    pg.evaluate("window.subs=[];document.querySelector('form').addEventListener('submit',e=>{subs.push(e.defaultPrevented);e.preventDefault()})")
    pg.click("form button"); check("form needs email", pg.evaluate("subs.length") == 0)
    pg.fill("#s-email", "a@b.co"); pg.check("[name=consent]"); pg.click("form button"); check("form submits right away", pg.evaluate("subs") == [False]); c.close()
    for w, h in ((390, 844), (375, 667), (320, 640), (1440, 900)):
        c, pg = fresh(width=w, height=h); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        for i in (3, 4): fld(pg, i, "name").fill("W" * 60)
        pg.fill("#f-name", "W" * 60)
        check(f"no sideways scroll {w}", pg.evaluate("document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll('.box,#plan li')].every(e=>e.scrollWidth<=e.clientWidth+1)"))
        small = pg.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]),textarea,select,summary,label.check')].filter(e=>e.offsetParent&&!e.closest('.hp')&&e.getBoundingClientRect().height<43.5).map(e=>e.outerHTML.slice(0,60))")
        check(f"targets 44px {w}", not small, small)
        check(f"one h1, labels, 16px {w}", pg.locator("h1").count() == 1 and pg.evaluate("[...document.querySelectorAll('input,textarea,select')].every(e=>e.labels.length&&parseFloat(getComputedStyle(e).fontSize)>=16)")); c.close()
    b.close()
check("no console errors", not errors, errors[:5])
print(f"{ok} passed, {len(fail)} failed"); sys.exit(1 if fail else 0)
