"""Independent implementation of test/spec.md (not derived from app.html)."""
def judge(item, numbers):
    current = None; winner = None; reasons = []; gaps = []
    for line in item['bids']:
        no, amt = line['no'], line['amt']
        gaps.append(0 if current is None else amt - current)
        if no not in numbers: why = 'unknown'
        elif amt < item['start']: why = 'low'
        elif current is not None and amt == current: why = 'tie'
        elif current is not None and amt < current: why = 'lower'
        elif current is not None and amt - current < item['inc']: why = 'raise'
        else:
            why = ''; current = amt; winner = (no, amt)
        reasons.append(why)
    if not item['entered']: state = 'untyped'
    elif not item['bids']: state = 'nobids'
    else: state = 'won' if winner else 'none'
    return dict(state=state, reasons=reasons, gaps=gaps, winner=winner, check=any(reasons))

def compute(d):
    numbers = {b['no'] for b in d['bidders']}
    items = [judge(i, numbers) for i in d['items']]
    totals = dict(won=0, received=0, cash=0, check=0, other=0, still=0, back=0)
    people = []
    for b in sorted(d['bidders'], key=lambda b: b['no']):
        won = [(k, r['winner'][1]) for k, r in enumerate(items) if r['winner'] and r['winner'][0] == b['no']]
        pays = [p for p in d['payments'] if p['no'] == b['no']]
        owed = sum(a for _, a in won); paid = sum(p['amt'] for p in pays); bal = owed - paid
        for p in pays:
            totals['received'] += p['amt']; totals[p['method']] += p['amt']
        totals['won'] += owed
        if bal > 0: totals['still'] += bal; status = 'part' if paid > 0 else 'unpaid'
        elif bal < 0: totals['back'] += -bal; status = 'over'
        else: status = 'nothing' if owed == 0 and paid == 0 else 'paid'
        people.append(dict(no=b['no'], name=b['name'], won=won, owed=owed, paid=paid, balance=bal, status=status, pays=pays))
    return dict(items=items, people=people, totals=totals)
