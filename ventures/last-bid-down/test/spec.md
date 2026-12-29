# Last Bid Down rules (written before the app; test/reference.py is written from this file only)

Adds up winning bids from paper silent-auction sheets. Takes no payment. No tax or receipt advice.

## Units and limits
- Money is whole cents. No division anywhere, so there is no rounding.
- Item: number (1-8 letters, digits or -, stored upper case, all-digit numbers lose leading zeros, unique),
  name 1-60, starting bid $0..$1,000,000, minimum raise $0..$1,000,000. At most 150 items.
- Bidder: number 1..9999 (unique), name optional up to 40. At most 500. No phone, no address.
- A sheet: up to 5 lines, each bidder number 1..9999 and amount $0.01..$1,000,000, typed in paper order
  (top to bottom). An item is either "not typed" or "typed" (a typed sheet may have no lines).
- Payment: bidder number, this payment's amount (not a running total; negative = money given back, never 0),
  method cash / check / other, date (2000..2100, not after the device's local today).

## Which lines count
Read typed lines top to bottom. "Current" = the amount of the last line that counted (none at first).
Each line is checked in this order; the first failing check is its reason and the line is skipped:
1. unknown: the number is not on the bidder list.
2. low: amount < starting bid.
3. tie: there is a current bid and amount == current (the first one written wins).
4. lower: there is a current bid and amount < current.
5. raise: there is a current bid and amount - current < minimum raise.
Otherwise it counts and becomes current. A skipped line never becomes current.
The first counting line needs no raise. Lines above the ones typed are not checked.
The winner is the last counting line (it is the highest).

## Item state
- "untyped": not typed. "nobids": typed, no lines. "none": lines, none counts. "won": has a winner.
- "Check first": typed and at least one line skipped. A volunteer can mark it checked; the mark is dropped when
  starting bid, minimum raise, the lines, or whether any line's number is on the list changes.
  Marking does not change the winner.
- "No winner" list: nobids and none. Untyped items are listed separately; results are "not final" while any exist.

## Money per bidder
- owed = sum of winning amounts of items won. paid = sum of that bidder's payments. balance = owed - paid.
- status: "nothing" (owed 0 and paid 0, no payments or payments summing to 0), "unpaid" (balance > 0, paid <= 0),
  "part" (balance > 0, paid > 0), "paid" (balance == 0, not "nothing"), "over" (balance < 0).
- Still to pay list: balance > 0. Give back list: balance < 0.
- Totals: won = sum owed; received = sum of all payments (also split by method); still = sum of positive
  balances; back = sum of negative balances as a positive number. won - received == still - back.
