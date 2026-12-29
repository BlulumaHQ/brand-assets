# Chairturn - facts for the design team (read 2026-12-29)

## Customer
Freelance bridal hair and makeup artists working weddings in teams of 1-4.

## The one problem
Who sits in which chair at what time, worked backwards from the time everyone must be ready, printed on one sheet to tape to the mirror.

## What the product does (only things tested in our app)
- Takes: wedding date, ready-by time, buffer, changeover minutes, bride rule (last / second to last / none), optional break, 1-4 artists (hair, makeup or both, earliest arrival), 1-16 people (hair and makeup minutes, optional "must be done by", optional artist lock and pinned start).
- Makes a schedule on a 5-minute grid and states the first start in large type ("First face in the chair at 7:35 AM" style).
- Says "Latest possible start" only when its search proved it; otherwise "A schedule that works". With larger parties and uneven minutes the second label is common.
- With no schedule, it prints none. It says "No schedule fits these rules" only when proved; otherwise "We could not find a schedule in time - this does not prove there is none". It lists blocking limits it can see (with minutes short) and changes it has checked would work; there may be none to list.
- Stops searching after about 2 seconds, plus 1.5 seconds for fix suggestions; stopping removes a claim, never adds one.
- Views by artist and by person; a mirror sheet; plain text for the group chat.
- "Running late from here": later chairs that depend on it move; shows who finishes after ready-by; the plan is kept.
- Several saved weddings, duplicate, JSON backup export/import, undo. No account; data stays in this browser.
- Built-in sample (made up): Priya and Sam, 2 artists, 5 people, ready by 11:00 AM, first chair 6:30 AM.
- Worked example (test/spec.md): 1 artist, bride 60+45, bridesmaid 30+30, gap 5, ready-by 10:00, buffer 15 gives 6:55 AM.

## Name and name check
Chairturn (first candidate). Searched 2026-12-29 by web search: "Chairturn" app; "Chairturn" OR "Chair Turn" salon scheduling company software; "Chairturn" company; "Chairturn" Google Play app; "Chairturn" Facebook page; "chair" + bridal makeup schedule app; "turn" + bridal hair makeup scheduling app.
- No product or company named Chairturn appeared in those results.
- Nearest thing found: "Chair Turn Tracker: an app idea for salons and barbershops" (https://soonbuilt.com/ideas/salons-and-barbershops/chair-turn-tracker), an idea page, not a product; measures service duration per stylist. Also unrelated apps with "Chair" or "Turn" in the name (ChairWatch, MyChair, Smart Turn Tracker).
- App Store and Google Play: checked only through web search results, not by searching inside the stores. Domains and trademark registers: not checked.
- Verdict: pass. This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Name | URL | Price as shown | Complaint / limit | Read |
|---|---|---|---|---|
| Glamourithm | https://www.glamourithm.com/ | first 7 weddings free, then from $9.99/month; hand-built schedules free | Its own page: "A laptop or tablet is easier for building a schedule." No independent user complaint found. | 2026-12-29 |
| BrushCallSheet | https://brushcallsheet.com/ | $25 / $59 / $125 per month (USD) | Monthly fee even for a solo artist. No independent user complaint found. | 2026-12-29 |
| Veil Studio | https://veilstudio.app/ | £14.99 a month or £149.99 a year, first month free, card taken at signup | A whole business suite (quotes, invoices, bookings). No independent user complaint found. | 2026-12-29 |
| Mobile Beauty Team calculator | https://www.mobilebeautyteam.com/bridal-timeline | free | No limits stated on the page. No user complaint found. | 2026-12-29 |
| Beauty Infinity schedule calculator | https://beautyinfinity.co.uk/schedule-calculator | no price shown | Aimed at brides; times are adjusted by hand. No user complaint found. | 2026-12-29 |

Complaints: we looked for user complaints about these tools and found none we could verify. Do not write that users complain about them. Competitor features were read from their pages, not tried.

## Copy / Avoid / Different
- Copy: work backwards from the ready-by time; print, copy and share; the artist's own minutes per service.
- Avoid: signup and monthly fees before the first sheet; a business suite around one schedule; stating a schedule is best when it is not proved.
- Different: one job only, no account; says when the start is proved latest and when it is not; when it gives no schedule, says whether that is proved and what blocks it where it can tell; one-page mirror sheet. Do not claim others lack these: not verified.

## Facts usable in 7 posts and the site
1. "Expect bridal party hair and makeup to take one to two hours per person." https://theknot.com/content/wedding-hair-and-makeup-timeline
2. "Bridal hair and makeup can take two to three hours, depending on the bride's requested style and timing." same URL
3. A bride on a forum, about her artist's plan: "My HMUA called me to plan out our schedule for the day of. It seemed pretty early to me." https://www.weddingwire.com/wedding-forums/how-early-is-too-early-to-start-getting-ready-on-the-day-of/3d2cd81eed7833e1.html (June 2018)
4. A reply in the same thread: "half an hour between being done and your photographer arriving isn't much time at all" same URL
5. "Static templates assume a fixed party size and a fixed number of artists." (a competitor's blog; do not name it in posts) https://www.glamourithm.com/blog/wedding-hair-and-makeup-timeline-template
6. Tested in our app: it names the first chair time and whether that is proved the latest possible.
7. Tested in our app: when a limit such as chair time is short, it says by how many minutes, and suggests changes it has checked.
8. Tested in our app: tap a chair, mark it late, see who now finishes after ready-by; the original plan stays.
9. Tested in our app: mirror sheet fit one Letter and one A4 page in Chromium with 4 artists and 14 or 16 people, long names.
Quotes were taken through a page-fetch tool (direct download was blocked here); open each page once before publishing a quote.

## Things we must not claim
- "Always the latest possible start" or "optimal schedule" (often it is only "a schedule that works").
- "Tells you whether your morning fits" or "always says why it does not": sometimes it cannot decide in time, and sometimes no single blocking limit exists.
- "Never wrong", "guarantees you finish on time", "saves X hours", any customer numbers, reviews or testimonials.
- Sync between phones, sharing links, cloud backup, booking, payments, trials.
- "Fits one page on any printer" (tested in Chromium only; not on paper, Safari or Firefox).
- That competitors lack a feature.

## Style (given)
專業彩妝臉譜紙＋試色抹痕；銅土 #B8643C、冷灰紫 #8E8AA3、紙白；Ibarra Real Nova＋Wix Madefor Text；不用花邊、鑽戒、金字、整張模特兒臉。The app itself stays neutral.

## Limits
- One wedding date per schedule; nothing before 4:00 AM, nothing across midnight; 5-minute steps.
- 1-4 artists, 1-16 people, 50 weddings. No travel time between rooms or venues; artists have arrival times but no leaving times.
- Hair and makeup can be done in either order (no "hair first" rule).
- One break per wedding.
- A calculation usually takes well under a second; the cap is about 3.5 seconds (measured about 2.9 s worst on our three hard cases with the processor slowed 6x in Chromium; no real phone tested).
