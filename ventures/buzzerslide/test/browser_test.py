#!/usr/bin/env python3
"""Phone-size (390x844) browser tests for app.html. Exit 1 on any failure."""
import json, pathlib, sys, tempfile
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><body>" + (ROOT / "app.html").read_text()
URL, KEY = "http://app.test/", "buzzerslide.v1"
ok, fail, errors = 0, [], []
def check(name, cond, info=""):
    global ok
    if cond: ok += 1
    else: fail.append(name); print("FAIL", name, info)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    def context(width=390, height=844, init=None, clock=None):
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
    wait = lambda pg: pg.wait_for_timeout(1250)
    n = lambda pg: pg.locator("#slides article").count()
    text = lambda pg, i: pg.locator("#" + i).text_content()
    saved = lambda pg: json.loads(pg.evaluate("k=>localStorage.getItem(k)", KEY) or "null")
    def point(loc):
        loc.evaluate("e=>e.scrollIntoView({block:'center'})"); bb = loc.bounding_box()
        return bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    def double(pg, loc, gap):
        x, y = point(loc); pg.mouse.click(x, y); pg.wait_for_timeout(gap); pg.mouse.click(x, y)
    def opencards(pg): pg.evaluate("document.querySelectorAll('#slides details').forEach(d=>d.open=true)")
    delbtn = lambda pg, i=0: pg.locator("#slides article").nth(i).locator("[data-act=del]")
    def paste(pg, s): pg.fill("#paste", s); pg.click("[data-act=use]")
    def setv(pg, k, v): pg.fill("#f-" + k, v)

    # 1 main flow
    c, pg = fresh()
    check("sample answer on first screen", "Time's called on Slide" in text(pg, "headline") and pg.locator("#headline").bounding_box()["y"] < 400)
    check("nothing saved before a change", saved(pg) is None)
    pg.click("[data-act=clearsample]"); wait(pg)
    check("clear: no slides, bar gone, settings blank", n(pg) == 0 and pg.locator("#samplebar").is_hidden() and pg.input_value("#f-wpm") == "" and pg.input_value("#f-min") == "")
    paste(pg, "Slide 1: one two three four five six seven eight nine ten\nSlide 2: one two three four five six seven eight nine ten\n---\none two three four five six seven eight nine ten")
    check("pace not set", text(pg, "headline") == "Pace not set.", text(pg, "headline"))
    setv(pg, "wpm", "150")
    check("limit not set", text(pg, "headline") == "Time limit not set.")
    setv(pg, "sec", "10")
    check("worked example: place", "Slide 3, word 1 of 10" in text(pg, "headline"), text(pg, "headline"))
    check("worked example: cuts", pg.locator("#cutlist li").all_text_contents() == ["Slide 1: cut 3 of 10 words", "Slide 2: cut 3 of 10 words", "Slide 3: cut 4 of 10 words"])
    setv(pg, "pause", "")
    check("blank pause is not zero", text(pg, "headline") == "No answer yet." and "Not filled in" in text(pg, "e-pause") and "starts" not in pg.locator(".times").first.text_content())
    setv(pg, "pause", "1")
    pg.locator("#slides .must").nth(2).check(); 
    check("must say protected", all("Slide 3" not in t for t in pg.locator("#cutlist li").all_text_contents()))
    # 90 minutes
    setv(pg, "sec", ""); setv(pg, "min", "90")
    check("90 asks", pg.locator("#ask").is_visible() and "minutes or seconds" in text(pg, "headline") and "90 min" in text(pg, "limitread"))
    wait(pg); pg.click("#assec")
    check("90 as seconds", pg.input_value("#f-min") == "1" and pg.input_value("#f-sec") == "30" and "= 1 min 30 s" in text(pg, "limitread"))
    wait(pg); setv(pg, "sec", ""); setv(pg, "min", "90"); pg.click("#asmin")
    check("90 as minutes", pg.locator("#ask").is_hidden() and "90 min" in text(pg, "limitread") and "to spare" in text(pg, "headline"))
    # garbage
    for k, v in [("min", "-1"), ("min", "abc"), ("min", "1.5"), ("min", "999999999999"), ("sec", "-3"), ("wpm", "0"), ("wpm", "fast"), ("wpm", "100000"), ("pause", "-1"), ("pause", "x"), ("buffer", "9999")]:
        before = pg.input_value("#f-" + k); setv(pg, k, v)
        check(f"bad {k}={v}", text(pg, "e-" + k) != "" and text(pg, "headline") == "No answer yet." and text(pg, "cuthead") == "" and pg.locator("#cutlist li").count() == 0, (text(pg, "e-" + k), text(pg, "headline")))
        setv(pg, k, before)
    opencards(pg)
    demo = pg.locator("#slides .demo").first; demo.fill("-5")
    check("bad demo", "Type seconds" in pg.locator("#slides .ed").first.text_content() and text(pg, "headline") == "No answer yet.")
    demo.fill("")
    # titles with emoji survive reload, both length limits use code points
    t = pg.locator("#slides .title").first
    t.fill("🚀" * 80); pg.reload()
    check("80 emoji title reloads", pg.locator("#damaged").is_hidden() and saved(pg)["slides"][0]["title"] == "🚀" * 80 and n(pg) == 3)
    opencards(pg); pg.locator("#slides .title").first.fill("👨‍👩‍👧" * 30)
    check("over-long title trimmed with message", len(saved(pg)["slides"][0]["title"]) == 80 and "Too long" in pg.locator("#slides .et").first.text_content())
    pg.reload(); check("trimmed title reloads", pg.locator("#damaged").is_hidden() and n(pg) == 3)
    opencards(pg); tx = pg.locator("#slides .text").first; tx.click(); tx.press("Control+a"); tx.press_sequentially("alpha beta gamma")
    check("typing keeps focus and value", tx.input_value() == "alpha beta gamma" and pg.evaluate("document.activeElement.classList.contains('text')") and "3 words" in pg.locator(".times").first.text_content())
    wait(pg); pg.click("#undo")
    check("one undo reverts a typing session", "one two three" in saved(pg)["slides"][0]["text"])
    c.close()

    # 2 slow double taps
    for gap in (350, 600, 900):
        c, pg = fresh()
        double(pg, pg.locator("[data-act=add]"), gap); check(f"add {gap}", n(pg) == 6, n(pg)); wait(pg)
        opencards(pg); double(pg, delbtn(pg, 1), gap); check(f"delete {gap}", n(pg) == 5, n(pg)); wait(pg)
        double(pg, pg.locator("#undo"), gap); check(f"undo {gap}", n(pg) == 6, n(pg)); wait(pg)
        opencards(pg); ids = [s["id"] for s in saved(pg)["slides"]]
        double(pg, pg.locator("#slides article").first.locator("[data-act=down]"), gap)
        check(f"move {gap}", [s["id"] for s in saved(pg)["slides"]][:2] == [ids[1], ids[0]]); wait(pg)
        box = pg.locator("#slides .must").first; was = box.is_checked(); double(pg, box, gap); check(f"checkbox {gap}", box.is_checked() != was); wait(pg)
        lab = pg.locator("#slides article").nth(1).locator("label.check span, label.check").first; box = pg.locator("#slides .must").nth(1); was = box.is_checked()
        bb = lab.bounding_box(); lab.evaluate("e=>e.scrollIntoView({block:'center'})"); bb = lab.bounding_box()
        pg.mouse.click(bb["x"] + 150, bb["y"] + 20); pg.wait_for_timeout(gap); pg.mouse.click(bb["x"] + 150, bb["y"] + 20); check(f"checkbox label {gap}", box.is_checked() != was); wait(pg)
        double(pg, pg.locator("[data-act=clearsample]"), gap); left = n(pg); check(f"clear sample {gap}", left == sum(1 for s in saved(pg)["slides"] if not s["sample"]) and left >= 1, left); wait(pg)
        pg.fill("#paste", "a b\n\nc d"); double(pg, pg.locator("[data-act=use]"), gap)
        check(f"use: second tap does not confirm {gap}", pg.locator("#confirm").is_visible() and n(pg) == left); wait(pg)
        double(pg, pg.locator("[data-act=yes]"), gap); check(f"confirm yes {gap}", n(pg) == 2 and pg.locator("#confirm").is_hidden(), n(pg)); wait(pg)
        pg.click("#undo"); check(f"one undo after confirm {gap}", n(pg) == left); wait(pg)
        pg.fill("#paste", "z"); pg.click("[data-act=use]"); wait(pg); double(pg, pg.locator("[data-act=no]"), gap); check(f"cancel {gap}", n(pg) == left); wait(pg)
        pg.fill("#f-sec", ""); pg.fill("#f-min", "45"); double(pg, pg.locator("#assec"), gap); check(f"as seconds {gap}", pg.input_value("#f-sec") == "45" and pg.input_value("#f-min") == "0"); wait(pg)
        pg.click("summary:has-text('Measure')"); double(pg, pg.locator("#timerbtn"), gap); check(f"timer start {gap}", text(pg, "timerbtn") == "Stop")
        pg.wait_for_timeout(5200); double(pg, pg.locator("#timerbtn"), gap); check(f"timer stop {gap}", text(pg, "timerbtn") == "Start"); c.close()

    # different buttons one after another are not swallowed
    c, pg = fresh()
    pg.click("[data-act=add]"); pg.click("#undo"); check("add then undo quickly", n(pg) == 5)
    opencards(pg); delbtn(pg, 0).click(); pg.click("[data-act=add]"); check("delete then add quickly", n(pg) == 5 and saved(pg)["slides"][-1]["text"] == "")
    # keyboard
    wait(pg); pg.focus("[data-act=add]"); pg.keyboard.press("Enter"); pg.wait_for_timeout(400); pg.keyboard.press("Enter"); check("Enter twice adds once", n(pg) == 6, n(pg))
    c.close()

    # measured pace with a mocked clock
    c, pg = fresh(); pg.clock.install(); pg.reload()
    pg.click("summary:has-text('Measure')"); pg.click("#timerbtn"); pg.clock.run_for(2000); pg.click("#timerbtn")
    check("too short refused", "under 5 seconds" in text(pg, "timerout") and pg.locator("#usewpm").is_hidden())
    pg.clock.run_for(2000); pg.click("#timerbtn"); pg.clock.run_for(24000); pg.click("#timerbtn")
    words = int(text(pg, "timerout").split()[2]); want = int(words * 60 / 24 + 0.5)
    pg.clock.run_for(2000); pg.click("#usewpm"); check("measured pace used", pg.input_value("#f-wpm") == str(want), (words, pg.input_value("#f-wpm")))
    c.close()

    # 3 twenty actions, twenty undos
    c, pg = fresh(); states = []
    snap = lambda: (saved(pg) or {}).get("slides"), 
    pg.click("[data-act=add]"); wait(pg); states.append(saved(pg))
    for i in range(20):
        states.append(None)
        if i % 4 == 3: opencards(pg); delbtn(pg, 0).click()
        elif i % 4 == 2: pg.locator("#slides .must").first.click()
        else: pg.click("[data-act=add]")
        wait(pg); states[-1] = saved(pg)
    good = True
    for i in range(19, -1, -1):
        pg.click("#undo"); wait(pg); good &= saved(pg) == states[i]
    check("20 actions then 20 undos", good)
    pg.click("[data-act=add]"); wait(pg); a = saved(pg); pg.click("[data-act=add]"); wait(pg); pg.click("#undo")
    check("undo removes only the last step", saved(pg) == a)
    c.close()

    # 4 sample data
    c, pg = fresh(); pg.reload(); check("sample stays after reload", n(pg) == 5 and pg.locator("#samplebar").is_visible())
    opencards(pg); pg.locator("#slides .text").nth(1).fill("my own words here")
    check("edited sample is mine and only mine counted", not saved(pg)["slides"][1]["sample"] and "not counted" in text(pg, "sampletext") and "starts" not in pg.locator(".times").first.text_content()
          and "starts 0:00.0" in pg.locator(".times").nth(1).text_content() and pg.locator(".tag").nth(1).is_hidden())
    check("sample settings are flagged", "still the sample's" in text(pg, "sub") and "sample limit" in text(pg, "limitread"))
    wait(pg); pg.click("[data-act=clearsample]")
    check("clear keeps edited", n(pg) == 1 and pg.locator("#samplebar").is_hidden() and saved(pg)["slides"][0]["text"] == "my own words here")
    wait(pg); pg.click("#undo"); check("clear can be undone", n(pg) == 5 and pg.input_value("#f-wpm") == "150")
    pg.reload(); pg.fill("#f-wpm", "120"); wait(pg); pg.click("[data-act=clearsample]")
    check("touched setting kept on clear", pg.input_value("#f-wpm") == "120" and pg.input_value("#f-min") == "")
    c.close(); c, pg = fresh(); h = text(pg, "headline"); pg.click("[data-act=add]")
    check("empty new slide leaves the sample answer alone", text(pg, "headline") == h, (h, text(pg, "headline")))
    pg.locator("#slides .must").first.check()
    check("must say on a sample keeps it a sample", saved(pg)["slides"][0]["sample"] and "Time's called" in text(pg, "headline"))
    c.close()

    # acceptance round 1
    c, pg = fresh(); pg.locator("#slides .must").nth(1).check(); wait(pg); opencards(pg); pg.locator("#slides article").nth(2).locator("[data-act=down]").click()
    check("bar says what is kept", "keeps the 2 sample slides" in text(pg, "sampletext"), text(pg, "sampletext"))
    pg.reload(); wait(pg); pg.click("[data-act=clearsample]")
    s = saved(pg)["slides"]; check("clear keeps ticked and moved", [x["title"] for x in s] == ["Solution", "How it works"] and not any(x["sample"] for x in s) and "Kept 2 slides" in text(pg, "msg"), s)
    wait(pg); pg.click("#undo"); check("undo brings samples back", n(pg) == 5); c.close()
    c, pg = fresh(); opencards(pg); pg.locator("#slides .demo").first.fill("5"); wait(pg); pg.click("[data-act=clearsample]")
    check("clear keeps a slide given demo seconds", [x["title"] for x in saved(pg)["slides"]] == ["Problem"]); c.close()
    for head_, title in [("## Slide 1:", ""), ("**Slide 1:**", ""), ("## Slide 1: Intro", "Intro"), ("**Slide 1: Intro**", "Intro"), ("Slide 1 - Intro", "Intro"), ("Slide 1. Intro", "Intro")]:
        c, pg = fresh(); paste(pg, head_ + "\nwe sell bread\nSlide 1 shows our growth\n" + head_.replace("1", "2") + "\nthank you")
        s = saved(pg)["slides"]
        check(f"header {head_}", [(x["title"], x["text"]) for x in s] == [(title, "we sell bread\nSlide 1 shows our growth"), (title, "thank you")], s); c.close()
    c, pg = fresh(); paste(pg, "Hello there\nSlide 1 shows our growth\nSlide 1.5 million loaves\n\nbye")
    check("sentence about a slide does not split", [x["text"] for x in saved(pg)["slides"]] == ["Hello there\nSlide 1 shows our growth\nSlide 1.5 million loaves", "bye"]); c.close()
    c, pg = fresh(); setv(pg, "min", "30")
    check("30 with seconds 0 asks", pg.input_value("#f-sec") == "0" and pg.locator("#ask").is_visible() and "to spare" not in text(pg, "headline"), text(pg, "headline"))
    pg.click("#assec"); check("answered as seconds", "= 30 s" in text(pg, "limitread"))
    setv(pg, "sec", "0"); setv(pg, "min", "20"); check("20 does not ask", pg.locator("#ask").is_hidden())
    check("long spare shown as m:ss", text(pg, "headline") == "You finish with 18:54.8 to spare.", text(pg, "headline"))
    setv(pg, "min", "0"); setv(pg, "sec", "5"); setv(pg, "buffer", "0"); check("over above 60 s as m:ss", "1:05.2 of 0:05.0. 1:00.2 over." in text(pg, "sub"), text(pg, "sub"))
    setv(pg, "sec", "30"); check("under 60 s over in seconds", "35.2 s over." in text(pg, "sub"), text(pg, "sub")); c.close()

    # 5 storage full / blocked
    c, pg = fresh(init="Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')}")
    pg.click("[data-act=add]"); check("full: warns, keeps data", "Not saved" in text(pg, "storewarn") and n(pg) == 6); wait(pg)
    pg.click("[data-act=add]"); check("full: still growing", n(pg) == 7); c.close()
    c, pg = fresh(init="Object.defineProperty(window,'localStorage',{get(){throw new DOMException('no','SecurityError')}})")
    check("blocked: warns", "blocking storage" in text(pg, "storewarn"))
    pg.click("[data-act=add]"); check("blocked: works", n(pg) == 6); c.close()

    # damaged save
    c, pg = fresh(); pg.evaluate("localStorage.setItem('%s','{broken')" % KEY); pg.reload()
    check("damaged: shown", pg.locator("#damaged").is_visible()); pg.click("[data-act=add]")
    check("damaged: not overwritten", pg.evaluate("localStorage.getItem('%s')" % KEY) == "{broken")
    with pg.expect_download() as d: pg.click("[data-act=dlbad]")
    check("damaged: downloadable", pathlib.Path(d.value.path()).read_text() == "{broken")
    wait(pg); pg.click("[data-act=fresh]"); check("start fresh", pg.locator("#damaged").is_hidden() and saved(pg)["v"] == 1); c.close()

    # 6 import / export
    c, pg = fresh(); tmp = pathlib.Path(tempfile.mkdtemp())
    pg.fill("#paste", "Slide 1: héllo 我們 $1.2M 🚀\nSlide 2: don't stop"); pg.click("[data-act=use]"); opencards(pg)
    pg.locator("#slides .title").first.fill("🚀 Ask"); pg.locator("#slides .demo").first.fill("12.5"); pg.fill("#f-sec", "5"); pg.fill("#f-min", "0")
    screen = lambda: pg.evaluate("document.getElementById('answer').innerText+document.getElementById('slides').innerText+[...document.querySelectorAll('input[data-set]')].map(i=>i.value)")
    pg.evaluate("document.querySelectorAll('#slides details').forEach(d=>d.open=false)"); before = screen()
    with pg.expect_download() as d: pg.click("[data-act=export]")
    f = tmp / "copy.json"; f.write_bytes(pathlib.Path(d.value.path()).read_bytes())
    for i, bad in enumerate(["{nope", "[]", "null", '{"v":1}', f.read_text().replace('"must": false', '"must": "no"'), f.read_text().replace('"seq": ', '"seq": -')]):
        (tmp / f"b{i}.json").write_text(bad); pg.set_input_files("#import", str(tmp / f"b{i}.json")); pg.wait_for_timeout(200)
        check(f"bad import {i}", "Nothing was changed" in text(pg, "e-import") and pg.locator("#confirm").is_hidden() and screen() == before)
    wait(pg); pg.click("[data-act=add]"); wait(pg); pg.fill("#f-wpm", "90")
    pg.evaluate("document.querySelectorAll('#slides details').forEach(d=>d.open=false)"); changed = screen()
    pg.set_input_files("#import", str(f)); pg.wait_for_selector("#confirm", state="visible")
    check("import says what it replaces", "3 slides" in text(pg, "confirmtext") and "2 slides" in text(pg, "confirmtext"))
    double(pg, pg.locator("[data-act=yes]"), 600); check("import restores screen exactly", screen() == before, (screen(), before))
    wait(pg); pg.click("#undo"); check("import undo", screen() == changed)
    # import over a clean browser
    c2, p2 = fresh(); p2.set_input_files("#import", str(f)); p2.wait_for_selector("#confirm", state="visible"); p2.click("[data-act=yes]")
    check("import on a new device", p2.evaluate("document.getElementById('answer').innerText+document.getElementById('slides').innerText+[...document.querySelectorAll('input[data-set]')].map(i=>i.value)") == before)
    c2.close(); c.close()

    # 7 two tabs
    c, a = fresh(); a.click("[data-act=add]"); bb_ = open_(c)
    opencards(a); opencards(bb_)
    a.locator("#slides .text").first.fill("from tab A"); bb_.wait_for_timeout(200)
    check("B sees A", bb_.locator("#slides .text").first.input_value() == "from tab A")
    wait(bb_); bb_.click("[data-act=add]"); a.wait_for_timeout(200)
    a.locator("#slides .text").nth(1).fill("A again")
    s = saved(a); check("old tab does not overwrite", len(s["slides"]) == 7 and s["slides"][0]["text"] == "from tab A" and s["slides"][1]["text"] == "A again", len(s["slides"]))
    t = a.locator("#slides .text").nth(2); opencards(a); t.click(); bb_.fill("#f-wpm", "99"); a.wait_for_timeout(200)
    check("focus kept when other tab changes", a.evaluate("document.activeElement.id") == t.get_attribute("id") and a.input_value("#f-wpm") == "99")
    # delete in one tab while the other has that slide open
    wait(a); opencards(a); delbtn(a, 2).click(); bb_.wait_for_timeout(200)
    check("deleted elsewhere: text does not move to another slide", saved(bb_)["slides"][2]["text"] == s["slides"][3]["text"] and bb_.locator("#slides article").count() == 6)
    c.close()

    # 8 past midnight and new year: no dated answers, export name follows the local day
    c = context(); pg = c.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.clock.install(time="2026-12-31T23:59:50"); pg.goto(URL); h = text(pg, "headline")
    with pg.expect_download() as d: pg.click("[data-act=export]")
    n1 = d.value.suggested_filename; pg.clock.run_for(20000)
    with pg.expect_download() as d: pg.click("[data-act=export]")
    check("midnight / new year", n1.endswith("2026-12-31.json") and d.value.suggested_filename.endswith("2027-01-01.json") and text(pg, "headline") == h, (n1, d.value.suggested_filename))
    c.close()

    # 9 feedback form is left alone
    c, pg = fresh()
    pg.evaluate("window.subs=[];document.querySelector('form').addEventListener('submit',e=>{subs.push(e.defaultPrevented);e.preventDefault()})")
    pg.click("form button"); check("form needs email", pg.evaluate("subs.length") == 0)
    pg.fill("#s-email", "a@b.co"); pg.check("[name=consent]"); pg.click("form button")
    check("form submit not blocked", pg.evaluate("subs") == [False]); c.close()

    # 10 layout
    for w, h in ((390, 844), (1440, 900), (320, 640)):
        c, pg = fresh(width=w, height=h)
        opencards(pg); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        pg.locator("#slides .text").first.fill("x" * 3000 + " " + "🚀" * 300 + " https://example.com/" + "a" * 500); pg.locator("#slides .title").first.fill("W" * 80)
        check(f"no sideways scroll {w}", pg.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        small = pg.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]),textarea,summary,label.check')].filter(e=>e.offsetParent&&!e.closest('.hp')&&e.getBoundingClientRect().height<43.5).map(e=>e.outerHTML.slice(0,60))")
        check(f"targets 44px {w}", not small, small)
        check(f"one h1, labels {w}", pg.locator("h1").count() == 1 and pg.evaluate("[...document.querySelectorAll('input,textarea')].every(e=>e.labels.length)")); c.close()
    b.close()
check("no console errors", not errors, errors[:5])
print(f"{ok} passed, {len(fail)} failed")
sys.exit(1 if fail else 0)
