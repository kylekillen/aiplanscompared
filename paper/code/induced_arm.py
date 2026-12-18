# Bottlenecks attract invention.  exec'd at the end of site_arm.py after freeentry_arm.py, so it runs in the
# site's configuration.  Adds site/induced_invention only: a named variant in which the efficiency of energy and materials rises
# with their share of income, after a lag (planA.run_growth induce_kappa, 0 in every published world), while land (location)
# stays fixed.  Restores every switch it moves, so nothing else in results.json changes.
_II_SAVE = {k: M.DEF[k] for k in ("induce_kappa", "induce_lag", "induce_gmax", "energy_frac", "induce_keep_pace")}
_II_SZ0 = PACE_C["measured"]["p"]["sigma_Z"]
_II_EF = M.DEF["energy_frac"]
# name: (points a year per doubling of the share, lag in years, share of the fixed factor that can be engineered, re-solve the very fast
# world's elasticity, keep pace: efficiency moves one for one with the machine-and-worker composite instead of following the share)
_II_SET = {
    "off": (0.0, 4, _II_EF, False, False),
    "historical_pace": (0.01, 4, _II_EF, False, False),          # about one point per doubling: the US after the 1970s price shocks (induced-check/SURVEY.md; an upper bound there)
    "three_times_historical": (0.03, 4, _II_EF, False, False),
    "ten_times_historical": (0.10, 4, _II_EF, False, False),     # AI research effort ten times the historical response (ASSUMED)
    "historical_pace_lag_2": (0.01, 2, _II_EF, False, False),
    "historical_pace_lag_6": (0.01, 6, _II_EF, False, False),
    "ten_times_lag_8": (0.10, 8, _II_EF, False, False),          # savings in use come after patents (SURVEY.md: five to ten years)
    "ten_times_same_growth": (0.10, 4, _II_EF, True, False),     # very fast world re-calibrated so its 2032-37 growth stays at the published target
    "ten_times_land_too": (0.10, 4, 1.0, False, False),          # as if location could be engineered too, by the same rule (it cannot)
    "energy_keeps_pace": (0.0, 4, _II_EF, False, True),          # bound: energy and materials made as fast as machines and work grow; land fixed
    "everything_keeps_pace": (0.0, 4, 1.0, False, True),         # bound, not a world: land too keeps pace, so nothing is scarce next to the machines
}
_II_PLAN_SETS = ("off", "historical_pace", "ten_times_historical", "ten_times_same_growth", "ten_times_land_too", "energy_keeps_pace")
_II_PLAN_WORLDS = ("very_fast", "explosive")
_II_EX_SETS = ("off", "historical_pace", "ten_times_historical", "ten_times_land_too")

def _ii_apply(name):
    k, lag, ef, recal, kp = _II_SET[name]
    M.DEF.update(induce_kappa=k, induce_lag=lag, energy_frac=ef, induce_keep_pace=kp)
    if recal and k > 0:
        _tgt = ST["world_growth_windows"]["very_fast_calibration_target_2032_37"]      # the target compare.SZ_MEAS was solved for
        PACE_C["measured"]["p"]["sigma_Z"] = _bq(lambda sz: _g3237(M.run_growth(*M.paths(1.0), {"sigma_Z": sz})) - _tgt, 0.05, 0.9)
    else:
        PACE_C["measured"]["p"]["sigma_Z"] = _II_SZ0
    _WCACHE.clear(); _GDPN.clear()

def _ii_world(wl):
    pc = SITE_PACES[wl]; wd = cmp_world(pc, False, False); spec = PACE_C[pc]
    b, _ = M.paths(spec["pace"], cap=4.0); _, g_u = M.paths(spec["pace"], cap=CP["G_UNCAPPED"])
    o = M.run_growth(b, g_u, dict(spec["p"]))
    ef40 = float(o["sE"][-1] / o["sZ"][-1]) if "sE" in o else M.DEF["energy_frac"]     # energy and materials' part of the fixed factor's income, 2040
    Yw = wd["Yw"]; zsh = float(wd["Zi"][-1] / Yw[-1])
    return dict(income_2040_over_2025=_sig(Yw[-1] / Yw[0]), income_2040_over_2025_3sf=_sig(Yw[-1] / Yw[0], 3), growth_2030_40=rnd((wd["Y"][-1] / wd["Y"][ix(2030)]) ** 0.1 - 1, 3),
                growth_2032_37=rnd(_g3237(wd), 3),
                fixed_factor_share_2040=rnd(zsh, 4), fixed_factor_share_2040_percent=float(f"{100 * zsh:.1f}"), land_share_2040=rnd(zsh * (1 - ef40), 4), energy_materials_share_2040=rnd(zsh * ef40, 4),
                wage_share_2040=rnd(float(wd["W"][-1] / Yw[-1]), 4), machine_share_2040=rnd(float(wd["Mi"][-1] / Yw[-1]), 4),
                ordinary_capital_share_2040=rnd(float(wd["Ki"][-1] / Yw[-1]), 4),
                energy_materials_efficiency_2040=_sig(o["B"][-1]) if "B" in o else 1.0,
                open_work_pay_2040=_sig(work_pay(wd, TC - 1)["open"]), sigma_Z=rnd(float(dict(M.DEF, **spec["p"])["sigma_Z"]), 4))

def _ii_rank(vals):
    vals = sorted(((float(v), pk) for pk, v in vals.items() if pk not in _SG_UNRANKED and v is not None), reverse=True)
    ranks, prev, r_ = {}, None, 0
    for i, (v, pk) in enumerate(vals):
        if prev is None or v < prev * 0.995: r_ = i + 1; prev = v
        ranks[pk] = r_
    return ranks

_II = {"note": ("Bottlenecks attract invention: a named variant, off in every published world. The fixed factor is split "
                "into land (location, fixed) and energy and materials, whose efficiency grows each year by kappa x log2(their income share lag "
                "years earlier / their 2025 share). Shares are of national income on the site's accounting (cmp_world Zi, W, Mi, Ki over Yw); "
                "the land / energy-and-materials split uses the growth model's own split of the fixed factor's income. central_run_2040: each plan's "
                "first listed design, program kept, owners keep, a middling share escapes (as site/task_elasticity_sensitivity). finder: the two "
                "finder examples at its starting switches, 2040 feels-like dollars (as site/free_entry). ten_times_same_growth re-solves the very "
                "fast world's elasticity so its 2032-37 growth stays at the published target; ten_times_land_too lets land be engineered as well."),
       "settings": {n: dict(points_per_doubling=k, lag_years=lag, engineered_share_of_fixed_factor=rnd(ef, 3), same_growth=recal, keeps_pace=kp) for n, (k, lag, ef, recal, kp) in _II_SET.items()},
       "energy_materials_share_of_fixed_factor_2025": rnd(_II_EF, 3), "worlds": {}, "plans": {}, "rank_2040_central_run": {}, "finder": {}}
for name in _II_SET:
    _ii_apply(name)
    _II["worlds"][name] = {wl: _ii_world(wl) for wl in SITE_PACES}
    if name in _II_PLAN_SETS:
        for wl in _II_PLAN_WORLDS:
            pc = SITE_PACES[wl]
            for pk in SP_OWN:
                _II["plans"].setdefault(name, {}).setdefault(wl, {})[pk] = _sg_central_run(SP_OWN[pk][0][1], pc)
            _II["rank_2040_central_run"].setdefault(name, {})[wl] = {c: _ii_rank({pk: _II["plans"][name][wl][pk][c] for pk in SP_OWN}) for c in _SG_CLS}
    if name in _II_EX_SETS:
        for wl in _II_PLAN_WORLDS:
            _II["finder"].setdefault(name, {})[wl] = dict(keeps_job=_fe_example(SITE_PACES[wl], "working"), loses_job=_fe_example(SITE_PACES[wl], "lost"))
M.DEF.update(_II_SAVE); PACE_C["measured"]["p"]["sigma_Z"] = _II_SZ0; _WCACHE.clear(); _GDPN.clear()

# the 'off' row is the published model: it must reproduce published figures
for wl in _II_PLAN_WORLDS:
    for pk in ("none", "pick"):
        assert _II["plans"]["off"][wl][pk]["median_worker"] == ST["task_elasticity_sensitivity"]["plans"][pk][wl]["central"]["central_run_2040"]["median_worker"], f"induced: {wl} {pk} off-run differs"
    assert _II["worlds"]["off"][wl]["open_work_pay_2040"] == ST["free_entry"]["worlds"][wl]["no_cap"]["2040"]["open_work"], f"induced: {wl} open pay differs"
    assert _II["finder"]["off"][wl]["keeps_job"] == ST["free_entry"]["closed_share_sweep"]["0.00"][wl]["finder_keeps_job_2040"], f"induced: {wl} finder differs"
# summaries the copy leans on
def _ii_ratio(a, b): return rnd(float(a) / float(b) - 1, 3) if (a is not None and b) else None     # change against the published run (0.02 = two percent higher)
_II["change_vs_published"] = {name: {wl: dict(
        income=_ii_ratio(_II["worlds"][name][wl]["income_2040_over_2025"], _II["worlds"]["off"][wl]["income_2040_over_2025"]),
        middle_adult_no_plan=_ii_ratio(_II["plans"][name][wl]["none"]["median_worker"], _II["plans"]["off"][wl]["none"]["median_worker"]),
        middle_adult_composite=_ii_ratio(_II["plans"][name][wl]["pick"]["median_worker"], _II["plans"]["off"][wl]["pick"]["median_worker"]),
        rank_middle_adult_same=_II["rank_2040_central_run"][name][wl]["median_worker"] == _II["rank_2040_central_run"]["off"][wl]["median_worker"],
        best_plan_middle_adult_same=(min(_II["rank_2040_central_run"][name][wl]["median_worker"], key=_II["rank_2040_central_run"][name][wl]["median_worker"].get)
                                     == min(_II["rank_2040_central_run"]["off"][wl]["median_worker"], key=_II["rank_2040_central_run"]["off"][wl]["median_worker"].get)))
    for wl in _II_PLAN_WORLDS} for name in _II_PLAN_SETS if name != "off"}
_II_RULE = [n for n in _II_SET if not _II_SET[n][4]]      # the runs that follow the share; the keep-pace runs are bounds
_II["rule_runs"] = _II_RULE
_II["very_fast_fixed_factor_share_2040_lowest_any_setting"] = min(_II["worlds"][n]["very_fast"]["fixed_factor_share_2040"] for n in _II_RULE)
_II["very_fast_fixed_factor_share_2040_lowest_any_setting_percent"] = float(f"{100 * _II['very_fast_fixed_factor_share_2040_lowest_any_setting']:.1f}")
_II["very_fast_wage_share_2040_highest_any_setting"] = max(_II["worlds"][n]["very_fast"]["wage_share_2040"] for n in _II_RULE)
_II["calmer_worlds_income_change_2040_largest_any_setting"] = max(abs(v[wl]["income_2040_over_2025"] / _II["worlds"]["off"][wl]["income_2040_over_2025"] - 1) for v in (_II["worlds"][n] for n in _II_RULE) for wl in ("little_happens", "fast"))
_II["very_fast_income_change_lag_2_and_6_vs_lag_4"] = {n: rnd(_II["worlds"][n]["very_fast"]["income_2040_over_2025"] / _II["worlds"]["historical_pace"]["very_fast"]["income_2040_over_2025"] - 1, 3) for n in ("historical_pace_lag_2", "historical_pace_lag_6")}
_II["very_fast_income_gain_ten_times_lag_8_vs_lag_4"] = dict(lag_4=_II["change_vs_published"]["ten_times_historical"]["very_fast"]["income"],
    lag_8=rnd(_II["worlds"]["ten_times_lag_8"]["very_fast"]["income_2040_over_2025"] / _II["worlds"]["off"]["very_fast"]["income_2040_over_2025"] - 1, 3))
_II["fixed_factor_share_2025"] = rnd(float(cmp_world(SITE_PACES["very_fast"], False, False)["Zi"][0] / cmp_world(SITE_PACES["very_fast"], False, False)["Yw"][0]), 3)
_II["very_fast_middle_adult_change_ten_times_by_plan"] = {pk: _ii_ratio(_II["plans"]["ten_times_historical"]["very_fast"][pk]["median_worker"], _II["plans"]["off"]["very_fast"][pk]["median_worker"]) for pk in SP_OWN}
ST["induced_invention"] = _II
print("induced_invention:", json.dumps({n: {wl: (v[wl]["income_2040_over_2025"], v[wl]["fixed_factor_share_2040"], v[wl]["land_share_2040"], v[wl]["wage_share_2040"]) for wl in ("very_fast", "explosive")} for n, v in _II["worlds"].items()}), file=sys.stderr, flush=True)
print("induced_invention change:", json.dumps(_II["change_vs_published"]), file=sys.stderr, flush=True)
