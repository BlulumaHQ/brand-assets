# Float Forty rules (written before the app; test/reference.py is written from this file only)

A cash box helper. It processes no card or any other payment and does no tax.

## Money
- Whole cents everywhere. Typed amounts: digits, optional thousands commas, at most 2 decimals, optional "$".
- Item price 1..99,999 cents. Opening cash 0..9,999,999. Money in/out 1..9,999,999. Received and counted total 0..9,999,999.
- Denomination counts: whole numbers 0..9,999 each; blank = 0; all blank = not counted (error).
- Currency US: 100, 50, 20, 10, 5, 1 dollar; 25, 10, 5, 1 cent. Canada: 100, 50, 20, 10, 5, 2, 1 dollar; 25, 10, 5 cent.
  (US $2 bill, $1 and 50-cent coins are not listed; type a total if the box holds them.)

## Cash rounding
- Switch "Round cash totals to the nearest 5 cents": default off for US, on for Canada; choosing a country resets it
  to that default; it can be changed. Applies to the cash total of a whole sale only, never to item prices and never
  to "other payment". due = 5 * floor((total+2)/5) when on (1,2 down; 3,4 up; 6,7 down; 8,9 up), else total.
- Canada: typed cash received must be a multiple of 5 cents.
- Change = received - due, only when received >= due, otherwise the sale is refused. Suggested pieces: largest first.
  A remainder smaller than the smallest coin is reported, not hidden (possible in Canada with rounding off).
- Each sale stores what was true when it was completed; later switches or price edits change nothing in it.

## Menu and order
- Up to 24 items; name 1-30, unique ignoring case; an order holds 1..99 of an item. Each tap adds one.
- Completing needs an open shift and a non-empty order. Only one order comes out of one order, however often the
  button is pressed. "Other payment" records the exact total, adds no cash.

## Shifts
- One open shift at a time. Shift: who (0-30), start time, opening cash, money in/out entries (amount, reason 1-60),
  sales, and at close a counted total. A shift started on an earlier calendar day blocks new sales until the user
  either closes it or confirms "keep using it today" (the confirmation lasts for that day only).
- expected = opening + sum of due of not-voided cash sales + money in - money out. It may be negative.
- Status after counting: counted = expected "Matches"; counted < expected "Short $d"; else "Over $d".
- A closed shift can be recounted; the first count stays on record.
- Voiding keeps the sale, marked void, out of every total; it is final. Voiding in a closed shift changes that
  shift's expected figure and its status.
- At most 300 shifts, 5,000 sales, 100 money entries per shift. Years 2000..2100.

## Reports
- A day = the device's local calendar date. Day totals use each sale's own date (a shift over midnight is split).
  A report date D lists, oldest first, every shift that started on D or has a sale dated D. A shift block always
  shows the whole shift.
- Sold: not-voided sales grouped by item name ignoring case (first spelling seen, oldest sale first), with units and
  price x units (before cash rounding), ordered by units descending, then lower-case name.
- Cash amount = sum of due; other amount = sum of total; cash rounding = sum of (due - total) over cash sales.

## Copy text (lines joined by newline; money like $1,234.50, negative -$1.00)
    Float Forty: Tue Dec 29, 2026
    Day total: 3 sales, cash $9.00, other payment $2.00, voided 1        ("1 sale" when one)
    Cash rounding: +$0.02                                                (only when not zero, + or -)
    Sold:
    - Hot dog x 3 ($9.00)                                                (or "- nothing")
    (then for each shift: an empty line, and)
    Shift: NAME, Dec 29 9:05 AM to Dec 29 11:00 AM                       (NAME "no name" if blank; open: "to now (open)")
    Opening cash $100.00
    Cash sales $9.00 (2)
    Other payment $2.00 (1)
    Money added $0.00
    Money taken out $0.00
    Should be in the box $109.00
    Counted $108.50            (closed only)
    Short $0.50                (closed: status; open: the single line "Not counted yet")
    First count was $108.00    (only if recounted)
    Sold:
    - ...
    Money in: $5.00, reason    (or "Money out: ..."; one line each, in order)
    Voided: $3.00 cash, Dec 29 9:10 AM                                   (amount = due; one line each)
- "Sample data (made up)" is an extra second line when the report includes the sample shift.

## Sample data
Menu of 10 made-up items and one closed, read-only sample shift dated today. Editing or selling a sample item makes
that item the user's (judged by the action). The sample shift is removed by "Clear sample data" or when the user
starts a first real shift, and its count is never offered as an opening amount.
