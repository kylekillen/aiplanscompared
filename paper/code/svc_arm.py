# The rich's spending buys human services: a named variant, off in every published figure.  exec'd at the end
# of site_arm.py after arc_arm.py, so it runs in the site's configuration.  Adds site/human_services only; restores SVC.
# Mechanism and sources: compare.py SVC block (Hubmer 2023 labor share of the consumption basket rising with spending; Dynan,
# Skinner and Zeldes 2004 saving rates; Lichtinger, Hosseini, Imas and Moll 2026, section 3.3).
_HS_SAVE = (SVC[0], SVC_CAP[0])
_HS_SET = {        # name: (labor share added per log point of income growth, cap in log points)
    "off": (0.0, 2.0),
    "central": (SVC_SLOPE_INCOME, 2.0),            # Hubmer Figure 21a, against income (read off the chart)
    "half_slope": (SVC_SLOPE_INCOME / 2, 2.0),     # the flattening "except for the top percentiles"
    "high": (SVC_SLOPE_SPENDING, None),            # Figure 21b's slope against spending, with no stop: the line carried past the richest households observed
}
_HS_YRS = (2030, 2035, 2040)
_HS_CLS = ("median_worker", "entry_worker", "no_assets", "never_hired", "displaced_professional", "top_1_percent")

def _hs_apply(name):
    SVC[0], SVC_CAP[0] = _HS_SET[name]; _WCACHE.clear(); _GDPN.clear()

def _hs_world(wl):
    pc = SITE_PACES[wl]; wd = cmp_world(pc, False, False); Yw = wd["Yw"]; add = wd.get("svc_add", np.zeros(len(Yw)))
    out = {}
    for y in _HS_YRS:
        t = ix(y); wp = work_pay(wd, t)
        out[str(y)] = dict(open_work_pay=_sig(wp["open"], 3), moved_in_pay=_sig(wp["re"], 3), wage_share=rnd(float(wd["W"][t] / Yw[t]), 4),
                           added_wages_share_of_income=rnd(float(add[t] / Yw[t]), 4), income_over_2025=_sig(Yw[t] / Yw[0], 3))
    return out

def _hs_ineq(sp, pc):
    leaky = (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak"))
    res = _site_run(sp, pc, False, False, "central" if leaky else None); wd = res["wd"]; eq = res["eq_pa"]; t = TC - 1
    w_, y_, _c = cmp_household(wd, t, eq[t], res["take"][t], res["tgs"][t], False, res["zr"][t]); s_ = M.ineq(w_, y_)
    return dict(gini=rnd(float(s_["gini"]), 3), top1=rnd(float(s_["top1"]), 3), b50=rnd(float(s_["b50"]), 3))

_HS = {"note": ("The rich's spending buys human services: a named variant, off in every published figure. The top 10 "
                "percent's pre-plan spending (income less a saving rate) carries more labor as their income grows: slope points of labor share "
                "per log point of income growth since 2025, at most cap log points; that labor is paid as wages, shared under free entry over "
                "everyone in open work, and taken from machine, capital and fixed-factor income in their shares. open_work_pay: multiple of "
                "2025 pay. added_wages_share_of_income: the added wage bill over national income. plans: each plan's first listed design, "
                "program kept, owners keep, a middling share escapes (as site/task_elasticity_sensitivity), 2040 income as a multiple of the "
                "same household's 2025 income. ineq_2040: whole population, no plan and the composite design. finder: the two finder examples "
                "at its starting switches, 2040 feels-like dollars (as site/free_entry)."),
       "settings": {n: dict(slope=s, cap_log_points=c) for n, (s, c) in _HS_SET.items()},
       "saving_rates": dict(next_9=SVC_SAVE[2], top_1=SVC_SAVE[3], top_0_1=SVC_SAVE[4]),
       "worlds": {}, "plans": {}, "ranks": {}, "ineq_2040": {}, "finder": {}}
_HS["unranked"] = sorted(_SG_UNRANKED)
for _n in _HS_SET:
    _hs_apply(_n)
    _HS["worlds"][_n] = {wl: _hs_world(wl) for wl in SITE_PACES}
    _HS["plans"][_n] = {wl: {pk: _sg_central_run(SP_OWN[pk][0][1], SITE_PACES[wl]) for pk in SP_OWN} for wl in SITE_PACES}
    _HS["ranks"][_n] = {wl: {c: _ii_rank({pk: _HS["plans"][_n][wl][pk][c] for pk in SP_OWN}) for c in _SG_CLS} for wl in SITE_PACES}
    _HS["ineq_2040"][_n] = {wl: {pk: _hs_ineq(SP_OWN[pk][0][1], SITE_PACES[wl]) for pk in ("none", "pick")} for wl in SITE_PACES}
    if _n in ("off", "central"):
        _HS["finder"][_n] = {wl: dict(keeps_job=_fe_example(SITE_PACES[wl], "working"), loses_job=_fe_example(SITE_PACES[wl], "lost")) for wl in SITE_PACES}
SVC[0], SVC_CAP[0] = _HS_SAVE; _WCACHE.clear(); _GDPN.clear()

# the 'off' row is the published model: it must reproduce published figures
for _wl in ("fast", "very_fast", "explosive"):
    for _pk in SP_OWN:
        if _pk not in ST["task_elasticity_sensitivity"]["plans"]: continue
        for _c in SITE_CLASSES:
            assert _HS["plans"]["off"][_wl][_pk][_c] == ST["task_elasticity_sensitivity"]["plans"][_pk][_wl]["central"]["central_run_2040"][_c], f"human services: {_wl} {_pk} {_c} off-run differs"
    assert _HS["worlds"]["off"][_wl]["2040"]["open_work_pay"] == _sig(ST["free_entry"]["worlds"][_wl]["no_cap"]["2040"]["open_work"], 3) or \
        _sig(_HS["worlds"]["off"][_wl]["2040"]["open_work_pay"]) == ST["free_entry"]["worlds"][_wl]["no_cap"]["2040"]["open_work"], f"human services: {_wl} open pay differs"
    assert _HS["finder"]["off"][_wl]["keeps_job"] == ST["free_entry"]["closed_share_sweep"]["0.00"][_wl]["finder_keeps_job_2040"], f"human services: {_wl} finder differs"
assert all(_HS["worlds"]["off"][wl][str(y)]["added_wages_share_of_income"] == 0 for wl in SITE_PACES for y in _HS_YRS)

# summaries the copy leans on
def _hs_chg(a, b): return rnd(float(a) / float(b) - 1, 3) if (a is not None and b) else None
_HS["change_vs_published"] = {n: {wl: dict(
        open_work_pay=_hs_chg(_HS["worlds"][n][wl]["2040"]["open_work_pay"], _HS["worlds"]["off"][wl]["2040"]["open_work_pay"]),
        added_wages_share_2040=_HS["worlds"][n][wl]["2040"]["added_wages_share_of_income"],
        wage_share_2040=(_HS["worlds"]["off"][wl]["2040"]["wage_share"], _HS["worlds"][n][wl]["2040"]["wage_share"]),
        **{f"{c}_{pk}": _hs_chg(_HS["plans"][n][wl][pk][c], _HS["plans"]["off"][wl][pk][c]) for pk in ("none", "pick") for c in ("median_worker", "no_assets", "never_hired", "top_1_percent")},
        rank_same={c: _HS["ranks"][n][wl][c] == _HS["ranks"]["off"][wl][c] for c in _SG_CLS},
        best_same={c: (sorted(k for k, v in _HS["ranks"][n][wl][c].items() if v == 1) == sorted(k for k, v in _HS["ranks"]["off"][wl][c].items() if v == 1)) for c in _SG_CLS},
        top4_same={c: (sorted(k for k, v in _HS["ranks"][n][wl][c].items() if v <= 4) == sorted(k for k, v in _HS["ranks"]["off"][wl][c].items() if v <= 4)) for c in _SG_CLS})
    for wl in SITE_PACES} for n in _HS_SET if n != "off"}
_HS["slope_points_per_doubling"] = rnd(100 * SVC_SLOPE_INCOME * math.log(2), 1)
_HS["slope_points_per_doubling_spending"] = rnd(100 * SVC_SLOPE_SPENDING * math.log(2), 1)
_HS["cap_points"] = rnd(100 * SVC_SLOPE_INCOME * _HS_SET["central"][1], 1)
_HS["cap_income_multiple"] = _sig(math.exp(_HS_SET["central"][1]), 2)
_HS["very_fast_no_assets_composite_loss"] = -_HS["change_vs_published"]["central"]["very_fast"]["no_assets_pick"]
# Plans are not netted out of the top's spending (it is figured on pre-plan income), which favors plans that tax the rich.  Bound:
# give each of the first four plans only the lower of its published and its variant figure (as if it gained nothing), every other
# plan its variant figure; the lead holds if the fourth still beats the fifth.
def _hs_lead_robust(n, wl, c):
    rk = _HS["ranks"][n][wl][c]; top = [pk for pk, v in rk.items() if v <= 4]; rest = [pk for pk in rk if pk not in top]
    lo = min(min(float(_HS["plans"][n][wl][pk][c]), float(_HS["plans"]["off"][wl][pk][c])) for pk in top)
    if not rest: return True
    hi = max(float(_HS["plans"][n][wl][pk][c]) for pk in rest)
    return lo > hi
_HS["lead_holds_if_top_four_gain_nothing"] = {n: {wl: {c: _hs_lead_robust(n, wl, c) for c in _SG_CLS} for wl in SITE_PACES} for n in _HS_SET if n != "off"}
ST["human_services"] = _HS
print("human_services worlds 2040:", json.dumps({n: {wl: _HS["worlds"][n][wl]["2040"] for wl in SITE_PACES} for n in _HS_SET}), file=sys.stderr, flush=True)
print("human_services change:", json.dumps(_HS["change_vs_published"]), file=sys.stderr, flush=True)
print("human_services ranks central middle:", json.dumps({wl: _HS["ranks"]["central"][wl]["median_worker"] for wl in SITE_PACES}), file=sys.stderr, flush=True)
