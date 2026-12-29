"""Engine in app.html (run by node) against reference.py and against hand-written answers."""
import json,random,subprocess,sys,pathlib,collections
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import reference as R
HERE=pathlib.Path(__file__).parent
rnd=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 20261229)
ID='DAFxGK-pV1g'; TK='4DJKz0siCk1SWfrIWPyx7Q'; B=f'https://www.canva.com/design/{ID}/{TK}'
TQ='utm_content=DAFxGK-pV1g&utm_campaign=designshare&utm_medium=link&utm_source=publishsharelink&mode=preview'
T=B+'/view?'+TQ; E=B+'/edit?utm_content=x&utm_source=sharebutton'
HAND=[(T,'template'),('  '+T+'  ','template'),(T[8:],'template'),(T.replace('https','http'),'template'),('HTTPS://WWW.CANVA.COM'+T[21:],'template'),
(T+'.','template'),(T+',','template'),('<'+T+'>','template'),('('+T+')','template'),('"'+T+'"','template'),(T+'。','template'),
(f'{B}/view?mode=preview&utm_source=publishsharelink','template'),(f'https://canva.com/design/{ID}/{TK}/view/?{TQ}#1','template'),(T+'\u200b','template'),
(E,'edit'),(B+'/edit','edit'),(B+'/EDIT','edit'),(B+'/edit/','edit'),(B+'/%65dit','edit'),(B+'%2Fedit','edit'),(B+'/%2565dit','edit'),(B+'/edit?'+TQ,'edit'),(B+'/view/../edit?'+TQ,'edit'),
('https://m.canva.com/design/x/y/edit','edit'),('canva.com/design/x/edit.','edit'),('https://www.canva.com/login/?redirect=%2Fdesign%2FDAx%2Ft%2Fedit%3Fa%3D1','edit'),(B+'//edit','edit'),(B+'/view?'+TQ+'&next=/edit','edit'),
(B+'/view','view'),(B+'/view?utm_content=a&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton','view'),(B+'/view?utm_source=uniquelinks&utlId=h1','view'),(B+'/view?','view'),
('https://canva.link/abc123','short'),('canva.link/abc','short'),('https://bit.ly/3xyz','short'),
(B+'/view?mode=preview','unclear'),(B+'/view?utm_source=publishsharelink','unclear'),(B+'/view?'+TQ.replace('preview','prev'),'unclear'),(B+'/view?'+TQ+'&mode=edit','unclear'),(B+'/View?'+TQ,'unclear'),
(B+'/watch?'+TQ,'unclear'),(B+'/remix','unclear'),('https://www.canva.com/templates/EAF-abc/','unclear'),('https://www.canva.com/brand/brand-templates/EAF123','unclear'),('https://m.canva.com/design/a/b/view','unclear'),
('https://myshop.my.canva.site/x','unclear'),('https://www.canva.com:8080'+T[21:],'unclear'),('https://www.canva.com.'+T[21:],'unclear'),(B.replace(ID,'EAFxGK-pV1g')+'/view?'+TQ,'unclear'),
('https://canva.com.evil.com'+T[21:],'notcanva'),('https://evilcanva.com'+T[21:],'notcanva'),('https://www.canva.com@evil.com'+T[21:],'notcanva'),('https://www.cаnva.com'+T[21:],'notcanva'),
('https://xn--cnva-63d.com/design','notcanva'),('https://www.canva-templates.com/x','notcanva'),('https://evil.com/?u='+T,'notcanva'),('https://canva.cn'+T[21:],'notcanva'),('https://docs.google.com/d/1','notcanva'),('https://www.canva%2ecom/design','notcanva'),
('','broken'),('hello','broken'),(B[:40],'broken'),(B,'broken'),(f'https://www.canva.com/design/{ID}','broken'),(f'https://www.canva.com/design/{ID}/{TK[:10]}/view?'+TQ,'broken'),
(T[:60]+'…','broken'),(T[:60]+'...','broken'),('https://www.canva.com/design/DAF...7Q/view','broken'),('https://www.canva.com/','broken'),('https://www.canva. com/design','broken'),('https:\\\\www.canva.com','broken'),('htps://www.canva.com/x','broken'),('mailto:a@canva.com','broken'),('canva.link/','broken'),]
assert len(HAND)>=50
SCH=['https://','http://','','HTTPS://','Http://','//','htps://','https:/']
HOST=['www.canva.com','canva.com','WWW.Canva.COM','m.canva.com','canva.com.evil.com','evilcanva.com','www.canva.com@evil.com','evil.com@www.canva.com','canva.link','bit.ly','x.canva.site','www.cаnva.com','canva.cn','www.canva.com.','www.canva.com:443','canva-com.net','www..canva.com','canva','']
IDS=[ID,'DAGk-gawVlg','DAsample001','DAF','EAFxGK-pV1g',ID+'x','']
TKS=[TK,TK,TK,TK[:12],TK+'zz','']
ACT=['view','view','view','edit','Edit','watch','remix','template','%65dit','view謝謝','view/謝','view&nbsp;','ed it','%u002Fedit','view/','edit/','view/../edit','']
PAR=['utm_content='+ID,'utm_campaign=designshare','utm_medium=link2','utm_source=publishsharelink','utm_source=sharebutton','utm_source=uniquelinks','utm_source=other','mode=preview','mode=preview','mode=edit','Mode=preview','utlId=h1','謝謝','q=謝','a=(1)','x=#&','q=中文','r=%2Fedit','']
WRAP=[('',''),('',''),(' ',' '),('<','>'),('(',')'),('"','"'),('','.'),('',','),('','!'),('','...'),('','…'),('\t','\n'),('','\u200b'),('','。'),('[',']'),('',')')]
def one():
    host=rnd.choice(HOST[:3]) if rnd.random()<.55 else rnd.choice(HOST)
    path=rnd.choice(['/design/{}/{}/{}']*8+['/design/{}/{}','/templates/{}','/{}','/','//design/{}/{}/{}']).format(rnd.choice(IDS[:3]) if rnd.random()<.8 else rnd.choice(IDS),rnd.choice(TKS),rnd.choice(ACT))
    ps=rnd.sample(PAR,rnd.randint(0,6))
    if rnd.random()<.4: ps=[p for p in ps if not p.startswith(('mode','utm_source'))]+['utm_source=publishsharelink','mode=preview']; rnd.shuffle(ps)
    u=rnd.choice(SCH[:5] if rnd.random()<.85 else SCH)+host+path+(('?'+'&'.join(ps)) if ps else '')
    a,b=rnd.choice(WRAP); u=a+u+b
    if rnd.random()<.04: u=u[:rnd.randint(1,len(u))]
    if rnd.random()<.03: i=rnd.randrange(len(u)+1); u=u[:i]+rnd.choice(' \\\u00a0\u200b%…')+u[i:]
    return u
urls=[h[0] for h in HAND]+[one() for _ in range(20000)]
TXT=['Step.','Edit your copy','File/Edit','canva.com','www.canva.com/design/','DAGabcDEF01/','Zx9_abcdEFGH-ijklMNOP1','/','view','/edit','ed it','edit','\n',' ',' ','.','謝謝','%2F','%u002F','&#47;','&nbsp;','https://','?mode=preview','／ｅｄｉｔ']
def txt():
    r=rnd.random()
    if r<.55: return rnd.choice(['A','','Call me','P','囍'])
    if r<.6: return 'copy '+one()
    if r<.8: return 'see https://www.canva.com/design/DAGabcDEF01/'+rnd.choice(['Zx9_abcdEFGH-ijklMNOP1/','','Zx9_abcdEFGH-ijklMNOP1\n/','Zx9_abcdEFGH-ijklMNOP1%2F'])+rnd.choice(['edit','ed it','view','e\ndit','EDIT then','view and edit','view, or File/Edit'])
    return ''.join(rnd.choice(TXT) for _ in range(rnd.randint(1,9)))
WORDS=['Invite','RSVP','5x7','1.','-','：','喜帖','🎉','Menu:','|','see','this','here','(A4)','=>','']
def pline():
    parts=[rnd.choice(WORDS) for _ in range(rnd.randint(0,4))]
    for _ in range(rnd.choice([0,1,1,1,2])): parts.insert(rnd.randint(0,len(parts)),one() if rnd.random()<.8 else 'note:'+T)
    return rnd.choice(['',' ','\t']).join(parts) if rnd.random()<.1 else ' '.join(parts)
pastes=['\n'.join(pline() for _ in range(rnd.randint(1,5))) for _ in range(3000)]
good=[T,T.replace(ID,'DAGk-gawVlg'),E,B+'/view','https://canva.link/a','https://evil.com/a','https://www.canva.com/x']
states=[]
for n in range(3000):
    links=[]
    for i in range(rnd.choice([0,1,2,3,5,9,80 if n%100==0 else 4])):
        url=rnd.choice(good) if rnd.random()<.7 else R.clean(one())
        v=R.classify(url)
        tick=rnd.choice([None,{'sig':f'{url}|{v}|0','date':'2026-12-31'},{'sig':f'{url}|{v}|1','date':'2027-01-01'},{'sig':'old|view|0','date':'2026-12-29'}])
        links.append({'id':f'l{i}','url':url,'name':txt() if rnd.random()<.15 else '','note':txt() if rnd.random()<.1 else '','pro':'','tick':tick,'sample':rnd.random()<.1})
    states.append({'shop':rnd.choice(['A','',' ','Sample Paper Studio']) if rnd.random()<.9 else txt(),'product':rnd.choice(['P','','Sample: Wedding Invitation Set','囍']) if rnd.random()<.9 else txt(),'steps':txt(),'contact':txt() if rnd.random()<.3 else '','links':links})
out=json.loads(subprocess.run(['node',str(HERE/'harness.js')],input=json.dumps({'urls':urls,'pastes':pastes,'states':states}),capture_output=True,text=True,check=True).stdout)
bad=[]; dist=collections.Counter()
for i,(raw,(u,v,again)) in enumerate(zip(urls,out['urls'])):
    dist[v]+=1
    if (u,v)!=(R.clean(raw),R.classify(R.clean(raw))): bad.append(('url',raw,u,v,R.clean(raw),R.classify(R.clean(raw))))
    if again!=u: bad.append(('not idempotent',raw,u,again))
    if i<len(HAND) and v!=HAND[i][1]: bad.append(('hand',raw,v,HAND[i][1]))
    if v=='template':  # independent safety net: what a "safe" answer must always look like
        import urllib.parse as P
        s=P.urlsplit(u); q=P.parse_qs(s.query)
        if not(s.netloc in('canva.com','www.canva.com') and s.path.rstrip('/').endswith('/view') and '/edit' not in P.unquote(P.unquote(u)).lower() and q.get('mode')==['preview'] and q.get('utm_source')==['publishsharelink']): bad.append(('UNSAFE',raw,u))
for t,a in zip(pastes,out['pastes']):
    if a!=R.paste(t): bad.append(('paste',t,a,R.paste(t)))
cells=0
print('states_with_text_edit',sum('textedit' in a['why'] for a in out['states']),'of',len(states))
for s,a in zip(states,out['states']):
    b=R.evaluate(s); cells+=len(s['links'])
    if a!=b: bad.append(('state',s,a,b))
for x in bad[:8]: print(x)
print(f'hand={len(HAND)} random_urls={len(urls)-len(HAND)} pastes={len(pastes)} states={len(states)} links_in_states={cells} mismatches={len(bad)}')
print(dict(dist)); sys.exit(1 if bad else 0)
