#!/usr/bin/env python3
"""Get the three Plan A explorer files the model needs, which this repository does not redistribute.

The files are output of the Plan A authors' Economic Growth Explorer (AI Futures Project,
https://ai-2040.com/econ-explorer/index.html), saved on 1 December 2026. The explorer page asks that it not be
shared without the authors' permission, so the files stay out of the repository until the authors agree.
See paper/data/DATA-SOURCES.md, section 1.

Two ways to get them:

  python3 tools/fetch_explorer.py --from DIR
      Copy explorer_planA_dump.json, explorer_sigma_sweep.json and explorer_sigma_detail.json from a folder you
      already have (for example a copy the maintainers sent you) and check each against the sha256 recorded in
      paper/data/DATA-SOURCES.md. A file that does not match is refused unless you pass --force.

  python3 tools/fetch_explorer.py
      Regenerate them from the live explorer in a headless browser (needs the `playwright` Python package and its
      Chromium: `pip install playwright && playwright install chromium`). The live explorer has been revised
      since 1 December 2026, so the regenerated numbers can differ from the files the published results were
      built from: the script says whether each file matches the recorded sha256 and the check values. If they do
      not match, `make` still runs, but paper/results.json will differ from the committed one and
      `make check-clean` will fail. Without playwright, follow the browser-console recipe in DATA-SOURCES.md.

Standard library only, apart from the optional playwright.
"""
import argparse, hashlib, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "paper", "data")
DOC = os.path.join(DATA, "DATA-SOURCES.md")
FILES = ("explorer_planA_dump.json", "explorer_sigma_sweep.json", "explorer_sigma_detail.json")
URL = "https://ai-2040.com/econ-explorer/index.html"
SWEEP = ("1.1", "1.0", "0.8", "0.6", "0.5", "0.3")
DETAIL = ("0.5", "0.3", "1.1")


def recorded_sha256():
    """The sha256 of each file, from the table in DATA-SOURCES.md (one place for the values)."""
    out = {}
    for line in open(DOC, encoding="utf-8"):
        m = re.match(r"\|\s*`(explorer_[a-z_A-Z]+\.json)`\s*\|[^|]*\|\s*`([0-9a-f]{64})`", line)
        if m: out[m.group(1)] = m.group(2)
    missing = [f for f in FILES if f not in out]
    if missing: sys.exit(f"fetch_explorer: no sha256 for {missing} in {DOC}")
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def check_values(out_dir):
    """The check values in DATA-SOURCES.md: Plan A's US dividend per person in 2032 and 2035, US output in 2035 at
    elasticity 1.1 and 0.5. Returns a list of (what, expected, found, ok)."""
    res = []
    d = json.load(open(os.path.join(out_dir, FILES[0])))
    ubi = {r["year"]: r.get("ubi_per_person") for r in d["us"]}
    for y, want in ((2032, 44600), (2035, 977989)):
        got = ubi.get(y); res.append((f"US dividend per person {y}", want, got, got is not None and abs(got - want) < 1))
    sw = json.load(open(os.path.join(out_dir, FILES[1])))
    for s, want in (("1.1", 343.6), ("0.5", 92.4)):
        row = next((r for r in sw.get(s, {}).get("rows", []) if r["year"] == 2035), None)
        got = round(row["Y"] / 1e12, 1) if row else None
        res.append((f"US output 2035 at elasticity {s}, trillion", want, got, got == want))
    return res


def from_dir(src, out_dir, force):
    rec = recorded_sha256(); bad = []
    for f in FILES:
        p = os.path.join(src, f)
        if not os.path.exists(p): sys.exit(f"fetch_explorer: {p} not found")
        h = sha256(p)
        if h != rec[f]: bad.append(f"{f}: sha256 {h}, recorded {rec[f]}")
    if bad and not force:
        sys.exit("fetch_explorer: these files are not the ones the published results were built from (pass --force to copy anyway):\n  " + "\n  ".join(bad))
    os.makedirs(out_dir, exist_ok=True)
    for f in FILES: shutil.copyfile(os.path.join(src, f), os.path.join(out_dir, f))
    print(f"fetch_explorer: copied {len(FILES)} files into {os.path.relpath(out_dir, ROOT)}" + (" (sha256 MISMATCH, --force)" if bad else "; every sha256 matches DATA-SOURCES.md"))


# The browser side: the same capture as the console recipe in DATA-SOURCES.md.
JS_DUMP = """() => {
  const s = window._lastRunState, inputs = {};
  document.querySelectorAll("input[id], select[id]").forEach(el => {
    inputs[el.id] = (el.type === "checkbox" || el.type === "radio") ? el.checked : el.value; });
  return JSON.stringify({ us: s.results, cost: s.costResults, inputs, distShape: Object.keys((s.distribution || [{}])[0]),
    dist: s.distribution, gwp: s.gwpBreakdown, params: s.params, costSideParams: s.costSideParams, region: s.region });
}"""
JS_ROWS = """() => {
  const s = window._lastRunState;
  const hs = r => 1 - r.capital_share - r.ai_share - r.robot_share;     // the human share of output
  return JSON.stringify({
    sweep: s.results.map(r => ({ year: r.year, Y: r.Y_predicted, r: r.r, tax: r._cap_trade_tax, ubi: r.ubi_per_person, hs: hs(r), ks: r.capital_share, K: r.K_predicted })),
    us: s.results.map(r => ({ year: r.year, Y: r.Y_predicted, ai: r.ai_share, rob: r.robot_share, ks: r.capital_share, hs: hs(r), tax: r._cap_trade_tax, qc: r.qc, qr: r.qr, AI: r.AI_cog, R: r.R_phys })),
    cost: (s.costResults || []).map(c => ({ year: c.year, Y: c.Y, sc: c.surplus_per_chip_yr, sr: c.surplus_per_robot_yr, H: c.H100e, Q: c.Q_robot, Qai: c.Q_ai, qc: c.qc, qr: c.qr,
      rev: c.invest_permits, r: c.r, dCS: c.deployer_CS, tCS: c.total_CS, pCS: c.pure_CS, PS: c.total_PS, hl: c.human_labor_cost, ev: c.economy_value })) });
}"""


def regenerate(out_dir):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("fetch_explorer: the `playwright` package is not installed (pip install playwright && playwright install chromium).\n"
                 "Or capture the files by hand with the browser-console recipe in paper/data/DATA-SOURCES.md, or use --from DIR.")
    print("fetch_explorer: WARNING: regenerating from the live explorer. It has been revised since 1 December 2026, so the\n"
          "numbers can differ from the files the published results were built from; see the check below.", flush=True)
    os.makedirs(out_dir, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        pg.goto(URL, wait_until="networkidle", timeout=120000)
        pg.click("#presetScenario"); pg.click(".region-btn:has-text('US')")

        def run(sigma=None):
            if sigma is not None: pg.fill("#sigma_K", sigma)
            pg.evaluate("() => { window._lastRunState = null; }")
            pg.click("#runModel")
            pg.wait_for_function("() => window._lastRunState && window._lastRunState.results && window._lastRunState.results.length", timeout=180000)

        run()
        dump = pg.evaluate(JS_DUMP)
        open(os.path.join(out_dir, FILES[0]), "w").write(dump)
        sweep, detail = {}, {}
        for s in SWEEP:
            run(s); rows = json.loads(pg.evaluate(JS_ROWS))
            sweep[s] = {"region": "us", "sigma": float(s), "rows": rows["sweep"]}
            if s in DETAIL: detail[s] = {"us": rows["us"], "cost": rows["cost"]}
        b.close()
    json.dump(sweep, open(os.path.join(out_dir, FILES[1]), "w"))
    json.dump({s: detail[s] for s in DETAIL}, open(os.path.join(out_dir, FILES[2]), "w"))
    rec = recorded_sha256(); same = True
    for f in FILES:
        h = sha256(os.path.join(out_dir, f)); ok = h == rec[f]; same &= ok
        print(f"  {f}: sha256 {'matches' if ok else 'DIFFERS from'} the recorded value")
    for what, want, got, ok in check_values(out_dir):
        print(f"  check {what}: expected {want}, got {got} {'ok' if ok else 'DIFFERENT'}")
    if not same:
        print("fetch_explorer: WARNING: the regenerated files are not byte-identical to the 1 December 2026 capture. The model will run,\n"
              "but paper/results.json can differ from the committed file and `make check-clean` can fail. Ask the maintainers for\n"
              "the original files (then use --from DIR) if you need the published numbers exactly.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", help="copy the three files from this folder and check their sha256")
    ap.add_argument("--out", default=DATA, help="where to write them (default paper/data)")
    ap.add_argument("--force", action="store_true", help="with --from: copy even if a sha256 does not match")
    ap.add_argument("--check", action="store_true", help="only report whether the files in --out are present and match")
    a = ap.parse_args()
    if a.check:
        rec = recorded_sha256(); ok = True
        for f in FILES:
            p = os.path.join(a.out, f)
            st = "missing" if not os.path.exists(p) else ("ok" if sha256(p) == rec[f] else "present, sha256 differs")
            ok &= st != "missing"; print(f"  {f}: {st}")
        sys.exit(0 if ok else 1)
    if a.src: from_dir(a.src, a.out, a.force)
    else: regenerate(a.out)


if __name__ == "__main__":
    main()
