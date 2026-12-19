---
name: foreclosure-tracker
description: Build a one-page dashboard of the apartment and commercial loans headed to foreclosure sale in any US county. Finds where the county posts its foreclosure or trustee-sale notices, pulls every notice for the next sale date, reads them, drops the houses, and shows what's left (property type, lender, loan size, a link to each notice). Use when someone says "build my foreclosure dashboard", "I invest in <city>", "build my foreclosure dashboard for <county>", "what commercial properties are going to auction in <city>", or "run the foreclosure tracker".
---

# Foreclosure tracker

You build a dashboard of the commercial and apartment loans on a county's next foreclosure sale list. Everything comes from public records. Education only: the page never tells anyone to buy, bid or invest.

## 1. Ask two things

Work from the folder's root. Keep each county's files in `work/<county>/` and save finished pages in `dashboards/<county>-<sale date>.html`.

1. **County and state.** If they give a city, find its county and confirm it ("Phoenix is in Maricopa County, Arizona. Use that?").
2. **What to show.** Default: apartments (5+ units) and all commercial (office, retail, industrial, hotel, land, mixed use). Some people want apartments only.

## 2. Find how the county runs foreclosures

Search the web for the state's process and the county's sale list. There are two systems:

- **Non-judicial (trustee sale) states** like TX, AZ, CA, GA, NV, WA, CO, TN, VA, NC, MO, OR, UT, AL, MI. The lender's trustee files a "notice of trustee's sale" or "notice of substitute trustee's sale". Look at the county clerk or recorder's foreclosure notices page, then the public trustee's office (Colorado), then the newspaper legal notices.
  - Texas: sales happen the first Tuesday of the month. Notices are filed with the county clerk at least 21 days before.
  - Georgia: the first Tuesday too, with notices in the county's legal organ (newspaper).
- **Judicial states** like FL, NY, NJ, PA, OH, IL, IN, KY, SC, WI. A court orders the sale. Look for the sheriff's sale list or the county's online auction site (Florida counties use `<county>.realforeclose.com`), plus the clerk of court's docket.

Write down the source URL, the next sale date, and the "postings through" date if the site shows one.

## 3. Get the list (public pages only)

- Use the county's public page or its public search. Pause about half a second between requests and send a plain User-Agent.
- **Never** log in for the user, copy browser cookies, solve a captcha, or get around a block such as Cloudflare. If the site blocks scripts, tell the user and ask them to download the list or the notice PDFs in their own browser into a folder, then work from that folder.
- Ready-made adapter: `tools/harris.py` (Harris County, TX). Use it as the pattern when you write one for a new county, and save the new one as `tools/<county>.py` so the next run is one command.
- Save the list as JSON: `[{county, doc_id, sale_date, file_date, pages, pdf_url}]`.

## 4. Read the notices

Most counties post scanned PDFs. Read the first two pages of each one, in this order of preference:

1. `pdftotext -layout` if the PDF has a text layer.
2. On a Mac: compile `tools/ocr_pdf.swift` once (`swiftc -O tools/ocr_pdf.swift -o ocr`), then `tools/fetch_ocr.py <list.json> <workdir> ./ocr 2 6` downloads and OCRs every notice with 6 workers. A list of about 1,000 notices takes about 20 minutes.
3. Elsewhere (Windows, Linux): `tesseract` if it's installed (offer to install it). If not, read the PDFs yourself, but only the shortlist from step 5. When a county posts its notices as plain web pages instead of PDFs, save each one as text in `<workdir>/txt/` and skip OCR.

## 5. Find the commercial loans

1. Run `tools/classify.py <list.json> <txtdir> > candidates.json`. It keeps notices with a large loan, commercial loan language (assignment of rents, fixture filing, security agreement, multifamily), or none of the wording that shows up on house loans (the active-duty military notice, "husband and wife", consumer mortgage servicers).
2. Read every candidate and set `property_type`:
   - Multifamily (5+ units)
   - Commercial - office / retail / industrial / hotel / land / other
   - Small residential investor
   - Single-family home
   - HOA lien
   - Unclear

   Also record the lender (current mortgagee), the original principal, the property name, and the address or legal description. When you aren't sure, use Unclear. Never guess a name or an address.
3. **Leave borrower names out** of everything you save and show. The page lists the property, the lender and the loan.

## 6. Build the dashboard

Write `meta.json`:

```json
{"county": "Harris County, TX", "sale_label": "January 5, 2027", "total_notices": 1011,
 "source_name": "Harris County Clerk", "source_url": "https://...", "postings_through": "12/18/2026", "built": "2026-12-18"}
```

Then run `python3 tools/build_dashboard.py classified.json meta.json dashboards/<county>-<sale date>.html` and open the file in the browser. `examples/harris-2027-01-05.html` shows what a finished page looks like. The page has:

- totals
- loan balance by property type
- a filterable, sortable table with a link to every notice
- the education-only footer

Before you hand the page over, check every multifamily row against its notice.

## 7. Hand it over

Give the user the file path, how many notices you read, and how many made the list. Mention anything you couldn't read. Remind them that a posted notice doesn't mean the sale will happen: many get postponed, settled or pulled. The next sale list usually posts 3 to 4 weeks before the sale date, so tell them when to rerun it.
