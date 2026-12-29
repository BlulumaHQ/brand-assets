# Halfway Round: facts for the design team
Web pages read 2026-12-29 through a page-fetch tool. Quotes are as that tool returned them; re-open the page before printing one.

## Customer
A one-person maker of candles, soap jars or jam who sells at markets and prints their own labels. (Our assumption from the brief; no customer interviews were done.)

## The one problem
How big should this jar's label be to wrap right, and which part can be seen from the front?

## What the product does (tested in our app)
- Jars are saved by name. Measure with a tape around, or type the diameter; straight height; space at top and bottom.
- Styles: all the way round (with overlap), almost round (with gap), front panel only.
- Inches (fractions such as 9 7/16) or mm. Switching units only changes what is shown.
- One cut size, label width x height: to 1/16 in in inches mode, to 0.1 mm in mm mode. Sheet count, test strip, picture check and preview use it. Height always rounds down; all-round width rounds up (never shorter than around plus overlap); gap and front widths round down. The two unit modes can give different sheet counts.
- How much of the label shows from straight on; a middle zone where the glass is turned 45 degrees or less; where the seam or gap is.
- Labels per US Letter or A4 sheet, upright or sideways, with your margin and gap.
- Your PNG, JPG or SVG wrapped on a turnable jar preview; shape and dpi check. The picture is not uploaded.
- Prints an actual-size test strip with a 1 in and a 50 mm check bar, in parts with join lines if longer than the page. In a headless Chromium PDF the label and bars measured within 0.3 mm (three cases); real printers not tested.
- Optional top and bottom measurements: if they differ by more than 1/16 in (1.6 mm), no size is given.
- Export / import of jar sizes, undo (including adding or removing a picture), saved only in this browser. No account.

## Name and name check (2026-12-29)
Name: Halfway Round (first candidate). Slug: halfway-round.
Searched (web search only): "Halfway Round" app OR label OR company; "Halfway Round" labels OR jar OR candle shop / App Store / Google Play / Facebook; "Halfway Round" company studio shop Facebook; "Halfway" jar labels app OR "Round" label maker app.
Nearest found: "Halfway App" on the Apple App Store (https://apps.apple.com/pl/app/halfway-app/id6744035312; page not opened, category not confirmed). No label, jar or packaging product called Halfway Round appeared.
Not checked: App Store / Google Play / Facebook searched directly, domains, trademark registers. A search of the single word "Round" + company was not done on its own.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| Avery Design & Print (jar label maker) | https://www.avery.com/software/design-and-print/jar-label-maker/ | "Free Jar Label Maker" (page title); blanks and printing are sold | The page showed no sizing guidance. User complaints: not found | 2026-12-29 |
| OnlineLabels size guide + printable ruler | https://www.onlinelabels.com/OL1575.htm | Label sheets "From $6.16 / 10 sheets" (OL177) | You wrap a ruler and add overlap yourself. Complaints: not found | 2026-12-29 |
| Pacdora candle label mockup | https://www.pacdora.com/tools/candle-label-mockup | Says "at no cost"; paid editing features, price not shown | A mockup tool; the page did not mention sizing from your jar measurements. Complaints: none on page | 2026-12-29 |
| customproductpackaging jar size article | https://www.customproductpackaging.com/blog/jar-label-size-calculator | None shown | Titled calculator, but the fetch tool found manual formulas only | 2026-12-29 |
| Maker Label Studio | https://maker-label-studio.vercel.app/guides/candle-warning-label-size/ | "Free, private, runs in your browser." | The one tool seen there makes warning panels, not jar sizes | 2026-12-29 |

No user complaint about label sizing was found in the pages opened. Do not write one.

## Copy / Avoid / Different
Copy: print-a-ruler-at-actual-size check, and free, in-browser use.
Avoid: a full design editor, templates, selling label stock, legal warning text.
Different: from your jar's measurements it gives the size, what shows from the front, your art on the curve, and a true-size strip on one page. We have not verified that no competitor does this.

## Facts usable in posts and site
- OnlineLabels: "Using a measuring device that bends, curves, and wraps with your object will make finding the exact size much easier." https://www.onlinelabels.com/OL1575.htm
- Avery: "Wrap the paper around your product and mark where you want the label's edges to be." https://www.avery.com/help/article/choosing-the-correct-label-size (stored copy of 2026-10-16)
- A packaging article: "there is no standard set for a jar label size" https://www.customproductpackaging.com/blog/jar-label-size-calculator
- Geometry: the front half of a round jar is half the distance around, and it looks as wide as the diameter. (Tested in our app; flat view from far away.)

## Things we must not claim
- That a label complies with any law (ingredients, warnings, type size, weights).
- That it works on tapered, curved, square or oval containers.
- That prints are exact on every printer, or that the preview matches colour or material.
- Any user, customer, review, time or money saved, or that it is the only or first tool.
- That it designs labels, orders labels, or syncs between devices. No price has been decided.

## Limits
- Straight-sided round jars only. The front view ignores camera distance.
- Picture is stretched to the label; dpi is not checked for SVG; photos inside SVG are not checked.
- Very tall labels get no test strip. Sheet count does not know your printer's unprintable edge.
- Export does not include pictures. Large pictures may not be saved between visits.
- Undo is lost on reload and when another tab changes the data. 200 jars at most.
- Not tested on real phones, Safari, or a real printer. English only.
