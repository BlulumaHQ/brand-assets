"""Reference written from SPEC.md only; shares no code with app.html."""
import re, unicodedata
from urllib.parse import urlsplit

def clean(s):
    return re.sub('[\x00-\x20\x7f-\x9f\\s\ufeff]+', ' ', s).strip(' ')

NAMES = {'cc0':'CC0 1.0','by4':'CC BY 4.0','by3':'CC BY 3.0','bync4':'CC BY-NC 4.0','bync3':'CC BY-NC 3.0','sp':'Sampling+ 1.0'}
CANON = {'cc0':'publicdomain/zero/1.0','by4':'licenses/by/4.0','by3':'licenses/by/3.0','bync4':'licenses/by-nc/4.0','bync3':'licenses/by-nc/3.0','sp':'licenses/sampling+/1.0'}

def url_key(u):
    if not u: return ''
    p = urlsplit(u)
    host = p.hostname or ''
    if host.startswith('www.'): host = host[4:]
    port = p.port
    if port is not None and port != {'http':80,'https':443}[p.scheme.lower()]: host += ':%d' % port
    body = u.split('#', 1)[0]
    after = body.split('://', 1)[1]
    cut = min([i for i in (after.find('/'), after.find('?')) if i >= 0] or [len(after)])
    rest = after[cut:]
    path, q, query = rest.partition('?')
    return host + path.rstrip('/') + q + query

def needs(s):
    return s['lic'] in ('by4','by3','bync4','bync3','sp') or (s['lic'] == 'other' and s['credit'] == 'yes')

def status(s, sold):
    miss = []
    if s['lic'] == 'unk': miss.append('license')
    if s['lic'] == 'other' and not s['licName']: miss.append('license name')
    if s['lic'] == 'other' and not s['credit']: miss.append('needs credit (Yes or No)')
    if needs(s):
        for k, n in (('title','sound title'), ('author','author'), ('url','source URL')):
            if not s[k]: miss.append(n)
    return ('missing' if miss else 'check' if flagged(s, sold) else 'ready'), miss

def flagged(s, sold):
    words = re.split('[^a-z]+', s['licName'].lower())
    typed = s['lic'] == 'other' and ('nc' in words or re.search(r'non[\s-]?commercial', s['licName'].lower()) is not None)
    return s['lic'] == 'sp' or ((s['lic'] in ('bync4','bync3') or typed) and sold != 'no')

def counted(p):
    own = [s for s in p['sounds'] if not s['ex']]
    return own or p['sounds']

def name_of(p, s):
    i = next(i for i, x in enumerate(p['sounds']) if x is s)
    return s['title'] or s['file'] or s['url'] or 'Sound %d' % (i + 1)

def k16(t): return t.encode('utf-16-be', 'surrogatepass')
def fold(t): return k16(''.join(c for c in unicodedata.normalize('NFD', t) if not unicodedata.category(c).startswith('M')).lower())

def evaluate(p):
    r = dict(counts={'ready':0,'missing':0,'check':0}, incomplete=[], noauthor=[], own=[], nocredit=[], cc0off=[], check=[])
    listed = []
    for n, s in enumerate(counted(p)):
        st, _ = status(s, p['sold'])
        if st != 'check': r['counts'][st] += 1
        if flagged(s, p['sold']): r['counts']['check'] += 1; r['check'].append(name_of(p, s))
        if st == 'missing': r['incomplete'].append(name_of(p, s)); continue
        if s['lic'] == 'own': r['own'].append(name_of(p, s)); continue
        if s['lic'] == 'other' and s['credit'] != 'yes': r['nocredit'].append(name_of(p, s)); continue
        if s['lic'] == 'cc0':
            if not p['thankCC0']: r['cc0off'].append(name_of(p, s)); continue
            if not s['author']: r['noauthor'].append(name_of(p, s)); continue
        title = s['title'] or s['file'] or '(untitled)'
        listed.append(((fold(s['author']), fold(title), k16(s['author']), k16(title), n), s, title))
    listed.sort(key=lambda x: x[0])
    head = 'Sound credits: ' + p['name']
    if counted(p) and all(s['ex'] for s in counted(p)): head += ' (EXAMPLE DATA)'
    short, blocks, plain = [], [], []
    for _, s, title in listed:
        lic = s['licName'] if s['lic'] == 'other' else NAMES[s['lic']]
        link = '' if s['lic'] == 'other' else 'https://creativecommons.org/' + CANON[s['lic']] + '/'
        first = '"%s" by %s' % (title, s['author'])
        short.append(first + ' \u2014 ' + lic + (' (modified)' if s['changes'] else ''))
        lines = [first]
        if s['url']: lines.append('Source: ' + s['url'])
        lines.append('License: ' + lic + (' \u2014 ' + link if link else ''))
        if s['changes']: lines.append('Changes: ' + s['changes'])
        blocks.append('\n'.join(lines)); plain.append(lines)
    r['short'] = '\n'.join(short)
    r['txt'] = head + '\n\n' + '\n\n'.join(blocks) + '\n' if listed else ''
    r['head'] = head; r['plain'] = plain
    r['nlisted'] = len(listed)
    d = []
    for label, key in (('Same source link', lambda s: url_key(s['url'])), ('Same file name', lambda s: s['file'].lower())):
        seen = {}
        for s in counted(p):
            k = key(s)
            if k: seen.setdefault(k, []).append(name_of(p, s))
        d += [label + ': ' + ', '.join(v) for v in seen.values() if len(v) > 1]
    r['dups'] = d
    return r

def parse_csv(text):
    """state machine: rows of (line, cells, error_kind)"""
    t = text[1:] if text.startswith('\ufeff') else text
    t = t.replace('\r\n', '\n').replace('\r', '\n')
    head, inq, fresh, k = '', False, True, 0
    while k < len(t):
        ch = t[k]
        if inq:
            if ch == '"':
                if t[k+1:k+2] == '"': k += 1
                else: inq = False
        elif ch == '"' and fresh: inq, fresh = True, False
        elif ch == '\n':
            if head.replace('\ufeff', '').strip(): break
            head, fresh = '', True
        else:
            head += ch
            fresh = ch in ',\t' or (fresh and ch == ' ')
        k += 1
    if not head.replace('\ufeff', '').strip(): head = ''  # a blank line
    tabs, commas = head.count('\t'), head.count(',')
    D = '\t' if tabs and (tabs >= commas or tabs >= 3) else ','
    rows, cells, buf = [], [], ''
    state, line, start, err = 'start', 1, 1, None
    def cell():
        nonlocal buf, state
        cells.append(clean(buf)); buf = ''; state = 'start'
    def row():
        nonlocal cells, err, start
        cell()
        if err or any(cells): rows.append((start, cells, err))
        cells, err, start = [], None, line + 1
    for ch in t:
        if state == 'skip':
            if ch == '\n': row(); line += 1
            continue
        if state == 'quoted':
            if ch == '"': state = 'quote'
            else:
                buf += ch; line += ch == '\n'
            continue
        if state == 'quote':
            if ch == '"': buf += '"'; state = 'quoted'; continue
            state = 'closed'
        if ch == D: cell()
        elif ch == '\n': row(); line += 1
        elif state == 'start' and ch == '"': buf = ''; state = 'quoted'
        elif state == 'start' and ch in ' \t': buf += ch
        elif state == 'closed':
            if ch not in (' ' if D == '\t' else ' \t'): err = 'after'; state = 'skip'
        else: buf += ch; state = 'plain'
    if state == 'quoted': err = 'open'; row()
    elif t and not t.endswith('\n'): row()
    return rows
