"""Nextbed reference model, written from test/spec.md (not from the app's JavaScript).
State is a dict of plain lists; events name plots by label and people by name."""
import copy, datetime as dt, re

class No(Exception):
    pass

def need(c):
    if not c:
        raise No()

def date(s):
    need(isinstance(s, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s))
    try:
        d = dt.date(int(s[:4]), int(s[5:7]), int(s[8:]))
    except ValueError:
        raise No()
    need(2000 <= d.year <= 2100)
    return d

def past(s, today):
    d = date(s)
    need(d <= today)
    return d

def txt(v, lo, hi):
    s = " ".join(str(v).split())
    need(lo <= len(s) <= hi)
    return s

def decimal(v, whole):
    s = txt(v, 0, 1000)
    m = re.fullmatch(r"([0-9]{1,%d})(\.([0-9]{1,2}))?" % whole, s)
    need(m)
    return int(m.group(1)) * 100 + int(((m.group(3) or "") + "00")[:2])

def cents(v):
    c = decimal(v, 9)
    need(c <= 10_000_000)
    return c

def quarter(v, lo, hi):
    s = txt(v, 0, 1000)
    h = decimal("0" + s if s.startswith(".") else s, 6)          # hundredths of an hour
    need(h % 25 == 0)
    q = h // 25
    need(lo <= q <= hi)
    return q

SIZES = ("full", "half", "raised")

class Garden:
    def __init__(self, today):
        self.counter = 0
        self.plots, self.people, self.offers, self.history = [], [], [], []
        self.days, self.on_decline, self.on_noreply = 7, "keep", "keep"
        self.fee, self.req, self.season = 0, 0, date(today).year

    def tick(self):
        self.counter += 1
        return self.counter

    # ---- lookups
    def plot(self, label):
        for p in self.plots:
            if not p["retired"] and p["label"].lower() == str(label).lower():
                return p
        raise No()

    def person(self, name, status=None):
        for p in self.people:
            if p["name"] == name:
                need(status is None or p["status"] == status)
                return p
        raise No()

    def live_for_plot(self, plot):
        return next((o for o in self.offers if o["result"] is None and o["plot"] is plot), None)

    def live_for_person(self, person):
        return next((o for o in self.offers if o["result"] is None and o["person"] is person), None)

    def gardener(self, plot):
        return next((p for p in self.people if p["status"] == "gardener" and p["plot"] is plot), None)

    def state(self, plot):
        if self.gardener(plot):
            return "gardened"
        return "offer" if self.live_for_plot(plot) else "open"

    # ---- rules
    def waitlist(self):
        def key(p):
            return (p["moved"], p["move_no"]) if p["moved"] else (p["joined"], p["added"])
        return sorted((p for p in self.people if p["status"] == "waiting"), key=key)

    def why_not(self, person, plot, reserved):
        o = self.live_for_person(person)
        if o:
            return ("offer", o["plot"]["label"])
        for kind in ("declined", "noreply"):
            for o in self.offers:
                if o["person"] is person and o["plot"] is plot and o["result"] == kind:
                    return (kind, o["closed"])
        if plot["size"] not in person["accepts"]:
            return ("size", plot["size"])
        if person["hold"] is not None:
            return ("hold", person["hold"])
        if person["name"] in reserved:
            return ("taken", reserved[person["name"]])
        return None

    def suggestions(self):
        line = self.waitlist()
        opens = sorted((p for p in self.plots if not p["retired"] and self.state(p) == "open"),
                       key=lambda p: (p["since"], p["added"]))
        reserved, out = {}, []
        for plot in opens:
            passed, chosen, position = [], None, 0
            for i, person in enumerate(line, 1):
                r = self.why_not(person, plot, reserved)
                if r is None:
                    chosen, position = person, i
                    reserved[person["name"]] = plot["label"]
                    break
                passed.append((person["name"], i, r[0], r[1]))
            out.append((plot, chosen, position, passed))
        return out

    def note(self, kind, plot=None, person=None, extra=None):
        self.history.append({"kind": kind, "plot": plot, "person": person, "extra": extra})

    def new_person(self, name, contact, note, joined, accepts):
        n = self.tick()
        p = {"name": name, "added": n, "joined": joined, "accepts": accepts, "status": "waiting", "hold": None,
             "moved": None, "move_no": 0, "plot": None, "fee": 0, "amount": 0, "paid": None, "req": 0, "hours": [], "renewed": 0}
        self.people.append(p)
        return p

    def seat(self, person, plot):
        person.update(status="gardener", plot=plot, hold=None, fee=self.fee, amount=0, paid=None, req=self.req, renewed=self.season)

    # ---- events
    def apply(self, e, today_s):
        today = date(today_s)
        t = e["type"]
        if t == "addPlot":
            label = txt(e["label"], 1, 20)
            need(e["size"] in SIZES)
            need(all(p["retired"] or p["label"].lower() != label.lower() for p in self.plots))
            plot = {"label": label, "size": e["size"], "since": today_s, "added": self.tick(), "retired": False}
            self.plots.append(plot)
            self.note("plot_added", plot)
        elif t == "editPlot":
            plot = self.plot(e["plot"])
            label = txt(e["label"], 1, 20)
            need(e["size"] in SIZES)
            need(all(p is plot or p["retired"] or p["label"].lower() != label.lower() for p in self.plots))
            need(e["size"] == plot["size"] or not self.live_for_plot(plot))
            plot.update(label=label, size=e["size"])
            self.note("plot_edited", plot)
        elif t == "retirePlot":
            plot = self.plot(e["plot"])
            need(self.state(plot) == "open")
            plot["retired"] = True
            self.note("plot_retired", plot)
        elif t in ("addPerson", "editPerson"):
            person = self.person(e["person"], "waiting") if t == "editPerson" else None
            name = txt(e["name"], 1, 80)
            txt(e["contact"], 0, 120)
            txt(e["note"], 0, 300)
            joined = e["joined"]
            past(joined, today)
            accepts = [s for s in SIZES if s in e["accepts"]]
            need(accepts)
            if person:
                person.update(name=name, joined=joined, accepts=accepts)
                self.note("edited", None, person)
            else:
                person = self.new_person(name, e["contact"], e["note"], joined, accepts)
                self.note("joined", None, person)
        elif t == "hold":
            p = self.person(e["person"], "waiting")
            p["hold"] = txt(e["reason"], 1, 200)
            self.note("held", None, p)
        elif t == "release":
            p = self.person(e["person"], "waiting")
            need(p["hold"] is not None)
            p["hold"] = None
            self.note("released", None, p)
        elif t == "removePerson":
            p = self.person(e["person"], "waiting")
            txt(e["reason"], 0, 200)
            o = self.live_for_person(p)
            if o:
                o.update(result="withdrawn", closed=today_s)
                self.note("withdrawn", o["plot"], p)
            p.update(status="removed", hold=None)
            self.note("removed", None, p)
        elif t == "addGardener":
            plot = self.plot(e["plot"])
            need(self.state(plot) == "open")
            name = txt(e["name"], 1, 80)
            txt(e["contact"], 0, 120)
            txt(e["note"], 0, 300)
            p = self.new_person(name, e["contact"], e["note"], today_s, [plot["size"]])
            self.seat(p, plot)
            self.note("gardener_added", plot, p)
        elif t == "offer":
            plot = self.plot(e["plot"])
            made = past(e["made"], today)
            by = date(e["replyBy"])
            need(0 <= (by - made).days <= 365)
            need(by >= today or e.get("pastOk") is True)
            person = self.person(e["person"])
            row = next((r for r in self.suggestions() if r[0] is plot), None)
            need(row and row[1] is person)
            self.offers.append({"plot": plot, "person": person, "made": e["made"], "by": e["replyBy"],
                                "result": None, "closed": None, "added": self.tick()})
            self.note("offered", plot, person, {"pos": row[2], "rows": [list(x) for x in row[3][:100]],
                      "ids": {self.person(x[0])["added"] for x in row[3][:100]}, "made": e["made"], "by": e["replyBy"]})
        elif t == "outcome":
            plot = self.plot(e["plot"])
            o = self.live_for_plot(plot)
            need(o)
            result, p = e["result"], o["person"]
            need(result in ("accepted", "declined", "noreply", "withdrawn"))
            need(result != "noreply" or today > date(o["by"]))
            o.update(result=result, closed=today_s)
            moved = False
            if result == "accepted":
                self.seat(p, plot)
            elif (result == "declined" and self.on_decline == "end") or (result == "noreply" and self.on_noreply == "end"):
                p.update(moved=today_s, move_no=self.tick())
                moved = True
            self.note(result, plot, p, moved)
        elif t == "giveUp":
            p = self.person(e["person"], "gardener")
            p["status"] = "former"
            p["plot"]["since"] = today_s
            self.note("gave_up", p["plot"], p)
        elif t == "editGardener":
            p = self.person(e["person"], "gardener")
            name = txt(e["name"], 1, 80)
            txt(e["contact"], 0, 120)
            txt(e["note"], 0, 300)
            fee = cents(e["fee"])
            req = quarter(e["hours"], 0, 4000)
            amount = cents(e["paid"])
            paid = None
            if str(e["paidOn"]).strip():
                past(e["paidOn"], today)
                paid = e["paidOn"]
            was, was_amount = p["paid"], p["amount"]
            need(amount == 0 or paid)
            need(not (amount == 0 and paid and paid != was))
            p.update(name=name, fee=fee, req=req, paid=paid, amount=amount)
            self.note("edited", p["plot"], p)
            if (amount, paid) != (was_amount, was):
                if amount:
                    if amount > was_amount:
                        self.note("paid", p["plot"], p, [amount, paid, fee, amount - was_amount, self.season])
                    else:
                        self.note("corrected", p["plot"], p, [amount, paid, fee, amount - was_amount, self.season])
                elif was_amount:
                    self.note("unpaid", p["plot"], p, [was_amount, was, fee, -was_amount, self.season])
        elif t == "markPaid":
            p = self.person(e["person"], "gardener")
            need(p["fee"] > p["amount"])
            amount = cents(e["amount"])
            need(amount > 0 and p["amount"] + amount <= 10_000_000)
            past(e["paidOn"], today)
            p["amount"] += amount
            p["paid"] = max(p["paid"] or "", e["paidOn"])
            self.note("paid", p["plot"], p, [p["amount"], e["paidOn"], p["fee"], amount, self.season])
        elif t == "logHours":
            p = self.person(e["person"], "gardener")
            past(e["date"], today)
            q = quarter(e["hours"], 1, 96)
            need(len(p["hours"]) < 500)
            p["hours"].append((date(e["date"]).year, q))
            self.tick()
            self.note("hours", p["plot"], p)
        elif t == "renew":
            p = self.person(e["person"], "gardener")
            need(p["renewed"] < self.season)
            p["renewed"] = self.season
            self.note("renewed", p["plot"], p)
        elif t == "newSeason":
            need(self.season < 2100)
            self.season += 1
            for p in self.people:
                if p["status"] == "gardener":
                    p.update(paid=None, amount=0, fee=self.fee, req=self.req)
            self.note("new_season")
        elif t == "settings":
            txt(e["gardenName"], 0, 80)
            d = txt(e["replyDays"], 1, 10)
            need(re.fullmatch("[0-9]{1,6}", d) and 1 <= int(d) <= 60)
            need(e["onDecline"] in ("keep", "end") and e["onNoReply"] in ("keep", "end"))
            fee = cents(e["fee"])
            req = quarter(e["hours"], 0, 4000)
            self.days, self.on_decline, self.on_noreply = int(d), e["onDecline"], e["onNoReply"]
            self.fee, self.req = fee, req
        else:
            raise No()

    def preview(self):
        """Numbers the new-season box must show (spec: New season)."""
        g = [p for p in self.people if p["status"] == "gardener"]
        counted = lambda p, year: sum(q for y, q in p["hours"] if y == year)
        owed = [p["fee"] - p["amount"] for p in g if p["fee"] > p["amount"]]
        paid = [p["amount"] for p in g if p["amount"] > 0]
        over = [p["amount"] - p["fee"] for p in g if p["amount"] > p["fee"]]
        now = [counted(p, self.season) for p in g if counted(p, self.season)]
        return {"gardeners": len(g), "unpaid": sum(owed), "unpaidN": len(owed), "paid": sum(paid), "paidN": len(paid),
                "over": sum(over), "overN": len(over), "feeDiffN": sum(p["fee"] != self.fee for p in g),
                "reqDiffN": sum(p["req"] != self.req for p in g), "hoursQ": sum(now), "hoursN": len(now),
                "nextQ": sum(counted(p, self.season + 1) for p in g), "fee": self.fee, "reqQ": self.req, "after": len(g) * self.fee}

    # ---- everything the screen shows
    def view(self, today_s):
        today = date(today_s)
        line = self.waitlist()
        def initials(n):
            return "".join(w[0].upper() + "." for w in [w for w in re.split(r"[ -]+", n) if w][:3])
        plots = []
        for p in self.plots:
            if p["retired"]:
                continue
            g, o = self.gardener(p), self.live_for_plot(p)
            plots.append([p["label"], p["size"], self.state(p), p["since"], g["name"] if g else None,
                          [o["person"]["name"], o["made"], o["by"], today > date(o["by"])] if o else None])
        live = sorted((o for o in self.offers if o["result"] is None), key=lambda o: (o["by"], o["added"]))
        gard = []
        for p in sorted((p for p in self.people if p["status"] == "gardener"), key=lambda p: p["added"]):
            logged = sum(q for s, q in p["hours"] if s == self.season)
            gard.append([p["name"], p["plot"]["label"], p["fee"], p["paid"], p["req"], logged, max(0, p["req"] - logged),
                         max(0, p["fee"] - p["amount"]), p["renewed"] >= self.season, p["amount"], max(0, p["amount"] - p["fee"])])
        states = [x[2] for x in plots]
        def entry(h):
            x = h["extra"]
            if h["kind"] == "offered":
                return [h["kind"], x["pos"], x["made"], x["by"], x["rows"]]
            if h["kind"] in ("accepted", "declined", "noreply", "withdrawn") and x is not None:
                return [h["kind"], x]
            if h["kind"] == "withdrawn":
                return [h["kind"], None]
            if h["kind"] in ("paid", "unpaid", "corrected"):
                return [h["kind"]] + x
            return [h["kind"]]
        return {
            "season": self.season,
            "plots": plots,
            "queue": [[p["name"], i, initials(p["name"]), p["hold"],
                       (self.live_for_person(p) or {"plot": {"label": None}})["plot"]["label"]] for i, p in enumerate(line, 1)],
            "sugg": [[pl["label"], c["name"] if c else None, pos, [list(x) for x in passed]] for pl, c, pos, passed in self.suggestions()],
            "live": [[o["plot"]["label"], o["person"]["name"], today > date(o["by"])] for o in live],
            "gardeners": gard,
            "totals": [states.count("open"), states.count("offer"), states.count("gardened"), len(line),
                       sum(p["hold"] is not None for p in line), sum(today > date(o["by"]) for o in live),
                       sum(not g[8] for g in gard), sum(g[7] > 0 for g in gard), sum(g[7] for g in gard), sum(g[6] > 0 for g in gard),
                       sum(g[10] > 0 for g in gard), sum(g[10] for g in gard)],
            "preview": self.preview(),
            "plotHistory": [[entry(h) for h in self.history if h["plot"] is p] for p in self.plots],
            "personHistory": [[p["name"], [entry(h) for h in self.history
                                           if h["person"] is p or (h["kind"] == "offered" and p["added"] in h["extra"]["ids"])]]
                              for p in self.people],
        }

class Model:
    """Garden plus undo stack."""
    def __init__(self, today):
        self.g, self.stack = Garden(today), []

    def step(self, e, today):
        if e["type"] == "undo":
            if not self.stack:
                return False
            self.g = self.stack.pop()
            return True
        before = copy.deepcopy(self.g)
        try:
            self.g.apply(e, today)
        except No:
            self.g = before
            return False
        self.stack.append(before)
        if len(self.stack) > 30:
            self.stack.pop(0)
        return True

def from_legacy(old):
    """A garden built from data saved without an amount paid (spec: Upgrading older data). Gardeners and their plots only."""
    g = Garden("%d-01-01" % old["settings"]["season"])
    g.fee, g.req = old["settings"]["fee"], old["settings"]["reqQ"]
    plots = {}
    for p in old["plots"]:
        plots[p["id"]] = {"label": p["label"], "size": p["size"], "since": p["openSince"], "added": p["n"], "retired": p["retired"]}
        g.plots.append(plots[p["id"]])
    for p in old["people"]:
        g.people.append({"name": p["name"], "added": p["n"], "joined": p["joined"], "accepts": p["accepts"], "status": p["status"],
                         "hold": None, "moved": None, "move_no": 0, "plot": plots[p["plotId"]], "fee": p["fee"],
                         "amount": p["fee"] if p["paidOn"] else 0, "paid": p["paidOn"], "req": p["reqQ"], "hours": [],
                         "renewed": p["renewedSeason"]})
    return g
