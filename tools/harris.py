#!/usr/bin/env python3
"""List every Harris County trustee-sale notice for one sale month.

Public data from the Harris County Clerk (cclerk.hctx.net). No login, no keys.
Usage: python3 harris.py 2027 1 > harris.json
"""
import http.cookiejar
import json
import re
import sys
import time
import urllib.parse
import urllib.request

URL = "https://www.cclerk.hctx.net/applications/websearch/FRCL_R.aspx"
BASE = "https://www.cclerk.hctx.net/Applications/WebSearch/"
P = "ctl00$ContentPlaceHolder1$"


def hidden(html):
    return dict(re.findall(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', html))


def rows(html):
    out = []
    pat = re.compile(
        r'href="(ViewECdocs\.aspx\?ID=[^"]+)"[^>]*>(FRCL-\d{4}-\d+)</a>.*?'
        r'lblSaleDate">([^<]*)<.*?lblFileDate">([^<]*)<.*?lblPages">([^<]*)<',
        re.S,
    )
    for href, doc, sale, filed, pages in pat.findall(html):
        out.append({
            "county": "Harris",
            "doc_id": doc,
            "sale_date": sale.strip(),
            "file_date": filed.strip(),
            "pages": int(pages or 0),
            "pdf_url": BASE + href.replace("&amp;", "&"),
        })
    return out


def main(year, month):
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    op.addheaders = [("User-Agent", "Mozilla/5.0 (foreclosure-tracker)")]
    html = op.open(URL).read().decode()
    form = hidden(html)
    form.update({P + "rbtlDate": "SaleDate", P + "ddlYear": str(year),
                 P + "ddlMonth": str(month), P + "btnSearch": "Search"})
    html = op.open(URL, urllib.parse.urlencode(form).encode()).read().decode()
    total = int((re.findall(r"(\d+) Row\(s\) Found", html) or ["0"])[0])
    seen, page = {}, 1
    while True:
        for r in rows(html):
            seen[r["doc_id"]] = r
        if len(seen) >= total:
            break
        page += 1
        form = hidden(html)
        form.update({"__EVENTTARGET": P + "GridView1", "__EVENTARGUMENT": f"Page${page}",
                     P + "rbtlDate": "SaleDate", P + "ddlYear": str(year), P + "ddlMonth": str(month)})
        time.sleep(0.5)
        html = op.open(URL, urllib.parse.urlencode(form).encode()).read().decode()
        if not rows(html):
            break
        print(f"page {page}: {len(seen)}/{total}", file=sys.stderr)
    json.dump(list(seen.values()), sys.stdout, indent=1)
    print(f"\nHarris: {len(seen)} of {total} notices", file=sys.stderr)


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
