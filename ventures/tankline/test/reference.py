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
    """plain run of still-to-do rows (no done, no too-big, no unknown ones); False if the reserve is broken"""
    for i in range(start,stop):
        x=rows[i]
        if not x['s']: level = C if x['full'] else min(C,level+x['a']); continue
        if i in full_at: level=C
        floor=R if T else min(R,C-x['d'])   # exact search: a stop within tolerance of a full tank just needs a full tank
        if floor-(level-x['d'])>T: return False
        level=max(level-x['d'],min(R,level))
    return True
def unknown(x): return x['d'] is None if x['s'] else (not x['full'] and x['a'] is None)
def big(x,C,R,T): return x['s'] and x['d'] is not None and x['d']>C-R+T
def walk(C,R,level,rows,a,b,T):
    for x in rows[a:b]:
        if unknown(x): level=None
        elif not x['s']:
            if x['full']: level=C
            elif level is not None: level=min(C,level+x['a'])
        elif level is None: pass
        elif x['done']: level=max(F(0),level-x['d'])
        elif big(x,C,R,T): level=R
        else: level=max(level-x['d'],min(R,level))
    return level

def brute(C,R,level,rows,T):
    """rows still to do. {index: (add, cut, last index covered, stop alone)}. A too-big stop is a wall:
    nothing is ever added earlier for it."""
    plan={}; i=0
    while i<len(rows):
        x=rows[i]
        if unknown(x) or level is None:
            level=walk(C,R,level,rows,i,i+1,T); i+=1; continue
        if big(x,C,R,T):
            if C-level>T: plan[i]=(C-level,False,None,None)
            level=R; i+=1; continue
        end=i
        while end<len(rows) and not unknown(rows[end]) and not big(rows[end],C,R,T): end+=1
        cand=[k for k in range(i,end) if rows[k]['s']]
        best=None
        for size in range(len(cand)+1):
            ok=[c for c in combinations(cand,size) if sim(C,R,level,rows,i,end,set(c),T)]
            if ok: best=max(ok); break
        assert best is not None
        cur=level; pos=i
        for n,k in enumerate(best):
            cur=walk(C,R,cur,rows,pos,k,T)
            nxt=best[n+1] if n+1<len(best) else end
            lo,hi=0,int((C-cur)*10**10)
            while lo<hi:          # smallest whole base-unit amount that reaches the next refill
                mid=(lo+hi)//2
                if sim(C,R,cur+F(mid,10**10),rows,k,nxt,set(),0): hi=mid
                else: lo=mid+1
            cut = nxt==end and end<len(rows) and unknown(rows[end])
            thru=max(j for j in range(k,nxt) if rows[j]['s'])
            plan[k]=(F(lo,10**10),cut,thru,R+rows[k]['d']-cur)
            cur=walk(C,R,cur+F(lo,10**10),rows,k,k+1,T); pos=k+1
        level=walk(C,R,cur,rows,pos,end,T); i=end
    return plan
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
    T=tol(u)
    done_part=[]; todo_part=[]
    for i,x in enumerate(rows):
        following=next((y for y in rows[i:] if y['s']),None)
        (done_part if following is not None and following['done'] else todo_part).append(i)
    # play what already happened
    seen={}
    level=st
    for i in done_part:
        seen[i]=level; level=walk(C,R,level,rows,i,i+1,T)
    part=[rows[i] for i in todo_part]
    plan={todo_part[k]:(v[0],v[1],None if v[2] is None else todo_part[v[2]],v[3]) for k,v in brute(C,R,level,part,T).items()}
    total=sum(r['s'] for r in rows)
    num={i:sum(r['s'] for r in rows[:i+1]) for i in range(len(rows))}
    needs=[]; missing=[]; empties=0; blind=[]; bigblind=[]; todo=0; after_done=None
    for i in done_part+todo_part:
        it=items[i]; x=rows[i]; L=[]; row={'lines':L,'need':None,'add':None}; out['rows'][it['id']]=row
        if i in todo_part: seen[i]=level
        was=seen[i]
        if i in todo_part and i not in plan: level=walk(C,R,level,rows,i,i+1,T)
        if not x['s']:
            if unknown(x): L.append("Amount not filled in, so the water after this can't be worked out."); empties+=1
            elif x['full']: L.append(f"Leave with {S(C,u)}." if was is None else f"Arrive {S(was,u)}, leave {S(C,u)}.")
            elif was is None: L.append('Water level unknown here.')
            else:
                L.append(f"Arrive {S(was,u)}, leave {S(min(C,was+x['a']),u)}.")
                if was+x['a']-C>T: L.append(f"{S(was+x['a']-C,u,'up')} won't fit.")
            if i in done_part: L.append('Counted as done: the stop after it is done.')
            continue
        m=num[i]; todo+=not x['done']; d=x['d']
        if d is not None: L.append(('Used ' if it['done'] and it['actual'] else 'Uses ')+S(d,u,'up')+'.')
        if d is None:
            L.append("No water amount for this stop, so it can't be worked out."); missing.append((i,f'stop {m}'))
            if not x['done']: blind.append(i)
            continue
        if was is None:
            L.append('Water level unknown: an amount is missing before this.')
            if not x['done']:
                blind.append(i)
                if big(x,C,R,T):
                    t=f"on't fit in one tank: short {S(d-(C-R),u,'up')} even when full."
                    L.append('W'+t); bigblind.append((i,f'Stop {m} w'+t))
            continue
        if x['done']:
            left_=max(F(0),was-d); L.append(f"Arrive {S(was,u)}, leave {S(left_,u)}.")
            if d-was>T: L.append('That is more than was in the tank. Did you refill? Add it to the route.')
            elif R-left_>T: L.append('This went under your reserve.')
            continue
        short=d-(C-R) if big(x,C,R,T) else None
        add=None
        if i in plan:
            add,cut,end,alone=plan[i]; row['add']=int(add*10**10)
            thru=None if short is not None else num[end]
            more=f" This stop alone needs at least {S(alone,u,'up')}." if thru and thru>m else ''
            row['need']=f"Refill before this stop: add at least {S(add,u,'up')}"+(f' to get through stop {thru}' if thru else ' to fill the tank')+(' (only counts up to the row with no amount)' if cut else '')+'.'+more
            needs.append((m,it['name'],add,cut,short,i,thru,alone))
            was+=add; level=walk(C,R,was,rows,i,i+1,T)
        elif short is not None: needs.append((m,it['name'],None,False,short,i,None,None))
        lead='With that refill: arrive' if add is not None else 'Arrive'
        if short is not None:
            L.append(f"{lead} {S(C,u)}, leave {S(R,u)}."); L.append(f"Won't fit in one tank: short {S(short,u,'up')} even when full.")
        else: L.append(f"{lead} {S(was,u)}, leave {S(max(was-d,min(R,was)),u)}.")
    needs.sort(key=lambda t:t[5]); blind.sort()
    if not total: out['head']='No stops yet'; out['lines']=['Add a stop below.']; return out
    left=None if level is None else S(level,u)
    names=[n for _,n in sorted(missing)]
    if empties: names.append('a refill' if empties==1 else f'{empties} refills')
    gap=[]
    if blind:
        gap=['Missing amount: '+', '.join(names)+'.',"So it can't be told if the water is enough for stop "+', '.join(str(num[i]) for i in blind)+'.']+[t for _,t in sorted(bigblind)]
    pend=False; note=[]
    for r in rows:
        if r['s']:
            if not r['done']: pend=True
            elif pend: note=['Done stops are counted first, wherever they are in the list.']
    if not todo:
        out['kind']='wait' if left is None else 'ok'; out['head']='All stops done'
        extra=', counting refills after the last stop' if any(not rows[i]['s'] for i in todo_part) else ''
        out['lines']=['Water left is unknown: an amount is missing.' if left is None else f'About {left} left in the tank{extra}.']; return out
    ln=out['lines']
    who=lambda m,name: f'stop {m}'+(f' ({name})' if name else '')
    if needs:
        m,name,add,cut,short,i,thru,alone=needs[0]; out['kind']='bad'; out['first']=i
        if short is not None:
            out['head']=f"Stop {m} won't fit in one tank"
            ln.append((f'{name}: s' if name else 'S')+f"hort {S(short,u,'up')} even with a full tank.")
            if add is not None: ln.append(f"Fill up first: add {S(add,u,'up')}.")
        else:
            out['head']=f"Refill before stop {m}: add at least {S(add,u,'up')} to get through stop {thru}"
            if thru>m: ln.append(f"Stop {m} alone needs at least {S(alone,u,'up')}.")
            if name: ln.append(f'Stop {m} is {name}.')
        ln+=gap
        before=[j for j in blind if j<i]
        covered=[j for j in todo_part if j<i and rows[j]['s'] and (not before or j>before[-1])]
        lead=f'Counting from the fill-up after stop {num[before[-1]]}, ' if before else 'As planned, '
        ln.append(lead+(f'water lasts through stop {num[covered[-1]]}.' if covered else 'there is not enough for '+('the first stop' if m==1 else f'stop {m}')+'.'))
        for m,name,add,cut,short,i,thru,alone in needs[1:]:
            if short is not None: ln.append(f"Then {who(m,name)} won't fit in one tank: short {S(short,u,'up')}"+(f", after adding {S(add,u,'up')}" if add is not None else '')+'.')
            else: ln.append(f"Then before {who(m,name)}: add at least {S(add,u,'up')} to get through stop {thru}.")
        if sum(x[2] is not None for x in needs)>1: ln.append('Each amount counts on the refills before it adding only their own amount.')
        if any(x[3] for x in needs): ln.append('Some amounts only count up to the row with no amount.')
        ln+=note
        return out
    if blind or left is None:
        out['head']="Can't tell yet"
        ln+=gap+[('Fill in the missing amount: type it, or pick a vehicle type that has one.' if blind else 'A row has no amount. Fill it in.')]+note; return out
    out['kind']='ok'; out['head']='Enough water for '+('the 1 stop' if total==1 else f'all {total} stops')
    ln.append(f"About {left} left at the end (reserve {S(R,u)})."); ln+=note; return out
