# Dotted Rest: billing rules (written before the code)

## 1. Money and dates
- All money is integer cents. Nothing is ever rounded: an amount typed with more than 2 decimals is refused.
  Totals are sums of whole prices, so no division happens anywhere.
- Dates are local calendar dates "Y-M-D" (stored zero padded). Months are "Y-M". Allowed range 2000-01-01..2100-12-31.
- Weekday `wd`: 0 = Sunday .. 6 = Saturday.

## 2. Data
family {id, name, start (month), opening (cents, + owed / - credit), sample?, demo?}
student {id, fam, name, first (date), last (date or ""), every (1|2), slots[], rates[]}
slot {id, wd, time ("" or HH:MM), len (minutes), from (date or ""), until (date or "")}
rate {from (date or ""), cents}  exactly one has from="" (the base rate); other `from` dates are unique.
day off {id, name, from, to, only?}  inclusive range; a single date has from=to. `only` = student ids it applies to;
  without `only` it applies to every student. A teacher's own days off never have `only`.
mark {sid, slot, date, status (""|"credit"|"nocredit"|"teacher"), to (date or "")}  at most one per (sid,date,slot).
extra {id, sid, date, time, len, cents, note}
payment {id, fam, date, cents (not 0; negative = refund or correction), note}
bill {id, fam, month, sentOn, mode, items[{k, d, sid, name, date}], pays[payment ids], snap}

## 3. Which lessons exist
A slot has a lesson on date D when all hold: weekday(D)=wd; D >= student.first; D <= last (if set);
D >= slot.from (if set); D <= slot.until (if set); and, when every=2, floor((D - first)/7 days) is even
(7-day blocks counted from the first lesson date; lessons in blocks 0, 2, 4, ...).
Lesson key: "sid|date|slotId". Extra key: "x|extraId".

## 4. Which month bills a lesson
- A lesson belongs to the month of its **scheduled** date, also when it was moved (to any month). Moving never changes the amount.
- An extra lesson belongs to the month of its date.
- Months before family.start are never billed (lessons and extras there are ignored).
- A mark for a lesson that the schedule no longer contains is ignored.

## 5. What one lesson costs
Price = the rate in force on the scheduled date: the rate with the latest `from` <= date, else the base rate.
A day off *applies to a student* on a date when the date is in its range and it has no `only` or `only` lists them.
In this order:
1. the lesson has NOT been moved and a day off applies on its scheduled date: kind "off", charge 0, credit 0
   (not billed; status is ignored).
2. status "teacher": kind "teacher", charge 0, credit 0.
3. status "credit" (student absent, credit): kind "credit", charge = price, credit = price.
4. status "nocredit": kind "nocredit", charge = price, credit 0.
5. else kind "lesson", charge = price, credit 0.
A lesson the teacher moved is deliberate: it is taught and billed, whatever day it left or lands on. If it lands on
a day off, the app warns before saving, and the line says the studio is marked closed that day.
In the month it was moved into, it is listed as "billed in <scheduled month>" and counted nowhere else.
Extra: kind "extra", charge = its own price, credit 0 (a day off does not cancel an extra: the app warns when adding one on a day off).
net = charge - credit. "Lessons counted" = entries whose kind is not "off" and not "teacher".

## 6. A family's bill for month M
billed(k) = sum of `d` over items with key k on all of the family's sent bills.
latest = the latest month among the family's sent bills.
- A sent bill exists for M: the bill is its stored snapshot. It never changes.
- Else M < family.start: status "before" (nothing).
- Else M < latest: status "skipped" (no bill; those lessons went on a later bill).
- Else status "draft":
  - entries: every lesson/extra that belongs to M, sorted by (scheduled date, key) comparing as plain strings.
    Students are listed in the order they were added.
  - adjustments: for every key that belongs to a month >= start and < M, or that is on a sent bill and not
    among the entries: delta = current net (0 if the lesson no longer exists) - billed(k). Only delta != 0.
    Sorted by (date, key). Each line stores what happened: was = what the latest bill that listed the key
    (as an entry, even with net 0, or as a change line) said it was, wasMonth = that bill's month, wasNet =
    billed(k); kind = what it is now ("removed" if gone), net = its current net. never on a bill: was = "".
    This one rule covers both changes to sent lessons and months that were never billed.
    Wording: never on a bill: "not on an earlier bill". Else "<was> on the <wasMonth> bill, <now>":
    was = "was charged $X" (lesson, nocredit, extra; X = wasNet) | "was credited" | "was a day off" |
    "was cancelled" | "was removed from the schedule";
    now = "now charged" ("now $Y" when it was charged before too) | "now credited (absent)" | "now a day off" |
    "now cancelled by teacher" | "now off the schedule".
  - previous = `due` of the latest sent bill, else family.opening.
  - payments = every payment of the family that is on no sent bill (whatever its date), sorted by (date, id).
  - lessons = sum charge, credits = sum credit, adjust = sum delta, paid = sum payments.
  - due = previous + lessons - credits + adjust - paid. Negative due = credit carried forward.
So across all bills: due = opening + sum of all billed net amounts - all payments on bills.

## 7. Sending, order of events
- Send(F, M): allowed only when status is "draft", M <= the month after today's month, and the bill is not empty
  (it has an entry, an adjustment, a payment, or previous != 0). It stores: items = (key, net) for entries with
  net != 0 plus (key, delta) for adjustments; the payment ids; and the snapshot. Sent months only move forward.
- Un-send: only the family's latest sent bill, on request. Its items and payments become open again.
- Anything changed after sending (day off, absence, move onto/off a day off, extra, rate, schedule) leaves the
  sent snapshot alone and appears as an adjustment on the next bill.
- "Pending changes" shown on a sent bill = the adjustments a draft for the month after `latest` would have.
- Balance now = due of the latest sent bill (else opening) - payments on no sent bill. Unsent lessons are not in it.
- A payment on a sent bill cannot be deleted (record a negative payment to correct it).
- After a family has a sent bill, its start month and opening balance are locked, and its students cannot be
  moved to another family or deleted if a bill lists them (set a last lesson date instead).

## 8. Advance or month-end
The studio setting does not change which month bills anything, or any amount. It changes:
- the month shown by default: advance = this month, or next month from the 20th; month-end = this month,
  or last month up to the 7th;
- the wording on the statement; in advance mode a credit earned after the bill was sent is on the next bill (rule 7);
  in month-end mode the app warns before sending a month that is not over.

A new family's start month defaults to the month shown by default (above), so lessons before the month
being billed now are not charged again.

## 8b. Sample data (one design)
Sample data is a closed world that never changes a teacher's own numbers:
- sample days off carry `only` = the sample students, so they never apply to a student the teacher adds or imports;
- sample families are named "... (sample)" and marked `demo`: own students cannot be added or imported into them;
- once the teacher has any family without `demo`, demo families are left out of the month totals, CSV and print-all;
- sample data writes no setting;
- editing a sample student removes them from every `only`; editing a sample family removes its students from every
  `only` and removes `demo` (it is now the teacher's own);
- clearing removes untouched sample families and the sample day off; a sample family the teacher used is kept, and
  so is the day off for its students (still limited by `only`, removable).

## 9. Month call-outs
Within month M, a weekly slot with 5 dates is called out ("5 Mondays in this month"); an every-other-week slot
with 3 dates is called out too. Dates on days off still count as dates.

## 10. Worked example (by hand)
March 2027: Mondays are 1, 8, 15, 22, 29 (five). Ava: Mondays, weekly, first 2027-01-04, base rate $40.00.
Family start 2027-03, opening $0. Advance billing. Day off 2027-03-29 "Easter Monday".
Before sending: 8 Mar marked absent with credit.
Entries: 1 lesson 40; 8 credit 40/40; 15 lesson 40; 22 lesson 40; 29 off 0.
lessons = 160, credits = 40, due = 120.00. Payment 100.00 on 2027-02-28: paid = 100, due = 20.00. Send.
After sending: 15 Mar absent with credit; 1 Mar lesson moved to 6 Apr (no amount change); rate $45 from 2027-04-01.
April draft: Mondays 5, 12, 19, 26 at 45 = 180.00. Adjustment 15 Mar: net 0 - billed 40 = -40.00 ("credit").
previous = 20.00. due = 20 + 180 - 40 = 160.00. The March bill still reads 20.00.
The change line reads "was charged $40.00 on the March 2027 bill, now credited (absent)".
The 1 Mar lesson is not billed again in April.
