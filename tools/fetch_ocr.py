#!/usr/bin/env python3
"""Download each notice PDF from a county list and OCR its first pages.

Usage: python3 fetch_ocr.py <list.json> <workdir> <ocr-binary> [pages=2] [workers=6]
Writes <workdir>/pdf/<doc_id>.pdf and <workdir>/txt/<doc_id>.txt. Skips files already done.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

lst, work, ocr = sys.argv[1], sys.argv[2], sys.argv[3]
pages = sys.argv[4] if len(sys.argv) > 4 else "2"
workers = int(sys.argv[5]) if len(sys.argv) > 5 else 6
os.makedirs(f"{work}/pdf", exist_ok=True)
os.makedirs(f"{work}/txt", exist_ok=True)
items = json.load(open(lst))


def one(item):
    doc = item["doc_id"]
    pdf, txt = f"{work}/pdf/{doc}.pdf", f"{work}/txt/{doc}.txt"
    if os.path.exists(txt) and os.path.getsize(txt) > 200:
        return
    for attempt in range(3):
        try:
            if not os.path.exists(pdf) or os.path.getsize(pdf) < 1000:
                req = urllib.request.Request(item["pdf_url"], headers={"User-Agent": "Mozilla/5.0 (foreclosure-tracker)"})
                with urllib.request.urlopen(req, timeout=60) as r, open(pdf, "wb") as f:
                    f.write(r.read())
                time.sleep(0.3)
            out = subprocess.run([ocr, pdf, pages], capture_output=True, text=True, timeout=180).stdout
            open(txt, "w").write(out)
            return
        except Exception as e:  # retry flaky downloads
            print(doc, "retry", e, file=sys.stderr)
            time.sleep(2)


with ThreadPoolExecutor(workers) as ex:
    for i, _ in enumerate(ex.map(one, items), 1):
        if i % 50 == 0:
            print(f"{i}/{len(items)}", file=sys.stderr, flush=True)
print("done", file=sys.stderr)
