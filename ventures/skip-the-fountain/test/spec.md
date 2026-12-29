# Skip the Fountain - rules

## Inputs
- Tour: name (optional, <=60 characters), start and finish clock times, group pace (slower or faster, whole percent;
  slower 0-200, faster 0-50; blank is refused, never assumed 0).
- Tour length D = (finish - start) mod 1440 minutes. D = 0 is refused. D > 720 (12 h) is refused. A finish earlier
  than the start on the clock means the tour crosses midnight; times after midnight are marked "(next day)".
- Up to 15 stops in order: name (optional), planned minutes p (0-240), shortest minutes s (0-p), walk from the
  stop before w (0-120; for stop 1, from the meeting point), optional walk "if the stop before is skipped" d (0-120),
  must keep / can skip. All whole numbers. p, s, w are required. A stop with every box blank is not counted.
- The last stop is where the tour ends: it is never skipped (it may be shortened to its shortest).
- Position: the stop being left L (0 = not left the meeting point) and a clock time. None set = stop 0 at the start time.
  Minutes from start T = (time - start) mod 1440; if T > 1260, T - 1440 (so up to 3 h before the start counts as early).

## Walking
The plan goes from the position L to the kept stops in order. Raw leg from a (L or the previous kept stop) to kept stop j:
- nothing skipped between: w_j;
- exactly one stop skipped (j-1) and d_j typed: d_j;
- otherwise: w_(a+1) + ... + w_j (all the walks added together; d is not used for two or more skipped in a row).
Walk minutes = ceil(raw x (100 + pct) / 100) for slower, ceil(raw x (100 - pct) / 100) for faster. Each leg is rounded
up once, after adding. So every time on screen is a whole minute and the rows add up exactly.

## Change nothing
All remaining stops, planned minutes: finish0 = T + legs + sum p. late0 = finish0 - D.

## Plan
A = D - T. K = set of remaining stops kept; it contains every must-keep stop and the last stop.
K fits if legs(K) + sum of s over K <= A. cut(K) = max(0, legs(K) + sum p - A).
If any K fits, choose among fitting K by, in order:
1. fewest skipped stops;
2. fewest minutes trimmed, cut(K);
3. most talk minutes kept (sum p over K - cut);
4. skips that come later: compare the skipped stop numbers in rising order; at the first difference the larger wins.
If none fits ("even the shortest version is late"), every talk is at its shortest and K is chosen by: least
legs + sum s; then fewest skips; then most planned minutes over K; then rule 4. Late by = T + legs + sum s - D.

## Spreading the trim
Take one minute at a time from the kept stop that still has the most trimmable minutes (p - s - already taken);
on a tie, the later stop. Repeat cut times. Must-keep stops can be trimmed, never below s.

## Clock rows
arrive = previous leave (or position time) + walk; leave = arrive + talk. Talks are never lengthened to use spare time.

## Editing and data
Walks describe a pair of stops. After a delete, move or sample clear: a stop whose previous stop changed gets its
walk blanked (except: after deleting one stop, its typed d becomes its walk) and its d blanked; a stop whose
two-before changed gets d blanked. Nothing is filled with a guess. Deleting the stop being left resets the position.
Clear sample data removes stops never changed, blanks tour settings never changed, and resets a sample position.

## Worked example (the sample tour)
10:00-12:30, 10% slower. Leaving stop 3 at 11:12. Remaining planned 4..7 walks 6, 9, 7, 10; talks 8, 25, 15, 10:
finish0 = 72 + 90 = 162, 12 late. Only stop 4 can be skipped. Trimmable if all kept 9 < 12, so skip stop 4:
walk 3 to 5 = ceil(11 x 1.1) = 13, total 13+25+7+15+10+10 = 80, A = 78, cut 2: both from stop 5 (cushion 4, then 3).
