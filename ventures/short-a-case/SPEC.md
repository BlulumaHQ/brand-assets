# Short a Case: calculation rules (the Python oracle is written from this file)

## State
- suppliers[]: {id, name, min (integer cents >= 0), note, since (ms), demo, slots[]}
- slot: {dow 0..6 (0 = Sunday, the ORDER day), time "HH:MM", next (bool: cutoff is after midnight), lead 0..6}. One slot per dow per supplier. next=true requires lead >= 1.
- items[]: {id, sid, name, unit case|bag|box|each, pack > 0, cu (count unit), par >= 0, busy (number or null), price (integer cents per order unit), loc, demo}
- counts[itemId] = {q, at}; missing = not counted (not the same as q = 0)
- hand[itemId] = {n (integer 0..9999), at}
- sent[]: frozen order records; dismissed[] = "supplierId|orderDate"; busy (bool)

## Cutoff instants (local time)
- For order date D whose weekday has a slot: cutoff = local wall time `time` on D, or on D+1 when next=true. Delivery date = D + lead days (counted from the order date, not the cutoff).
- A wall time that does not exist (spring forward) moves forward by the gap. A wall time that happens twice (fall back) means the first one.
- upcoming = smallest cutoff strictly greater than now. At the exact cutoff instant it is closed.
- previous = largest cutoff <= now. Search D from today-9 to today+9.
- Cycle key = supplierId|D.

## Quantities
- par in use = busy par when Busy week is on and busy par is not null, else par.
- Scale par, count, pack by 10000 and round to integers P, Q, K. suggested = P > Q ? floor((P - Q + K - 1) / K) : 0. Not counted: suggested = null.
- cases = hand n if present, else suggested, else unknown (not in the order, listed as not counted). An item with a hand quantity is not listed as not counted.
- "changed by hand" = hand present.

## Hand quantity across a cutoff
A hand value set before the previous cutoff (at < previous, and previous >= supplier.since) is expired: it is ignored (cases = suggestion, not "changed by hand", counts as not counted if there is no count), the line carries was = n, and stays listed with "You had set n for the last order" / "Use n again". An expired n > 0 also counts as something needed for the missed notice. An open preview keeps the old lines, so "I sent it before the cutoff" records n under the old cycle.

## Money (integer cents, no rounding)
- line = cases * price. total = sum of lines with cases > 0. boxes = sum of cases.
- short = boxes > 0 ? max(0, min - total) : 0 (nothing to order means no shortfall).
- One-more suggestions, only when short > 0: supplier items with price >= short that are NOT in the uncounted list, sorted by price, then lowercased name (code unit order), then id; first 3. None: show "add $short more", suggest nothing.
- uncounted = items of the supplier with no count and no hand. old = items of the supplier whose count is older than 24 h (now - at > 86400000 ms).

## Supplier states
- sentNow = latest sent record with this supplier and cycle = upcoming D.
- "sent" state = sentNow exists and no item of the supplier has a count or hand value. If any has one, it is a second order for the same cutoff (minimum applied to it alone).
- missed = previous exists, previous cutoff >= supplier.since, supplier has items, no sent record with cycle = previous D, "sid|D" not dismissed, and (boxes > 0 or uncounted > 0). It disappears on its own when the next cutoff passes (previous moves on).
- Wording: always "missed the <weekday date> cutoff at <time>" using the real cutoff.
- On the way: sent lines of this supplier with no received value and delivery >= today - 7 days, grouped by delivery date (ascending), records taken by (at, id), summed by name+unit; late = delivery < today. Shown, never subtracted.

## Order of cards
Suppliers not in "sent" state first, by upcoming cutoff, then lowercased name, then id; "sent" ones after, same order. Suppliers with no order days go last.

## Time left
m = ceil((cutoff - now) / 60000). m >= 1440: "Xd Yh" (floor hours). m >= 60: "Xh Ym". Else "Ym".

## Sending
Mark as sent freezes lines (name, unit, cases, price, hand), total, min, delivery, text; then removes counts and hand values of ALL that supplier's items. Undo removes the record and puts those values back only for items that have no newer count/hand. Keep the newest 60 records.

## Cutoff passing while open
- Tonight updates within 5 s, and at once on a key press in a quantity box. With the cursor in a quantity box that box is not replaced; its card is updated around it, and cards are re-sorted after the box is left.
- Saved: a whole number 0..9999, or an empty box (= use the suggestion). It is stored on each keystroke and belongs to the order open at that moment.
- Unsaved half text: non-empty text that is not a valid quantity ("2.5", "9a", "10000"). It is never stored; the order uses the suggestion and the row says which number.
- When this supplier's cutoff passes with the cursor in the box: a saved box (untouched, part typed or just cleared) shows the new suggestion, selected, so the next key replaces it. The old number is offered as "You had set n". Native undo cannot bring it back.
- Half text stays in the box, labelled with the closed order's time. Nothing typed onto it is stored until the box is emptied, replaced whole, or left.
- Copy text on a preview whose cutoff has passed, or whose numbers changed, shows the new text instead of copying.
- A redraw (another tab) keeps typed text only if it is unsaved, or says the same number as what is stored.
- The untouched example is not re-dated during a visit once the user has put the cursor in a box or opened a preview; a reload re-dates it.
- An open preview is recalculated for the next cutoff. Filing under the passed cutoff only happens through the explicit "I sent it before the cutoff" button.

## Money input
Minimum and price refuse non-zero digits past 2 decimals.

## Example values
Each seeded supplier/item carries ex[] (fields still made up); seeded counts carry ex:true. Editing a field to a new value removes its mark. Clearing the example deletes all ex counts, strips " (example)" from kept supplier names, and marks what is left.

## Receiving
received[lineIndex] = integer 0..9999 or missing. Blank removes it; an invalid entry keeps the value saved before the edit. short = ordered - received when received < ordered; over = received - ordered when greater.
