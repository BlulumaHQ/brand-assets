# Offstage Left: calculation spec

## Inputs
- Show: title; opening date (Y-M-D, 2000-2100); performances N (1-500); rehearsals left R (0-500); `useReh` (count rehearsals in the shopping list, yes/no);
  ordered scene list, each with a fixed id, a label and `inter` (intermission AFTER this scene; ignored on the last scene).
- Prop: fixed id, name, quantity q (1-99), note, status (find, borrowed, bought, made, ready), borrowed-from, return-by date (may be blank),
  returned (yes/no), used per performance p (0-99, 0 = not a consumable), stock on hand s (0-9999), and a list of entries.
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

## Moves
Places: L, R, ON, A(name), OFF (off stage, either side), STOCK (a new one from the cupboard).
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
  home = the first start if it is L or R, else OFF.

## Move identity and assignment
key = `I|<arrival entry id>` for I; `S|<departing entry id>|<to>` for strike; `F|<arrival entry id>|<to>` for fresh;
`M|<arrival entry id>|<from>><to>` otherwise. Places are written L, R, ON, OFF, STOCK, or A:<normalised name>.
The assigned person is `assign[key]` (blank = nobody). A reorder that changes a move's from or to gives it a new key, so a name never
silently attaches to a different move; if the old move comes back, so does the name.

## Sheet order
Moves sort by: a, then from (L, R, ON, A, OFF, STOCK), then b, then prop position in the list, then unit.
The running sheet groups by a ("Waiting off stage" for a = -1, otherwise "After <scene a>").

## Top of show (preset)
One line per tracked unit: place = first start, except ON with first scene not 0, which is OFF ("waits off stage"). Ordered by prop position, then unit.

## Reset after the show
open = preset place. close = departure of the last used scene, except: if a strike move exists, close = its `to`.
- close = U: row "end not decided" (U -> open).
- close = X: row STOCK -> open if p > 0; row X -> open ("used up, replace") if p = 0.
- open = OFF: close L, R or OFF need nothing; close ON -> row ON -> OFF; close A(x) -> row A(x) -> OFF.
- otherwise: nothing if close = open, else row close -> open.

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

## Change report (after adding, moving or deleting a scene, or an intermission change)
Compare before and after: moves added = keys in after only; removed = keys in before only; retimed = same key, different a label, b label or inter.
namesDropped = removed moves that had a person. flags added / cleared by identity (type, prop, unit, scene or move key).
NOSTRIKE and QUICK are identified by move key.

## Worked example (by hand)
Scenes: 0 "1.1", 1 "1.2" (intermission after), 2 "2.1", 3 "2.2". N = 4, no performance finished, R = 2, useReh = no.
Prop Letter, q = 1, p = 2, s = 3. Entries: scene 0: start L, end R. scene 1: start L, end X. scene 3: start A Maria, end ON.
- Pair (0,1): d = R, w = L: move R -> L, a = 0, b = 1, breaks 1, no intermission, next scene, opposite tables: QUICK.
- Pair (1,3): d = X, p > 0: fresh STOCK -> A Maria, a = 1, b = 3, breaks 2, intermission yes (change after scene 1).
- Last departure ON at scene 3 = S-1: no strike.
- Preset: L. Reset: open L, close ON: row ON -> L.
- Shopping: remaining 4, need 8, buy 5, covers 1. With useReh: uses 6, need 12, buy 9.

## Output shape (format only, used by the tests to compare two implementations)
compute(show) returns:
- `moves`: in sheet order, each {key, pid, unit, kind: move|strike|fresh|set, from, to, a, b, breaks, inter, quick, who}; from/to are written places as above.
- `flags`: list of {type, pid, unit, ref}; ref = scene id (TWICE), entry id (NOEND, USEDUP), move key (QUICK, NOSTRIKE). Compared as a set.
- `stays`: {pid, unit, a, b, n} (positions of the two scenes, n = scenes between). Compared as a set.
- `preset`: {pid, unit, loc}; `reset`: {pid, unit, from, to}; both ordered by prop position then unit (at most one reset row per unit).
- `buy`: {pid, per, stock, uses, need, buy, covers} for props with p > 0, in prop order.
- `remaining`; `counts`: {moves, unassigned, quick, flags}.
returns(show, today): {list: [{pid, due, days}] (days null when blank), toOpening}.
diff(before, after): {added: [keys], removed: [keys], retimed: [keys], dropped: [keys], flagsNew: ["type|pid|unit|ref"], flagsGone: [...]}, all sorted.
For retimed, a and b are compared as scene LABEL (by position), so renumbering positions alone is not a retime; a = -1 compares as blank.
