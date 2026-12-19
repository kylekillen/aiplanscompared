# Wealth drifts to the top as returns rise (Moll, Rachel and Restrepo 2022): a named sensitivity, off in every
# published figure.  exec'd at the end of site_arm.py after svc_arm.py, so it runs in the site's configuration.  Adds
# site/wealth_drift only; restores DRIFT.  Mechanism and sources: compare.py DRIFT block.
_WD_SAVE = DRIFT[0]
_WD_SET = {"off": 0.0, "tool": 1.0, "twice": 2.0}
_WD_YRS = (2030, 2032, 2035, 2040)
_WD_CORP = float(np.sum((cap_sh / cap_sh.sum()) * (1 - H_SH))) if ASSET_MIX else 1.0     # company wealth's part of all household wealth, 2025
_WD_TOPH = float(np.sum((cap_sh / cap_sh.sum() * H_SH)[list(DRIFT_TOP)])) if ASSET_MIX else 0.0   # the top 1 percent's housing, as a share of all wealth

def _wd_world(wl):
    wd = cmp_world(SITE_PACES[wl], False, False); out = {}
    for y in _WD_YRS:
        t = ix(y); s1 = drift_top1_share(wd, t); keep = churn_keep(wd, t, True)
        s1c = keep * DRIFT_S1_0 + (1.0 - keep)        # churn: what today's holders lose goes to the top 0.1 percent (compare._cells)
        out[str(y)] = dict(phase=rnd(float(_phase(wd)[t]), 3),
                           top1_share_of_company_wealth=rnd(s1, 3), top1_share_of_all_wealth=rnd(_WD_TOPH + s1 * _WD_CORP, 3),
                           company_income_below_top1_vs_published=rnd(drift_factors(wd, t)[0], 3),
                           churn_end_top1_share_of_company_wealth=rnd(s1c, 3),
                           churn_end_company_income_below_top1_vs_published=rnd(keep, 3))
    return out

def _wd_ineq(sp, pc, churn=False):
    leaky = (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak"))
    res = _site_run(sp, pc, False, churn, "central" if leaky else None); wd = res["wd"]; eq = res["eq_pa"]; t = TC - 1
    w_, y_, _c = cmp_household(wd, t, eq[t], res["take"][t], res["tgs"][t], churn, res["zr"][t]); s_ = M.ineq(w_, y_)
    return dict(gini=rnd(float(s_["gini"]), 3), top1=rnd(float(s_["top1"]), 3), b50=rnd(float(s_["b50"]), 3))

def _wd_churn_run(sp, pc):
    """The same central run with churn on (the published high end's ownership case), for the comparison."""
    leaky = (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak"))
    cls, pl = site_one(sp, pc, False, True, "central" if leaky else None)
    return {c: _sig(cls[c][0][0][-1]) for c in SITE_CLASSES}

_WDO = {"note": ("Wealth drifts to the top as returns rise (Moll, Rachel and Restrepo 2022): a named sensitivity, off in "
                 "every published figure. In runs where today's owners keep their share, the top 1 percent's share of company wealth rises "
                 "by the ratio the ai-distribution.org tool gives at the most automation it allows (0.269 to 0.371 of all wealth), raised to "
                 "the power of the setting, phased in with churn's phase; every group below the top 1 percent loses in proportion. "
                 "plans: each plan's first listed design, program kept, owners keep, a middling share escapes (as "
                 "site/task_elasticity_sensitivity), 2040 income as a multiple of the same household's 2025 income. ineq_2040: whole "
                 "population, no plan and the composite design. churn_end: the same runs with churn on and no drift (the published "
                 "high end's ownership case). top1_share_of_all_wealth holds housing at its 2025 split."),
        "settings": dict(_WD_SET), "tool_top1_wealth_share": dict(before=DRIFT_TOP1_BEFORE, after=DRIFT_TOP1_AFTER, ratio=rnd(DRIFT_RATIO, 3)),
        "top1_share_of_company_wealth_2025": rnd(DRIFT_S1_0, 3), "top1_share_of_all_wealth_2025": rnd(_WD_TOPH + DRIFT_S1_0 * _WD_CORP, 3),
        "worlds": {}, "plans": {}, "ranks": {}, "ineq_2040": {}, "unranked": sorted(_SG_UNRANKED)}
for _n, _v in _WD_SET.items():
    DRIFT[0] = _v
    _WDO["worlds"][_n] = {wl: _wd_world(wl) for wl in SITE_PACES}
    _WDO["plans"][_n] = {wl: {pk: _sg_central_run(SP_OWN[pk][0][1], SITE_PACES[wl]) for pk in SP_OWN} for wl in SITE_PACES}
    _WDO["ranks"][_n] = {wl: {c: _ii_rank({pk: _WDO["plans"][_n][wl][pk][c] for pk in SP_OWN}) for c in _SG_CLS} for wl in SITE_PACES}
    _WDO["ineq_2040"][_n] = {wl: {pk: _wd_ineq(SP_OWN[pk][0][1], SITE_PACES[wl]) for pk in ("none", "pick")} for wl in SITE_PACES}
DRIFT[0] = 0.0
_WDO["churn_end"] = dict(plans={wl: {pk: _wd_churn_run(SP_OWN[pk][0][1], SITE_PACES[wl]) for pk in ("none", "pick")} for wl in SITE_PACES},
                         ineq_2040={wl: {pk: _wd_ineq(SP_OWN[pk][0][1], SITE_PACES[wl], True) for pk in ("none", "pick")} for wl in SITE_PACES})
DRIFT[0] = _WD_SAVE

# the 'off' row is the published model: it must reproduce published figures
for _wl in ("fast", "very_fast", "explosive"):
    for _pk in SP_OWN:
        if _pk not in ST["task_elasticity_sensitivity"]["plans"]: continue
        for _c in SITE_CLASSES:
            assert _WDO["plans"]["off"][_wl][_pk][_c] == ST["task_elasticity_sensitivity"]["plans"][_pk][_wl]["central"]["central_run_2040"][_c], f"wealth drift: {_wl} {_pk} {_c} off-run differs"
for _wl in SITE_PACES:
    assert _WDO["plans"]["off"][_wl] == ST["human_services"]["plans"]["off"][_wl], f"wealth drift: {_wl} off-run differs from human_services off"
    assert _WDO["ineq_2040"]["off"][_wl] == ST["human_services"]["ineq_2040"]["off"][_wl], f"wealth drift: {_wl} inequality differs"
    assert abs(_WDO["ineq_2040"]["off"][_wl]["none"]["top1"] - ST["outcomes"]["none"]["own_scale"][_wl]["plan"]["top_1_percent_income_share_2040"]["low"]) < 0.0015, f"wealth drift: {_wl} no-plan top 1 percent share differs"
    for _y in _WD_YRS:
        assert _WDO["worlds"]["off"][_wl][str(_y)]["company_income_below_top1_vs_published"] == 1.0
        assert abs(_WDO["worlds"]["off"][_wl][str(_y)]["churn_end_company_income_below_top1_vs_published"] - ST["churn_phase_in"]["share_kept_by_todays_holders"][_wl].get(str(_y), _WDO["worlds"]["off"][_wl][str(_y)]["churn_end_company_income_below_top1_vs_published"])) < 1e-9

# summaries the copy leans on
def _wd_chg(a, b): return rnd(float(a) / float(b) - 1, 3) if (a is not None and b) else None
_WDO["change_vs_published"] = {n: {wl: dict(
        top1_share_of_company_wealth_2040=(_WDO["worlds"]["off"][wl]["2040"]["top1_share_of_company_wealth"], _WDO["worlds"][n][wl]["2040"]["top1_share_of_company_wealth"]),
        top1_income_share_no_plan_2040=(_WDO["ineq_2040"]["off"][wl]["none"]["top1"], _WDO["ineq_2040"][n][wl]["none"]["top1"]),
        top1_income_share_composite_2040=(_WDO["ineq_2040"]["off"][wl]["pick"]["top1"], _WDO["ineq_2040"][n][wl]["pick"]["top1"]),
        bottom_half_share_no_plan_2040=(_WDO["ineq_2040"]["off"][wl]["none"]["b50"], _WDO["ineq_2040"][n][wl]["none"]["b50"]),
        **{f"{c}_{pk}": _wd_chg(_WDO["plans"][n][wl][pk][c], _WDO["plans"]["off"][wl][pk][c]) for pk in ("none", "pick", "altman", "planA") if pk in SP_OWN for c in ("median_worker", "entry_worker", "no_assets", "retiree", "displaced_professional", "top_1_percent")},
        rank_same={c: _WDO["ranks"][n][wl][c] == _WDO["ranks"]["off"][wl][c] for c in _SG_CLS},
        best_same={c: (sorted(k for k, v in _WDO["ranks"][n][wl][c].items() if v == 1) == sorted(k for k, v in _WDO["ranks"]["off"][wl][c].items() if v == 1)) for c in _SG_CLS},
        top4_same={c: (sorted(k for k, v in _WDO["ranks"][n][wl][c].items() if v <= 4) == sorted(k for k, v in _WDO["ranks"]["off"][wl][c].items() if v <= 4)) for c in _SG_CLS})
    for wl in SITE_PACES} for n in _WD_SET if n != "off"}
_WDO["churn_vs_drift_2040"] = {wl: dict(
        top1_share_of_company_wealth=dict(published=_WDO["worlds"]["off"][wl]["2040"]["top1_share_of_company_wealth"], tool=_WDO["worlds"]["tool"][wl]["2040"]["top1_share_of_company_wealth"],
                                          twice=_WDO["worlds"]["twice"][wl]["2040"]["top1_share_of_company_wealth"], churn_end=_WDO["worlds"]["off"][wl]["2040"]["churn_end_top1_share_of_company_wealth"]),
        median_worker_no_plan=dict(published=_WDO["plans"]["off"][wl]["none"]["median_worker"], tool=_WDO["plans"]["tool"][wl]["none"]["median_worker"],
                                   twice=_WDO["plans"]["twice"][wl]["none"]["median_worker"], churn_end=_WDO["churn_end"]["plans"][wl]["none"]["median_worker"]),
        top1_income_share_no_plan=dict(published=_WDO["ineq_2040"]["off"][wl]["none"]["top1"], tool=_WDO["ineq_2040"]["tool"][wl]["none"]["top1"],
                                       twice=_WDO["ineq_2040"]["twice"][wl]["none"]["top1"], churn_end=_WDO["churn_end"]["ineq_2040"][wl]["none"]["top1"]))
    for wl in SITE_PACES}
# does the drift stay inside the published range (between the owners-keep end and the churn end)?
_WDO["inside_published_ownership_range"] = {n: {wl: bool(_WDO["churn_vs_drift_2040"][wl]["top1_share_of_company_wealth"][n] <= _WDO["churn_vs_drift_2040"][wl]["top1_share_of_company_wealth"]["churn_end"] + 1e-9) for wl in SITE_PACES} for n in ("tool", "twice")}
_wd_full = {n: min(DRIFT_S1_0 * DRIFT_RATIO ** v, 0.95) for n, v in _WD_SET.items()}
_WDO["at_full_strength"] = dict(
    tool_change_points=rnd(100 * (DRIFT_TOP1_AFTER - DRIFT_TOP1_BEFORE), 1),
    **{f"top1_share_of_company_wealth_{n}": rnd(_wd_full[n], 3) for n in _WD_SET},
    **{f"change_points_{n}": rnd(100 * (_wd_full[n] - DRIFT_S1_0), 1) for n in ("tool", "twice")},
    **{f"company_income_loss_below_top1_{n}": rnd(1 - (1 - _wd_full[n]) / (1 - DRIFT_S1_0), 3) for n in ("tool", "twice")},
    **{f"company_income_loss_below_top1_{n}_percent": rnd(100 * (1 - (1 - _wd_full[n]) / (1 - DRIFT_S1_0)), 1) for n in ("tool", "twice")},
    **{f"all_wealth_change_points_{n}": rnd(100 * _WD_CORP * (_wd_full[n] - DRIFT_S1_0), 1) for n in ("tool", "twice")},
    **{f"all_wealth_below_top1_loss_percent_{n}": rnd(100 * (1 - (1 - _WD_TOPH - _wd_full[n] * _WD_CORP) / (1 - _WD_TOPH - DRIFT_S1_0 * _WD_CORP)), 1) for n in ("tool", "twice")},
    tool_below_top1_share_loss_percent=rnd(100 * (1 - (1 - DRIFT_TOP1_AFTER) / (1 - DRIFT_TOP1_BEFORE)), 1),
    tool_capital_growth=rnd(DRIFT_TOOL_K_AFTER / DRIFT_TOOL_K_BEFORE - 1, 2),
    top1_share_of_company_wealth_churn_end=rnd(CHURN_KEEP_FULL * DRIFT_S1_0 + (1 - CHURN_KEEP_FULL), 3),
    company_income_loss_below_top1_churn_end=rnd(1 - CHURN_KEEP_FULL, 3))
# the middle adult's loss in 2040 as a multiple of 2025 income (not a percent of each run's own figure), for comparing plans
_WDO["middle_adult_loss_in_2025_incomes"] = {n: {wl: {pk: rnd(float(_WDO["plans"]["off"][wl][pk]["median_worker"]) - float(_WDO["plans"][n][wl][pk]["median_worker"]), 3) for pk in ("none", "pick", "altman")} for wl in SITE_PACES} for n in ("tool", "twice")}
# losses as positive numbers, for the copy (a fall of 0.17 is stored here as 0.17)
_WDO["loss_vs_published"] = {n: {wl: {k: (rnd(-v, 3) if isinstance(v, float) else None) for k, v in d.items() if isinstance(v, float)} for wl, d in _WDO["change_vs_published"][n].items()} for n in _WDO["change_vs_published"]}
ST["wealth_drift"] = _WDO
print("wealth_drift change:", json.dumps(_WDO["change_vs_published"]), file=sys.stderr, flush=True)
print("wealth_drift churn vs drift:", json.dumps(_WDO["churn_vs_drift_2040"]), file=sys.stderr, flush=True)
print("wealth_drift ranks tool middle:", json.dumps({wl: _WDO["ranks"]["tool"][wl]["median_worker"] for wl in SITE_PACES}), file=sys.stderr, flush=True)
