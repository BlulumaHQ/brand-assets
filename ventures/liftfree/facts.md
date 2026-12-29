# Liftfree: facts for the design team
All web pages read 2026-12-29 through a page-fetch tool (some returned a stored copy, dated below). Quotes are as that tool returned them; re-open the page before printing one.

## Customer
The owner of an independent repair shop with 1 to 4 lifts who answers the phone and books the work personally. (Our assumption from the brief; no customer interviews were done.)

## The one problem
A caller asks when they can bring the car in: which bay can take a job of this many hours first, counting the bays held by cars waiting on parts?

## What the product does (tested in our app)
- Type the hours of work: up to three options, each with bay, drop-off day and time, and expected ready time. The first is the earliest of all.
- One tap on Book once the car is typed (on a first visit it first asks to start your own schedule and clear the samples, then you press Book again). Customer name is optional.
- Answers shown while samples are on screen are labelled as worked out with sample jobs; real bookings are never placed around sample cars.
- A booking whose drop-off time falls on a day off or outside opening hours is marked so you can call the customer.
- If the browser will not write the data, the screen says it is not saved.
- Work adds up only during opening hours (per weekday hours, optional lunch, days off), so a long job runs over several days. A car on a lift holds the bay overnight.
- Waiting on parts, car on the lift: the bay is held until the parts day plus the hours left. Parts date empty or passed: that bay gets no automatic times and a reminder to update it.
- A car waiting on parts off the lift holds no bay time.
- A booked or in-progress job past its expected finish and not marked done also blocks its bay.
- Overlapping jobs in one bay are marked as a clash. Nothing is moved.
- A two-week view per bay with free hours.
- Undo steps back one change per press (tested with random sequences of actions; history is lost on reload).
- 1 to 4 bays with names. Undo, JSON backup and restore. Data stays in this browser on this device.
- Not online booking. Nothing is sent to customers (only the feedback form submits, to us, once the site wires it up).

## Name and name check (2026-12-29)
Name: Liftfree (given as decided; check repeated). Slug: liftfree.
Searched (web search only): "Liftfree" auto repair scheduling; "Liftfree" app; "Liftfree" OR "Lift Free" company software; "Liftfree" company; Liftfree App Store OR Google Play OR Facebook; "lift free" garage bay booking software workshop; "Lift" auto repair shop scheduling software.
Nearest found: no product or company called Liftfree appeared. Nearby names are in other categories: workout apps (LiftStrong, Lifty, LiftNow), lifting-equipment companies and software (2Lift, LiftNow, Liftpad, "Lift Certified"). No same-category clash seen, so the name stays.
Not checked: searching inside the App Store, Google Play or Facebook themselves, domain availability, trademark registers.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| Shopmonkey | https://capterra.com/p/169022/Shopmonkey/ | "$239", "Flat Rate, Per Month" (starting price) | User review: "The monthly pricing is quite steep for a smaller independent shop." Another: "bit expensive for 1or 2 person". No scheduling complaint seen on that page | 2026-12-29 |
| ARI | https://capterra.com/p/201737/ARI/pricing/ | "Starting at $15.00" | User review: "The cost of ARI is very expensive for small shops" (review date not shown) | 2026-12-29 |
| AutoLeap | https://autoleap.com/scheduling and https://autoleap.com/features/scheduling/ | No figure on these pages: "Scheduling comes in every plan (see AutoLeap pricing)." | Schedule board with bays is part of a full platform. Complaints: not looked up | 2026-12-29 |
| BayNerve | https://sourceforge.net/software/product/BayNerve/ | "Starting Price: $49.99/month" | Page says it has not been reviewed yet; whole-shop system (estimates, invoicing, payments) | 2026-12-29 (copy of 2026-12-27) |
| BayDocket | https://www.capterra.ca/software/1110980/BayDocket | "Flat Rate", no amount shown | No user reviews | 2026-12-29 |
| Paper, whiteboard or a general calendar | - | - | The status quo (our assumption; not researched) | - |

## Copy / Avoid / Different
Copy: a per-bay board; a simple flat, small-shop framing.
Avoid: a whole shop system (estimates, invoices, payments, customer messages, online booking) just to answer "when can I bring it in".
Different: answers one phone question from hours of work, and treats a car stuck waiting on parts (including "nobody knows when") as holding the bay. We did not verify that no competitor does this.

## Facts usable in posts and site
- A shop owner on a forum (2015): "Six lifts, six cars taken apart in a major fashion waiting for parts." https://autoshopowner.com/forums/topic/10283-workflow-dead-end
- A reply in the same thread: "We're only a 2 bay shop, so two hold ups and a rainy week and my revenue went out the door." Same URL.
- A Shopmonkey review on Capterra: "The monthly pricing is quite steep for a smaller independent shop." https://capterra.com/p/169022/Shopmonkey/ (about that product's price; do not present it as praise for us).
- "Three options from the hours", "bay held until the parts day plus hours left", "no date or passed date blocks the bay", "clashes marked, nothing moved", "nothing sent to customers", "data stays on this device": tested in our app.

## Things we must not claim
- Any user, shop, customer, review, revenue gained, time saved or calls handled.
- That customers can book online, or that it texts, emails, calls or reminds anyone.
- That it tracks parts orders or knows when a part will arrive; the owner types the date.
- That it estimates labour hours, writes estimates or invoices, syncs between phones or computers, or backs up by itself.
- That it is the only or first tool that does this.
- That a price exists (none has been decided).

## Limits
- One device, one browser; a second person on another phone sees nothing.
- One job holds one bay; a job cannot be split or moved between bays automatically. Technicians are not modelled.
- Times are in 15 minute steps; one job is at most 200 hours; one lunch break, the same every day.
- A parts delivery is assumed to be there from opening on the parts day; if that day is today, work counts from now.
- A finished job must be marked done, or its bay is blocked once the expected finish passes.
- Sample jobs are rebuilt from today's date each day and are cleared as soon as you save anything of your own (after asking).
- Undo history is lost on reload, and after a change arrives from another tab.
- English only.
