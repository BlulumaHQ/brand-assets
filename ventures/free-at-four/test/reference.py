"""Independent cell-by-cell brute force, written from test/spec.md only."""
DAYS=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
def clock(slot):
    mins=8*60+30*slot; h=mins//60
    return f"{(h%12) or 12}:{mins%60:02d} {'AM' if h<12 else 'PM'}"
def g(n): return 'K' if n==0 else str(n)
def rng(lo,hi): return f"grade {g(lo)}" if lo==hi else f"grades {g(lo)}–{g(hi)}"
def longest(cells):
    best=0
    for d in range(7):
        run=0
        for s in range(26):
            run=run+1 if (d*26+s) in cells else 0
            best=max(best,run)
    return best
def starts(cells,k):
    return [d*26+s for d in range(7) for s in range(26) if s+k<=26 and all(d*26+s+i in cells for i in range(k))]
def windows(cells,k):
    out=[]
    for d in range(7):
        s=0
        while s<26:
            if d*26+s in cells:
                e=s
                while e<26 and d*26+e in cells: e+=1
                if e-s>=k: out.append(f"{DAYS[d]} {clock(s)}–{clock(e)}")
                s=e
            else: s+=1
    return ', '.join(out)
def analyze(data,sid):
    st=[x for x in data['students'] if x['id']==sid][0]
    k=st['minutes']//30; subj=st['subject']; gr=st['grade']; m=st['minutes']
    pool=[t for t in data['tutors'] if st.get('sample') or not t.get('sample')]
    pool.sort(key=lambda t:t['name'].lower())
    rows=[]
    for t in pool:
        mine=[l for l in data['lessons'] if l['tutor']==t['id']]
        used=set()
        for l in mine:
            ls=[x for x in data['students'] if x['id']==l['student']][0]
            for i in range(ls['minutes']//30): used.add(l['cell']+i)
        rule=[r for r in t['subjects'] if r['s']==subj]
        shared={c for c in range(182) if c in t['avail'] and c in st['avail']}
        free={c for c in shared if c not in used}
        left=t['cap']-len(mine)
        r=dict(t=t,c=len(mine),left=left,rule=rule[0] if rule else None,shared=shared,free=free)
        if not rule: r['stage']=1
        elif not (rule[0]['lo']<=gr<=rule[0]['hi']): r['stage']=2
        elif not starts(shared,k): r['stage']=3
        elif not starts(free,k): r['stage']=4
        elif left<=0: r['stage']=5
        else: r['stage']=6
        rows.append(r)
    opts=[r for r in rows if r['stage']==6]
    opts.sort(key=lambda r:(-r['left'],r['t']['name'].lower()))
    if opts:
        n=len(opts)
        return dict(status=f"{n} tutor{'s' if n>1 else ''} can take this lesson",
          options=[dict(line=f"{r['t']['name']} · {r['left']} of {r['t']['cap']} spot{'' if r['t']['cap']==1 else 's'} left",
             windows=windows(r['free'],k),starts=starts(r['free'],k),tutor=r['t']['id']) for r in opts],reason=None,checks=[])
    if not pool:
        reason='No tutors yet.'
        if data['tutors']: reason='No tutors of your own yet. Sample tutors are not offered to students you added.'
    else:
        top=max(r['stage'] for r in rows); at=[r for r in rows if r['stage']==top]
        if top==1: reason=f"Nobody teaches {subj}."
        elif top==2:
            dist=lambda r: r['rule']['lo']-gr if gr<r['rule']['lo'] else gr-r['rule']['hi']
            best=min(dist(r) for r in at)
            parts=[f"{r['t']['name']} teaches {rng(r['rule']['lo'],r['rule']['hi'])} ({best} {'grade' if best==1 else 'grades'} away)" for r in at if dist(r)==best]
            reason=f"{subj} is taught, but not for grade {g(gr)}. Closest: "+'; '.join(parts)+'.'
        elif top in (3,4):
            key='shared' if top==3 else 'free'
            best=max(30*longest(r[key]) for r in at)
            word='shares at most {x} min in a row' if top==3 else 'has at most {x} min free in a row'
            parts=[f"{r['t']['name']} "+word.format(x=best)+f", {m-best} min short" for r in at if 30*longest(r[key])==best]
            lead=f"No shared time of {m} minutes." if top==3 else "Shared time is already booked with other students."
            reason=lead+' Closest: '+'; '.join(parts)+'.'
        else:
            reason='Tutors with a free time are full. Closest: '+'; '.join(f"{r['t']['name']} has {r['c']} of {r['t']['cap']} student{'' if r['t']['cap']==1 else 's'}, one spot short" for r in at)+'.'
    checks=[]
    for r in rows:
        name=r['t']['name']
        if not r['rule']: checks.append(f"{name}: does not teach {subj}"); continue
        bad=[]
        if not (r['rule']['lo']<=gr<=r['rule']['hi']): bad.append(f"teaches {subj} for {rng(r['rule']['lo'],r['rule']['hi'])} only")
        if not starts(r['shared'],k): bad.append(f"longest shared time {30*longest(r['shared'])} min")
        elif not starts(r['free'],k): bad.append(f"shared time is booked (longest free {30*longest(r['free'])} min)")
        if r['left']<=0: bad.append(f"full ({r['c']} of {r['t']['cap']})")
        checks.append(f"{name}: "+'; '.join(bad))
    return dict(status='No tutor can take this lesson yet.',options=[],reason=reason,checks=checks)
