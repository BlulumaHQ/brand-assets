# Only Dana Knows: spec

## Inputs
- People (max 15): name 1-30 characters (code points, trimmed), no duplicates ignoring case; weekly work days Mon..Sun (any number, including none).
- Jobs (max 60): name 1-60 characters, no duplicates ignoring case; days needed Mon..Sun (at least one); "Stops the day" or "Can wait"; how-to (optional, max 2000 characters, line breaks kept); where things are (optional, one line, max 120).
- Skill per person per job: Can't yet (default) / Learning / Can do alone. Only Can do alone counts.

## Who's out (date D, people ticked out)
- D is a local date string, years 2000-2100. Weekday is taken from y/m/d, never from UTC.
- Not scheduled = D's weekday is not one of the person's days (a tick on such a person is ignored). Out = scheduled and ticked. Here = scheduled and not ticked.
- Needed jobs = jobs that include D's weekday. For each: n = people here who Can do alone.
- n = 0: "nobody" list. n = 1: "one person" list, with the name. n >= 2: counted only.
- Both lists: Stops the day first, then Can wait, then job list order.
- Each nobody job shows: can do it but out; can do it but not scheduled; learning and here. If none can do it at all, say so. Names in people list order.

## Teach next (weekly pattern; ignores D and ticks)
- For job j and needed day d: n(j,d) = people who work d and Can do j alone.
- For each pair (p, j) where p cannot yet do j alone: gain days = days d where j is needed, p works d, and n(j,d) < 2.
- Score = number of gain days x 3 (Stops the day) or x 1 (Can wait). Only score > 0.
- Sort: score (high first); Learning before Can't yet; more gain days with n = 0 first; job list order; people list order.
- Walk the sorted list, skip jobs already picked, take 5.

## Only one person knows
- Jobs where exactly one person in the whole shop Can do alone (schedule ignored). Listed by person, in people order; jobs in job order.

## Cover sheet
- Selected date, out, not scheduled; every nobody and one-person job with full how-to and where. Empty how-to: "No steps written yet". Nothing clipped.

## Data rules
- Delete person or job removes its skill marks; the message says how many. Undo is multi-step (last 50).
- Example data: fixed people, jobs and marks flagged "ex". Setting a mark makes only that mark the user's. Editing a person or job itself (and saving a change) makes that person or job the user's.
- "Clear example data" removes example people and jobs (with every mark on them) and every mark still flagged, including ones between kept people and jobs; the message counts these. Undo restores.
- Answers say they include example data while any example person, job or mark is left.
- Renaming an example person removes the default "out" tick on them.
- Drafts in the add and edit forms survive undo, clear, import and another tab. If the edited item is gone, the draft moves to the add form with an explanation. If it changed, the first Save warns and the second applies. A half-typed new entry is set aside while editing and returns afterwards.
- Saving a person with no work days asks first. "Nothing changed." shows no Undo.
- The skill select in use keeps its place on screen.
- Skill selects are idempotent and not double-click locked; every data-changing button (and Enter) shares a 0.6 s lock.
- Out ticks are kept per date in memory only (not saved).
- Storage key only-dana-knows:v1. Unreadable data is never overwritten without "Start over". Another tab's change reloads this tab and empties its undo list.
