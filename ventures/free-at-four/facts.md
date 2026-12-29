# Free at Four - facts for the design team (read 2026-12-29)

## Customer
The coordinator of a community centre or library homework program, with 2 to 12 tutors or volunteers.

## The one problem
A new student arrives: which tutors teach this subject at this grade, share a free time, and still have room.

## What the product does (only things tested in our app)
- Tutors (up to 12): name, subjects each with its own grade range (K-12), half-hour weekly availability tapped on a grid (8:00 AM to 9:00 PM, Mon-Sun), most students they take (1-20).
- Students (up to 60): initials or code only (max 8, no spaces), subject, grade, 30/60/90 minutes once a week, availability.
- For each waiting student: every tutor who can, with shared free times (booked lessons removed). Order: most spots left first, then by name. Nothing is assigned automatically.
- When nobody can: says which of these stops it (nobody teaches the subject, grade out of range, no shared time, shared time booked, tutors full), names the closest miss and by how much, and lists every tutor's blockers.
- Press Schedule to add a lesson to the weekly schedule. Copy a lesson message. Print the week, or one sheet per tutor.
- Removing a tutor says first which lessons will be cancelled. A student with a lesson has no Remove button: cancel the lesson first. Editing that would break a lesson says so first. Nobody is reassigned.
- JSON backup and restore; undo for removals, cancellation, clear sample and restore (until the next change). No account.
- Sample data is made up (Maya R., Devon K., Priya S.; students AB, K7, JM, RT).
- Stated on screen: not a public matching service, free, no background checks, data stays on this device.

## Interpretation to confirm
"Most students this tutor takes" means how many students are on the tutor's list; lessons are one to one and never overlap. Group lessons are not supported.

## Name and name check
Free at Four (first candidate). Searched 2026-12-29 by web search: "Free at Four" tutoring OR scheduling app; "Free at Four" company OR app; "Four" homework help tutor matching app "free at 4" tutoring.
- No tutoring or scheduling product or company called Free at Four appeared in those results.
- Nearest seen: FOUR PLATFORM, FOUR CONTENT, "Four | Buy Now, Pay Later" (App Store apps, other categories).
- Not checked: separate "Free" + category and "Four" + category searches, searches inside App Store / Google Play, domains, trademark registers, social handles.
- First-pass name search, not a trademark lawyer's search.

## Competitors
Price: none of the three pages read showed a starting price, so price is "not checked". Vendor pricing pages: not checked.
| Name | Page read | Complaints seen on that page (individual reviewers) |
|---|---|---|
| TutorCruncher | https://www.capterra.com/p/145838/TutorCruncher/reviews/ | payment and card fees called expensive; calendar sync and term-time-only scheduling limits |
| Teachworks | https://www.capterra.com/p/233485/Teachworks/reviews/ | cost rises with lesson count, "a little expensive"; no two-way calendar sync |
| TutorBird | https://www.capterra.com/p/181623/TutorBird/reviews/?page=3 | time zone handling for tutors; students can book beyond package balance (most price comments positive) |
These are tutoring-business tools (billing, payments). Pages were read as stored copies through a fetch tool. Other library/volunteer tools: not checked.

## Copy / Avoid / Different
- Copy: availability and expertise together when assigning a tutor (a TutorCruncher reviewer praises this); printable schedule.
- Avoid: billing, payments, parent accounts, a business suite around one question.
- Different: one question only, no account, shows why nobody fits and the closest miss, initials only. Do not claim competitors lack these: not verified.

## Facts usable in 7 posts and the site
1. Tested in our app: lists every tutor who teaches the subject and grade, shares a free time and has room.
2. Tested in our app: booked lessons are taken out of the times shown.
3. Tested in our app: when nobody fits it says why and names the closest miss (for example "30 min short").
4. Tested in our app: you choose; nothing is assigned until you press Schedule.
5. Tested in our app: prints the week, or one sheet per tutor.
6. Tested in our app: students are entered as initials or a code; the form asks you not to enter full names, schools or health information.
7. Tested in our app: before a tutor is removed, it lists the lessons that will be cancelled.
No outside statistics or quotes are offered: none suitable were verified.

## Things we must not claim
- Background checks, screening, safeguarding, privacy-law compliance, or that initials make data anonymous.
- "Best match", automatic or optimal assignment, a full-timetable solver (it does not move existing lessons to make room).
- Sync between devices, sharing links, reminders, sending messages (it only copies text), attendance, billing.
- Any customer numbers, hours saved, reviews or testimonials.
- That it works on every printer or phone (tested in headless Chromium only).

## Limits
- Weekly repeat only; no dates, holidays or one-off changes. One lesson per student per week.
- Fixed list of 15 subjects, exact match (Math does not include Algebra).
- 30-minute steps, 8:00 AM - 9:00 PM. One to one only. No travel time or rooms.
- Data is in this browser only; anyone using the device can see it.
