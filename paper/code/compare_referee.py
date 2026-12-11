# Referee pass on the comparative arm (1 December 2026).  exec'd at the end of compare.py.
# Adds RES["comparison_referee"] and writes COMPARE-REFEREE-TABLES.md.  Changes no earlier number.
# Written by a run that did not write compare.py.  Every new constant is tagged READ / DERIVED / ASSUMED.
QR = {}
MED, MED32 = METRICS[0], METRICS[3]

def _with(fn, rp=None, cp=None):
    global CONSENSUS
    o1 = {k: RP[k] for k in (rp or {})}; o2 = {k: CP[k] for k in (cp or {})}
    RP.update(rp or {}); CP.update(cp or {}); CONSENSUS = None; _WCACHE.clear()
    try: return fn()
    finally:
        RP.update(o1); CP.update(o2); CONSENSUS = None; _WCACHE.clear()

def _has_cap(sp): return sp["kind"] == "planA" or (sp["kind"] == "prime" and bool(sp.get("auction")))
def _ev(plans): return {pk: {wname(wk): summarize(run_plan(sp, *wk)) for wk in WORLDS} for pk, sp in plans.items()}
SCEN = [(p_, d_, h_) for p_ in PACE_C for d_ in (False, True) for h_ in (False, True)]
def sname(s): return f"{s[0]}|{'decays' if s[1] else 'holds'}|{'churn' if s[2] else 'keeps'}"
def _enacted(plans):
    """Each plan in the world it would itself create: Plan A and the hybrid bring the cap; every other plan has none."""
    return {pk: {sname(s): summarize(run_plan(sp, s[0], _has_cap(sp), s[1], s[2])) for s in SCEN} for pk, sp in plans.items()}
def _reg(tab, metric, plans=None):
    plans = list(plans or tab); keys = list(tab[plans[0]]); best = {}; rg = {p: [] for p in plans}
    for k in keys:
        b = max(plans, key=lambda p: tab[p][k][metric]); best[k] = b
        for p in plans: rg[p].append(1 - tab[p][k][metric] / tab[b][k][metric])
    bp = {p: dict(max_regret=rnd(max(rg[p]), 3), mean_regret=rnd(float(np.mean(rg[p])), 3), worlds_best=sum(1 for k in keys if best[k] == p)) for p in plans}
    return dict(by_plan=bp, best=best, minimax=min(plans, key=lambda p: max(rg[p])), n=len(keys))
def _h2h(tab, a, b, metric): return [sum(1 for k in tab[a] if tab[a][k][metric] > tab[b][k][metric] * 1.0001), sum(1 for k in tab[a] if tab[b][k][metric] > tab[a][k][metric] * 1.0001)]
def _lab(p, extra=None): return (extra or {}).get(p) or SHORT.get(p, p)

# ---------------------------------------------------------------- R1. every plan converted to the same units
YSHOW = (2028, 2030, 2032, 2035, 2040)
conv = {}
for pk, sp in ALLP.items():
    conv[pk] = {}
    for pn in PACE_C:
        r_ = run_plan(sp, pn, _has_cap(sp), False, False); wd = r_["wd"]; paid = r_["eq_cash"] + r_["eq_vest"]
        conv[pk][pn] = {y: dict(collected_share_of_GDP=rnd(r_["take"][ix(y)] / wd["Yw"][ix(y)], 4), collected_share_of_machine_income=rnd(r_["take"][ix(y)] / wd["Mi"][ix(y)], 3),
                               paid_to_households_share_of_machine_income=rnd(paid[ix(y)] / wd["Mi"][ix(y)], 3), paid_per_adult=rnd(r_["eq_pa"][ix(y)], 0),
                               targeted_cost_share_of_GDP=rnd(r_["tcost"][ix(y)] / wd["Yw"][ix(y)], 4)) for y in YSHOW}
QR["conversion_as_enacted_deal_holds"] = conv

# ---------------------------------------------------------------- R2. as enacted: Plan A brings its cap, rivals do not
PRIME_NOA = dict(PRIME_SPEC, auction=False, label="Hybrid without Plan A (20% stake + bottleneck levy + bridge, no cap, no permits)")
XLAB = {"prime_noA": "Hybrid without Plan A"}
EN = _enacted(dict(ALLP, prime_noA=PRIME_NOA))
QR["as_enacted"] = {}
for m in METRICS:
    full = _reg(EN, m); nohy = _reg(EN, m, [p for p in EN if p not in ("prime", "prime_noA")])
    QR["as_enacted"][m] = dict(n_scenarios=full["n"], minimax=full["minimax"], minimax_excluding_hybrids=nohy["minimax"], by_plan=full["by_plan"], by_plan_excluding_hybrids=nohy["by_plan"],
        best_by_scenario_excluding_hybrids=nohy["best"],
        planA_vs={p: dict(zip(("rival_wins", "planA_wins"), _h2h(EN, p, "planA", m))) for p in EN if p != "planA"})
QR["as_enacted"]["levels_authors_pace_holds_keeps"] = {p: dict(median_2028_40=rnd(EN[p]["planA|holds|keeps"][MED], 2), median_2032_40=rnd(EN[p]["planA|holds|keeps"][MED32], 2),
    GDP_2040_T=rnd(EN[p]["planA|holds|keeps"]["GDP_2040"], 0), worst_off=rnd(EN[p]["planA|holds|keeps"]["worst_group_real_income"], 0)) for p in EN}

# ---------------------------------------------------------------- R3. the fixes granted to Plan A, granted to everyone
FIX = {"none": PLANS["none"], "planA": PLANS["planA"],
       "planA_fix": dict(prime_spec(0.0, 0.5, 0.0), label="Plan A with its granted fixes (fixed 60% share + netted 50% bridge)"),
       "levyubi_fix": dict(PLANS["levyubi"], addbridge=0.5, label="25% capital levy + UBI + same bridge"),
       "altman_fix": dict(PLANS["altman"], addbridge=0.5, label="Altman + same bridge"),
       "sanders_fix": dict(PLANS["levy50early"], vested=True, addbridge=0.5, label="Sanders, shares vested in personal accounts + same bridge"),
       "index_fix": dict(PLANS["buy20early"], addbridge=0.5, label="20% index bought 2027 + same bridge"),
       "tiers_fix": dict(PLANS["tiers"], tier1_stake=CP["TIER3_STAKE"], label="Tiers with Tier 1 capital accounts seeded from 2027 (10% of AI firms, ASSUMED)"),
       "bridge": PLANS["bridge"], "prime": PRIME_SPEC}
FLAB = {k: v["label"] for k, v in FIX.items() if k.endswith("_fix")}
FT = _ev(FIX); FE = _enacted(FIX)
QR["fixes_granted_to_all"] = dict(labels=FLAB, worlds_32={}, as_enacted_16={})
for m in METRICS:
    for nm, T_ in (("worlds_32", FT), ("as_enacted_16", FE)):
        a = _reg(T_, m); b = _reg(T_, m, [p for p in T_ if p != "prime"])
        QR["fixes_granted_to_all"][nm][m] = dict(minimax=a["minimax"], minimax_excluding_hybrid=b["minimax"], by_plan=a["by_plan"], best_in_excluding_hybrid={p: v["worlds_best"] for p, v in b["by_plan"].items()},
            planA_fix_vs={p: dict(zip(("rival_wins", "planA_fix_wins"), _h2h(T_, p, "planA_fix", m))) for p in T_ if p != "planA_fix"})

# ---------------------------------------------------------------- R4. scale: authors' scale against two honest matches
_ra = run_plan(PLANS["planA"], *REFW); _paid = _ra["eq_cash"] + _ra["eq_vest"]
T_TAKE = float(_ra["take"][W32_].sum() / _ra["wd"]["Yw"][W32_].sum()); T_PAY = float(_paid[W32_].sum() / _ra["wd"]["Yw"][W32_].sum())
PS = np.where(YRS_C >= 2032, M.DIV_SHARE, 0.0)                       # READ: Plan A's own household share of what it collects, year by year
def _tk(sp): r_ = run_plan(sp, *REFW); return float(r_["take"][W32_].sum() / r_["wd"]["Yw"][W32_].sum())
def _py(sp): r_ = run_plan(sp, *REFW); return float((r_["eq_cash"] + r_["eq_vest"])[W32_].sum() / r_["wd"]["Yw"][W32_].sum())
def _mk(nm, v, payout):
    if nm == "levyubi": return dict(PLANS["levyubi"], tau=v, t0=2032, payout=payout)
    if nm == "levyindex": return dict(label="index share levy", kind="stake", theta=v, start=2032, cls="index", hold="standing", mode="levy", vested=True, payout=payout)
    if nm == "levyai": return dict(PLANS["levy50early"], theta=v, start=2032, payout=payout)
    return dict(PLANS["altman"], rate=v, t0=2032, payout=payout)
BND = {"levyubi": (0.005, 0.95), "levyindex": (0.005, 1.0), "levyai": (0.005, 1.0), "altman": (0.0005, 0.90)}
WHAT = {"levyubi": "capital-income levy rate", "levyindex": "share of all corporate equity", "levyai": "share of AI-firm equity", "altman": "annual share-and-land levy rate"}
def _match(kind):
    plans = {}; size = {}
    for nm, (lo, hi) in BND.items():
        if kind == "full": f_ = lambda v: _tk(_mk(nm, v, PS)) - T_TAKE; mk = lambda v: _mk(nm, v, PS)
        else: f_ = lambda v: _py(_mk(nm, v, None)) - T_PAY; mk = lambda v: _mk(nm, v, None)
        ok = f_(hi) > 0; v_ = _bq(f_, lo, hi, xtol=1e-5) if ok else hi
        plans["m_" + nm] = mk(v_); size[nm] = dict(parameter=WHAT[nm], value_needed=rnd(v_, 3), feasible=bool(ok), collected_share_of_GDP_2032_40=rnd(_tk(mk(v_)), 3), paid_out_share_of_GDP_2032_40=rnd(_py(mk(v_)), 3))
    return plans, size
MLAB2 = {"m_levyubi": "Capital-income levy + dividend", "m_levyindex": "Share levy on all companies", "m_levyai": "Share levy on AI firms (Sanders' base)", "m_altman": "Altman share-and-land levy"}
def _mreport(plans, size):
    P_ = {"none": PLANS["none"], "planA": PLANS["planA"]}; P_.update(plans); T_ = _ev(P_); E_ = _enacted(P_); out = dict(sizing=size, worlds_32={}, as_enacted_16={})
    for m in METRICS:
        for nm, tb in (("worlds_32", T_), ("as_enacted_16", E_)):
            a = _reg(tb, m); out[nm][m] = dict(minimax=a["minimax"], by_plan=a["by_plan"], vs_planA={p: dict(zip(("rival_wins", "planA_wins"), _h2h(tb, p, "planA", m))) for p in tb if p != "planA"})
    rw = wname(REFW); out["reference_world"] = {p: dict(payment_2035=rnd(T_[p][rw]["payment_per_adult_2035"], 0), median_2032_40=rnd(T_[p][rw][MED32], 3), median_2028_40=rnd(T_[p][rw][MED], 3),
        bottom_half_2028_40=rnd(T_[p][rw][METRICS[1]], 3), b50_share_2040=rnd(T_[p][rw]["b50_share_2040"], 3)) for p in T_}
    out["GDP_2040_authors_pace_no_cap_T"] = {p: rnd(T_[p][wname(("planA", False, False, False))]["GDP_2040"], 0) for p in T_}
    return out
_fp, _fs = _match("full"); _pp, _ps = _match("payout")
_mi = float(_ra["wd"]["Mi"][W32_].sum())
QR["scale"] = dict(planA_reference=dict(world=wname(REFW), collected_share_of_GDP_2032_40=rnd(T_TAKE, 3), paid_to_households_share_of_GDP_2032_40=rnd(T_PAY, 3),
        collected_share_of_machine_income_2032_40=rnd(float(_ra["take"][W32_].sum()) / _mi, 3), paid_share_of_machine_income_2032_40=rnd(float(_paid[W32_].sum()) / _mi, 3)),
    full_match_same_collected_same_paid_same_start=_mreport(_fp, _fs), payout_match_same_paid_same_start_rival_pays_all=_mreport(_pp, _ps))
# does any ranking flip between authors' scale and matched scale?  Order the instruments by head-to-head against Plan A and by mean regret.
_pairs = {"levyubi": "m_levyubi", "levy50early": "m_levyai", "altman": "m_altman"}
flips = {}
for m in (MED, MED32, METRICS[1]):
    flips[m] = {}
    for a_, b_ in _pairs.items():
        au = _h2h(TAB, a_, "planA", m)
        fm = QR["scale"]["full_match_same_collected_same_paid_same_start"]["worlds_32"][m]["vs_planA"][b_]; pm = QR["scale"]["payout_match_same_paid_same_start_rival_pays_all"]["worlds_32"][m]["vs_planA"][b_]
        tm = C["take_matched"]["head_to_head"][m][b_]
        flips[m][a_] = dict(authors_or_assumed_scale=dict(rival_wins=au[0], planA_wins=au[1]), first_pass_take_match=dict(rival_wins=tm["worlds_rival_beats_planA"], planA_wins=tm["worlds_planA_beats_rival"]),
                            full_match=fm, payout_match=pm)
QR["scale"]["head_to_head_against_planA_by_scale"] = flips

# ---------------------------------------------------------------- R5. Plan A's permit money on the only feasible timing
def _lagrun():
    t_ = _ev({"planA": PLANS["planA"], "prime": PRIME_SPEC}); r_ = run_plan(PLANS["planA"], *REFW)
    return t_, float(r_["eq_pa"][ix(2035)]), float(r_["take"][W32_][:-1].sum() / r_["wd"]["Mi"][W32_][:-1].sum()), float(r_["take"][ix(2035)] / r_["wd"]["Yw"][ix(2035)])
QR["permit_timing"] = {}
for lag in (0.5, 1.0):
    t_, d35, rm, r35 = _with(_lagrun, rp=dict(PERMIT_LAG=lag)); tb = dict(TAB); tb["planA"] = t_["planA"]; tb["prime"] = t_["prime"]
    o = dict(planA_dividend_2035=rnd(d35, 0), permit_revenue_over_machine_income_2032_39=rnd(rm, 2), permit_revenue_over_GDP_2035=rnd(r35, 3))
    for m in (MED, MED32):
        b = _reg(tb, m, [p for p in tb if p != "prime"]); o[m] = dict(planA_best_in_excluding_hybrid=b["by_plan"]["planA"]["worlds_best"], planA_max_regret=b["by_plan"]["planA"]["max_regret"],
            levy_vs_planA=_h2h(tb, "levyubi", "planA", m), altman_vs_planA=_h2h(tb, "altman", "planA", m), hybrid_max_regret=_reg(tb, m)["by_plan"]["prime"]["max_regret"],
            reference_world=dict(planA=rnd(tb["planA"][wname(REFW)][m], 3), levyubi=rnd(tb["levyubi"][wname(REFW)][m], 3), altman=rnd(tb["altman"][wname(REFW)][m], 3), sanders=rnd(tb["levy50early"][wname(REFW)][m], 3)))
    QR["permit_timing"][f"lag={lag}"] = o

# ---------------------------------------------------------------- R6. the stress tests Plan A faced, applied to the rivals
def _sv():
    tab = _ev(ALLP); out = {}
    for m in (MED, MED32):
        a = _reg(tab, m); b = _reg(tab, m, [p for p in tab if p != "prime"])
        out[m] = dict(minimax_excluding_hybrid=b["minimax"], best_in_excluding_hybrid={p: v["worlds_best"] for p, v in b["by_plan"].items() if v["worlds_best"]},
            planA_max_regret=b["by_plan"]["planA"]["max_regret"], levy_max_regret=b["by_plan"]["levyubi"]["max_regret"], altman_max_regret=b["by_plan"]["altman"]["max_regret"], hybrid_max_regret=a["by_plan"]["prime"]["max_regret"],
            levy_vs_planA=_h2h(tab, "levyubi", "planA", m), altman_vs_planA=_h2h(tab, "altman", "planA", m), sanders_vs_planA=_h2h(tab, "levy50early", "planA", m))
    return out
NETB = 0.6   # ASSUMED from memory, not opened this session: US net operating surplus is roughly 0.6 of gross capital income (consumption of fixed capital is about 16% of GDP)
STRESS_R = {
    "baseline": (None, None),
    "levies reach net income only (60% of gross on capital and machines)": (dict(NET_K=NETB, NET_M=NETB), None),
    "levies avoided 40%, permits not at all": (dict(AVOID_LEVY=0.40, AVOID_PERMIT=0.0), None),
    "permits avoided 40%, levies not at all": (dict(AVOID_LEVY=0.0, AVOID_PERMIT=0.40), None),
    "levies slow the machine build from 2029": (dict(PRE2032=True), None),
    "very strong behavioural response (EPS=2)": (None, dict(EPS=2.0)),
    "durability applied evenly: vesting fails and share levies stop accruing at decay": (dict(DECAY_STOPS_LEVY=True), dict(VEST_HOLDS=False)),
    "permit timing feasible (lag 1)": (dict(PERMIT_LAG=1.0), None),
    "everything against the levies at once": (dict(NET_K=NETB, NET_M=NETB, AVOID_LEVY=0.40, AVOID_PERMIT=0.0, PRE2032=True, DECAY_STOPS_LEVY=True), dict(EPS=1.0, VEST_HOLDS=False, BOTTLENECK_K=True, Z_MEASURED_BASE=True)),
    "everything against the permit at once": (dict(PERMIT_LAG=1.0, AVOID_PERMIT=0.40, AVOID_LEVY=0.0), dict(G_UNCAPPED=16.0)),
}
QR["stress_tests_applied_to_rivals"] = {k: _with(_sv, rp=v[0], cp=v[1]) for k, v in STRESS_R.items()}

# ---------------------------------------------------------------- R7. the rivals' own arithmetic
SAND_RULE = dict(PLANS["levy50early"], payrule="5pct_mv", label="Sanders on the bill's own payout rule (5% of fund value, no sale of shares)")
sa = {}
for pn in PACE_C:
    a_ = run_plan(PLANS["levy50early"], pn, False, False, False); b_ = run_plan(SAND_RULE, pn, False, False, False)
    sa[pn] = dict(fund_value_T=b_["info"]["fund_value_T"], full_income_per_adult={y: rnd(a_["eq_pa"][ix(y)], 0) for y in YSHOW}, bill_rule_per_adult={y: rnd(b_["eq_pa"][ix(y)], 0) for y in YSHOW},
                  share_of_fund_income_paid_out_2035=rnd(b_["eq_pa"][ix(2035)] / max(a_["eq_pa"][ix(2035)], 1e-9), 3))
_st = _ev({"sanders_rule": SAND_RULE})
QR["sanders_arithmetic"] = dict(READ=dict(fund_value_T=7.0, payout_rate=0.05, per_person_claimed=1000), DERIVED=dict(payout_B=350.0, per_resident_340M=rnd(350e9 / 340e6, 0), per_adult_299M=rnd(350e9 / 299e6, 0),
        implied_value_of_covered_firms_T=14.0, with_Altmans_own_15pct_fall_in_value_per_resident=rnd(0.85 * 350e9 / 340e6, 0)),
    model_by_pace_no_cap=sa, bill_rule_vs_planA={m: _h2h(dict(TAB, sanders_rule=_st["sanders_rule"]), "sanders_rule", "planA", m) for m in (MED, MED32)},
    note="The bill pays 5% of market value and forbids selling shares (READ), so cash must come from dividends or from other appropriations. In the model the payout is capped at the stake's income.")
_aw = cmp_world("cowen", False, False); _ai = _class_income(_aw, "index", False); _ar = run_plan(PLANS["altman"], "cowen", False, False, False)
QR["altman_arithmetic"] = dict(READ=dict(company_value_T=50.0, land_value_T=30.0, doubling="both double in a decade", fall_from_tax=0.15, adults_M=250, per_adult_a_decade_on=13500),
    DERIVED_own_figures_per_adult=rnd(0.025 * (100 + 60) * 0.85 * 1e12 / 250e6, 0),
    what_the_13500_is="the value of each year's levy handed out (a flow of new shares and land-tax cash), not the income on an accumulated stake",
    model_cowen_no_cap={y: dict(income_on_accumulated_stake_plus_land_cash=rnd(_ar["eq_pa"][ix(y)], 0), value_of_that_years_share_levy_plus_land_cash=rnd((0.025 * _mv(_aw, _ai, ix(y)) + _ar["eq_cash"][ix(y)]) * SCALE_C, 0),
                             accumulated_public_stake=rnd(1 - 0.975 ** (y - 2027), 3)) for y in (2030, 2035, 2037, 2040)},
    model_company_value_2027_T=rnd(_mv(_aw, _ai, ix(2027)), 1))
QR["openai_arithmetic"] = dict(READ=dict(stake=0.05, value_B=42.6, valuation_B=852.0), DERIVED=dict(per_adult_one_time=rnd(42.6e9 / 299e6, 0), per_adult_a_year_at_5pct_payout=rnd(0.05 * 42.6e9 / 299e6, 2)),
    model_gift_all_named_labs_per_adult={pn: {y: rnd(run_plan(PLANS["gift5"], pn, False, False, False)["eq_pa"][ix(y)], 0) for y in YSHOW} for pn in PACE_C})
_bw = run_plan(PLANS["bridge"], "planA", False, False, False)
QR["bridge_arithmetic"] = dict(model_cost_share_of_GDP_authors_pace={y: rnd(_bw["tcost"][ix(y)] / _bw["wd"]["Yw"][ix(y)], 4) for y in YSHOW}, model_cost_T_authors_pace={y: rnd(_bw["tcost"][ix(y)], 2) for y in YSHOW})
tr = {}
for pn in PACE_C:
    a_ = run_plan(PLANS["tiers"], pn, False, False, False); b_ = run_plan(FIX["tiers_fix"], pn, False, False, False)
    tr[pn] = dict(tier2_year=a_["info"]["tier2_year"], tier3_year=a_["info"]["tier3_year"], displaced_60K_real_income_as_modeled={y: rnd(a_["arch"]["displaced worker ($60K)"][ix(y)], 0) for y in YSHOW},
                  with_tier1_accounts={y: rnd(b_["arch"]["displaced worker ($60K)"][ix(y)], 0) for y in YSHOW}, cost_share_of_GDP={y: rnd(a_["tcost"][ix(y)] / a_["wd"]["Yw"][ix(y)], 4) for y in YSHOW})
QR["tiers_arithmetic"] = dict(READ="trigger levels only (about 5%, about 10%, above historical peaks); no benefit level, rate or date", by_pace_no_cap=tr)

# ---------------------------------------------------------------- R8. what the hybrid's parts do, and size against regret
def _size(sp):
    v = []
    for wk in WORLDS:
        r_ = run_plan(sp, *wk); v.append(float((r_["take"][W_YEARS].sum() + r_["tcost"][W_YEARS].sum()) / r_["wd"]["Yw"][W_YEARS].sum()))
    return float(np.mean(v)), float(max(v))
sz = {p: _size(sp) for p, sp in ALLP.items()}
_rg0 = _reg(TAB, MED)
QR["size_and_regret"] = {p: dict(mean_share_of_GDP_handled_2028_40=rnd(sz[p][0], 3), largest=rnd(sz[p][1], 3), mean_regret_median=_rg0["by_plan"][p]["mean_regret"], max_regret_median=_rg0["by_plan"][p]["max_regret"]) for p in ALLP}
_x = np.array([sz[p][0] for p in ALLP]); _y = np.array([_rg0["by_plan"][p]["mean_regret"] for p in ALLP])
QR["size_and_regret_rank_correlation"] = rnd(float(np.corrcoef(np.argsort(np.argsort(_x)), np.argsort(np.argsort(_y)))[0, 1]), 2)
_pn = _ev({"prime_noA": PRIME_NOA})["prime_noA"]
QR["hybrid_parts"] = dict(
    in_cap_worlds_hybrid_over_hybrid_without_permit_auction={wname(wk): rnd(TAB["prime"][wname(wk)][MED] / _pn[wname(wk)][MED], 3) for wk in WORLDS if wk[1]},
    as_enacted_hybrid_with_cap_over_hybrid_without_cap={k: rnd(EN["prime"][k][MED] / EN["prime_noA"][k][MED], 3) for k in EN["prime"]},
    as_enacted_GDP_2040_with_cap_over_without={k: rnd(EN["prime"][k]["GDP_2040"] / EN["prime_noA"][k]["GDP_2040"], 3) for k in EN["prime"]})
RES["comparison_referee"] = QR

# ---------------------------------------------------------------- tables
def _p(v, n=0): return f"{100*v:.{n}f}%"
T = ["# Referee tables for the comparison (generated by `make`; do not edit by hand)", "",
     "Source: `results.json -> comparison_referee`, written by `code/compare_referee.py`.", ""]
T += ["## R1. Every plan in the same units: what it collects and pays, deal holding, in the world the plan itself creates", "",
      "Plan A and the hybrid are shown under their cap; every other plan with no cap. Each cell: collected as a share of GDP / collected as a share of machine income / paid per adult. For the tiers and the bridge the first figure is the programme's cost as a share of GDP.", ""]
for pn in PACE_C:
    T += [f"**{PACE_LABEL[pn]}**", "", "| Plan | " + " | ".join(str(y) for y in YSHOW) + " |", "|---|" + "---|" * len(YSHOW)]
    for p in ORDER:
        cells = []
        for y in YSHOW:
            c = conv[p][pn][y]
            cells.append(f"cost {_p(c['targeted_cost_share_of_GDP'],1)}" + (f" / {_usd(c['paid_per_adult'])}" if c["paid_per_adult"] > 0.5 else "") if p in ("tiers", "bridge") else f"{_p(c['collected_share_of_GDP'],1)} / {_p(c['collected_share_of_machine_income'])} / {_usd(c['paid_per_adult'])}")
        T.append(f"| {SHORT[p]} | " + " | ".join(cells) + " |")
    T += [""]
T += ["## R2. As enacted: Plan A and the hybrid bring the cap, every rival runs without one (16 scenarios: pace x deal x churn)", "",
      "| Plan | Median welfare 2028-40: max regret / mean / best-in | Median 2032-40: max / mean / best-in | Bottom half: max / mean / best-in | Worst-off: max / mean / best-in | Best-in with both hybrids excluded (median 28-40 / 32-40) | Beats Plan A, median 28-40 / 32-40 (of 16) |", "|---|---|---|---|---|---|---|"]
for p in ORDER + ["prime_noA"]:
    c = lambda m: "{max_regret:.2f} / {mean_regret:.2f} / {worlds_best}".format(**QR["as_enacted"][m]["by_plan"][p])
    ex = " / ".join(str(QR["as_enacted"][m]["by_plan_excluding_hybrids"].get(p, {}).get("worlds_best", "-")) for m in (MED, MED32))
    vs = "-" if p == "planA" else " / ".join(str(QR["as_enacted"][m]["planA_vs"][p]["rival_wins"]) for m in (MED, MED32))
    T.append(f"| {_lab(p, XLAB)} | {c(MED)} | {c(MED32)} | {c(METRICS[1])} | {c(METRICS[2])} | {ex} | {vs} |")
T += ["", "Authors' pace, deal holds, old equity keeps value, each plan in its own world:", "", "| Plan | Median welfare 2028-40 | 2032-40 | GDP 2040, $T | Worst-off real income |", "|---|---|---|---|---|"]
for p in ORDER + ["prime_noA"]:
    v = QR["as_enacted"]["levels_authors_pace_holds_keeps"][p]; T.append(f"| {_lab(p, XLAB)} | {v['median_2028_40']:.2f} | {v['median_2032_40']:.2f} | {v['GDP_2040_T']:.0f} | {_usd(v['worst_off'])} |")
T += ["", "## R3. The fixes granted to Plan A, granted to everyone", "",
      "| Plan | 32 worlds, median 2028-40: max regret / mean / best-in | 32 worlds, worst-off: max / mean | As enacted (16), median 2028-40: max / mean / best-in | Beats fixed Plan A: 32 worlds / as enacted |", "|---|---|---|---|---|"]
for p in FIX:
    a = QR["fixes_granted_to_all"]["worlds_32"][MED]["by_plan"][p]; w = QR["fixes_granted_to_all"]["worlds_32"][METRICS[2]]["by_plan"][p]; e = QR["fixes_granted_to_all"]["as_enacted_16"][MED]["by_plan"][p]
    vs = "-" if p == "planA_fix" else f"{QR['fixes_granted_to_all']['worlds_32'][MED]['planA_fix_vs'][p]['rival_wins']} / {QR['fixes_granted_to_all']['as_enacted_16'][MED]['planA_fix_vs'][p]['rival_wins']}"
    T.append(f"| {_lab(p, FLAB)} | {a['max_regret']:.2f} / {a['mean_regret']:.2f} / {a['worlds_best']} | {w['max_regret']:.2f} / {w['mean_regret']:.2f} | {e['max_regret']:.2f} / {e['mean_regret']:.2f} / {e['worlds_best']} | {vs} |")
rf = QR["scale"]["planA_reference"]
T += ["", "## R4. Scale: the instrument separated from the ambition", "",
      f"Plan A in its own world (authors' pace, cap binds, deal holds), 2032-40: collects {_p(rf['collected_share_of_GDP_2032_40'],1)} of GDP, which is {_p(rf['collected_share_of_machine_income_2032_40'])} of machine income, and pays households {_p(rf['paid_to_households_share_of_GDP_2032_40'],1)} of GDP ({_p(rf['paid_share_of_machine_income_2032_40'])} of machine income).", "",
      "*Full match*: the rival starts in 2032, collects the same share as Plan A and pays out Plan A's own household share year by year. *Payout match*: the rival starts in 2032, pays out everything, and is sized to pay what Plan A pays.", ""]
for key, ttl in (("full_match_same_collected_same_paid_same_start", "Full match"), ("payout_match_same_paid_same_start_rival_pays_all", "Payout match")):
    blk = QR["scale"][key]
    T += [f"**{ttl}**", "", "| Rival | Size needed | Feasible | Collected / paid, share of GDP | 32 worlds: beats Plan A / loses (median 28-40) | same, 2032-40 | As enacted (16): beats / loses (median 28-40) | same, 2032-40 | Plan A's own world: median 2032-40 (Plan A = " + f"{blk['reference_world']['planA']['median_2032_40']:.2f}" + ") | GDP 2040, authors' pace, no cap, $T |", "|---|---|---|---|---|---|---|---|---|---|"]
    for nm in BND:
        s_ = blk["sizing"][nm]; mp = "m_" + nm
        g = lambda tb, m: f"{blk[tb][m]['vs_planA'][mp]['rival_wins']} / {blk[tb][m]['vs_planA'][mp]['planA_wins']}"
        T.append(f"| {MLAB2[mp]} | {WHAT[nm]} {_p(s_['value_needed'],1)} | {'yes' if s_['feasible'] else 'no'} | {_p(s_['collected_share_of_GDP_2032_40'],1)} / {_p(s_['paid_out_share_of_GDP_2032_40'],1)} | {g('worlds_32', MED)} | {g('worlds_32', MED32)} | {g('as_enacted_16', MED)} | {g('as_enacted_16', MED32)} | {blk['reference_world'][mp]['median_2032_40']:.2f} | {blk['GDP_2040_authors_pace_no_cap_T'][mp]:.0f} |")
    T += [""]
T += ["Head-to-head against Plan A by scale (worlds the rival wins / worlds Plan A wins, of 32):", "", "| Rival | Metric | Authors' or assumed scale | First-pass take match | Full match | Payout match |", "|---|---|---|---|---|---|"]
for m in (MED, MED32, METRICS[1]):
    for a_ in _pairs:
        f = flips[m][a_]; T.append(f"| {SHORT[a_]} | {MLAB[m]} | {f['authors_or_assumed_scale']['rival_wins']} / {f['authors_or_assumed_scale']['planA_wins']} | {f['first_pass_take_match']['rival_wins']} / {f['first_pass_take_match']['planA_wins']} | {f['full_match']['rival_wins']} / {f['full_match']['planA_wins']} | {f['payout_match']['rival_wins']} / {f['payout_match']['planA_wins']} |")
T += ["", "## R5. Plan A's permit money by timing convention (32 worlds, hybrid excluded from best-in counts)", "",
      "| Lag | Plan A cheque 2035 | Permit revenue / machine income 2032-39 | Plan A best-in: median 28-40 / 32-40 | Capital levy beats Plan A / loses, 2032-40 | Altman beats / loses, 2032-40 | Plan A's own world, median 2032-40: Plan A / capital levy / Altman / Sanders |", "|---|---|---|---|---|---|---|"]
for k, o in QR["permit_timing"].items():
    rw = o[MED32]["reference_world"]
    T.append(f"| {k} | {_usd(o['planA_dividend_2035'])} | {o['permit_revenue_over_machine_income_2032_39']:.2f} | {o[MED]['planA_best_in_excluding_hybrid']} / {o[MED32]['planA_best_in_excluding_hybrid']} | {o[MED32]['levy_vs_planA'][0]} / {o[MED32]['levy_vs_planA'][1]} | {o[MED32]['altman_vs_planA'][0]} / {o[MED32]['altman_vs_planA'][1]} | {rw['planA']:.2f} / {rw['levyubi']:.2f} / {rw['altman']:.2f} / {rw['sanders']:.2f} |")
T += ["", "## R6. Plan A's stress tests applied to the rivals (32 worlds; rivals at authors' or assumed scale)", "",
      "| Variant | Smallest worst case, hybrid excluded (28-40 / 32-40) | Worlds won, hybrid excluded (28-40) | Max regret with the hybrid excluded: Plan A / capital levy / Altman; then the hybrid's own (28-40) | Capital levy beats Plan A / loses (28-40; 32-40) | Altman beats / loses (28-40; 32-40) | Sanders beats / loses (28-40) |", "|---|---|---|---|---|---|---|"]
for k, o in QR["stress_tests_applied_to_rivals"].items():
    a = o[MED]; b = o[MED32]
    T.append(f"| {k} | {SHORT[a['minimax_excluding_hybrid']]} / {SHORT[b['minimax_excluding_hybrid']]} | " + ", ".join(f"{SHORT[p]} {n}" for p, n in a["best_in_excluding_hybrid"].items()) +
             f" | {a['planA_max_regret']:.2f} / {a['levy_max_regret']:.2f} / {a['altman_max_regret']:.2f} / {a['hybrid_max_regret']:.2f} | {a['levy_vs_planA'][0]} / {a['levy_vs_planA'][1]}; {b['levy_vs_planA'][0]} / {b['levy_vs_planA'][1]} | {a['altman_vs_planA'][0]} / {a['altman_vs_planA'][1]}; {b['altman_vs_planA'][0]} / {b['altman_vs_planA'][1]} | {a['sanders_vs_planA'][0]} / {a['sanders_vs_planA'][1]} |")
T += ["", "## R7. The rivals' own arithmetic", "", "**Sanders, S. 4825.** READ: fund worth $7 trillion, pays 5 percent of market value a year, more than $1,000 a person, no sale of shares. DERIVED: $350 billion a year, "
      f"${QR['sanders_arithmetic']['DERIVED']['per_resident_340M']:.0f} per resident, ${QR['sanders_arithmetic']['DERIVED']['per_adult_299M']:.0f} per adult; the arithmetic is right. Payment per adult in the model, no cap, deal holds:", "",
      "| Pace | Credited in the first comparison (the stake's full income) 2028 / 2030 / 2035 / 2040 | On the bill's own rule (5% of fund value, capped at fund income) | Share of fund income paid out, 2035 |", "|---|---|---|---|"]
for pn in PACE_C:
    v = sa[pn]; T.append(f"| {PACE_LABEL[pn]} | " + " / ".join(_usd(v["full_income_per_adult"][y]) for y in (2028, 2030, 2035, 2040)) + " | " + " / ".join(_usd(v["bill_rule_per_adult"][y]) for y in (2028, 2030, 2035, 2040)) + f" | {_p(v['share_of_fund_income_paid_out_2035'])} |")
aa = QR["altman_arithmetic"]
T += ["", f"**Altman, 2021.** READ: $50T of companies and $30T of land, both doubling in a decade, a 15 percent fall in values, 250 million adults, about $13,500 each. DERIVED from his own figures: ${aa['DERIVED_own_figures_per_adult']:.0f}; the arithmetic is right. His figure is the value of each year's levy handed out, not income on a stake. In the model (Cowen pace, no cap):", "",
      "| Year | Public stake accumulated | Model payment: income on the accumulated stake + land cash | Altman's concept: that year's 2.5% of company value + land cash |", "|---|---|---|---|"]
for y, v in aa["model_cowen_no_cap"].items(): T.append(f"| {y} | {_p(v['accumulated_public_stake'],1)} | {_usd(v['income_on_accumulated_stake_plus_land_cash'])} | {_usd(v['value_of_that_years_share_levy_plus_land_cash'])} |")
oa = QR["openai_arithmetic"]; ba = QR["bridge_arithmetic"]
T += ["", f"**OpenAI's offer.** READ: 5 percent of OpenAI, $42.6 billion. DERIVED: ${oa['DERIVED']['per_adult_one_time']:.0f} per adult once, or ${oa['DERIVED']['per_adult_a_year_at_5pct_payout']:.2f} a year at a 5 percent payout. The model is more generous than the offer: it gives the fund 5 percent of every named developer.", "",
      f"**A 75 percent wage bridge.** Model cost at the authors' pace, no cap: " + ", ".join(f"{y}: ${ba['model_cost_T_authors_pace'][y]}T ({_p(ba['model_cost_share_of_GDP_authors_pace'][y],1)} of GDP)" for y in YSHOW) + ".", "",
      "**Anthropic and DeepMind tiers.** READ: trigger levels only. Real income of a displaced $60,000 worker, no cap, deal holds; as first modeled, then with Tier 1 capital accounts seeded in 2027 (10 percent of AI firms, ASSUMED):", "",
      "| Pace | Tier 2 / Tier 3 year | As first modeled 2030 / 2032 / 2035 / 2040 | With Tier 1 accounts | Cost, share of GDP 2032 / 2035 / 2040 |", "|---|---|---|---|---|"]
for pn in PACE_C:
    v = tr[pn]; T.append(f"| {PACE_LABEL[pn]} | {v['tier2_year']} / {v['tier3_year']} | " + " / ".join(_usd(v["displaced_60K_real_income_as_modeled"][y]) for y in (2030, 2032, 2035, 2040)) + " | " + " / ".join(_usd(v["with_tier1_accounts"][y]) for y in (2030, 2032, 2035, 2040)) + " | " + " / ".join(_p(v["cost_share_of_GDP"][y], 1) for y in (2032, 2035, 2040)) + " |")
T += ["", "## R8. Size against regret, and what the hybrid's parts do", "", f"Rank correlation between a plan's size and its mean regret across the twelve plans: {QR['size_and_regret_rank_correlation']}.", "",
      "| Plan | Share of GDP the plan handles, 2028-40, mean over 32 worlds | Largest | Mean regret, median welfare | Max regret |", "|---|---|---|---|---|"]
for p in ORDER:
    v = QR["size_and_regret"][p]; T.append(f"| {SHORT[p]} | {_p(v['mean_share_of_GDP_handled_2028_40'],1)} | {_p(v['largest'],1)} | {v['mean_regret_median']:.2f} | {v['max_regret_median']:.2f} |")
hp = QR["hybrid_parts"]; _v1 = list(hp["in_cap_worlds_hybrid_over_hybrid_without_permit_auction"].values()); _byp = lambda d, pn: [v for k, v in d.items() if k.startswith(pn + "|")]
T += ["", "Hybrid with the permit auction against the same package without it, both under the cap (median welfare 2028-40, ratio): " + "; ".join(f"{PACE_LABEL[pn]} {min(_byp(hp['in_cap_worlds_hybrid_over_hybrid_without_permit_auction'], pn)):.2f} to {max(_byp(hp['in_cap_worlds_hybrid_over_hybrid_without_permit_auction'], pn)):.2f}" for pn in PACE_C) + ".", "",
      "Hybrid with cap and permits against the same levy package with no cap at all (as enacted, ratio of median welfare 2028-40; ratio of 2040 GDP): " + "; ".join(f"{PACE_LABEL[pn]} {min(_byp(hp['as_enacted_hybrid_with_cap_over_hybrid_without_cap'], pn)):.2f} to {max(_byp(hp['as_enacted_hybrid_with_cap_over_hybrid_without_cap'], pn)):.2f}; GDP {min(_byp(hp['as_enacted_GDP_2040_with_cap_over_without'], pn)):.2f}" for pn in PACE_C) + ".", ""]
open(os.path.join(ROOT, "COMPARE-REFEREE-TABLES.md"), "w").write("\n".join(T) + "\n")
