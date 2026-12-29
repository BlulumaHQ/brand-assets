# While You're Here - exact rules (spec v1)

## Data
- Job: name (1-80 chars), type of pro (1-40 chars), minutes (whole number 1-1440, may be blank),
  priority 1 Must / 2 Soon / 3 Someday, main (yes/no), done (blank or the local date it was marked).
  At most 100 jobs. Typed text is kept as typed; numbers are checked when read.
- Jobs belong to the same type of pro when the names match after NFKC, trimming, collapsing spaces and
  ignoring case.
- Visit numbers, one set per type of pro: call-out fee $0-10,000 and hourly rate $0-10,000 (up to 2 decimals,
  "$" and thousands commas allowed), minimum billed minutes (whole, 0-1440), billing step after the minimum
  (whole, 1-240 minutes). Optional visit date, years 2000-2100. Blank is never filled with a guess.

## Which jobs count
Open (not done) jobs of the chosen type of pro. An untouched sample job stops counting once that type of pro
has a job the user added. "Main" = counting jobs ticked main. "Others" = counting jobs not ticked.

## No answer
Shown instead of figures when: no counting job; nothing ticked main; any counting job has minutes that are not
blank and not valid; a main job has blank minutes; a visit number is blank or not valid.
Others with blank minutes are listed as "no time yet" and are in no total.

## Billing (all money in whole cents)
- W = minutes of work. billed(W) = minimum if W <= minimum, else minimum + ceil((W - minimum) / step) * step.
- labour = rate_cents * billed / 60, rounded half up to a cent once. visit = fee + labour.
- spare = billed(main) - main minutes.

## Best set (exact, no added cost)
Choose a subset of the others that have minutes, with total minutes <= spare. Such a subset never changes
billed time. "Best" is, in order:
1. most Must jobs; 2. then most Soon jobs; 3. then most Someday jobs; 4. then most minutes used;
5. then list order: of two sets still tied, the one holding the first job (in list order) where they differ.
Solved by dynamic programming over minutes, so no smaller candidate limit than the 100-job cap is needed.

## Left over
Others with minutes that are not in the best set.
- Adding one: total = visit cost for billed(main + best set + that job). Shown: that total, the difference from
  this visit, and the extra billed minutes. "That job alone on top of the jobs above"; a different mix is not
  searched.
- Second visit: fee + labour for billed(sum of all left-over minutes), same numbers. One visit, however long.

## Sample
Made up; dates are stored as day offsets from today. Editing a sample job's name, type of pro, minutes or
priority removes its sample mark; ticking main or marking done / not done does not (so Clear removes it). Visit fields carry their own sample mark until typed in.
Adding a job to a type of pro blanks the visit fields still marked sample (undoable).
"Clear sample data" removes sample jobs and blanks sample visit fields; nothing else.

## Other
Undo: 50 steps. Another tab's save replaces this screen and restarts undo. Data key: while-youre-here.v1
(unfinished "add" form: while-youre-here.draft). Backup is the same JSON; a bad file changes nothing.
Copy list: visit date, main jobs, then the best set ordered by priority then list order; no prices.

## Worked example (the sample)
Handyman: $45 call-out, $80/h, minimum 120, step 30. Main: back door 45 min. billed 120, spare 75.
Others: caulk 40 M, handrail 20 M, drywall 30 S, screen 25 S, toilet seat 10 D, closet door 20 D.
Best: caulk, handrail, toilet seat = 70 min (2 Must, 0 Soon, 1 Someday); 5 unused.
Visit = 45 + 80 * 2 h = $205.00. Left over 75 min as a second visit: billed 120 = $205.00.
Adding drywall (30): 145 min -> billed 150 -> $245.00 (+$40.00, +30 min).
