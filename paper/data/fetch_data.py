#!/usr/bin/env python3
"""Download the five raw data files the model reads, from their publishers, into paper/data/raw/.

The repository ships these five files (see DATA-SOURCES.md for the licenses). This script lets anyone
re-download them from the source and see whether the publisher's current file is identical to the one the
model was run on. A different hash means the publisher has revised or extended the series since
1 December 2026; the model will still run, but results.json may change.

    python3 data/fetch_data.py --dry-run        # list URLs and targets; no network
    python3 data/fetch_data.py                  # download into paper/data/raw/ (overwrites)
    python3 data/fetch_data.py --out /tmp/raw   # download somewhere else and compare

The three explorer files (paper/data/explorer_*.json) cannot be downloaded: they were captured from a browser
run of the Plan A authors' interactive explorer. DATA-SOURCES.md says how to regenerate them.

Standard library only; Python 3.10+.
"""
import argparse, hashlib, os, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(HERE, "raw")
UA = "ai-plans-model-data-fetch/1.0 (reproducibility download; one request at a time)"
OWID = "https://ourworldindata.org/grapher/{}.csv?v=1&csvType=full&useColumnShortNames=true"

FILES = [  # (file name the code reads, URL, sha256 of the copy the model was run on, 1 Dec 2026)
    ("owid_income-share-distribution-before-tax-wid.csv", OWID.format("income-share-distribution-before-tax-wid"),
     "9ac8e71068d915d3de55ffbf7d5fadc80fda70222e4a9b84bcf9a420a3513136"),
    ("owid_income-share-distribution-after-tax-wid.csv", OWID.format("income-share-distribution-after-tax-wid"),
     "4eb2a4fb16efb4d22657f498a587577afe026573c8934b91dd82b2147c1d3bf2"),
    ("owid_gini-coefficient-before-tax-wid.csv", OWID.format("gini-coefficient-before-tax-wid"),
     "4b3eca31d7c6bc44a3cd479dc00d180f734312b30f79243068978a98cc77027c"),
    ("owid_rich_richest_0_1pct_share.csv",
     OWID.format("incomes-of-the-richest") + "&indicator=share&quantile=richest_0_1pct&welfare_type=before_tax",
     "c9066e1f10219405733a681cfd14807449a41188e474f6f92b019cb69629b303"),
    ("dfa-networth-levels.csv", "https://www.federalreserve.gov/releases/z1/dataviz/download/dfa-networth-levels.csv",
     "9963de2c04f01e53a7fdb873b99cd9f7ee0d394569b81d52715d32575fde0401"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--delay", type=float, default=1.0)
    a = ap.parse_args()
    bad = 0
    for name, url, want in FILES:
        dest = os.path.join(a.out, name)
        if a.dry_run:
            print(f"{name}\n    GET {url}\n    -> {os.path.relpath(dest)}")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=a.timeout) as r:
                data = r.read()
            if data[:1] in (b"{", b"<"):
                raise ValueError("response is not CSV (moved or blocked?): " + data[:80].decode("utf-8", "replace"))
            os.makedirs(a.out, exist_ok=True)
            with open(dest, "wb") as f:
                f.write(data)
            same = hashlib.sha256(data).hexdigest() == want
            print(f"ok    {name}  {len(data):,} bytes  {'identical to the copy the model used' if same else 'DIFFERENT from the copy the model used (publisher revision?)'}")
        except (urllib.error.URLError, OSError, ValueError) as ex:
            bad += 1
            print(f"FAIL  {name}: {ex}")
        time.sleep(a.delay)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
