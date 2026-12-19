#!/usr/bin/env python3
"""Build the one-page dashboard from a classified notice list.

Usage: python3 build_dashboard.py <classified.json> <meta.json> <out.html>

classified.json: list of {doc_id, property_type, lender, original_principal, property_name,
                  address, pdf_url}. Rows typed "Single-family home", "HOA lien", "Unclear"
                  or "Small residential investor" are left off the page.
meta.json: {county, sale_label, total_notices, source_name, source_url, postings_through, built, footnote}
"""
import json
import os
import sys

HIDE = {"Single-family home", "HOA lien", "Unclear", "Small residential investor"}


def short_type(t):
    t = (t or "").strip()
    if t.lower().startswith("multifamily"):
        return "Multifamily"
    if t.lower().startswith("commercial"):
        rest = t.split("-", 1)[1].strip() if "-" in t else "Other"
        return "Commercial: " + rest.split("/")[0].strip().capitalize()
    return t


def main(classified, meta, out):
    rows = []
    for r in json.load(open(classified)):
        if r.get("property_type") in HIDE:
            continue
        rows.append({
            "doc_id": r["doc_id"],
            "type": short_type(r.get("property_type")),
            # Only what the notice states: the legal description or street address.
            "property": r.get("address") or "See notice",
            "address": "Loan amount is the maximum principal" if "maximum principal" in (r.get("notes") or "").lower() else "",
            "lender": r.get("lender") or "Not stated",
            "principal": r.get("original_principal"),
            "pdf_url": r.get("pdf_url"),
        })
    data = {**json.load(open(meta)), "rows": rows}
    here = os.path.dirname(os.path.abspath(__file__))
    tpl = open(os.path.join(here, "..", "dashboard", "template.html")).read()
    html = (tpl.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
               .replace("__TITLE__", f"{data['county']} foreclosure list, {data['sale_label']}"))
    open(out, "w").write(html)
    print(f"{out}: {len(rows)} rows", file=sys.stderr)


if __name__ == "__main__":
    main(*sys.argv[1:4])
