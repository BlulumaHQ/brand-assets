#!/bin/sh
# Sanity check that compare.py can fail: break one rule at a time in a temp copy.
set -e
T=$(mktemp -d); mkdir $T/test; cp reference.py harness.js compare.py $T/test/
for m in "s/if(r)return {code:'noreply'/if(false)return {code:'noreply'/" "s/return !o.outcome&&today>o.replyBy/return !o.outcome\&\&today>=o.replyBy/" "s/a.openSince,b.openSince/b.openSince,a.openSince/" "s/if(found)taken\[found.id\]=plot.label;/;/" "s/seasonOf(h.date)===s.settings.season?h.q:0/h.q/" "s/e.replyBy>=today||e.pastOk===true/true/" "s/s.settings.onNoReply==='end'/s.settings.onDecline==='end'/" "s/owes:Math.max(0,p.fee-p.paid)/owes:p.paidOn?0:p.fee/" "s/(p.paidOn?p.fee:0):p.paid/(0):p.paid/" "s/p.paid+=amt;/p.paid=amt;/" "s/if(ov){v.over+=ov;v.overN++}/;/" "s/if(p.fee!==s.settings.fee)v.feeDiffN++;/;/"; do
  sed "$m" ../app.html > $T/app.html
  if python3 $T/test/compare.py 150 >/dev/null 2>&1; then echo "NOT CAUGHT: $m"; else echo "caught: $m"; fi
done
rm -rf $T
