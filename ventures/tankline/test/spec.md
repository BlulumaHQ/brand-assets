# Tankline: calculation rules (written before the code)

## 1. Volumes and units
- A stored volume is {n, u}: n = whole tenths as typed (0.1 steps), u = "gal" (US gallon) or "L". null = not filled.
  Switching the screen unit never rewrites a stored volume, so there is no back-and-forth drift.
- All arithmetic uses whole "base units" of 1e-10 L: 0.1 L = 1,000,000,000; 0.1 gal = 3,785,411,784
  (1 US gal = 3.785411784 L). Every sum is an exact integer.
- Limit: 0 <= volume <= 10,000 gal. Tank size > 0. 0 <= reserve < tank size. 0 <= water at start <= tank size.
  A vehicle amount, override, actual use or partial refill may be 0 (a waterless wash is real) except a partial refill, which must be > 0.
- Typed text: digits with at most one decimal after a dot. Comma, minus, words, 2+ decimals are refused.
- Display (1 decimal of the screen unit), one rule per kind of quantity on every screen and box: water HELD (tank size,
  reserve, start, levels, water left) rounds DOWN; water NEEDED or USED (uses, add, short, won't fit) rounds UP.
- Tolerance T = just under 0.1 of the screen unit: a smaller gap is only rounding between units. Short only if
  reserve - (level - use) > T (level then stays at the reserve); too big only if use > C - R + T; overflow only if > T.
- "Put this refill in the route" stores the exact calculated amount (base units, u = "b"), not the rounded text.
- A typed number is only a preview while you are in the box. It is saved when you leave the box (or press Enter,
  use a button, or close the page) and only if the WHOLE text is accepted; otherwise the old value stays and no
  answer is shown while the red message is up.

## 2. Empty is not zero
- Tank size, reserve, or the day's water at start not filled: no answer; the screen says which.
- A stop's water = its actual use (only if marked done), else its own override, else its vehicle type's amount.
  If none is filled (or the type was removed): "no water amount, can't work it out". Never 0.
- A partial refill with no amount is unknown in the same way.
- Any box holding text that was refused: no answer until fixed.

## 3. The route
The day's rows in list order: stops and refills. Times are notes only; they do not reorder.
Stops are numbered 1.. (refill rows are not numbered). C = tank, R = reserve, start S.
- Refill "fill up": level = C. Refill "add a": level = min(C, level + a); if level + a > C the row says how much does not fit.
- Unknown: an unfilled stop or refill makes the level unknown from there until the next "fill up" refill.
- Done stop: after = level - use, floored at 0. Never asks for a refill (it already happened). If use > level it says
  the numbers don't add up; if it went under the reserve it says so.
- Not-done stop, use <= C - R: enough when level - use >= R (exactly equal is enough). Otherwise a refill is needed
  "before stop n" (the latest possible moment), and the walk goes on as if it was done with the amount below.
- Not-done stop, use > C - R: does not fit in one tank even when full. Short by use - (C - R). Fill to C before it
  (listed as a needed refill if level < C). Later numbers assume the extra water came from somewhere else and you
  leave that stop with exactly the reserve.

### Order of events (what "water now" means)
- What already happened is counted first, then what is still to do; each group keeps list order.
  Happened = every Done stop, and every refill whose next stop down the list is Done (it is the refill "before" that stop,
  even if a not-done stop sits above it). Every other row, including a refill at the end of the list, is still to do.
- So water now = start - done use + happened refills (fill up / add, capped at C, floored at 0, in list order).
  Refill rows that happened say "Counted as done". If a not-done stop sits above a done one, the answer says done stops
  are counted first.

### Gaps
- A not-done stop whose level is unknown (own amount missing, or an amount missing before it) is never called enough:
  the answer names the missing amounts and the stops it can't tell about, and says "Can't tell yet" if nothing else is needed.
  A too-big stop among them is still named (that needs no level).
- "Water lasts through stop k" names only a not-done stop. After a gap before the first needed refill it says
  "Counting from the fill-up after stop b".

## 4. How much to add (the definition)
The app plans the fewest refills, each as late as possible. Each amount is the LEAST that reaches the next needed
refill (or the end of the day), and it assumes the needed refills above it added only their least amount, not a full tank.
The headline says "add at least X to get through stop m" (m = last stop that refill covers) and, when m is later,
"stop n alone needs at least reserve + its use - level". At a short stop i: take the furthest row m such that rows i..m can be done from one refill not above C (refill rows the
user already placed count). target = smallest level that does rows i..m keeping the reserve at every stop (only still-to-do rows are here);
add = target - level. A later too-big stop ends the range: it is never "got through", so nothing is added earlier for it
(it gets its own "fill up first").
If the range was cut off by an unknown row, the amount is marked "only counts up to the unknown row".

A row with a needed refill shows its levels as "With that refill: ...". With 2+ amounts the screen says they build on each other.

## 5. Headline (first match)
1 setup missing or a refused box. 2 no stops that day. 3 every stop done: "All stops done" + water left (or unknown).
4 first needed refill / too-big stop among still-to-do rows: "Refill before stop n" (or "Stop n does not fit in one tank"),
  with the least amount and the later ones listed; "water lasts through stop k" (k = last not-done stop before it; none:
  "not enough for the first stop" / "for stop n"). Gaps are listed as in section 3.
5 any not-done stop that can't be judged, or level unknown at the end: "Can't tell yet".
6 else "Enough water for all N stops" + left at the end and the reserve.

## 6. Days
Local calendar dates (yesterday, today, tomorrow built with year/month/day, never by adding milliseconds).
Each date has its own water at start and rows. The screen rolls over at midnight. Older days stay in the backup file.

## 7. Sample data
Sample rows and sample water-at-start follow today/tomorrow until touched. Editing or moving a thing makes it yours.
Clear sample data removes untouched sample rows, tank numbers, start water and unused sample vehicle types. A sample
vehicle type that one of your stops uses is kept, with its amount emptied (you must type your own).

## 8. Other rules
- Stop times out of list order: a note and a "Sort by time" button (timed stops swap among their own places; refills and
  untimed stops stay). Nothing moves by itself.
- Clear sample data: the banner names your stops that use sample vehicle amounts; clearing writes those amounts on the
  stops themselves before emptying the sample type.
- On Today, yesterday's own stops are listed (done / not done). A half-typed time never wipes the saved time.
