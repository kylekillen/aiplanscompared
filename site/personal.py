"""The home page's personal finder: the browser's data file and the site's own copy of the household arithmetic,
checked against the model on every build.

results.json site/personal_finder holds, for every own-scale run, the 2040 numbers a household's income is made from, and samples:
reader households the model computed with its own functions.  This module
  - writes assets/personal-data.js (those numbers, compacted; nothing else), and
  - checks that (1) this file's arithmetic, (2) the page's arithmetic in assets/personal.js, run under node, both reproduce every
    sample, so neither the data nor either copy of the arithmetic can drift from the model unnoticed.
build_machine.build_all() calls both; the verifier re-derives the machine layer, so a tampered data file, a tampered sample or a
broken formula fails the build and the verifier.  Standard library only."""
import json, math, os, shutil, subprocess, tempfile

CLS = ("retirement", "equity", "cash", "home", "other_re", "business")
TOL = 1e-5     # coefficients are stored to seven significant figures; the samples to nine

def compact(PF):
    sc = PF["scf"]
    return {"cpi": PF["cpi_2025_to_oct_2026"], "keys": PF["coefficient_names"], "y": PF["yields"], "rc": PF["retirement_share_in_company_shares"], "jgmin": PF["job_guarantee_open_to_pay_from"], "bk": [PF["basket_groups_2025"]["middle_group_from"], PF["basket_groups_2025"]["top_1_percent_from"]],
            "ui": [PF["unemployment_insurance"]["rate"], PF["unemployment_insurance"]["cap"]], "paths": PF["paths"], "start_path": PF["starting_path"],
            "start": {"design": PF["starting_settings"]["design"], "design_cut": PF["starting_settings"]["design_if_program_cut"], "leak": PF["starting_settings"]["leakage"]},
            "runs": {p: [r[:6] + [r[6]] for r in rows] for p, rows in PF["runs"].items()},
            "jobs": PF["jobs_gone_2040"], "loss_year": PF["job_loss_year"],
            "scf": {"ages": sc["ages"], "cells": [[[c["median_income"], c["median_net_worth"], [c["mix"][k] for k in CLS]] for c in row] for row in sc["cells"]]}}

def data_js(RES):
    return "window.PERSONAL_DATA=" + json.dumps(compact(RES["site"]["personal_finder"]), separators=(",", ":")) + ";\n"

# ---- the arithmetic (mirrors paper/code/personal_arm.py _pf_value/_pf_mix/_pf_hold and static/personal.js)
def mix(D, inc, age):
    ages = D["scf"]["ages"]; ai = len(ages) - 1
    for i, (a0, a1) in enumerate(ages):
        if age <= a1: ai = i; break
    row = D["scf"]["cells"][ai]; xs = [math.log(max(c[0], 1.0)) for c in row]; x = math.log(max(inc, 1.0))
    if x <= xs[0]: j, f = 0, 0.0
    elif x >= xs[-1]: j, f = len(xs) - 2, 1.0
    else:
        j = max(i for i in range(len(xs) - 1) if xs[i] <= x); f = (x - xs[j]) / (xs[j + 1] - xs[j])
    m = [max(row[j][2][k] * (1 - f) + row[j + 1][2][k] * f, 0.0) for k in range(len(CLS))]
    tot = sum(m); m = [v / tot for v in m] if tot > 0 else [1.0 if k == "cash" else 0.0 for k in CLS]
    return dict(zip(CLS, m)), max(row[j][1] * (1 - f) + row[j + 1][1] * f, 0.0)

def hold(D, sav, inc, age, home=None):
    m, _ = mix(D, inc, age); h = {k: sav * m[k] for k in CLS}
    if home is not None:
        tot = max(sav, 0.0); nh = sum(m[k] for k in CLS if k != "home"); home = min(max(home, 0.0), tot)
        h = {k: (home if k == "home" else (max(tot - home, 0.0) * m[k] / nh if nh > 0 else (max(tot - home, 0.0) if k == "cash" else 0.0))) for k in CLS}
    return h

def value(D, cv, sit, wage, h, alt=""):
    c = dict(zip(D["keys"], cv)); y = D["y"]; rc = D["rc"]
    nit = lambda x: x + max(c["floor_all"] - c["taper"] * x, 0.0)
    a = 0.0
    if h:
        r = h["retirement"]
        a = (r * rc + h["equity"] + h["business"]) * y["corp"] * c["corp"] + (h["home"] * y["home"] + h["other_re"] * y["other_re"]) * c["land"] + (r * (1 - rc) + h["cash"]) * y["cash"]
    if sit in ("working", "lost") and wage <= 0: sit = "never"
    fw = c["floor_work"] if (wage >= D["jgmin"] or alt == "jg") else 0.0
    e = c["e"] * (c["mult"] if (alt == "target" and sit in ("lost", "never")) else 1.0)
    if sit == "working": v = max(nit(wage * c["widx"] * (1 - c["wtax"]) + e + a), fw, c["fl"])
    elif sit == "lost":
        tr = min(D["ui"][0] * wage, D["ui"][1]) if c["recent"] else 0.0
        if c["rho"] > 0 and (c["recent"] or not c["recent_only"]):
            pl = c["rho"] * min(wage, c["cap"])
            if c["net"]: pl = max(pl - e, 0.0)
            tr = max(tr, pl)
        v = max(nit(e + a + tr), c["floor_disp"], c["fl"])
        if not c["recent"] and c.get("widx_re", 0.0) > 0:     # free entry: moved into the remaining work, if it pays more
            v = max(v, nit(wage * c["widx_re"] * (1 - c["wtax"]) + c["e"] + a), fw, c["fl"])
    elif sit == "never":
        v = max(nit(e + a), c["fl"])
        if alt == "jg": v = max(v, fw)
    else: v = max(nit(wage * c["bix"] + a + e), c["fl"])
    return v / c["pb"]

def check(RES, personal_js):
    """Problems as strings: the site's arithmetic (here and in personal.js under node) against the model's samples."""
    PF = RES["site"]["personal_finder"]; D = compact(PF); bad = []; worst = 0.0
    for i, s in enumerate(PF["samples"]):
        cv = D["runs"][s["path"]][s["run"]][6]
        h = hold(D, s["savings"], s["wage"], s["age"], s["home"])
        v = value(D, cv, s["sit"], s["wage"], h, s["alt"]); g = abs(v / s["value"] - 1) if s["value"] else abs(v)
        worst = max(worst, g)
        if g > TOL: bad.append(f"sample {i}: site arithmetic {v:.6g} != model {s['value']:.6g}")
    node = shutil.which("node")
    if not node: return bad, worst, None
    with tempfile.TemporaryDirectory() as td:
        dp = os.path.join(td, "d.json"); json.dump({"D": D, "S": PF["samples"]}, open(dp, "w"))
        # personal.js is the site's own built file; it runs in a bare vm sandbox (only a `window` object), with no require or fs.
        harness = ("const fs=require('fs');const vm=require('vm');const sb={window:{}};vm.runInNewContext(fs.readFileSync(process.argv[2],'utf8'),sb);"
                   "const X=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));const C=sb.window.PF_CALC;let w=0;const out=[];"
                   "X.S.forEach((s,i)=>{const h=C.hold(X.D,s.savings,s.wage,s.age,s.home);const v=C.value(X.D,X.D.runs[s.path][s.run][6],s.sit,s.wage,h,s.alt);"
                   "const g=s.value?Math.abs(v/s.value-1):Math.abs(v);if(g>w)w=g;if(!(g<=%g))out.push('sample '+i+': personal.js '+v+' != model '+s.value);});"
                   "console.log(JSON.stringify({w:w,bad:out.slice(0,20),n:out.length}));" % TOL)
        hp = os.path.join(td, "h.js"); open(hp, "w").write(harness)
        try: r = subprocess.run([node, hp, personal_js, dp], capture_output=True, text=True, timeout=120)
        except Exception as e: return bad + [f"personal.js could not be run under node: {e!r}"], worst, None
        if r.returncode != 0: return bad + [f"personal.js failed under node: {r.stderr.strip()[:300]}"], worst, None
        j = json.loads(r.stdout.strip().splitlines()[-1])
        if j["n"]: bad += j["bad"] + ([f"... {j['n']} samples in all"] if j["n"] > 20 else [])
        return bad, worst, j["w"]
