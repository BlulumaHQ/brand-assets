# Blue Room Moves - rules (written before the app)

## Data
- Room: name (1-30 chars, unique ignoring case), sleeps 1-20, optional tag (<=30). At most 8 rooms.
- Booking: guest label (1-20), room, arrival, departure (after arrival, at most 365 nights), people 1-20,
  optional needed tag, "do not move" flag, "already arrived" flag. At most 200. Two bookings may not share a room on
  the same night (refused on entry and import). Departure day is free for a new arrival.
- Request: arrival (today or later), nights 1-30, people 1-20, optional needed tag, caller label (needed only to apply).
- Dates are local calendar dates, years 2000-2100 (departure too).

## Who can move
- Bookings with departure <= today are ignored.
- Fixed: arrival < today; or arrival = today with "already arrived" ticked (the tick means nothing on other dates);
  or "do not move". Every other booking is movable.
- A room suits a party if sleeps >= people and, when a tag is needed, the room tag equals it (ignoring case and
  outer spaces). A movable booking may stay in its current room even if that room does not suit it; if it moves it
  must go to a suiting room. The caller needs a suiting room. A booking keeps one room for the whole stay.

## Answer
1. No suiting room at all: cannot fit.
2. Full nights: a requested night is full when that night alone has no one-to-one room assignment for that night's
   guests (fixed in their rooms, movable in any allowed room) plus the caller. Any full night: cannot fit, list them.
3. A suiting room with no booking overlapping the request: fits directly in the first such room (list order);
   others are listed as also free.
4. Otherwise search. Only movable bookings connected to the request by a chain of overlapping dates (through movable
   bookings) can need to move. More than 60 of them: not proven.
   Choose by: (a) fewest moved bookings; (b) fewest total nights of moved bookings; (c) caller room earliest in the
   list; (d) room numbers, compared booking by booking in order of arrival, departure, list position: earliest wins.
5. No arrangement: cannot fit (no full night; whole stays are the reason).
6. Search budget 2,000,000 steps. If spent before any plan: "not proven". If a plan exists but the budget ends
   before (a)-(d) are settled: show it, marked "may not be the fewest moves". Never "no" from a stopped search.

## Apply / undo
Apply moves the bookings and adds the caller as a booking in one step (one undo). It needs a caller label, then
clears the request. Undo holds 30 steps. A change from another tab restarts undo.

## Grid
14 nights starting at the later of today and (request arrival - 2); today if there is no valid request.
A cell shows the first 2 characters of the guest label. Proposed caller nights show "+".

## Sample
Bookings still marked sample (and the sample arrival date until you edit it) move with today, all together. If moving
them would overlap a booking of yours in the same room, none move and the screen says the sample is old. Editing a
booking removes its sample mark; Apply moving it does not. Clear sample data removes sample bookings, sample rooms
(one holding your booking stays) and the caller fields you have not changed.
Damaged saved data: editing is off until "Start fresh".
No rounding anywhere: all numbers are whole counts and dates.
