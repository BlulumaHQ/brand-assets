"""Second implementation: Fractions of a litre, refills found by trying every set of places (brute force),
amounts found by binary search over a plain simulation."""
from fractions import Fraction as F
from itertools import combinations
from datetime import date, timedelta
GAL=F(3785411784,10**9)
def vol(v): return None if v is None else F(v['n'],10)*(GAL if v['u']=='gal' else 1)
def tol(u): return (GAL if u=='gal' else 1)/10-F(1,10**10)
def show(x,u,mode='down'):
    t=x/(GAL if u=='gal' else 1)*10
    n=t.numerator//t.denominator
    if mode=='up' and t!=n: n+=1
    return n
def S(x,u,mode='down'):
    n=show(x,u,mode); return f'{n//10}.{n%10} {u}'
def plus(d,k): return (date.fromisoformat(d)+timedelta(days=k)).isoformat()

def sim(C,R,level,rows,start,stop,full_at,T):
    """run rows[start:stop] with no new water except planned refills and fills at full_at; False if reserve broken"""
    for i in range(start,stop):
        x=rows[i]
        if not x['s']:
            level = C if x['full'] else min(C,level+x['a'])
            continue
        if x['done']: level=max(F(0),level-x['d']); continue
        if i in full_at: level=C
        if x['d']>C-R+T:                     # too big: must arrive with a full tank, leaves with the reserve
            if C-level>T: return False
            level=R; continue
        if R-(level-x['d'])>T: return False
        level=max(level-x['d'],min(R,level))
    return True
def region_end(rows,i):
    j=i
    while j<len(rows):
        x=rows[j]
        if (x['s'] and x['d'] is None) or (not x['s'] and not x['full'] and x['a'] is None): break
        j+=1
    return j

def brute(C,R,start_level,rows,T):
    """returns {row index: (add, cut)} for every place a refill is needed"""
    plan={}
    i=0; level=start_level
    while i<len(rows):
        if level is None:
            x=rows[i]
            if not x['s'] and x['full']: level=C
            else: i+=1; continue
        end=region_end(rows,i)
        cand=[k for k in range(i,end) if rows[k]['s'] and not rows[k]['done']]
        best=None
        for size in range(len(cand)+1):
            ok=[c for c in combinations(cand,size) if sim(C,R,level,rows,i,end,set(c),T)]
            if ok: best=max(ok); break
        assert best is not None
        places=sorted(best)
        cur=level; pos=i
        for n,k in enumerate(places):
            cur=walk(C,R,cur,rows,pos,k,T)
            nxt=places[n+1] if n+1<len(places) else end
            # smallest amount (whole base units, 1e-10 L) that reaches the next refill
            lo,hi=0,int((C-cur)*10**10)
            while lo<hi:
                mid=(lo+hi)//2
                if sim(C,R,cur+F(mid,10**10),rows,k,nxt,set(),0): hi=mid
                else: lo=mid+1
            big=rows[k]['d']>C-R+T
            cut = nxt==end and end<len(rows) and not big
            alone=R+rows[k]['d']-cur
            thru=max([j for j in range(k,nxt) if rows[j]['s'] and not rows[j]['done'] and rows[j]['d']<=C-R+T],default=None)
            cur+=F(lo,10**10); plan[k]=(F(lo,10**10),cut,thru,alone)
            cur=walk(C,R,cur,rows,k,k+1,T)
            pos=k+1
        cur=walk(C,R,cur,rows,pos,end,T)
        level=None; i=end+1 if end<len(rows) else end
        if end>=len(rows): break
    return plan
def walk(C,R,level,rows,a,b,T):
    for i in range(a,b):
        x=rows[i]
        if not x['s']: level = C if x['full'] else min(C,level+x['a'])
        elif x['done']: level=max(F(0),level-x['d'])
        elif x['d']>C-R+T: level=R
        else: level=max(level-x['d'],min(R,level))
    return level

def view(data,day,today):
    u=data['unit']; C=vol(data['tank']['cap']); R=vol(data['tank']['res'])
    st=None
    if day in data['starts']: st=vol(data['starts'][day])
    else:
        for k,v in data['ss'].items():
            if plus(today,int(k))==day: st=vol(v)
    items=[it for it in data['items'] if (plus(today,it['so']) if it.get('sample') else it['date'])==day]
    out={'kind':'wait','head':'','lines':[],'rows':{},'first':None}
    miss=[w for w,v in (('tank size',C),('reserve (0 is fine if you type it)',R),('water at start',st)) if v is None]
    bad=None
    if C is not None and C<=0: bad='Tank size must be more than 0.'
    elif C is not None and R is not None and R>=C: bad='The reserve must be smaller than the tank.'
    elif C is not None and st is not None and st>C: bad=f'Water at start is more than the tank holds ({S(C,u)}).'
    if miss or bad:
        out['head']='Fix the tank numbers' if bad else 'Fill in: '+', '.join(miss)
        if bad: out['lines']=[bad]
        return out
    types={t['id']:t for t in data['types']}
    rows=[]
    for it in items:
        if it['k']=='s':
            v=it['actual'] if it['done'] and it['actual'] else it['use'] if it['use'] else (types[it['type']]['use'] if it['type'] in types else None)
            rows.append({'s':True,'d':vol(v),'done':it['done']})
        else: rows.append({'s':False,'full':it['full'],'a':vol(it['amt'])})
    T=tol(u); plan=brute(C,R,st,rows,T)
    level=st; needs=[]; unk=[]; todo=0; n=0; total=sum(r['s'] for r in rows)
    for i,(it,x) in enumerate(zip(items,rows)):
        L=[]; row={'lines':L,'need':None,'add':None}; out['rows'][it['id']]=row
        if not x['s']:
            if not x['full'] and x['a'] is None:
                L.append("Amount not filled in, so the water after this can't be worked out."); level=None
            elif x['full']:
                L.append(f"Leave with {S(C,u)}." if level is None else f"Arrive {S(level,u)}, leave {S(C,u)}."); level=C
            elif level is None: L.append('Water level unknown here.')
            else:
                after=min(C,level+x['a']); L.append(f"Arrive {S(level,u)}, leave {S(after,u)}.")
                if level+x['a']-C>T: L.append(f"{S(level+x['a']-C,u,'up')} won't fit.")
                level=after
            continue
        n+=1; todo+= not x['done']; d=x['d']
        if d is not None: L.append(('Used ' if it['done'] and it['actual'] else 'Uses ')+S(d,u,'up')+'.')
        if d is None:
            L.append("No water amount for this stop, so it can't be worked out."); level=None
            if not x['done']: unk.append(n)
            continue
        if level is None: L.append('Water level unknown: a row above has no amount.'); continue
        if x['done']:
            L_after=max(F(0),level-d); L.append(f"Arrive {S(level,u)}, leave {S(L_after,u)}.")
            if d-level>T: L.append('That is more than was in the tank. Did you refill? Add it to the route.')
            elif R-L_after>T: L.append('This went under your reserve.')
            level=L_after; continue
        big=d-(C-R) if d>C-R+T else None
        add=None; cut=False
        if i in plan:
            add,cut,end,alone=plan[i]; row['add']=int(add*10**10)
            thru=None if big is not None else sum(r['s'] for r in rows[:end+1])
            more=f" This stop alone needs at least {S(alone,u,'up')}." if thru and thru>n else ''
            row['need']=f"Refill before this stop: add at least {S(add,u,'up')}"+(f' to get through stop {thru}' if thru else ' to fill the tank')+(' (only counts up to the row with no amount)' if cut else '')+'.'+more
            needs.append((n,it['name'],add,cut,big,i,thru,alone))
        elif big is not None: needs.append((n,it['name'],None,False,big,i,None,None))
        if big is not None:
            L.append(f"{'With that refill: arrive' if add is not None else 'Arrive'} {S(C,u)}, leave {S(R,u)}."); L.append(f"Won't fit in one tank: short {S(big,u,'up')} even when full."); level=R
        else:
            if add is not None: level+=add
            after=max(level-d,min(R,level))
            L.append(f"{'With that refill: arrive' if add is not None else 'Arrive'} {S(level,u)}, leave {S(after,u)}."); level=after
    if not total: out['head']='No stops yet'; out['lines']=['Add a stop below.']; return out
    left=None if level is None else S(level,u)
    if not todo:
        out['kind']='wait' if left is None else 'ok'; out['head']='All stops done'
        out['lines']=['Water left is unknown: an amount is missing.' if left is None else f'About {left} left in the tank.']; return out
    ln=out['lines']
    who=lambda m,name: f'stop {m}'+(f' ({name})' if name else '')
    if needs:
        m,name,add,cut,big,i,thru,alone=needs[0]; out['kind']='bad'; out['first']=i
        if big is not None:
            out['head']=f"Stop {m} won't fit in one tank"
            ln.append((f'{name}: s' if name else 'S')+f"hort {S(big,u,'up')} even with a full tank.")
            if add is not None: ln.append(f"Fill up first: add {S(add,u,'up')}.")
        else:
            out['head']=f"Refill before stop {m}: add at least {S(add,u,'up')} to get through stop {thru}"
            if thru>m: ln.append(f"Stop {m} alone needs at least {S(alone,u,'up')}.")
            if name: ln.append(f'Stop {m} is {name}.')
        ln.append(f'As planned, water lasts through stop {m-1}.' if m>1 else 'As planned, there is not enough for the first stop.')
        for m,name,add,cut,big,i,thru,alone in needs[1:]:
            if big is not None: ln.append(f"Then {who(m,name)} won't fit in one tank: short {S(big,u,'up')}"+(f", after adding {S(add,u,'up')}" if add is not None else '')+'.')
            else: ln.append(f"Then before {who(m,name)}: add at least {S(add,u,'up')} to get through stop {thru}.")
        if sum(x[2] is not None for x in needs)>1: ln.append('Each amount counts on the refills before it adding only their own amount.')
        if any(x[3] for x in needs): ln.append('Some amounts only count up to the row with no amount.')
        if unk: ln.append('No water amount for stop '+', '.join(map(str,unk))+": can't tell past that.")
        return out
    if unk or left is None:
        out['head']="Can't tell yet"
        ln.append('No water amount for stop '+', '.join(map(str,unk))+'. Pick a vehicle type with an amount, or type one.' if unk else 'A row has no amount. Fill it in.'); return out
    out['kind']='ok'; out['head']='Enough water for '+('the 1 stop' if total==1 else f'all {total} stops')
    ln.append(f"About {left} left at the end (reserve {S(R,u)})."); return out
