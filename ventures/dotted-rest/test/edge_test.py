"""Hand-picked edge cases: expected values written by hand, checked against reference.py AND the app engine."""
import copy, sys
from playwright.sync_api import sync_playwright
import reference as R
import diff_test as T

def studio(first="2027-01-04", wd=1, every=1, start=None, rate=4000, **kw):
    return dict(v=1, settings=dict(cur="$", mode="advance", studio=""), families=[dict(id="f", name="F", start=start or first[:7], opening=0)],
        students=[dict(id="s", fam="f", name="A", first=first, last=kw.get("last", ""), every=every, slots=[dict(id="t", wd=wd, time="", len=30, **{"from": "", "until": ""})], rates=[{"from": "", "cents": rate}] + kw.get("rates", []))],
        off=kw.get("off", []), marks=kw.get("marks", []), extras=kw.get("extras", []), pays=kw.get("pays", []), bills=[])
def off(a, b=None): return {"id": "o", "name": "x", "from": a, "to": b or a}
def mark(d, status="", to=""): return dict(sid="s", slot="t", date=d, status=status, to=to)

# name, studio, month, expected (dates, lessons, credits, due)
CASES = [
    ("leap day is a lesson", studio("2028-02-01", wd=2), "2028-02", (5, 20000, 0, 20000)),
    ("no 29 Feb in 2027", studio("2027-02-01", wd=1), "2027-02", (4, 16000, 0, 16000)),
    ("every other week, first month", studio(every=2), "2027-01", (2, 8000, 0, 8000)),
    ("first lesson mid-week: blocks count from it", studio("2027-01-06", wd=1, every=2, start="2027-01"), "2027-01", (2, 8000, 0, 8000)),
    ("last lesson date is included", studio(last="2027-01-18"), "2027-01", (3, 12000, 0, 12000)),
    ("rate from the lesson's own date", studio(rates=[{"from": "2027-01-18", "cents": 5000}]), "2027-01", (4, 18000, 0, 18000)),
    ("moved off a day off is billed", studio(off=[off("2027-01-11")], marks=[mark("2027-01-11", to="2027-01-12")]), "2027-01", (4, 16000, 0, 16000)),
    ("moved onto a day off is still billed", studio(off=[off("2027-01-12")], marks=[mark("2027-01-11", to="2027-01-12")]), "2027-01", (4, 16000, 0, 16000)),
    ("day off limited to other students", studio(off=[dict(off("2027-01-11"), only=["zz"])]), "2027-01", (4, 16000, 0, 16000)),
    ("day off limited to this student", studio(off=[dict(off("2027-01-11"), only=["s"])]), "2027-01", (4, 12000, 0, 12000)),
    ("moved to next month stays on this bill", studio(marks=[mark("2027-01-25", to="2027-02-10")]), "2027-01", (4, 16000, 0, 16000)),
    ("day off beats absent credit", studio(off=[off("2027-01-04")], marks=[mark("2027-01-04", "credit")]), "2027-01", (4, 12000, 0, 12000)),
    ("teacher cancel and credit", studio(marks=[mark("2027-01-04", "teacher"), mark("2027-01-11", "credit"), mark("2027-01-18", "nocredit")]), "2027-01", (4, 12000, 4000, 8000)),
    ("extra on a day off is billed", studio(off=[off("2027-01-01", "2027-01-31")], extras=[dict(id="x", sid="s", date="2027-01-09", time="", len=30, cents=1234, note="")]), "2027-01", (5, 1234, 0, 1234)),
    ("overpaid carries credit", studio(pays=[dict(id="p", fam="f", date="2027-01-02", cents=20000, note="")]), "2027-01", (4, 16000, 0, -4000)),
    ("year end", studio("2026-12-07"), "2027-01", (4, 16000, 0, 32000)),
    ("last month of the range", studio("2100-12-06"), "2100-12", (4, 16000, 0, 16000)),
]
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); page = b.new_page(); page.set_content("<p>x</p>"); page.add_script_tag(content=T.JS)
    for name, st, month, want in CASES:
        ref = R.view(st, "f", month)[1]
        app = page.evaluate("([s,m])=>q(s,m)", [st, month])
        a = app["fam"]["f"]["snap"]
        for who, s in (("ref", ref), ("app", a)):
            got = (len(s["entries"]), s["lessons"], s["credits"], s["due"])
            if got != want or app["valid"]: bad += 1; print("FAIL", name, who, got, want, app["valid"])
    b.close()
print(f"{len(CASES)} edge cases, {bad} failures"); sys.exit(1 if bad else 0)
