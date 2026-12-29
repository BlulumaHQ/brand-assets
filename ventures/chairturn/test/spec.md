# Chairturn rules (written before the app; the Python reference is written from this file)

## Units
All times are minutes after 00:00 on the wedding date. Every time and duration is a multiple of 5.
No money anywhere in the app.

## Day window (midnight rule)
The whole morning lives on the wedding date. No chair time may start before 04:00 (240) - this is refused,
never wrapped to the day before. Ready-by and artist arrival are between 04:00 and 23:55.
A must-be-done-by or pinned time is between 04:00 and 23:55.

## Inputs and limits (same limits for typing, import and export)
- wedding: name 1-60 chars (not blank), date YYYY-MM-DD real date 2000-01-01..2100-12-31
- readyBy; buffer 0..180; changeover (gap) 0..60; rule: last | second | none
- break: none, or start + length 5..240 (must end by 23:55) + who (everyone or one artist)
- artists 1..4: name 1-30, skill H (hair) | M (makeup) | B (both), arrive
- people 1..16: name 1-40, role bride|bridesmaid|mother|junior|other, hair 0 or 5..240, makeup 0 or 5..240,
  not both 0; optional doneBy; optional hairWith / makeupWith (artist lock); optional hairAt / makeupAt (pinned start).
  A lock or pin on a service the person does not have is ignored. A lock naming a missing artist is invalid.
- Rule "last" needs at least one bride. Rule "second" needs exactly one bride and at least one other person.
  Otherwise the app asks to fix the input (it is not an "impossible").

## Output: one job per (person, service with minutes > 0): artist, start, end = start + minutes
D = readyBy - buffer. A schedule is valid when ALL hold:
1. start is a multiple of 5, start >= 240, end <= D.
2. The artist has the skill and start >= the artist's arrival.
3. Two jobs of the same person never overlap (touching is fine). Hair/makeup order is free.
4. Two jobs of the same artist: for different people at least gap minutes between end and next start;
   for the same person they may touch.
5. A job of an artist covered by the break does not overlap [breakStart, breakStart+length). (Gap may sit inside the break.)
6. doneBy: every job of that person ends <= doneBy.
7. hairWith / makeupWith: that artist. hairAt / makeupAt: exactly that start.
8. finish(person) = latest end of their jobs.
   - last: no non-bride finishes later than any bride (ties allowed; two brides allowed).
   - second: exactly one non-bride finishes strictly later than the bride; all others finish <= the bride.
   - none: nothing.

## Objective and honesty
first start = smallest start of all jobs. The app looks for the LARGEST first start over all valid schedules.
- It says "Latest possible start" only when it has proved no valid schedule has a later first start.
  Otherwise it says "A schedule that works".
- Ties between schedules with the same first start: any valid one, but the same input always gives the same one
  (seeded search, work counted in steps, never in clock time). No claim is made about other qualities.

## Effective done-by
due(person) = min(D, doneBy). Under rule "last" the due of everyone who is not a bride is also capped by each
bride's doneBy (none of them may finish after her). (A consequence of rule 8, used in the messages below.)

## Blocking facts, exact counting
- person short: need = their minutes; have = due - earliest arrival among artists who can do any of their
  services (never below 0). Reported when need > have; short = need - have.
- chair time short, for Hair, Makeup, and both together, at each distinct due time T (first failing T only):
  need = minutes of jobs of people with due <= T, plus one changeover per job (single skill) or per person (both);
  have = over qualifying artists, every free stretch between arrival and T (break removed), each plus one changeover.
  Reported when need > have; short = need - have.

## When there is no schedule
- No schedule is ever printed. "Impossible" is said only when proved; else "We could not find a schedule".
- Blocking facts, with shortfalls:
  * person: their minutes don't fit between the earliest arrival of an artist who can serve them and min(D, doneBy)
  * chair time: minutes needed vs chair minutes available before D (hair, makeup, total)
  * skill / lock / pin conflicts named, with minutes where it is a timing clash
- "What would fix it", each found by actually re-solving:
  * ready-by later by X min (buffer unchanged; everything else unchanged)
  * whole team arriving X min earlier (never before 04:00)
  * every must-be-done-by time X min later
  * or removing one kind of rule: pins, locks, must-by times, bride rule, break
  "X" is called the smallest only if X-5 is proved not to work.

## Running late
The plan is kept. A late mark is (job, minutes 5..240). Jobs are processed in order of planned start (ties: artist order):
new start = max(planned start, new end of this artist's previous job (+gap if a different person),
new end of this person's previous job) + minutes marked on this job (several marks on one job add up);
then, if it overlaps the break of that artist, it moves to the break end.
Arrival cannot matter (jobs only move later). Order and artists never change. Pins and must-by times may be missed;
the app lists them. Reported: every person whose new finish > ready-by, by (finish - readyBy) minutes;
people who finish after D but by ready-by are "using the buffer"; whether the bride rule no longer holds.
If the plan itself changes (inputs edited), old late marks are not applied.

## Other numbers on screen
faces = number of people; chair time = sum of all minutes; "all done" = latest end; spare = readyBy - all done;
per artist: first start, last end, busy minutes = sum of their job minutes; days away = wedding date - today (local calendar).

## Worked example by hand
Ready-by 10:00 (600), buffer 15, D = 9:45 (585). Gap 5. Rule last. One artist Ana, skill B, arrives 6:00.
Bride: hair 60, makeup 45. Maid: hair 30, makeup 30.
One chair, so jobs run one after another. Work = 165. Changeovers: at least one (two people) = 5 (if each
person's two services are back to back). The bride must finish last, so she takes the final block:
maid 30+30 = 60, gap 5, bride 45+60 = 105, ending 585. Start = 585 - 105 - 5 - 60 = 415 = 6:55 AM.
No later start exists: 170 minutes of work and changeover cannot fit into less than 170 minutes.
Answer: "Latest possible start: First face in the chair at 6:55 AM"; maid 6:55-7:55, bride 8:00-9:45.

## Edge cases
No artist with a needed skill; two brides; bride only (rule second rejected); gap 0; break splitting the
morning; arrival after D; doneBy before the earliest arrival; pins before 04:00 refused; identical people
(symmetry); 16 people with 4 artists.
