# The home page's personal finder.  exec'd at the end of site_arm.py after chooser_arm.py, so it runs in
# the site's configuration.  Adds site/personal_finder only; nothing else in results.json changes.
#
# What it does.  A household's 2040 income in any run is the last step of that run (_site_arch for people of working age,
# site_one's retiree line): a few lines of arithmetic on about twenty numbers the run produces for 2040 (the plan's payment
# per adult, today's safety net, the wage index of people still in work, what a 2025 dollar of each kind of saving earns, the
# plan's floors and wage-replacement rules, the price of the household's basket).  This file records those numbers for every
# own-scale run (every design, program kept or cut, owners keep or new firms take, every leakage case) in the four 2040
# futures and the three slow-adoption paths, so the browser can apply the same last step to the reader's own wage, savings,
# age and situation.  Nothing is interpolated between runs; only the typical savings mix is read off a table.
#
# Self-checks (the build stops on any failure):
#   1. the same arithmetic, applied to the published example households, reproduces every one of their published 2040 values in
#      every run (to one part in a billion);
#   2. samples: reader households drawn at random are computed by the model's own functions (_site_arch with these people, and
#      the retiree line), and stored with their inputs, so the site's copy of the arithmetic (Python and JavaScript) can be
#      checked against the model on every build.
import random as _pfr
_PF_YEAR = 2040
_PF_KEYS = ("e", "fl", "widx", "pb", "corp", "land", "bix", "recent", "rho", "cap", "recent_only", "net", "floor_disp", "floor_all",
            "taper", "wtax", "floor_work", "mult", "widx_re", "pm", "pt")     # pm, pt : the middle group's and the top 1 percent's price indexes, for the note a higher-income reader sees; the figures themselves use pb
_PF_SCF = json.load(open(os.path.join(ROOT, "data", "scf_mix_2025.json")))
_PF_CLS = ("retirement", "equity", "cash", "home", "other_re", "business")
_PF_CAP = {}
_pf_orig_site_run = _site_run
def _site_run(sp, pace, decay, churn, lcase, stress=False):
    r_ = _pf_orig_site_run(sp, pace, decay, churn, lcase, stress); _PF_CAP["res"] = r_; return r_

def _pf_coef(res, churn, sp):
    wd = res["wd"]; t = ix(_PF_YEAR); d = wd["d"]
    td0 = next((u for u in range(TC) if d[u] >= 0.02), None); td = td0 if td0 is not None else ix(SA["DISPLACED_FALLBACK_YEAR"])
    corp_ix, land_ix = asset_paths(wd, res["take"], res["zr"], churn); tg = res["tgs"][t]
    _wp = work_pay(wd, t)      # free entry: open work's pay, and what someone who moved in after losing a job earns
    c = dict(e=float(res["eq_pa"][t]), fl=float(exist_floor(wd, t)), widx=float(_wp["open"]), widx_re=float(_wp["re"]),
             pb=float(wd["pidx_b"][t]), pm=float(wd["pidx"][t]), pt=float(wd["pidx_top"][t]), corp=float(corp_ix[t]), land=float(land_ix[t]), bix=float(wd["benefit_ix"][t]),
             recent=1.0 if t - td < 2 else 0.0, rho=float(tg["rho"]), cap=float(min(tg["cap"], 1e12)), recent_only=1.0 if tg["recent_only"] else 0.0,
             net=1.0 if tg["net"] else 0.0, floor_disp=float(tg["floor_disp"]), floor_all=float(tg["floor_all"]), taper=float(tg.get("taper", 1.0)),
             wtax=float(tg.get("wtax", 0.0)), floor_work=float(tg.get("floor_work", 0.0)),
             mult=float((1 - SA["UBS_TARGETED_SHARE"]) + SA["UBS_TARGETED_SHARE"] / 0.2) if sp.get("target") else 1.0)
    return c, int(YEARS[min(td, TC - 1)]), float(d[t])

# ---- the arithmetic, written out once more from the coefficients (the browser's version mirrors this one)
def _pf_nit(x, c): return x + max(c["floor_all"] - c["taper"] * x, 0.0)
def _pf_ainc(h, c):
    y = AM["YIELD"]; r = h["retirement"]
    return ((r * AM["RET_CORP"] + h["equity"] + h["business"]) * y["corp"] * c["corp"] + (h["home"] * y["home"] + h["other_re"] * y["other_re"]) * c["land"]
            + (r * (1 - AM["RET_CORP"]) + h["cash"]) * y["cash"])
def _pf_value(c, sit, wage, h, alt=""):
    """2040 income, 2025 dollars at the prices of the household's basket.  alt "target": services aimed at the poorest fifth reach a
    person with no job; alt "jg": a person who never had a job, or earned less than JG_MIN_PRIOR, takes the guaranteed job where it is
    open to them (the published examples' alternatives)."""
    a = _pf_ainc(h, c) if h else 0.0
    if sit in ("working", "lost") and wage <= 0: sit = "never"      # no pay in 2025: the model has no wage to keep, replace or re-enter at
    fw = c["floor_work"] if (wage >= SA["JG_MIN_PRIOR"] or alt == "jg") else 0.0     # the job open to the workforce: the same earnings line as cmp_household; below it only in the "takes the guaranteed job" runs
    nojob = sit in ("lost", "never")
    e = c["e"] * (c["mult"] if (alt == "target" and nojob) else 1.0)
    if sit == "working": y = max(_pf_nit(wage * c["widx"] * (1 - c["wtax"]) + e + a, c), fw, c["fl"])
    elif sit == "lost":
        tr = min(CP["EXIST_UI"] * wage, CP["EXIST_UI_CAP"]) if c["recent"] else 0.0
        if c["rho"] > 0 and (c["recent"] or not c["recent_only"]):
            pl = c["rho"] * min(wage, c["cap"])
            if c["net"]: pl = max(pl - e, 0.0)
            tr = max(tr, pl)
        y = max(_pf_nit(e + a + tr, c), c["floor_disp"], c["fl"])
        if not c["recent"] and c["widx_re"] > 0:     # free entry: moved into the remaining work, if it pays more than the payments to the displaced
            y = max(y, _pf_nit(wage * c["widx_re"] * (1 - c["wtax"]) + c["e"] + a, c), fw, c["fl"])
    elif sit == "never":
        y = max(_pf_nit(e + a, c), c["fl"])
        if alt == "jg": y = max(y, fw)
    else: y = max(_pf_nit(wage * c["bix"] + a + e, c), c["fl"])      # retired: Social Security (and pensions, treated the same) as the retiree example; today's safety net
                                                       # fills income up to its level, as for every other situation (it never binds for the published retiree)
    return y / c["pb"]

def _pf_mix(inc, age):
    """Typical split of savings across the six kinds, scaled to add to one, and the typical net worth, for a reader with this income (2025
    dollars) and age: the SCF cell for the age band, interpolated in log income between the cells' median incomes (flat beyond the end cells)."""
    ages = _PF_SCF["ages"]; ai = len(ages) - 1
    for i_, (a0, a1) in enumerate(ages):
        if age <= a1: ai = i_; break
    row = _PF_SCF["cells"][ai]; xs = [math.log(max(c_["median_income"], 1.0)) for c_ in row]; x = math.log(max(inc, 1.0))
    if x <= xs[0]: j, f = 0, 0.0
    elif x >= xs[-1]: j, f = len(xs) - 2, 1.0
    else:
        j = max(i_ for i_ in range(len(xs) - 1) if xs[i_] <= x); f = (x - xs[j]) / (xs[j + 1] - xs[j])
    mix = {k: row[j]["mix"][k] * (1 - f) + row[j + 1]["mix"][k] * f for k in _PF_CLS}
    tot = sum(max(v, 0.0) for v in mix.values())       # the six kinds as shares of the typed total (the survey cars and other debts are left out, so the shares need not add to one)
    mix = {k: (max(v, 0.0) / tot if tot > 0 else (1.0 if k == "cash" else 0.0)) for k, v in mix.items()}
    tot = sum(max(v, 0.0) for v in mix.values())       # the six kinds as shares of the typed total (the survey cars and other debts are left out, so the shares need not add to one)
    mix = {k: (max(v, 0.0) / tot if tot > 0 else (1.0 if k == "cash" else 0.0)) for k, v in mix.items()}
    nw = row[j]["median_net_worth"] * (1 - f) + row[j + 1]["median_net_worth"] * f
    return mix, max(nw, 0.0)
def _pf_hold(savings, inc, age, home=None):
    """Holdings by class: savings (net worth, 2025 dollars) times the typical mix; if the reader gives home equity, the home gets
    that and the rest is spread over the other classes in their typical proportions."""
    mix, _ = _pf_mix(inc, age)
    h = {k: savings * mix[k] for k in _PF_CLS}
    if home is not None:
        tot = max(savings, 0.0); nh = sum(mix[k] for k in _PF_CLS if k != "home"); home = min(max(home, 0.0), tot)
        h = {k: (home if k == "home" else (max(tot - home, 0.0) * mix[k] / nh if nh > 0 else (max(tot - home, 0.0) if k == "cash" else 0.0))) for k in _PF_CLS}
    return h

def _pf_reentered(wd, t):
    """Whether someone who lost a job is back in work by year t (two years on, where open work pays anything)."""
    td = next((u for u in range(TC) if wd["d"][u] >= 0.02), None); td = ix(SA["DISPLACED_FALLBACK_YEAR"]) if td is None else td
    return t - td >= 2 and work_pay(wd, t)["re"] > 0
# ---- samples: random reader households computed by the model's own functions (drawn inside each path, on that path's horizon)
def _pf_direct(sp, res, churn, sit, wage, h, alt):
    wd = res["wd"]; t = ix(_PF_YEAR); eq = res["eq_pa"]
    if sit in ("working", "lost") and wage <= 0: sit = "never"
    corp_ix, land_ix = asset_paths(wd, res["take"], res["zr"], churn)
    ai = asset_income(h, corp_ix, land_ix) if h else np.zeros(TC)
    if sit == "retired": return float(max(float(_nit(np.array([wage * wd["benefit_ix"][t] + ai[t] + eq[t]]), res["tgs"][t])[0]), exist_floor(wd, t)) / wd["pidx_b"][t])
    mult = ((1 - SA["UBS_TARGETED_SHARE"]) + SA["UBS_TARGETED_SHARE"] / 0.2) if alt == "target" else None
    w_ = 0.0 if sit == "never" else wage
    out, _, _ = _site_arch(wd, eq, res["tgs"], mult, ainc={"you": ai}, people=(("you", w_),), keep=(sit == "working"))
    v = float(out["you"][t])
    if alt == "jg" and (sit == "never" or (wage < SA["JG_MIN_PRIOR"] and (sit == "working" or _pf_reentered(wd, t)))): v = max(v, float(res["tgs"][t].get("floor_work", 0.0)) / float(wd["pidx_b"][t]))
    return v
_pfrng = _pfr.Random(20261217); _PF_SAMPLES = []; _pf_maxerr = [0.0]
def _pf_draw(p_, ex_, n):
    for _k in range(n):
        i_ = _pfrng.randrange(len(ex_)); sp, res, churn, c = ex_[i_]
        sit = _pfrng.choice(("working", "lost", "never", "retired"))
        wage = 0.0 if sit == "never" else (_pfrng.choice((0.0, 5e3)) if _pfrng.random() < 0.05 else math.exp(_pfrng.uniform(math.log(8e3), math.log(3e6))))
        sav = 0.0 if _pfrng.random() < 0.1 else math.exp(_pfrng.uniform(math.log(1e3), math.log(2e7)))
        age = _pfrng.randint(18, 95); home = (sav * _pfrng.uniform(0, 1.2)) if _pfrng.random() < 0.33 else None
        alt = _PF_RUNS[p_][i_][5] if _pfrng.random() < 0.5 else ""
        h = _pf_hold(sav, wage, age, home)
        direct = _pf_direct(sp, res, churn, sit, wage, h, alt); mine = _pf_value(c, sit, wage, h, alt)
        _pf_maxerr[0] = max(_pf_maxerr[0], abs(mine / direct - 1) if direct else abs(mine))
        _PF_SAMPLES.append(dict(path=p_, run=i_, sit=sit, wage=round(wage, 2), savings=round(sav, 2), age=age, home=(None if home is None else round(home, 2)), alt=alt, value=float(f"{direct:.9g}")))

def _pf_draw_jg(p_, ex_):
    idx = [i for i, r_ in enumerate(_PF_RUNS[p_]) if r_[0] == "job_guarantee"]
    for k_, i_ in enumerate(idx):
        sp, res, churn, c = ex_[i_]
        for sit in ("working", "lost"):
            wage = (0.0, 5e3, SA["JG_MIN_PRIOR"] - 1, SA["JG_MIN_PRIOR"], 2e4)[(k_ + (sit == "lost")) % 5]; alt = "jg" if (k_ // 5) % 2 else ""
            direct = _pf_direct(sp, res, churn, sit, wage, _pf_hold(0.0, wage, 30, None), alt); mine = _pf_value(c, sit, wage, _pf_hold(0.0, wage, 30, None), alt)
            _pf_maxerr[0] = max(_pf_maxerr[0], abs(mine / direct - 1))
            _PF_SAMPLES.append(dict(path=p_, run=i_, sit=sit, wage=round(wage, 2), savings=0.0, age=30, home=None, alt=alt, value=float(f"{direct:.9g}")))

# ---- every own-scale run, with the anchor check
_PF_PATHS = dict({wl: [pc_] for wl, pc_ in SITE_PACES.items()}, slow_adoption=["slow_low", "slow_mid", "slow_high"])
_PF_RUNS = {}; _PF_LOST = {}; _PF_D = {}; _pf_bad = []; _pf_n = [0, 0]
def _pf_anchor(c, cls_, sp, tag):
    t = ix(_PF_YEAR)
    A0 = {nm: float(asset_income(AM["HOLD"][nm], np.ones(TC), np.ones(TC))[0]) for nm in (ENTRY, PROF, "retiree")}
    chk = [("entry_worker", 0, _pf_value(c, "lost", 35e3, AM["HOLD"][ENTRY]) / (35e3 + A0[ENTRY])),
           ("displaced_professional", 0, _pf_value(c, "lost", 250e3, AM["HOLD"][PROF]) / (250e3 + A0[PROF])),
           ("no_assets", 0, _pf_value(c, "never", 0.0, None) / CP["EXIST_FLOOR"]),
           ("never_hired", 0, _pf_value(c, "never", 0.0, None) / 35e3),
           ("retiree", 0, _pf_value(c, "retired", SA["RET_SS"], AM["HOLD"]["retiree"]) / (SA["RET_SS"] + A0["retiree"]))]
    if sp.get("target"): chk.append(("entry_worker", 1, _pf_value(c, "lost", 35e3, AM["HOLD"][ENTRY], "target") / (35e3 + A0[ENTRY])))
    if sp.get("jg"): chk.append(("never_hired", 1, _pf_value(c, "never", 0.0, None, "jg") / 35e3))
    for nm, k_, v in chk:
        pub = float(cls_[nm][k_][0][t]); _pf_n[1] += 1
        if abs(v / pub - 1) > 1e-9: _pf_bad.append((tag, nm, k_, v, pub))
for _wl, _paths in _PF_PATHS.items():
    if _wl == "slow_adoption": _horizon(R2["HORIZON"])
    for _pc in _paths:
        rows = []; ex_ = []
        for pk, specs in SP_OWN.items():
            for di, (design, sp) in enumerate(specs):
                leaks = (None, "low", "central", "high") if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else (None,)
                for decay in (False, True):
                    for churn in (False, True):
                        for lc in leaks:
                            cls_, _pl = site_one(sp, _pc, decay, churn, lc)
                            c, ly, dd = _pf_coef(_PF_CAP["res"], churn, sp); _pf_n[0] += 1
                            _pf_anchor(c, cls_, sp, (_pc, pk, di, decay, churn, lc))
                            alt_ = "target" if sp.get("target") else ("jg" if sp.get("jg") else "")
                            rows.append([pk, di, 1 if decay else 0, 1 if churn else 0, lc or "none", alt_, [float(f"{c[k]:.7g}") for k in _PF_KEYS]])
                            ex_.append((sp, _PF_CAP["res"], churn, c))
                            if pk == "none" and not decay and not churn: _PF_LOST[_pc] = ly; _PF_D[_pc] = dd
        _PF_RUNS[_pc] = rows; _pf_draw(_pc, ex_, 90); _pf_draw_jg(_pc, ex_)
    if _wl == "slow_adoption": _horizon(2040)
if _pf_bad: raise SystemExit(f"personal_arm: {len(_pf_bad)} published example values not reproduced, e.g. {_pf_bad[:3]}")

_pf_maxerr = _pf_maxerr[0]
if _pf_maxerr > 1e-9: raise SystemExit(f"personal_arm: the arithmetic differs from the model's own functions by {_pf_maxerr:.2e}")

def _pf_quantile(q):
    o_ = np.argsort(_y0); cw = np.cumsum(_w0[o_]) / np.sum(_w0); return float(_y0[o_][np.searchsorted(cw, q)])
_pf_cpi = ST["feels_like_2026"]["cpi_2025_to_oct_2026"]
ST["personal_finder"] = {
    "note": ("The home page's personal finder. For every own-scale run in the four futures to 2040 and the three slow-adoption paths, the numbers the run "
             "produces for 2040 that a household's income is made from (coefficient_names); the browser applies the model's last step (the household "
             "arithmetic of site_arm.py: _site_arch, and the retiree line of site_one) to the reader's own wage, savings, age and situation. Nothing is "
             "interpolated between runs. Savings are split into kinds by the typical mix of the reader's age and income in the Fed's 2025 Survey of "
             "Consumer Finances (scf), interpolated in log income between cells. Inputs and results are 2025 dollars at the prices of the household's basket; "
             "times cpi_2025_to_oct_2026 they are late-2026 dollars, the site's feels-like dollars."),
    "year": _PF_YEAR, "cpi_2025_to_oct_2026": _pf_cpi,
    "coefficient_names": list(_PF_KEYS),
    "run_fields": ["plan", "design", "program_cut", "new_firms_take", "leakage", "alternative_kind", "coefficients"],
    "basket_groups_2025": dict(middle_group_from=_sig(_pf_quantile(0.5)), top_1_percent_from=_sig(_pf_quantile(0.99))),     # DERIVED from the model's 2025 population: where the middle and the top 1 percent start, 2025 dollars
    "job_guarantee_open_to_pay_from": SA["JG_MIN_PRIOR"],
    "yields": dict(AM["YIELD"]), "retirement_share_in_company_shares": AM["RET_CORP"], "unemployment_insurance": dict(rate=CP["EXIST_UI"], cap=CP["EXIST_UI_CAP"]),
    "paths": _PF_PATHS, "starting_path": {"slow_adoption": "slow_mid"},
    "starting_settings": {"design": {pk: (1 if pk == "citizens_equity" else 0) for pk in SP_OWN}, "design_if_program_cut": {"altman": 1}, "program_cut": 0, "new_firms_take": 0, "leakage": "central", "alternative": "",
                          "why": "ASSUMED. Where the switches start, not a forecast or the likeliest case: each plan in the first version we list for it (Citizens' Equity at its middle size; with the program cut, Altman's fund with new share grants stopped), Congress keeps the program, the middle of our three cases for how much of a tax escapes, today's owners keep their share of company income, services spread evenly, no guaranteed job taken by someone who never had one, and the slow future on its middle path."},
    "designs": {pk: [d_ for d_, _ in specs] for pk, specs in SP_OWN.items()},
    "alternatives": {"target": "services aimed at the poorest fifth, as in the 2017 costing (reaches people with no job)", "jg": "a person who never had a job, or earned less than a full-time year at the federal minimum wage, takes the guaranteed job where it is open to them"},
    "runs": _PF_RUNS,
    "job_loss_year": _PF_LOST, "jobs_gone_2040": {p_: _sig(v, 2) for p_, v in _PF_D.items()},
    "scf": _PF_SCF,
    "samples": _PF_SAMPLES,
    "self_check": {"runs": _pf_n[0], "published_example_values_reproduced": _pf_n[1], "of": _pf_n[1],
                   "samples": len(_PF_SAMPLES), "largest_relative_gap_samples_vs_model_functions": float(f"{_pf_maxerr:.3g}")},
}
_site_run = _pf_orig_site_run
print(f"personal_arm: {_pf_n[0]} runs, {_pf_n[1]} published example values reproduced, {len(_PF_SAMPLES)} samples (largest gap {_pf_maxerr:.1e})", file=sys.stderr, flush=True)
