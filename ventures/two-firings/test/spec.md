# Two Firings rules (written before the app; test/reference.py is written from this file only)

Dates only. No firing temperatures, firing programs or kiln safety advice. The schedule is one fixed rule, not a best one.

## Inputs (same limits for typing and import; whole numbers)
Settings: throw per work day 1..500; work weekdays (at least one; 0=Sunday..6=Saturday); drying days 1..60;
bisque load 1..2000 pieces; bisque days (load to unload) 1..30; glaze pieces per work day 1..500;
glaze load 1..2000; glaze firing days 1..30; packing work days 0..30; extra for loss 0..50 %;
"kiln free from" date, optional (blank or earlier than today = today). Any blank setting = no schedule.
Orders (at most 12 of the user's own): shop 1..60 chars, item 0..60, pieces 1..2000, due date
(year 2000..2100; when typed: not before today and at most 730 days ahead),
already thrown not bisqued / bisqued not glaze fired / finished (glaze fired): 0..3000 each;
"thrown ones are dry on" date, optional (year 2000..2100; when typed: at most 730 days ahead, may be past).
An order without pieces or a due date is listed as incomplete and left out.

## Pieces and rounding
make = ceil(pieces x (100 + loss) / 100), per order (integer arithmetic, always up). All of them go through both
firings (the spare pieces are carried to the end).
done = min(finished, make); bisq = min(bisqued, make - done); thr = min(thrown, make - done - bisq);
to throw = make - done - bisq - thr.

## Priority
Earlier due date first; same date: the order higher in the list first.

## Day by day from today (at most 3650 days; an order not finished by then is "not within 10 years")
free = max(today, kiln free from). Work day = its weekday is ticked. Drying and firing count every day.
Each day t, in this order:
1. A load whose unload day is t comes out (any weekday). Bisqued pieces can be glazed from t. Glaze fired pieces are finished.
2. Thrown pieces whose dry day has arrived become dry. Pieces glazed before today can be loaded.
   On day `free`, the already-bisqued and already-finished pieces become available.
   Already-thrown pieces are dry on the order's dry date (today if that is past); if it is blank, on today + drying days
   (their real age is not known).
3. Work day: throw up to the daily number, filling orders in priority order. A piece thrown on t is dry on t + drying days.
4. Work day: glaze up to the daily number of bisqued pieces, priority order. Glazed on t = loadable from t+1.
5. Work day, t >= free, kiln empty (it is empty again on the unload day): maybe load one firing.
   For each firing kind, the "urgent order" is the first in priority that still has pieces which have not had that
   firing. The kind is ready when (a) a full load is waiting, or (b) every piece of the urgent order that has not
   had that firing is waiting (dry for bisque; glazed for glaze). The load is filled from waiting pieces in
   priority order up to the load size. If both kinds are ready, take the one whose load holds the higher priority
   order; same order in both: glaze. Unload day = t + firing days.

## Ready date, early and late
U = the day the order's last piece is finished (for pieces already finished: day `free`).
Ready = U if packing days is 0, else the P-th work day counting from U (U counts if it is a work day).
Packing has no daily limit. late = ready - due in calendar days; late <= 0 means on time (due day is on time).

## Latest start
"Start throwing by S": nothing is thrown before S; everything else is unchanged.
- All orders: take the orders that are on time when starting today. Try each work day from today in turn; S is the
  last one before the first try that makes any of those orders late. No S if none of them has pieces to throw,
  or none is on time.
- One order alone: the same, with only that order in the workshop. No S if it has nothing to throw or is late
  even alone starting today.

## Worked example
Today Mon 2027-01-04, work Mon-Fri, throw 10/day, dry 3, bisque 20 pieces 2 days, glaze 10/day, load 20,
2 days, pack 1, loss 10%. One order 18 pieces due 2027-01-29: make = 20. Throw 10 on Jan 4, 10 on Jan 5.
Dry Jan 7 and 8. Jan 7: 10 dry, not full and not all: wait. Jan 8: bisque 20, out Jan 10 (Sunday).
Jan 11 glaze 10, Jan 12 glaze 10. Jan 13 glaze load (all 20 glazed before today), out Jan 15. Pack Jan 15: ready Jan 15.

## Sample data
Sample orders are dated from today until the user changes them. Changing anything in an order or in the settings
makes that part the user's (judged by the action). Once the user has an order of their own, untouched sample
orders are not scheduled, and nothing is scheduled with untouched example settings until the user confirms or edits them.
