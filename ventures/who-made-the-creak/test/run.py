import json, random, re, sys, pathlib, datetime
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import ref
from markdown_it import MarkdownIt
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + (ROOT/'app.html').read_text()
QUIRK = '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + (ROOT/'app.html').read_text()
URL = 'http://creak.test/'
KEY = 'who-made-the-creak:v1'
R = random.Random(20261229)
fails, n_checks = [], 0
def check(cond, what):
    global n_checks
    n_checks += 1
    if not cond:
        fails.append(what)
        if len(fails) < 15: print('FAIL', str(what)[:600])

WORDS = ['creak','Door','zed','Émile','emile','ángel','Angel','_x_','**b**','[a](b)','<img src=x onerror=window.__x=1>','"q"',"it's",'a,b','&amp;','&','#1','1.','-','+','`c`','~~s~~','|','\\','中文','𝔸','ß','!','![i](u)','http://a.example.com','a@example.com','<https://x.example.com>','()','{}','=','>']
def word(p_empty=0.15, n=3):
    if R.random() < p_empty: return ''
    return ' '.join(R.choice(WORDS) for _ in range(R.randint(1, n)))
def rurl():
    if R.random() < 0.3: return ''
    return (R.choice(['http','https','HTTP']) + '://' + R.choice(['','www.','WWW.']) + R.choice(['example.com','EXAMPLE.com','a.example.org']) + R.choice(['','',':80',':443',':8080']) + R.choice(['','/','/s/1','/s/1/','/s/1//','/S/1']) + R.choice(['','?q=A','?q=a','?u=/x/']) + R.choice(['','#f','#']))
LICS = ['cc0','by4','by3','bync4','bync3','sp','own','other','unk']
def rsound(i, ex):
    lic = R.choice(LICS)
    return dict(id=i, title=word(), author=word(), url=rurl(), lic=lic, licName=R.choice([word(0.3),'Studio NC license','Non-Commercial pack','Sync licence']) if lic=='other' else '', credit=R.choice(['yes','no','']) if lic=='other' else '',
                changes=word(0.6), pasted='', file=R.choice(['','','a.wav','A.WAV','b.ogg','<b>.wav']), date='', ex=ex)
def rproject():
    exmode = R.choice(['none','none','none','all','mix'])
    sounds = []
    for k in range(R.choice([0,1,2,3,5,8,12,20])):
        s = rsound(k+2, exmode=='all' or (exmode=='mix' and R.random()<.4))
        if not (s['title'] or s['url'] or s['file']): s['title'] = 'x'
        sounds.append(s)
    return dict(id=1, name=word(0) , sold=R.choice(['yes','no','unsure']), thankCC0=R.random()<.6, ex=False, sounds=sounds)

md = MarkdownIt('commonmark')
def md_text(src):
    toks = md.parse(src); heads, paras = [], []
    for i, t in enumerate(toks):
        if t.type == 'inline':
            lines = ['']
            for c in t.children:
                if c.type in ('text','text_special'): lines[-1] += c.content
                elif c.type in ('hardbreak','softbreak'): lines.append('')
                elif c.type in ('link_open','link_close'): pass
                else: lines[-1] += '[[UNEXPECTED %s]]' % c.type
            (heads if toks[i-1].type=='heading_open' else paras).append(lines)
    return heads, paras, {t.type for t in toks}

def compare_md(mdsrc, e, ctx):
    if not e['nlisted']: check(mdsrc == '', ('md empty', ctx)); return
    heads, paras, types = md_text(mdsrc)
    check(heads == [[e['head']]], ('md head', heads, e['head']))
    check(paras == e['plain'], ('md body', paras, e['plain'], mdsrc))
    check(types <= {'heading_open','heading_close','paragraph_open','paragraph_close','inline'}, ('md structure', types))

def route(ctx):
    ctx.route('**/*', lambda r: r.fulfill(status=200, content_type='text/html', body=QUIRK) if r.request.url == URL else r.abort())

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    ctx = br.new_context(viewport={'width':390,'height':844}); route(ctx)
    pg = ctx.new_page(); errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(URL)

    # 1. evaluate / outputs / duplicates through the page's pure functions
    for i in range(3000):
        p = rproject()
        # stored strings are always cleaned
        o = pg.evaluate('p=>{const c=window.__creak,o=c.outputs(p);return {o:{short:o.short,txt:o.txt,md:o.md,incomplete:o.incomplete,noAuthor:o.noAuthor,own:o.own,noCredit:o.noCredit,cc0Off:o.cc0Off,check:o.check,n:o.listed.length},d:c.duplicates(p).map(d=>d.label+": "+d.names.join(", ")),e:p.sounds.map(s=>c.evaluate(s,p.sold))}}', p)
        e = ref.evaluate(p); a = o['o']
        for ak, ek in (('short','short'),('txt','txt'),('incomplete','incomplete'),('noAuthor','noauthor'),('own','own'),('noCredit','nocredit'),('cc0Off','cc0off'),('check','check'),('n','nlisted')):
            check(a[ak] == e[ek], ('out', ak, a[ak], e[ek], p))
        check(o['d'] == e['dups'], ('dups', o['d'], e['dups'], p))
        lab = {'credit':'needs credit (Yes or No)','license':'license','licName':'license name','title':'sound title','author':'author','url':'source URL'}
        for s, ae in zip(p['sounds'], o['e']):
            check((ae['status'], [lab[k] for k in ae['missing']]) == ref.status(s, p['sold']), ('status', s, p['sold'], ae))
        compare_md(a['md'], e, i)
    print('evaluate cases 3000, checks', n_checks, 'fails', len(fails))

    # 2. URL keys
    for i in range(2000):
        u = rurl() or 'https://example.com'
        check(pg.evaluate('u=>window.__creak.normUrl(u)', u) == ref.url_key(u), ('url', u, ref.url_key(u)))
    for u, ok in [('javascript:alert(1)',0),('ftp://a.com',0),('https://',0),('https://a b.com',0),('https://u@a.com',0),('https://a.com:99999',0),('//a.com',0),('example.com',0),('https://a.com/<x>',1),('https://例子.example/é',1),('data:text/html,x',0),('https://a.com:65535',1)]:
        check(bool(pg.evaluate('u=>window.__creak.parseUrl(u)', u)) == bool(ok), ('valid', u))

    # 3. CSV: constructed rows with known answers, then random garbage against the state machine
    def q(v):
        if any(c in v for c in ',\n\r\t') or v.startswith('"') or v.startswith(' "') or R.random()<.3:
            return R.choice(['',' ']) + '"' + v.replace('"','""') + '"' + R.choice(['',' '])
        return v
    cellw = ['a','b c','x,y','say "hi"','12" pipe','line\nbreak','é中','', 'tab\there',"'"]
    for i in range(2000):
        rows = [[R.choice(cellw) for _ in range(R.randint(1,6))] for _ in range(R.randint(1,6))]
        eol = R.choice(['\n','\r\n','\r'])
        text = R.choice(['','\ufeff']) + eol.join(','.join(q(c) for c in r) for r in rows) + R.choice(['',eol])
        want, line = [], 1
        for r in rows:
            cl = [ref.clean(c) for c in r]
            if any(cl): want.append([line, cl])
            line += 1 + sum(c.count('\n') for c in r)
        got = pg.evaluate('t=>window.__creak.parseCSV(t)', text)
        check([[g['line'], g['cells']] for g in got] == want and not any(g['err'] for g in got), ('csv built', repr(text), want, got))
    for i in range(1000):  # tab files with four or more columns, known answers
        rows = [[R.choice(cellw) for _ in range(R.randint(4,6))] for _ in range(R.randint(1,5))]
        rows[0] = ['a', 'b c', 'x,y', 'd'] + rows[0][4:]
        tq = lambda v: '"' + v.replace('"','""') + '"' if any(c in v for c in '\t\n') or v.startswith('"') else v
        text = R.choice(['\n','\r\n']).join('\t'.join(tq(c) for c in r) for r in rows)
        want, line = [], 1
        for r in rows:
            cl = [ref.clean(c) for c in r]
            if any(cl): want.append([line, cl])
            line += 1 + sum(c.count('\n') for c in r)
        got = pg.evaluate('t=>window.__creak.parseCSV(t)', text)
        check([[g['line'], g['cells']] for g in got] == want and not any(g['err'] for g in got), ('tsv built', repr(text), want, got))
    for i in range(3000):
        text = ''.join(R.choice(['a','b',' ',',',',','"','"','\n','\r\n','\t','\ufeff','x']) for _ in range(R.randint(0,30)))
        got = pg.evaluate('t=>window.__creak.parseCSV(t)', text)
        g = [(x['line'], x['cells'], 'open' if 'never closed' in x['err'] else 'after' if x['err'] else None) for x in got]
        want = ref.parse_csv(text)
        # cells of a broken row are not used; compare line and error only for those
        norm = lambda rows: [(l, None if er else c, er) for l, c, er in rows]
        check(norm(g) == norm(want), ('csv fuzz', repr(text), g, want))

    for i in range(2000):
        text = ''.join(R.choice(['a','b',' ','\t','\t',',','"','\n','x']) for _ in range(R.randint(0,30)))
        got = pg.evaluate('t=>window.__creak.parseCSV(t)', text)
        g = [(x['line'], None if x['err'] else x['cells'], 'open' if 'never closed' in x['err'] else 'after' if x['err'] else None) for x in got]
        check(g == [(l, None if er else c, er) for l, c, er in ref.parse_csv(text)], ('tab fuzz', repr(text), g, ref.parse_csv(text)))

    # 4. license text table
    table = {'cc0':['CC0-1.0','CC0','cc0 1.0','Creative Commons 0','CC Zero','https://creativecommons.org/publicdomain/zero/1.0/','http://www.creativecommons.org/publicdomain/zero/1.0/legalcode.en'],
      'by4':['CC BY 4.0 International','Creative Commons Attribution 4.0 International License','CC-BY-4.0','Attribution 4.0','CC-BY 4.0','CC BY 4.0','cc by 4.0 ','https://creativecommons.org/licenses/by/4.0/','https://creativecommons.org/licenses/by/4.0/deed.zh_TW','Creative Commons Attribution 4.0 International'],
      'by3':['CC BY 3.0 Unported','CC BY 3.0','Attribution 3.0 Unported','https://creativecommons.org/licenses/by/3.0/'],
      'bync4':['CC BY-NC 4.0 International','Creative Commons Attribution-NonCommercial 4.0 International License','CC BY-NC 4.0','Attribution NonCommercial 4.0','Attribution-NonCommercial 4.0 International','https://creativecommons.org/licenses/by-nc/4.0/'],
      'bync3':['CC BY-NC 3.0','https://creativecommons.org/licenses/by-nc/3.0/legalcode'],
      'sp':['Sampling+ 1.0','Sampling Plus 1.0','https://creativecommons.org/licenses/sampling+/1.0/'],
      'own':['My own recording'],
      'unk':['CC BY-SA 4.0 International','CC BY-ND 3.0 Unported','CC BY-NC-SA 4.0','CC BY-NC-ND 4.0','Creative Commons Attribution-ShareAlike 4.0 International License','Creative Commons Attribution-NoDerivatives 4.0 International License','CC BY 4.0 Unported','','I don\u2019t know yet','Attribution','CC BY','cc-by','CC BY-NC','Attribution NonCommercial','Creative Commons Attribution','CC BY-SA 4.0','CC BY-ND 4.0','CC BY 2.0','CC BY 4','Sampling+','Creative Commons','https://creativecommons.org/licenses/by/3.0/us/','https://creativecommons.org/licenses/by/2.5/','https://evil.example/creativecommons.org/licenses/by/4.0/','CC0 or CC BY 4.0','public domain','constructor','__proto__']}
    for k, vs in table.items():
        for v in vs:
            m = pg.evaluate('t=>window.__creak.mapLicense(t)', v); check(m['lic'] == k, ('lic', v, m))
    m = pg.evaluate("window.__creak.mapLicense('other: Studio Pack EULA')"); check(m['lic']=='other' and m['licName']=='Studio Pack EULA', m)
    r = pg.evaluate("t=>window.__creak.readPaste(t,298)", 'title,author,url,license,changes,file\nA,b,https://example.com/1,CC0,,\nB,b,ftp://x,CC0\nC,b,,CC0,x,y,z\n,,,CC0\nD\nE')
    check([x['line'] for x in r['rows']] == [2,6], ('paste rows', r)); check([x['line'] for x in r['errors']] == [3,4,5,7], ('paste errs', r))
    r = pg.evaluate("t=>window.__creak.readPaste(t,0)", 'title,url,author\nA,https://example.com/9,c'); check(not r['headerError'] and r['rows'][0]['s']['author']=='c', r)
    r = pg.evaluate("t=>window.__creak.readPaste(t,0)", 'title,author,mood\nA,b,c'); check(r['headerError'] and not r['rows'], r)
    r = pg.evaluate("t=>window.__creak.readPaste(t,0)", 'Title\tAuthor\tSource URL\tLicense\nBang, loud\tAnn\thttps://example.com/1\tCC0-1.0'); check(r['rows'][0]['s']['title']=='Bang, loud' and r['rows'][0]['s']['lic']=='cc0', r)
    r = pg.evaluate("t=>window.__creak.readPaste(t,0)", 'a,b\n"c,d\ne,f\n\ng,h'); check(len(r['rows'])==1 and r['errors'][0]['line']==2 and r['errors'][0]['count']==3 and 'Lines 2 to 5 (3 lines)' in r['errors'][0]['msg'], r)

    # 5. the real screen: every number and every output box
    def dom():
        return pg.evaluate('''()=>({counts:document.getElementById('counts').textContent,warn:[...document.querySelectorAll('#outWarn>div')].map(e=>e.textContent),
          short:oShort.value,txt:oTxt.value,md:oMd.value,dups:[...document.querySelectorAll('#dups div')].map(e=>e.textContent),
          tags:[...document.querySelectorAll('#list li')].map(li=>[...li.querySelectorAll('.tag:not(.ex)')].map(e=>e.textContent)),img:document.querySelectorAll('#list img,#outWarn img,#dups img,#pre img').length,x:window.__x||0,
          sw:document.documentElement.scrollWidth,miss:[...document.querySelectorAll('#list li')].map(li=>[...li.querySelectorAll('div')].map(d=>d.textContent).find(t=>t.startsWith('Missing: '))||'')})''')
    def plural(n,w): return '%d %s%s' % (n,w,'' if n==1 else 's')
    for i in range(400):
        p = rproject()
        st = dict(app='who-made-the-creak', v=1, current=1, projects=[p])
        pg.evaluate('([k,v])=>localStorage.setItem(k,v)', [KEY, json.dumps(st)]); pg.reload()
        d = dom(); e = ref.evaluate(p); c = e['counts']
        check(d['counts'] == '%s: %d ready, %d missing info, %d to check before you sell.%s' % (plural(len(ref.counted(p)),'sound'), c['ready'], c['missing'], c['check'], ' A sound can be counted in both of the last two.' if any(ref.flagged(s,p['sold']) and ref.status(s,p['sold'])[0]=='missing' for s in ref.counted(p)) else ''), ('counts', d['counts'], c, p))
        w = []
        if e['incomplete']: w.append(plural(len(e['incomplete']),'sound')+' not listed because info is missing: '+'; '.join(e['incomplete']))
        if e['noauthor']: w.append(plural(len(e['noauthor']),'CC0 sound')+' not thanked because the author is empty: '+'; '.join(e['noauthor']))
        if e['check']: w.append(plural(len(e['check']),'sound')+' marked Check before you sell: '+'; '.join(e['check'])+'. Being in the credits does not settle that.')
        left = [t + ': ' + '; '.join(v) for t, v in (('your own', e['own']), ('you answered no credit needed', e['nocredit']), ('CC0 with thanks switched off', e['cc0off'])) if v]
        w.append(plural(e['nlisted'],'sound')+' listed.'+(' Left out on purpose ('+' | '.join(left)+').' if left else ''))
        check(d['warn'] == w, ('warn', d['warn'], w, p))
        check(d['short'] == e['short'] and d['txt'] == e['txt'], ('boxes', d['short'], e['short']))
        compare_md(d['md'], e, i)
        check(d['dups'] == e['dups'], ('domdups', d['dups'], e['dups']))
        N={'ready':'Ready','missing':'Missing info','check':'Check before you sell'}
        check(d['tags'] == [[N[ref.status(s,p['sold'])[0]]]+([N['check']] if ref.status(s,p['sold'])[0]=='missing' and ref.flagged(s,p['sold']) else []) for s in p['sounds']], ('tags', d['tags'], p))
        check(d['miss'] == [('Missing: '+', '.join(m)) if m else '' for m in (ref.status(s,p['sold'])[1] for s in p['sounds'])], ('miss', d['miss']))
        check(d['img']==0 and d['x']==0, ('xss', p)); check(d['sw'] <= 390, ('sideways', d['sw'], p))
    check(not errors, errors)
    br.close()
print('checks', n_checks, 'failures', len(fails))
sys.exit(1 if fails else 0)
