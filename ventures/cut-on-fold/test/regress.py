"""Review round 1 regressions: anything glued to an edit link stays an edit link; glued marks are cleaned off a template link."""
import json,random,subprocess,sys,pathlib,unicodedata
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import reference as R
rnd=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 1)
B='https://www.canva.com/design/DAFAoC3JU5c/vYi012fGrr9VPquqNkxkIg'
T=B+'/view?utm_content=DAFAoC3JU5c&utm_campaign=designshare&utm_medium=link&utm_source=publishsharelink&mode=preview'
TAILS=['」','、（請勿分享）','、','】','邀請卡','**','|','-','_','~','👍','—Invite','`','.',',',')','）','。','...','…','#','#x',';','/','//','Invite','%E3%80%8D','%20','?a=1','!','"','\u00ad','\uff0f']
EDITS=[B+'/edit',B+'/EDIT',B+'/Edit',B+'//edit',B+'/edit/',B+'%2Fedit',B+'/%65dit',B+'/%2565dit',B+'\\edit',B+'/%EF%BD%85dit',B+'/view%2F..%2Fedit',
 'canva.com/design/DAFAoC3JU5c/edit','https://www.google.com/url?q='+B+'/edit&sa=D','google.com/url?q=https%3A%2F%2Fwww.canva.com%2Fdesign%2FDAx%2Ftk%2Fedit','https://l.facebook.com/l.php?u=https%253A%252F%252Fwww.canva.com%252Fdesign%252FDAx%252Ftk%252Fedit']
PUNCT=[chr(c) for c in range(0x21,0x30000) if unicodedata.category(chr(c))[0] in 'PS']
must=[e+t for e in EDITS for t in ['']+TAILS]+['「'+B+'/edit」','**'+B+'/edit**','`'+B+'/edit`','（'+B+'/edit）']
while len(must)<len(EDITS)*len(TAILS)+6000:
    must.append(rnd.choice(EDITS)+''.join(rnd.choice(PUNCT) for _ in range(rnd.randint(1,4)))+rnd.choice(['','','邀請','x','?',' ']).strip())
CLEAN=['」','、（請勿分享）','、','】','邀請卡','**','|','-','_','~','👍','👍🏽','❤️','—Invite','`','。','，','）','.',',',')','"','”','』']
good=[T+t for t in CLEAN]+['「'+T+'」','**'+T+'**','`'+T+'`','|'+T+'|','（'+T+'）','【'+T+'】']
loose=[T+rnd.choice(PUNCT)+rnd.choice(['',rnd.choice(PUNCT)]) for _ in range(3000)]
pastes=['邀請卡 '+B+'/edit」、（請勿分享）','「'+T+'」、'+B+'/edit','**'+T+'**']
urls=must+good+loose
out=json.loads(subprocess.run(['node',str(HERE/'harness.js')],input=json.dumps({'urls':urls,'pastes':pastes,'states':[]}),capture_output=True,text=True,check=True).stdout)
bad=[]
for i,(raw,(u,v,again)) in enumerate(zip(urls,out['urls'])):
    if i<len(must):
        if v!='edit': bad.append(('edit not caught',raw,v))
    elif i<len(must)+len(good):
        if (u,v)!=(T,'template'): bad.append(('template not cleaned',raw[len(T)-8:],v))
    elif v=='template' and u!=T: bad.append(('dirty url passed as template',raw,u))
    if (u,v)!=(R.clean(raw),R.classify(R.clean(raw))) or again!=u: bad.append(('differs from reference',raw,u,v,R.clean(raw),R.classify(R.clean(raw))))
for t,a in zip(pastes,out['pastes']):
    if a!=R.paste(t): bad.append(('paste',t,a,R.paste(t)))
if [R.classify(x['url']) for x in out['pastes'][1]]!=['template','edit']: bad.append(('glued pair',out['pastes'][1]))
for x in bad[:6]: print(x)
print(f'edit_with_tail={len(must)} template_with_marks={len(good)} random_marks={len(loose)} failures={len(bad)}'); sys.exit(1 if bad else 0)
