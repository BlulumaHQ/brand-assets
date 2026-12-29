# Cousins Next: exact rules

## Inputs and limits
- People: 0-40. Name 0-40 characters (blank shows as "Person N", N = place in the list). Flag "finish early".
- Groups: 0-12. Name 0-60 characters (blank shows "Group N"). Ticked members. Minutes for the shot: 0.1-30, at most one
  decimal. Position: anywhere, must be first, must be last. At most one first and one last group (choosing again moves it).
- Start and finish-by: clock times on the same day; finish-by must be later than start.
- Seconds per person who walks in or out: whole number 0-120.
- Time now (optional): the clock time the remaining groups start from.

## Walking
- Spot = the set of people standing there. Before anything is shot it is empty. After a group is marked shot it is that
  group's members.
- A step to group G: in = G minus spot, out = spot minus G, stays = both. Moves = |in| + |out|.
- The first group's walk in and the last group's walk out ARE counted. So from an empty spot the ins equal the outs.
- "As typed" = the unshot groups in list order, from the same spot, plus the same already-shot walking. It ignores
  first/last marks, and the screen says so when it breaks one.

## Objective (over the unshot groups; a first/last mark is a hard rule)
Flagged person = "finish early". Counted flagged = flagged people who are not in an unshot must-be-last group.
Mode "Fewest people moving", smallest in this order:
 1. total moves (including the final walk out);
 2. moves before the last shot (so it ends sooner);
 3. sum over all flagged people still to be photographed of the place (1, 2, ...) of their last unshot group;
 4. earliest in list order: compare the orders group by group, the one with the group higher in the list wins.
Mode "Finish-early people first": first the smallest "last place of any counted flagged person", then rules 1-4.

## Solving
Bitmask dynamic programme over (groups left, last group): exact for 12 groups. No heuristics.

## Time
- Step time = moves of that step x seconds + shot minutes x 60. The final walk out adds no time: the formals end when the
  last shot is taken. Walking is added person by person (people who walk together will be faster).
- Before anything is shot, the remaining steps start at "time now" if filled, else at the start time.
- Once a group is marked shot the start time is never used. With no "time now" there are no clock times and no
  over/under; the answer and the call list say so and show "Use the clock".
- On Mark shot or un-mark: if "time now" came from "Use the clock", the device clock is read again; otherwise it is
  blanked (a typed time is out of date). Un-marking every shot blanks it, and the start time applies again.
- A filled "time now" is shown as "Time now set at ..."; more than 5 minutes from the device clock (checked every
  15 s, around midnight too) shows a refresh notice. Copy and print text say what time they count from.
- A group with nobody: the call list gives the reason instead of "Nothing left to call".
- Damaged saved data: every edit is refused with "Not saved" until Start fresh.
- A person is done at the end of their last shot. "Already done" if all their groups are shot.
- Clock times are shown rounded UP to the next whole minute (12-hour). Past midnight adds "(next day)".
- Over/under = exact end minus exact finish-by, shown in minutes and seconds (not rounded).
- Order and walking do not need the times. A blank or invalid time field hides every clock time and says which field.
- A group with nobody ticked: no order until fixed. Blank or bad minutes: order shown, no clock times.

## Data
localStorage key cousins-next.v1. Undo: 60 levels, reset when another tab changes the data. "Clear sample data" removes
untouched sample groups and people (a sample person ticked into a kept group stays) and blanks untouched sample times.
No dates are used by the app; the date appears only in the backup file name.
