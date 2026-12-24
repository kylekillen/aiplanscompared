# What a plan's borrowing costs : a named sensitivity, off in every published figure.  exec'd at the
# end of site_arm.py after drift_arm.py, so it runs in the site's configuration.  Adds site/borrowing_costs only; restores its
# switches.  Mechanism and sources: compare.py CROWD block.
_BC_SET = {     # kappa: investment lost per dollar of extra deficit; slope: interest (as a fraction) per point of extra debt over income; machines: building slows too; buy: a fund's purchase crowds out like any other deficit
    "off": None,
    "low": dict(kappa=0.15, slope=0.0002, machines=False, buy=False),       # READ Huntley 2014, small end; READ Neveu and Schafer 2024
    "central": dict(kappa=0.33, slope=0.0002, machines=False, buy=False),   # READ Huntley 2014, central; READ Neveu and Schafer 2024
    "before_interest": dict(kappa=0.33, slope=0.0002, machines=False, buy=False, interest=False),   # as central, but interest on the extra debt takes nothing out of investment (it still adds to the debt)
    "high": dict(kappa=0.50, slope=0.0004, machines=True, buy=True),        # READ Huntley 2014, large end; READ Laubach 2009, top of 3 to 4; ASSUMED: machine building slows in the same proportion as ordinary investment
}
_BC_WL = dict(SITE_PACES, fizzle="cowen")
_BC_YRS = (2030, 2035, 2040)
_BC_BASE = {}
def _bc_next(Y): return np.append(Y, Y[-1] * Y[-1] / Y[-2])      # output at the start of each year and one year past the end (cmp_world's own rule)

def _bc_debt(res, slope=0.0, base=None):
    """The debt path of a run ($T at the start of each year, and one year past the end), run_plan's rule, with the interest rate raised by
    slope times the extra debt over income (against base, the no-plan run of the same world)."""
    wd = res["wd"]; KIn = np.maximum(wd["Yw"] - wd["W"] - res["take"], 0.0); rev = CP["TAU_LAB"] * wd["W"] + CP["TAU_CAP"] * KIn
    spend = (rev[0] + PRIM_DEF * wd["Yw"][0]) * (1 + CP["SPEND_G"]) ** np.arange(TC)
    D = DEBT0; out = []; rate = []
    for t in range(TC):
        out.append(D); x = 0.0 if base is None else D / wd["Y"][t] - base[t]
        r_ = max(max(wd["g"][t], 0.02) + slope * 100 * x, 0.0); rate.append(r_)
        D = max(D * (1 + r_) + spend[t] - rev[t] - res["plan_net"][t], 0.0)
    return np.array(out + [D]), np.array(rate)

def _bc_base(pc, cap, stress):
    """Debt over income, by year, in the same world (same cap) with no plan: the published accounts."""
    k = (pc, cap, stress)
    if k not in _BC_BASE:
        r0 = run_plan(PLANS["none"], pc, cap, False, False, stress); D, _ = _bc_debt(r0); q = D / _bc_next(r0["wd"]["Y"])
        assert np.allclose(q[:-1], r0["debt_gdp"], rtol=1e-9), "borrowing: the debt rule no longer matches run_plan"
        _BC_BASE[k] = q
    return _BC_BASE[k]

def _bc_invest(wd): return np.array(wd["sv"])      # the run's own saving rate, after its taxes on capital

def _bc_solve(sp, pc, stress, st, lcase, decay=False, churn=False):
    """Find the investment a plan's extra deficits take out, given that less capital changes the deficits: repeat until the path settles.
    Extra debt = the gap between the plan's debt over income and the no-plan run's, times the plan's income.  Ratios, not dollars: the debt's
    interest rate follows each run's own growth, so a plan whose tax slows growth would otherwise seem to borrow less than no plan."""
    CROWD[0] = MSLOW[0] = FUND_SPREAD[0] = None
    if st is None: res = _site_run(sp, pc, decay, churn, lcase, stress); D, rt = _bc_debt(res); return res, D, rt, np.zeros(TC), 0
    base = _bc_base(pc, _capped(sp), stress); c = np.zeros(TC); ms = np.ones(TC); fs = None; buy = str(sp.get("mode", "")).startswith("buy")
    for it in range(300):
        CROWD[0] = tuple(c); MSLOW[0] = tuple(ms) if st["machines"] else None; FUND_SPREAD[0] = fs
        res = _site_run(sp, pc, decay, churn, lcase, stress); wd = res["wd"]; D, rt = _bc_debt(res, st["slope"], base)
        Yx = _bc_next(wd["Y"]); X_ = (D / Yx - base) * Yx; ex = np.diff(X_)
        if not st.get("interest", True): ex = ex - rt * X_[:-1]
        if buy:      # the purchase swaps bonds for shares: the sellers have the money to invest again, so only the high setting counts it as crowding out (spread over five years)
            P = res["info"]["price_paid_T"]; s0 = ix(sp["start"]); fs = st["slope"] * 100 * P / wd["Yw"] * (YRS_C >= sp["start"])
            if st["buy"]: ex = ex + np.array([P / 5.0 if s0 <= t < s0 + 5 else 0.0 for t in range(TC)])
        c1 = st["kappa"] * ex / wd["Y"]; ms1 = np.clip(1 - np.maximum(c1, 0.0) / _bc_invest(wd), 0.0, 1.0)
        gap = max(float(np.max(np.abs(c1 - c))), float(np.max(np.abs(ms1 - ms))) if st["machines"] else 0.0)
        if gap < 5e-6: break
        w = 1.0 if it < 12 else (0.5 if it < 30 else (0.15 if it < 80 else 0.04)); c = c + w * (c1 - c); ms = ms + w * (ms1 - ms)      # the last digits wander because the household step counts whole groups
    assert gap < 1e-4, ("borrowing: did not settle", sp.get("label"), pc, stress, st, decay, churn, lcase, gap)
    return res, D, rt, c, it + 1
def _bc_clear(): CROWD[0] = MSLOW[0] = FUND_SPREAD[0] = None

def _bc_run(sp, wl, name):
    st = _BC_SET[name]; pc = _BC_WL[wl]; stress = wl == "fizzle"; lc = "central" if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else None
    base = _bc_base(pc, _capped(sp), stress)
    try:
        res, D, rt, c, its = _bc_solve(sp, pc, stress, st, lc); cls, pl = site_one(sp, pc, False, False, lc, stress)      # the same run, for the households
    finally: _bc_clear()
    wd = res["wd"]; q = D[:-1] / wd["Y"]; inv = _bc_invest(wd)
    return dict(households={k: _sig(cls[k][0][0][-1]) for k in SITE_CLASSES}, worst_year={k: _sig(np.nanmin(cls[k][0][0][W_YEARS])) for k in SITE_CLASSES}, output_2040_T=float(wd["Y"][-1]),
                debt_over_income_2040=rnd(q[-1], 3), extra_debt_over_income={str(y): rnd(q[ix(y)] - base[ix(y)], 3) for y in _BC_YRS},
                interest_rate_2040=rnd(rt[-1], 4), added_interest_points_2040=rnd(100 * (rt[-1] - max(wd["g"][-1], 0.02)), 2),
                investment_taken_share_of_income={str(y): rnd(c[ix(y)], 4) for y in _BC_YRS}, investment_share_without_it_2040=rnd(inv[-1], 3), years_investment_at_zero=int(np.sum(c >= inv)), rounds=its,
                interest_share_of_extra_deficit_2040=None if st is None else _bc_ishare(D, rt, base, wd))
def _bc_ishare(D, rt, base, wd):
    Yx = _bc_next(wd["Y"]); X_ = (D / Yx - base) * Yx; ex = np.diff(X_)[-1]
    return rnd(rt[-1] * X_[-2] / ex, 3) if abs(ex) > 1e-6 * wd["Y"][-1] else None

def _bc_pair(wl, name):
    """The composite over Altman's fund, run by run, as site/paired_composite_vs_altman (every paired run, every household), with the cost of borrowing on both sides."""
    st = _BC_SET[name]; pc = _BC_WL[wl]; stress = wl == "fizzle"; acc = {c: {m: [] for m in ("in_2030", "in_2035", "in_2040", "worst_year_2028_40")} for c in SITE_CLASSES[:5]}
    def one(sp, decay, churn, lc):
        try: _bc_solve(sp, pc, stress, st, lc, decay, churn); return site_one(sp, pc, decay, churn, lc, stress)[0]
        finally: _bc_clear()
    for decay in ((False,) if stress else (False, True)):
        for churn in (False, True):
            for lc in (None, "low", "central", "high"):
                cA = one(SP_OWN["pick"][0][1], decay, churn, lc)
                for dB, spB in SP_OWN["altman"]:
                    if not decay and (spB.get("decay_stops_levy") or spB.get("vest_cut")): continue
                    cB = one(spB, decay, churn, lc)
                    for c in acc:
                        pa, pb_ = cA[c][0][0], cB[c][0][0]
                        for y in _PYEARS: acc[c][f"in_{y}"].append(float(pa[ix(y)] / pb_[ix(y)]))
                        acc[c]["worst_year_2028_40"].append(float(np.nanmin(pa[W_YEARS]) / np.nanmin(pb_[W_YEARS])))
    return {c: {m: dict(low=_sig(min(v)), middle=_sig(float(np.median(v))), high=_sig(max(v)), runs=len(v),
                        reading=("composite ahead in every paired run" if min(v) > 1.02 else "Altman's fund ahead in every paired run" if max(v) < 0.98 else "mixed or within 2 percent")) for m, v in ms.items()} for c, ms in acc.items()}

_BC = {"note": ("What a plan's borrowing costs : a named sensitivity, off in every published figure. A plan's extra debt is the gap "
                "between its debt over income and that of the same world (same cap) with no plan, times its income. kappa: dollars of ordinary investment lost per dollar "
                "of extra deficit, interest included (a plan that lowers the deficit adds investment). slope: added interest, as a fraction, per point of extra debt "
                "over income. households: 2040 income as a multiple of the same household's 2025 income; the program holds, owners keep, a middling share escapes "
                "(as site/human_services). worst_year: the lowest year of 2028-40. fizzle: jobs go, no boom. designs: every design of the plans that pay from borrowing. "
                "paired: the composite over Altman's fund in every paired run, as site/paired_composite_vs_altman."),
       "settings": {k: v for k, v in _BC_SET.items() if v}, "runs": {}, "ranks": {}, "designs": {}, "paired": {}, "unranked": sorted(_SG_UNRANKED)}
_BC["settings_shown"] = {k: dict(cents_per_dollar=rnd(100 * v["kappa"], 0), interest_points_per_100_points_of_debt=rnd(1e4 * v["slope"], 0)) for k, v in _BC_SET.items() if v}
_BC_BORROWERS = ("nit", "job_guarantee", "bridge", "tiers", "wealth_fund")
_WCACHE.clear(); CONSENSUS = None; run_plan(PLANS["none"], "cowen", False, False, False)      # the fund's 2027 price is set in the published world
for _wl in _BC_WL: _gdp_noplan(_BC_WL[_wl]); [_bc_base(_BC_WL[_wl], cp_, _wl == "fizzle") for cp_ in (False, True)]
for _n in _BC_SET:
    _BC["runs"][_n] = {wl: {pk: _bc_run(SP_OWN[pk][0][1], wl, _n) for pk in SP_OWN} for wl in _BC_WL}
    _BC["ranks"][_n] = {wl: {c: _ii_rank({pk: _BC["runs"][_n][wl][pk]["households"][c] for pk in SP_OWN}) for c in _SG_CLS} for wl in _BC_WL}
    if _n != "low":
        _BC["designs"][_n] = {wl: {pk: [dict(_bc_run(sp, wl, _n), design=d) for d, sp in SP_OWN[pk]] for pk in _BC_BORROWERS} for wl in _BC_WL}; _WCACHE.clear()
        _BC["paired"][_n] = {wl: _bc_pair(wl, _n) for wl in _BC_WL}
    _WCACHE.clear()
_bc_clear(); _WCACHE.clear()

for _wl in SITE_PACES:      # the 'off' row is the published model
    for _pk in SP_OWN:
        for _c in SITE_CLASSES: assert _BC["runs"]["off"][_wl][_pk]["households"][_c] == _HS["plans"]["off"][_wl][_pk][_c], f"borrowing: off-run differs {_wl} {_pk} {_c}"
for _wl in _BC_WL:
    _p0 = ST["paired_composite_vs_altman"]["own_scale"]["fizzle_jobs_go_no_boom" if _wl == "fizzle" else _wl]
    for _c in SITE_CLASSES[:5]:
        for _m, _v in _BC["paired"]["off"][_wl][_c].items(): assert all(_v[k] == _p0[_c][_m][k] for k in ("low", "middle", "high", "runs", "reading")), f"borrowing: off pairs differ {_wl} {_c} {_m}"
    for _n in _BC_SET: assert _BC["runs"][_n][_wl]["none"]["households"] == _BC["runs"]["off"][_wl]["none"]["households"], f"borrowing: no plan moved {_n} {_wl}"
_BC["change_vs_published"] = {n: {wl: {pk: dict(output=rnd(_BC["runs"][n][wl][pk]["output_2040_T"] / _BC["runs"]["off"][wl][pk]["output_2040_T"] - 1, 4),
        **{c: _hs_chg(_BC["runs"][n][wl][pk]["households"][c], _BC["runs"]["off"][wl][pk]["households"][c]) for c in SITE_CLASSES}) for pk in SP_OWN} for wl in _BC_WL} for n in _BC_SET if n != "off"}
_BC["first_place"] = {n: {wl: {c: sorted(k for k, v in _BC["ranks"][n][wl][c].items() if v == 1) for c in _SG_CLS} for wl in _BC_WL} for n in _BC_SET}
_BC["first_four"] = {n: {wl: {c: sorted(k for k, v in _BC["ranks"][n][wl][c].items() if v <= 4) for c in _SG_CLS} for wl in _BC_WL} for n in _BC_SET}
_BC["paired_readings_changed"] = {n: [[wl, c, m, _BC["paired"]["off"][wl][c][m]["reading"], v["reading"]] for wl in _BC_WL for c in _BC["paired"][n][wl] for m, v in _BC["paired"][n][wl][c].items()
                                      if v["reading"] != _BC["paired"]["off"][wl][c][m]["reading"]] for n in ("central", "before_interest", "high")}
# output lost in 2040 against the published run (a positive share of output), for the first design of every plan and for every design of the borrowers
_BC["output_lost_2040"] = {n: {wl: {pk: rnd(-_BC["change_vs_published"][n][wl][pk]["output"], 4) for pk in SP_OWN} for wl in _BC_WL} for n in _BC_SET if n != "off"}
_BC["designs_output_lost_2040"] = {n: {wl: {pk: [rnd(1 - a["output_2040_T"] / b["output_2040_T"], 4) for a, b in zip(_BC["designs"][n][wl][pk], _BC["designs"]["off"][wl][pk])] for pk in _BC_BORROWERS} for wl in _BC_WL} for n in ("central", "before_interest", "high")}
for _k in ("runs", "designs"):      # rounded for the file, after the comparisons
    for _n in _BC[_k]:
        for _wl in _BC[_k][_n]:
            for _pk, _r in _BC[_k][_n][_wl].items():
                for _x in (_r if isinstance(_r, list) else [_r]): _x["output_2040_T"] = _sig(_x["output_2040_T"], 5)
ST["borrowing_costs"] = _BC
print("borrowing done", file=sys.stderr, flush=True)
