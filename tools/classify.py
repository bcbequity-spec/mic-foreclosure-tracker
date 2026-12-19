#!/usr/bin/env python3
"""First-pass filter: which notices look like commercial or apartment loans, not houses.

Reads the OCR text of each notice and keeps the ones with a large loan amount or
commercial loan language. A person (or Claude) then reads the shortlist to confirm.
Usage: python3 classify.py <list.json> <txtdir> > candidates.json
"""
import json
import re
import sys

COMMERCIAL = re.compile(
    r"apartment(?:s| complex| community| project)|multi-?family|assignment of (?:leases|rents)|"
    r"security agreement|fixture filing|commercial (?:loan|property|real)|shopping center|office building|"
    r"hotel|motel|retail center|warehouse|industrial|mixed[- ]use|loan agreement|"
    r"construction loan|guarant(?:y|or)", re.I)
BOILERPLATE = re.compile(r"1-4 residential units|one-to-four|1-4 family rider", re.I)
ENTITY = re.compile(r"\b(?:L\.?L\.?C|L\.?P|LTD|INC|CORP(?:ORATION)?|PARTNERSHIP|HOLDINGS|PROPERTIES|INVESTMENTS?|VENTURES?|CAPITAL)\b", re.I)
# Language that almost only shows up on house loans: the active-duty military notice,
# consumer mortgage servicers, and individual borrowers' marital status.
RESIDENTIAL = re.compile(r"military|mortgage servicer|single (?:wo)?man|husband and wife|wife and husband|"
                         r"married (?:wo)?man|a married|an unmarried|homestead", re.I)
MONEY = re.compile(r"\$\s?([0-9]{1,3}(?:[,.][0-9]{3})+)(?:[ .,]\d{2})?")


def amounts(text):
    out = []
    for m in MONEY.finditer(text):
        digits = re.sub(r"[,.]", "", m.group(1))
        if digits.isdigit():
            out.append(int(digits))
    return out


def main(lst, txtdir):
    items = json.load(open(lst))
    keep = []
    for it in items:
        try:
            text = open(f"{txtdir}/{it['doc_id']}.txt").read()
        except FileNotFoundError:
            continue
        clean = BOILERPLATE.sub(" ", text)
        amts = [a for a in amounts(text) if a < 2_000_000_000]
        top = max(amts) if amts else 0
        hits = sorted({h.lower() for h in COMMERCIAL.findall(clean)})
        resi = len(RESIDENTIAL.findall(text))
        score = (2 if top >= 1_000_000 else 1 if top >= 500_000 else 0) + min(len(hits), 3) + (2 if resi == 0 else 0)
        if score >= 2 or top >= 1_000_000:
            keep.append({**it, "max_amount_seen": top, "signals": hits, "residential_markers": resi, "score": score})
    keep.sort(key=lambda r: (-r["score"], -r["max_amount_seen"]))
    json.dump(keep, sys.stdout, indent=1)
    print(f"{len(keep)} candidates of {len(items)}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
