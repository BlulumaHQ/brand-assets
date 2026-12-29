"""40 students, 3 years of sent bills, long names: speed, storage size, printed pages, repeated header."""
import json, pathlib, datetime, sys, re
from playwright.sync_api import sync_playwright
APP = (pathlib.Path(__file__).resolve().parent.parent / "app.html").read_text()
URL = "https://dotted.test/app"
st = dict(v=1, settings=dict(cur="$", mode="advance", studio="S" * 60), families=[], students=[], off=[], marks=[], extras=[], pays=[], bills=[])
for i in range(30):
    st["families"].append(dict(id=f"f{i}", name=f"Family {i} " + "W" * 40, start="2024-01", opening=0))
for i in range(40):
    st["students"].append(dict(id=f"s{i}", fam=f"f{i % 30}", name=f"Student {i} " + "M" * 40, first="2024-01-01", last="", every=1, slots=[dict(id=f"t{i}", wd=i % 7, time="16:00", len=30, **{"from": "", "until": ""})], rates=[{"from": "", "cents": 4000}]))
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); ctx = b.new_context(viewport={"width": 390, "height": 800})
    ctx.route("**/*", lambda r: r.fulfill(body="<!doctype html><meta charset=utf-8><body>" + APP, content_type="text/html") if r.request.url == URL else r.abort())
    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2027, 1, 5, 12))
    eng = APP.split("/*ENGINE-START*/")[1].split("/*ENGINE-END*/")[0]
    pg.goto(URL); pg.evaluate("()=>localStorage.clear()")
    built = pg.evaluate("(a)=>{const E=new Function(a[0]+';return E')();let st=a[1];for(let m='2024-01';m<'2027-01';m=E.addMonth(m,1))for(const f of st.families)E.send(st,f.id,m,m+'-01','b'+f.id+m.replace('-',''));const bad=E.validate(st);localStorage.setItem(E.KEY,JSON.stringify(st));return [bad,st.bills.length,JSON.stringify(st).length]}", [eng, st])
    print("validate:", repr(built[0]), "bills:", built[1], "bytes:", built[2])
    t = pg.evaluate("()=>0"); import time; a = time.time(); pg.reload(); pg.wait_for_selector("#families article"); load = time.time() - a
    print("load seconds %.2f" % load, "width", pg.evaluate("document.documentElement.scrollWidth"))
    a = time.time(); pg.click("#nextM"); print("month change seconds %.2f" % (time.time() - a))
    pg.click("#prevM"); pg.evaluate("()=>{window.print=()=>{}}"); pg.click("#printAll")
    pdf = pg.pdf(format="A4", margin=dict(top="15mm", bottom="15mm", left="15mm", right="15mm")); pages = len(re.findall(rb"/Type\s*/Page\b", pdf))
    print("print-all pages:", pages, "statements:", pg.locator("#print section").count(), "errors:", errs)
    pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/dev/null").write_bytes(pdf)
    # one long statement: the header must repeat on the second page
    one = dict(st, families=st["families"][:1], students=[dict(x, fam="f0") for x in st["students"][:8]], bills=[])
    pg.evaluate("(s)=>localStorage.setItem('dotted-rest:v1',JSON.stringify(s))", one); pg.reload(); pg.wait_for_selector("#families article")
    pg.evaluate("()=>{window.print=()=>{}}"); pg.click("#printAll")
    two = pg.pdf(format="A4", margin=dict(top="15mm", bottom="15mm", left="15mm", right="15mm"))
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(two); f.flush(); text = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True).stdout
    sheets = [x for x in text.split("\f") if x.strip()]
    repeated = len(sheets) >= 2 and all("Family 0" in x.strip().split("\n")[0] for x in sheets)
    print("long statement pages:", len(sheets), "header on each:", repeated)
    # page breaks: a name stays with its first lines, "Amount due" with the lines before it
    broken = []; multi = 0
    for weeks in range(1, 75, 1):
        kids = [dict(st["students"][0], id=f"s{i}", fam="f0", name=f"Kid{i} zz", first="2027-03-01", last="", slots=[dict(st["students"][0]["slots"][0], id=f"t{i}")]) for i in range(1 + weeks // 6)]
        extras = [dict(id=f"x{i}", sid="s0", date="2027-03-02", time="", len=30, cents=100, note="") for i in range(weeks % 45)]
        one = dict(st, students=kids, families=[dict(st["families"][0], start="2027-03")], extras=extras, bills=[], settings=dict(st["settings"], studio=""))
        pg.evaluate("(s)=>localStorage.setItem('dotted-rest:v1',JSON.stringify(s))", one); pg.clock.set_system_time(datetime.datetime(2027, 3, 5, 12)); pg.reload(); pg.wait_for_selector("#families article")
        pg.evaluate("()=>{window.print=()=>{}}"); pg.clock.run_for(800); pg.click("#printAll")
        data = pg.pdf(format="A4", margin=dict(top="15mm", bottom="15mm", left="15mm", right="15mm"))
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            f.write(data); f.flush(); text = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True).stdout
        pp = [[l.strip() for l in x.split("\n") if l.strip()] for x in text.split("\f") if x.strip()]
        multi += len(pp) > 1
        for i, lines in enumerate(pp):
            if i < len(pp) - 1:
                for j, l in enumerate(lines[-2:]):
                    if re.match(r"Kid\d+ zz", l): broken.append((weeks, "name at page end"))
            if any(l.startswith("Amount due") for l in lines) and not any(l.startswith("Previous balance") for l in lines): broken.append((weeks, "amount due alone"))
    print("print break cases: 74, over one page:", multi, "broken:", broken[:6])
    ok = not built[0] and not errs and pages >= 30 and repeated and not broken and multi > 10
    print("PASS" if ok else "FAIL"); b.close(); sys.exit(0 if ok else 1)
