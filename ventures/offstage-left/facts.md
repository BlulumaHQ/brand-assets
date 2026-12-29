# Offstage Left: facts for the site and posts

All web pages were read on 2026-12-29 through the web-fetch tool, which summarises pages and in places returned stored copies from earlier dates (Scenvori, CueCall and Propared pricing gave no stored date). Re-open a page and match any quote by eye before publishing it.

## Customer
The props head at a community or high-school theatre (often a volunteer or a student), with about 30 to 120 props in one show.

## The one problem
Before each scene, is every prop on the side of the stage where the actor needs it, and if it left the last scene on the other side, who carries it across?

## What the product does (only things tested in our app)
- One show: title, opening date, number of performances, ordered scene list with an intermission flag between scenes. Up to 10 shows.
- Props: name, quantity, note, status (to find, borrowed, bought, made, ready), borrowed from and return-by date, used up per performance, spares on hand.
- Each prop gets an entry per scene: where it must start (stage left table, stage right table, preset on stage, carried by a named actor) and where it ends (left, right, left on stage, with an actor, used up, not decided).
- It works out each move between scenes, shows which scene changes are available and whether intermission is among them, and lets you put a name on the move.
- It flags: quick cross (other table, very next scene, no intermission), one item entered twice in a scene, a prop on stage with nobody down to strike it, no wing chosen for a prop that waits or goes off stage, no end place, used up but not listed as a consumable.
- A prop that waits or goes off stage can be given the left or right wing; it shows on the preset, running and reset sheets.
- To check also lists props that are in no scene, and quantities only partly in scenes; these are not counted as problems.
- The reset sheet lists every tracked prop whose final place differs from its top-of-show place.
- Printable sheets: preset by location, running sheet of moves, reset after the show, buy and return.
- If ticks are left from an earlier date, it asks whether to finish that performance first.
- Ticks belong to one performance. Finishing a performance locks them, takes one performance of consumables off stock and starts the next with empty boxes.
- To buy = per performance x (performances left + rehearsals left, if you choose to count them) minus on hand, never below 0.
- Moving, adding or deleting a scene keeps entries on their scene and lists which moves and problems changed. A name stays with a move of the same prop and direction.
- When a change (scenes, entries, props, show settings or a restore) takes a name off a move or a tick off a sheet, the app lists all of them first, with prop, move and person, until you press OK or reload the page (the list is not saved). Other changes are under a heading that gives their total.
- With two tabs open, the app loads the latest saved data before writing. A button pressed on an outdated screen does nothing and says so; typed text that would replace a newer value is not saved and is shown back to you. If a change would lose the intermission, it moves to the previous scene (removed only when no scene is left before it) and the app says so.
- Data stays in the browser on one device. Backup download and restore. No account.

## Name and name check
Name: **Offstage Left** (slug offstage-left). First candidate, kept. Date of check: 2026-12-29.
Searched (web search): "Offstage Left" app theatre; "Offstage Left" company; "Offstage Left" theatre props software / App Store / Google Play / Facebook; "Offstage Left" facebook page theatre; "Offstage Left" app Google Play or App Store; "Offstage" app for theatre production management stage crew; "Stage Left" app stage management props software.
Nearest things found: Offstage Theatre and Offstage Theatre UK (theatre companies); "offstage: college social app" (App Store, social app); an app titled OFFSTAGE on Google Play under a fitness-platform id (com.trainerize.clubtss); several theatre companies called Stage Left. No props or stage-management product named Offstage Left or close to it appeared in these results.
Not checked: trademark registers, domain names, social handles, the stores' own search boxes, Facebook's own search.
Note for the lead: "Offstage" shares its first three letters with Offbell and Offlo on the do-not-resemble list; we judged the names different enough.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint found | Date read |
|---|---|---|---|---|
| Scenvori: Props Tracker (Android) | https://play.google.com/store/apps/details?id=com.nodvera.scenvori | Free tier: one production, up to 15 props. One-time Pro upgrade, price not shown | None: listing shows no reviews | 2026-12-29 |
| CueCall (stage management, has preset and running lists) | https://www.cuecall.app/docs/run-sheets-reports-tab-the-three-reports | "Pricing is per show, not per user." First two shows free for a year each; later price not verified | Not verified | 2026-12-29 |
| ShowTool SM (iOS, includes a props manager) | https://apps.apple.com/us/app/showtool-sm/id352212001 | $4.99 | "It's a nice idea, but it doesn't seem stable enough for live use." (review dated 08.02.2014, seen at the ?l=ru view of the listing). Also "ShowTool SM fails to deliver." (19.08.2010). Old reviews; last update listed December 2022 | 2026-12-29 |
| Propared (production management) | https://propared.com/pricing | $299/month Complete, $204/month Project Management Only, $99/month Inventory Catalogue Only; 15% off annual. A Capterra listing shows a different figure ($1,750 per user per year) | No reviews on the Capterra page read | 2026-12-29 |
| Backstage Prop Reset Tracker (Etsy spreadsheet) | https://www.etsy.com/listing/4597222922/backstage-prop-reset-tracker-theater | $8.99 | No reviews yet | 2026-12-29 |

## Copy / avoid / different
- Copy: the printable preset list grouped by place and the running list grouped by scene (CueCall); flagging a handoff that cannot work, and keeping data on the device (Scenvori).
- Avoid: a general production suite a volunteer has to learn (Propared's scope and price); unreliability during a live show (the ShowTool review).
- Different: built around the two sides of the stage. Each move shows its window of scene changes and intermission and takes a name; ticks are kept per performance; consumables are counted against performances left.
- **Honest warning: Scenvori is close to this idea.** Its listing says it follows each prop through the running order and flags handoffs that cannot work. Do not say "the only", "the first" or "nothing else does this".

## Facts usable in posts and on the site
| Fact | Source | Exact quote |
|---|---|---|
| A prop that exits one side and re-enters the other needs a person assigned | https://sites.google.com/site/thecompletestagemanager/rehearsal/props-tracking | "If the prop needs to enter again from stage left someone must be assigned the task of tracking the prop." |
| Same page, the situation | same | "An actor may enter with the prop from stage left but may then exit with the prop stage right." |
| Prop tables should be labelled | https://www.clevelandplayhouse.com/files/assets/ch12techweek.pdf | "A props table should be neatly labeled with what prop goes where" |
| A running list names who does each task | https://theatrefolk.com/blog/running-list-need | "It indicates who is in charge of each task and when it needs to happen in the show." |
| Flags a quick cross; assigns a person to a move; ticks reset for each performance; works out how many consumables to buy | tested in our app | |

## Things we must not claim
- That it is the only or first props tracker.
- That it is a safety tool. Stage weapons follow the theatre's own safety person.
- That it syncs or shares between phones or crew members. It does not.
- That "no problems" means nothing can go wrong: it only knows what was typed in.
- That it works offline as an installed app, or was tested on real phones, Safari or Firefox.
- Any user numbers, testimonials, time saved, or that theatres use it.
- That it is free forever. No price has been decided.

## Style (as given)
後台道具桌，正俯拍，膠帶框輪廓；後台黑 #111413、夜光薄荷 #7CF2B0、灰褐；Teko＋Overpass；不用面具、紅絨布幕、聚光燈、螢光黃。
(The app itself stays neutral.)

## Limits
- One device, one browser. Clearing browser data erases it; keep backups.
- Two tabs: meant for one person switching between them. Two writes within a few milliseconds of each other are not protected against. Undo is withdrawn once another tab saves.
- Per show: 60 scenes, 150 props, 2000 scene entries, 500 performances. 10 shows.
- A move is between consecutive scenes that use an item. It does not model where on stage, travel time, or what happens inside a scene.
- Items of a prop with quantity above 1 are tracked one by one (#1, #2).
- Rehearsal count is counted down by hand.
- Printing (Letter, checked as Chromium PDF only): a test show with 127 moves printed its running sheet on 4 pages. A worst-case test (120 props, 960 entries, names at maximum length) gave 69 pages.
- A wing is chosen per prop, so identical items share it.
