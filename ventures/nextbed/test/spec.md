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
- A declined or unanswered plot is never suggested to that person again, even after the plot changes gardener. The live offer card says so.
- If the offer window's dates differ from the dates in the message last copied there (or, with no copy, the dates it opened with plus the user's own edits), for example after midnight, Record offer first records nothing, puts the message dates back (default) and lets the user pick the new ones.
- "Gives up plot" states the unpaid amount before anything changes.
- Only for an open plot and only to its current suggestion. made: 2000-01-01..today. reply-by: made..made+365 (default made + replyDays; replyDays 1-60, default 7).
- The history line records the person's position and the passed-over list (first 100) at the moment the offer is recorded.
- accepted: person becomes the gardener of the plot, leaves the waitlist, hold cleared; fee = garden's season fee, amount paid 0, no paid date; required hours = garden's; renewed for the current season.
- declined: if garden setting onDecline = end, the person is moved (moved date = today, new number); else keeps place.
- noreply: only allowed once lapsed. Same, using setting onNoReply.
- withdrawn: nothing else changes.
- Accept / decline are allowed on a lapsed offer (coordinator's call).

## Waitlist actions
hold needs a reason (1-200); release clears it. A hold does not cancel a live offer. Remove: person leaves the list; a live offer of theirs is withdrawn. Joined date 2000-01-01..today.

## Gardeners
- Can be added directly to an open plot (for existing gardeners).
- Season is a year number. Fee in integer cents (0..10,000,000); input allows at most 2 decimals, anything finer is rejected (so nothing is ever rounded). Each gardener has a fee (due), an amount paid (integer cents, 0..10,000,000) and the date of the latest payment (see Payments).
- Hours in integer quarter-hours. One entry 0.25..24 h; required 0..1000 h. A season is a calendar year: logged = sum of entries DATED in the current season's year (a backdated December entry counts to that earlier year; the screen says so while you type). Short = max(0, required - logged).
- Not renewed yet = gardeners whose renewed season < current season.
- New season: see New season.
- Give up: person becomes former; the plot's openSince = today.

## Totals
open / on offer / gardened plots; waiting; on hold; lapsed; not renewed; gardeners owing (owed > 0) and the sum owed; gardeners overpaid (over > 0) and the sum overpaid; gardeners short on hours.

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
All money is integer cents. For a gardener with fee F and amount paid P:
- owed = max(0, F - P), over = max(0, P - F). A debt and an overpayment are never netted between people: the totals add owed and over separately.
- Card text: F=0 and P=0: "Fee $0.00: nothing owed". P=0 and F>0: "Fee $F: owed". 0<P<F: "Fee $F: paid $P on DATE, $owed still owed". P=F>0: "Fee $F: paid $P on DATE". P>F: "Fee $F: paid $P on DATE, $over overpaid".
- Changing a fee (the gardener's own) never changes P or the date. So after 35.50 paid, a fee of 50 shows paid 35.50 and 14.50 still owed; a fee of 30 shows 5.50 overpaid.
- "Mark fee paid" (only while owed > 0): amount (> 0, prefilled with what is owed) and date (not in the future). P = P + amount (P may not pass 100,000.00; more than owed is allowed and shows as overpaid). Date = the later of the old date and this one. History "paid": the amount of THIS payment, the season, P after it, the fee, and the date entered.
- Editing a gardener sets fee, P (0 = nothing paid; blank is refused) and date directly. P > 0 needs a date. P = 0 with a date is refused unless that date is already stored (older data with a 0 fee). History: "edited", then: P raised = "paid" (amount = the increase, total P, date); P lowered or only the date changed = "corrected" (amount = new P - old P, which is <= 0; never worded as a payment); P set to 0 = "unpaid" (amount = -old P, old date). Each carries the season, so for any gardener the amounts of the current season add up to P. Card: "NAME paid $10.00 on DATE (season Y total $60.00 of $60.00)".
- Lines saved by the old version hold no single amount; they read "NAME: $X recorded as paid in total ... (older record; single payment amounts were not saved)". No amount is guessed, so amounts of such a person add up only from new lines on.
- The public list, its print-out, the CSV and the offer message contain no payment information. The offer message quotes the garden's season fee.

## Upgrading older data (saved data and backups without an amount paid)
A gardener or person record with no amount paid: if it has a paid date, P = the fee stored in that record at that moment; otherwise P = 0. Nothing else changes and nothing is removed. Limit: if the old version's fee was edited after payment, the old record only holds the edited fee, so that is what P becomes (earlier "paid" history lines still show what was recorded then).

## New season
season + 1 (max 2100). For every gardener: P = 0, paid date cleared, fee = garden fee, required hours = garden's; everyone shows as not renewed; only hours dated in the new season's year count. Unpaid and overpaid amounts are NOT carried over. Payment history entries and hour entries are kept.
The confirm box states, before anything changes: number of gardeners reset; unpaid total and how many people; recorded payments total and how many; overpaid total and how many; hours counted now (old season) and already dated in the new year; how many gardeners have a fee (and required hours) different from the garden's, which get replaced; what everyone owes afterwards (count x garden fee). "Differ" compares current values, because it describes what will be overwritten. Close cancels. Undo restores everything, newest change first, until the page is reloaded or the data changes in another tab. If the data changes while the box is open, it is rebuilt with new numbers and nothing is done until confirmed again.

## Offer with a reply-by date already past
Refused unless the coordinator ticks "record it anyway". reply-by = today needs no tick.

## Samples (all or nothing)
- The whole saved data is either sample or own; there are no mixed records.
- First open shows samples, not saved. The first attempt to change anything (every card button that changes data, and Save settings) asks: "Start my own garden" or "Keep trying with samples". Asked once.
- Start my own garden: a completely empty garden (no name, fee 0, hours 0, 7 days, keep/keep, season = this year). From "Add a plot" / "Add to waitlist" the form then opens; from Save settings only the fields the user touched are applied, even if the value typed equals the sample value.
- Keep trying: the data is a trial (banner; offer messages, public list and CSV file name say TRIAL/trial). Starting your own garden later asks first, says the trial changes will be removed, and can be undone.
- Importing a backup replaces everything (after asking); a trial backup stays a trial.

## "Did the user change this field" (never by comparing values)
A settings field counts as the user's once an input or change event happens in it (typing the same value counts). Saving settings records those field names in settings.touched (kept in the saved data and backups). Fields not touched always follow the stored data on screen; touched and not yet saved fields keep what was typed (through redraws, clearing samples and other-tab changes; Undo and importing a backup reset the form, as before). Value comparison is still used where the question really is whether a value differs (payment history lines, the new-season box).

## Two tabs
Every write first compares the stored data with what this tab last read or wrote (the revision). If it differs, nothing is written: the tab loads the newer data and says so. The storage event does the same as soon as it arrives. This tab's Undo list is dropped, and the screen says so. An open dialog is rebuilt on the new data with the fields the user typed restored. If the record it is about was renamed, removed or changed status (for a payment: paid amount or date changed; for an offer: the suggested person changed), the dialog is left as it was with its Save button off, so typed text can be copied.

## Taps
For 700 ms after any change (or closing a dialog with Close) further clicks are ignored: no second action, dialog or section switch.
