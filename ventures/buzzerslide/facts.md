# Buzzerslide: facts for the design team
All web pages read 2026-12-29 through a page-fetch tool (some returned a stored copy, dated below). Quotes are as that tool returned them; they could not be compared with the raw page from this machine, so re-open the page before printing one.

## Customer
A founder entering a first startup competition or demo day with a hard time limit (3 or 5 minutes). (Our assumption from the brief; no customer interviews were done.)

## The one problem
At my own speaking pace, on which slide and which word will time be called, and how many words do I cut, from which slides, to finish?

## What the product does (tested in our app)
- Paste a script (slides split by blank lines, "Slide 3:" style heading lines or --- lines), or add, edit, move and delete slides one by one. Undo.
- Pace: type words a minute, or time yourself reading a sample paragraph.
- Limit in minutes and seconds, echoed back ("= 1 min 30 s"); over 20 in the minutes box with seconds blank or 0 asks "minutes or seconds?". Pause per slide change, demo or video seconds on any slide, spare time to keep.
- Shows total time, seconds over or left, the slide and word where time runs out (highlighted, the rest struck through), start and end time of each slide, words to cut, and a suggested number per slide.
- "Clear sample data" keeps sample slides you edited, ticked or moved.
- "Must say" slides are never suggested for cuts. Rule: one word at a time from the longest unmarked slide; on a tie, the later slide. The script is never changed.
- Counts words as spoken: "$1.2M" is 5, "2026" is 3, "acme.com" is 3, "don't" is 1, emoji are 0, each Chinese character is 1.
- The script stays in this browser on this device. No account. JSON export and import. (Only the feedback form sends anything, once the site wires it up.)
- Opens with a sample pitch (1-minute limit), labelled as sample.

## Name and name check (2026-12-29)
Name: Buzzerslide (decided before this build). Slug: buzzerslide.
Searched (web search only): "Buzzerslide" app; Buzzerslide company OR "Buzzer Slide" App Store Google Play Facebook; "slide nine" OR "Buzzerslide" presentation software company; buzzer pitch timer app slides; buzzer slide pitch deck timing tool.
Nearest found, none with the same name: "Buzzers" (https://apps.apple.com/us/app/id6478406658), "Buzzer: Sports Community" (https://apps.apple.com/app/id6743253508), "Buzzer, Stopwatch & Timer" (https://apps.apple.com/us/app/id1240150068), a GitHub project "buzzer" (https://github.com/bufferapp/buzzer), a Storydoc case study about a company called Buzzer (https://www.storydoc.com/case-studies/buzzer). The product pages were not opened; names are from search results.
Not checked: App Store and Google Play store search directly, Facebook's own search, "slide" + category as a separate query, domain availability, trademark registers.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| Script Runtime Estimator (Flavio Copes, Mac/Windows) | https://flaviocopes.com/apps/tutorials/how-long-video-script-reads/ | "$19, paid once" | Closest to ours: per section times, shows where time runs out and about how many words to cut. Made for video scripts; needs an install and payment. Complaints: not looked up | 2026-12-29 (copy of 2026-12-07) |
| PowerPoint Speaker Coach | https://support.microsoft.com/en-us/topic/cd7fc941-5c3b-498c-a225-83ef3f64f07b | "free preview", needs a Microsoft account | Needs a microphone and internet; speech is sent to Microsoft Speech Services; page says it "doesn't add timings to your slides" | 2026-12-29 (copy of 2026-12-28) |
| Speeko (iOS) | https://apps.apple.com/us/app/-/id1071468459 | "Speeko Full Access Monthly $24.99", "Speeko Full Access Annual $99.99" | One review: "Some of it is a bit repetitive (you will get the same posture and breathing tips before every single speaking exercise)" | 2026-12-29 (copy of 2026-12-10) |
| Free lightning talk timer (devkoan) | https://dev.to/devkoan/i-got-cut-off-mid-sentence-at-a-developer-meetup-heres-what-i-use-now-504n | Free | Live timer: you enter duration and slide count; no script input described | 2026-12-29 (copy of 2026-11-13) |
| Teleprompter.com words-to-minutes | https://www.teleprompter.com/tools/words-to-minutes | "Free words to minutes calculator" | One block of text; the page does not mention slides | 2026-12-29 |
Also seen, not used in the table: Yoodli (https://www.capterra.com/p/10019324/Yoodli/reviews/, free version limited to 5 recordings for life), Pitch Timer iOS (https://apps.apple.com/us/app/pitch-timer/id6443775567, free, chapter timer). PowerPoint Rehearse Timings page: not opened (fetch not approved).

## Copy / Avoid / Different
Copy: paste text and get a time at your own words-a-minute; per-section start times and "where time runs out" (Script Runtime Estimator does this).
Avoid: accounts, microphone upload, subscriptions, delivery scores and coaching tips.
Different: built around pitch slides; points to the word; lets you protect slides and splits the cut by a written rule; free to open in a browser (no price decided). We have not verified that no competitor does this, and "where time runs out plus words to cut" is not new on its own.

## Facts usable in posts and site
- One speaker writes: "I was on slide 4 when the host raised the red card." https://dev.to/devkoan/i-got-cut-off-mid-sentence-at-a-developer-meetup-heres-what-i-use-now-504n
- The same page: "Running over is the only unforgivable mistake in a lightning talk." (A lightning talk, not a pitch contest.) Same URL.
- One university pitch competition states: "Pitches will be limited to 5 minutes!" https://www.csusm.edu/innovation/programs/innovationquickpitch/qpcguidelines.html (the page states no penalty; do not say speakers there are cut off).
- "The word you do not finish is highlighted", "Must say slides are never cut", "$1.2M counts as five spoken words", "your script stays on this device": tested in our app.

## Things we must not claim
- Any user, founder, competition, customer, review, win, investment or time saved.
- That it listens, records, coaches delivery, uses AI, edits or shortens the script for you, or reads slide files (PowerPoint, Keynote, PDF).
- That the timing is exact on stage. It is an estimate from a words-a-minute figure.
- That it is the only or first tool that shows where time runs out.
- That any quoted person or university uses or endorses it.
- That a price exists (none has been decided).

## Limits
- Estimate only: steady pace assumed; nerves, laughs and long words are not modelled.
- Number, web address and abbreviation counting follows fixed rules and may differ from how one person says them. Bracketed notes are counted as spoken.
- Chinese counts one per character, so pace must be measured in the same language; the built-in reading sample is English only.
- One device, one browser. Caps: 60 slides, 20,000 characters per slide.
- No live rehearsal timer. English interface only.
- Must-say is per whole slide, not per sentence.
