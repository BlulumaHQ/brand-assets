# Dotted Rest: facts for the site and posts

## Customer
A private music teacher teaching about 10 to 40 students from home, paid per lesson, who builds the month's bills in a spreadsheet.

## The one problem
This month, how many lessons does each family owe for after days off and credits, and what is the exact amount?

## What the product does (only things tested in our app)
- Keeps students, families (one bill per family), weekly times, every week or every other week, first and last lesson date, rate per lesson, and rate changes from a date.
- Studio days off (one date or a range). Weekly lessons on them are not billed and show as "no lesson". A lesson you move onto a day off, or an extra lesson you add on one, is still billed; the app warns before saving.
- Per lesson: absent with credit, absent without credit, cancelled by teacher, moved to another date; extra lessons with their own price.
- Moving a lesson does not change its price: it counts in the month it was scheduled in, even if it moves to another month or onto a day off. The month it moves into lists it with its real state: "will be on the <month> bill" (or "the next bill") before it is on a sent bill, "billed in <month>" once a sent bill holds the charge, "credit given" or "not charged" if you marked it so.
- Month view per family: every date, lessons counted, rate, credits, changes to earlier lessons, previous balance, payments, amount due or credit carried forward.
- Calls out months with 5 of a weekday ("Ava: 5 Mondays in this month"), and 3 dates for every-other-week students.
- "Mark as sent" freezes the bill. Later changes show as a change line on the next bill that says what happened (for example "was credited on the May 2027 bill, now charged"). The latest bill can be un-sent on purpose.
- Partial payments and overpayments; refunds or corrections as negative payments.
- Draft bills and statements do not say a lesson has been billed or charged; that wording appears once it is on a sent bill.
- With the app open in two tabs, a tab showing old data refuses to save over newer data and says so. (Tested in Chromium, two tabs of one browser profile.)
- Bill in advance or at month end (a studio setting; it changes the default month and wording, not the arithmetic).
- Plain-text statement per family to copy, printable statements, CSV export of the month, student import by pasting spreadsheet rows with a preview and row errors.
- JSON backup and import (checked first, asks before replacing, can be undone). Undo.
- Data stays in the browser on this device. The app sends nothing to families.
- Currency symbol setting. No tax calculation.
- Sample data is kept apart from yours: its day off never applies to students you add, and untouched sample families (labelled "sample") are left out of your totals and exports once you have your own. A sample family you use (send a bill, mark or move a lesson, record a payment, edit it) becomes an ordinary family: no label, counted in the totals. The app says so at that moment.
- Clearing sample data: the confirmation lists what will be removed and what stays. The sample day off is removed unless a sample student you kept still uses it; then it stays, for those students only, and you can remove it under Days off. "Also remove the sample families I changed" is off unless you tick it; ticked, their students, bills and payments go too (undo is available until the page is closed).

## Name and name check (2026-12-29)
**Dotted Rest** (first candidate). Slug `dotted-rest`.
This is a first-pass name search, not a trademark lawyer's search.

Web searches run: `"Dotted Rest" app`; `"Dotted Rest" music lesson billing software company`; `"Dotted Rest" music studio OR lessons OR app store`; `"Dotted Rest" facebook page business`; `"Dotted Rest" Google Play`; `"Dotted Rest" LLC OR Ltd OR studio`; `"Dotted" music studio billing app`; `"Rest" app music lesson billing teachers`.

Nearest things found: the music notation term (lesson and theory pages); unrelated "Dot"/"Dotted" businesses (for example Dotted Line Ltd, Dotted Desks Limited, design studios named Dot Studio); a general "Studio" app. No same-kind product with the same or a very similar name appeared in these searches.

Not checked: the App Store, Google Play and Facebook search pages themselves (the stores and domains were blocked from the build machine, so they were covered only by web search); domain availability; trademark registers.

## Competitors (read 2026-12-29 through a fetch tool; some were its stored copies)
| Product | URL | Price seen | Complaint or note | 
|---|---|---|---|
| My Music Staff | https://www.capterra.com/p/148451/My-Music-Staff/pricing/ and https://www.capterra.com/p/148451/My-Music-Staff/reviews/?page=2 | "Starting at $16.95 per month" (Capterra listing; the vendor's own pricing page was not opened) | Eugenie L., 2023-09-20: "I still feel the need to double check all the automatic invoices made before sending them out" |
| Fons | https://www.capterra.com/p/171305/Fons/reviews/ | price not verified | Laura S., 2022-05-17: "the price jumped so significantly from <$100/year to >$300/year." Jeff R., 2023-05-31: "There were a couple of incidents of clients getting double-billed" (he also said Fons fixed them promptly) |
| Duet Partner | https://duetpartner.com/pricing | $9 per month or $99 per year; "Flat rate, regardless of studio size"; 1% transaction fee for studio families | no complaint looked up |
| MakeMusic Studio | https://www.studio.makemusic.com/pricing | "$19.95/month after trial · cancel anytime." plus "+ $4.95/month each." for extra teachers or staff | no complaint looked up |
| Etsy spreadsheet (ReadyFileCo lesson billing) | https://www.etsy.com/listing/4602695630 | $12.99 | no reviews shown on the listing |

A second Etsy listing (https://www.etsy.com/listing/4607338397) was not verified (fetch limit).

## Copy / Avoid / Different
- Copy: family billing with siblings on one bill; visible make-up and credit handling; a flat, easy-to-read statement.
- Avoid: bills that must be double-checked because the dates behind the total are hidden; needing accounts, parent logins or payment processing just to know what is owed.
- Different: one job only. Every date behind every amount is listed, a sent bill is frozen, and later changes appear as their own lines on the next bill. No account, data stays on the device.

## Facts usable in 7 posts and the site
1. Some months have five of a weekday, and a weekly student then has five dates. Tested in our app (January 2027 has 5 Fridays, Saturdays and Sundays; March 2027 has 5 Mondays).
2. Worked example (tested in our app): $40 Monday lessons, March 2027, Easter Monday (29 March) off, 8 March absent with credit: lessons $160.00, credit $40.00, due $120.00; after a $100.00 payment, $20.00.
3. Then (tested): 15 March marked absent with credit after sending, rate $45 from 1 April: April bill is $180.00 in lessons, a -$40.00 change line, $20.00 previous balance, $160.00 due. The March bill still reads $20.00.
4. Some teachers who charge a flat monthly fee charge the same in five-week months. Source https://topmusic.co/how-to-change-to-monthly-billing-for-piano-lessons/ quote: "If a month has five weeks, the charge is the same." (This is one article's advice, not a survey. Our product is for per-lesson billing.)
5. Moving a lesson you teach does not change the amount. Tested in our app.
6. A sent bill never changes by itself. Tested in our app.
7. The app sends nothing: you copy or print the statement yourself. Tested in our app.

Before quoting any competitor review publicly, re-open the page and compare word for word: the quotes came through a fetch tool, not a browser we looked at.

## Things we must not claim
- No customers, user numbers, ratings, time saved or money recovered.
- No "never make a billing mistake": the result is only as right as what is entered.
- No tax, accounting, legal or bookkeeping advice; no tax calculation.
- No payments, card processing, reminders, emails, calendar sync, parent portal, cloud sync or multi-device use.
- Not "trademark cleared".
- Not tested: real teachers using it, Safari, Firefox, real iPhone or Android devices, opening the CSV in Excel or Google Sheets, a physical printer.

## Style (as given; for the design team, the app itself stays neutral)
手抄樂譜，五線譜當版面格線，停課是休止符；琴氈深青 #0B4F5C、奶油黃 #F6E7A8、譜紙白；Syne＋Golos Text；不用高音譜號、飄浮音符、琴鍵條紋。The app itself stays neutral.

## Limits
- One device and browser; clearing browser data erases everything unless a backup was exported.
- Up to 200 students, 200 families, 7 weekly times per student, 30 rate entries per student.
- Per-lesson price only: no flat monthly tuition, packages, late fees, discounts or tax.
- One bill per family per month; bills are sent forward in time (a skipped month's lessons go on the next bill).
- A moved lesson always counts in its scheduled month. To not charge it, mark it as cancelled by you or absent with credit.
- You cannot add your own students to an untouched sample family.
- A sample family you have used keeps its earlier sample bill and sample payment in its history.
