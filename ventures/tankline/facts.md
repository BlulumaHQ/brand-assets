# Tankline: facts for the design team
All web pages read 2026-12-29 through a page-fetch tool (some returned a stored copy, dated below). Quotes are as that tool returned them; re-open the page before printing one.

## Customer
A one-person mobile car washer / detailer with a van that carries its own water tank. (Our assumption from the brief; no customer interviews were done.)

## The one problem
With today's cars, how far does the water in the tank go, before which stop must I refill, and what is the least I have to add?

## What the product does (tested in our app)
- Tank size, water at start (per day), and a reserve it never plans to pump below.
- Vehicle types with water per wash that the washer types in; US gallons or litres, real conversion, switching back and forth changes nothing stored.
- Today's and tomorrow's route (yesterday too): stops in your order, optional time, type, one-off water amount, whether the customer's tap can be used, done tick, move up and down.
- Refills anywhere between stops: fill up, or add a set amount.
- Finished stops are counted first, wherever they are in the list; a refill just above a finished stop counts as done.
- Shows water on arrival and on leaving for each stop, the first stop you must refill before, the least to add and which stop that gets you through (plus what that stop alone needs), and later refills if more are needed. It plans the fewest refills, each as late as possible; each amount counts on earlier ones adding only their own least amount.
- A stop too big for one full tank is named, with how much short.
- Warns when stop times are out of order and can sort by time when asked. Lists yesterday's stops on Today.
- A missing water amount is never treated as zero: it says it can't work it out.
- Optional: enter what a finished job actually used, and keep that as the type's new amount.
- Data is saved only in this browser on this device; backup file and restore; undo. No account, no server, sends nothing (only the feedback form, once the site wires it up).

## Name and name check (2026-12-29)
Name: Tankline (given). Slug: tankline. Backups (Refill Stop, Dry by Three, Bucket Four, Wetday) not needed.
Searched (web search only): "Tankline app OR software OR company water tank"; ""Tankline" app Google Play OR App Store OR Facebook"; "Tankline mobile detailing OR car wash software company"; ""Tankline" company"; ""TankLine" software app water level"; ""Tank line" OR "Tankline" Facebook mobile detailing water tank"; "van water tank level app for mobile car wash route water planner".
Nearest found: tank-monitoring apps with similar names (TankData, package com.tanklink.tankdata, https://appgoblin.info/apps/com.tanklink.tankdata/keywords/discovery ; TankLvlPro https://apps.apple.com/au/app/tanklvlpro/id1600221089) and tanker trucking firms called "... Tank Lines". No car wash, detailing or route-water product named Tankline appeared.
Not checked: App Store / Google Play / Facebook own search, domains, trademark registers.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| Urable (detailing business software) | https://sourceforge.net/software/product/Urable | "Starting Price: $25 per month" | No reviews there ("This software hasn't been reviewed yet"); water not mentioned on that page | 2026-12-29 (copy of 2026-12-13) |
| Jobber (field service software) | https://getjobber.com/pricing-plans/ and https://capterra.com/p/127994/Jobber/pricing/ | Core $49/mo monthly, $22/mo billed annually (the page's offer terms apply) | Review: "Pricing can become expensive as the number of users grows." Its detailing page does not mention water tank tracking (https://www.getjobber.com/industries/auto-detailing-software/) | 2026-12-29 |
| QuoteIQ (field service software) | https://intercom.help/quoteiq/en/articles/16152075-quoteiq-pricing-plans-2026 and https://www.capterra.com/p/10030635/QuoteIQ/reviews/ | Essentials $29.99 monthly (higher plans up to $699.99) | Review (2026-03-17): "There are a ton of features, so information overload does occur". Price page does not mention water tank tracking | 2026-12-29 (copies of 12-28 / 12-29) |
| Rule of thumb in your head | forum and guide pages below | Free | The status quo: a guess per car, plus spare | - |

## Copy / Avoid / Different
Copy: a day's job list in order with a done tick (the job software does this).
Avoid: CRM, invoicing and payments the washer did not ask for; made-up "typical" water figures presented as truth.
Different: water carried through the route stop by stop, with where to refill and the least to add. We saw no water-tank feature on the pages above; we have not checked every product.

## Facts usable in posts and site
- A forum member: "A 100 gallon tank will get you through 2 cars." (UncleDavy) https://autogeekonline.net/threads/question-for-mobile-detailing-guys-with-small-vans.120345/
- Same thread: "With it completely full I can get six jobs out of it, maybe 7." (sudsmobile) and "I use less than 20 gallons per car." (PAD). People's figures differ a lot; use your own.
- Same thread: "last thing is to run out of water doing a detail lol. That would be embarrassing" (TrustJesus)
- Another thread, 2007: "I can do 3-5 cars on my 65 gallon tank, depending on if they are all dirty SUV's or not.... lol" (Tex Star Detail) https://autogeekonline.net/threads/mobile-guys-how-much-water-to-bring.10346
- Another thread, 2012: "Bring what you think you need and then add a couple gallons to be safe." (buddhadog) https://autogeekonline.net/goto/post?id=699091
- A guide says a full detail "generally requires between 20 and 35 gallons of water." https://engineerfix.com/what-size-water-tank-do-you-need-for-mobile-detailing/ (general web guide, no source given there)
- "Never treats a missing amount as zero", "least amount to add", "data stays on this device": tested in our app.
- The app's sample numbers (100 gal tank, 10 reserve, 70 at start, sedan 15, SUV 22, pickup or van 30) are made up as demonstration. Never present them as typical.

## Things we must not claim
- Any user, customer, review, time, water or money saved.
- That it measures the tank, reads a sensor, uses GPS or maps, finds water points, or optimises the route order.
- That it sends reminders or messages, books customers, takes payments, syncs devices or backs up by itself.
- That it guarantees you will not run out: it is only as good as the amounts typed in.
- That it is the only or first tool for this, or that any quoted person or company uses or endorses it.
- That a price exists (none has been decided).

## Limits
- One device, one browser. English only. US gallons or litres.
- Shown values have one decimal (water held rounds down, water needed or used rounds up), so converted lines can differ by 0.1. Gaps under 0.1 of the screen unit are treated as rounding, not a shortage.
- Times are notes; the list order is the route order. Ticking a stop done does not move it; finished stops are still counted first, in list order.
- A customer tap is a note and a hint; it is not counted as water until you add a refill.
- Screen shows yesterday, today and tomorrow; older days are only in the backup file.
- For a stop too big for one tank, later numbers assume you got the extra water elsewhere and left with the reserve.
- Undo is cleared when another tab changes the data.
- Not tested on a real phone, iOS Safari, Firefox, or with a screen reader.
