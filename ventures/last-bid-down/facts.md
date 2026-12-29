# Last Bid Down - facts for the design team (read 2026-12-29)

## Customer
Volunteers running the checkout table at a school or community silent auction with 20-120 items on paper bid sheets.

## The one problem
After bidding closes: type the last few lines of each sheet, see who won and what each bidder number owes, and catch bids below the starting bid, below the minimum raise, or with a number that does not exist.

## What the product does (only things tested in our app)
- Items (number, name, starting bid, minimum raise), added one by one or pasted as many lines; bad lines are listed line by line and nothing is added.
- Bidder numbers, single or a range (1-60), name optional. No phone or address fields.
- Per item, the last 1-5 lines in paper order; Enter moves through the boxes and on to the next item.
- Lines are read top to bottom. Skipped with the reason: number not on the list, below starting bid, same amount as the line above (first written wins), lower, raise too small. Highest counting line wins.
- "Check first" list for every item with a skipped line; a volunteer can mark it checked (the mark drops if the lines change).
- Winners, "no winner" items, items not typed in yet, totals; results say "Not final" while sheets are missing or unchecked.
- One slip per winning bidder number, printed one per page or several per page.
- Payments: amount of this payment, cash / check / other, date. If a sheet is corrected after payment, the slip shows what is still owed or what to give back.
- "Still to pay" list. Backup export/import, undo of the last destructive change. No account; data stays in this browser.
- Built-in sample (made up).

## Name and name check
Last Bid Down (first candidate). 初步查名，不是商標律師檢索. 2026-12-29, web search only:
"Last Bid Down" auction app OR software OR company; "Last Bid" silent auction app paper bid sheet ... "Last Bid Down" app company; "Bid Down" OR "Last Bid" app auction checkout company name.
- No product or company named Last Bid Down appeared. Nearest in results were generic auction apps (for example Bid Beacon, Handbid, Shopify auction apps such as Hammerdown). None uses the name.
- 未查: App Store / Google Play searched inside the stores, domains, trademark registers, social handles; each word alone with the category was only partly covered.
- Note: "bid down" can read as a reverse (price-falling) auction. Pair the name with "silent auction checkout" wherever it appears.

## Competitors
| Name | URL | Price as shown | Complaint / limit | Read |
|---|---|---|---|---|
| Silent Auction Pro | https://www.capterra.com/p/92365/Silent-Auction-Pro/ | Bidsheet Plus $449/yr, Bidsheet Pro $649, Mobile Plus $749, Mobile Pro $899 (same page also says it starts at $449) | Reviewer (IT Director, June 2018): "there is no bulk upload for items." Reviewer (Executive Director, Jan 2025): "Sometimes there are reports I think i should be able to run but can't." | stored copy of the page dated 2026-12-16 |
| 32auctions | https://www.32auctions.com/silent-auction-software | free up to 20 items with third-party ads; upgrade prices not shown on that page; online payments add 2.9% + $0.40 plus the processor fee | Printing sheets and entering final sales from paper is an upgrade ("Transition to Offline Event"). No user complaint checked. | 2026-12-29 |
| Auctria | https://auctria.com/silent-auction-software/ | not shown on that page (pricing page not read: 未查) | Page mentions printed bid sheets; does not say how paper winners are entered. No user complaint checked. | 2026-12-29 |

Competitor features were read from pages, not tried. The complaints are two individual reviews, not a pattern.

## Copy / Avoid / Different
- Copy: one record of what sold, to whom and for how much; printed per-bidder invoices; paste items in bulk.
- Avoid: annual fee for a once-a-year event; taking payments or card details; requiring bidder contact details.
- Different: only the after-close paper-sheet step; checks each typed line and says why it was skipped; free of setup beyond items and numbers. Do not claim others lack line checking: not verified.

## Facts usable in 7 posts and the site
1. Silent Auction Pro lists bid-sheet plans from $449 per year (source: Capterra page above). Do not name it in posts.
2. 32auctions' free auction covers up to 20 items (source above). Do not name it in posts.
3. Tested: a $27 line after a $25 line with a $5 minimum raise is skipped and the reason is shown.
4. Tested: two equal amounts, the first one written wins.
5. Tested: a bidder number that is not on the list cannot win; it is shown under "Check first".
6. Tested: correct a sheet after someone paid and their slip shows the difference.
7. Tested: paste a list of items; every bad line is named.
8. Tested: print slips one per page; a 40-character name and a 60-character item name are not cut off (Chromium).
9. Tested: works without an account; data stays on this device.
No statistic about checkout time, errors or money raised was found or checked: do not state any.

## Things we must not claim
- Takes payments, sends receipts or emails, online or mobile bidding, sync between devices, cloud backup.
- Tax, charity receipt, fair-market-value or legal advice.
- "Catches every mistake": only typed lines are checked; a wrong digit that still obeys the rules is not detected.
- "Saves X minutes", "no errors", any customer numbers, reviews or testimonials.
- Prints correctly on any printer or browser (tested in Chromium PDF only, Letter).

## Limits
- Up to 150 items, 500 bidder numbers (1-9999), 5 typed lines per item, $1,000,000 per bid, one auction per browser.
- Lines above the typed ones are not looked at; the first typed line is checked only against the starting bid.
- Typing that has not been saved with "Save sheet" is not counted and is lost if the page is closed (the browser warns).
- Not tested on a real phone, real printer, Safari or Firefox.
