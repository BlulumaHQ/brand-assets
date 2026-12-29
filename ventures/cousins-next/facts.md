# Cousins Next - facts for the design team (read 2026-12-29)

## Customer
Photographers working alone (no assistant) at a wedding or family reunion, with 20-40 minutes for 5-12 family group
photos. US and Canada, English.

## The one problem
What order to shoot the groups so the fewest people walk in and out and elders and toddlers are finished early, and
what time it ends.

## What the product does (only things tested in our app)
- Takes: people (name or label, "finish early" tick), groups (name, who is in it, minutes, optional must be first /
  must be last), start time, finish-by time, seconds per person who walks in or out (the user's guess).
- Two order rules: finish-early people first, or fewest people walking. Exact for up to 12 groups and 40 people.
- Shows for each shot: who walks in, who walks out, who stays, clock times; total walking against the typed order;
  end time and time over or under; when each finish-early person is done; the other rule's walking total.
- Mark groups as shot; the rest are re-ordered from who is standing there. After the first mark, clock times come only
  from the device clock ("Use the clock") or a typed time; a set time more than 5 minutes old shows a notice.
- Large-print call list with Copy and Print. Undo, JSON backup and restore. No account; data stays in this browser.
- Built-in sample (made up: 11 people, 8 groups, 4:00 pm, 15 s per walk): 30 walks in and out against 48 as typed,
  ends about 4:21 pm, grandparents done 4:08 pm, the 2-year-old 4:11 pm. These are sample numbers, not a result
  anyone got.
- Screen says: "Names stay on this device, in this browser. The times are estimates from your own numbers. It does
  not find or book photographers."

## Name and name check
Cousins Next (first candidate). Searched 2026-12-29 by web search: "Cousins Next" app photography group shot list;
"Cousins Next" company OR app Google Play OR App Store OR Facebook; "Cousins Next" wedding photographer;
"Cousins Next" facebook page OR instagram; "Cousins" wedding group photo list app; "Next" group photo order app.
- No product or company named Cousins Next appeared in those results.
- Seen with one of the words: Cousins Subs (restaurant app), Cousins Photography and other photographers with the
  surname Cousins (a service, not a shot-order tool), Next Generation (unrelated app).
- App Store, Google Play and Facebook: seen only through web search results, not searched inside them (未查).
  Domains and trademark registers: 未查.
- Verdict: pass. 初步查名，不是商標律師檢索。

## Competitors (pages read through a page-fetch tool, not tried by hand)
| Name | URL | Price as shown | What its page shows / limit |
|---|---|---|---|
| Family Photo List Maker (closest) | https://flaviocopes.com/apps/family-photo-list-maker/ | $19 one-time plus tax, no free trial | Mac and Windows app that orders groups for the fewest callbacks, "Do first" people, optional clock times. Same minutes for every photo; no mobile app |
| Wedding Arrivals shot list | https://weddingarrivals.com/tools/wedding-family-shot-list | free, no signup | Timed running order; "Suggest order" puts early release first, then largest group down. Advises under about 15 groupings |
| Mobile Disco Network list builder | https://mobiledisconetwork.com/photo-group-shot-list-builder/ | free | Builds the list and approximate minutes; you order it with arrows |
| Your Wedding Copilot photo group list | https://www.yourweddingcopilot.com/en/features/photo-group-list | free account; separate pricing page | Named groups from a guest list, printable; page shows no reordering |
| ShootFlow Pro (iPhone, iPad) | https://apps.apple.com/app/id6819366465 | free; Pro $2.99/month or $24.99/year | Shot lists and timelines; page says nothing about ordering family groups |

Complaints: the pages we read for these five showed no user complaints. Do not write that users complain about them.

## Copy / Avoid / Different
- Copy: free and no signup like the web tools; call-in and release names per shot; clock times; "do first" people.
- Avoid: claiming we are the first or only tool that orders groups (Family Photo List Maker does); fixed minutes for
  every group; promising a finish time.
- Different: in a phone browser; minutes per group; counts single walk-ins and walk-outs; exact for up to 12 groups;
  re-orders what is left from who is standing there; large-print call list. We did not try the competitors, so say
  what ours does, not what theirs cannot.

## Facts usable in posts and the site
1. Family Photo List Maker's page sells ordering so guests "arrive once and leave once": the problem is a known one.
   https://flaviocopes.com/apps/family-photo-list-maker/
2. A wedding photography blog advises: "Get grandparents, small children, and anyone in a large dress in and out
   first." https://narrative.so/blog/wedding-group-photos-tips
3. Same page: "Start with the largest group. Then remove people one or two at a time as you work toward smaller
   combinations." https://narrative.so/blog/wedding-group-photos-tips
4. A photography site advises: "make sure that the watch doesn't go over 30 minutes for any formal session."
   https://photographylife.com/tips-on-photographing-wedding-formals-and-group-portraits
5. A wedding blog quotes the advice: "Then getting smaller as you go so that people can head out"
   https://offbeatwed.com/formal-family-photos
6. Tested: in our made-up sample the suggested order has 30 walks in and out; the typed order has 48.
7. Tested: it shows the clock time each finish-early person is done.
8. Tested: after you mark a shot, the rest are ordered from the people standing there now.
9. Tested: names are stored only in this browser; the app loads nothing from outside.
The quotes came through a page-fetch tool that returns a model's reading of the page. Open each page and check the
wording before publishing a quote.

## Things we must not claim
- "First", "only", "guaranteed", "saves X minutes", "best order for your photos" (it minimises walking, not light,
  posing or family politics).
- Any user numbers, reviews or testimonials.
- That it finds or books photographers, syncs devices, or works offline as an installed app.

## Limits
- Up to 12 groups and 40 people. One list at a time.
- Walking time is added person by person; people who walk together are quicker. Setup and posing time is only what
  is put in the shot minutes. The last walk out is counted but not timed.
- "Standing there" means the last group marked shot; a break where everyone leaves has no button.
- "Finish-early first" can cost extra walking. A finish-early person in a must-be-last group cannot finish early.
- Same-day times only. Clock times are rounded up to the minute.
- After a typed time, each new shot mark needs the time again. The stale notice compares time of day only.
- Tested in Chromium only; no real phone, printer or screen reader.
