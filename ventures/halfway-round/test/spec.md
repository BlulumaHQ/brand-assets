# Halfway Round: rules (written before the code)

## Units and input
- Every length is stored as an integer count of u = 0.0001 mm. 1 in = 254000 u, 1/16 in = 15875 u. Parse: round half up.
- Switching in/mm only changes what is shown; the stored integer is never rewritten from shown text. A field is parsed only when the user edits it.
- Accepted: inch mode "9", "9.4375", ".5", "7/16", "9 7/16", "9-7/16"; mm mode plain decimals only. Fraction part: numerator < denominator when a whole number precedes it; denominator 1..64.
- Empty = "not filled" (never 0). Negative, text, comma, over 100 in (2540 mm) = error next to the field. 0 is allowed only for top, bottom, overlap, margin, space.

## Jar
- mode "c": around = C. mode "d": C = pi * d. r = C / 2pi. C must be 0.5..60 in.
- height = straight part (>0, <=40 in). top, bottom >= 0. H = height - top - bottom; H <= 0 is an error.
- full: W = C + overlap, 0 <= overlap <= C/2. gap: W = C - gap, 0 < gap < C. front: W = arc, 0 < arc <= C.
- One shape only: straight sides. Not for tapered or curved jars (measure around at top and bottom of the label area; more than 1/16 in (1.6 mm) apart = does not fit).
- Optional "around the top" and "around the bottom" (across, in diameter mode). If either is filled, compare every filled value among these two and the main measure as distances around; largest minus smallest > 16000 u (1.6 mm, so exactly 1/16 in passes) = no size. Neither filled = the written warning only. Text that cannot be read = no size.

## Cut size (one size for the whole page)
- cut = the rounded size: inches mode to 1/16 in, mm mode to 0.1 mm. Width: all the way round rounds UP, gap and front round DOWN. Height always rounds DOWN.
- The big size, sheet count, strip and print, dpi, shape check, "Make art", preview, seen/zone lengths and seam angle all use the cut size. The sheet line names it. The unrounded size appears only after "Exact before rounding:".
- mm mode also shows the 1/16 in figures "for an inch ruler only" and says the page uses the mm size; the two units can give different counts.
- Computed lengths on screen round down (in: 4 places, mm: 1 place), so a part is never shown larger than its whole. Typed lengths (read-back, overlap, gap) round to nearest (in: 4, mm: 2).
- A cut size of 0 = too small: no count, strip, preview or dpi.

## Front view (flat jar seen from far away, label centred on the front)
- half angle a = (min(W, C)/2) / r. Looks wide: 2r sin(min(a, 90 deg)). Label length on the front half: min(W, C/2).
- Easy-to-read zone = surface turned at most 45 degrees away from you: label length min(W, C/4), looks 2r sin(min(a, 45 deg)) wide. Put important words in that middle length.
- Seam: full = centre of the back, ends overlap by `overlap` (the back centre is overlap/2 in from each end). gap = centre of the back. front = each end at W/C*180 degrees from the front.
- Preview column at offset x from the axis shows the surface angle asin(x/r) + turn (wrapped to -180..180). A point s along the label from its middle appears at x = r sin(s/r). Where ends overlap, the right end lies on top.

## Sheet
- Letter 215.9 x 279.4 mm, A4 210 x 297 mm. Same margin all sides, one gap between labels.
- count(w,h) = floor((PW-2m+gap)/(w+gap)) * floor((PH-2m+gap)/(h+gap)), 0 for a direction that does not fit. Tolerance 0.001 u.
- Upright = width across the page; sideways = turned 90 degrees. Take the larger; equal = upright. Uses the cut size.

## Image
- PNG/JPG: stretch = ((iw/ih) / (W/H) - 1) * 100 percent; |stretch| <= 2 = "shape matches".
- dpi = floor(min(iw / (W in inches), ih / (H in inches))). >=300 sharp, 200..299 may look a little soft, <200 likely blurry.
- Mismatch text gives width/height of the picture and of the label (2 decimals; 3 significant digits below 1).
- SVG size: width and height if both are absolute (px, none, mm, cm, in, pt, pc, em = 16 px; CSS 96 px per in), otherwise the viewBox. %, other units, zero or negative with no viewBox = refused. The same size drives shape check, preview and strip.
- Adding, replacing or removing a picture is one undo step and ends the sample mark, like any change to the jar (paper, margin, gap and units do not).
- SVG: shape checked from that size; no dpi (vector; pictures inside it are not checked). Loaded only through <img>.
- The preview and test strip stretch the image to the label size.

## Test strip
- Printed at true size in mm. Page margin = max(sheet margin, 5 mm). Usable length L = page width - 2*margin. J = 10 mm join.
- W <= L: 1 part. Else parts = ceil((W-J)/(L-J)); part k (from 0) covers k(L-J) .. min(W, k(L-J)+L). Parts after the first have a dashed join line at J: lay the previous part's end on it.
- H > page height - 2*margin - 45 mm (room for the rulers and notes): no strip, say why.
- A 1 in and a 50 mm check bar print on the first page.

## Saving
- Keys halfway-round.v1 (settings, jars) and halfway-round.img.<jar id>. Image too big: say so, settings still save.
- Damaged save = text that is not JSON, or any structure that fails the same check used for import (version other than 1, rev not a whole number >= 0, unknown unit or paper, jars not a list, a jar with missing or wrong-type fields). Never overwritten until "Start fresh", also when it appears while the page is open. "Start fresh" saves what is on screen; the damaged text stays downloadable (key halfway-round.damaged; if storage is full, only until reload).
- A page margin that cannot be read: no strip, and the note says to fix it.
- rev counter; a tab with an older rev reloads instead of saving. Undo keeps 40 steps; typing in one field until you leave it is one step. Pictures of deleted jars are removed at the next load.
- Add, delete, clear sample, import-replace: the same button is ignored for 1200 ms after use Replace only needs 400 ms after the question appears; an earlier press says to press again.
- This app has no dates in any rule.
