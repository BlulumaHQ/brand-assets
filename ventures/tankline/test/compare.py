import json,random,subprocess,sys,pathlib,collections
here=pathlib.Path(__file__).parent; sys.path.insert(0,str(here))
from reference import view,plus
def V(r,hi):
    u=r.choice(['gal','gal','gal','L'])
    n=r.choice([0,r.randrange(0,hi+1),r.randrange(0,hi//50+1)*50])
    if u=='L': n=int(n*3.785411784)
    return {'n':n,'u':u}
def case(r):
    today=r.choice(['2026-12-29','2026-12-31','2027-03-13','2027-11-06','2028-02-28'])
    day=plus(today,r.choice([-1,0,0,0,1]))
    cap={'n':r.choice([350,500,650,1000,1500]),'u':'gal'}
    tidy=r.random()<.6
    res={'n':r.choice([0,50,100]),'u':'gal'}
    st={'n':r.randrange(0,cap['n']//50+1)*50,'u':'gal'}
    if not tidy: cap,res,st=V(r,1500),V(r,200),V(r,1200)
    if r.random()<.03: cap=None
    if r.random()<.02: res=None
    types=[{'id':f't{k}','name':f'T{k}','use':None if r.random()<.04 else ({'n':r.choice([50,100,150,220,300,450]),'u':'gal'} if tidy else V(r,900))} for k in range(3)]
    items=[]
    for k in range(r.choice([0,1,2,3,4,5,6,7,8,9,10,11])):
        d=day if r.random()<.9 else plus(day,1)
        base={'id':f'i{k}','date':d}
        if r.random()<.1: base={'id':f'i{k}','date':None,'sample':True,'so':r.choice([0,1])}
        if r.random()<.16:
            full=r.random()<.4
            items.append({**base,'k':'f','full':full,'amt':None if full or r.random()<.1 else {**V(r,800),'n':r.randrange(1,900)}})
        else:
            done=r.random()<.15
            items.append({**base,'k':'s','name':r.choice(['','A','Bo']),'type':r.choice(['t0','t1','t2','t0','t1','gone' if r.random()<.2 else 't2']),'time':'','tap':'','done':done,
              'use':V(r,1100) if r.random()<.12 else None,'actual':V(r,900) if done and r.random()<.5 else None})
    if r.random()<.45 and items:        # done out of order, a too-big stop between set / fill refills, gaps anywhere
        items=[]
        for k in range(r.randrange(2,10)):
            base={'id':f'i{k}','date':day}; w=r.random()
            if w<.3:
                full=r.random()<.35
                items.append({**base,'k':'f','full':full,'amt':None if full or r.random()<.08 else {'n':r.choice([r.randrange(1,900),300,400]),'u':'gal'}})
            else:
                use=None
                if w<.45: use={'n':(cap['n'] if cap else 500)+r.randrange(0,600),'u':'gal'}
                elif w>.5: use={'n':r.choice([r.randrange(0,700),220,237,300]),'u':'gal'}
                items.append({**base,'k':'s','name':r.choice(['','A']),'type':'gone' if use is None and r.random()<.6 else 't0','time':'','tap':'','done':r.random()<.3,'use':use,'actual':None})
    data={'v':1,'unit':r.choice(['gal','L']),'tank':{'cap':cap,'res':res,'sc':False,'sr':False},'types':types,'items':items,'starts':{},'ss':{}}
    if st is not None and r.random()>.02:
        if r.random()<.1 and day in (today,plus(today,1)): data['ss']={'0' if day==today else '1':st}
        else: data['starts'][day]=st
    return {'data':data,'date':day,'today':today}
N=int(sys.argv[1]) if len(sys.argv)>1 else 6000
r=random.Random(int(sys.argv[2]) if len(sys.argv)>2 else 7)
cases=[case(r) for _ in range(N)]
got=json.loads(subprocess.run(['node',str(here/'engine.js')],input=json.dumps(cases),capture_output=True,text=True,check=True).stdout)
bad=0; heads=collections.Counter(); multi=0; values=0
for i,(c,g) in enumerate(zip(cases,got)):
    w=view(c['data'],c['date'],c['today'])
    heads[w['head'].split(':')[0].split(' stop')[0]]+=1
    multi+=sum(1 for x in w['rows'].values() if x['add'] is not None)>1
    values+=len(w['lines'])+1+sum(len(x['lines'])+(x['need'] is not None) for x in w['rows'].values())
    if g!=w:
        bad+=1
        if bad<=3: print('MISMATCH',i,json.dumps(c),'\n app',json.dumps(g),'\n ref',json.dumps(w))
print(f'{N} cases, {bad} mismatches, {values} displayed lines compared, {multi} with 2+ needed refills')
print(dict(heads))
sys.exit(1 if bad else 0)
