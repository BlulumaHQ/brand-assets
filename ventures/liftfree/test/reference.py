#!/usr/bin/env python3
"""Brute-force reference: one quarter-hour slot at a time, sets of busy slots. Compared with the engine cut out of app.html."""
import datetime as dt, json, math, os, random, subprocess, sys, pathlib
HERE=pathlib.Path(__file__).resolve().parent
Q=96; INF=10**15
def day(s): return dt.date.fromisoformat(s).toordinal()-dt.date(1970,1,1).toordinal()
def iso(n): return (dt.date(1970,1,1)+dt.timedelta(days=n)).isoformat()
def qt(s): h,m=s.split(':'); return (int(h)*60+int(m))//15
class Ref:
    def __init__(s,d): s.d=d; s.c={}; s.h={day(x) for x in d['holidays']}
    def slots(s,n):
        if n not in s.c:
            w=s.d['week'][(dt.date(1970,1,1)+dt.timedelta(days=n)).isoweekday()%7]; l=s.d['lunch']
            s.c[n]=[] if (not w['open'] or n in s.h) else [q for q in range(qt(w['from']),qt(w['to'])) if not (l['on'] and qt(l['from'])<=q<qt(l['to']))]
        return s.c[n]
    def working(s,q): return q%Q in s.slots(q//Q)
    def nxt(s,q):
        while not s.working(q): q+=1
        return q
    def walk(s,q,n):
        first=None
        while n:
            if s.working(q):
                n-=1
                if first is None: first=q
            q+=1
        return first,q
def evaluate(data,today,nowm,secs,W):
    R=Ref(data); exact=nowm+(1 if secs else 0); nowq=today*Q+math.ceil(exact/15)
    sp={}
    for j in data['jobs']:
        if j['status']=='done' or (j['status']=='parts' and not j['onLift']) or j['bay'] not in [b['id'] for b in data['bays']]: continue
        st=day(j['date'])*Q+qt(j['time']); first=R.nxt(st); n=j['minutes']//15; why=''
        a=first if j['status']=='booked' else min(first,nowq)
        if j['status']=='parts':
            if not j['partsDate']: b=INF; why='nodate'
            elif day(j['partsDate'])<today: b=INF; why='expired'
            else: b=R.walk(max(nowq,day(j['partsDate'])*Q),n)[1]
        else:
            b=R.walk(st,n)[1]
            if b*15<=today*1440+nowm: b=INF; why='overdue'
        sp[j['id']]=dict(a=a,b=b,why=why,bay=j['bay'])
    unknown={}
    for p in sp.values():
        if p['b']==INF: unknown[p['bay']]=min(p['a'],unknown.get(p['bay'],INF))
    cl={}
    for i,x in sp.items():
        for k,y in sp.items():
            if i!=k and x['bay']==y['bay'] and max(x['a'],y['a'])<min(x['b'],y['b']): cl.setdefault(i,[]).append(k)
    def busy(bay,q): return any(p['bay']==bay and p['a']<=q<p['b'] for p in sp.values())
    opts=[]
    if W:
        n=W//15
        for i,bay in enumerate(data['bays']):
            b=bay['id']
            if b in unknown: continue
            # every occupied quarter in this bay, as a set (all finishes are known here)
            occ=set()
            for p in sp.values():
                if p['bay']==b: occ.update(range(max(p['a'],nowq-Q*3),p['b']))
            work=[]; d=nowq//Q; limit=today+400; got=0; lastday=None
            def extend():
                nonlocal d
                work.extend(d*Q+x for x in R.slots(d) if d*Q+x>=nowq); d+=1
            k=0
            while got<3:
                while k>=len(work) and d<limit+1: extend()
                if k>=len(work) or work[k]//Q>=limit: break
                s=work[k]
                if s//Q!=lastday:
                    while len(work)<k+n: extend()
                    end=work[k+n-1]+1
                    # any occupied quarter in [s,end)
                    if not any(q in occ for q in range(s,end)):
                        opts.append((s*15,i,end*15,b)); got+=1; lastday=s//Q
                k+=1
    opts.sort()
    board=[]
    for d in range(today,today+14):
        cells=[]
        for bay in data['bays']:
            b=bay['id']
            jobs=sorted(i for i,p in sp.items() if p['bay']==b and any(p['a']<=q<p['b'] for q in range(d*Q,d*Q+Q)))
            if not R.slots(d): st,free='closed',None
            elif b in unknown and d>=unknown[b]//Q: st,free='blocked',None
            else: st='open'; free=15*sum(1 for x in R.slots(d) if d*Q+x>=nowq and not busy(b,d*Q+x))
            cells.append(dict(bay=b,state=st,free=free,jobs=jobs))
        board.append(dict(day=d,cells=cells))
    conv=lambda v: INF if v==INF else v*15
    def work(q): return R.working(q)
    closed={j['id']:1 for j in data['jobs'] if j['status']!='done' and j['bay'] in [b['id'] for b in data['bays']] and (j['status']=='booked' or day(j['date'])*1440+qt(j['time'])*15>today*1440+nowm) and not work(day(j['date'])*Q+qt(j['time']))}
    return dict(closed=closed,options=[dict(bay=b,s=s,e=e) for s,i,e,b in opts[:3]],
        spans={i:dict(a=conv(p['a']),b=conv(p['b']),why=p['why']) for i,p in sp.items()},
        clashes={i:sorted(v) for i,v in cl.items()},unknown={k:v*15 for k,v in unknown.items()},board=board,nowQ=nowq*15)

def rnd(r):
    hm=lambda q:'%02d:%02d'%(q//4,q%4*15)
    nb=r.randint(1,4); bays=[dict(id='b%d'%i,name='Bay %d'%i) for i in range(nb)]
    while True:
        week=[]
        for i in range(7):
            a=r.randint(0,48); z=r.randint(a+4,95)
            if r.random()<.6: a,z=32,68
            week.append(dict(open=r.random()<.75,**{'from':hm(a),'to':hm(z)}))
        if sum(w['open'] for w in week)>=2: break
    la=r.choice([48,44,32,66]); lunch=dict(on=r.random()<.6,**{'from':hm(la),'to':hm(la+r.choice([2,4,8]))})
    if not any(w['open'] and (not lunch['on'] or qt(w['to'])-qt(w['from'])>8) for w in week): lunch['on']=False
    base=r.choice([day('2026-12-29'),day('2026-12-31'),day('2027-03-13'),day('2027-10-30'),day('2028-02-28'),day('2027-01-01')])+r.randint(-2,2)
    hol=sorted({iso(base+r.randint(-3,20)) for _ in range(r.choice([0,0,1,3,6]))})
    d=dict(bays=bays,week=week,lunch=lunch,holidays=hol,jobs=[])
    R=Ref(d)
    w=week[(dt.date(1970,1,1)+dt.timedelta(days=base)).isoweekday()%7]
    edges=[0,1439,qt(w['from'])*15,qt(w['to'])*15,qt(lunch['from'])*15,qt(lunch['to'])*15]
    nowm=r.choice(edges+[r.randint(0,1439)]*4)+r.choice([0,0,0,-1,1]); nowm=max(0,min(1439,nowm))
    for i in range(r.choice([0,1,2,3,5,8])):
        st=r.choice(['booked','booked','booked','progress','parts','done'])
        dd=base+r.randint(-4,12); t=r.randint(28,72)
        j=dict(id='j%d'%i,bay=r.choice(bays)['id'],car='c',customer='',minutes=15*r.choice([1,4,8,16,36,100,r.randint(1,200)]),date=iso(dd),time=hm(t),status=st,onLift=False,partsDate='')
        if st=='parts':
            j['onLift']=r.random()<.7
            j['partsDate']=r.choice(['',iso(base-1),iso(base),iso(base+1),iso(base+r.randint(-5,10)),iso(base+3)])
        d['jobs'].append(j)
    return d,base,nowm,r.random()<.5,r.choice([None,15,60,120,480,540,1200,3000,12000,15*r.randint(1,100)])

def samples(setup,today,nowm):
    R=Ref(setup); w=[]; d=today
    while len(w)<3 and d<today+800:
        if R.slots(d): w.append(d)
        d+=1
    if len(w)<3: return []
    hm=lambda n:'%02d:%02d'%divmod(R.slots(n)[0]*15,60)
    two=len(setup['bays'])>1; b0=setup['bays'][0]['id']
    def job(i,bay,car,cust,mins,n,status,**x):
        return dict(dict(id=i,bay=bay,car=car,customer=cust,minutes=mins,date=iso(n),time=hm(n),status=status,onLift=False,partsDate='',sample=True),**x)
    opened=w[0]==today and nowm>=R.slots(today)[0]*15
    return [job('s1',b0,'Sample: blue Civic','Dana',len(R.slots(w[0]))*15+120,w[0],'progress' if opened else 'booked'),
        job('s2',setup['bays'][1 if two else 0]['id'],'Sample: white F-150','Lee',120,w[0],'parts',date=iso(today-1),onLift=two,partsDate=iso(today+3)),
        job('s3',b0,'Sample: grey RAV4','',180,w[2],'booked')]

def main():
    N=int(sys.argv[1]) if len(sys.argv)>1 else 4000
    src=(HERE.parent/'app.html').read_text()
    eng=src.split('/*ENGINE-START*/')[1].split('/*ENGINE-END*/')[0]
    r=random.Random(int(sys.argv[2]) if len(sys.argv)>2 else 7)
    cases=[rnd(r) for _ in range(N)]
    # sample jobs: every case, at its own minute, midnight and either side of that day's opening
    sc=[]
    for d,base,nowm,*_ in cases:
        R=Ref(d); o=R.slots(base)[0]*15 if R.slots(base) else 480
        sc.append([d,base,r.choice([nowm,0,max(0,o-1),o,min(1439,o+1),1439])])
    js=eng+'''
const cs=JSON.parse(require('fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify([cs.cases.map(c=>{const o=E.evaluate(c[0],c[1],c[2],c[3],c[4]);
 const spans={};for(const k in o.spans){const p=o.spans[k];spans[k]={a:p.a,b:p.b,why:p.why}}
 for(const k in o.clashes)o.clashes[k].sort();
 o.board.forEach(row=>row.cells.forEach(c=>c.jobs.sort()));
 return {options:o.options.map(x=>({bay:x.bay,s:x.s,e:x.e})),spans,clashes:o.clashes,closed:o.closed,unknown:o.unknown,board:o.board,nowQ:o.nowQ}}),cs.samples.map(c=>E.samples(c[0],c[1],c[2]))]));'''
    f=pathlib.Path('/home/claude/work/liftfree/eng.js'); f.parent.mkdir(parents=True,exist_ok=True); f.write_text(js)
    got,gots=json.loads(subprocess.run(['node',str(f)],input=json.dumps(dict(cases=cases,samples=sc)),capture_output=True,text=True,check=True).stdout)
    bad=0; stats=dict(options=0,unknown=0,clash=0,free=0)
    for i,(c,g) in enumerate(zip(cases,got)):
        e=evaluate(*c)
        stats['options']+=len(e['options']); stats['unknown']+=len(e['unknown']); stats['clash']+=len(e['clashes']); stats['closed']=stats.get('closed',0)+len(e['closed']); stats['free']+=sum(x['free'] is not None for row in e['board'] for x in row['cells'])
        for k in e:
            if e[k]!=g[k]:
                bad+=1
                if bad<=3: print('case',i,k,'ref',str(e[k])[:600],'\napp',str(g[k])[:600],'\ninput',json.dumps(c))
                break
    sbad=sum(samples(*c)!=g for c,g in zip(sc,gots))
    print(f"sample jobs: {len(sc)} cases, {sbad} mismatches, {sum(bool(g) and g[0]['status']=='progress' for g in gots)} in progress")
    bad+=sbad
    print(f'{N} cases, {bad} mismatches; compared values: {stats}')
    sys.exit(1 if bad else 0)
main()
