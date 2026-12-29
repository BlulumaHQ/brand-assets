# Emptyweek - facts for the design team (read 2026-12-29)

## Customer
Small landlords in North America (English) who manage 1-4 rentals themselves and have a place that just emptied.

## The one problem
Take the lower offer now, or wait some weeks for a higher rent: which collects more by the end of the comparison
period, and how long can the wait be before it stops breaking even.

## What the product does (only things tested in our app)
- Takes: name, ready date, months to compare (1-36), optional holding cost per month and extra cost per empty week;
  the offer in hand (rent, move-in date, lease months, free weeks, one-time cost); up to 3 waiting options
  (same fields, with "weeks until move-in after the ready date", the user's own guess).
- Says how many months were compared, which offer collects more and by how much, or that they are the same to the
  cent (with the lead over any other offer). A typed value is saved when the field is left.
- For each waiting option: the latest move-in date that still collects at least as much as the offer in hand
  (date, weeks + days after ready), or that no wait breaks even; and the monthly rent needed at its guessed wait.
- Month-by-month table that adds up to the totals; a week slider showing the difference.
- Rent is counted by the day: monthly rent divided by the days in that calendar month. A later move-in never
  collects more (tested).
- If a lease is shorter than the months asked, the comparison stops at the shortest lease and says which offer.
- Free weeks run from the move-in date; a one-time cost counts in the move-in month; the empty-week cost is divided
  by 7 per empty day; month rows start on the ready date. A move-in after the period is said to count no rent.
- The " (sample)" label leaves the sample's name on the first change.
- Up to 10 vacancies, undo, copy summary, print, JSON backup and restore. No account; data stays in this browser.
- Built-in sample (made up): $2,350 in hand moving in a week after ready, or $2,500 after 6 weeks.
- Worked example (test/spec.md): ready Jan 1 2027, $2,350 from Jan 1 = $28,200 in 12 months; $2,500 from Feb 1 =
  $27,500; the latest $2,500 move-in that still collects at least as much is Jan 23 (22 days).
- Screen and facts both say: "Arithmetic only. Not investment, legal or tax advice." No rent-control guidance.

## Name and name check
Emptyweek (first candidate). Searched 2026-12-29 by web search: "Emptyweek" rental app OR company OR landlord
calculator; "Empty Week" app landlord vacancy; "Emptyweek" company; "Emptyweek" OR "Empty Week" Google Play app
Facebook page; "Empty" rental property management company app name "Empty Week" rentals; "Week" landlord app
"vacancy week" rent calculator name; Emptyweek app iOS Android Facebook landlord.
- No product or company named Emptyweek or Empty Week appeared in those results.
- Closest seen: unrelated landlord apps (Rental Planner, Landlordy, Rentfol.io) and EasyWeek (a different word,
  appears to be an unrelated company).
- App Store, Google Play and Facebook: seen only through web search results, not searched inside them (unchecked
  there). Domains and trademark registers: unchecked (未查).
- Verdict: pass. 初步查名，不是商標律師檢索。

## Competitors (pages read through a page-fetch tool, not tried by hand)
| Name | URL | Price as shown | What its page shows / limit | Read |
|---|---|---|---|---|
| VerticalRent vacancy cost calculator | https://www.verticalrent.com/calculators/vacancy-cost | free; no signup stated for the calculator | Totals what a vacancy costs; no two-offer comparison seen | 2026-12-29 |
| Landlord Studio void period calculator (UK) | https://www.landlordstudio.com/uk/calculator/void-period-calculator | "Free, fast and no sign-up"; paid product has a 14-day trial | Yearly cost of empty periods; says "Estimate only."; in pounds | 2026-12-29 |
| RentCalcs vacancy cost | https://rent-calcs.pages.dev/rental-vacancy-cost-calculator/ | free | One total cost; its FAQ leaves break-even to the reader | 2026-12-29 |
| JustCall vacancy loss | https://justcall.io/free-tools/rental-vacancy-loss-calculator/ | listed under free tools | Units x rent x vacancy days only | 2026-12-29 |
| Texas Property Management Partners article | https://www.texaspropertymanagementpartners.com/longer-vacancy-vs-reducing-asking-rent/ | free article | Same question, worked by hand with one example; no calculator on the page | 2026-12-29 |

Also seen, different job: Hemlane price sensitivity calculator (purchase cash flow scenarios),
https://www.hemlane.com/lp/price-sensitivity-calculator/ (free; paid service "start at $20 per unit a month").

Complaints: no user complaint about any of these tools was found. Do not write that users complain about them.
What was found is landlords asking the question itself (below). Other tools may compare two offers; we did not
find one in our searches, which is not proof.

## Copy / Avoid / Different
- Copy: free, no signup, answer on the same screen; say plainly it is an estimate.
- Avoid: a single "vacancy cost" total that leaves the decision to the reader; yearly averages; leading to a sales form.
- Different: compares the actual offers over the same months, by the day, and names the last move-in date that still
  breaks even and the rent a wait would need.

## Facts usable in 7 posts and the site
1. A landlord on a forum: "I would rather wait and find someone to rent for $1,700 instead." (offer was $1,500 plus
   pet fee) https://www.biggerpockets.com/forums/52/topics/1229785-wait-or-rent-property-for-cheap
2. A reply in that thread: "the opportunity cost of waiting an extra month or two is $1,550/month." same URL
3. Another landlord: "So the question is: How long to wait with vacancy before going down on the rent?"
   https://biggerpockets.com/forums/52/topics/647110-how-long-of-vacancy-until-reducing-rent
4. A property manager's example: "Leasing now produces $28,200 over 12 months." and "Waiting one month and collecting
   $2,500 for the remaining 11 months produces $27,500." (asking $2,500, offer $2,350)
   https://www.texaspropertymanagementpartners.com/longer-vacancy-vs-reducing-asking-rent/
5. Same page: "Waiting beyond roughly 22 days loses more rent than this reduction costs over the comparison period."
   Our app gives day 22 for the same numbers starting Jan 1 2027 (tested).
6. Tested in our app: it names the last move-in date at which waiting still collects at least as much.
7. Tested in our app: it says what monthly rent a guessed wait would need.
8. Tested in our app: month-by-month rows add up to the totals shown.
The quotes came through a page-fetch tool that returns a model's reading of the page; open each page and check the
wording before publishing any quote. The forum pages show only relative dates.

## Things we must not claim
- "Best choice", "guaranteed", "you should take the offer", any market or time-to-rent prediction.
- Investment, legal, tax, fair-housing or rent-control advice.
- Any saving amount, user numbers, reviews or testimonials.
- That competitors cannot do something (we only saw their pages).
- Sync, cloud backup, accounts, listing, screening, payments.
- "Prints on one page" (print was only checked in Chromium for what is hidden or shown; page count, paper,
  Safari and Firefox are unchecked).

## Limits
- Rent after the comparison end is not counted, so a later lease that runs past that date gets no credit for it.
- Not modelled: late or missed rent, early move-out, deposits, tax, financing, rent increases, renewal.
- Waiting options are in whole weeks; break-even is found to the day. A lease can count slightly more or less than 12 x rent over 12 months when
  the ready date is mid-month around February.
- Dates 2000-2100; rent $1-$100,000; up to 4 offers, 10 vacancies. No sync between devices.
- Tested in Chromium only; no real phone.
