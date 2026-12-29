"""Every status x move x original bill sent/unsent x new month bill sent/unsent (spec section 13).
The app's screen (card, moved-in row, statement, print, CSV) is compared word for word and cent for cent with
reference.py. usage: python3 table_test.py [--write-spec]"""
import sys, json, copy, csv, io, pathlib, datetime, re
from playwright.sync_api import sync_playwright
import reference as R
import diff_test as T

HERE = pathlib.Path(__file__).resolve().parent
APP = (HERE.parent / "app.html").read_text()
SPEC = HERE / "spec.md"
MARK = "## 13. Table of combinations"
URL = "https://dotted.test/app"
KEY = "dotted-rest:v1"
TODAY = "2027-03-31"
money = T.money
ORIG, KEYID, DAY = "2027-02", "s1|2027-02-15|t1", "2027-02-15"
DEST = {"none": "", "same month": "2027-02-17", "earlier month": "2027-01-20", "later month": "2027-03-10", "back": ""}
STATUS = {"lesson": "", "no-show / late cancel (no credit)": "nocredit", "absent with credit": "credit", "teacher cancelled": "teacher"}
OFF, CLOSED = "day off on its date", "day off on the new date"
n_ok = 0
bad = []

def ok(c, what):
    global n_ok
    if c: n_ok += 1
    else:
        bad.append(what)
        if len(bad) <= 25: print("FAIL", what[:700])

def base():
    return dict(v=1, settings=dict(cur="$", mode="advance", studio=""),
        families=[dict(id="f1", name="Lee", start="2027-01", opening=0)],
        students=[dict(id="s1", fam="f1", name="Ava", first="2027-01-04", last="", every=1, slots=[dict(id="t1", wd=1, time="16:00", len=30, **{"from": "", "until": ""})], rates=[{"from": "", "cents": 4000}])],
        off=[], marks=[], extras=[], pays=[], bills=[])

# ---- scenarios: a list of steps. ("send", month) | ("set", status, move) | ("extra",) | ("unextra",)
def apply(st, step):
    if step[0] == "set":
        _, status, move = step
        st["marks"] = []; st["off"] = []
        to = DEST[move]
        code = STATUS.get(status, "")
        if code or to: st["marks"].append(dict(sid="s1", slot="t1", date=DAY, status=code, to=to))
        day = DAY if status == OFF else to if status == CLOSED else ""
        if day: st["off"].append({"id": "o1", "name": "Holiday", "from": day, "to": day})
    elif step[0] == "extra":
        st["extras"].append(dict(id="x1", sid="s1", date="2027-02-16", time="", len=30, cents=3000, note=""))
    elif step[0] == "unextra":
        st["extras"] = []

def new_month(move): return DEST[move][:7] if move in ("earlier month", "later month") else "2027-03"

def plain(status, move, orig_sent, new_sent, when):
    months = sorted(([ORIG] if orig_sent else []) + ([new_month(move)] if new_sent else []))
    sends = [("send", m) for m in months]
    change = [("set", status, move)]
    return change + sends if when == "before" else sends + change

def scenarios():
    rows = []
    combos = [(s, m) for s in list(STATUS) + [OFF] for m in ("none", "same month", "earlier month", "later month")]
    combos += [(CLOSED, m) for m in ("same month", "earlier month", "later month")]
    for status, move in combos:
        for orig_sent in (False, True):
            for new_sent in (False, True):
                for when in (("before",) if not (orig_sent or new_sent) else ("before", "after")):
                    rows.append(dict(status=status, move=move, orig=orig_sent, new=new_sent, when=when, steps=plain(status, move, orig_sent, new_sent, when)))
    # one more bill after the change, moved twice, changed again after sending, extra (make-up) lessons
    more = []
    for r in rows:
        if r["when"] == "after": more.append(dict(r, when="after, then the next bill sent", steps=r["steps"] + [("send", "next")]))
    for status in STATUS:
        for first, second in (("later month", "earlier month"), ("later month", "same month"), ("later month", "back"), ("earlier month", "later month"), ("same month", "later month")):
            for orig_sent in (False, True):
                steps = [("set", "lesson", first)] + ([("send", ORIG)] if orig_sent else []) + [("set", status, second)]
                move = f"twice: {first}, then {second}"
                more.append(dict(status=status, move=move, orig=orig_sent, new=False, when="second move after sending" if orig_sent else "before", steps=steps))
                if orig_sent: more.append(dict(status=status, move=move, orig=True, new=True, when="second move after sending, then the next bill sent", steps=steps + [("send", "next")]))
    for status in ("teacher cancelled", "absent with credit"):
        for move in ("none", "earlier month", "later month"):
            steps = [("set", "lesson", move), ("send", ORIG), ("set", status, move), ("send", "next"), ("set", "lesson", move)]
            more.append(dict(status="lesson", move=move, orig=True, new=False, when=f"sent, {status}, next bill sent, back to lesson", steps=steps))
            more.append(dict(status="lesson", move=move, orig=True, new=True, when=f"sent, {status}, next bill sent, back to lesson, next bill sent", steps=steps + [("send", "next")]))
    for name, steps in (("not sent", [("extra",)]), ("sent", [("extra",), ("send", ORIG)]), ("sent then removed", [("extra",), ("send", ORIG), ("unextra",)]),
                        ("sent, removed, next bill sent", [("extra",), ("send", ORIG), ("unextra",), ("send", "next")])):
        more.append(dict(status="extra (make-up) lesson: " + name, move="none", orig="sent" in name and name != "not sent", new=False, when="-", steps=steps))
    return rows + more

def next_after(st):
    bills = R.bills_of(st, "f1")
    return R.next_month(bills[-1]["month"]) if bills else ORIG

def build_ref(sc):
    st = base()
    for i, step in enumerate(sc["steps"]):
        if step[0] == "send":
            m = next_after(st) if step[1] == "next" else step[1]
            R.send(st, "f1", m, TODAY, f"b{i}")
            b = st["bills"][-1]; b.update(mode="advance", studio="", cur="$")
            b["snap"]["name"] = "Lee"
        else: apply(st, step)
    return st

def expected(st):
    """everything the reference says about one state"""
    out = {}
    for m in ("2027-01", "2027-02", "2027-03", "2027-04"):
        status, s = R.view(st, "f1", m)
        sent = status == "sent"
        x = dict(live=None, told=[], status=status, due=None, lines=[], words=[], changes=[], moved=[], skipped="")
        if status in ("sent", "skipped"):
            now = R.month_lessons(st, st["families"][0], m)
            x["live"] = sorted(R.kind_text(e, R.on_sent_bill(st, "f1", e["k"])[0] > 0) for e in now)
        for e in R.moved_into(st, "f1", m):
            tag, detail = R.moved_tag(st, "f1", e, money)
            x["told"].append("This lesson: " + tag + (". " + detail if detail else "") + ".")
        if status == "skipped": x["skipped"] = R.skipped_text(st, "f1", m)
        x["moved"] = [R.moved_line(st, "f1", e, money) for e in R.moved_into(st, "f1", m)]
        if s:
            x["due"] = s["due"]
            x["lines"] = [R.statement_line(e, sent, money) for e in s["entries"]]
            x["words"] = [R.kind_text(e, sent) for e in s["entries"]]
            x["changes"] = [(R.why_text(a, money, sent), a["delta"]) for a in s["adj"]]
        out[m] = x
    return out

# ---- the table in the spec
def table_rows(scs):
    out = ["| # | status | move | original bill | new month bill | status set | February lesson line (as sent, if February was sent) | row in the month moved to | Feb / new month due |", "|--|--|--|--|--|--|--|--|--|"]
    for i, sc in enumerate(scs):
        st = build_ref(sc); exp = expected(st)
        fam = st["families"][0]
        key = "x|x1" if sc["status"].startswith("extra") else KEYID
        e = [e for e in R.month_lessons(st, fam, ORIG) if e["k"] == key]
        status, s = R.view(st, "f1", ORIG)
        if status == "sent": e = [z for z in s["entries"] if z["k"] == key]
        word = "removed" if not e else f'{R.kind_text(e[0], status == "sent")}; {money(e[0]["charge"] - e[0]["credit"])}'
        moved = [z for m in exp for z in exp[m]["moved"]]
        row = " / ".join(moved[0].split("\n")[2:]) if moved else "-"
        nm = next((e2[:7] for e2 in [next((x["to"] for x in st["marks"]), "")] if e2 and e2[:7] != ORIG), "2027-03")
        due = " / ".join("-" if exp[m]["due"] is None else money(exp[m]["due"]) for m in (ORIG, nm))
        out.append(f'| {i + 1} | {sc["status"]} | {sc["move"]} | {"sent" if sc["orig"] else "not sent"} | {"sent" if sc["new"] else "not sent"} | {sc["when"]} | {word} | {row} | {due} |')
    return "\n".join(out)

INTRO = """
Generated by `python3 table_test.py --write-spec` from reference.py (sections 1-11). table_test.py checks that it is
current and compares the app's screen with the reference for every row. Lesson under test: Mon 15 Feb 2027, $40
(extra lesson: 16 Feb, $30); family billed from January 2027. "Earlier / same / later month" = moved to 20 Jan /
17 Feb / 10 Mar. "New month" is the month moved to; for a lesson not moved out of February it is March. "Status set
before" = before the bills were sent, "after" = after. "Late cancel by the student" and "no-show" are the app's
"absent, no credit" or "absent, credit"; a make-up lesson is a moved lesson or an extra lesson.

"""

def main():
    scs = scenarios()
    table = MARK + "\n" + INTRO + table_rows(scs) + "\n"
    head = SPEC.read_text().split("\n" + MARK)[0]
    if "--write-spec" in sys.argv:
        SPEC.write_text(head + "\n" + table)
    ok(SPEC.read_text() == head + "\n" + table, "spec.md table is current")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        ctx.route("**/*", lambda r: r.fulfill(body="<!doctype html><meta charset=utf-8><body>" + APP, content_type="text/html") if r.request.url == URL else r.abort())
        pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.clock.install(time=datetime.datetime.fromisoformat(TODAY + "T12:00:00"))
        pg.goto(URL)
        eng = APP.split("/*ENGINE-START*/")[1].split("/*ENGINE-END*/")[0]
        send = pg.evaluate  # sends go through the app's own engine
        shown = moved_rows = 0
        seen = set()
        for i, sc in enumerate(scs):
            label = f'row {i + 1} {sc["status"]} / {sc["move"]} / orig {sc["orig"]} new {sc["new"]} / {sc["when"]}'
            ref = build_ref(sc)
            st = base()
            for j, step in enumerate(sc["steps"]):
                if step[0] == "send":
                    m = next_after(st) if step[1] == "next" else step[1]
                    st = send("([c,s,m,t,i])=>new Function(c+';return E')().send(s,'f1',m,t,i)", [eng, st, m, TODAY, f"b{j}"])
                else: apply(st, step)
            ok([T.norm(z["snap"]) for z in st["bills"]] == [T.norm(z["snap"]) for z in ref["bills"]], label + " sent snapshots")
            sig = json.dumps(st, sort_keys=True)
            if sig in seen: continue  # the same saved data was already read on screen
            seen.add(sig)
            exp = expected(ref)
            pg.evaluate(f"(s)=>localStorage.setItem('{KEY}',s)", json.dumps(st)); pg.reload(); pg.clock.run_for(800)
            ok(pg.is_hidden("#corrupt"), label + " loads")
            while pg.inner_text("#monthName") != "January 2027": pg.click("#prevM")
            for m, x in exp.items():
                if m != "2027-01": pg.click("#nextM")
                w = f"{label} [{m}]"
                card = pg.locator("#families article")
                got_moved = card.locator("button[data-moved]").all_inner_texts()
                ok(got_moved == x["moved"], f"{w} moved row {got_moved} want {x['moved']}")
                for text in got_moved:
                    moved_rows += 1
                    tag = text.split("\n")[-1]
                    if tag.startswith("billed in"):  # checked against the saved bills themselves, not the reference
                        month = tag[len("billed in "):]
                        holds = [z for z in st["bills"] if R.month_title(z["month"]) == month and (any(e["k"] == KEYID and e["charge"] - e["credit"] > 0 for e in z["snap"]["entries"]) or any(a["k"] == KEYID and a["delta"] > 0 for a in z["snap"]["adj"]))]
                        ok(bool(holds), f"{w} says {tag} without such a bill")
                        ok(not any(mk["status"] in ("credit", "teacher") for mk in st["marks"]), f"{w} says {tag} for an uncharged lesson")
                for k, told in enumerate(x["told"]):  # the lesson dialog says the same as the row
                    pg.clock.run_for(800); card.locator("button[data-moved]").nth(k).click(); box = pg.inner_text("#dlg"); pg.click("#dlg [data-close]"); pg.clock.run_for(800)
                    ok(told in box, f"{w} dialog {box!r} want {told!r}")
                if x["live"] is not None and card.locator("details[data-d$='-live'], details[data-d$='-skip']").count():
                    live = card.locator("details[data-d$='-live'] .lesson span .mute, details[data-d$='-skip'] .lesson span .mute").all_text_contents()
                    ok(sorted(live) == x["live"], f"{w} live words {live} want {x['live']}")
                if x["skipped"]: ok(card.locator("p.mute").first.inner_text() == x["skipped"], f"{w} skipped text {card.locator('p.mute').first.inner_text()!r} want {x['skipped']!r}")
                if x["due"] is None:
                    ok(card.locator("[data-due]").count() == 0, w + " no amount"); continue
                shown += 1
                ok(card.locator("[data-due]").inner_text() == money(x["due"]), f"{w} due {card.locator('[data-due]').inner_text()} {money(x['due'])}")
                sel = "details[data-d$='-sent'] .lesson" if x["status"] == "sent" else ".lesson:not([data-moved])"
                words = card.locator(sel + " span .mute").all_text_contents()
                ok(sorted(words) == sorted(x["words"]), f"{w} card words {words} want {x['words']}")
                changes = [f"{t}: " for t, _ in x["changes"]]
                rows = card.locator("table.sum tr:not([data-row])").all_inner_texts()
                ok(len(rows) == len(x["changes"]) and all(t in r and money(d) in r for r, (t, d) in zip(rows, x["changes"])), f"{w} change rows {rows} want {x['changes']}")
                pg.clock.run_for(800); card.locator("[data-act=statement]").click(); stmt = pg.inner_text("#stmt"); pg.click("#dlg [data-close]"); pg.clock.run_for(800)
                pg.evaluate("()=>{window.print=()=>{}}"); card.locator("[data-act=print]").click(); printed = pg.locator("#print td").all_text_contents()
                with pg.expect_download() as d: pg.click("#csvBtn")
                rows = list(csv.reader(io.StringIO(pathlib.Path(d.value.path()).read_text(encoding="utf-8-sig"))))[1:]
                for where, lines in (("statement", stmt.split("\n")), ("print", printed)):
                    got = [l for l in lines if re.match(r"  \w{3} \d+ \w{3} \d{4}( \d\d:\d\d)?  ", l)]
                    ok([l for l in got if not re.match(r"  \w{3} \d+ \w{3} \d{4}: ", l)] == x["lines"], f"{w} {where} lines {got} want {x['lines']}")
                    for t, delta in x["changes"]: ok(any(l.endswith(f"Ava, {t}: {money(delta)}") for l in lines), f"{w} {where} change {t}")
                ok([r[6] for r in rows if r[3] == "Lesson"] == x["words"], f"{w} csv words {[r[6] for r in rows if r[3] == 'Lesson']} want {x['words']}")
                ok([(r[6], round(float(r[7]) * 100)) for r in rows if r[3] == "Change"] == x["changes"], f"{w} csv changes")
                ok([round(float(r[7]) * 100) for r in rows if r[3] == "Amount due"] == [x["due"]], f"{w} csv due")
        ok(not errs, str(errs))
        b.close()
    print(f"{len(scs)} table rows, {len(seen)} different saved states on screen, {shown} bills read, {moved_rows} moved-in rows read")
    print(f"{n_ok} table checks passed, {len(bad)} failed")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
