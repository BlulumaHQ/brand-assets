# Blue Room Moves - facts for the design team (read 2026-12-29)

## Customer
Owners of 2-8 room inns and B&Bs in the US and Canada who answer the phone themselves and keep rooms in a notebook or
spreadsheet. (Target customer from the brief; not validated with any owner.)

## The one problem
A caller wants several nights and every room is blocked on some night. Which bookings that have not arrived could move
to another room so the caller fits, moving as few as possible?

## What the product does (only things tested in our app)
- Takes: up to 8 rooms (name, sleeps, optional tag); bookings (name or initials, room, arrival, departure, people,
  optional needed tag, "do not move", "already arrived"); a caller (arrival, nights, people, optional tag).
- Answers: a room is free with no moves; or which bookings to move from which room to which; or cannot fit, naming
  nights where no suitable room can be freed; or "Not proven" if the search limit is hit.
- Guests who arrived before today, or today and ticked "already arrived", never move. A stay stays in one room.
- Departure day is free for a new arrival. Fewest moves first, then fewest nights moved (test/spec.md).
- One tap applies the plan and books the caller; Undo reverses it (30 steps).
- 14-night grid that fits 390px and 375px. JSON backup and restore. No account; data stays in this browser.
- Built-in made-up sample: 4 rooms, 8 bookings; a 3-night caller fits after moving 2 bookings.
- Screen says: ask guests before moving them; no booking sites, payment or messages.

## Name and name check
Blue Room Moves (first candidate, slug unchanged). Searched 2026-12-29 by web search: "Blue Room Moves" app OR
company inn booking; "Blue Room Moves" company moving; "Room Moves" app hotel booking software; "Blue Room" booking
software bed and breakfast; "BlueRoom" hotel software app; "Blue Room Moves" OR "RoomMoves" app App Store Google Play
Facebook.
- No product or company named Blue Room Moves appeared in those results.
- Nearby names: moving companies called Blue Moving / Blue Movers (different job); BluePMS, a hotel system listed at
  https://slashdot.org/software/p/BluePMS/ (different name, not opened). "Room move" is ordinary front-desk wording.
- App Store, Google Play and Facebook: seen only through web search, not searched inside them (未查 there).
  "Moves" + category on its own, domains and trademark registers: 未查.
- Verdict: pass. 初步查名，不是商標律師檢索。

## Competitors (pages read through a page-fetch tool, not tried by hand)
| Name | URL | Price as shown | What its page says / limit | Read |
|---|---|---|---|---|
| Hostaway Smart Reservation Assignment | https://support.hostaway.com/hc/en-us/articles/47325891672731-Multi-Unit-Listings-Smart-Reservation-Assignment | none on the page; https://hostaway.com/pricing is a quote form | Moves unpinned reservations automatically across units of a multi-unit listing; check-ins within the next two weeks | 2026-12-29 |
| ResNexus Unit Optimization | https://resnexus.com/Features/unit-optimization.html | not on the page; Capterra shows ResNexus from $30/month (https://www.capterra.com/p/129392/Reservation-Nexus/pricing/), which may not include this | Nightly shuffle within a unit type; "only available to campgrounds and RV parks" (tool's reading) | 2026-12-29 |
| StayBlock | https://stayblock.pages.dev/ | $0 upfront, 9% of added revenue | Nightly reshuffle of same-type rooms, connects to a PMS; early pilot with 2 properties | 2026-12-29 |
| freetobook Auto-Assign | https://en.freetobook.com/blog/introducing-auto-assign-your-key-to-effortless-room-allocation/ | not on the page | Assigns bookings to room numbers; page does not say whether it moves already-assigned ones | 2026-12-29 |

Complaints (paraphrase or short quote through the fetch tool; open the page before publishing):
- Beds24 forum, a host asking for a way to lock bookings so they are not moved: "if I do not give them the right room
  it is very possible to cancel." https://forum.beds24.com/viewtopic.php?p=5328
- ResNexus: Capterra's page summarizes complaints about cost and price increases (URL above). Not about room moving.
- No user complaint found for Hostaway's feature, StayBlock or freetobook Auto-Assign.
- A Mews user-request page (https://feedback.mews.com/forums/918232-mews-operations-pms/suggestions/47613044-reassign-reservation-spaces)
  redirected and could not be read (未查).

## Copy / Avoid / Different
- Copy: let the owner lock a booking; say exactly which booking goes from which room to which.
- Avoid: moving guests silently or automatically; needing a property system or channel connection.
- Different: works from a hand-kept list, only when a caller is on the line, the owner decides and applies.

## Facts usable in posts and the site
1. A host on a forum: "I have many repeat guests that they want a certain room for their reasons."
   https://forum.beds24.com/viewtopic.php?p=5328
2. Same thread, on fitting long stays: "you may need to shuffle 5-6 bookings." same URL (check wording)
3. Some property systems reshuffle rooms automatically, e.g. Hostaway for multi-unit listings (URL in table).
4. StayBlock describes reshuffling same-type rooms so scattered gaps merge into bookable blocks. https://stayblock.pages.dev/
5. Tested in our app: guests already arrived and "do not move" bookings are never moved.
6. Tested in our app: it names the fewest moves, and each move by guest, dates, old room and new room.
7. Tested in our app: a room freed on departure day can take a new arrival.
8. Tested in our app: when it cannot fit, it says so, and names the nights when no suitable room can be freed.
9. Tested in our app: one tap applies the moves and books the caller, and one Undo reverses all of it.

## Things we must not claim
- That competitors cannot do this, or that nothing else does it (other tools do reshuffle rooms).
- Any revenue, occupancy or time saved; user numbers, reviews, testimonials.
- Booking-site sync, calendar import, payments, messages to guests, accounts, cloud backup, shared use across devices.
- "Always finds an answer" (large cases can end as "Not proven" or "may not be the fewest moves").
- That guests will agree to move.

## Limits
- 8 rooms, 200 bookings, 60 linked movable bookings per search, a 2,000,000-step search budget; stays 1-30 nights.
- One tag per room and per need. No room types, rates, cleaning days or minimum stays. No splitting a stay across rooms.
- Two bookings cannot overlap in one room, so an existing double booking cannot be entered.
- Chromium only; no real phone, Safari or Firefox. The feedback form's sending was not tested.
