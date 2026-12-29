#!/usr/bin/env python3
"""Phone-size browser tests for app.html. Exit 1 on any failure."""
import json, random, sys, datetime as dt, time, tempfile, pathlib
from playwright.sync_api import sync_playwright
sys.argv = [sys.argv[0]]
ROOT = pathlib.Path(__file__).resolve().parent.parent
ref = (ROOT / "test/reference.py").read_text().split("def main(N):")[0]
exec(compile(ref.replace("ROOT = pathlib.Path(__file__).resolve().parent.parent", ""), "reference", "exec"))
URL = "http://app.test/"
ok, fail, errors = 0, [], []
def check(name, cond, info=""):
    global ok
    if cond: ok += 1
    else: fail.append(name); print("FAIL", name, info)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    def context(width=390, clock=dt.datetime(2026, 12, 29, 12), init=None):
        c = b.new_context(viewport={"width": width, "height": 844}, accept_downloads=True)
        c.route(URL + "*", lambda r: r.fulfill(body=HTML, content_type="text/html; charset=utf-8"))
        if init: c.add_init_script(init)
        c._clock = clock; return c
    def open_(c):
        pg = c.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        if c._clock: pg.clock.set_fixed_time(c._clock)
        pg.goto(URL); return pg
    def fresh(**kw): c = context(**kw); return c, open_(c)
    T = lambda pg, i: pg.locator("#" + i).text_content()
    saved = lambda pg: json.loads(pg.evaluate("k=>localStorage.getItem(k)", KEY) or "null")
    wait = lambda pg: pg.wait_for_timeout(1250)
    def point(loc):
        loc.evaluate("e=>e.scrollIntoView({block:'center'})"); bb = loc.bounding_box(); return bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    def double(pg, loc, gap):
        x, y = point(loc); pg.mouse.click(x, y); pg.wait_for_timeout(gap); pg.mouse.click(x, y)
    def addroom(pg, n, s, tag=""):
        wait(pg); pg.fill("#r-name", n); pg.fill("#r-sleeps", s); pg.fill("#r-tag", tag); pg.click("#rsave")
    def addbook(pg, g, room, a, d, ppl):
        wait(pg); pg.fill("#b-guest", g); pg.select_option("#b-room", label=room); pg.fill("#b-arrive", a); pg.fill("#b-depart", d); pg.fill("#b-people", ppl); pg.click("#bsave")

    # sample, widths, apply, undo
    for w in (390, 375):
        c, pg = fresh(width=w)
        check(f"sample answer {w}", "move 2 bookings" in T(pg, "headline") and pg.locator("#headline").bounding_box()["y"] < 500, T(pg, "headline"))
        wide = pg.evaluate("[document.documentElement.scrollWidth,...[...document.querySelectorAll('table,.box')].map(e=>e.scrollWidth-e.clientWidth)]")
        check(f"no sideways {w}", wide[0] <= w and max(wide[1:]) <= 1, wide)
        small = pg.evaluate("[...document.querySelectorAll('button,input:not([type=checkbox]),select,label.check')].filter(e=>e.offsetParent&&!e.closest('.hp')&&e.getBoundingClientRect().height<44).map(e=>e.id||e.textContent)")
        check(f"44px {w}", not small, small)
        check(f"16px {w}", pg.evaluate("[...document.querySelectorAll('input,select,textarea')].every(e=>parseFloat(getComputedStyle(e).fontSize)>=16)"))
        c.close()
    c, pg = fresh()
    check("nothing saved before a change", saved(pg) is None)
    pg.click("#apply")
    check("apply needs a caller label", "name or initials" in T(pg, "e-apply") and saved(pg) is None)
    pg.fill("#q-guest", "<b>Z</b>"); wait(pg); before = saved(pg)
    double(pg, pg.locator("#apply"), 400); s = saved(pg)
    check("apply moves and adds once", len(s["books"]) == 9 and s["books"][-1]["guest"] == "<b>Z</b>" and pg.locator("#blist b").count() == 0)
    check("apply keeps sample marks", [x["sample"] for x in s["books"]] == [True] * 8 + [False])
    wait(pg); pg.click("#undo")
    check("one undo reverts the whole plan", saved(pg) == before)
    wait(pg); pg.click("[data-act=clearsample]")
    s = saved(pg)
    check("clear sample: all gone, label kept", not s["books"] and not s["rooms"] and s["req"]["guest"] == "<b>Z</b>" and s["req"]["arrive"] == "" and pg.locator("#samplebar").is_hidden())
    wait(pg); pg.click("#undo"); check("undo clear", len(saved(pg)["books"]) == 8)
    c.close()
    # clear keeps user work
    c, pg = fresh()
    addbook(pg, "Mine", "Loft", "2027-02-01", "2027-02-03", "2"); wait(pg); pg.click("[data-act=clearsample]")
    s = saved(pg)
    check("clear keeps my booking and its room", [x["guest"] for x in s["books"]] == ["Mine"] and [r["name"] for r in s["rooms"]] == ["Loft"])
    c.close()
    # sample follows today
    c, pg = fresh(); first = T(pg, "sub"); pg.clock.set_fixed_time(dt.datetime(2027, 1, 5, 9)); pg.reload()
    check("untouched sample follows today", T(pg, "sub") != first and "Jan 8 to Jan 11" in T(pg, "sub"), T(pg, "sub"))
    c.close()
    # regressions: partial request edit, apply then clear, damaged storage
    c, pg = fresh(); pg.fill("#q-people", "1"); pg.fill("#q-guest", "Me")
    pg.clock.set_fixed_time(dt.datetime(2027, 1, 20, 9)); pg.reload()
    lst = T(pg, "blist")
    check("sample still follows after People edit", "M.T.: Loft, Jan 19 to Jan 24" in lst and "Jan 23 to Jan 26" in T(pg, "sub") and "past" not in lst and pg.input_value("#q-people") == "1", (lst, T(pg, "sub")))
    wait(pg); pg.click("[data-act=clearsample]"); q_ = saved(pg)["req"]
    check("clear keeps only changed caller fields", (q_["people"], q_["guest"], q_["nights"], q_["arrive"]) == ("1", "Me", "", ""), q_)
    c.close()
    c, pg = fresh(); addbook(pg, "Mine", "Loft", "2027-01-10", "2027-01-12", "1")
    pg.clock.set_fixed_time(dt.datetime(2026, 12, 31, 9)); pg.reload()
    check("sample shifts, user booking does not", "M.T.: Loft, Dec 30" in T(pg, "blist") and "Jan 10, 2027 to Jan 12, 2027" in T(pg, "blist"), T(pg, "blist"))
    pg.clock.set_fixed_time(dt.datetime(2027, 1, 6, 9)); pg.reload()
    bl = T(pg, "blist")
    check("colliding sample stays and says old", "sample is old" in T(pg, "sampletext") and "M.T.: Loft, Dec 28, 2026" in bl and "Jan 10 to Jan 12" in bl and pg.locator("#damaged").is_hidden(), bl)
    c.close()
    c, pg = fresh(); pg.fill("#q-guest", "Me"); wait(pg); pg.click("#apply"); wait(pg); pg.click("[data-act=clearsample]")
    s = saved(pg)
    check("apply then clear leaves only the caller", [x["guest"] for x in s["books"]] == ["Me"] and len(s["rooms"]) == 1, s["books"])
    c.close()
    c, pg = fresh(init=f"if(!sessionStorage.x){{sessionStorage.x=1;localStorage.setItem('{KEY}','{{oops')}}")
    off = lambda: pg.evaluate("[...document.querySelectorAll('#rsave,#bsave,#q-people,#import,#blist button,#undo')].every(e=>e.disabled)")
    check("damaged blocks editing", off() and "Room saved" not in T(pg, "msg") and pg.locator("[data-act=dlbad]").is_enabled())
    wait(pg); pg.click("[data-act=fresh]"); addroom(pg, "New", "2")
    check("start fresh restores editing", any(r["name"] == "New" for r in saved(pg)["rooms"]))
    c.close()
    # midnight
    c = context(clock=None); pg = c.new_page(); pg.clock.install(time=dt.datetime(2026, 12, 31, 23, 59, 40)); pg.goto(URL)
    pg.fill("#q-arrive", "2026-12-31"); check("today accepted", pg.locator("#e-arrive").text_content() == "")
    pg.clock.run_for(60000); check("past midnight refused", "before today" in T(pg, "e-arrive") and T(pg, "headline") == "No answer yet."); c.close()
    # input validation
    c, pg = fresh()
    for f, vals in (("nights", ["0", "-1", "abc", "1.5", "31", "99999999"]), ("people", ["0", "x", "21", "2.0"])):
        for v in vals:
            keep = pg.input_value("#q-" + f); pg.fill("#q-" + f, v)
            check(f"bad {f} {v}", T(pg, "e-" + f) != "" and T(pg, "headline") == "No answer yet." and pg.locator("#moves li").count() == 0 and pg.locator("#apply").is_hidden() and pg.locator("#grid td.c").count() == 0)
            pg.fill("#q-" + f, keep)
    for v in ("2026-12-28", "1999-12-31", "2101-01-01"):
        pg.fill("#q-arrive", v); check("bad arrive " + v, T(pg, "e-arrive") != "" and pg.locator("#apply").is_hidden(), T(pg, "e-arrive"))
    pg.fill("#q-arrive", "2100-12-30"); pg.fill("#q-nights", "3"); check("end after 2100 refused", "2100" in T(pg, "e-nights"))
    pg.fill("#q-arrive", "2027-03-01"); pg.fill("#q-nights", "30"); pg.fill("#q-people", "20"); pg.reload()
    check("impossible result still saved", pg.input_value("#q-people") == "20" and T(pg, "headline") == "No. It cannot fit.")
    n0 = len(saved(pg)["books"])
    addbook(pg, "Dup", "Loft", "2027-04-01", "2027-04-03", "1"); addbook(pg, "Dup2", "Loft", "2027-04-02", "2027-04-04", "1")
    check("overlap refused", "already has Dup" in T(pg, "e-b-room") and len(saved(pg)["books"]) == n0 + 1)
    wait(pg); pg.fill("#b-arrive", "2027-04-03"); pg.click("#bsave"); check("departure day is free", len(saved(pg)["books"]) == n0 + 2)
    wait(pg); pg.click("#bsave"); check("blank booking errors", T(pg, "e-b-guest") != "" and T(pg, "e-b-arrive") != "")
    addroom(pg, "loft", "2"); check("duplicate room name", "already" in T(pg, "e-r-name"))
    wait(pg); pg.locator("#rlist [data-act=rdel]").nth(3).click()
    check("room with bookings not deleted", "Delete or move them first" in T(pg, "e-rlist") and len(saved(pg)["rooms"]) == 4)
    c.close()
    # double taps on delete
    for gap in (50, 250, 500, 800, 1000):
        c, pg = fresh(); double(pg, pg.locator("#blist [data-act=bdel]").nth(2), gap)
        check(f"double delete {gap}", len(saved(pg)["books"]) == 7); c.close()
    # 20+ undo
    c, pg = fresh()
    names = lambda: sorted(x["guest"] for x in saved(pg)["books"])
    for i in range(4):
        wait(pg); pg.locator("#blist [data-act=bedit]").first.click(); wait(pg); pg.fill("#b-guest", f"N{i}"); pg.click("#bsave")
    for i in range(20): wait(pg); pg.locator("#q-guest").fill(str(i)); pg.locator("#q-need").focus()
    for i in range(24): wait(pg); pg.click("#undo")
    check("24 undos back to start", names() == sorted(["A.K.", "N.D.", "P.L.", "R.S.", "J.D.", "E.V.", "M.T.", "B.W."]) and saved(pg)["req"]["guest"] == "" and pg.locator("#undo").is_disabled(), names())
    c.close()
    # two tabs
    c, a = fresh(); z = open_(c)
    a.fill("#q-nights", "2"); z.wait_for_timeout(200); check("other tab shows change", z.input_value("#q-nights") == "2")
    z.fill("#q-people", "1"); a.wait_for_timeout(200)
    check("no overwrite", saved(a)["req"]["nights"] == "2" and a.input_value("#q-people") == "1"); c.close()
    # export / import
    c, pg = fresh(); addbook(pg, "Year end", "Loft", "2026-12-31", "2027-01-02", "1") 
    addbook(pg, "Year end", "Loft", "2027-02-27", "2027-03-02", "1")
    with pg.expect_download() as d: wait(pg); pg.click("[data-act=export]")
    f = d.value.path(); data = pathlib.Path(f).read_text()
    snap = lambda g: [T(g, i) for i in ("headline", "sub", "extra", "moves", "grid", "blist", "rlist")]
    c2, q = fresh(); q.set_input_files("#import", files=[{"name": "a.json", "mimeType": "application/json", "buffer": data.encode()}])
    wait(q); q.click("[data-act=yes]"); check("round trip identical", snap(q) == snap(pg))
    wait(q); q.click("#undo"); check("import undoable", len(saved(q)["books"]) == 8)
    o = json.loads(data); bads = ["", "nope", "[]", "{}"]
    for mut in (lambda o: o["books"][0].update(room=999), lambda o: o["books"][0].update(people="2"), lambda o: o["books"].append(dict(o["books"][0], id=19)),
                lambda o: o["rooms"].extend([dict(o["rooms"][0], id=i, name=f"x{i}") for i in range(12, 18)]), lambda o: o["books"][-1].update(arrive="1999-01-01")):
        x = json.loads(data); mut(x); bads.append(json.dumps(x))
    for i, bad in enumerate(bads):
        keep = saved(q); q.set_input_files("#import", files=[{"name": "b.json", "mimeType": "application/json", "buffer": bad.encode()}]); q.wait_for_timeout(150)
        check(f"bad import {i}", "Nothing was changed" in T(q, "e-import") and saved(q) == keep)
    c.close(); c2.close()
    # damaged and blocked storage
    c, pg = fresh(init=f"localStorage.setItem('{KEY}','{{oops')")
    check("damaged kept", pg.locator("#damaged").is_visible() and pg.evaluate("k=>localStorage.getItem(k)", KEY) == "{oops"); c.close()
    c, pg = fresh(init="Object.defineProperty(window,'localStorage',{get(){throw new Error('no')}})")
    check("blocked storage works", pg.locator("#storewarn").is_visible() and "move 2" in T(pg, "headline")); c.close()
    # applying random plans keeps a valid diary
    c, pg = fresh(); rng = random.Random(11); done = 0
    while done < 30:
        rooms, books, qq = case(rng, True); res = solve(rooms, books, qq)
        if res["type"] != "move": continue
        done += 1
        st = {"v": 1, "seq": 1000, "rooms": rooms, "books": [{**{k: v for k, v in x.items() if k not in "se"}, "arrive": D(x["s"]).isoformat(), "depart": D(x["e"]).isoformat()} for x in books],
              "req": {"arrive": D(qq["s"]).isoformat(), "nights": str(qq["e"] - qq["s"]), "people": str(qq["people"]), "need": "", "guest": "new"}}
        pg.evaluate(READ if "READ" in dir() else "([k,v])=>{localStorage.setItem(k,v);dispatchEvent(new StorageEvent('storage',{key:k}))}", [KEY, json.dumps(st)])
        wait(pg); pg.click("#apply"); s = saved(pg)
        cells = [(x["room"], d) for x in s["books"] for d in range(dt.date.fromisoformat(x["arrive"]).toordinal(), dt.date.fromisoformat(x["depart"]).toordinal())]
        moved = [x for x, y in zip(s["books"], st["books"]) if x["room"] != y["room"]]
        check(f"apply case {done}", len(s["books"]) == len(books) + 1 and len(set(cells)) == len(cells) and len(moved) == len(res["moves"]) and s["books"][-1]["room"] == res["room"] + 1)
    c.close()
    # limits: more than 60 linked bookings, and a hard search
    c, pg = fresh()
    rooms = [{"id": i + 1, "name": f"R{i+1}", "sleeps": 2, "tag": "", "sample": False} for i in range(8)]
    def put(books, nights):
        st = {"v": 1, "seq": 1000, "rooms": rooms, "books": books, "req": {"arrive": "2027-01-02", "nights": str(nights), "people": "2", "need": "", "guest": ""}}
        t = time.time(); pg.evaluate("([k,v])=>{localStorage.setItem(k,v);dispatchEvent(new StorageEvent('storage',{key:k}))}", [KEY, json.dumps(st)]); return time.time() - t
    mk = lambda i, r, s, e: {"id": 100 + i, "guest": "g", "room": r, "arrive": (dt.date(2027, 1, 1) + dt.timedelta(s)).isoformat(), "depart": (dt.date(2027, 1, 1) + dt.timedelta(e)).isoformat(), "people": 1, "need": "", "lock": False, "here": False, "sample": False}
    # each room takes 3-night stays back to back, offset per room, so every room is blocked but no night is full
    chain = [mk(r * 20 + j, r + 1, r + 3 * j, r + 3 * j + 2) for r in range(8) for j in range(9)]
    t = put(chain, 25); check("over 60 linked is not proven", T(pg, "headline") == "Not proven.", T(pg, "headline"))
    worst = 0; rng = random.Random(3); kinds = {}
    for n in range(60):
        busy = set(); bk = []
        for i in range(400):
            r = rng.randrange(8); s = rng.randrange(0, 20); e = s + rng.randint(1, 5)
            if len(bk) < 60 and not any((r, d) in busy for d in range(s, e)):
                busy |= {(r, d) for d in range(s, e)}; bk.append(mk(i, r + 1, s, e))
        worst = max(worst, put(bk, rng.randint(3, 14))); h = T(pg, "headline").split(",")[0]; kinds[h] = kinds.get(h, 0) + 1
    print("60 dense boards, slowest %.2fs" % worst, kinds)
    check("hard boards answer within 10s", worst < 10)
    c.close()
    # a spent search budget must never read as "no" (budget shrunk in a copy of the page)
    seen = set()
    for lim in range(1, 60):
        c = b.new_context(viewport={"width": 390, "height": 844}); h = HTML.replace("LIMIT=2000000", f"LIMIT={lim}")
        c.route(URL + "*", lambda r, q=None, h=h: r.fulfill(body=h, content_type="text/html")); pg = c.new_page(); pg.clock.set_fixed_time(dt.datetime(2026, 12, 29, 12)); pg.goto(URL)
        head, extra = T(pg, "headline"), T(pg, "extra"); c.close()
        seen.add("unproven" if head == "Not proven." else "notfewest" if "may not be the fewest" in extra else "fewest" if "Fewest moves" in extra else head)
    check("short budget states", seen == {"unproven", "notfewest", "fewest"}, seen)
    b.close()
check("no page errors", not errors, errors[:3])
print("passed", ok, "failed", len(fail)); sys.exit(1 if fail else 0)
