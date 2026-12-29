# Nextbed: facts for the design team
All web pages read 2026-12-29 through a page-fetch tool (some returned a stored copy, dated below). Quotes are as that tool returned them; re-open the page before printing one.

## Customer
The volunteer coordinator of a North American community garden with 20-80 plots who now uses a spreadsheet and email. (Our assumption from the brief; no customer interviews were done.)

## The one problem
A plot is empty: who is next on the waitlist, have they been asked, and when does the offer run out?

## What the product does (tested in our app)
- "Who's next": for each empty plot, the first person on the list who takes that size, is not on hold, has no open offer, and has not declined or ignored an offer of that same plot. It says their position and who was passed over and why.
- Several empty plots: filled in order (empty longest first, then order added); one person is suggested for only one plot at a time.
- Offer: offered-on date, reply-by date (7 days by default, editable), a message to copy with preview. If the dates change while the window is open (past midnight), it asks which dates to record. The app sends nothing to people on the list (only the feedback form submits, to us, once the site wires it up).
- From the day after the reply-by date the offer shows as lapsed; the coordinator confirms "no answer".
- Accepted makes them the gardener. Declined / no answer: keep place or go to the end (two separate settings).
- Hold with a reason (keeps their place). History per plot and per person, including why someone was passed over at the time of an offer.
- Gardeners: season fee, the amount actually paid and the date of the latest payment; shows owed, partly paid, paid or overpaid, with totals. Changing a fee never changes what was recorded as paid. History shows each payment with its own amount and date plus the season total; lowering a recorded amount is shown as a correction. Lines saved by an older version show only a total. Work hours required vs logged in quarter hours, "not renewed yet" list, give up a plot.
- Start a new season: a confirm box first says how many gardeners are reset, the unpaid and paid totals, overpayments, hours, and how many have a different fee or required hours that will be replaced. It can be closed without changes, and undone.
- Sample data is all or nothing: the first change asks "Start my own garden" (empty; only settings fields you typed in yourself are kept) or "Keep trying with samples" (labelled a trial).
- A reply-by date already past needs an extra tick to record.
- Public waitlist with position numbers and initials only, printable (repeating table header). CSV export of the waitlist. JSON backup and restore. Undo.
- Data is saved only in this browser on this device. No account, no server.
- With two tabs open, a tab holding older data does not save over the newer data; it reloads and says so.

## Name and name check (2026-12-29)
Name: Nextbed (first candidate). Slug: nextbed.
Searched (web search only): "Nextbed" app OR software OR company community garden; Nextbed app; "NextBed" software company; Nextbed Google Play OR App Store OR Facebook; "Nextbed" name app OR brand OR Inc OR Ltd; "Nextbed" Facebook page; "next bed" garden waitlist software app; community garden + bed + waitlist app; "next" community garden plot waitlist app "NextPlot".
Nearest found: NextBed, a modular bed system from a German company (https://nextbed.de/nextbed/); Next Bed Canada, a wall-bed kit seller (https://nextbed.ca/); a NextBed page on a German design agency site (https://www.concrete-designs.de/nextbed/, page not opened). All furniture or unrelated; no garden or waitlist software with this name appeared.
Not checked: App Store and Google Play store search directly (blocked from this machine), Facebook's own search, domain availability, trademark registers.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| Communal | https://getcommunal.com/categories/community-garden-management-software | "Communal starts at $75/month for up to 250 members"; waitlist needs an add-on "(+$50/month)" | Its own page: "Communal has no plot map or automatic plot assignment." User review (https://www.capterra.com/p/214733/Communal/reviews/, not garden-specific): "lots of glitches, some functions appear to work, but the do not actually" | 2026-12-29 (reviews: copy of 2026-11-25) |
| PlotBase | https://www.plotbase.app/community-garden-management-software and https://www.capterra.com/p/10053302/PlotBase/ | Capterra lists Pro $9 ($90/year), Max $13 (130/year); own site showed no price | No user reviews with text on Capterra; complaints: not found | 2026-12-29 (Capterra: copy of 2026-12-09) |
| PlotHive | https://plothive.com.au/ | "Free for every garden." (A$0) | Complaints: not looked up beyond its own page. Aimed at Australia (.com.au) | 2026-12-29 |
| Plotkeeper | https://github.com/iddv/plotkeeper | Free, MIT licence, self-hosted | Needs someone to run it (Python) | 2026-12-29 (copy of 2026-11-23) |
| Spreadsheet and email | - | Free | The status quo | - |

## Copy / Avoid / Different
Copy: join-order waitlist, offers with an expiry date, and a declined-offer setting (Plotkeeper has these).
Avoid: a whole membership platform with add-on pricing, payments and sign-ups the coordinator did not ask for.
Different: says in words who is next for each empty plot and who was passed over and why, keeps that explanation in history, and needs no account or install. We have not verified that no competitor does this.

## Facts usable in posts and site
- A garden club writes: "Garden plots are assigned on a first-come, first-served basis in waiting list order." https://greenbeltgardenclub.com/accepting-plots-and-wait-list-procedures/
- A vendor guide says: "Many coordinators start with a Google Sheet or Excel file." https://plotandgrow.com/guides/how-to-manage-a-community-garden
- The same guide suggests: "Give them a firm deadline to respond (3-5 days)" and also "New member has 7 days to accept assignment" (so deadlines vary; ours is editable). Same URL.
- Seattle P-Patch leadership handbook: "The waitlist varies; sites in the denser urban areas have waits of several years." https://seattle.gov/documents/Departments/Neighborhoods/PPatch/Leadership-handbook.pdf
- "Lapsed the day after the reply-by date", "passed over and why", "initials only public list", "sends nothing", "data stays on this device": tested in our app.

## Things we must not claim
- Any user, garden, customer, review, time saved, or number of plots filled.
- That it sends emails or texts to gardeners or the waitlist, reminds anyone, takes payments, syncs between devices or people, or backs up by itself.
- That it is the only or first tool that does this, or that it makes a waitlist legally fair or compliant.
- That the city of Seattle or any quoted organisation uses or endorses it.
- That a price exists (none has been decided).

## Style (as given; for the site and posts, the app stays neutral)
種子包裝袋（正面植物石版畫、背面種植說明表、袋口摺線）；大黃粉 #F08FA6、深葉綠 #173B2F、紙白；Petrona＋Mona Sans；不用牛皮紙、手寫字、葉子圖示。

## Limits
- One device, one browser; two coordinators cannot share live data.
- Starting a new season does not carry unpaid or overpaid amounts forward. Money is recorded by hand; the app takes no payments.
- Undo is lost on reload and when another tab changes the data.
- Data from before amounts were recorded: a fee marked paid is read as the fee stored with that record.
- One plot per gardener record; a second plot or a returning former gardener needs a new entry.
- Someone who declined or did not answer for a plot is never offered that same plot again (only Undo reverses it).
- You cannot offer out of order; to skip someone, put them on hold with a reason.
- A season is a calendar year: hours count toward the year of the date worked. Seasons that cross New Year are not supported.
- Caps: 500 plots, 2,000 people, 5,000 offers, latest 3,000 history entries; a history line keeps the first 100 passed-over names.
- Trial changes made on top of samples cannot be moved into your own garden; starting your own clears them (after asking).
- English only, dollars only.
