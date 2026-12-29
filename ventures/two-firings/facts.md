# Two Firings - facts for the design team (read 2026-12-29)

## Customer
A potter working alone with one kiln, taking wholesale orders from 2 to 6 small shops.

## The one problem
With these orders in hand: by which day must throwing start, what goes in each kiln load, and which order will be late.

## What the product does (only things tested in our app)
- Takes: pieces thrown per work day, work weekdays, drying days, bisque load size and days, pieces glazed per day, glaze load size and days, packing work days, extra % for loss, optional "kiln free from" date.
- Up to 12 orders of the user's own: shop, item, pieces, delivery date, and optionally pieces already thrown (with the date they are dry), bisqued or finished.
- Shows per order: on time / late by N days, ready date, pieces planned with spares, and the latest start if it were the only order.
- Shows for all orders: "start throwing no later than <date>" for the ones on time today.
- Kiln load list (date, unload date, bisque or glaze, which orders and how many) and a 7-day week plan that can be paged forward and printed.
- JSON backup and restore, undo, built-in sample (made-up shops). No account; data stays in this browser.
- One fixed rule, shown on screen: earliest delivery date first; one kiln for both firings; a load goes in when full or when all remaining pieces of the most urgent order for that firing are waiting.
- Worked example (test/spec.md): 18 mugs, 10% loss, 10 thrown a day Mon-Fri from Mon Jan 4 2027, dry 3, loads of 20, firings 2 days, 10 glazed a day, pack 1 (the unloading day counts as the packing day): ready Fri Jan 15.

## Name and name check
Two Firings (first candidate). Searched 2026-12-29 by web search: "Two Firings" pottery app OR software OR company; "Two Firings" ceramics studio OR "Two Firings Pottery" company; "Two Firings" app; "Firing" pottery order planner app "two firing" kiln schedule app name.
- No product or company named Two Firings appeared in those results.
- Nearest things seen: other kiln or pottery software with different names (KilnStack, Kilnflo, KilnRun, Kiln Fire, KilnTrail).
- App Store / Google Play searched only through web results. Domains and trademark registers: not checked. The word "Two" alone was not searched.
- This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Name | URL | Price as shown | Limit seen on its page | Read |
|---|---|---|---|---|
| ClayCalc Production Planner | https://claycalc.com/calculators/production-planner | free | One run per calculation; no delivery date check seen; phases one after another; no weekends | 2026-12-29 |
| KilnStack | https://kilnstack.io/ | $19/mo Solo at launch (reg. $29); $39/mo Production (reg. $79); 30-day trial, card required | Has a task scheduler; page does not say it works against order due dates | 2026-12-29 |
| Kilnflo | https://kilnflo.com/ | $49/mo (other tiers $99-$199 "coming soon") | Studio piece tracking and member billing; no order due dates mentioned | 2026-12-29 |
| Ardent Seller | https://www.ardentseller.app/use-cases/pottery-ceramics | no price on that page ("Start free") | Costing and inventory; no scheduling against due dates mentioned | 2026-12-29 |

Complaints: we found no user complaint we could verify. Do not write that users complain about these tools. (One forum-style source, thepotterydailies.substack.com, could not be read and was not retried.) Features were read from pages, not tried.

## Copy / Avoid / Different
- Copy: ClayCalc's few plain inputs (daily making, drying, two kiln sizes, firing days, loss %), free and instant.
- Avoid: a studio management suite, monthly fee and card before the first answer; a single-order estimate that ignores the other orders sharing the kiln.
- Different: several shop orders share one kiln and one pair of hands; work weekdays; each order gets early/late days; a week plan to print. Do not claim no one else does this: not verified.

## Facts usable in 7 posts and the site
1. Tested: it says which order will be late and by how many days.
2. Tested: it says the latest day to start throwing so on-time orders stay on time, under its one rule.
3. Tested: it lists every kiln load, bisque or glaze, with the orders and piece counts in it.
4. Tested: 10% extra on 18 pieces is planned as 20 (always rounds up, per order).
5. Tested: drying and firing count weekends; throwing, glazing, loading and packing only on your work days.
6. Tested in Chromium: the print-out fit one Letter and one A4 page for the sample, for 6 orders, and for 12 orders with ordinary-length names.
7. ClayCalc's planner page says its phases run strictly one after another and it does not account for weekends or holidays. https://claycalc.com/calculators/production-planner (for internal positioning; do not name it in posts)

## Things we must not claim
- Best, optimal or fastest schedule; a guaranteed delivery; "never late".
- Any firing temperature, program, cooling or safety guidance.
- "Always fits one page" (12 orders with 60-character shop and item names printed on 2 pages; printing not tested on paper, Safari or Firefox).
- Customer numbers, reviews, testimonials, time saved. Sync, cloud, booking, invoicing.
- That competitors lack a feature.

## Limits
- A load is a number of pieces; size and shelf space are not considered. One load size for each firing.
- Plans forward from today with a fixed rule; another loading choice could finish sooner. It waits for a full load or the urgent order, so it can leave the kiln empty.
- The user must update the "already" numbers as work gets done; nothing is marked done automatically.
- Thrown pieces with no dry date are treated as thrown today.
- No holidays, sick days, trimming/handles as steps, materials or delivery travel. Delivery and ready dates are calendar days.
- One kiln only. Data on one device.
