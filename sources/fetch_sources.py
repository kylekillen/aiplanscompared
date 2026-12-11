#!/usr/bin/env python3
"""Fetch the source documents listed in MANIFEST.json and re-run every quote check in read_checks.json.

The repository ships links and hashes, not the documents. This script downloads each document from its
original URL into sources/ (or --out DIR), converts it to text the same simple way the saved copies were made,
and then searches the text for every pattern in read_checks.json.

    python3 sources/fetch_sources.py --dry-run            # list what would be fetched; no network
    python3 sources/fetch_sources.py                      # fetch everything into sources/, then check
    python3 sources/fetch_sources.py --only gao-07-676r --out /tmp/src
    python3 sources/fetch_sources.py --check-only         # no network; check whatever files are present
    python3 sources/fetch_sources.py --strict             # exit 1 if any pattern is not found

Conversions: HTML -> .txt by dropping script/style blocks and tags; PDF -> .txt with `pdftotext -layout`
(poppler) if it is on PATH, otherwise the PDF is kept and the text step is skipped with a message.

What the hash columns mean: a re-extracted text file will rarely be byte-identical to the copy the model was
checked against (pages change, tools differ), so a hash mismatch is expected and is NOT a failure. The
pattern result is what matters. A matching hash on the downloaded original (PDF, HTML or JSON) means you
have exactly the file that was checked.

Some sites refuse scripted downloads (SSRN returns 403; X and some client-rendered pages return an empty
shell). Those entries are marked "manual" in the manifest or are reported as failures with a hint; download
them in a browser, save them at the path shown, and re-run with --check-only.

Standard library only; Python 3.10+.
"""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "ai-plans-model-source-check/1.0 (fetches cited public documents for a reproducibility check; one request at a time)"
HINTS = {
    "papers.ssrn.com": "SSRN blocks scripted downloads; fetch it in a browser.",
    "x.com": "X serves an empty page to scripts; open it in a browser and save the text.",
    "newthingsunderthesun.com": "client-rendered page; save the text from a browser.",
    "ai-2040.com": "client-rendered site; if text is missing, save the page from a browser.",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def strip_html(src, dst):
    """Same simple tag stripping used for the saved copies."""
    t = open(src, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", t)
    t = re.sub(r"(?i)<(br|/p|/div|/li|/h\d|/tr)[^>]*>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\r\f]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(t.strip() + "\n")


def target(out, rel, default_out):
    """Path for a manifest-relative file. The Plan A main text lives one level above sources/ (../planA.txt);
    when writing to a scratch --out directory, such paths go under OUT/_outside/ instead of escaping it."""
    p = os.path.normpath(os.path.join(out, rel))
    if os.path.abspath(out) != os.path.abspath(default_out) and not p.startswith(os.path.abspath(out) + os.sep):
        p = os.path.join(out, "_outside", os.path.basename(rel))
    return p


def download(url, dest, timeout):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(data)
    return len(data)


def hint(url):
    return next((h for k, h in HINTS.items() if k in url), "")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", default=os.path.join(HERE, "MANIFEST.json"))
    ap.add_argument("--checks", default=os.path.join(HERE, "read_checks.json"))
    ap.add_argument("--out", default=HERE, help="directory to write into (default: this sources/ folder)")
    ap.add_argument("--only", default="", help="comma-separated manifest ids to fetch (checks still cover every id whose file is present)")
    ap.add_argument("--dry-run", action="store_true", help="list what would be fetched and exit; no network")
    ap.add_argument("--check-only", action="store_true", help="skip downloads; just run the checks on files present")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any pattern is not found (or its file is missing)")
    ap.add_argument("--timeout", type=float, default=60)
    ap.add_argument("--delay", type=float, default=2.0, help="seconds to wait between requests")
    a = ap.parse_args()

    man = json.load(open(a.manifest, encoding="utf-8"))["sources"]
    checks = json.load(open(a.checks, encoding="utf-8"))["checks"]
    only = {s.strip() for s in a.only.split(",") if s.strip()}
    todo = [e for e in man if not only or e["id"] in only]
    if only - {e["id"] for e in man}:
        sys.exit("unknown id(s): " + ", ".join(sorted(only - {e["id"] for e in man})))
    pdftotext = shutil.which("pdftotext")

    # ------------------------------------------------------------------ fetch
    failures, fetched = [], []
    if a.dry_run:
        print(f"Would fetch {sum(e['fetch'] != 'manual' for e in todo)} of {len(todo)} sources into {os.path.abspath(a.out)}"
              f" (pdftotext {'found' if pdftotext else 'NOT found: PDFs would be kept without text'}):\n")
    for e in todo if not a.check_only else []:
        url = e.get("fetch_url", e["url"])
        saved = target(a.out, e["saved_file"], HERE)
        raw = target(a.out, e.get("original_file", e["saved_file"]), HERE)
        if e["fetch"] == "manual":
            print(f"MANUAL  {e['id']}: {e.get('note', 'download by hand')}\n    -> {os.path.relpath(saved)}")
            if not a.dry_run:
                failures.append((e["id"], "manual download needed", url))
            continue
        conv = {"html": "strip tags -> " + os.path.basename(saved) if raw != saved else "used as-is (raw HTML)",
                "pdf": "pdftotext -layout -> " + os.path.basename(saved), "json": "used as-is"}[e["fetch"]]
        if a.dry_run:
            print(f"{e['id']}\n    GET {url}\n    -> {os.path.relpath(raw)}\n    {conv}   [{e['redistribution']}]")
            continue
        try:
            n = download(url, raw, a.timeout)
            if e["fetch"] == "html" and raw != saved:
                strip_html(raw, saved)
            elif e["fetch"] == "pdf":
                if not open(raw, "rb").read(5).startswith(b"%PDF"):
                    raise ValueError("response is not a PDF (blocked or moved?)")
                if pdftotext:
                    subprocess.run([pdftotext, "-q", "-layout", raw, saved], check=True, timeout=300)
                else:
                    print(f"  {e['id']}: pdftotext not on PATH; kept {raw}, skipped text extraction")
            fetched.append(e["id"])
            print(f"ok      {e['id']}  ({n:,} bytes)")
        except (urllib.error.URLError, OSError, ValueError, subprocess.SubprocessError) as ex:
            failures.append((e["id"], f"{type(ex).__name__}: {ex}", url))
            print(f"FAILED  {e['id']}: {ex}  {hint(url)}")
        time.sleep(a.delay)
    if a.dry_run:
        return 0

    # ------------------------------------------------------------------ check
    by_file = {e["saved_file"]: e for e in man}
    rows, missing, notfound = [], 0, 0
    for cid, rec in checks.items():
        rel = rec["file"][len("sources/"):]
        e = by_file.get(rel)
        path = target(a.out, rel, HERE)
        if not os.path.exists(path):
            rows.append((cid, "no file", "-", "-")); missing += 1; continue
        txt = open(path, encoding="utf-8", errors="replace").read()
        found = re.search(rec["pattern"], txt) is not None
        notfound += not found
        same_txt = "yes" if sha256(path) == rec["saved_sha256"] else "no"
        same_raw = "-"
        if e and e.get("original_file") and e.get("original_sha256"):
            rp = target(a.out, e["original_file"], HERE)
            same_raw = ("yes" if sha256(rp) == e["original_sha256"] else "no") if os.path.exists(rp) else "-"
        rows.append((cid, "yes" if found else "NO", same_txt, same_raw))
    if only:  # with --only, show just the checks whose files were present
        rows = [r for r in rows if r[1] != "no file"]
    w = max([len(r[0]) for r in rows] + [2])
    print(f"\n{'id':<{w}}  found  text-hash-same  original-hash-same")
    for r in rows:
        print(f"{r[0]:<{w}}  {r[1]:<5}  {r[2]:<14}  {r[3]}")
    print(f"\n{len(checks)} checks: {sum(r[1] == 'yes' for r in rows)} found, {notfound} not found, {missing} with no file"
          f"{' (only the --only sources were fetched)' if only else ''}.")
    print("A different hash is expected for re-extracted text and is not a failure; the 'found' column is the test.")
    if failures:
        print(f"\n{len(failures)} source(s) not fetched:")
        for i, why, url in failures:
            print(f"  {i}: {why}\n      {url}  {hint(url)}")
    if a.strict and (notfound or (missing and not only)):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
