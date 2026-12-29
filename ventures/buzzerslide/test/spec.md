# Buzzerslide: calculation rules (written before the app)

## 1. Words
The script of one slide is cut at whitespace. Inside such a token, every Chinese character (Han) and every
Japanese kana is its own piece, and a dash (— – ― or "--") ends the piece before it. A piece is what gets
highlighted. Each piece is worth 0 or more **spoken words**, counted after NFKC normalisation (full-width = ASCII).
Punctuation around a piece is ignored: leading characters other than letters, digits and $€£¥~+-&=%#@, and
trailing characters other than letters, digits, %+&=$€£¥. Then, first match wins:

| case | rule | example |
|---|---|---|
| nothing left, emoji, punctuation only | 0 | 🚀 = 0, ... = 0 |
| & + = % @ or a currency sign alone | 1 | & = 1 |
| web address or email (http://, https://, www., name@host.tld, or host ending .com .io .co .ai .org .net .app .dev .so .me .xyz .edu .gov .ca .uk, with optional /path) | protocol, ?query and #part are not said; every name, ".", "/" and "@" is 1 | acme.com = 3, acme.com/pricing = 5 |
| dotted initials | 1 per letter | U.S. = 2, e.g. = 2 |
| number (below) | spoken English length | $1.2M = 5 |
| anything else | split at - / : _ \| \ ; ! ? … ( ) [ ] " “ ” and at . , not followed or not preceded by a digit; each part is a number (below) or else: each run of digits is read as a number and each run containing a letter is 1; a part that is only "&" is 1 | don't = 1, state-of-the-art = 4, B2B = 3, 24/7 = 3, AT&T = 1, CEO = 1 |

Chinese: each character is 1 word, punctuation 0. Korean is counted by spaces. Everything typed is treated as
spoken, including notes in brackets. Slide titles are never spoken or counted.

### Numbers
Form: [~ + -] [$€£¥] [~ + -] digits (commas allowed every 3) [.digits] [k m b bn t x] [st nd rd th s] [%] [+]
- Whole number: English cardinal without "and"; "twenty one" is 2 words. 7 = 1, 21 = 2, 100 = 2, 250 = 3, 1,500 = 4.
- Over 12 digits, or a leading 0 before other digits: 1 word per digit.
- A plain 4-digit number 1900-2099 (no comma, sign, currency, decimals, suffix, %) is read as a year:
  2000-2009 as a cardinal (two thousand five = 3); otherwise the two halves (twenty twenty six = 3,
  nineteen hundred = 2, nineteen oh five = 3).
- Decimals: "point" + one word per digit. Sign (~ about, - minus, + plus) 1, suffix letter 1, currency 1, % 1,
  trailing + 1. st/nd/rd/th/s add nothing.
- Currency with exactly 2 decimals and no suffix: whole + "dollars" + (cents > 0: cents + "cents"). $4.99 = 5.
  A sign in front still adds 1 and a trailing % or + still adds 1.

## 2. Splitting a pasted script into slides
- A header line starts with `Slide <digits>` (any case) followed by: a colon (ASCII or full-width), "." then a space
  or line end, a spaced dash (`Slide 1 - Intro`), or nothing. It may be a Markdown heading (`## Slide 1`, then no
  separator is needed) or bold (`**Slide 1:**`, `**Slide 1: Intro**`). "Slide 1 shows…", "Slide 1.5", "Slide 1-3"
  and "Slide 1" in the middle of a line are speech. A divider line is 3 or more hyphens.
- If any header or divider exists, only those split; blank lines stay inside a slide. Otherwise blank lines split.
- Header numbers are ignored; order of appearance is the order. Text before the first header is its own slide.
- An empty section is dropped, except one introduced by a header (kept: a slide with no words).
- Text left on a header line:
  - Markdown heading or whole line bold: always a title (not spoken, cut to 80 characters).
  - After a colon (`Slide 3:`, `**Slide 3:**`): spoken, unless the box "That text is a title" is ticked.
  - After "." or a dash: a title, unless it is over 80 characters or ends with . ! ? 。！？… (then spoken).

## 3. Settings (stored as typed)
| field | accepts | blank means |
|---|---|---|
| limit minutes | whole 0-120 | with seconds filled: 0 minutes |
| limit seconds | whole 0-59; 0-7200 when minutes is blank | with minutes filled: 0 seconds |
| both limit boxes | total 1-7200 s | "Time limit not set": totals shown, no cut-off, no cuts |
| words a minute | whole 40-400 | not set: word counts only |
| pause per slide change | 0-60 s, one decimal | error: type 0 for none |
| buffer | 0-600 s, one decimal, shorter than the limit | error: type 0 for none |
| demo/video on a slide | 0-3600 s, one decimal | this slide has no demo |
- Minutes over 20 with seconds blank or 0 is doubtful (90 could mean 90 seconds): the app asks "minutes or seconds?"
  and shows no cut-off until answered. The answer is remembered for that number until the minutes box is edited.
- Headline order: no slides; any invalid field; the minutes/seconds question; pace not set; limit not set; answer.
- Spare or over time above 60.0 s is shown as m:ss.s, otherwise as seconds.
- The limit is echoed as "= 1 min 30 s". Any invalid field: no times at all, message beside the field.

## 4. Which slides are counted
A slide is the user's own when the user added or pasted it, or edited the title, text or demo of a sample slide
("Must say" and moving are not edits: the slide still counts as sample). "Clear sample data" keeps every sample
slide the user ticked/unticked "Must say" on or moved with Move up/down (the one pressed, not the neighbour it
swapped with); it becomes the user's own. The sample bar says how many will be kept. Untouched ones are removed. If any own slide has words or a demo, sample slides are not counted (shown as
"sample, not counted"). Otherwise the sample slides are counted and empty own slides beside them are not.

## 5. Timeline (exact integers, no floating point)
1 second = 10 x wpm ticks, so 0.1 s = wpm ticks and 1 spoken word = 600 ticks.
For each counted slide in order: a pause before it (not before the first), then its words, then its demo.
Slide start = first tick of its words; slide end = after its demo. Total = end of the last slide.
Every time shown is rounded **up** to 0.1 s (so "over" is never shown as 0.0, and "left" = limit - shown total
is never more than the truth). No counted slides: total 0.

## 6. Time's called
L = limit in ticks. total <= L: you finish (exactly equal fits, 0.0 s left).
total > L: the place is the first stretch whose end is > L:
- a word: that word is the one you do not finish (also when it would start exactly at L). Reported as slide
  number, spoken word number on that slide, and the piece of text. It is highlighted; it and everything after
  is faded (the highlighted one stays readable).
- a demo: "during the demo on slide N"; a pause: "during the change from slide A to slide B". The next piece
  with a word after that point is the first one faded.

## 7. Words to cut
target = L - buffer. over = total - target. need = 0 if over <= 0 else ceil(over / 600).
Only words from counted slides not marked "Must say" can be cut. Pauses and demos are never cut.
Rule: take one word at a time from the unmarked slide with the most words left; tie: the **later** slide.
If need is more than all unmarked words, take all and report the words still short (need - taken).
The app never edits the script.

## 8. Measured pace
words = spoken words of the sample paragraph; wpm = round half up of words x 60000 / milliseconds.
Under 5 s, or a result outside 40-400: refused with a reason. The result is used only after "Use".

## 9. Limits and storage
60 slides, 20,000 characters per slide, title 80 characters (counted as code points, the same way for typing,
load and import). Saved in this browser only. A damaged save is never overwritten without "Start fresh".
There are no calendar dates in any calculation.

## 10. Worked example
150 wpm, limit 0:10, pause 1, buffer 0. Slide 1 "one two three four five six seven eight nine ten" (10 words,
4.0 s), slide 2 the same (10 words). Slide 2 starts 5.0 s, total 9.0 s: fits, 1.0 s left. Add a third slide of
10 words: starts 10.0 s, total 14.0 s. L = 10 s: the pause 9.0-10.0 ends at L, not after it; slide 3 word 1
(10.0-10.4) is the one not finished. need = ceil(4.0 / 0.4) = 10. All three have 10: take from slide 3, then 2,
then 1, repeating: slide 3 = 4, slide 2 = 3, slide 1 = 3.
