#!/usr/bin/env python3
"""Brute-force solver written from spec.md, compared with the app's screen on random cases.
Method: try every subset of movable bookings of size 0,1,2.. with every reassignment; occupancy is a set of (room, night)."""
import datetime as dt, itertools, json, pathlib, random, sys
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><body>" + (ROOT / "app.html").read_text()
KEY, TODAY = "blue-room-moves.v1", dt.date(2026, 12, 29)
D = lambda n: TODAY + dt.timedelta(n)
def fd(n): d = D(n); return d.strftime("%b ") + str(d.day) + (f", {d.year}" if d.year != TODAY.year else "")
def pl(n, w): return f"{n} {w}" + ("" if n == 1 else "s")
def suit(r, p, need): return r["sleeps"] >= p and (not need.strip() or r["tag"].strip().lower() == need.strip().lower())

def case(rng, dense=False):
    nr = rng.randint(3, 5) if dense else rng.randint(1, 5)
    rooms = [{"id": i + 1, "name": f"R{i+1}", "sleeps": rng.choice([1, 2, 2, 3, 4, 4]), "tag": rng.choice(["", "", "", "Tub"]), "sample": False} for i in range(nr)]
    books, busy = [], set()
    rs = rng.choice([0, 1, 2, 3, 3, 5]); ln = rng.randint(1, 5); p = rng.choice([1, 1, 2, 2, 3, 5]); need = rng.choice([""] * 7 + ["tub "])
    if dense: ln, p, need = rng.randint(2, 5), rng.choice([1, 2]), ""
    for _ in range(80 if dense else rng.randint(0, 40)):
        if len(books) >= (10 if dense else rng.choice([6, 8, 9])): break
        r = rng.randrange(nr); s = rng.randint(rs - 3, rs + ln + 2) if dense else rng.randint(-3, rs + ln + 3); e = s + rng.randint(1, 4)
        if any((r, d) in busy for d in range(s, e)): continue
        busy |= {(r, d) for d in range(s, e)}
        books.append({"id": 100 + len(books), "guest": f"{chr(65+len(books))}x", "room": r + 1, "s": s, "e": e,
                      "people": rng.choice([1, 1, 2, 2, 3]), "need": rng.choice([""] * 12 + ["tub"]),
                      "lock": rng.random() < (.04 if dense else .08), "here": rng.random() < .2, "sample": False})
    return rooms, books, {"s": rs, "e": rs + ln, "people": p, "need": need}

def solve(rooms, books, q):
    R = range(len(rooms)); nights = range(q["s"], q["e"])
    act = [i for i, b in enumerate(books) if b["e"] > 0]
    fixed = [i for i in act if books[i]["lock"] or books[i]["s"] < 0 or (books[i]["s"] == 0 and books[i]["here"])]
    mv = sorted([i for i in act if i not in fixed], key=lambda i: (books[i]["s"], books[i]["e"], i))
    cur = [b["room"] - 1 for b in books]
    allowed = {i: [k for k in R if k == cur[i] or suit(rooms[k], books[i]["people"], books[i]["need"])] for i in act}
    cr = [k for k in R if suit(rooms[k], q["people"], q["need"])]
    if not cr: return {"type": "noroom"}
    full = []
    for d in nights:
        on = [i for i in act if books[i]["s"] <= d < books[i]["e"]]
        if not any(all((p[j] in ([cur[i]] if i in fixed else allowed[i])) for j, i in enumerate(on)) and p[-1] in cr
                   for p in itertools.permutations(R, len(on) + 1)): full.append(d)
    if full: return {"type": "full", "nights": full}
    free = [k for k in cr if not any(cur[i] == k and books[i]["s"] < q["e"] and q["s"] < books[i]["e"] for i in act)]
    if free: return {"type": "direct", "room": free[0], "also": free[1:], "moves": []}
    span = {i: range(books[i]["s"], books[i]["e"]) for i in act}
    for k in range(1, len(mv) + 1):
        found = []
        for sub in itertools.combinations(mv, k):
            rest = set(); ok = True
            for i in act:
                if i in sub: continue
                rest |= {(cur[i], d) for d in span[i]}
            opts = [[r for r in allowed[i] if r != cur[i] and not any((r, d) in rest for d in span[i])] for i in sub]
            callers = [c for c in cr if not any((c, d) in rest for d in nights)]
            if not callers or not all(opts): continue
            for pick in itertools.product(*opts):
                occ = set(); good = True
                for i, r in zip(sub, pick):
                    cells = {(r, d) for d in span[i]}
                    if cells & occ: good = False; break
                    occ |= cells
                if not good: continue
                for c in callers:
                    if any((c, d) in occ for d in nights): continue
                    to = dict(zip(sub, pick))
                    key = (sum(len(span[i]) for i in sub), c, [to.get(i, cur[i]) for i in mv])
                    found.append((key, c, [(i, cur[i], to[i]) for i in mv if i in to]))
        if found:
            _, c, moves = min(found, key=lambda x: x[0])
            return {"type": "move", "room": c, "moves": moves}
    return {"type": "stay"}

def screen(rooms, books, q, res):
    nm = lambda k: rooms[k]["name"]
    n, p, need = q["e"] - q["s"], q["people"], q["need"].strip()
    who = f"{fd(q['s'])} to {fd(q['e'])}, {pl(n,'night')}, {'1 person' if p == 1 else str(p)+' people'}" + (f", needs {need}" if need else "") + "."
    moves, extra, t = [], "", res["type"]
    if t == "direct":
        head = f"Yes. {nm(res['room'])} is free, no moves."
        if res["also"]: extra = "Also free: " + ", ".join(map(nm, res["also"])) + "."
    elif t == "move":
        head = f"Yes, in {nm(res['room'])}, if you move {pl(len(res['moves']),'booking')}."
        moves = [f"Move {books[i]['guest']} ({fd(books[i]['s'])} to {fd(books[i]['e'])}) from {nm(a)} to {nm(b)}." for i, a, b in res["moves"]]
        extra = "Fewest moves possible. Ask each guest first."
    else:
        head = "No. It cannot fit."
        if t == "noroom": extra = f"No room sleeps {p}" + (f" with the tag {need}" if need else "") + "."
        elif t == "full": extra = "No suitable room can be freed, even by moving guests, on: " + "; ".join(map(fd, res["nights"])) + "."
        else: extra = "No single night is full, but no arrangement keeps every guest in one room for the whole stay without moving someone who must stay put."
    start = max(0, q["s"] - 2); moving = {i for i, _, _ in res.get("moves", [])}
    grid = [["Room"] + [str(D(start + j).day) for j in range(14)]]
    for k, r in enumerate(rooms):
        row = [r["name"]]
        for j in range(14):
            d = start + j; txt = ""; cls = []
            for i, b in enumerate(books):
                if b["room"] - 1 != k or not b["s"] <= d < b["e"]: continue
                txt = b["guest"][:2]
                cls.append("m" if i in moving else "f" if (b["lock"] or b["s"] < 0 or (b["s"] == 0 and b["here"])) else "b")
                if d == b["s"]: cls.append("s")
            if res.get("room") == k and q["s"] <= d < q["e"]:
                if "m" not in cls: cls, txt = ["c"], "+"
                else: txt += "+"
            row.append(txt + "|" + " ".join(cls))
        grid.append(row)
    return {"head": head, "sub": who, "moves": moves, "extra": extra, "range": f"{fd(start)} to {fd(start+13)}", "grid": grid,
            "apply": t in ("direct", "move")}

READ = """([k,v])=>{localStorage.setItem(k,v);dispatchEvent(new StorageEvent('storage',{key:k}));
const t=i=>document.getElementById(i).textContent;
return {head:t('headline'),sub:t('sub'),moves:[...document.querySelectorAll('#moves li')].map(x=>x.textContent),extra:t('extra'),range:t('range'),
grid:[...document.querySelectorAll('#grid tr')].map((tr,r)=>[...tr.children].map((c,i)=>r&&i?c.textContent+'|'+c.className:c.textContent)),
apply:!document.getElementById('apply').hidden,
list:[...document.querySelectorAll('#blist p, #rlist p')].map(x=>x.textContent)}}"""

def main(N):
    rng = random.Random(7); tally = {}; bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"]); c = b.new_context(viewport={"width": 390, "height": 844})
        c.route("http://app.test/*", lambda r: r.fulfill(body=HTML, content_type="text/html; charset=utf-8"))
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.clock.set_fixed_time(dt.datetime(2026, 12, 29, 12)); pg.goto("http://app.test/")
        for n in range(N):
            if n % 2:
                for _ in range(60):
                    rooms, books, q = case(rng, True); res = solve(rooms, books, q)
                    if res["type"] in ("move", "stay"): break
            else: rooms, books, q = case(rng)
            st = {"v": 1, "seq": 1000, "rooms": rooms, "books": [{**{k: v for k, v in x.items() if k not in "se"}, "arrive": D(x["s"]).isoformat(), "depart": D(x["e"]).isoformat()} for x in books],
                  "req": {"arrive": D(q["s"]).isoformat(), "nights": str(q["e"] - q["s"]), "people": str(q["people"]), "need": q["need"], "guest": str(n)}}
            res = solve(rooms, books, q); want = screen(rooms, books, q, res)
            got = pg.evaluate(READ, [KEY, json.dumps(st)]); lst = got.pop("list")
            key = res["type"] + (str(len(res["moves"])) if res["type"] == "move" else ""); tally[key] = tally.get(key, 0) + 1
            wl = []
            for x in sorted(books, key=lambda x: (x["s"], x["room"])):
                r = rooms[x["room"] - 1]; f = []
                if x["e"] <= 0: f.append("past")
                elif x["s"] < 0 or (x["s"] == 0 and x["here"]): f.append("already arrived")
                if x["lock"]: f.append("do not move")
                if not suit(r, x["people"], x["need"]): f.append("room does not match")
                wl.append(f"{x['guest']}: {r['name']}, {fd(x['s'])} to {fd(x['e'])}, {x['people']}{' person' if x['people']==1 else ' people'}" + (f", needs {x['need']}" if x["need"] else "") + (f" ({', '.join(f)})" if f else ""))
            if not books: wl = ["No bookings yet."]
            wl += [f"{r['name']}: sleeps {r['sleeps']}" + (f", {r['tag']}" if r["tag"] else "") for r in rooms]
            if got != want or lst != wl:
                bad += 1
                if bad < 4: print("DIFF", n, json.dumps(st), "\nwant", want, wl, "\ngot ", got, lst)
        b.close()
    print("cases", N, "mismatches", bad, "page errors", len(errs), "types", dict(sorted(tally.items())))
    sys.exit(1 if bad or errs else 0)
main(int(sys.argv[1]) if len(sys.argv) > 1 else 2500)
