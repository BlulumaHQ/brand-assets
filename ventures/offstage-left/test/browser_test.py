"""Browser tests against app.html: every shown number against reference.py, and regression tests. Run: python3 test/browser_test.py [random_shows]"""
import copy, datetime as dt, json, os, pathlib, random, re, sys, tempfile
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import reference as ref
_argv = sys.argv; sys.argv = ["x", "0"]
src = (here / "compare.py").read_text()
gen = {"__file__": str(here / "compare.py")}
exec(src[:src.index("rng = random.Random(68)")], gen)   # only the random-show generator
sys.argv = _argv
URL = (here.parent / "app.html").as_uri()
KEY = "offstage-left.v1"
passed, failed = 0, []

def check(name, cond, info=""):
    global passed
    if cond: passed += 1
    else:
        failed.append(name); print("FAIL", name, str(info)[:400])

def plural(n, w, ws=None): return f"{n} {w if n == 1 else (ws or w + 's')}"
def state(*shows, cur=None): return {"app": "offstage-left", "v": 1, "cur": cur or (shows[0]["id"] if shows else ""), "shows": list(shows)}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None, args=["--no-sandbox"])
    errors = []
    def page(st=None, w=390, when=dt.datetime(2026, 12, 29, 12, 0), raw=None, before=None):
        ctx = b.new_context(viewport={"width": w, "height": 844}, accept_downloads=True)
        pg = ctx.new_page(); pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.clock.install(time=when)
        if before: ctx.add_init_script(before)
        if st is not None or raw is not None:
            v = json.dumps(raw if raw is not None else json.dumps(st))
            ctx.add_init_script(f"if(!sessionStorage.getItem('seeded')){{localStorage.setItem('{KEY}',{v});sessionStorage.setItem('seeded','1')}}")
        pg.goto(URL)
        return pg
    def stored(pg):
        v = pg.evaluate("k=>localStorage.getItem(k)", KEY); return json.loads(v) if v else None
    def wait(pg): pg.clock.run_for(800)
    def tab(pg, t): pg.click(f"nav [data-tab={t}]")
    def txt(pg, sel): return pg.locator(sel).all_text_contents()

    # ---------- every number on screen, random shows ----------
    rng = random.Random(5)
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    pg = page()
    today = "2026-12-29"
    for n in range(N):
        sh = gen["make"](rng, n + 1)
        for m in ref.compute(sh)["moves"]:
            if rng.random() < .4: sh["assign"][m["key"]] = rng.choice(["Sam", "Kit"])
        sh["perf"] = rng.randint(1, sh["perfs"])
        c = ref.compute(sh)
        pre = [f"p|{x['pid']}|{x['unit']}|{x['loc']}" for x in c["preset"]]
        mv = ["m|" + m["key"] for m in c["moves"]]
        rs = [f"r|{x['pid']}|{x['unit']}|{x['from']}>{x['to']}" for x in c["reset"]]
        ticks = {k: True for k in pre + mv + rs if rng.random() < .3}
        ticks["p|gone|1|L"] = True
        sh["ticks"] = {str(sh["perf"]): ticks}
        r = ref.returns(sh, today)
        pg.evaluate("([k,v])=>{localStorage.setItem(k,v);window.dispatchEvent(new StorageEvent('storage',{key:k}))}", [KEY, json.dumps(state(sh))])
        d = pg.evaluate("""()=>{const q=s=>[...document.querySelectorAll(s)].map(e=>e.textContent);return {
          summary:q('#summary')[0],tabs:q('#nav button'),flags:q('#v-check .flag').length,checkh3:q('#v-check .card:not(.flag) h3'),stayli:q('#v-check .card:not(.flag) li'),
          scenes:q('#v-scenes li .row .mute'),props:q('#v-props h2')[0],cards:document.querySelectorAll('#v-props .prop').length,entries:document.querySelectorAll('#v-props .prop li').length,
          counts:q('.count'),pcaps:q('#v-preset th.cap'),prows:document.querySelectorAll('#v-preset tbody tr').length,
          rcount:q('#v-run > p')[0],mrows:[...document.querySelectorAll('#v-run tr.move')].map(tr=>({who:tr.querySelector('[data-who]').value,key:tr.querySelector('[data-who]').dataset.who,when:tr.children[2].querySelector('.mute').textContent,ch:tr.querySelector('input[type=checkbox]').checked})),
          scap:q('#v-reset th.cap'),srows:document.querySelectorAll('#v-reset tbody tr').length,rule:q('#buyrule')[0],buy:q('#v-buy tr.buyrow'),ret:q('#v-buy tr.retrow'),
          sw:document.documentElement.scrollWidth}}""")
        k = c["counts"]; o = r["toOpening"]
        lead = f"Opens in {o} days" if o > 1 else "Opens tomorrow" if o == 1 else "Opens today" if o == 0 else f"Opened {plural(-o,'day')} ago"
        od = dt.date.fromisoformat(sh["opening"])
        want = (f"{lead} ({od.strftime('%b')} {od.day}, {od.year}). {plural(sh['perfs'],'performance')}, {plural(len(sh['scenes']),'scene')}, {plural(len(sh['props']),'prop')}, "
                f"{plural(k['moves'],'move')} ({k['unassigned']} with nobody assigned), {plural(k['flags'],'problem')}.")
        tag = f"show {n}"
        check("summary", d["summary"] == want, (tag, d["summary"], want))
        check("tab count", d["tabs"][0] == f"To check ({k['flags']})", tag)
        check("flag cards", d["flags"] == k["flags"], tag)
        if c["stays"]:
            check("stays", d["checkh3"][-1] == f"Left on stage between its scenes ({len(c['stays'])})" and sorted(int(re.search(r"\((\d+) scenes?", x)[1]) for x in d["stayli"]) == sorted(s["n"] for s in c["stays"]), tag)
        per_scene = [sum(u["scene"] == s["id"] for pr in sh["props"] for u in pr["uses"]) for s in sh["scenes"]]
        check("scene entry counts", d["scenes"] == [plural(x, "prop entry", "prop entries") for x in per_scene], tag)
        check("prop counts", d["props"] == f"Props ({len(sh['props'])})" and d["cards"] == len(sh["props"]) and d["entries"] == sum(len(x["uses"]) for x in sh["props"]), tag)
        cnt = [f"Performance {sh['perf']}: {sum(i in ticks for i in ids)} of {len(ids)} ticked" for ids in (pre, mv, rs)]
        check("tick counts", [x.split(" · ")[0] for x in d["counts"]] == cnt, (tag, d["counts"], cnt))
        caps = {}
        for x in c["preset"]: caps[x["loc"]] = caps.get(x["loc"], 0) + 1
        check("preset group counts", sorted(int(re.search(r"\((\d+)\)$", x)[1]) for x in d["pcaps"]) == sorted(caps.values()) and d["prows"] == len(c["preset"]), tag)
        check("run header", d["rcount"] == f"{cnt[1]} · {k['unassigned']} with nobody assigned · {plural(k['quick'],'quick cross','quick crosses')}", (tag, d["rcount"]))
        check("run rows order and names", [(x["key"], x["who"], x["ch"]) for x in d["mrows"]] == [(m["key"], m["who"], "m|" + m["key"] in ticks) for m in c["moves"]], tag)
        ok = True
        for x, m in zip(d["mrows"], c["moves"]):
            got = re.search(r"(\d+) scene change", x["when"])
            if m["kind"] != "strike" and m["breaks"] > 1: ok &= bool(got) and int(got[1]) == m["breaks"]
            else: ok &= got is None
            ok &= ("includes intermission" in x["when"]) == m["inter"]
        check("run windows", ok, tag)
        check("reset count", d["srows"] == len(c["reset"]) and (not c["reset"] or d["scap"][0].endswith(f"({len(c['reset'])})")), tag)
        reh = f" + {plural(sh['rehLeft'],'rehearsal')}" if sh["useReh"] else ""
        check("buy rule", d["rule"] == f"To buy = per performance × {plural(c['remaining'],'performance')} left{reh} − on hand (never below 0).", (tag, d["rule"]))
        names = {x["id"]: x["name"] for x in sh["props"]}
        check("buy rows", d["buy"] == [f"{names[x['pid']]}{x['per']} × {x['uses']} = {x['need']} needed{x['stock']} on hand (covers {plural(x['covers'],'performance')})Buy {x['buy']}" for x in c["buy"]], (tag, d["buy"]))
        ok = len(d["ret"]) == len(r["list"])
        for row, x in zip(d["ret"], r["list"]):
            z = x["days"]
            exp = "No date set" if z is None else f"{plural(-z,'day')} overdue" if z < 0 else "today" if z == 0 else f"in {plural(z,'day')}"
            ok &= row.startswith(names[x["pid"]]) and exp in row and (("before opening" in row) == bool(x["due"] and x["due"] < sh["opening"]))
        check("return rows", ok, (tag, d["ret"], r["list"]))
        check("no sideways scroll", d["sw"] <= 390, (tag, d["sw"]))
    pg.context.close()
    print("random shows checked on screen:", N)

    # ---------- change report after a scene move / delete matches the reference diff ----------
    for n in range(60):
        sh = gen["make"](rng, 1000 + n + 1)
        while len(sh["scenes"]) < 3 or not ref.compute(sh)["moves"]: sh = gen["make"](rng, 1000 + n + 1 + rng.randrange(90))
        for m in ref.compute(sh)["moves"]: sh["assign"][m["key"]] = "Sam"
        sh["done"] = {}
        pg = page(state(sh)); tab(pg, "scenes")
        i = rng.randrange(len(sh["scenes"]) - 1); sid = sh["scenes"][i]["id"]
        after = copy.deepcopy(sh)
        if n % 2:
            pg.click(f"[data-act=down][data-id={sid}]")
            after["scenes"][i], after["scenes"][i + 1] = after["scenes"][i + 1], after["scenes"][i]
        else:
            pg.click(f"[data-act=delscene][data-id={sid}]"); wait(pg); pg.click("#c-yes")
            gone = set()
            after["scenes"].pop(i)
            for pr in after["props"]:
                gone |= {u["id"] for u in pr["uses"] if u["scene"] == sid}
                pr["uses"] = [u for u in pr["uses"] if u["scene"] != sid]
            after["assign"] = {k: v for k, v in after["assign"].items() if k.split("|")[1] not in gone}
        # the report compares with the names as they were before the change
        d = ref.diff(sh, after)
        want = sum(len(d[k]) for k in ("added", "removed", "retimed", "flagsNew", "flagsGone"))
        items = pg.locator("#report li").count()
        more = pg.locator("#report").text_content()
        x = re.search(r"And (\d+) more", more)
        check("change report count", items + (int(x[1]) if x else 0) == want, (n, want, items, more))
        got = stored(pg)["shows"][0]
        check("tracks follow ids after change", ref.compute(got)["moves"] == ref.compute(after)["moves"], n)
        pg.context.close()

    # ---------- sample data, storage, clock ----------
    pg = page()
    check("boot writes nothing", stored(pg) is None)
    check("sample shown and labelled", pg.is_visible("#sample") and "(sample)" in pg.text_content("#showsel"))
    check("sample 18 days out", "Opens in 18 days" in pg.text_content("#summary"))
    pg.reload(); check("sample still there after reload", pg.is_visible("#sample") and stored(pg) is None)
    check("one h1", pg.locator("h1").count() == 1)
    pg.clock.run_for(86400_000 * 3); check("sample dates follow today on an open page", "Opens in 18 days" in pg.text_content("#summary"))
    pg.click("[data-act=clearsample]")
    check("clear removes banner", not pg.is_visible("#sample") and not pg.is_visible("#nav button") and stored(pg)["shows"] == [])
    wait(pg); pg.click("#undo button"); check("undo clear", pg.is_visible("#sample"))
    pg.context.close()

    pg = page()
    tab(pg, "preset"); pg.locator("#v-preset input[data-tick]").first.check()
    check("edited sample is yours", not pg.is_visible("#sample") and "(sample)" not in pg.text_content("#showsel") and stored(pg)["shows"][0]["sample"] is False)
    pg.context.close()

    pg = page()
    wait(pg); pg.click("[data-act=newshow]"); pg.fill("#s-title", "Mine"); pg.fill("#s-open", "2027-01-02"); pg.fill("#s-perfs", "3"); pg.fill("#s-a1", "3"); pg.fill("#s-a2", "2"); pg.click("#d-show button[type=submit]")
    st = stored(pg)
    check("new show", st["shows"][-1]["title"] == "Mine" and [s["inter"] for s in st["shows"][-1]["scenes"]] == [False, False, True, False, False] and pg.is_visible("#sample"))
    wait(pg); pg.click("[data-act=clearsample]")
    check("clear keeps user show", [s["title"] for s in stored(pg)["shows"]] == ["Mine"] and not pg.is_visible("#sample"))
    pg.context.close()

    # past midnight and New Year with a user's show, half-typed text survives
    pg0 = page(); tab(pg0, "preset"); pg0.locator("#v-preset input[data-tick]").first.check(); own = stored(pg0); pg0.context.close()
    own["shows"][0]["opening"] = "2027-01-03"
    pg = page(own, when=dt.datetime(2026, 12, 31, 23, 59, 0))
    check("3 days before", "Opens in 3 days" in pg.text_content("#summary"))
    tab(pg, "run"); box = pg.locator("#v-run [data-who]").nth(2); box.click(); box.press_sequentially("Jor")
    pg.clock.run_for(120_000)
    check("redraw after midnight/New Year", "Opens in 2 days" in pg.text_content("#summary"), pg.text_content("#summary"))
    check("half-typed text kept and focused", pg.evaluate("document.activeElement.value") == "Jor")
    pg.keyboard.type("dan"); tab(pg, "check")
    check("half-typed name saved on leaving", "Jordan" in stored(pg)["shows"][0]["assign"].values())
    pg.context.close()
    pg = page(own, when=dt.datetime(2027, 1, 31, 23, 59))
    check("month end: opened 28 days ago", "Opened 28 days ago" in pg.text_content("#summary"))
    pg.clock.run_for(120_000); check("month end rolls", "Opened 29 days ago" in pg.text_content("#summary")); pg.context.close()
    for when, days in ((dt.datetime(2027, 3, 13, 23, 30), "Opens in 2 days"), (dt.datetime(2027, 3, 14, 23, 30), "Opens tomorrow")):
        o2 = copy.deepcopy(own); o2["shows"][0]["opening"] = "2027-03-15"
        ctx = b.new_context(timezone_id="America/Toronto"); q = ctx.new_page(); q.clock.install(time=when.replace(tzinfo=dt.timezone(dt.timedelta(hours=-5 if when.day == 13 else -4)))); q.goto(URL)
        q.evaluate("([k,v])=>localStorage.setItem(k,v)", [KEY, json.dumps(o2)]); q.reload()
        check("DST day count " + days, days in q.text_content("#summary"), q.text_content("#summary")); ctx.close()

    pg = page(); tab(pg, "preset"); pg.locator("#v-preset input[data-tick]").first.check(); kept = stored(pg); pg.reload(); tab(pg, "preset")
    check("a saved change is there after reload", stored(pg) == kept and pg.locator("#v-preset input:checked").count() == 1)
    pg.context.close()

    # ---------- blur does not swallow the next click ----------
    pg = page(own); tab(pg, "run")
    pg.locator("#v-run [data-who]").nth(2).fill("Lee"); wait(pg); pg.click("#v-run input[data-tick] >> nth=2")
    st = stored(pg)["shows"][0]
    check("typing then ticking does both", "Lee" in st["assign"].values() and len(st["ticks"]["1"]) == 2, st["ticks"])
    tab(pg, "scenes"); ids = [s["id"] for s in st["scenes"]]
    pg.fill(f"[data-label={ids[0]}]", "Prologue"); wait(pg); pg.click(f"[data-act=down][data-id={ids[1]}]")
    st = stored(pg)["shows"][0]
    check("rename then Down does both", st["scenes"][0]["label"] == "Prologue" and st["scenes"][2]["id"] == ids[1], [s["label"] for s in st["scenes"]])
    pg.fill(f"[data-label={ids[0]}]", "  "); pg.locator(f"[data-label={ids[0]}]").press("Tab")
    check("blank scene name refused", "needs a name" in pg.text_content("#sceneerr") and stored(pg)["shows"][0]["scenes"][0]["label"] == "Prologue")
    pg.context.close()

    # ---------- tap guard and undo ----------
    pg = page(own); tab(pg, "scenes"); wait(pg)
    ids = [s["id"] for s in stored(pg)["shows"][0]["scenes"]]
    pg.dblclick(f"[data-act=down][data-id={ids[0]}]")
    check("double tap moves once", [s["id"] for s in stored(pg)["shows"][0]["scenes"]][1] == ids[0])
    check("swallowed tap keeps undo, no error", pg.is_visible("#undo") and not pg.is_visible("#savewarn"))
    wait(pg); pg.click("[data-act=addscene]"); n = len(stored(pg)["shows"][0]["scenes"]); pg.click("[data-act=addscene]")
    check("add scene guarded", len(stored(pg)["shows"][0]["scenes"]) == n)
    wait(pg); pg.click(f"[data-act=delscene][data-id={ids[2]}]"); pg.click("#c-yes")
    check("fresh confirm ignores instant tap", any(s["id"] == ids[2] for s in stored(pg)["shows"][0]["scenes"]) and pg.is_visible("#d-confirm"))
    pg.keyboard.press("Escape"); check("Esc closes confirm", not pg.is_visible("#d-confirm"))
    wait(pg); pg.click(f"[data-act=delscene][data-id={ids[2]}]"); wait(pg); pg.click("#c-yes")
    pg.click("#undo button")
    check("instant undo tap swallowed, undo stays", pg.is_visible("#undo") and not any(s["id"] == ids[2] for s in stored(pg)["shows"][0]["scenes"]))
    wait(pg); pg.click("#undo button"); check("undo restores scene and entries", any(s["id"] == ids[2] for s in stored(pg)["shows"][0]["scenes"]) and any(u["scene"] == ids[2] for x in stored(pg)["shows"][0]["props"] for u in x["uses"]))
    wait(pg); pg.click(f"[data-act=delscene][data-id={ids[2]}]"); wait(pg); pg.click("#c-yes")
    wait(pg); pg.fill(f"[data-label={ids[1]}]", "Newer work"); pg.locator(f"[data-label={ids[1]}]").press("Enter")
    check("undo withdrawn after newer work", not pg.is_visible("#undo"))
    tab(pg, "preset"); wait(pg)
    free = pg.eval_on_selector_all("#v-preset input[data-tick]", "l=>l.filter(e=>!e.checked).map(e=>e.dataset.tick)")
    box = lambda i: pg.locator(f'#v-preset input[data-tick="{free[i]}"]')
    before = len(stored(pg)["shows"][0]["ticks"].get("1", {}))
    box(0).click(); box(1).click()
    check("quick ticks on different boxes both count", len(stored(pg)["shows"][0]["ticks"]["1"]) == before + 2)
    box(2).dblclick()
    check("double tap on one box ticks once", len(stored(pg)["shows"][0]["ticks"]["1"]) == before + 3 and box(2).is_checked())
    pg.context.close()

    # ---------- performances: ticks and stock ----------
    pg = page(own); tab(pg, "preset"); wait(pg)
    stock0 = {x["id"]: x["stock"] for x in stored(pg)["shows"][0]["props"]}
    pg.click("#v-preset [data-act=finish]")
    s = stored(pg)["shows"][0]
    check("finish: next performance, empty boxes", s["perf"] == 2 and pg.locator("#v-preset input:checked").count() == 0 and "Performance 2: 0 of" in pg.text_content("#v-preset .count"))
    check("finish: stock taken", {x["id"]: x["stock"] for x in s["props"]} == {x["id"]: max(0, stock0[x["id"]] - x["per"]) for x in s["props"]})
    wait(pg); pg.select_option("#perfsel-preset", "1")
    check("finished performance keeps locked ticks", pg.locator("#v-preset input:checked").count() == 1 and pg.locator("#v-preset input[data-tick]:enabled").count() == 0)
    wait(pg); pg.click("#v-preset [data-act=reopen]")
    check("reopen returns stock", {x["id"]: x["stock"] for x in stored(pg)["shows"][0]["props"]} == stock0)
    pg.context.close()

    # ---------- show form, several shows, delete and undo ----------
    pg = page(own)
    wait(pg); pg.click("[data-act=newshow]")
    for field, val, key in (("#s-title", "  ", "title"), ("#s-perfs", "0", "perfs"), ("#s-perfs", "-3", "perfs"), ("#s-perfs", "100000", "perfs"), ("#s-perfs", "", "perfs"), ("#s-a1", "0", "a1"), ("#s-a1", "31", "a1"), ("#s-a2", "x", "a2"), ("#s-open", "", "opening"), ("#s-open", "1999-05-05", "opening")):
        for f, v in (("#s-title", "Two"), ("#s-open", "2027-04-01"), ("#s-perfs", "3"), ("#s-a1", "2"), ("#s-a2", "0")): pg.fill(f, v)
        pg.fill(field, val); wait(pg); pg.click("#d-show button[type=submit]")
        check(f"show form refuses {field}={val!r}", pg.is_visible("#d-show") and pg.text_content(f'#d-show [data-e="{key}"]') != "" and len(stored(pg)["shows"]) == 1)
    pg.fill("#s-open", "2027-04-01"); wait(pg); pg.click("#d-show button[type=submit]")
    st = stored(pg); two = st["shows"][1]["id"]
    check("second show saved and current", len(st["shows"]) == 2 and st["cur"] == two)
    wait(pg); pg.select_option("#showsel", st["shows"][0]["id"])
    check("switch shows", "The Birthday Dinner" in pg.locator("#showsel option:checked").text_content())
    tab(pg, "preset"); wait(pg); pg.click("#v-preset [data-act=finish]"); wait(pg); pg.click("#v-preset [data-act=finish]"); wait(pg)
    pg.click("[data-act=editshow]"); pg.fill("#s-perfs", "1"); wait(pg); pg.click("#d-show button[type=submit]")
    check("cannot cut finished performances", pg.is_visible("#d-show") and "already finished" in pg.text_content('#d-show [data-e="all"]'))
    pg.keyboard.press("Escape")
    wait(pg); pg.click("[data-act=delshow]"); wait(pg); pg.click("#c-yes")
    check("delete show keeps the other", [x["id"] for x in stored(pg)["shows"]] == [two])
    wait(pg); pg.click("#undo button"); check("undo delete show", len(stored(pg)["shows"]) == 2)
    pg.context.close()

    # ---------- forms: bad input ----------
    pg = page(); tab(pg, "props"); wait(pg); pg.click("[data-act=addprop]")
    def bad(field, value, key, dlg="#d-prop"):
        pg.fill("#p-name", "Thing"); pg.fill("#p-qty", "1"); pg.fill("#p-per", "0"); pg.fill("#p-stock", "0")
        pg.fill(field, value); wait(pg); pg.click(f"{dlg} button[type=submit]")
        check(f"bad {field}={value!r}", pg.is_visible(dlg) and pg.text_content(f'{dlg} [data-e="{key}"]') != "" and stored(pg) is None)
    for v in ("", "0", "-1", "abc", "1.5", "100", "99999999999999999999"): bad("#p-qty", v, "qty")
    for v in ("", "-1", "100", "1e3"): bad("#p-per", v, "per")
    for v in ("", "-5", "10000"): bad("#p-stock", v, "stock")
    bad("#p-name", "   ", "name")
    bad("#p-due", "1999-12-31", "due"); bad("#p-due", "2101-01-01", "due")
    pg.fill("#p-due", "")
    pg.fill("#p-qty", "1"); pg.focus("#p-due"); pg.keyboard.type("02302027")
    pg.fill("#p-name", "Thing"); wait(pg); pg.click("#d-prop button[type=submit]")
    check("Feb 30 refused", pg.is_visible("#d-prop") and pg.text_content('#d-prop [data-e="due"]') != "", pg.text_content('#d-prop [data-e="due"]'))
    pg.fill("#p-name", "x"); check("typing clears old error", pg.text_content('#d-prop [data-e="due"]') == "")
    pg.keyboard.press("Escape"); check("Esc closes prop dialog", not pg.is_visible("#d-prop"))
    wait(pg); pg.click("[data-act=addprop]"); evil = '<img src=x onerror="window.pwned=1">' ; pg.fill("#p-name", evil); pg.fill("#p-note", "=HYPERLINK(1)\"'&"); wait(pg); pg.click("#d-prop button[type=submit]")
    for t in ("check", "props", "preset", "buy"): tab(pg, t)
    check("user text escaped", pg.evaluate("!window.pwned && document.querySelectorAll('main img').length===0"))
    # add an entry through the dialog, with actor validation and 'add next scene'
    tab(pg, "props"); pid = stored(pg)["shows"][0]["props"][-1]["id"]
    wait(pg); pg.click(f"[data-act=adduse][data-id={pid}]")
    pg.select_option("#u-scene", "sx-s1"); pg.select_option("#u-s", "A"); wait(pg); pg.click("#d-use button.pri")
    check("actor name required", pg.is_visible("#d-use") and pg.text_content('#d-use [data-e="sa"]') != "")
    pg.fill("#u-sa", "Maria"); pg.select_option("#u-e", "R"); wait(pg); pg.click("#d-use button[value=next]")
    check("save and add next scene", pg.is_visible("#d-use") and pg.input_value("#u-scene") == "sx-s2" and pg.input_value("#u-s") == "R")
    pg.select_option("#u-s", "L"); pg.select_option("#u-e", "L"); wait(pg); pg.click("#d-use button.pri")
    uses = [x for x in stored(pg)["shows"][0]["props"] if x["id"] == pid][0]["uses"]
    check("two entries saved", [(u["scene"], u["s"]["t"], u["e"]["t"]) for u in uses] == [("sx-s1", "A", "R"), ("sx-s2", "L", "L")])
    check("quick cross listed", any(evil in h and "Quick cross" in h for h in txt(pg, "#v-check .flag h3")))
    # quantity cannot drop below an item number in use
    tab(pg, "props"); wait(pg); pg.click("[data-act=editprop][data-id=sx-p3]"); pg.fill("#p-qty", "1"); wait(pg); pg.click("#d-prop button[type=submit]")
    check("quantity below used item refused", pg.is_visible("#d-prop") and "#2" in pg.text_content('#d-prop [data-e="all"]'))
    pg.keyboard.press("Escape")
    # delete a prop: its assignment goes, others stay
    wait(pg); pg.click("[data-act=delprop][data-id=sx-p1]"); wait(pg); pg.click("#c-yes")
    s = stored(pg)["shows"][0]
    check("delete prop removes its names only", all("sx-u2" not in k for k in s["assign"]) and len(s["props"]) == 7)
    tab(pg, "buy"); wait(pg); pg.fill("#rehleft", "-2"); pg.locator("#rehleft").press("Enter")
    check("bad rehearsals refused", "from 0 to 500" in pg.text_content("#reherr") and stored(pg)["shows"][0]["rehLeft"] == 3)
    pg.context.close()

    # ---------- backup ----------
    tmp = pathlib.Path(tempfile.mkdtemp())
    pg = page(own, when=dt.datetime(2026, 12, 31, 12, 0))
    with pg.expect_download() as d: pg.click("[data-act=export]")
    f = tmp / "b.json"; d.value.save_as(f); data = json.loads(f.read_text())
    check("export equals stored", data["shows"] == stored(pg)["shows"]); pg.context.close()
    pg = page(when=dt.datetime(2027, 1, 5, 12, 0))
    pg.set_input_files("#file", str(f)); pg.wait_for_selector("#d-confirm[open]")
    check("import asks first", pg.is_visible("#d-confirm") and stored(pg) is None)
    wait(pg); pg.click("#c-yes")
    check("import across a year", stored(pg)["shows"] == data["shows"] and "Opened 2 days ago" in pg.text_content("#summary"), pg.text_content("#summary"))
    wait(pg); pg.click("#undo button"); check("import can be undone", stored(pg)["shows"][0]["id"] == "sx-show" and stored(pg)["shows"][0]["sample"])
    keep = pg.evaluate("k=>localStorage.getItem(k)", KEY)
    bads = ["not json", "[]", "{}", json.dumps({"app": "offstage-left", "v": 1})]
    def mut(fn):
        x = copy.deepcopy(data); fn(x); bads.append(json.dumps(x))
    mut(lambda x: x.update(app="other"))
    mut(lambda x: x["shows"][0].update(opening="2027-02-30"))
    mut(lambda x: x["shows"][0].update(perfs=0))
    mut(lambda x: x["shows"][0].update(perfs="4"))
    mut(lambda x: x["shows"][0]["props"][0].update(stock=-1))
    mut(lambda x: x["shows"][0]["props"][0].update(status="constructor"))
    mut(lambda x: x["shows"][0]["props"][0]["uses"][0].update(scene="nope"))
    mut(lambda x: x["shows"][0]["props"][0]["uses"][0].update(unit=9))
    mut(lambda x: x["shows"][0]["props"][1].update(id=x["shows"][0]["props"][0]["id"]))
    mut(lambda x: x["shows"][0]["scenes"][0].update(id='"><img>'))
    mut(lambda x: x["shows"].extend([x["shows"][0]] * 1))
    for i, bd in enumerate(bads):
        g = tmp / f"bad{i}.json"; g.write_text(bd); pg.evaluate("document.getElementById('iomsg').textContent=''")
        pg.set_input_files("#file", str(g)); pg.wait_for_function("document.getElementById('iomsg').textContent!==''")
        check(f"invalid import {i} changes nothing", "Nothing changed" in pg.text_content("#iomsg") and pg.evaluate("k=>localStorage.getItem(k)", KEY) == keep and not pg.is_visible("#d-confirm"))
    pg.context.close()

    # ---------- storage problems, second tab ----------
    pg = page(before="Storage.prototype.setItem=function(){throw new Error('full')}")
    tab(pg, "preset"); pg.locator("#v-preset input[data-tick]").first.check()
    check("save failure warns", pg.is_visible("#savewarn") and "NOT SAVED" in pg.text_content("#savewarn")); pg.context.close()
    pg = page(before="Storage.prototype.getItem=function(){throw new Error('blocked')}")
    check("blocked storage warns, app works", pg.is_visible("#savewarn") and pg.locator("#nav button").count() == 7); pg.context.close()
    pg = page(raw="{broken")
    check("unreadable data warns and is left", pg.is_visible("#savewarn") and pg.evaluate("k=>localStorage.getItem(k)", KEY) == "{broken")
    wait(pg); pg.click("#v-check [data-act=newshow]"); pg.fill("#s-title", "N"); pg.fill("#s-open", "2027-01-02"); pg.fill("#s-perfs", "1"); pg.fill("#s-a1", "1"); pg.fill("#s-a2", "0"); pg.click("#d-show button[type=submit]")
    check("unreadable data copied before overwrite", pg.evaluate("k=>localStorage.getItem(k+'.unreadable')", KEY) == "{broken"); pg.context.close()
    ctx = b.new_context(); a = ctx.new_page(); a.goto(URL); c2 = ctx.new_page(); c2.goto(URL)
    a.click("nav [data-tab=preset]"); a.locator("#v-preset input[data-tick]").first.check(); c2.wait_for_timeout(200)
    check("second tab picks up the change", "(sample)" not in c2.text_content("#showsel")); ctx.close()

    # ---------- remaining buttons ----------
    pg = page(before="window.__p=[];window.print=()=>window.__p.push(document.body.getAttribute('data-print'))")
    for t in ("preset", "run", "reset", "buy"):
        tab(pg, t); pg.click(f"#v-{t} [data-act=print][data-v={t}]"); pg.click(f"#v-{t} [data-act=print][data-v=all]")
    check("print buttons choose the right sheet", pg.evaluate("window.__p") == ["preset", "all", "run", "all", "reset", "all", "buy", "all"])
    wait(pg); pg.click("#v-buy [data-act=returned][data-id=sx-p4]")
    check("mark returned", pg.locator("#v-buy tr.retrow").count() == 1)
    tab(pg, "reset"); wait(pg); pg.locator("#v-reset input[data-tick]").first.check(); check("reset tick counts", "1 of 6 ticked" in pg.text_content("#v-reset .count"))
    tab(pg, "scenes"); wait(pg); pg.click("[data-act=insert][data-id=sx-s1]")
    sc = stored(pg)["shows"][0]["scenes"]; check("insert after", len(sc) == 7 and sc[0]["id"] == "sx-s1" and sc[1]["label"].startswith("New scene"))
    wait(pg); pg.check("[data-inter=sx-s1]"); check("intermission toggle reports", stored(pg)["shows"][0]["scenes"][0]["inter"] and pg.is_visible("#report") and "Intermission added" in pg.text_content("#report"))
    tab(pg, "props"); pg.fill("#filter", "tea"); check("filter", pg.locator("#v-props .prop:visible").count() == 1); pg.fill("#filter", "")
    wait(pg); n = pg.locator("#prop-sx-p3 li").count(); pg.locator("#prop-sx-p3 [data-act=deluse]").first.click()
    check("remove entry", pg.locator("#prop-sx-p3 li").count() == n - 1)
    tab(pg, "check"); wait(pg); pg.locator("#v-check [data-act=goprop]").first.click(); check("open prop from a problem", pg.is_visible("#v-props .prop >> nth=0"))
    pg.context.close()

    # ---------- layout and printing with large, long data ----------
    big = gen["make"](random.Random(2), 1)
    big.update(title="T" * 80, perfs=8, done={}, scenes=[{"id": f"s{i}", "label": ("Scene%02d" % i) + "w" * 33, "inter": i == 29} for i in range(60)])
    big["props"] = [{"id": f"p{i}", "name": ("Prop%03d" % i) + "m" * 53, "qty": 1, "note": "n" * 200, "status": "borrowed", "from": "f" * 60, "due": "2027-02-01", "returned": False, "per": 99, "stock": 9999,
                     "uses": [{"id": f"u{i}_{j}", "scene": f"s{(i + j * 7) % 60}", "unit": 1, "s": {"t": "A" if j % 3 == 0 else "L", "a": "A" * 40 if j % 3 == 0 else ""}, "e": {"t": "R", "a": ""}} for j in range(8)]} for i in range(120)]
    pg = page(state(big))
    for w in (390, 1440):
        pg.set_viewport_size({"width": w, "height": 844})
        for t in ("check", "scenes", "props", "preset", "run", "reset", "buy"):
            tab(pg, t); sw = pg.evaluate("document.documentElement.scrollWidth"); check(f"big data {t} @{w} no sideways scroll", sw <= w, sw)
    pg.set_viewport_size({"width": 390, "height": 844})
    small = """[...document.querySelectorAll('button,select,textarea,input:not([type=checkbox]):not([type=file]):not([type=hidden]),label.check')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&(r.height<44||r.width<44)}).map(e=>e.outerHTML.slice(0,90))"""
    pg.context.close(); pg = page()
    for t in ("check", "scenes", "props", "preset", "run", "reset", "buy"):
        tab(pg, t); x = pg.evaluate(small); check(f"44px targets {t}", not x, x[:3])
    pg.context.close()
    pg = page(state(big))
    from io import BytesIO
    pages = {}
    for v in ("preset", "run", "reset", "buy", "all"):
        pg.evaluate("v=>document.body.setAttribute('data-print',v)", v)
        pdf = pg.pdf(format="Letter", margin={"top": "12mm", "bottom": "12mm", "left": "12mm", "right": "12mm"})
        (tmp / f"{v}.pdf").write_bytes(pdf); pages[v] = len(re.findall(rb"/Type\s*/Page(?![s])", pdf))
    print("print pages with 120 props / 960 entries:", pages, "files in", tmp)
    check("every sheet prints", all(n >= 1 for n in pages.values()) and pages["all"] >= max(pages.values()))
    pg.context.close()
    check("no script errors", not errors, errors[:3])
    b.close()
print(f"browser checks: {passed + len(failed)}, failures: {len(failed)}")
sys.exit(1 if failed else 0)
