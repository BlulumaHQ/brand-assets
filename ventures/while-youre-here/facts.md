# While You're Here - facts for the design team (read 2026-12-29)

## Customer
People in the US and Canada who just moved into an older first home and have a list of small repairs copied from the
inspection report.

## The one problem
A pro bills a minimum (say 2 hours). Which other small jobs on the list fit in time already paid for on this visit,
so there is no second call-out fee?

## What the product does (only things tested in our app)
- Takes: jobs (name, type of pro, the minutes a pro estimated, priority Must / Soon / Someday) and, per type of pro,
  call-out fee, hourly rate, minimum billed minutes, billing step, optional visit date.
- You tick the main job(s). It shows billed minutes, spare minutes already paid for, and the best set of other jobs
  for that pro that fits without adding billed time: most Must, then most Soon, then most Someday, then most minutes,
  then list order (checked against brute force on 2,500 random lists).
- Shows the visit cost to the cent, what adding any one left-over job would cost on top, and what all left-over jobs
  would cost as a second visit.
- "Copy list for the pro" (main jobs, then the "if time allows" jobs; no prices). Mark jobs done. Undo, JSON backup
  and restore. No account; the list stays in this browser.
- Built-in sample (made up): $45 call-out, $80/h, 120-minute minimum, 30-minute steps, 45-minute main job. Three
  more jobs fit (70 of 75 spare minutes); visit $205.00; adding the drywall patch makes it $245.00; the three
  left-over jobs as a second visit $205.00.
- Screen says: times are your own guesses from what a pro told you; ask the pro before booking; not a safety or code
  judgment; gas, electrical or structural work goes to a licensed pro; it does not find or book anyone.

## Name and name check
While You're Here (first candidate; slug while-youre-here). Searched 2026-12-29 by web search: "While You're Here"
app home repair list; "While You're Here" handyman company; "While You're Here" app Google Play OR Facebook home
repair service; "While You're Here" trademark app OR software OR company; "While You're Here" podcast OR newsletter
OR cleaning company / LLC; "Here" OR "While" home repair list app name home services "WhileHere" OR "While Here";
"while you're here" small jobs handyman slogan / business name.
- No product or company of that name in the same category appeared in those results.
- It is an everyday phrase, so it is likely weak to protect and hard to search for.
- App Store, Google Play, Facebook: seen only through web search results, not searched inside them (未查).
  Domains and trademark registers: 未查. "name company" was searched as handyman / LLC queries.
- Verdict: pass. 初步查名，不是商標律師檢索。

## Competitors (pages read through a page-fetch tool, not tried by hand)
| Name | URL | Price as shown | What its page shows / limit / complaints |
|---|---|---|---|
| HomeZada | https://apps.apple.com/app/id473722482 | free tier; paid Premium and Deluxe (amounts not shown in what we read) | Broad home management with projects and maintenance; no visit-fitting seen. Store reviews: "I could store the same information more flexibly in a simple spreadsheet." (2023), "The reporting function was poorly designed and didn't work." (2024); 1.0 from one rating |
| Thumbtack repair estimate | https://repair.thumbtack.com/repair-pricing/home-buyers | "for free" | Prices repairs from an inspection PDF within 24 h and can book pros; page says prices are estimates. No time-block fitting seen. No complaints found |
| RepairRadar | https://apps.apple.com/us/app/id6759541528 | free; $6.99 / $12.99 / $19.99 a month tiers | Repair log, costs, warranties, schedules; no visit-fitting seen. One rating, no written reviews |
| AllBetter article | https://allbetterapp.com/handyman-services-list/ | free article | Advises stacking 3-5 small jobs into a 2-hour block, done by hand; no tool for homeowners. No complaints found |
| Spreadsheet or notes app | - | free | The manual way; you add up minutes yourself |

Other apps may do this; we did not find one in our searches, which is not proof.

## Copy / Avoid / Different
- Copy: free, no signup, answer on the same screen; plain "estimate" language.
- Avoid: a broad home-management suite; lead capture or booking; price guesses we did not get from the user.
- Different: uses the pro's minimum and billing step and says exactly which of your jobs fit at no added billed time.

## Facts usable in 7 posts and the site
1. "Most handymen have a 1- or 2-hour minimum, so a 30-minute job costs the same as a 90-minute one."
   https://allbetterapp.com/handyman-services-list/
2. Same page advises to "book a 2-hour block and stack 3-5 small jobs into one visit." (same URL)
3. It is "common for handymen to charge a minimum, typically of 1-2 hours." https://www.taskrabbit.com/cost-guides/general-handyman
4. Same page: "combine them into one visit to make the most out of your handyman's visit."
5. "Even if something takes less than 1 hour to complete, you still pay the minimum rate." https://fixr.com/costs/handyman
6. A contractor on a forum (2010): "tell the customer that they were paying for half a day so they might as well
   either wait lump a few small things together" https://www.finehomebuilding.com/forum/minimum-charge
7. Tested in our app: the fit jobs add no billed time by the numbers entered.
8. Tested in our app: it shows what one more job would add, and what the leftovers cost as a second visit.
9. Tested in our app: with the sample numbers, a 30-minute extra job turns a $205.00 visit into $245.00.
Quotes came through a page-fetch tool that returns a model's reading of the page; open each page and check the wording
before publishing any quote. Prices in those articles are their claims, not ours.

## Things we must not claim
- A saving amount, "never pay a second call-out", or that the pro will finish everything in the time.
- That times, prices or fit are accurate; they are the user's own entries.
- Any safety, code, inspection, gas, electrical or structural judgment. That it finds, vets or books pros.
- Reads or imports an inspection report (the user types the jobs).
- User numbers, reviews, testimonials, sync, cloud backup, accounts. That competitors cannot do something.

## Limits
- One main visit per type of pro; no setup, travel between rooms or parts time unless the user puts it in the minutes.
- Parts, tax, flat-rate quotes, after-hours rates, job order dependencies and two-person jobs are not modelled.
- The second-visit figure treats all leftovers as one visit at the same terms, however long.
- "Adding one" keeps the chosen jobs; it does not search for a cheaper mix that includes that job.
- 100 jobs; 1-1440 minutes; dates 2000-2100. One device, one browser. Tested in Chromium only; no real phone.
- The feedback form has no sending code in app.html on its own; delivery is untested.
