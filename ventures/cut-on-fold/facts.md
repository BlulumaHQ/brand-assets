# Cut on Fold: facts for the design team
All web pages read 2026-12-29 through a search and page-fetch tool (some returned a stored copy). The tool often paraphrases; quotes below are only the parts it returned in quotation marks. Re-open the page before printing one.

## Customer
A one-person shop selling Canva templates on Etsy or similar (about 10 to 80 templates) that hands buyers their links in a PDF. (Our assumption from the brief; no customer interviews were done.)

## The one problem
Before delivery, make sure no link is an edit link (a buyer could change the original), then make the clickable delivery PDF.

## What the product does (tested in our app)
- One product page with up to 200 links: name, address, note (such as size), needs Canva Pro yes / no / not set. Paste many links at once; words on the line become the name.
- Reads the shape of each address: template link, edit link, view-only link, short link, cannot tell, not a Canva link (including look-alikes such as canva.com.evil.com), incomplete or cut off, repeated.
- Edit, not-Canva and incomplete links block the PDF with no override. An edit link is still caught with text or punctuation glued to it, percent-encoded, or wrapped in a redirect address. The text that gets printed (shop, product, steps, contact, link names, notes) is checked too: an edit link there, even split by line breaks, blocks the PDF and names the box.
- Ticks in an imported backup do not carry over; each must be checked again. View-only, short, cannot-tell and repeated links need a per-link "I checked it" tick, stored with the date; changing the address voids it.
- "Template link" is given only for /design/<11>/<22>/view with mode=preview and utm_source=publishsharelink. Other shapes are "cannot tell". So some real template links will need a manual check.
- Builds the PDF in the browser: shop name, product name, editable buyer steps, a button per template, optional contact, US Letter or A4, automatic pages, on-screen preview drawn by the same code. Shows the file size against Etsy's 20MB.
- Pages are pictures with clickable areas, so Chinese and emoji do not drop out; text in the PDF cannot be selected, searched or read by screen readers.
- Test file: 80 templates, about 1.65 MB, 10 pages (A4) or 11 (Letter), on the test machine's fonts.
- Data stays in this browser. JSON export and import. Undo. No account.

## Name and name check (2026-12-29)
Name: Cut on Fold (first candidate). Slug: cut-on-fold.
Searched (web search only): "Cut on Fold" app OR software OR company OR Canva templates; "Cut on Fold" app store OR "google play" OR facebook; "Notch Two" OR "Cut on Fold" company software; "Cut on Fold" company OR Facebook OR brand templates sewing app; cut fold PDF link delivery software tool sellers; "Fold" OR "Cut" Canva template link checker delivery PDF app name.
Nearest found: no product of this name. It is an ordinary sewing-pattern phrase. Same-word neighbours: Fold: Puzzle Game and Foldify (paper craft apps, App Store), FlipFold (Google Play), a Canva app called foldframe (https://www.canva.com/apps/AAHOGFFu67c/foldframe, page not opened). None of these appeared to check template links or build delivery PDFs.
Not checked: App Store, Google Play and Facebook's own search directly; domain availability; trademark registers.
This is a first-pass name search, not a trademark lawyer's search.

## Competitors
| Product | URL | Price seen | Complaint or gap | Read |
|---|---|---|---|---|
| AccessDrop | https://accessdrop.app/ | Free for one link; "£19 for a year, one payment, up to 5 deliverables." | Branded PDF, QR, short link; opens the link from outside your account. Its own page: "What it can't do is prove that a template link gives a buyer their own copy". User complaints: not found | 2026-12-29 |
| BigDigitalDownload delivery PDF maker | https://www.bigdigitaldownload.com/tools/canva-template-delivery-pdf | Listed as free | One-page PDF for one link; rejects obvious editor links. User complaints: not found | 2026-12-29 |
| Editable delivery-PDF template (Etsy) | https://www.etsy.com/listing/1564255495/canva-template-link-pdf-for-etsy-sellers | $3.20 on sale, was $4.00 | A design you paste links into yourself; the description mentions no link check | 2026-12-29 (copy of 2026-10-05) |
| Delivery instructions template (Payhip) | https://payhip.com/b/DWleF | $39.00 | Same: a design template, no link check mentioned | 2026-12-29 |
| Making the PDF by hand in Canva | - | - | The status quo | - |

Buyer complaints about delivery links, as relayed by a third-party guide (https://listingresearchos.com/guides/canva-you-dont-have-permission-to-access-this-template-fix/), not checked at the original listings:
- "Link doesn't work, Canva said I don't have permission to access the document."
- "I went into edit your purchase and the canva link does not work."

## Copy / Avoid / Different
Copy: a branded delivery PDF with one clear button, made in the browser with no sign-up; refuse editor links; say plainly what cannot be proven.
Avoid: a short link that routes buyers through our server (they depend on us staying up); implying a link was verified with Canva.
Different: checks a whole list at once (up to 200), explains each verdict, holds the PDF until edit links are gone and doubtful ones are ticked. We have not verified that no competitor does this.

## Facts usable in posts and site
- "You can upload up to five digital files. The maximum size for each file is 20MB." https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Add-Files-to-a-Digital-Listing (copy of 2026-12-28)
- Canva help: "Creating and sharing a Template link is only available to Canva Pro, Canva Teams, Canva Enterprise," and also lists education and nonprofit users. https://www.canva.com/en_au/help/sharing-link-permissions/ and https://www.canva.com/en_gb/help/share-template-link/
- Canva short links (canva.link/...) can point to a design, a public view link, a template link, a comment, a page or a folder (paraphrase). https://www.canva.com/help/create-and-manage-short-links/
- A seller guide: "A plain Canva "edit" share link gives strangers access to your actual file." https://www.listifyai.net/blog/how-to-sell-canva-templates-on-etsy
- One public example of a template link ends in mode=preview with utm_source=publishsharelink: https://education.apple.com/resource/250011997 (one example, not a Canva specification).
- "Edit links are blocked", "look-alike domains are caught", "sends nothing to Canva", "data stays on this device": tested in our app.

## Things we must not claim
- That it checks permissions, opens links, connects to Canva, or proves a link is safe or working.
- That it catches every bad link, or recognises every real template link.
- Any user, shop, review, sales figure, refund avoided or time saved.
- Any link with Canva or Etsy, or any licensing or legal advice.
- That it is the only or first tool that does this.
- That a price exists (none has been decided).

## Limits
- One product at a time (export each to keep it). One device, one browser.
- Link shapes come from public examples on 2026-12-29; Canva can change them without notice.
- PDF text is not selectable or accessible. Button clicks were verified in the PDF structure and rendered images, not by hand in Adobe Reader, Apple Preview or phone PDF apps.
- Fonts come from the seller's device, so page breaks can differ between devices.
- Tested in Chromium only (not Safari, Firefox or a real phone).
- English screen.
