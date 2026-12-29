"""Independent model of test/spec.md. Written from the spec, not from app.html."""
import datetime as dt
US=[10000,5000,2000,1000,500,100,25,10,5,1]
CA=[10000,5000,2000,1000,500,200,100,25,10,5]
MON="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
WD="Mon Tue Wed Thu Fri Sat Sun".split()

def money(c):
    return ("-" if c<0 else "")+f"${abs(c)//100:,}.{abs(c)%100:02d}"
def round5(c):
    last=c%10
    return c+{0:0,1:-1,2:-2,3:2,4:1,5:0,6:-1,7:-2,8:2,9:1}[last]
def breakdown(c,country):
    out=[]
    for v in (US if country=="US" else CA):
        n,c=divmod(c,v)
        if n: out.append([v,n])
    return out,c
def date(ts): return dt.datetime.fromtimestamp(ts/1000).date()
def when(ts):
    d=dt.datetime.fromtimestamp(ts/1000)
    return f"{MON[d.month-1]} {d.day} {d.hour%12 or 12}:{d.minute:02d} {'AM' if d.hour<12 else 'PM'}"

class Model:
    def __init__(self):
        self.country="US"; self.round=False; self.items={}; self.shifts=[]; self.order={}
    def open(self):
        return next((s for s in self.shifts if s["end"] is None),None)
    def total(self):
        return sum(self.items[i][1]*q for i,q in self.order.items())
    def set_country(self,c):
        self.country=c; self.round=(c=="CA")
    def add(self,i,n):
        if i not in self.items: return False
        q=self.order.get(i,0)+n
        if q>99: return False
        if q<1: self.order.pop(i,None)
        else: self.order[i]=q
        return True
    def start(self,who,opening,now):
        if self.open(): return False
        self.shifts.append(dict(who=who,start=now,opening=opening,end=None,kept=None,counted=None,first=None,moves=[],sales=[]))
        return True
    def keep(self,now):
        s=self.open()
        if not s: return False
        s["kept"]=date(now); return True
    def complete(self,method,received,now):
        s=self.open()
        if not self.order or not s: return False
        if date(s["start"])!=date(now) and s["kept"]!=date(now): return False
        total=self.total()
        due=round5(total) if method=="cash" and self.round else total
        if method=="cash":
            if received is None or received<due: return False
            if self.country=="CA" and received%5: return False
        lines=[(self.items[i][0],self.items[i][1],self.order[i]) for i in self.items if i in self.order]
        s["sales"].append(dict(t=now,lines=lines,method=method,total=total,due=due,void=False))
        self.order={}
        return True
    def move(self,k,d,amount,reason,now):
        s=self.shifts[k]
        if s["end"] is not None or len(s["moves"])>=100: return False
        s["moves"].append((d,amount,reason)); return True
    def close(self,k,counted,now):
        s=self.shifts[k]
        if s["end"] is not None: return False
        s["end"]=now; s["counted"]=counted; return True
    def recount(self,k,counted):
        s=self.shifts[k]
        if s["end"] is None: return False
        if s["first"] is None: s["first"]=s["counted"]
        s["counted"]=counted; return True
    def void(self,k,j):
        x=self.shifts[k]["sales"][j]
        if x["void"]: return False
        x["void"]=True; return True

def tally(sales):
    live=sorted([x for x in sales if not x["void"]],key=lambda x:x["t"])
    g={}
    for x in live:
        for name,price,qty in x["lines"]:
            e=g.setdefault(name.lower(),[name,0,0]); e[1]+=qty; e[2]+=price*qty
    cash=[x for x in live if x["method"]=="cash"]; oth=[x for x in live if x["method"]=="other"]
    sold=[f"- {e[0]} x {e[1]} ({money(e[2])})" for k,e in sorted(g.items(),key=lambda kv:(-kv[1][1],kv[0]))]
    return dict(n=len(live),nc=len(cash),no=len(oth),cash=sum(x["due"] for x in cash),other=sum(x["total"] for x in oth),
                rounding=sum(x["due"]-x["total"] for x in cash),sold=sold or ["- nothing"])

def expected(s):
    t=tally(s["sales"])
    return s["opening"]+t["cash"]+sum(a if d=="in" else -a for d,a,_ in s["moves"])
def status(s):
    if s["end"] is None: return "Not counted yet"
    d=s["counted"]-expected(s)
    return "Matches" if d==0 else ("Short " if d<0 else "Over ")+money(abs(d))

def text(m,day):
    shifts=sorted([s for s in m.shifts if date(s["start"])==day or any(date(x["t"])==day for x in s["sales"])],key=lambda s:s["start"])
    sales=[x for s in m.shifts for x in s["sales"] if date(x["t"])==day]
    t=tally(sales); voided=sum(x["void"] for x in sales)
    L=[f"Float Forty: {WD[day.weekday()]} {MON[day.month-1]} {day.day}, {day.year}".replace(f"{WD[day.weekday()]} ",f"{WD[day.weekday()]} ",1),
       f"Day total: {t['n']} sale{'' if t['n']==1 else 's'}, cash {money(t['cash'])}, other payment {money(t['other'])}, voided {voided}"]
    if t["rounding"]: L.append("Cash rounding: "+("+" if t["rounding"]>0 else "")+money(t["rounding"]))
    L+=["Sold:"]+t["sold"]
    for s in shifts:
        r=tally(s["sales"])
        inn=sum(a for d,a,_ in s["moves"] if d=="in"); out=sum(a for d,a,_ in s["moves"] if d=="out")
        L+=["",f"Shift: {s['who'].strip() or 'no name'}, {when(s['start'])} to {'now (open)' if s['end'] is None else when(s['end'])}",
            f"Opening cash {money(s['opening'])}",f"Cash sales {money(r['cash'])} ({r['nc']})",f"Other payment {money(r['other'])} ({r['no']})",
            f"Money added {money(inn)}",f"Money taken out {money(out)}",f"Should be in the box {money(expected(s))}"]
        if s["end"] is not None: L.append(f"Counted {money(s['counted'])}")
        L.append(status(s))
        if s["first"] is not None: L.append(f"First count was {money(s['first'])}")
        L+=["Sold:"]+r["sold"]
        L+=[f"Money {d}: {money(a)}, {why}" for d,a,why in s["moves"]]
        L+=[f"Voided: {money(x['due'])} {x['method']}, {when(x['t'])}" for x in s["sales"] if x["void"]]
    return "\n".join(L)
