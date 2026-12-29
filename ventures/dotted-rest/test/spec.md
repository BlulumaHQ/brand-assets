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
In the month it was moved into, it is listed (with the short tag of section 11) and counted nowhere else.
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
    now = "now charged" (on a bill not yet sent: "now to be charged"; "now $Y" when it was charged before too) | "now credited (absent)" | "now a day off" |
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
- untouched sample families are named "... (sample)" and marked `sample`: own students cannot be added or imported
  into them, and they carry a "sample" label;
- once the teacher has any family without `sample`, sample families are left out of the month totals, CSV and
  print-all. So the unlabelled family cards always add up to the total;
- sample data writes no setting;
- the first action on a sample family (send, absence, move, extra, rate, payment, edit) makes it an ordinary family:
  counted, no label, " (sample)" dropped from its name (" 2", " 3".. added if the name is taken). A bill it sends
  carries the new name. The sample bill that was already there keeps its old text;
- editing a sample student removes them from every `only`; editing a sample family removes its students from every
  `only`;
- clearing removes untouched sample families and the sample day off; a used family is kept as above, and so is the
  day off for its students (still limited by `only`, removable, label and " (sample)" dropped).
- the moment a family stops being a sample the message says "<name> now counts as your family and is in your totals.";
- the clear dialog states what this clearing will do: how many untouched sample families go (by name), which changed
  ones stay and count, and whether the sample day off stays (and for whom) or is removed (it stays while a sample
  student it applies to remains);
- the dialog offers "Also remove the N sample families I changed", not ticked. Ticked, those families go with their
  students (including any added to them, named in the dialog), bills and payments. It can be undone.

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

## 11. Status texts (one rule for charge and words)
The kind of section 5 decides both the money and the words. "Billed" or "charged" is said as a fact only when a sent
bill really holds this lesson's charge: billed(k) > 0 (section 6).

Short tag of a lesson moved into another month (net = its current charge - credit; M = its scheduled month;
B = the bill month at which billed(k) last went from 0 or less to above 0):
| net | billed(k) | tag | extra line |
|---|---|---|---|
| 0, absent with credit | 0 | credit given | |
| 0, cancelled by teacher / day off | 0 | not charged | |
| 0, lesson or no-credit with price 0 | 0 | no charge | |
| 0 (any of the above) | > 0 | as above | "$X was on the <B> bill; it comes off the next bill" |
| > 0 | = net | billed in <B> | |
| > 0 | > 0, other | billed in <B> | "now $Y; the difference goes on the next bill" |
| > 0 | 0 | "will be on the next bill" if the family's latest sent month >= M, else "will be on the <M> bill" | |

A later month's bill being sent or not sent changes nothing here by itself; it matters only through billed(k) and
the latest sent month. The line under the date reads "moved from <date>", then ", cancelled by teacher" |
", absent" | ", absent, no credit" when that is the status, then " (studio marked closed that day)".

Words on a lesson line (month view, statement, print, copy, CSV detail): the kind names "lesson", "extra lesson",
"no lesson (<day off>)", "cancelled by teacher, not charged", "absent, credit", "absent, no credit"; a moved one adds
", moved to <date>", and on a closed target date " (studio marked closed that day, still charged)" when the line is
on a sent bill, "still to be charged" when not; nothing about charging when net is 0.
Change lines: "now charged" only on a sent bill, else "now to be charged".
Footer: a draft says "Billing is in advance." / "Billing is for the month's lessons."; a sent statement says
"Billed in advance." / "Billed for the month's lessons."
A month passed over: "No bill was sent for this month." then " Its lessons went on a later bill." only if a later
sent bill holds a charge of that month, and " What is not on a bill yet will be on the next bill." if any lesson of
that month has net different from billed(k).

## 12. Two tabs
The saved text is the revision. Before any write the tab compares it with what it last loaded or saved; if it differs
it loads the new data, refuses the action and says so. On a storage event it loads the new data; an open form keeps
what was typed, is marked out of date and cannot save. Settings fields typed but not saved stay; the others follow.

## 13. Table of combinations

Generated by `python3 table_test.py --write-spec` from reference.py (sections 1-11). table_test.py checks that it is
current and compares the app's screen with the reference for every row. Lesson under test: Mon 15 Feb 2027, $40
(extra lesson: 16 Feb, $30); family billed from January 2027. "Earlier / same / later month" = moved to 20 Jan /
17 Feb / 10 Mar. "New month" is the month moved to; for a lesson not moved out of February it is March. "Status set
before" = before the bills were sent, "after" = after. "Late cancel by the student" and "no-show" are the app's
"absent, no credit" or "absent, credit"; a make-up lesson is a moved lesson or an extra lesson.

| # | status | move | original bill | new month bill | status set | February lesson line (as sent, if February was sent) | row in the month moved to | Feb / new month due |
|--|--|--|--|--|--|--|--|--|
| 1 | lesson | none | not sent | not sent | before | lesson; $40.00 | - | $320.00 / $520.00 |
| 2 | lesson | none | not sent | sent | before | lesson; $40.00 | - | - / $520.00 |
| 3 | lesson | none | not sent | sent | after | lesson; $40.00 | - | - / $520.00 |
| 4 | lesson | none | sent | not sent | before | lesson; $40.00 | - | $320.00 / $520.00 |
| 5 | lesson | none | sent | not sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 6 | lesson | none | sent | sent | before | lesson; $40.00 | - | $320.00 / $520.00 |
| 7 | lesson | none | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 8 | lesson | same month | not sent | not sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 9 | lesson | same month | not sent | sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 10 | lesson | same month | not sent | sent | after | lesson, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 11 | lesson | same month | sent | not sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 12 | lesson | same month | sent | not sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 13 | lesson | same month | sent | sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 14 | lesson | same month | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 15 | lesson | earlier month | not sent | not sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 16 | lesson | earlier month | not sent | sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 17 | lesson | earlier month | not sent | sent | after | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 18 | lesson | earlier month | sent | not sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 19 | lesson | earlier month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 20 | lesson | earlier month | sent | sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 21 | lesson | earlier month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 22 | lesson | later month | not sent | not sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 23 | lesson | later month | not sent | sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 24 | lesson | later month | not sent | sent | after | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 25 | lesson | later month | sent | not sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 26 | lesson | later month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 27 | lesson | later month | sent | sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 28 | lesson | later month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 29 | no-show / late cancel (no credit) | none | not sent | not sent | before | absent, no credit; $40.00 | - | $320.00 / $520.00 |
| 30 | no-show / late cancel (no credit) | none | not sent | sent | before | absent, no credit; $40.00 | - | - / $520.00 |
| 31 | no-show / late cancel (no credit) | none | not sent | sent | after | absent, no credit; $40.00 | - | - / $520.00 |
| 32 | no-show / late cancel (no credit) | none | sent | not sent | before | absent, no credit; $40.00 | - | $320.00 / $520.00 |
| 33 | no-show / late cancel (no credit) | none | sent | not sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 34 | no-show / late cancel (no credit) | none | sent | sent | before | absent, no credit; $40.00 | - | $320.00 / $520.00 |
| 35 | no-show / late cancel (no credit) | none | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 36 | no-show / late cancel (no credit) | same month | not sent | not sent | before | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 37 | no-show / late cancel (no credit) | same month | not sent | sent | before | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 38 | no-show / late cancel (no credit) | same month | not sent | sent | after | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 39 | no-show / late cancel (no credit) | same month | sent | not sent | before | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 40 | no-show / late cancel (no credit) | same month | sent | not sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 41 | no-show / late cancel (no credit) | same month | sent | sent | before | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 42 | no-show / late cancel (no credit) | same month | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 43 | no-show / late cancel (no credit) | earlier month | not sent | not sent | before | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 44 | no-show / late cancel (no credit) | earlier month | not sent | sent | before | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 45 | no-show / late cancel (no credit) | earlier month | not sent | sent | after | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 46 | no-show / late cancel (no credit) | earlier month | sent | not sent | before | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 47 | no-show / late cancel (no credit) | earlier month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 48 | no-show / late cancel (no credit) | earlier month | sent | sent | before | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 49 | no-show / late cancel (no credit) | earlier month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 50 | no-show / late cancel (no credit) | later month | not sent | not sent | before | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 51 | no-show / late cancel (no credit) | later month | not sent | sent | before | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 52 | no-show / late cancel (no credit) | later month | not sent | sent | after | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 53 | no-show / late cancel (no credit) | later month | sent | not sent | before | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 54 | no-show / late cancel (no credit) | later month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 55 | no-show / late cancel (no credit) | later month | sent | sent | before | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 56 | no-show / late cancel (no credit) | later month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 57 | absent with credit | none | not sent | not sent | before | absent, credit; $0.00 | - | $280.00 / $480.00 |
| 58 | absent with credit | none | not sent | sent | before | absent, credit; $0.00 | - | - / $480.00 |
| 59 | absent with credit | none | not sent | sent | after | absent, credit; $0.00 | - | - / $520.00 |
| 60 | absent with credit | none | sent | not sent | before | absent, credit; $0.00 | - | $280.00 / $480.00 |
| 61 | absent with credit | none | sent | not sent | after | lesson; $40.00 | - | $320.00 / $480.00 |
| 62 | absent with credit | none | sent | sent | before | absent, credit; $0.00 | - | $280.00 / $480.00 |
| 63 | absent with credit | none | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 64 | absent with credit | same month | not sent | not sent | before | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 65 | absent with credit | same month | not sent | sent | before | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | - / $480.00 |
| 66 | absent with credit | same month | not sent | sent | after | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | - / $520.00 |
| 67 | absent with credit | same month | sent | not sent | before | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 68 | absent with credit | same month | sent | not sent | after | lesson; $40.00 | - | $320.00 / $480.00 |
| 69 | absent with credit | same month | sent | sent | before | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 70 | absent with credit | same month | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 71 | absent with credit | earlier month | not sent | not sent | before | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / $160.00 |
| 72 | absent with credit | earlier month | not sent | sent | before | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / $160.00 |
| 73 | absent with credit | earlier month | not sent | sent | after | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / $160.00 |
| 74 | absent with credit | earlier month | sent | not sent | before | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / - |
| 75 | absent with credit | earlier month | sent | not sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / - |
| 76 | absent with credit | earlier month | sent | sent | before | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / $160.00 |
| 77 | absent with credit | earlier month | sent | sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / $160.00 |
| 78 | absent with credit | later month | not sent | not sent | before | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | $280.00 / $480.00 |
| 79 | absent with credit | later month | not sent | sent | before | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | - / $480.00 |
| 80 | absent with credit | later month | not sent | sent | after | absent, credit, moved to Wed 10 Mar 2027; $0.00 | $40.00 was on the March 2027 bill; it comes off the next bill / credit given | - / $520.00 |
| 81 | absent with credit | later month | sent | not sent | before | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | $280.00 / $480.00 |
| 82 | absent with credit | later month | sent | not sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / $480.00 |
| 83 | absent with credit | later month | sent | sent | before | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | $280.00 / $480.00 |
| 84 | absent with credit | later month | sent | sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / $520.00 |
| 85 | teacher cancelled | none | not sent | not sent | before | cancelled by teacher, not charged; $0.00 | - | $280.00 / $480.00 |
| 86 | teacher cancelled | none | not sent | sent | before | cancelled by teacher, not charged; $0.00 | - | - / $480.00 |
| 87 | teacher cancelled | none | not sent | sent | after | cancelled by teacher, not charged; $0.00 | - | - / $520.00 |
| 88 | teacher cancelled | none | sent | not sent | before | cancelled by teacher, not charged; $0.00 | - | $280.00 / $480.00 |
| 89 | teacher cancelled | none | sent | not sent | after | lesson; $40.00 | - | $320.00 / $480.00 |
| 90 | teacher cancelled | none | sent | sent | before | cancelled by teacher, not charged; $0.00 | - | $280.00 / $480.00 |
| 91 | teacher cancelled | none | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 92 | teacher cancelled | same month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 93 | teacher cancelled | same month | not sent | sent | before | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | - / $480.00 |
| 94 | teacher cancelled | same month | not sent | sent | after | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | - / $520.00 |
| 95 | teacher cancelled | same month | sent | not sent | before | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 96 | teacher cancelled | same month | sent | not sent | after | lesson; $40.00 | - | $320.00 / $480.00 |
| 97 | teacher cancelled | same month | sent | sent | before | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 98 | teacher cancelled | same month | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 99 | teacher cancelled | earlier month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / $160.00 |
| 100 | teacher cancelled | earlier month | not sent | sent | before | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / $160.00 |
| 101 | teacher cancelled | earlier month | not sent | sent | after | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / $160.00 |
| 102 | teacher cancelled | earlier month | sent | not sent | before | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / - |
| 103 | teacher cancelled | earlier month | sent | not sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / - |
| 104 | teacher cancelled | earlier month | sent | sent | before | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / $160.00 |
| 105 | teacher cancelled | earlier month | sent | sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / $160.00 |
| 106 | teacher cancelled | later month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | $280.00 / $480.00 |
| 107 | teacher cancelled | later month | not sent | sent | before | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | - / $480.00 |
| 108 | teacher cancelled | later month | not sent | sent | after | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | $40.00 was on the March 2027 bill; it comes off the next bill / not charged | - / $520.00 |
| 109 | teacher cancelled | later month | sent | not sent | before | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | $280.00 / $480.00 |
| 110 | teacher cancelled | later month | sent | not sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / $480.00 |
| 111 | teacher cancelled | later month | sent | sent | before | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | $280.00 / $480.00 |
| 112 | teacher cancelled | later month | sent | sent | after | lesson; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / $520.00 |
| 113 | day off on its date | none | not sent | not sent | before | no lesson (Holiday); $0.00 | - | $280.00 / $480.00 |
| 114 | day off on its date | none | not sent | sent | before | no lesson (Holiday); $0.00 | - | - / $480.00 |
| 115 | day off on its date | none | not sent | sent | after | no lesson (Holiday); $0.00 | - | - / $520.00 |
| 116 | day off on its date | none | sent | not sent | before | no lesson (Holiday); $0.00 | - | $280.00 / $480.00 |
| 117 | day off on its date | none | sent | not sent | after | lesson; $40.00 | - | $320.00 / $480.00 |
| 118 | day off on its date | none | sent | sent | before | no lesson (Holiday); $0.00 | - | $280.00 / $480.00 |
| 119 | day off on its date | none | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 120 | day off on its date | same month | not sent | not sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 121 | day off on its date | same month | not sent | sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 122 | day off on its date | same month | not sent | sent | after | lesson, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 123 | day off on its date | same month | sent | not sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 124 | day off on its date | same month | sent | not sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 125 | day off on its date | same month | sent | sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 126 | day off on its date | same month | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 127 | day off on its date | earlier month | not sent | not sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 128 | day off on its date | earlier month | not sent | sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 129 | day off on its date | earlier month | not sent | sent | after | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 130 | day off on its date | earlier month | sent | not sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 131 | day off on its date | earlier month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 132 | day off on its date | earlier month | sent | sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 133 | day off on its date | earlier month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 134 | day off on its date | later month | not sent | not sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 135 | day off on its date | later month | not sent | sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 136 | day off on its date | later month | not sent | sent | after | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 137 | day off on its date | later month | sent | not sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 138 | day off on its date | later month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 139 | day off on its date | later month | sent | sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 140 | day off on its date | later month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 141 | day off on the new date | same month | not sent | not sent | before | lesson, moved to Wed 17 Feb 2027 (studio marked closed that day, still to be charged); $40.00 | - | $320.00 / $520.00 |
| 142 | day off on the new date | same month | not sent | sent | before | lesson, moved to Wed 17 Feb 2027 (studio marked closed that day, still to be charged); $40.00 | - | - / $520.00 |
| 143 | day off on the new date | same month | not sent | sent | after | lesson, moved to Wed 17 Feb 2027 (studio marked closed that day, still to be charged); $40.00 | - | - / $520.00 |
| 144 | day off on the new date | same month | sent | not sent | before | lesson, moved to Wed 17 Feb 2027 (studio marked closed that day, still charged); $40.00 | - | $320.00 / $520.00 |
| 145 | day off on the new date | same month | sent | not sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 146 | day off on the new date | same month | sent | sent | before | lesson, moved to Wed 17 Feb 2027 (studio marked closed that day, still charged); $40.00 | - | $320.00 / $520.00 |
| 147 | day off on the new date | same month | sent | sent | after | lesson; $40.00 | - | $320.00 / $520.00 |
| 148 | day off on the new date | earlier month | not sent | not sent | before | lesson, moved to Wed 20 Jan 2027 (studio marked closed that day, still to be charged); $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 149 | day off on the new date | earlier month | not sent | sent | before | lesson, moved to Wed 20 Jan 2027 (studio marked closed that day, still to be charged); $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 150 | day off on the new date | earlier month | not sent | sent | after | lesson, moved to Wed 20 Jan 2027 (studio marked closed that day, still to be charged); $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 151 | day off on the new date | earlier month | sent | not sent | before | lesson, moved to Wed 20 Jan 2027 (studio marked closed that day, still charged); $40.00 | billed in February 2027 | $320.00 / - |
| 152 | day off on the new date | earlier month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 153 | day off on the new date | earlier month | sent | sent | before | lesson, moved to Wed 20 Jan 2027 (studio marked closed that day, still charged); $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 154 | day off on the new date | earlier month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 155 | day off on the new date | later month | not sent | not sent | before | lesson, moved to Wed 10 Mar 2027 (studio marked closed that day, still to be charged); $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 156 | day off on the new date | later month | not sent | sent | before | lesson, moved to Wed 10 Mar 2027 (studio marked closed that day, still to be charged); $40.00 | billed in March 2027 | - / $520.00 |
| 157 | day off on the new date | later month | not sent | sent | after | lesson, moved to Wed 10 Mar 2027 (studio marked closed that day, still to be charged); $40.00 | billed in March 2027 | - / $520.00 |
| 158 | day off on the new date | later month | sent | not sent | before | lesson, moved to Wed 10 Mar 2027 (studio marked closed that day, still charged); $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 159 | day off on the new date | later month | sent | not sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 160 | day off on the new date | later month | sent | sent | before | lesson, moved to Wed 10 Mar 2027 (studio marked closed that day, still charged); $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 161 | day off on the new date | later month | sent | sent | after | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 162 | lesson | none | not sent | sent | after, then the next bill sent | lesson; $40.00 | - | - / $520.00 |
| 163 | lesson | none | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 164 | lesson | none | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 165 | lesson | same month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 166 | lesson | same month | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 167 | lesson | same month | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 168 | lesson | earlier month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 169 | lesson | earlier month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 170 | lesson | earlier month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 171 | lesson | later month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 172 | lesson | later month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 173 | lesson | later month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 174 | no-show / late cancel (no credit) | none | not sent | sent | after, then the next bill sent | absent, no credit; $40.00 | - | - / $520.00 |
| 175 | no-show / late cancel (no credit) | none | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 176 | no-show / late cancel (no credit) | none | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 177 | no-show / late cancel (no credit) | same month | not sent | sent | after, then the next bill sent | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 178 | no-show / late cancel (no credit) | same month | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 179 | no-show / late cancel (no credit) | same month | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 180 | no-show / late cancel (no credit) | earlier month | not sent | sent | after, then the next bill sent | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 181 | no-show / late cancel (no credit) | earlier month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 182 | no-show / late cancel (no credit) | earlier month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 183 | no-show / late cancel (no credit) | later month | not sent | sent | after, then the next bill sent | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 184 | no-show / late cancel (no credit) | later month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 185 | no-show / late cancel (no credit) | later month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 186 | absent with credit | none | not sent | sent | after, then the next bill sent | absent, credit; $0.00 | - | - / $520.00 |
| 187 | absent with credit | none | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 188 | absent with credit | none | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 189 | absent with credit | same month | not sent | sent | after, then the next bill sent | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | - / $520.00 |
| 190 | absent with credit | same month | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 191 | absent with credit | same month | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 192 | absent with credit | earlier month | not sent | sent | after, then the next bill sent | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / $160.00 |
| 193 | absent with credit | earlier month | sent | not sent | after, then the next bill sent | lesson; $40.00 | credit given | $320.00 / - |
| 194 | absent with credit | earlier month | sent | sent | after, then the next bill sent | lesson; $40.00 | credit given | $320.00 / $160.00 |
| 195 | absent with credit | later month | not sent | sent | after, then the next bill sent | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | - / $520.00 |
| 196 | absent with credit | later month | sent | not sent | after, then the next bill sent | lesson; $40.00 | credit given | $320.00 / $480.00 |
| 197 | absent with credit | later month | sent | sent | after, then the next bill sent | lesson; $40.00 | credit given | $320.00 / $520.00 |
| 198 | teacher cancelled | none | not sent | sent | after, then the next bill sent | cancelled by teacher, not charged; $0.00 | - | - / $520.00 |
| 199 | teacher cancelled | none | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 200 | teacher cancelled | none | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 201 | teacher cancelled | same month | not sent | sent | after, then the next bill sent | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | - / $520.00 |
| 202 | teacher cancelled | same month | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 203 | teacher cancelled | same month | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 204 | teacher cancelled | earlier month | not sent | sent | after, then the next bill sent | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / $160.00 |
| 205 | teacher cancelled | earlier month | sent | not sent | after, then the next bill sent | lesson; $40.00 | not charged | $320.00 / - |
| 206 | teacher cancelled | earlier month | sent | sent | after, then the next bill sent | lesson; $40.00 | not charged | $320.00 / $160.00 |
| 207 | teacher cancelled | later month | not sent | sent | after, then the next bill sent | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | - / $520.00 |
| 208 | teacher cancelled | later month | sent | not sent | after, then the next bill sent | lesson; $40.00 | not charged | $320.00 / $480.00 |
| 209 | teacher cancelled | later month | sent | sent | after, then the next bill sent | lesson; $40.00 | not charged | $320.00 / $520.00 |
| 210 | day off on its date | none | not sent | sent | after, then the next bill sent | no lesson (Holiday); $0.00 | - | - / $520.00 |
| 211 | day off on its date | none | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 212 | day off on its date | none | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 213 | day off on its date | same month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 17 Feb 2027; $40.00 | - | - / $520.00 |
| 214 | day off on its date | same month | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 215 | day off on its date | same month | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 216 | day off on its date | earlier month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 217 | day off on its date | earlier month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 218 | day off on its date | earlier month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 219 | day off on its date | later month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in March 2027 | - / $520.00 |
| 220 | day off on its date | later month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 221 | day off on its date | later month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 222 | day off on the new date | same month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 17 Feb 2027 (studio marked closed that day, still to be charged); $40.00 | - | - / $520.00 |
| 223 | day off on the new date | same month | sent | not sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 224 | day off on the new date | same month | sent | sent | after, then the next bill sent | lesson; $40.00 | - | $320.00 / $520.00 |
| 225 | day off on the new date | earlier month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 20 Jan 2027 (studio marked closed that day, still charged); $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 226 | day off on the new date | earlier month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / - |
| 227 | day off on the new date | earlier month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $160.00 |
| 228 | day off on the new date | later month | not sent | sent | after, then the next bill sent | lesson, moved to Wed 10 Mar 2027 (studio marked closed that day, still to be charged); $40.00 | billed in March 2027 | - / $520.00 |
| 229 | day off on the new date | later month | sent | not sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 230 | day off on the new date | later month | sent | sent | after, then the next bill sent | lesson; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 231 | lesson | twice: later month, then earlier month | not sent | not sent | before | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 232 | lesson | twice: later month, then earlier month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 233 | lesson | twice: later month, then earlier month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 234 | lesson | twice: later month, then same month | not sent | not sent | before | lesson, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 235 | lesson | twice: later month, then same month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 236 | lesson | twice: later month, then same month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 237 | lesson | twice: later month, then back | not sent | not sent | before | lesson; $40.00 | - | $320.00 / $520.00 |
| 238 | lesson | twice: later month, then back | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 239 | lesson | twice: later month, then back | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 240 | lesson | twice: earlier month, then later month | not sent | not sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 241 | lesson | twice: earlier month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 242 | lesson | twice: earlier month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 243 | lesson | twice: same month, then later month | not sent | not sent | before | lesson, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 244 | lesson | twice: same month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 17 Feb 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 245 | lesson | twice: same month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 17 Feb 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 246 | no-show / late cancel (no credit) | twice: later month, then earlier month | not sent | not sent | before | absent, no credit, moved to Wed 20 Jan 2027; $40.00 | will be on the February 2027 bill | $320.00 / $160.00 |
| 247 | no-show / late cancel (no credit) | twice: later month, then earlier month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 248 | no-show / late cancel (no credit) | twice: later month, then earlier month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in February 2027 | $320.00 / - |
| 249 | no-show / late cancel (no credit) | twice: later month, then same month | not sent | not sent | before | absent, no credit, moved to Wed 17 Feb 2027; $40.00 | - | $320.00 / $520.00 |
| 250 | no-show / late cancel (no credit) | twice: later month, then same month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 251 | no-show / late cancel (no credit) | twice: later month, then same month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 252 | no-show / late cancel (no credit) | twice: later month, then back | not sent | not sent | before | absent, no credit; $40.00 | - | $320.00 / $520.00 |
| 253 | no-show / late cancel (no credit) | twice: later month, then back | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 254 | no-show / late cancel (no credit) | twice: later month, then back | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $520.00 |
| 255 | no-show / late cancel (no credit) | twice: earlier month, then later month | not sent | not sent | before | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 256 | no-show / late cancel (no credit) | twice: earlier month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 257 | no-show / late cancel (no credit) | twice: earlier month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 258 | no-show / late cancel (no credit) | twice: same month, then later month | not sent | not sent | before | absent, no credit, moved to Wed 10 Mar 2027; $40.00 | will be on the February 2027 bill | $320.00 / $520.00 |
| 259 | no-show / late cancel (no credit) | twice: same month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 17 Feb 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 260 | no-show / late cancel (no credit) | twice: same month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 17 Feb 2027; $40.00 | billed in February 2027 | $320.00 / $520.00 |
| 261 | absent with credit | twice: later month, then earlier month | not sent | not sent | before | absent, credit, moved to Wed 20 Jan 2027; $0.00 | credit given | $280.00 / $160.00 |
| 262 | absent with credit | twice: later month, then earlier month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / - |
| 263 | absent with credit | twice: later month, then earlier month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | credit given | $320.00 / - |
| 264 | absent with credit | twice: later month, then same month | not sent | not sent | before | absent, credit, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 265 | absent with credit | twice: later month, then same month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 266 | absent with credit | twice: later month, then same month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 267 | absent with credit | twice: later month, then back | not sent | not sent | before | absent, credit; $0.00 | - | $280.00 / $480.00 |
| 268 | absent with credit | twice: later month, then back | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 269 | absent with credit | twice: later month, then back | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 270 | absent with credit | twice: earlier month, then later month | not sent | not sent | before | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | $280.00 / $480.00 |
| 271 | absent with credit | twice: earlier month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 20 Jan 2027; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / $480.00 |
| 272 | absent with credit | twice: earlier month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | credit given | $320.00 / $480.00 |
| 273 | absent with credit | twice: same month, then later month | not sent | not sent | before | absent, credit, moved to Wed 10 Mar 2027; $0.00 | credit given | $280.00 / $480.00 |
| 274 | absent with credit | twice: same month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 17 Feb 2027; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / credit given | $320.00 / $480.00 |
| 275 | absent with credit | twice: same month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 17 Feb 2027; $40.00 | credit given | $320.00 / $480.00 |
| 276 | teacher cancelled | twice: later month, then earlier month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 20 Jan 2027; $0.00 | not charged | $280.00 / $160.00 |
| 277 | teacher cancelled | twice: later month, then earlier month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / - |
| 278 | teacher cancelled | twice: later month, then earlier month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | not charged | $320.00 / - |
| 279 | teacher cancelled | twice: later month, then same month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 17 Feb 2027; $0.00 | - | $280.00 / $480.00 |
| 280 | teacher cancelled | twice: later month, then same month | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 281 | teacher cancelled | twice: later month, then same month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 282 | teacher cancelled | twice: later month, then back | not sent | not sent | before | cancelled by teacher, not charged; $0.00 | - | $280.00 / $480.00 |
| 283 | teacher cancelled | twice: later month, then back | sent | not sent | second move after sending | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 284 | teacher cancelled | twice: later month, then back | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | - | $320.00 / $480.00 |
| 285 | teacher cancelled | twice: earlier month, then later month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | $280.00 / $480.00 |
| 286 | teacher cancelled | twice: earlier month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 20 Jan 2027; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / $480.00 |
| 287 | teacher cancelled | twice: earlier month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | not charged | $320.00 / $480.00 |
| 288 | teacher cancelled | twice: same month, then later month | not sent | not sent | before | cancelled by teacher, not charged, moved to Wed 10 Mar 2027; $0.00 | not charged | $280.00 / $480.00 |
| 289 | teacher cancelled | twice: same month, then later month | sent | not sent | second move after sending | lesson, moved to Wed 17 Feb 2027; $40.00 | $40.00 was on the February 2027 bill; it comes off the next bill / not charged | $320.00 / $480.00 |
| 290 | teacher cancelled | twice: same month, then later month | sent | sent | second move after sending, then the next bill sent | lesson, moved to Wed 17 Feb 2027; $40.00 | not charged | $320.00 / $480.00 |
| 291 | lesson | none | sent | not sent | sent, teacher cancelled, next bill sent, back to lesson | lesson; $40.00 | - | $320.00 / $480.00 |
| 292 | lesson | none | sent | sent | sent, teacher cancelled, next bill sent, back to lesson, next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 293 | lesson | earlier month | sent | not sent | sent, teacher cancelled, next bill sent, back to lesson | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the next bill | $320.00 / - |
| 294 | lesson | earlier month | sent | sent | sent, teacher cancelled, next bill sent, back to lesson, next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in April 2027 | $320.00 / - |
| 295 | lesson | later month | sent | not sent | sent, teacher cancelled, next bill sent, back to lesson | lesson, moved to Wed 10 Mar 2027; $40.00 | will be on the next bill | $320.00 / $480.00 |
| 296 | lesson | later month | sent | sent | sent, teacher cancelled, next bill sent, back to lesson, next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in April 2027 | $320.00 / $480.00 |
| 297 | lesson | none | sent | not sent | sent, absent with credit, next bill sent, back to lesson | lesson; $40.00 | - | $320.00 / $480.00 |
| 298 | lesson | none | sent | sent | sent, absent with credit, next bill sent, back to lesson, next bill sent | lesson; $40.00 | - | $320.00 / $480.00 |
| 299 | lesson | earlier month | sent | not sent | sent, absent with credit, next bill sent, back to lesson | lesson, moved to Wed 20 Jan 2027; $40.00 | will be on the next bill | $320.00 / - |
| 300 | lesson | earlier month | sent | sent | sent, absent with credit, next bill sent, back to lesson, next bill sent | lesson, moved to Wed 20 Jan 2027; $40.00 | billed in April 2027 | $320.00 / - |
| 301 | lesson | later month | sent | not sent | sent, absent with credit, next bill sent, back to lesson | lesson, moved to Wed 10 Mar 2027; $40.00 | will be on the next bill | $320.00 / $480.00 |
| 302 | lesson | later month | sent | sent | sent, absent with credit, next bill sent, back to lesson, next bill sent | lesson, moved to Wed 10 Mar 2027; $40.00 | billed in April 2027 | $320.00 / $480.00 |
| 303 | extra (make-up) lesson: not sent | none | not sent | not sent | - | extra lesson; $30.00 | - | $350.00 / $550.00 |
| 304 | extra (make-up) lesson: sent | none | sent | not sent | - | extra lesson; $30.00 | - | $350.00 / $550.00 |
| 305 | extra (make-up) lesson: sent then removed | none | sent | not sent | - | extra lesson; $30.00 | - | $350.00 / $520.00 |
| 306 | extra (make-up) lesson: sent, removed, next bill sent | none | sent | not sent | - | extra lesson; $30.00 | - | $350.00 / $520.00 |
