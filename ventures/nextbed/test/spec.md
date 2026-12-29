# Nextbed matching rules (spec v1)

## Records
- Plot: label (1-20 chars, unique among plots in use, case-insensitive), size full | half | raised, openSince (date), add number.
  A plot in use can be retired only with no gardener and no live offer; retired plots vanish from all lists, history keeps the label.
- Person: name (1-80), contact (0-120), note (0-300), joined date, add number, sizes accepted (at least one), hold (reason + date) or none.
- Offer: plot, person, made date, reply-by date, outcome: none (live) | accepted | declined | noreply | withdrawn.
- One shared counter gives every add and every "moved to end" a number. Larger = later.

A person is in exactly one of: waiting, gardener (holds one plot), former (gave up), removed.

## Derived plot state (never stored)
gardened if a gardener holds it; else on offer if it has a live offer; else open.
A live offer is **lapsed** when today > reply-by (so: the day AFTER reply-by). A lapsed offer is still live until the coordinator records an outcome; the plot stays "on offer" and the person still holds a live offer.

## Waitlist order
Key = (moved date, move number) if the person was ever moved to the end, else (joined date, add number). Ascending.
Position = 1,2,3... over ALL waiting people (held people and people with live offers included).

## Who's next
Plots considered: state open. Order: openSince ascending (empty longest first), then add number.
For each plot in that order, walk the waitlist in order. Each person is passed over for the FIRST reason that applies:
1. offer: they hold a live offer (names the plot)
2. declined: they declined this same plot before (any time)
3. noreply: a confirmed no-answer from them for this same plot (so "keep place" never loops the same plot back to them)
4. size: they do not accept this size
5. hold: on hold (with reason)
6. taken: already suggested for an earlier plot in this round (names that plot)
The first person with no reason is the suggestion, and is reserved: one person gets one suggestion at a time. Passed-over people are those walked before the suggestion (everyone if there is none).
Withdrawn offers do not count against anyone.

## Offers
- Only for an open plot and only to its current suggestion. made: 2000-01-01..today. reply-by: made..made+365 (default made + replyDays; replyDays 1-60, default 7).
- The history line records the person's position and the passed-over list (first 100) at the moment the offer is recorded.
- accepted: person becomes the gardener of the plot, leaves the waitlist, hold cleared; fee = garden's season fee, unpaid; required hours = garden's; renewed for the current season.
- declined: if garden setting onDecline = end, the person is moved (moved date = today, new number); else keeps place.
- noreply: only allowed once lapsed. Same, using setting onNoReply.
- withdrawn: nothing else changes.
- Accept / decline are allowed on a lapsed offer (coordinator's call).

## Waitlist actions
hold needs a reason (1-200); release clears it. A hold does not cancel a live offer. Remove: person leaves the list; a live offer of theirs is withdrawn. Joined date 2000-01-01..today.

## Gardeners
- Can be added directly to an open plot (for existing gardeners).
- Season is a year number. Fee in integer cents (0..10,000,000); input allows at most 2 decimals, anything finer is rejected (so nothing is ever rounded). Paid date or blank (= owed).
- Hours in integer quarter-hours. One entry 0.25..24 h; required 0..1000 h. A season is a calendar year: logged = sum of entries DATED in the current season's year (a backdated December entry counts to that earlier year; the screen says so while you type). Short = max(0, required - logged).
- Not renewed yet = gardeners whose renewed season < current season.
- New season: season + 1; every gardener's fee paid date is cleared (fee set to the garden fee); required hours set to the garden's; only hours dated in the new year count.
- Give up: person becomes former; the plot's openSince = today.

## Totals
open / on offer / gardened plots; waiting; on hold; lapsed; not renewed; gardeners owing (paid blank and fee > 0) and the sum owed; gardeners short on hours.

## Public list
Waiting people in order: position and initials only. Initials = first character of each of the first 3 words (split on space and hyphen), upper case, each followed by ".".

## History
Kinds: plot_added, plot_edited, plot_retired, joined, edited, held, released, removed, gardener_added, offered, accepted, declined, noreply, withdrawn, gave_up, renewed, new_season, hours, paid, unpaid.
Per plot: entries with that plot. Per person: entries about them, plus offers that passed them over.

## Undo
Undo restores the data as it was before the most recent change. Undoing again goes one change further back. It never skips over newer work.

## Dates
Local calendar dates Y-M-D, 2000-01-01..2100-12-31, real days only. Arithmetic on calendar days.

## Worked example
Settings: replyDays 7, decline = end, no reply = keep. Today 2027-03-01.
Plots: A (full, open since 03-01, added 1st), B (full, open since 03-01, added 2nd), C (half, added 3rd).
Waitlist: 1 Ana (full), 2 Bo (half), 3 Cy (full, half), 4 Di (full).
Who's next: A -> Ana. B -> Ana passed (suggested for A), Bo passed (size), -> Cy. C -> Ana (size), -> Bo.
Offer A to Ana on 03-01: reply-by 03-08. On 03-08 it is not lapsed; on 03-09 it is.
Ana declines on 03-09: moved to end: order Bo, Cy, Di, Ana. A -> Bo passed (size), -> Cy. B -> Bo (size), Cy (suggested for A), -> Di. C -> Bo.

## Input rules
- Text is trimmed, runs of white space collapsed to one space, then length checked.
- Money: digits, optionally "." and 1-2 digits ("40", "40.5"). Hours: the same, and also a bare fraction (".5"). Blank, "-1", "1e3" are rejected; money ".5" is rejected. Money whole part up to 9 digits, hours up to 6.
- Days to reply: a whole number 1-60.
- A plot's size cannot change while it has a live offer.
- Remove-from-waitlist reason is optional (0-200).
- Fee paid date and hours date: real dates, not in the future.
- "Mark renewed" on someone already renewed is refused. Season cannot pass 2100.
- A refused action changes nothing (and is not undoable).

## Payments
- "Mark fee paid" (only when a fee above 0 is unpaid) records paid date and a history entry "paid" with amount and date.
- Editing a gardener logs "edited", then "paid" (amount, date) if a paid date is now set and the date or amount changed, or "unpaid" (old amount, old date) if a paid date was cleared.

## Offer with a reply-by date already past
Refused unless the coordinator ticks "record it anyway". reply-by = today needs no tick.

## Samples (all or nothing)
- The whole saved data is either sample or own; there are no mixed records.
- First open shows samples, not saved. The first attempt to change anything (every card button that changes data, and Save settings) asks: "Start my own garden" or "Keep trying with samples". Asked once.
- Start my own garden: a completely empty garden (no name, fee 0, hours 0, 7 days, keep/keep, season = this year). From "Add a plot" / "Add to waitlist" the form then opens; from Save settings only the fields the user changed are applied.
- Keep trying: the data is a trial (banner; offer messages, public list and CSV file name say TRIAL/trial). Starting your own garden later asks first, says the trial changes will be removed, and can be undone.
- Importing a backup replaces everything (after asking); a trial backup stays a trial.

## Taps
For 700 ms after any change (or closing a dialog with Close) further clicks are ignored: no second action, dialog or section switch.
