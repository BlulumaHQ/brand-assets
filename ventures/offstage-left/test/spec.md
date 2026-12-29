# Offstage Left: calculation spec

## Inputs
- Show: title; opening date (Y-M-D, 2000-2100); performances N (1-500); rehearsals left R (0-500); `useReh` (count rehearsals in the shopping list, yes/no);
  ordered scene list, each with a fixed id, a label and `inter` (intermission AFTER this scene; ignored on the last scene).
- Prop: fixed id, name, quantity q (1-99), note, status (find, borrowed, bought, made, ready), borrowed-from, return-by date (may be blank),
  returned (yes/no), wing ('', L or R), used per performance p (0-99, 0 = not a consumable), stock on hand s (0-9999), and a list of entries.
- Entry: fixed id, scene id, unit (which one of the q, 1..q), start, end.
  - start: L (stage left table), R (stage right table), ON (preset on stage), A (carried by a named actor).
  - end: L, R, ON (left on stage), A (with a named actor), X (used up), U (not decided).
- `assign`: move key -> person's name.
- `done`: finished performance numbers (1..N), each with the consumables it took from stock.
- No money anywhere in this product.

## Names
Actor names compare after trimming, collapsing inner white space to one space, and lower-casing. Display keeps what was typed (of the entry concerned).

## Order
Each prop unit is tracked on its own. A unit with no entries is a spare and appears nowhere.
A unit's entries are ordered by scene position, then by their order in the prop's entry list.
Entries are grouped by scene. The unit's "first start" is the start of the first entry of its first scene. The "arrival" at a later scene is the
start of the first entry of that scene; the "departure" from a scene is the end of the last entry of that scene.

## Flags
- TWICE: a unit has 2 or more entries in one scene. One flag per unit per scene. No move is derived between entries of the same scene.
- NOEND: an entry ends U. One flag per such entry.
- USEDUP: an entry ends X and p = 0. One flag per such entry.
- QUICK: a move (below) whose from and to are the two different tables (L to R or R to L), whose deadline is the very next scene and with no intermission in that change. One per move.
- NOSTRIKE: a move whose from is ON and nobody is assigned. One per move.
- NOWING: the prop has no wing chosen and the unit waits off stage or is struck off stage. One per unit, ref = prop id.

## Moves
Places: L, R, ON, A(name), OFF, STOCK (a new one from the cupboard). OFF is written OFFL or OFFR when the prop's wing is chosen, OFF when not.
Scene positions are 0-based; S = number of scenes. Change k is the gap after scene k.
A move has: from, to, `a` (position of the scene it can start after; -1 = set-up move, see I), `b` (position of the scene it must be done before).
- breaks = b - a for a >= 0, and b for a = -1 (the changes after scenes max(a,0) .. b-1 are available).
- inter = true if any of those available changes has an intermission.

For each unit:
- I (set on stage): if the first start is ON and the first scene is not position 0, the unit waits OFF before the show; move OFF -> ON, a = -1, b = first scene.
- For each pair of consecutive used scenes i < j, with d = departure from i and w = arrival at j:
  - d = U: no move (NOEND already says so).
  - d = X and p = 0: no move (USEDUP).
  - d = X and p > 0: move STOCK -> w, kind `fresh`, a = i, b = j.
  - d = w (same place; for A, same actor): no move. If d = w = ON and j > i+1, record a note "stays on stage" with j-i-1 scenes.
  - otherwise: move d -> w, a = i, b = j.
- S (strike): if the departure of the LAST used scene i is ON and i < S-1: move ON -> home, kind `strike`, a = i, b = i+1.
  home = the first start if it is L or R, else OFF (the prop's wing).

## Move identity and assignment
group = `<prop>|<unit>|<from>><to>`, with any off-stage place written plain OFF, actor places as A:<normalised name>.
key = group + `|` + anchor. Anchor = arrival entry id, or the departing entry id followed by `.s` for a strike (so it never collides with the move arriving at that entry). The assigned person is `assign[key]`.
Pairing moves before and after any change: first moves with an identical key; then the unpaired ones of the same group, in order of (a, b).
carry: a paired move keeps the name held under its old key, now stored under its new key. A name on an unpaired old move is removed
and must be reported to the user, with Undo.

## Scenes and the intermission
An intermission only counts between two scenes. After a reorder: if the last scene is flagged, unflag it and flag the one before it
(note `moved`, or `merged` if that one was already flagged; `removed` if there is only one scene).
Deleting a scene removes its entries. If it was flagged and scenes remain: if it was first, the intermission is removed (note `removed`);
otherwise the previous scene is flagged (note `moved`/`merged`; no note yet when the deleted scene was last). Then apply the reorder rule.
Notes name the scene that now has the flag.

## Sheet order
Moves sort by: a, then from (L, R, ON, A, OFF, STOCK), then b, then prop position in the list, then unit.
The running sheet groups by a ("Waiting off stage" for a = -1, otherwise "After <scene a>").

## Top of show (preset)
One line per tracked unit: place = first start, except ON with first scene not 0, which is OFF in the prop's wing ("waits off stage"). Ordered by prop position, then unit.

## Reset after the show
For every tracked unit, compare the final place with the top-of-show (preset) place. Final place = departure of the last used scene,
or the strike's `to` if there is a strike. Same place (actors by normalised name; wings included): no row. Different: row final -> preset.
No exceptions. When the final place is X and p > 0, the row's `from` is written STOCK.
Property: applying the reset rows to the final places gives the preset places for every unit.

## Ticks and dates
A tick records today's date for the current performance. If the current performance is unfinished, has ticks, and that date is before
today, ask "Finish performance N first?" and pause ticking until answered (finish, same performance, or empty the boxes).

## Consumables (only props with p > 0)
remaining = N - number of finished performances.
uses = remaining + (useReh ? R : 0). need = p * uses. buy = max(0, need - s). covers = floor(s / p) (whole performances the stock lasts).
Finishing a performance takes t = min(s, p) from each consumable's stock and records t; reopening it adds t back (capped at 9999).

## Returns
Listed: props with a borrowed-from name, or a return-by date, or status borrowed; not yet marked returned.
Sorted by date (blank dates last), then prop position. days = return date - today in calendar days (negative = overdue); blank date = no days.
daysToOpening = opening - today in calendar days.

## Ticks
Ticks are stored per performance number. A preset tick's id is `p|<prop>|<unit>|<place>`, a move tick `m|<move key>`, a reset tick `r|<prop>|<unit>|<from>><to>`.
"ticked x of y" counts only ids that exist on the current sheet, from the current performance's ticks.

## Removed data (after any change or restore)
Listed first and never cut short: names taken off moves, ticked boxes that left a sheet (every performance), cleared returned marks, and on restore also
finished-performance marks and shows missing from the file. The list stays, and grows, until OK is pressed or the page is reloaded (it is not saved); an item leaves it when it is back.

## Several tabs
Every save raises `rev` in the stored data. Before any write (and on storage, focus and visibility events) the stored text is compared with what this screen was built from.
If it differs the new data is loaded, Undo is dropped, and the pressed action is not applied. Typed boxes are saved only if the other tab did not change them.

## Change report (after adding, moving or deleting a scene, or an intermission change)
Pair moves as above (after carrying names). added = after moves with no partner; removed = before moves with no partner;
retimed = paired moves whose a label, b label or inter differ. dropped = removed moves that had a person.
Flags: identity (type, prop, unit, ref). A QUICK or NOSTRIKE flag on a paired move counts as the same flag under the new key.
The same wording is never listed as both new and cleared.

## Worked example (by hand)
Scenes: 0 "1.1", 1 "1.2" (intermission after), 2 "2.1", 3 "2.2". N = 4, no performance finished, R = 2, useReh = no.
Prop Letter, q = 1, p = 2, s = 3. Entries: scene 0: start L, end R. scene 1: start L, end X. scene 3: start A Maria, end ON.
- Pair (0,1): d = R, w = L: move R -> L, a = 0, b = 1, breaks 1, no intermission, next scene, opposite tables: QUICK.
- Pair (1,3): d = X, p > 0: fresh STOCK -> A Maria, a = 1, b = 3, breaks 2, intermission yes (change after scene 1).
- Last departure ON at scene 3 = S-1: no strike.
- Preset: L. Reset: preset L, final ON: row ON -> L.
- Shopping: remaining 4, need 8, buy 5, covers 1. With useReh: uses 6, need 12, buy 9.

## Output shape (format only, used by the tests to compare two implementations)
compute(show) returns:
- `moves`: in sheet order, each {key, pid, unit, kind: move|strike|fresh|set, from, to, a, b, breaks, inter, quick, who}; from/to are written places as above.
- `flags`: list of {type, pid, unit, ref}; ref = scene id (TWICE), entry id (NOEND, USEDUP), move key (QUICK, NOSTRIKE). Compared as a set.
- `stays`: {pid, unit, a, b, n} (positions of the two scenes, n = scenes between). Compared as a set.
- `unlisted`: {pid, placed, qty} in prop order for every prop where the number of units with an entry (placed) is below the quantity. Shown on To check (only when there are scenes); not a problem, not counted.
- `preset`: {pid, unit, loc}; `reset`: {pid, unit, from, to}; both ordered by prop position then unit (at most one reset row per unit).
- `buy`: {pid, per, stock, uses, need, buy, covers} for props with p > 0, in prop order.
- `remaining`; `counts`: {moves, unassigned, quick, flags}.
returns(show, today): {list: [{pid, due, days}] (days null when blank), toOpening}.
diff(before, after): {added: [after keys], removed: [before keys], retimed: [after keys], dropped: [before keys], flagsNew: ["type|pid|unit|ref"], flagsGone: [before identities]}, all sorted.
carry(before, after): {assign, lost: [{key, who}]}. removeScene(show, id) and fixInter(scenes): notes {t, to}.
For retimed, a and b are compared as scene LABEL (by position), so renumbering positions alone is not a retime; a = -1 compares as blank.
