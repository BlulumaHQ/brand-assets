#!/usr/bin/env python3
"""Second implementation of test/spec.md, written the slow way (numbers are spelled out, time is walked
word by word with fractions), compared with the engine cut out of app.html (node) and with the screen (chromium)."""
import json, math, pathlib, random, re, subprocess, sys, unicodedata
from fractions import Fraction as F
ROOT = pathlib.Path(__file__).resolve().parent.parent

# ---------- words ----------
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
def say(n):
    if n < 20: return [ONES[n]]
    if n < 100: return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    for size, name in ((10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= size:
            return say(n // size) + [name] + (say(n % size) if n % size else [])
def whole(d):
    if len(d) > 12 or (len(d) > 1 and d[0] == "0"): return list(d)
    return say(int(d))
NUM = re.compile(r"^(?P<s1>[~+\-]?)(?P<c>[$€£¥]?)(?P<s2>[~+\-]?)(?P<i>[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?P<d>\.[0-9]+)?(?P<x>bn|k|m|b|t|x)?(?:st|nd|rd|th|s)?(?P<p>%)?(?P<q>\+)?$", re.I)
def number(s):
    m = NUM.match(s)
    if not m: return None
    g = {k: (v or "") for k, v in m.groupdict().items()}
    raw = g["i"]; i = raw.replace(",", ""); dec = g["d"][1:]
    out = ["sign"] * (bool(g["s1"]) + bool(g["s2"]))
    tail = ["percent"] * bool(g["p"]) + ["plus"] * bool(g["q"])
    if g["c"] and len(dec) == 2 and not g["x"]:
        out += whole(i) + ["dollars"]
        if int(dec): out += say(int(dec)) + ["cents"]
        return len(out + tail)
    plain = not (g["c"] or dec or g["x"] or g["p"] or g["q"] or g["s1"] or g["s2"])
    if plain and len(raw) == 4 and raw.isdigit() and 1900 <= int(raw) <= 2099:
        n = int(raw)
        if 2000 <= n <= 2009: out += say(n)
        else:
            lo = n % 100
            out += say(n // 100) + (["hundred"] if lo == 0 else ["oh", ONES[lo]] if lo < 10 else say(lo))
    else:
        out += whole(i)
    if dec: out += ["point"] + list(dec)
    out += ["suffix"] * bool(g["x"]) + ["dollars"] * bool(g["c"])
    return len(out + tail)
def cat(ch): return unicodedata.category(ch)
def isL(ch): return cat(ch)[0] == "L"
def isN(ch): return cat(ch)[0] == "N"
def isNd(ch): return cat(ch) == "Nd"
TLDS = "com io co ai org net app dev so me xyz edu gov ca uk".split()
def isurl(s):
    low = s.lower()
    if re.match(r"https?://.", low) or re.match(r"www\..", low): return True
    if re.fullmatch(r"[a-z0-9_.+\-]+@[a-z0-9_\-]+(\.[a-z0-9_\-]+)+", s, re.I | re.A): return True
    host, slash, path = s.partition("/")
    labels = host.split(".")
    return (len(labels) > 1 and labels[-1].lower() in TLDS and all(re.fullmatch(r"[a-z0-9\-]+", x, re.I | re.A) for x in labels)
            and not any(c.isspace() for c in path))
def words(piece):
    s = unicodedata.normalize("NFKC", piece)
    lead = lambda c: isL(c) or isN(c) or c in "$€£¥~+-&=%#@"
    trail = lambda c: isL(c) or isN(c) or c in "%+&=$€£¥"
    while s and not lead(s[0]): s = s[1:]
    while s and not trail(s[-1]): s = s[:-1]
    if not s: return 0
    if s in list("&+=%@$€£¥"): return 1
    if isurl(s):
        u = re.sub(r"^https?://", "", s, flags=re.I)
        for c in "?#": u = u.split(c)[0]
        u = u.rstrip("/")
        n, cur = 0, ""
        for c in u:
            if c in ".@/":
                n += 1 + bool(cur); cur = ""
            else: cur += c
        return n + bool(cur)
    parts = s.split(".")
    if parts and parts[-1] == "": parts = parts[:-1]
    if len(parts) >= 2 and all(len(x) == 1 and isL(x) for x in parts): return len(parts)
    k = number(s)
    if k is not None: return k
    bits, cur = [], ""
    for i, c in enumerate(s):
        inside = i > 0 and isNd(s[i-1]) and i + 1 < len(s) and isNd(s[i+1])
        if c in "-‐‑/:_|\\;!?…()[]\"“”" or (c in ".," and not inside):
            bits.append(cur); cur = ""
        else: cur += c
    bits.append(cur)
    total = 0
    for p in bits:
        if not p: continue
        k = number(p)
        if k is not None: total += k; continue
        if p == "&": total += 1; continue
        i = 0
        while i < len(p):
            if isNd(p[i]):
                j = i
                while j < len(p) and isNd(p[j]): j += 1
                total += len(whole("".join(str(unicodedata.digit(c)) for c in p[i:j]))); i = j
            else:
                j = i
                while j < len(p) and not isNd(p[j]): j += 1
                total += any(isL(c) for c in p[i:j]); i = j
    return total
def iscjk(c):
    n = unicodedata.name(c, "")
    return n.startswith(("CJK UNIFIED", "HIRAGANA", "KATAKANA"))
def pieces(text):
    out = []
    for tok in re.split(r"\s+", text):
        if not tok: continue
        cur, i = "", 0
        while i < len(tok):
            c = tok[i]
            if iscjk(c):
                if cur: out.append(cur)
                out.append(c); cur = ""; i += 1
            elif c in "—–―" or tok[i:i+2] == "--":
                if c == "-":
                    while i < len(tok) and tok[i] == "-": cur += "-"; i += 1
                else: cur += c; i += 1
                out.append(cur); cur = ""
            else: cur += c; i += 1
        if cur: out.append(cur)
    return [(p, words(p)) for p in out]

# ---------- splitting ----------
def header(line):
    """peel the decorations off one at a time, then read the label by hand"""
    s = line.strip(); md = whole_bold = False
    if s.startswith("#") and len(s) - len(s.lstrip("#")) >= 1:
        md = True; hashes = min(6, len(s) - len(s.lstrip("#"))); s = s[hashes:].lstrip()
        cut = s.rstrip("#")
        if cut != s and cut[-1:].isspace(): s = cut.rstrip()
    if s.startswith("**"):
        end = s.find("**", 2)
        if end > 0 and re.fullmatch(r"\s*slide\s*[0-9]+\s*([:：.]|(?<=\s)[-–—]+)?\s*", s[2:end], re.I): s = s[2:end].rstrip() + s[end+2:]
        elif len(s) >= 4 and s.endswith("**") and "**" not in s[2:-2]: whole_bold = True; s = s[2:-2].strip()
    if s[:5].lower() != "slide": return None
    t = s[5:].lstrip()
    n = len(t) - len(t.lstrip("0123456789"))
    if not n: return None
    after = t[n:]; a = after.lstrip(); colon = False
    if a[:1] in (":", "："): colon = True; rest = a[1:]
    elif after[:1] == "." and (len(after) == 1 or after[1].isspace()): rest = after[1:]
    elif after[:1].isspace() and a[:1] in tuple("-–—") and (a.lstrip("-–—") == "" or a.lstrip("-–—")[0].isspace()): rest = a.lstrip("-–—")
    elif not a: rest = ""
    elif md and not (after[:1] == "." or isL(after[:1] or " ") or isN(after[:1] or " ")): rest = a
    else: return None
    rest = rest.strip()
    mode = "title" if md or whole_bold else "box" if colon else ("title" if len(rest) <= 80 and not rest.endswith(tuple(".!?。！？…")) else "say")
    return rest, mode
def split(text, titlemode):
    lines = re.split(r"\r\n|\r|\n", text)
    head = header
    div = lambda l: l.strip() != "" and set(l.strip()) == {"-"} and len(l.strip()) >= 3
    marked = any(head(l) is not None or div(l) for l in lines)
    secs = [[False, "", []]]
    for l in lines:
        h = head(l) if marked else None
        if h is not None:
            rest, mode = h
            title = rest[:80] if mode == "title" else rest if mode == "box" and titlemode else ""
            secs.append([True, title, [] if mode == "title" or (mode == "box" and titlemode) or not rest else [rest]])
        elif (div(l) if marked else not l.strip()): secs.append([False, "", []])
        else: secs[-1][2].append(l)
    return [{"title": t, "text": "\n".join(b).strip()} for hd, t, b in secs if hd or "\n".join(b).strip()]

# ---------- settings and time ----------
def norm(v): return unicodedata.normalize("NFKC", v).strip()
def digits(v): return re.fullmatch(r"[0-9]+", v) is not None
def dec1(v):
    if re.fullmatch(r"[0-9]{1,7}(\.[0-9])?|\.[0-9]", v): return F("0" + v)
    return None
def settings(st):
    r = {"errors": set(), "limit": None, "ask": False, "wpm": None, "pause": None, "buffer": None}
    mn, sc = norm(st["min"]), norm(st["sec"])
    bad = False; m = s = None
    if mn:
        if digits(mn) and int(mn) <= 120: m = int(mn)
        else: r["errors"].add("min"); bad = True
    if sc:
        if digits(sc) and int(sc) <= (59 if mn else 7200): s = int(sc)
        else: r["errors"].add("sec"); bad = True
    if not bad and (mn or sc):
        t = (m or 0) * 60 + (s or 0)
        if not 1 <= t <= 7200: r["errors"].add("min" if mn else "sec")
        else:
            r["limit"] = t
            r["ask"] = m is not None and m > 20 and not s and st["longOK"] != str(m)
    w = norm(st["wpm"])
    if w:
        if digits(w) and 40 <= int(w) <= 400: r["wpm"] = int(w)
        else: r["errors"].add("wpm")
    for k, hi in (("pause", 60), ("buffer", 600)):
        v = dec1(norm(st[k]))
        if v is None or v > hi: r["errors"].add(k)
        else: r[k] = v
    if r["buffer"] is not None and r["limit"] is not None and not r["ask"] and r["buffer"] >= r["limit"]:
        r["errors"].add("buffer")
    return r
def demo(v):
    v = norm(v)
    if not v: return F(0)
    d = dec1(v)
    return d if d is not None and d <= 3600 else None
def up(t): return math.ceil(t * 10)          # seconds -> tenths
def compute(state):
    st = settings(state["set"])
    own = any(not s["sample"] and (norm(s["demo"]) or any(n for _, n in pieces(s["text"]))) for s in state["slides"])
    has = any(s["sample"] for s in state["slides"])
    slides = []
    for no, s in enumerate(state["slides"], 1):
        p = pieces(s["text"])
        slides.append(dict(no=no, counted=(not own) if s["sample"] else bool(own or not has), p=p, words=sum(n for _, n in p), demo=demo(s["demo"]),
                           must=s["must"], start=None, end=None, fade=None, hit=None, take=0))
    used = [s for s in slides if s["counted"]]
    res = dict(st=st, slides=slides, words=sum(s["words"] for s in used), total=None, fits=None, cut=None, need=None, short=0, margin=None)
    if st["errors"] or st["wpm"] is None or any(s["demo"] is None for s in used): return res
    word = F(60, st["wpm"])
    L = None if st["limit"] is None or st["ask"] else F(st["limit"])
    # lay out every stretch first, then look for the one that runs past the limit
    t = F(0); stretches = []
    for i, s in enumerate(used):
        if i:
            stretches.append((t + st["pause"], {"type": "change", "from": used[i-1]["no"], "to": s["no"]}, i, -1)); t += st["pause"]
        s["start"] = up(t); w = 0
        for j, (txt, n) in enumerate(s["p"]):
            for _ in range(n):
                w += 1; t += word
                stretches.append((t, {"type": "word", "slide": s["no"], "word": w, "of": s["words"], "text": txt}, i, j))
        t += s["demo"]
        stretches.append((t, {"type": "demo", "slide": s["no"]}, i, len(s["p"])))
        s["end"] = up(t)
    res["total"] = up(t)
    if L is None: return res
    res["fits"] = t <= L
    res["margin"] = st["limit"] * 10 - up(t)
    for end, what, i, j in stretches:
        if end > L:
            res["cut"] = what
            after = i; from_j = j if what["type"] == "word" else 0 if what["type"] == "change" else None
            if what["type"] == "word": used[i]["hit"] = j
            if what["type"] == "demo": after = i + 1; from_j = 0
            for k in range(after, len(used)):
                start = from_j if k == after else 0
                for q in range(start, len(used[k]["p"])):
                    if used[k]["p"][q][1] > 0: used[k]["fade"] = q; break
            break
    target = L - st["buffer"]
    need = max(0, math.ceil((t - target) / word))
    res["need"] = need
    left = {k: s["words"] for k, s in enumerate(used) if not s["must"]}
    while need:
        order = sorted((k for k in left if left[k] > 0), key=lambda k: (-left[k], -k))
        if not order: break
        left[order[0]] -= 1; used[order[0]]["take"] += 1; need -= 1
    res["short"] = need
    return res

# ---------- random cases ----------
TOK = ["we", "sell", "bread", "don't", "it’s", "state-of-the-art", "end—and", "yes--no", "---", "—", "$1.2M", "$4.99", "$5", "€3,000", "1,500", "10x", "3-minute", "24/7", "9:30",
       "2026", "1999", "1905", "2005", "1900", "2,026", "007", "1234567890123", "100%", "~50", "-5", "+20", "40+", "1st", "21st", "1990s", "B2B", "Q3", "v2.0.1", "3D", "U.S.", "e.g.", "a.m",
       "acme.com", "www.acme.io/pricing", "https://x.co/a/b?q=1#z", "sam@acme.com", "Node.js", "AT&T", "&", "%", "$", "#", "=", "@sam", "#1", "🚀", "👨‍👩‍👧", "1️⃣", "...", "?!", "“quote,”", "(aside)",
       "[pause]", "hello,world", "3.14", "1.2.3", "我們", "賣麵包。", "パン屋", "abc中def", "１２０", "ＡＩ", "€1.50", "$1,000,000", "5bn", "café", "naïve", "빵집", "x", "A.", "-$5", "$-5", "12:00pm", "99.99%", "O'Neil's", "½"]
def rtext():
    out = ""
    for _ in range(random.choice([0, 1, 3, 8, 15, 30, 60])):
        t = random.choice(TOK)
        if random.random() < .15:
            t = random.choice(["", "$", "~", "("]) + str(random.choice([random.randint(0, 130), random.randint(0, 10**random.randint(1, 13))])) + random.choice(["", ".5", ".25", "k", "M", "%", "+", ",", ".", "th", "s", ")"])
        out += t + random.choice([" "] * 8 + ["\n", "  "])
    return out
def rset():
    w = str(random.choice([40, 90, 130, 150, 160, 200, 400, random.randint(40, 400)]))
    s = dict(min=random.choice(["", "0", "1", "1", "3", "5", "20", "21", "30"]), sec=random.choice(["", "0", "5", "30", "59"]), wpm=w,
             pause=random.choice(["0", "1", "0.5", "2", "1.3"]), buffer=random.choice(["0", "0", "3", "0.4", "10"]), longOK="")
    if random.random() < .15:
        k = random.choice(["min", "sec", "wpm", "pause", "buffer"])
        s[k] = random.choice(["", "0", "-1", "abc", "1.55", "90", "30", "120", "121", "7200", "7201", "999999999", "１０", " 2 ", "1e3", "3:00", ".5", "600", "601", "60.1", "39", "401"])
    if random.random() < .03: s.update(min=random.choice(["30", "90"]), sec="", longOK=random.choice(["", "30", "90"]))
    return s
def rstate():
    n = random.choice([0, 1, 2, 3, 5, 8, 12])
    slides = [dict(id=i+1, title=random.choice(["", "Ask", "🚀🚀"]), text=rtext(), must=random.random() < .25,
                   demo=random.choice([""] * 8 + ["0", "5", "12.5", "60", "x", "3601"]) if random.random() < .5 else "", sample=random.random() < .12) for i in range(n)]
    return dict(v=1, seq=n+1, set=rset(), touched=dict(limit=True, wpm=True, pause=True, buffer=True), slides=slides)
def exact_edge(state):
    """force the limit to land exactly on a word boundary"""
    state["set"].update(wpm=random.choice(["60", "120", "150", "100"]), buffer="0", pause=random.choice(["0", "1"]))
    r = compute(state)
    if r["total"] and r["total"] % 10 == 0 and 10 <= r["total"] <= 72000:
        sec = r["total"] // 10 - random.choice([0, 0, 1, 2])
        if sec >= 1: state["set"].update(min="", sec=str(sec), longOK="")
    return state

def norm_app(o, state):
    st = o["st"]
    return dict(err=sorted(st["errors"]), limit=st["limit"], ask=st["ask"], wpm=st["wpm"], words=o["words"], total=o["total"], fits=o["fits"], cut=o["cut"], need=o["need"], short=o["short"], margin=o["margin"],
                slides=[[s["no"], s["counted"], [[p["t"], p["n"]] for p in s["pieces"]], s["words"], s["demo"], s["start"], s["end"], s["fadeFrom"], s["hit"], s["take"]] for s in o["slides"]])
def norm_ref(o):
    st = o["st"]
    return dict(err=sorted(st["errors"]), limit=st["limit"], ask=st["ask"], wpm=st["wpm"], words=o["words"], total=o["total"], fits=o["fits"], cut=o["cut"], need=o["need"], short=o["short"], margin=o["margin"],
                slides=[[s["no"], s["counted"], [[t, n] for t, n in s["p"]], s["words"], None if s["demo"] is None else int(s["demo"] * 10), s["start"], s["end"], s["fade"], s["hit"], s["take"]] for s in o["slides"]])

HARNESS = r"""
const src=require('fs').readFileSync(process.argv[1],'utf8').split('/*ENGINE-START*/')[1].split('/*ENGINE-END*/')[0];
const E=new Function(src+';return {compute,splitScript,countWords,measure};')();
const input=JSON.parse(require('fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify({c:input.states.map(E.compute),s:input.splits.map(x=>E.splitScript(x[0],x[1])),w:input.tokens.map(E.countWords),m:input.meas.map(x=>E.measure(x[0],x[1]))}));
"""
def engine(states, splits, tokens, meas):
    p = subprocess.run(["node", "-e", HARNESS, str(ROOT / "app.html")], input=json.dumps(dict(states=states, splits=splits, tokens=tokens, meas=meas)), capture_output=True, text=True)
    if p.returncode: sys.exit(p.stderr[-3000:])
    return json.loads(p.stdout)

# ---------- what the screen must say ----------
def clock(t): return "%d:%02d.%d" % (t // 600, t % 600 // 10, t % 10)
def sx(t): return "%d.%d s" % (t // 10, t % 10)
def gap(t): return clock(t) if t > 600 else sx(t)
def pl(n, w): return "%d %s%s" % (n, w, "" if n == 1 else "s")
def screen(state):
    r = compute(state); st = r["st"]
    name = {s["no"]: "Slide %d" % s["no"] + (" (%s)" % state["slides"][s["no"]-1]["title"].strip() if state["slides"][s["no"]-1]["title"].strip() else "") for s in r["slides"]}
    used = [s for s in r["slides"] if s["counted"]]
    head = sub = cuthead = ""; items = []
    if not used: head = "Add your script to see where time runs out."
    elif st["errors"] or any(s["demo"] is None for s in used):
        head = "No answer yet."; sub = "Fix the field marked in red" + (" (demo seconds on a slide)" if any(s["demo"] is None for s in used) else "") + "."
    elif st["ask"]: head = "Is the limit in minutes or seconds?"; sub = "Answer under “Your limit and pace”."
    elif st["wpm"] is None: head = "Pace not set."; sub = pl(r["words"], "spoken word") + ". Add your words a minute to see the times."
    elif st["limit"] is None: head = "Time limit not set."; sub = "Your pitch runs %s (%s)." % (clock(r["total"]), pl(r["words"], "word"))
    else:
        k = r["cut"]
        if r["fits"]: head = "You finish with %s to spare." % gap(r["margin"])
        elif k["type"] == "word": head = "Time's called on %s, word %d of %d: “%s”" % (name[k["slide"]], k["word"], k["of"], k["text"])
        elif k["type"] == "demo": head = "Time's called during the demo on %s." % name[k["slide"]]
        else: head = "Time's called during the change from slide %d to slide %d." % (k["from"], k["to"])
        sub = "Total %s of %s" % (clock(r["total"]), clock(st["limit"] * 10)) + ("." if r["fits"] else ". %s over." % gap(-r["margin"]))
        b = int(st["buffer"] * 10)
        if r["need"] == 0:
            if b: cuthead = "Your %s spare is safe. Nothing to cut." % sx(b)
        else:
            cuthead = "Cut " + pl(r["need"], "word") + (" to finish with %s spare." % sx(b) if b else " to fit.")
            items = ["%s: cut %d of %s" % (name[s["no"]], s["take"], pl(s["words"], "word")) for s in r["slides"] if s["take"]]
            if r["short"]: items.append("Still %s short: unmark a “Must say” slide, or shorten demos, pauses or spare time." % pl(r["short"], "word"))
    times = []
    for s in r["slides"]:
        parts = [pl(s["words"], "word")]
        if s["counted"] and s["start"] is not None: parts += ["starts " + clock(s["start"]), "ends " + clock(s["end"])]
        if s["demo"]: parts.append("demo " + sx(int(s["demo"] * 10)))
        times.append(" · ".join(parts))
    limit = ""
    if st["limit"] is not None:
        m, sec = divmod(st["limit"], 60); limit = "= %s%d s (%s)" % ("%d min " % m if m else "", sec, pl(st["limit"], "second"))
    elif not ({"min", "sec"} & st["errors"]): limit = "Time limit not set."
    gone, marks = [], []
    for s in r["slides"]:
        text = state["slides"][s["no"]-1]["text"]; pos = 0; spans = []
        for t, _ in s["p"]:
            a = text.index(t, pos); spans.append((a, a + len(t))); pos = a + len(t)
        g = m = ""; k = r["cut"]
        if s["fade"] is not None:
            a, e = spans[s["fade"]]
            if s["hit"] is not None: m = text[a:e]; g = text[e:]
            else: g = text[a:]
        elif k and s["counted"] and s["no"] > (k["from"] if k["type"] == "change" else k["slide"]): g = text
        gone.append(g); marks.append(m)
    return dict(head=head, sub=sub, cuthead=cuthead, items=items, times=times, limit=limit, gone=gone, marks=marks)

def screens(n):
    from playwright.sync_api import sync_playwright
    bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 390, "height": 844})
        html = "<!doctype html><meta charset=utf-8><body>" + (ROOT / "app.html").read_text()
        pg.route("http://app.test/*", lambda r: r.fulfill(body=html, content_type="text/html; charset=utf-8"))
        pg.goto("http://app.test/")
        for i in range(n):
            s = rstate()
            if i % 3 == 0: s = exact_edge(s)
            pg.evaluate("s=>localStorage.setItem('buzzerslide.v1',JSON.stringify(s))", s); pg.reload()
            got = pg.evaluate("""()=>{const q=i=>document.getElementById(i).textContent,all=s=>[...document.querySelectorAll(s)];return {head:q('headline'),sub:q('sub'),cuthead:q('cuthead'),items:all('#cutlist li').map(e=>e.textContent),
              times:all('.times').map(e=>e.textContent),limit:q('limitread'),gone:all('.read').map(r=>[...r.querySelectorAll('.gone')].map(e=>e.textContent).join('')),marks:all('.read').map(r=>[...r.querySelectorAll('mark')].map(e=>e.textContent).join(''))}}""")
            want = screen(s)
            if got != want:
                bad += 1
                if bad < 4: print("SCREEN DIFF", {k: (got[k], want[k]) for k in got if got[k] != want[k]}, s["set"])
        b.close()
    return bad

if __name__ == "__main__":
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
    states = [rstate() for _ in range(5000)]
    states += [exact_edge(rstate()) for _ in range(1500)]
    markers = ["Slide 1:", "slide 2 : Ask", "Slide 3： 問題", "---", "-----", "--", "", "", "   ", "Slide 9 is our roadmap", "Slide:", "hello world", "more text", " SLIDE 12:x", "## Slide 1:", "**Slide 1:**", "**Slide 1:** we sell bread", "**Slide 2**: Ask", "**Slide 3: Intro**", "Slide 1 - Intro", "Slide 1. Intro", "Slide 1. We sell bread.",
               "Slide 1 — " + "long " * 20, "## Slide 4 Traction", "### **Slide 5 - Ask** ", "## Slide 6 ##", "Slide 7", "Slide 1 shows our growth", "Slide 1.5 million", "Slide 1-3 are next", "**Slide 1 shows growth**", "## Slides", "#Slide 2.", "Slide 2 -"]
    splits = [("".join(random.choice(markers) + random.choice(["\n", "\r\n", "\n"]) for _ in range(random.randint(0, 14))), random.random() < .5) for _ in range(3000)]
    atoms = list("abzAB019") + list(".,-/:;'’$€%+~&=@#_()!?…\"$") + ["com", "http://", "www.", "1,000", "bn", "st", "k", "²", "é", "中", "🚀"]
    tokens = TOK + ["".join(random.choice(atoms) for _ in range(random.randint(1, 8))) for _ in range(20000)]
    meas = [(random.randint(1, 300), random.choice([4999, 5000, 24000, random.randint(1, 200000)])) for _ in range(3000)]
    got = engine(states, splits, tokens, meas)
    bad = {"compute": 0, "split": 0, "word": 0, "measure": 0}
    for s, g in zip(states, got["c"]):
        a, b = norm_app(g, s), norm_ref(compute(s))
        if a != b:
            bad["compute"] += 1
            if bad["compute"] < 4: print("COMPUTE", {k: (a[k], b[k]) for k in a if a[k] != b[k]}, s["set"])
    for (t, m), g in zip(splits, got["s"]):
        if g != split(t, m):
            bad["split"] += 1
            if bad["split"] < 4: print("SPLIT", repr(t), m, g, split(t, m))
    for t, g in zip(tokens, got["w"]):
        if g != words(t):
            bad["word"] += 1
            if bad["word"] < 12: print("WORD", repr(t), "app", g, "ref", words(t))
    for (n, ms), g in zip(meas, got["m"]):
        w = math.floor(F(n * 60000, ms) + F(1, 2))
        want = None if ms < 5000 or not 40 <= w <= 400 else w
        if g.get("wpm") != want: bad["measure"] += 1
    kinds = {}
    for s in states:
        c = compute(s)["cut"]; kinds[c["type"] if c else "none"] = kinds.get(c["type"] if c else "none", 0) + 1
    bad["screen"] = screens(400)
    print("cases: compute %d, split %d, word %d, measure %d, screen 400; cut kinds %s" % (len(states), len(splits), len(tokens), len(meas), kinds))
    print("mismatches:", bad)
    sys.exit(1 if any(bad.values()) else 0)
