"""Independent reference for the rules in SPEC.md. Builds the text the page must show. Shares no code with app.html."""
import datetime
DN=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
MN='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LV={'stop':'Stops the day','wait':'Can wait'}
def pl(n,w): return f"{n} {w}{'' if n==1 else 's'}"
def nm(l): return ', '.join(p['name'] for p in l)
def lvl(s,p,j): return s['skills'].get(p['id']+'|'+j['id'],{}).get('s','none')
def dtext(days):
    l=[DN[i] for i in range(7) if days[i]]
    return 'every day' if len(l)==7 else (', '.join(l) if l else 'no set days')
def expect(s,date,ticked):
    d=datetime.date.fromisoformat(date); w=d.weekday(); P=s['people']; J=s['jobs']
    off=[p for p in P if not p['days'][w]]
    out=[p for p in P if p['days'][w] and p['id'] in ticked]
    here=[p for p in P if p['days'][w] and p['id'] not in ticked]
    rows=sorted([(0 if j['level']=='stop' else 1,i,j) for i,j in enumerate(J) if j['days'][w]],key=lambda t:t[:2])
    none=[];one=[];two=0;sn=[];so=[]
    for _,_,j in rows:
        c=[p for p in here if lvl(s,p,j)=='can']
        head=[j['name'],[LV[j['level']]]+(['example'] if j['ex'] else [])]
        if not c:
            a=[p for p in out if lvl(s,p,j)=='can']; b=[p for p in off if lvl(s,p,j)=='can']; le=[p for p in here if lvl(s,p,j)=='learning']
            t=[]
            if a:t.append(f"Can do it, but out: {nm(a)}.")
            if b:t.append(f"Can do it, but not scheduled: {nm(b)}.")
            if not a and not b:t.append('No one has this marked "Can do alone".')
            t.append(f"Learning and here: {nm(le)}." if le else 'No one who is here is learning it.')
            none.append(head+[t]); sn.append((j,t))
        elif len(c)==1:
            t=[f"Only {c[0]['name']}."]; one.append(head+[t]); so.append((j,t))
        else: two+=1
    day=f"{DN[w]}, {MN[d.month-1]} {d.day}, {d.year}"
    if not rows: summ=f"No jobs are needed on {DN[w]}." if J else 'No jobs yet. Add them below.'
    else: summ=f"{pl(len(rows),'job')} needed. Nobody can do: {len(none)}. One person can do: {len(one)}. Two or more: {two}."
    # teach next
    short=0;cands=[]
    for ji,j in enumerate(J):
        cnt=[len([p for p in P if p['days'][x] and lvl(s,p,j)=='can']) for x in range(7)]
        short+=sum(1 for x in range(7) if j['days'][x] and cnt[x]<2)
        for pi,p in enumerate(P):
            if lvl(s,p,j)=='can':continue
            g=[x for x in range(7) if j['days'][x] and p['days'][x] and cnt[x]<2]
            if not g:continue
            wt=3 if j['level']=='stop' else 1
            key=(-wt*len(g),0 if lvl(s,p,j)=='learning' else 1,-sum(1 for x in g if cnt[x]==0),ji,pi)
            text=(f"{p['name']}{' is already learning it.' if lvl(s,p,j)=='learning' else chr(32)+'can'+chr(39)+'t do it yet.'} Short days {p['name']} works: "
                  +', '.join(f"{DN[x]} ({'1 person' if cnt[x] else 'nobody'})" for x in g)+f". {LV[j['level']]}, so {len(g)} x {wt} = {pl(wt*len(g),'point')}.")
            cands.append((key,j['id'],[f"Teach {p['name']}: {j['name']}",['example'] if j['ex'] else [],[text]]))
    cands.sort(key=lambda c:c[0]); seen=[];top=[]
    for _,jid,row in cands:
        if jid not in seen and len(top)<5: seen.append(jid);top.append(row)
    teach_msg=None
    if not top: teach_msg='Add jobs first.' if not J else 'Every job has at least 2 people on every day it is needed.' if not short else 'Add people first.' if not P else 'No suggestion: nobody who could still learn works on the short days.'
    solo={}
    for j in J:
        c=[p for p in P if lvl(s,p,j)=='can']
        if len(c)==1:solo.setdefault(c[0]['id'],[]).append(j['name'])
    only=[[f"{p['name']}: {pl(len(solo[p['id']]),'job')}",['example'] if p['ex'] else [],[', '.join(solo[p['id']])]] for p in P if p['id'] in solo]
    ex=any(x['ex'] for x in P+J) or any(v['ex'] for v in s['skills'].values())
    own=any(not x['ex'] for x in P+J)
    jobcards=[[j['name'],f"Needed: {dtext(j['days'])}",f"Who can do it ({sum(lvl(s,p,j)=='can' for p in P)} alone, {sum(lvl(s,p,j)=='learning' for p in P)} learning)",
               [lvl(s,p,j) for p in P]] for j in J]
    sheet=None
    lines=[f"Cover sheet: {day}",f"Out: {nm(out) or 'nobody ticked'}",f"Not scheduled: {nm(off) or 'nobody'}",f"Here: {nm(here) or 'nobody'}"]+(['Includes example data.'] if ex else [])
    for title,l in (('Nobody here can do',sn),('One person here can do',so)):
        lines.append(f"{title} ({len(l)})")
        if not l:lines.append('None.')
        for j,t in l: lines+=[f"{j['name']} ({LV[j['level']]})"]+t+['Steps:',j['howto'] or 'No steps written yet',f"Where things are: {j['where'] or 'Not written yet'}"]
    return dict(sheet=lines,
        day=day if True else None, roll=f"Out: {nm(out) or 'nobody ticked'}. Here: {nm(here) or 'nobody'}.", sum=summ,
        off=f"Not scheduled on {DN[w]}: {nm(off)}." if off else None,
        ticks=[[p['name'],p['id'] in ticked] for p in P if p['days'][w]],
        none=none, one=one, noneHead=f"Nobody can do these ({len(none)})" if none else None, oneHead=f"Only one person here can do these ({len(one)})" if one else None,
        teach=top, teachMsg=teach_msg, only=only, onlyMsg=None if only else ('No job rests on exactly one person.' if J else 'Add jobs first.'),
        mix=ex and own, demo=ex, pcount=f"{len(P)} of 15 people.", jcount=f"{len(J)} of 60 jobs.",
        people=[[p['name'],f"Works: {dtext(p['days'])}"] for p in P], jobs=jobcards)
