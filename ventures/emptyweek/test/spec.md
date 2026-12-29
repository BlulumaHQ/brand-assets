# Emptyweek rules (written before the app; test/reference.py is written from this file only)

Arithmetic only: no market forecast, no investment, legal, tax or rent-control advice.

## Units
- Dates are calendar dates (year 2000..2100 for anything typed or imported). Day counts use the calendar only,
  so clock changes (DST) do not exist. "Today" is the device's local date.
- Money is whole cents. Internally one "tick" = 1/377580 of a cent (377580 = lcm(28,29,30,31), also divisible
  by 7), so every daily amount is a whole number of ticks. Nothing is rounded before display.
- addMonths(d, k): same day number k months later; if that month is shorter, its last day.

## Inputs (same limits for typing and import)
- vacancy: name 1-60 (not blank); ready date A; comparison length asked, 1..36 whole months;
  holding cost per month H 0..100,000 (paid whether empty or rented);
  extra cost per empty week W 0..100,000 (paid only while empty).
- 1..4 offers. Offer 1 is the "offer in hand", the others are "waiting" options.
  name 1-40; monthly rent R 1..100,000 (at most 2 decimals); lease 1..36 whole months;
  free weeks F 0..26 whole; one-time cost C 0..100,000.
  Offer in hand: move-in date M, M >= A. Waiting option: whole weeks w 0..156, M = A + 7w days.
- At most 10 vacancies.

## Comparison period (same for every offer)
N = min(asked months, shortest lease among the offers). E = addMonths(A, N). Counted days are A <= day < E.
Reason: no lease can then end inside the period (every M >= A), so nothing is assumed about what happens after
a lease ends. When N is below the asked length the screen says so. Rent on or after E is counted for nobody.
Period month k (0..N-1) is addMonths(A,k) <= day < addMonths(A,k+1).

## Money per offer
- Each rented day earns R / (number of days in that day's calendar month). A full calendar month earns exactly R.
  Because a day's amount does not depend on M, a later move-in can never raise an offer's net, so the break-even
  day below is a true boundary. (An earlier version prorated by lease month; testing showed the total could then
  rise slightly as M moved later, which made "never" claims false in rare cases.)
- Days M .. M+7F-1 earn nothing (free weeks at the start).
- Empty days are A <= day < min(M,E); each costs W/7. Free days are not empty days.
- H is charged once for each period month. C is charged once, in the period month holding M, or in the last
  period month if M >= E.
- net = rent collected - empty-week costs - C - N*H. This is what "collects" means. It can be negative.

## Rounding
Round half away from zero, to the cent, only for display. Month rows: row k shows round(total through month k)
- round(total through month k-1), so the rows always add to the shown total. All comparisons (who is ahead,
ties, break-even, needed rent) use the shown (rounded) net totals. Shown difference = difference of shown totals.

## Main answer
Highest net among all offers. If several share it: "same to the cent" wording, naming them. Otherwise the winner
and its lead over the offer in hand (if the offer in hand wins: its lead over the next highest).
With only one offer there is no comparison, just its total.
Each waiting option is also compared with the offer in hand: ahead / behind / same.

## Break-even day (per waiting option)
net(d) = that option's net with M = A + d days, everything else unchanged. d runs 0 .. (E - A) days.
- If net(0) < net of the offer in hand: "never": behind even if rented on the ready date.
- Else the first d where net(d) < offer in hand is found by checking every day in order; break-even d* = that
  d - 1: moving in on A+d* still collects at least as much; one day later collects less.
- If no d up to E-A is below: "not reached inside the period".
d* is shown as a date, as weeks + days after A, and as days after (or before) the offer-in-hand move-in date.

## Needed rent (per waiting option, at its own w)
Smallest monthly rent in whole cents, 0..100,000,000 cents, for which its net >= the offer in hand's net.
If above $100,000: "more than $100,000". If even the top of the range is not enough (no paid day before E and
not ahead at zero): "no rent is enough". If 0 works: "any rent".

## Week slider
For one chosen waiting option: difference net(7w) - offer in hand for w = 0 .. min(156, ceil((E-A)/7)).

## Words
Never "best" or "guaranteed". The weeks a waiting option needs are the user's own guess.

## Sample data
One vacancy, ready today, ask 12 months, H $400, W $35; offer in hand $2,350, move-in A+7, lease 12, C $0;
waiting option $2,500, w=6, lease 12, C $150. Its dates follow today until the user changes anything in it
(judged by the action, not by comparing values).

## Worked example by hand
A = 2027-01-01, 12 months, H=0, W=0, offer $2,350 moving in on A: 12 x 2,350 = 28,200.
Waiting $2,500 moving in 2027-02-01: 11 x 2,500 = 27,500, behind by 700.
(These are also the figures in a property manager's public example.)
Break-even for $2,500 against $2,350: moving in 2027-01-23 (d*=22) gives 11 full months (27,500) plus Dec 23-31,
9 of 31 days (725.81) = 28,225.81. One day later gives 8 days (645.16) = 28,145.16, under 28,200.

## Saving, names and wording (added after acceptance review)
- A typed value is previewed but stored only when the field is left, on Enter, or when the page is left, reloaded or hidden. Invalid values are
  never stored; if another tab saves and the page is rebuilt while typing, the value being typed is dropped.
- The first change to the sample vacancy removes " (sample)" from its default name (not from a name the user typed).
- A new waiting option is named "Wait option n", n >= its position, not already used. Card title = that name.
  Offers with the same name are shown with " (#position)".
- Every main answer starts "Over N months, ". When some but not all offers tie for first, it says how much more
  they collect than each other offer. A shortened period names the offer(s) whose lease length caused it.
- Needed rent: if the move-in is on or after E, or free weeks run to E or beyond, say that no rent is counted
  instead of a rent figure.
- "No wait breaks even with these terms" if the offer in hand or that option has free weeks or a one-time cost,
  otherwise "at this rent".
