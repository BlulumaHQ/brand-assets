# Skip the Fountain - facts for the design team (read 2026-12-29)

## Customer
Local guides who run their own walking tours (4-25 people) with a fixed finish time. US, Canada, UK; English.

## The one problem
At stop 3 and 12 minutes late: which later stops to shorten or skip to finish on time, without losing the stops
that must stay.

## What the product does (only things tested in our app)
- Takes: start and fixed finish time; group pace (percent slower or faster than the user's walking times); up to 15
  stops with planned minutes, shortest minutes, walk from the stop before, optional walk if that stop is skipped,
  and must keep / can skip.
- Live: pick the stop being left, then tap "Leaving now" or type a time; choosing a stop empties the old time.
  A time more than 1 hour before the start or more than 6 hours after the finish gets a message, not a plan.
- Walks you typed are kept when stops are moved, deleted or the sample is cleared, and marked to be checked.
- Shows the finish if nothing changes and how late, then the plan: skips as few stops as possible, then trims as
  few minutes as possible, then keeps the most talk time, then prefers skipping the later stop. Each remaining stop
  gets walk, arrive, leave and talk minutes. If even the shortest version is late, it says by how much.
- The last stop is never skipped. Walks are added when stops are skipped (a typed direct walk is used for a single
  skip), adjusted for pace and rounded up to whole minutes. Trim is taken minute by minute from the stop with most to give.
- Tours that cross midnight work, up to 12 hours; longer is refused.
- Undo, JSON backup and restore, no account, data stays in this browser. One saved tour.
- Sample (made up): 10:00-12:30, leaving Fish Market at 11:12: change nothing = 12:42 (12 min late); plan = skip
  Drummer's Fountain, trim 2 min of talk, finish 12:30.
- On screen: "Walking times are your own. There is no map or GPS. Allow for crossings and anyone who needs more
  time. It does not find or book guides."

## Name and name check
Skip the Fountain (first candidate, same as the folder). Searched 2026-12-29 by web search: "Skip the Fountain"
app OR tour OR company; "Skip the Fountain" walking tour guide; "Skip the Fountain" app name company; "Fountain"
walking tour guide app/software company; "Skip" tour guide app; "Skip the Fountain" facebook OR "google play".
- No product or company with this name appeared in those results.
- Seen with one of the words, other categories: Fountain (hiring software; podcast app), Skip apps, SkipTheDishes.
  Rome "fountains" walking tours and "skip the line" tours are descriptions, not this name.
- App Store, Google Play and Facebook: only as far as web search shows them (not searched inside: 未查). Domains and
  trademark registers: 未查.
- Verdict: pass. 初步查名，不是商標律師檢索。

## Competitors (pages read through a page-fetch tool, not tried by hand; some were stored copies)
| Name | URL | Price as shown | What its page shows / limit | Complaints found |
|---|---|---|---|---|
| ChronoCat | https://apps.apple.com/mn/app/chronocat/id6474082249 | Free | Day planner; "See how your remaining task's start and end times are affected automatically"; nothing on skipping by must-keep or walks | None on the page |
| TimePacer | https://apps.apple.com/app/id6757973135 | $0.99 | Talk/meeting timer; shows ahead/behind and leaves the cutting to the user | None on the page (too few ratings) |
| Agenda Timer | https://apps.apple.com/us/app/agenda-timer/id1437588478 | Free; "Full Access" $2.99; free use appears limited to 3 items | Timers per item; add time, skip by hand | A 2023 review says alerts often do not sound; a 2019 review says the end sound is too short |
| TimePipe Go | https://apps.apple.com/bg/app/timepipe-go/id1438815240 | Free | Trip planning, arrival reminders, directions; no re-planning seen | None on the page |
| Guide Pace | https://apps.apple.com/us/app/guide-pace/id797885946 | $4.99 | Travel-time estimates for mountain guides; a different job | None on the page |

No tool aimed at re-planning a late walking tour appeared in our searches; that is not proof none exists. No user
complaint about lateness handling was found for any of them.

## Copy / Avoid / Different
- Copy: show ahead/behind at a glance; works without an account.
- Avoid: relying on sounds or alerts; needing GPS or a map; leaving the cut decision to a tired guide.
- Different: names which stop to skip and which talks to shorten, protects must-keep stops, counts walks.

## Facts usable in posts and the site
1. GuruWalk's guide advice: "you have to respect the tour schedule and not delay the tour"
   https://support.guruwalk.com/portal/en/kb/articles/common-mistakes-of-tour-guides-how-to-avoid-them
2. Same page, on waiting for latecomers: "You can wait 5 minutes extra, asking travelers who are already there if
   they don't mind waiting a few minutes." (same URL)
3. TimePacer's page says it does not move lost time onto later items; the speaker decides what to cut.
   https://apps.apple.com/app/id6757973135
4. Tested in our app: in the sample, 12 minutes late becomes on time by skipping one stop and trimming 2 minutes.
5. Tested in our app: must-keep stops and the last stop are never skipped.
6. Tested in our app: talks never go below the shortest time you set, and are never made longer.
7. Tested in our app: if the shortest version is still late, it says by how many minutes.
8. Tested in our app: every remaining stop shows arrive and leave clock times.
9. Tested in our app: the walking time counts your group's pace.
10. Tested in our app: a tour that runs past midnight is timed correctly.
Quotes came through a page-fetch tool; open the page and check the wording before publishing one.

## Things we must not claim
- Guaranteed on-time finish; safety of any pace or route; "best" route or plan beyond the stated rules.
- GPS, maps, live traffic, bookings, finding guides, notifications, timers that alert, sync, offline install.
- User numbers, reviews, testimonials, time saved, tips or ratings improved.
- That competitors cannot do something (we only saw their pages).
- That guides commonly have this problem at any stated rate (no data found).

## Limits
- Walking times are the user's guesses; no allowance is added for crossings or slower walkers beyond the pace setting.
- Only "leaving a stop" is tracked, not being partway through a talk or a walk. Stops cannot be reordered by the plan.
- A typed direct walk covers one skipped stop only; two or more in a row add all the walks.
- After moving or deleting stops (or clearing the sample), sample walks that no longer fit are emptied; typed walks
  stay with a check note, and the plan uses them until corrected.
- Clock times only, no dates: a daylight-saving change during an overnight tour is not handled.
- One tour saved; no sync. Tested in Chromium only; no real phone, no screen reader, no user testing with guides.
