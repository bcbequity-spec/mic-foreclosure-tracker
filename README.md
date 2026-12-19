# MIC Foreclosure Tracker

A Claude skill that builds a one-page dashboard of the apartment and commercial loans posted for foreclosure sale in your county. It reads every notice on the county's next sale list, throws out the houses, and shows what is left: property type, lender, loan size and a link to each notice. It works for any US county. The example in `examples/` is Harris County (Houston) for the January 5, 2027 sale.

**See the live Houston dashboard:** https://bcbequity-spec.github.io/mic-foreclosure-tracker/

## What you need

- [Claude Code](https://claude.com/claude-code) (desktop app, VS Code or terminal) with a paid Claude plan.
- Python 3.10 or newer. Claude installs it for you if it is missing.
- About 15 minutes to set up. The first dashboard takes 20 to 60 minutes, mostly Claude reading notices.

## Setup

1. Download this folder (or the zip) and unzip it.
2. Open the folder in Claude Code.
3. Type: **Build my foreclosure dashboard. I invest in [your city].**

Claude confirms your county, finds where it posts foreclosure notices, pulls the list for the next sale date, reads every notice, and opens the dashboard in your browser.

## Using it

- **Build my foreclosure dashboard. I invest in [city].** The first run, or a switch to a new city.
- **Run the foreclosure tracker.** Rebuild it for the next sale date. Run it once a month, about two weeks before the sale.
- **Apartments only.** Hides the office, retail, hotel and land loans.

## What is in the folder

| File | What it does |
|---|---|
| `.claude/skills/foreclosure-tracker/SKILL.md` | The playbook Claude follows: find the county's notices, read them, sort them, build the page. |
| `tools/harris.py` | Pulls every notice for one sale month from the Harris County Clerk. The pattern Claude copies for your county. |
| `tools/ocr_pdf.swift` | Reads scanned notice PDFs on a Mac with the built-in text recognition. |
| `tools/fetch_ocr.py` | Downloads every notice on the list and reads its first two pages. |
| `tools/classify.py` | First pass: keeps notices with commercial loan language or a large loan, drops the house loans. |
| `tools/build_dashboard.py` | Builds the dashboard page from the sorted list. |
| `dashboard/template.html` | The page design. |
| `examples/harris-2027-01-05.html` | A finished dashboard. Open it in your browser to see what you will get. |
| `docs/index.html` | The same Houston dashboard, published as the live page above. |

## Limits

- **Every county publishes notices its own way.** Some post a searchable list, some post PDFs in a newspaper, some block scripts. If your county's site blocks automated reading, Claude asks you to download the notices in your own browser and works from that folder.
- **Scanned notices are read by software, and it makes mistakes** with amounts and names. Open the notice before you rely on a number.
- **A posted notice is not a sale.** Many are postponed, settled or withdrawn before sale day.
- Borrower names are left off the page on purpose.

Education only. Not investment, legal or tax advice.
