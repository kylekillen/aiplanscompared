# Cheaper machine-made goods, scarce goods and credentials (2026-12-11; the site owner's question "doesn't the
# model ignore the rise in spending power from deflationary forces? ... who pays for those credentials?").
# exec'd at the end of site_arm.py after sigmaT_arm.py, in the site's own configuration.  Adds ST["deflation_sensitivity"] only:
# it moves compare.GS_DEFL / compare.EDU_POS, clears the world caches, and puts both back, so no other key changes.
#
# What the main runs already do (compare.price_block): incomes are counted in 2025 dollars' worth of what the economy produces,
# so goods and services keep a price of 1 while incomes grow; ordinary housing rises with average income (to at most 7x) and
# ranked goods cost what average income is.  The cases here make goods and services cheaper STILL, against that unit:
# price = END ** min(1, ln(m) / ln(15.6)), m = average income against 2025 in the run (the housing path's shape); END is 0.5
# ('moderate') or 0.1 ('large'), ASSUMED, not forecasts.  Read it as "measured output misses some of what machines deliver".
# Housing and ranked goods are left where they are.  Benefits indexed to prices follow the index down only as far as their
# never-cut rule allows (compare.INDEX_BENEFITS).
_DF_CASES = ("moderate", "large")
_DF_WORLDS = tuple(SITE_PACES) + ("slow_adoption",)
_DF_CENTRAL_PACE = dict(SITE_PACES, slow_adoption="slow_mid")      # the slow world's middle path for the one-run figures
_DF_UNRANKED = ("safety_pick",)        # the site does not rank the composite with a cap against the composite
_DF_ENDS_EXCLUDED = ("never_hired",)   # measured against a first job never held, so 1.0 is not "today" for this household

def _df_clear():
    _WCACHE.clear(); _GDPN.clear()
    try: _CW.clear()
    except NameError: pass

def _df_cell(pk, wl):
    if wl == "slow_adoption": return r2_cell(SP_OWN[pk], SLOW_PACES, SLOW_YEARS, SLOW_WINS, lean=_LEAN)
    return site_cell(SP_OWN[pk], SITE_PACES[wl])

def _df_central_run(sp, wl):
    """Each plan's first listed design; the program holds; today's owners keep their share; a middling share escapes the tax
    (nothing escapes for plans with no tax).  The same convention as site/task_elasticity_sensitivity."""
    leaky = (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak"))
    cls, pl = site_one(sp, _DF_CENTRAL_PACE[wl], False, False, "central" if leaky else None)
    return {c: _sig(cls[c][0][0][ix(2040)]) for c in SITE_CLASSES}

def _df_ranks(vals_by_plan, cls):
    vals = sorted(((float(v[cls]), pk) for pk, v in vals_by_plan.items() if pk not in _DF_UNRANKED and v[cls] is not None), reverse=True)
    ranks, prev, r_ = {}, None, 0
    for i, (v, pk) in enumerate(vals):
        if prev is None or v < prev * 0.995: r_ = i + 1; prev = v
        ranks[pk] = r_
    return ranks

_DFO = {"note": ("Goods and services made cheaper against the model's unit, in addition to the main runs (where they keep a price of 1 while "
                 "incomes, housing and ranked goods rise). price = END ** min(1, ln(m) / ln(15.6)), m = average income against 2025 in the run. "
                 "Cases ASSUMED: moderate END 0.5, large END 0.1. Housing and ranked goods unchanged. 'none' is the published main run. "
                 "Household figures are income in 2040 as a multiple of the same household's 2025 income (the 22-year-old who never gets a "
                 "first job: against the first job's pay). range_2040 as on the plan pages; central_run_2040: each plan's first listed design, "
                 "the program holds, today's owners keep their share, a middling share escapes the tax; slow adoption on its middle path."),
        "price_end": {k: GS_DEFL_END[k] for k in ("none",) + _DF_CASES}, "worlds": {}, "plans": {}, "rank_2040_central_run": {}}

# Every world, every case.  The slow-adoption world runs on its own horizon to 2060 (round2_arm._horizon); the others to 2040.
# 'none' is the published main run: its ranges come straight from the outcomes; the one-run figures are computed here.
_DF_CR = {k: {} for k in ("none",) + _DF_CASES}; _DF_EDU = {}
for wl in _DF_WORLDS:
    _horizon(2060 if wl == "slow_adoption" else 2040)
    for case in ("none",) + _DF_CASES:
        GS_DEFL[0] = case; _df_clear(); _DF_CR[case][wl] = {}
        for pk in SP_OWN:
            cell = ST["outcomes"][pk]["own_scale"][wl] if case == "none" else _df_cell(pk, wl)
            _DF_CR[case][wl][pk] = _df_central_run(SP_OWN[pk][0][1], wl)
            _DFO["plans"].setdefault(pk, {}).setdefault(wl, {})[case] = dict(
                range_2040={c: dict(low=cell["classes"][c]["in_2040"]["low"], high=cell["classes"][c]["in_2040"]["high"]) for c in SITE_CLASSES},
                central_run_2040=_DF_CR[case][wl][pk])
        # world facts in this case: goods price, the household price indexes, the benefit index (no plan)
        w_ = cmp_world(_DF_CENTRAL_PACE[wl], False, False); t_ = ix(2040)
        _DFO["worlds"].setdefault(wl, {})[case] = dict(
            goods_price_2040=rnd(float(w_["pg"][t_]), 3), consumer_prices_bottom_half_2040=rnd(float(w_["pidx_b"][t_]), 3),
            consumer_prices_middle_2040=rnd(float(w_["pidx"][t_]), 3), consumer_prices_top_1_percent_2040=rnd(float(w_["pidx_top"][t_]), 3),
            benefit_index_2040=rnd(float(w_["benefit_ix"][t_]), 3), housing_price_2040=rnd(housing_price(float(w_["Yw"][t_] / w_["Yw"][0])), 3),
            ranked_goods_price_2040=_sig(float(w_["Yw"][t_] / w_["Yw"][0])))
    GS_DEFL[0] = "none"; _df_clear()
    # who earns what, no plan, main prices: wages' share, average income, corporate and land income per 2025 dollar
    w_ = cmp_world(_DF_CENTRAL_PACE[wl], False, False); t_ = ix(2040)
    _r = _site_run(SP_OWN["none"][0][1], _DF_CENTRAL_PACE[wl], False, False, None)
    _ci, _li = asset_paths(_r["wd"], _r["take"], _r["zr"], False)
    _DFO["worlds"][wl]["facts_no_plan"] = dict(wage_share_of_income_2040=rnd(float(w_["W"][t_] / w_["Yw"][t_]), 3),
        average_income_2040_over_2025=_sig(float(w_["Yw"][t_] / w_["Yw"][0])), displaced_share_2040=rnd(float(w_["d"][t_]), 3),
        corporate_income_per_2025_dollar_2040=_sig(float(_ci[t_])), land_income_per_2025_dollar_2040=_sig(float(_li[t_])))
    # schooling as a ranked good (READ BLS CE 2023: education 2.1 percent of spending; ASSUMED the same share for every group), main prices
    EDU_POS[0] = True; _df_clear()
    _DF_EDU[wl] = {pk: _df_central_run(SP_OWN[pk][0][1], wl) for pk in SP_OWN}
    EDU_POS[0] = False; _df_clear()
_horizon(2040); GS_DEFL[0] = "none"; EDU_POS[0] = False; _df_clear()
for wl in _DF_WORLDS:
    for case in ("none",) + _DF_CASES:
        _DFO["rank_2040_central_run"].setdefault(wl, {})[case] = {c: _df_ranks(_DF_CR[case][wl], c) for c in SITE_CLASSES}
_DFO["schooling_as_ranked_good"] = {wl: dict(
    change_low=rnd(min(_DF_EDU[wl][pk][c] / _DF_CR["none"][wl][pk][c] - 1 for pk in SP_OWN for c in SITE_CLASSES if _DF_CR["none"][wl][pk][c]), 3),
    change_high=rnd(max(_DF_EDU[wl][pk][c] / _DF_CR["none"][wl][pk][c] - 1 for pk in SP_OWN for c in SITE_CLASSES if _DF_CR["none"][wl][pk][c]), 3))
    for wl in _DF_WORLDS}
_DFO["schooling_share_of_spending"] = EDU_SHARE
for wl in _DF_WORLDS: _DFO["schooling_as_ranked_good"][wl]["largest_fall"] = rnd(-_DFO["schooling_as_ranked_good"][wl]["change_low"], 3)

# lifts, crossings of today, rank changes
def _df_ends(case):
    out = {}
    for pk in SP_OWN:
        for wl in _DF_WORLDS:
            for c in SITE_CLASSES:
                r_ = _DFO["plans"][pk][wl][case]["range_2040"][c]
                out[(pk, wl, c, "low")] = r_["low"]; out[(pk, wl, c, "high")] = r_["high"]
    return out
_DFE = {k: _df_ends(k) for k in ("none",) + _DF_CASES}
_DFO["lift_2040"] = {case: {wl: dict(low=_sig(min(_DFE[case][k] / _DFE["none"][k] for k in _DFE["none"] if k[1] == wl and _DFE["none"][k])),
                                      high=_sig(max(_DFE[case][k] / _DFE["none"][k] for k in _DFE["none"] if k[1] == wl and _DFE["none"][k])))
                             for wl in _DF_WORLDS} for case in _DF_CASES}
_below = [k for k, v in _DFE["none"].items() if k[2] not in _DF_ENDS_EXCLUDED and v is not None and v < 1.0]
_DFO["below_today_2040"] = dict(range_ends_counted=len([k for k in _DFE["none"] if k[2] not in _DF_ENDS_EXCLUDED]), below_today_main_run=len(_below),
    reach_today_or_better={case: len([k for k in _below if _DFE[case][k] >= 1.0]) for case in _DF_CASES},
    reach_today_or_better_by_household={case: {c: len([k for k in _below if k[2] == c and _DFE[case][k] >= 1.0]) for c in SITE_CLASSES if c not in _DF_ENDS_EXCLUDED} for case in _DF_CASES},
    below_today_main_run_by_household={c: len([k for k in _below if k[2] == c]) for c in SITE_CLASSES if c not in _DF_ENDS_EXCLUDED})
_lead = lambda wl, case, c: sorted(pk for pk, r_ in _DFO["rank_2040_central_run"][wl][case][c].items() if r_ == 1)
_DFO["leader_changes"] = {case: [dict(world=wl, household=c, main_run=_lead(wl, "none", c), this_case=_lead(wl, case, c))
                                 for wl in _DF_WORLDS for c in SITE_CLASSES if _lead(wl, "none", c) != _lead(wl, case, c)] for case in _DF_CASES}
_DFO["rank_moves"] = {case: {wl: dict(plans_that_move=sum(1 for c in SITE_CLASSES for pk in _DFO["rank_2040_central_run"][wl]["none"][c]
                                                          if _DFO["rank_2040_central_run"][wl][case][c].get(pk) != _DFO["rank_2040_central_run"][wl]["none"][c][pk]),
                                       largest_move=max(abs(_DFO["rank_2040_central_run"][wl][case][c].get(pk, 0) - _DFO["rank_2040_central_run"][wl]["none"][c][pk])
                                                        for c in SITE_CLASSES for pk in _DFO["rank_2040_central_run"][wl]["none"][c]))
                             for wl in _DF_WORLDS} for case in _DF_CASES}
_DFO["plans_ranked"] = len([p for p in SP_OWN if p not in _DF_UNRANKED])
# for scale only (READ, BLS consumer price indexes via FRED, saved under sources/prices): January 2000 to January 2025
_sr = lambda k: float(ST["sources_read"][k]["value"])
_DFO["history"] = dict(durable_goods_2025_over_2000=rnd(_sr("bls_cpi_durables_2025_01") / _sr("bls_cpi_durables_2000_01"), 3),
                       services_2025_over_2000=rnd(_sr("bls_cpi_services_2025_01") / _sr("bls_cpi_services_2000_01"), 3),
                       schooling_share_of_spending_2023=rnd(_sr("bls_ce_2023_education_dollars") / _sr("bls_ce_2023_total_spending_dollars"), 4))
assert abs(_DFO["history"]["schooling_share_of_spending_2023"] - EDU_SHARE) < 0.001, "EDU_SHARE no longer matches the BLS figure"
# the explosive world's no-plan benefit index, split: what it would be if ranked goods kept their 2025 price (how much of the rise is ranked goods)
_horizon(2040); _df_clear()
_wx = cmp_world(SITE_PACES["explosive"], False, False); _tx = ix(2040); _mx = float(_wx["Yw"][_tx] / _wx["Yw"][0])
_DFO["explosive_bottom_half_prices_2040_if_ranked_goods_kept_2025_price"] = rnd(M.ces_price_index(M.BUDGET["b50"], np.array([1.0, 1.0, housing_price(_mx), 1.0]), 0.5), 3)
_df_clear()
ST["deflation_sensitivity"] = _DFO
