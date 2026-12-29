# Which Warm: facts for the design team
All web pages read 2026-12-29 through a page-fetch tool (some returned a stored copy). Quotes are as that tool returned them; re-open the page before printing one.

## Customer
A wedding or portrait photographer with a folder full of "Warm v2 FINAL" and "Warm v2 FINAL 2" presets. (Our assumption from the brief; no customer interviews were done.)

## The one problem
What is actually different between two .xmp presets, which are the same, and does either one have exposure or white balance written in it?

## What the product does (tested in our app with preset files we wrote)
- Choose or drag several .xmp files. They are read in the browser, not uploaded or changed.
- Groups presets whose settings are identical, ignoring labels (names, group, cluster, UUID, description, copyright, contact, dates), and says which fields it ignored.
- Labels profile files (PresetType Look) and does not count them as presets. Mask ID numbers are ignored when matching.
- Lists near pairs (1 to 3 differences).
- Side by side: plain setting names, both values, the difference for numbers; identical ones folded; a missing setting says "not written in this file", with a "may" or "set by" reason when a mode in the file (white balance mode, Auto Tone, old process fields, black and white, crop, lens profile, profile) could change it.
- Per preset: which areas the file contains, with "File writes exposure / white balance" flags or a "may" reason; unrecognised settings listed by raw name.
- Attribute style and element style, "+10" and "10", "0.50" and "0.5" count as the same.
- Export CSV and text with the user's own "keep" ticks. It deletes no files.
- Old-process settings are named "(old process)". Only sets of two or more files get a group number (same on screen, CSV and text).
- The text export lists the closest 200 near pairs and says how many are left out. Asks before removing Keep ticks made on sample presets.
- Parsed settings saved in the browser; JSON backup and restore; Undo.
- Refuses with a reason: .lrtemplate, .dng presets, .cube, photo sidecar .xmp, broken XML, DOCTYPE/ENTITY.

## Name and name check (2026-12-29)
Name: Which Warm (first candidate). Slug: which-warm.
Searched (web search only): "Which Warm" app OR software OR photography presets; "Warm Final Two" OR "Which Warm" company OR "App Store" OR Facebook; "Which Warm" Google Play OR Facebook page OR company OR brand.
Nearest found: preset packs and apps with "warm" in the title, such as "WARM CINEMATIC MOBILE LR PRESETS" (https://creativemarket.com/lightroommobile/5833656-WARM-CINEMATIC-MOBILE-LR-PRESETS), and unrelated apps (Warm Faces, Warmee). No product called Which Warm appeared.
Not checked: searching inside the App Store, Google Play or Facebook, domains, trademark registers; "which" plus category on its own.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| Pixel Peeper Lightroom Preset Viewer | https://pixelpeeper.com/lightroom-preset-viewer | "Free, no signup required." | Page describes one preset at a time; no side-by-side described | 2026-12-29 |
| LrDevSettingsCompare (Lightroom plugin) | https://lidiplu.sourceforge.net/ | Not stated | Compares photos, not preset files: "Choose exactly one or two photos." and "A comparison between a photo and a reference preset is not possible out of the box." | 2026-12-29 |
| Fix Presets (John R. Ellis, plugin) | https://johnrellis.com/?p=1401 | Free | Organises presets into groups; comparing values is not described. Lightroom Classic only | 2026-12-29 |
| Opening the .xmp in a text editor | https://community.adobe.com/t5/lightroom-classic-discussions/seeing-which-dev-parameters-a-dev-preset-modifies/m-p/13427892 | Free | Manual, one file at a time | 2026-12-29 |

## Copy / Avoid / Different
Copy: drop a file, see every setting, no sign-up.
Avoid: predicting the look, converting or editing presets, asking for uploads.
Different: many files at once, groups the identical ones, shows only what differs, says what is absent. We have not verified that no other tool does this.

## Facts usable in posts and site
- A forum user wrote: "I've a bunch of dev presets but I'm struggling to figure out how to see which parameters the preset will set on a photo" https://community.adobe.com/t5/lightroom-classic-discussions/seeing-which-dev-parameters-a-dev-preset-modifies/m-p/13427892
- Another, 2023: "Moving or removing a few thousand presets piece by piece is really really tedious and stupid..." https://community.adobe.com/feature-requests-681/p-preset-manager-needed-661298 (about organising, not comparing)
- Another, 2021: "I have hundreds of Presets spread across multiple Groups." Same URL.
- An answer in the first thread says a preset is a text file and what is absent was not included (our paraphrase). First URL.
- "Same settings", "only what differs", "not uploaded": tested in our app.

## Things we must not claim
- That two presets will make a photo look the same, or that "identical settings" is a visual test.
- Any affiliation with or endorsement by Adobe; do not put Adobe product names in our product name.
- That it deletes, moves, renames, converts or edits presets.
- That it reads every preset ever made, or that it was tested on real commercial or real exported presets (it was not).
- Any user, review, time saved or price (none decided).

## Style
The app is neutral on purpose; design comes later.

## Limits
- Not checked inside Lightroom. The page says so and tells people to try a preset on a copy first.
- "May" notes are cautious rules, not confirmed behaviour.
- .xmp only; up to 500 presets, 2 MB each.
- Structure built from public documentation and our own test files; not yet checked against real exported presets.
- Recognition of settings is by name; newer settings show as "Not recognised".
- A difference inside a curve or mask list counts as one item.
- Difference amounts are plain subtraction of the written numbers.
- One browser on one device; Undo is lost on reload or when another tab changes the data.
- Remembers parsed settings, not the original files.
