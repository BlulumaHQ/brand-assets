# Dotted Rest: billing rules (written before the code)

## 1. Money and dates
- All money is integer cents. Nothing is ever rounded: an amount typed with more than 2 decimals is refused.
  Totals are sums of whole prices, so no division happens anywhere.
- Dates are local calendar dates "Y-M-D" (stored zero padded). Months are "Y-M". Allowed range 2000-01-01..2100-12-31.
- Weekday `wd`: 0 = Sunday .. 6 = Saturday.

## 2. Data
family {id, name, start (month), opening (cents, + owed / - credit), sample?}
student {id, fam, name, first (date), last (date or ""), every (1|2), slots[], rates[]}
slot {id, wd, time ("" or HH:MM), len (minutes), from (date or ""), until (date or "")}
rate {from (date or ""), cents}  exactly one has from="" (the base rate); other `from` dates are unique.
day off {id, name, from, to}  inclusive range; a single date has from=to.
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
Let actual = mark.to if set, else the scheduled date. Then, in this order:
1. actual falls in a day off: kind "off", charge 0, credit 0 (not billed; status is ignored).
   (A lesson moved off a day off is billed; a lesson moved onto a day off is not.)
2. status "teacher": kind "teacher", charge 0, credit 0.
3. status "credit" (student absent, credit): kind "credit", charge = price, credit = price.
4. status "nocredit": kind "nocredit", charge = price, credit 0.
5. else kind "lesson", charge = price, credit 0.
Extra: kind "extra", charge = its own price, credit 0 (a day off does not cancel an extra; delete it instead).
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
    Sorted by (date, key). Reason code, first match: "removed" (key no longer exists), "off", "teacher",
    "credit", "charged" (billed(k)=0), "changed".
    This one rule covers both changes to sent lessons and months that were never billed.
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
The 1 Mar lesson is not billed again in April.
