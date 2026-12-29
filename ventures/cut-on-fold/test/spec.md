# Cut on Fold: rules (written before the app)

## Evidence for link shapes (read 2026-12-29)
- Template link: one real example on https://education.apple.com/resource/250011997 : path /design/DAFxGK-pV1g/<22 chars>/view, utm_source=publishsharelink, utm_medium=link, mode=preview. Canva's help (https://www.canva.com/en_gb/help/share-template-link/) says how to make one but gives no URL shape.
- View links: https://www.medialibrary.nd.gov/assetbank-nd/assetfile/113909.pdf (/view, utm_source=sharebutton) and https://joesandbox.com/analysis/1671116/0/html (/view, utm_source=uniquelinks).
- Edit links: https://accessdrop.app/guides/canva-template-link-not-working-for-customers and https://listingresearchos.com/guides/canva-you-dont-have-permission-to-access-this-template-fix/ (address ends /edit).
- Short links: https://www.canva.com/help/create-and-manage-short-links/ : canva.link/xxx may point to a design, view link, template link, comment, page or folder; some regions use another domain.
- Anything not evidenced above (/template/, /watch, /remix, brand templates, m.canva.com, canva.site, new parameters) is "unclear".

## Cleaning one pasted value: clean(raw) -> url
1. Delete U+200B, U+200C, U+200D, U+2060, U+FEFF anywhere. Trim whitespace.
2. Repeat until no change: strip leading < ( [ { " ' * | ` ~ curly quotes and CJK opening brackets; cut everything from the first CJK / full-width punctuation or bracket, curly quote, dash (en, em, bar), full-width | or * (if not at position 0); after "?mode=preview" or "&mode=preview" cut anything that does not start with a letter, digit, % & # / … or ".."; strip one trailing , ; : ! ? " ' > * | ` ~, an unmatched ) ] }, a single ".", or any non-ASCII punctuation, symbol (emoji) or mark except "…". trailing # & % / right after mode=preview are dropped; "-" and "_" are kept elsewhere because a Canva token can end with them.
3. Empty stays empty. If it starts http:// or https:// (any case) the scheme becomes https://. Else if it starts with letters followed by ":" and then not a digit (mailto:, htps:) it is left alone. Else remove leading slashes and prefix https://.
4. In an https URL the host (up to first / \ ? #) is lowercased for ASCII letters A-Z only. Nothing else changes.

## Verdict: first rule that matches
1. empty -> broken
1a. EDIT, checked before everything else: percent-decode %XX (as UTF-8) until no change, then both as is and after NFKC: drop whitespace and format characters, "\" -> "/", lowercase. If the result contains "canva.com" and has a "/", any non-alphanumerics, then "edit" not followed by a-z or 0-9, or any segment below /design/ that starts with "edit" (so editInvite too) -> edit. This covers wrapped and redirect links. Never tickable.
2. contains "…" or "..." -> broken (cut off)
3. contains whitespace, a control character or "\" -> broken
4. not https:// after cleaning -> broken
5. authority (up to first / ? #) contains "@" -> notcanva
6. host = authority without :port. Empty, no dot, starts/ends with "-" or has empty label other than one final dot -> broken. Any non-ASCII or character outside a-z 0-9 . - -> notcanva
7. host without final dot is canva.link or www.canva.link -> short if the path has something after "/", else broken. Known shorteners (bit.ly tinyurl.com t.co rb.gy cutt.ly shorturl.at is.gd goo.gl ow.ly buff.ly rebrand.ly t.ly surl.li, with or without www.) -> short
8. host is canva.site or ends .canva.site -> unclear
9. host is not canva.com and does not end .canva.com -> notcanva
10. (edit is decided at 1a)
11. port present, final dot, or host not canva.com / www.canva.com -> unclear
12. path = up to first ? or #. If path contains "%" , "//", "/./" or "/../" -> unclear
13. path is "" or "/" -> broken (not a design)
14. path starts /design (exactly, then "/" or end): parts after "design" (one final slash ignored): id, token, action. Fewer than 3 parts: broken. id shorter than 11 or token shorter than 22: broken. More than 3 parts, id not D + 10 of [A-Za-z0-9_-], token not exactly 22 of [A-Za-z0-9_-] -> unclear
15. action is not exactly "view" -> unclear
16. query (between ? and #, split on &, name=value, not decoded): names mode and utm_source.
    mode appears once = "preview" AND utm_source once = "publishsharelink" -> template
    no mode AND (no utm_source, or once = sharebutton or uniquelinks) -> view
    otherwise -> unclear
17. every other Canva path -> unclear

## Duplicates
Key: if the host is canva.com or *.canva.com and the URL contains /design/<id> -> "d:"+id (up to next / ? #); else "u:"+url. Empty url has no key. Every member of a group of 2 or more is flagged, with the 1-based position of the first other member.

## Gate (per link)
- edit, notcanva, broken: blocked. No override.
- view, unclear, short, or duplicate (on any verdict, including template): needs a tick "I opened it in a private window and checked". The tick stores sig = url + "|" + verdict + "|" + (dup?1:0) and the local date. It counts only while sig still matches.
- template and not duplicate: ok.
PDF allowed only if: at least 1 link; no blocked; no unticked; shop and product name not blank; not (sample links mixed with real ones); no untouched sample shop/product name when every link is real.
A blank link name prints as "Template N". Canva Pro: unset prints nothing (screen says "not set"), yes "Needs Canva Pro", no "No Canva Pro needed".

## Lengths
Counted in code points: names 120, note 200, shop/product 120, contact 200, steps 1500, URL 2000. 200 links max. Extra is cut with a visible message; over-long URL is refused.

## PDF
Pages are pictures (JPEG, 2.5x) with a link annotation over each button. The annotation URI is the cleaned URL; non-ASCII characters are percent-encoded as UTF-8, everything else unchanged. Sizes: Letter 612x792, A4 595.28x841.89 pt. Etsy limit used for the warning: 20,000,000 bytes (help article says 20MB per file, 5 files).

## Dates
Only the tick date and export date: local calendar date YYYY-MM-DD from getFullYear/getMonth/getDate. Imported dates must be real dates in 2000-2100.

## Added after review round 1
- A pasted token is also split before a second http(s):// that follows 、 。 ， ； | ） 」 】.
- Saved data is cleaned again on load. Before the PDF is built every address is cleaned and classified once more.
- Ticks in an imported file never count: they are stored with sig "" and shown as "Checked on another device on <date>".

## Added after review round 2
- unwrap: decode %XX, %uXXXX and the HTML entities &#n; &#xh; &amp; &nbsp; &sol; &colon; &period; &quest; &num; until no change. Used by the URL edit rule (1a) and the text rule.
- Text rule (every typed field printed in the PDF: shop, product, steps, contact, link name, link note): edit link if any whitespace-separated word passes rule 1a, or, after removing all whitespace and format characters (plain and NFKC), "canva.com/design/" is followed by at most two segments (id, token) and then a segment starting "edit". Any hit blocks the PDF and names the field. Checked again when the PDF is made.
- A pasted line that reads as an edit link only when spaces are removed ("/ed it") becomes one edit-link entry. A paste that reads as one only across lines is refused.
- Cleaning also removes trailing &nbsp; (and &#160;), non-ASCII text glued after /view, after utm_source=<known value> or after a canva.link code, and a last "&<non-ASCII>" after mode=preview.
- Verdict change: non-ASCII left in a Canva design path or short link, or anywhere after the host of a view-only / cannot-tell canva.com link -> broken. (A template link may keep non-ASCII in an extra query value; canva.site is exempt.)
- "I checked it" counts only if the verdict shown on the card still matches the saved address; if the address was just changed the click saves it, updates the verdict and records nothing. "Open link" opens the address currently in the box.
