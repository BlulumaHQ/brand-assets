# Who Made the Creak: spec

## Sources (read before writing; quotes are in ../facts.md)
CC legal code BY 4.0, BY-NC 4.0, BY-NC 3.0, CC0 1.0, Sampling+ 1.0; CC BY 3.0 deed; CC FAQ; CC "reusing content" page (TASL); Freesound FAQ.

## Data
Up to 5 projects: name (1-80), sold = yes | no | unsure (sold or has ads), thankCC0 (default on).
Changing sold applies at once; the name is saved with the button. Up to 300 sounds of your own per project (untouched examples are dropped if they would not fit). All text is one line: control characters and runs of whitespace become one space, then trim.
title 200, author 100, url 500, changes 300, file 120, licName 100 (only "other"), credit checkbox (only "other"), date optional (real date, year 2000-2100, not after local today when typed).
A sound needs at least one of title, url, file to be saved.
url: `^https?://host(:port)?([/?#]...)?`, no whitespace, no user@, port <= 65535, host without `<>"\^\`{|}%[]@:`.

## License keys
cc0, by4, by3, bync4, bync3, sp (Sampling+ 1.0), own, other (bought / other), unk (I don't know yet).

## Status (one per sound; priority Missing > Check > Ready)
Missing info:
- unk: missing ["license"].
- by4, by3, bync4, bync3, sp: any empty of title, author, source URL.
- other: license name; plus title, author, source URL if "needs credit" is ticked.
- cc0, own: nothing is required.
Check before you sell:
- bync4 / bync3 with sold=yes: "Non-commercial license, but you marked this game as sold or having ads."
- bync4 / bync3 with sold=unsure: different wording ("you have not decided").
- sp: always (advertising and promotional uses are excluded; read the terms yourself).
NC with sold=no is Ready with a note. NC note still shows on a Missing sound.

## Listing
- Missing: not listed; counted and named above the output on screen.
- own: not listed. other without "needs credit": not listed.
- cc0: listed only if thankCC0 is on and author is filled; thankCC0 on but no author: counted and named on screen.
- Check sounds that are complete ARE listed, with a warning above the output.
- Listed title falls back to the file name, then "(untitled)" (only possible for CC0).

## Sort (tie rules)
key(s) = NFD, combining marks removed, lower case; compare by UTF-16 code units.
Order by key(author), then key(title as listed), then author, then title, then the order added.

## Output
Short: `"Title" by Author — LicenseName` plus ` (modified)` when changes is filled.
CREDITS.txt: `Sound credits: <game>`, blank, then per sound `"Title" by Author` / `Source: url` (if any) / `License: Name — licenseURL` (no URL for other) / `Changes: text` (if any); blank line between sounds. Ends with a newline.
CREDITS.md: same content, `# Sound credits: <game>`, each sound a block of lines ending in two-space hard breaks. Every ASCII punctuation character in user text is backslash-escaped. Source URL is `<url>` with `<` `>` percent-encoded.
License URLs: the canonical creativecommons.org deed URL for each key.

## Duplicates (within one project; only reported, never removed)
URL key: scheme dropped, host lower-cased, leading "www." dropped, default port (80 http, 443 https) dropped, "#..." dropped, trailing slashes of the path dropped. Path and query stay case-sensitive.
File key: lower-cased file name.

## Bulk paste (CSV: title,author,url,license,changes,file)
BOM removed. LF, CRLF, CR. Quoted fields with "" and embedded commas or newlines (newlines become a space). Spaces around a quoted field are allowed. A quote inside an unquoted field is literal.
Errors (that row is skipped, line = where the row starts): quote never closed; text after a closing quote; more than 6 non-empty columns; field too long; bad URL; none of title/url/file; over 300 sounds.
Blank rows skipped. Header row: first row whose first cell is "title" and second is "author" or "url"; it must list the columns in order, otherwise nothing is imported.
Fewer than 6 cells: the rest are empty. Preview first, then import.

## License text mapping (lower case, dashes unified, spaces collapsed). No version is ever guessed.
- cc0: cc0, cc0 1.0, cc-0, cc zero, creative commons 0, creative commons zero, cc0 1.0 universal
- by4: cc by 4.0, cc-by 4.0, cc-by-4.0, cc by-4.0, attribution 4.0, attribution 4.0 international, creative commons attribution 4.0, creative commons attribution 4.0 international
- by3: the same with 3.0, plus "attribution 3.0 unported"
- bync4: cc by-nc 4.0, cc-by-nc 4.0, cc-by-nc-4.0, cc by nc 4.0, attribution noncommercial 4.0, attribution-noncommercial 4.0, attribution noncommercial 4.0 international, attribution-noncommercial 4.0 international, creative commons attribution-noncommercial 4.0 international
- bync3: the same with 3.0, plus "... 3.0 unported"
- sp: sampling+ 1.0, sampling plus 1.0, cc sampling+ 1.0
- own: my own recording, own recording, own
- unk: empty, i don't know yet, i don't know, unknown
- other: `other: <license name>`
- URLs: creativecommons.org/{publicdomain/zero/1.0, licenses/by/4.0, licenses/by/3.0, licenses/by-nc/4.0, licenses/by-nc/3.0, licenses/sampling+/1.0}, http or https, optional www, optional deed/legalcode(.xx) and slash. Country ports (/3.0/us/) do not match.
- Anything else: unk, with the reason shown ("Attribution" without a version is named as such).

## Examples
Five example sounds in one example project. When a project has any of your own sounds, its examples are not counted, listed or compared.
Adding, importing or editing into an untouched example project makes it yours: name "My game", sold "unsure".
"Clear example data" removes untouched examples only.

## Saving
localStorage key who-made-the-creak:v1. Unreadable data is never overwritten without a choice. Another tab's change is loaded and undo history is dropped. JSON import validates everything, confirms, and can be undone.
