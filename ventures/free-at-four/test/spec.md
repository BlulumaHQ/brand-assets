# Free at Four rules (written before the app; test/reference.py is written from this file only)

A weekly, repeating tutoring timetable for one coordinator. It lists what is possible; it never picks for you.

## Time
- Days 0..6 = Mon..Sun. 26 half-hour slots a day, slot 0 = 8:00 AM, last slot 8:30-9:00 PM.
- A cell is day*26+slot (0..181). Availability is a sorted list of distinct cells (1 or more).
- A lesson is once a week, 30 / 60 / 90 minutes = k = 1 / 2 / 3 consecutive cells on one day.

## Records and limits
- Tutors 0..12: name 1-40 (trimmed, unique ignoring case), 1+ subjects each with its own grade range lo..hi
  (K=0, 1..12, lo<=hi), availability, cap 1..20 = most students the tutor takes (lessons are one to one,
  a tutor never has two at the same time).
- Students 0..60: code 1-8 letters, digits, dot or hyphen, no spaces (unique ignoring case), one subject,
  one grade, minutes, availability.
- Subjects (exact match only, "Math" does not cover "Algebra"): Reading, Writing, Math, Algebra, Geometry,
  Science, Biology, Chemistry, Physics, Social studies, French, Spanish, English learner, Coding, Study skills.
- Lessons: at most one per student. A lesson must fit: subject and grade taught, all k cells in both
  availabilities, same day, no overlap with the tutor's other lessons, tutor's lesson count <= cap.

## Sample records
- A record may carry "sample". A waiting student WITHOUT sample never sees sample tutors (they are not in the
  pool for that student at all). A sample student's pool is every tutor.
- Editing, scheduling or cancelling removes "sample" from the records involved and from everything linked to
  them through lessons. So a lesson never links a sample record with a kept one.
- "Clear sample data" removes exactly the records still marked sample and their lessons.

## Options for a waiting student (no lesson)
For each tutor in the pool: teaches the subject; grade in range; shared = tutor cells AND student cells;
free = shared minus cells of the tutor's lessons; fits = a same-day run of k free cells; spots = cap - lessons > 0.
The tutor is an option when subject, grade, fits and spots all hold.
- Option order: more spots left first; same spots: name, lower-cased, ascending by character code.
- Windows shown: every maximal same-day run of free cells that is at least k long, day then time.
- Start choices: every cell that begins k free cells on one day, day then time.

## Why nothing fits (no option)
Each pool tutor stops at its first failing check: subject, grade, time (no run of k in shared), booked (no run of
k in free), full (spots = 0). The headline uses the FURTHEST stage any pool tutor reached, and names the closest
miss among the tutors at that stage, all ties, name order, joined with "; ":
- pool empty: "No tutors yet." ; if tutors exist but all are sample and the student is not:
  "No tutors of your own yet. Sample tutors are not offered to students you added."
- subject: "Nobody teaches {subject}."
- grade: "{subject} is taught, but not for grade {g}. Closest: {name} teaches {range} ({n} grade|grades away)"
  n = distance from g to the range; smallest n wins. Ends with "."
- time: "No shared time of {m} minutes. Closest: {name} shares at most {x} min in a row, {m-x} min short."
  x = 30 * longest same-day run of shared; largest x wins.
- booked: "Shared time is already booked with other students. Closest: {name} has at most {x} min free in a row,
  {m-x} min short." x from free; largest x wins.
- full: "Tutors with a free time are full. Closest: {name} has {c} of {cap} students, one spot short." ("student" when cap is 1,
  also in the tutor list line "{n} of {cap} students · {hours} hours a week available")
  Every tutor at this stage ties.
In time / booked / full, ties repeat only the part after "Closest: " (without the final period), then one ".".

## Check every tutor (shown for a student with no option), pool tutors in name order
"{name}: does not teach {subject}" alone, otherwise every failing item joined with "; ":
"teaches {subject} for {range} only" (grade), "longest shared time {x} min" (no run in shared) or else
"shared time is booked (longest free {x} min)" (no run in free), "full ({c} of {cap})".

## Formats
Grade: K or the number. Range: "grade 5" if lo=hi else "grades K–5" (en dash).
Times "3:00 PM". Window "Mon 3:00 PM–5:00 PM". Windows joined with ", ".
Status: "1 tutor can take this lesson" / "N tutors can take this lesson" / "No tutor can take this lesson yet."
Option line: "{name} · {left} of {cap} spots left" ("spot" when cap is 1).
Lesson list order: day, start, tutor name.

## Changes
- Edits to a record that would break lessons list them first; saving cancels them and the students wait again.
  A tutor's cap cannot be set below the lessons that will remain.
- Removing a tutor cancels their lessons (students go back to waiting, nobody is reassigned).
  Removing a student cancels that student's lesson. Undo is offered until the next change.
