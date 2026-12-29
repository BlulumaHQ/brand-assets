"""Printed sheets keep every name whole; plus the review fixes. Run: python3 test/review_test.py"""
import json, os, pathlib, re, subprocess, sys, tempfile
exec((pathlib.Path(__file__).resolve().parent / "report_tabs_test.py").read_text().split("    # ---------- 1.")[0].replace("with sync_playwright() as p:", "p = sync_playwright().start()\nif True:"))

LONG = "Q" * 39 + "Z"                      # 40 characters, no space
WIDE = "Maximiliana Hernandez-Worthington Junior"[:40]
PROP = "Candelabra" * 5 + "Endmarkers"     # 60 characters, no space
sh = S([P("p1", PROP, [E("a", "s0", "L", "L"), E("b", "s1", "R", "R")], note="n" * 200, per=2, stock=1, **{"from": "F" * 59 + "Z", "due": "2027-02-01"}),
        P("p2", "Cane", [E("c", "s0", "A:" + LONG, "R"), E("d", "s1", "L", "A:" + WIDE)]),
        P("p3", "Hat", [E("e", "s0", "L", "L"), E("f", "s1", "R", "R")]), P("p4", "Fan", [E("g", "s0", "L", "L"), E("h", "s1", "R", "R")])])
sh["assign"] = {"p1|1|L>R|b": LONG, "p3|1|L>R|f": "Maria Hernandez", "p2|1|R>L|d": WIDE}
NEED = {"preset": [PROP, LONG], "run": [PROP, LONG, WIDE, "Maria Hernandez"], "reset": [PROP, LONG, WIDE], "buy": [PROP, "F" * 59 + "Z"]}
squash = lambda s: re.sub(r"\s+", "", s)
pg = one(state(sh), w=1440, h=900)
for v, names in NEED.items():
    pg.evaluate("v=>document.body.setAttribute('data-print',v)", v)
    for fmt in ("Letter", "A4"):
        out = pathlib.Path(tempfile.mkdtemp()) / "s.pdf"
        pg.evaluate("v=>document.body.setAttribute('data-print',v)", v)
        pg.pdf(path=str(out), format=fmt, margin={k: "0.4in" for k in ("top", "bottom", "left", "right")})
        text = squash(subprocess.run(["pdftotext", "-raw", str(out), "-"], capture_output=True, text=True, check=True).stdout)
        for n in names: check(f"{v} {fmt} prints {n[:20]} whole", squash(n) in text, n)
    pg.emulate_media(media="print"); pg.evaluate("v=>document.body.setAttribute('data-print',v)", v)
    # text clipped by a box is still in the PDF text, so also measure at the printable width of each paper
    for fmt, px in (("Letter", 739), ("A4", 717)):
        pg.set_viewport_size({"width": px, "height": 900})
        cut = pg.evaluate("v=>[...document.querySelectorAll('#v-'+v+' *')].filter(e=>e.getClientRects().length&&((e.tagName==='INPUT'&&e.type!=='checkbox'&&e.scrollWidth>e.clientWidth)||e.getBoundingClientRect().right>innerWidth+1)).map(e=>e.value||e.textContent.slice(0,30))", v)
        check(f"{v} {fmt} nothing clipped or off the page", not cut, cut[:3])
    pg.set_viewport_size({"width": 1440, "height": 900})
    bad = pg.evaluate("()=>[...document.querySelectorAll('main section input:not([type=checkbox])')].filter(e=>e.getClientRects().length).length")
    check(f"{v} prints no input boxes", bad == 0, bad)
    if v == "run":
        check("a blank line only where nobody is named", pg.evaluate("()=>[...document.querySelectorAll('#v-run tr.move')].every(r=>!!r.querySelector('.wholine')!==!!r.querySelector('[data-who]').value)"))
    pg.emulate_media(media="null")
pg.evaluate("document.body.removeAttribute('data-print')"); tab(pg, "run")
for w in (390, 700, 1440):
    pg.set_viewport_size({"width": w, "height": 900})
    cut = pg.evaluate("""()=>[...document.querySelectorAll('#v-run [data-who]')].filter(i=>{if(!i.value||i.scrollWidth<=i.clientWidth)return false;const f=i.closest('td').querySelector('.whofull');
      return !(f&&f.getClientRects().length&&f.textContent===i.value&&f.scrollWidth<=f.clientWidth+1)}).map(i=>i.value)""")
    check(f"no who name is cut on screen @{w}", not cut, cut)
    sw = pg.evaluate("document.documentElement.scrollWidth"); check(f"no sideways scroll @{w}", sw <= w, sw)
pg.context.close()

# phone: who it is for, on one line
pg = one(state(two_props()))
x = pg.locator("header p.phone")
check("phone subtitle says who it is for", x.count() == 1 and x.is_visible() and "props heads at community and high-school theatres" in x.inner_text())
if x.count(): check("phone subtitle is one line", x.bounding_box()["height"] < 24, x.bounding_box())
pg.set_viewport_size({"width": 1440, "height": 900}); check("no second subtitle on a wide screen", x.count() == 1 and not x.is_visible()); pg.context.close()

# props and items that are in no scene
pg = one(state(S([P("p1", "Lamp", []), P("p2", "Cup", [E("a", "s0", "L", "L")], qty=3), P("p3", "Pen", [E("b", "s0", "L", "L")])])))
t = pg.locator("#v-check").inner_text()
check("unscheduled prop and part-scheduled quantity are listed", "Lamp: not in any scene" in t and "Cup: 1 of 3 in a scene" in t and "Pen" not in t, t)
check("they are not counted as problems", "0 problems" in pg.text_content("#summary")); pg.context.close()

# double tap on Save must not reach the button under the form
for w, h in ((390, 844), (390, 667)):
    pg = one(state(two_props()), w=w, h=h); tab(pg, "props")
    pg.click("[data-act=editprop][data-id=p1]"); wait(pg)
    s = pg.locator("#d-prop button[type=submit]"); s.scroll_into_view_if_needed(); bx = s.bounding_box()
    cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
    # put a button that opens a form right under Save
    pg.evaluate("([x,y])=>{const b=document.querySelector('[data-act=addprop]');b.style.cssText='position:fixed;left:'+(x-40)+'px;top:'+(y-22)+'px;width:80px;height:44px'}", [cx, cy])
    pg.mouse.click(cx, cy)
    pg.evaluate("([x,y])=>{const b=document.querySelector('[data-act=addprop]');b.style.cssText='position:fixed;left:'+(x-40)+'px;top:'+(y-22)+'px;width:80px;height:44px'}", [cx, cy])
    pg.mouse.click(cx, cy)
    check(f"second tap on Save opens nothing {w}x{h}", not pg.locator("dialog[open]").count())
    wait(pg); pg.mouse.click(cx, cy); check(f"a later tap still works {w}x{h}", pg.is_visible("#d-prop")); pg.context.close()

check("no script errors", not errors, errors[:3])
b.close(); p.stop()
print(f"review checks: {passed + len(failed)}, failures: {len(failed)}")
sys.exit(1 if failed else 0)
