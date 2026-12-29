# Float Forty - facts for the design team (read 2026-12-29)

## Customer
Parent volunteers taking a shift at a youth baseball or swim meet snack stand: one cash box, 10 to 20 things to sell.

## The one job
Tap the items, see total and change; at handover see what should be in the box, how much it is short or over, and what sold.

## What the product does (only things tested in our app, Chromium only)
- Menu of up to 24 items (name, price). Each tap adds one; minus one; clear order.
- Quick buttons (Exact, $5 to $100) or typed cash; shows change and which bills and coins to hand back (US or Canada). Refuses a sale when the money is not enough.
- Cash or "other payment" (only noted; nothing is charged).
- Canada: rounds the cash total of the whole sale to 5 cents (1-2 down, 3-4 up, 6-7 down, 8-9 up), with a switch to turn it off. Off by default for US.
- Shifts: opening cash, money put in or taken out with a reason, count by bills and coins or one total; shows should-be, counted, Short / Over / Matches. Count can be fixed later; the first count stays on record.
- Void the last or any earlier sale; it stays on record marked VOID.
- A shift still open on a later day (including past midnight) blocks new sales until closed or confirmed.
- Day report and each shift: items sold and amounts; print or copy as text.
- Later price changes do not change completed sales.
- Data stays in this browser; backup download and restore; no account.
- Built-in sample (made up): 10 items and one closed shift by "Sam (sample)".

## Name and name check
Float Forty (first candidate). Searched 2026-12-29 by web search: "Float Forty" concession cash register app; "Float Forty" company; "Float" cash box app / point of sale; "Forty" point of sale cash register app.
- No product or company called Float Forty appeared in those results.
- Nearest: Float Forty-One (https://float41.com/), a flotation wellness business in Connecticut, a different category. FLOAT (https://floatpos.co.za/), a point-of-sale system for South African shops: same broad category, different full name. "Float" is also the ordinary word for a till's starting cash, so do not present it as a distinctive claim.
- Verdict: pass, with the FLOAT point reported to Sony. This is a first-pass name search (初步查名), not a trademark lawyer's search. Not checked: searches inside App Store / Google Play, domains, trademark registers.

## Competitors
| Name | URL | Price as shown | Limit / note | Read |
|---|---|---|---|---|
| ConcessionEasy | https://concessioneasy.com/ | $199 per school per year (founding offer: $99 through June 30, 2028) | Clubs cannot sign up themselves yet; they email the company. Undo covers only the last sale within two minutes (organizers can void later). Has change and end-of-night box count. | 2026-12-29 |
| SimpleShack | https://simpleshack.org/ | Free (10 items, today only), $15 / $39 / $79 per month; plus a fee on card sales | Sign-up required. Page does not mention drawer counts or change. | 2026-12-29 |
| CORE Mobile (CoreCommerce) | https://www.corecommerce.com/coremobile/schools-concessions.html | "From $0 a month"; processing rate not stated | Account must be approved; page covers card payments, not cash handling. | 2026-12-29 |
| SnackStand | https://snackstand.app/ | not shown | Cashless system; the page gave only a description. | 2026-12-29 |

User complaints: none found that we could verify (one Square community thread could not be fetched: 未查). Do not write that users complain about any of these. Competitor features were read from their pages, not tried.

## Copy / Avoid / Different
- Copy: tap buttons with change shown; a count at the end that says over or short; plain "no card payments of our own".
- Avoid: sign-up before first use; item limits or today-only history; fees on sales.
- Different: cash-box handover per volunteer shift with bill and coin count, Canadian rounding, no account. Do not claim others lack these: not verified.

## Facts usable in 7 posts and the site
1. A booster-club guide: "Record your beginning amount (usually $100-200 in small bills)". https://www.boosterhub.com/blog/cashbox-champions-smart-money-management-for-school-concession-stands-that-actually-works
2. The same page lists causes of mismatches: incorrect change, items handed out without being recorded, pricing errors, addition mistakes on tally sheets (our paraphrase). Same URL.
3. Canada: rounding to the nearest five cents applies to cash only, on the final bill after tax. https://www.taxtips.ca/smallbusiness/penny-elimination.htm
4. Tested in our app: it lists the bills and coins to hand back.
5. Tested in our app: closing a shift shows should-be, counted and the difference.
6. Tested in our app: a voided sale stays on record.
7. Tested in our app: a shift left open overnight is flagged the next day.
8. Tested in our app: a price change does not alter sales already made.
Quotes came through a page-fetch tool; open each page once before publishing a quote.

## Things we must not claim
- That it takes cards or any payment, handles tax, or is accounting software.
- "Never short", "stops theft", "saves X minutes", any customer numbers, reviews or testimonials.
- Sync between phones, cloud backup, offline install (not an installed app; offline use not tested).
- "Official" Canadian or US compliance. US rounding is an optional switch; we did not check US rules.
- Tested on real phones, Safari, Firefox or paper printing (it was not).

## Limits
- One device, one cash box, one open shift at a time. Data can be lost if browser data is cleared.
- 24 items, 99 of an item per order, 300 shifts, 5,000 sales. Money up to $99,999.99 per entry.
- A void cannot be reversed. A closed shift cannot be reopened. Opening cash cannot be edited after start (use "money put in / taken out" with a reason).
- No $2 US bill, $1 or 50-cent US coin in the count list (type one total instead). Countries change denominations only; no currency conversion.
- An order not yet completed is kept per browser tab only.
- Day totals follow the calendar date of each sale; a shift block always shows the whole shift, so after midnight the two can differ.
