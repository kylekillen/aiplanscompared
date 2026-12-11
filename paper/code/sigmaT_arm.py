# Task-elasticity sensitivity in the fast worlds (2026-12-11; Matt Clancy, "How easy is it to do x instead of y?").
# exec'd at the end of site_arm.py, after RES["site"] = ST and before the paper's settings are restored, so it runs in the
# site's own configuration.  Adds ST["task_elasticity_sensitivity"] only; restores sigma_T and clears the world caches, so no
# other key changes.  Same technology paths in every run (pace, automatable share, machine growth, cap, phi, and the very
# fast world's calibrated sigma_Z): only the elasticity of substitution between tasks, sigma_T, moves.  The buy-early wealth
# fund's purchase price (CONSENSUS, compare.py) is left at the calibrated little-happens world: the market is taken to have
# priced the calibrated view, whichever elasticity then turns out true.
_SG_CENTRAL = float(M.DEF["sigma_T"])
SGT = dict(
    MIDDLE=0.4,     # ASSUMED: a point between the two
    LOW=0.2,        # READ: the value Clancy uses in "How fast can a rich country grow?" Appendix 3 (site/sources_read/clancy_appendix3_elasticity), the low end his newer post discusses (Jones and Tonetti's preferred rho of -4)
)
_SG = (("central", _SG_CENTRAL), ("middle", SGT["MIDDLE"]), ("low", SGT["LOW"]))
_SG_WORLDS = ("fast", "very_fast", "explosive")
_SG_CLS = ("median_worker", "entry_worker", "no_assets")          # the households shown and ranked
_SG_UNRANKED = ("safety_pick",)     # the site does not rank the composite with a cap against the composite (its purpose is safety, which the model does not value)

def _sg_central_run(sp, pc):
    """Each plan's first listed design (the same convention as site/paired_composite_vs_altman/yearly_paths_central_case),
    the program holds, today's owners keep their share, a middling share escapes (nothing escapes for plans with no tax).
    Every household class is stored, so checks can cover all of them; the tables show three."""
    leaky = (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak"))
    cls, pl = site_one(sp, pc, False, False, "central" if leaky else None)
    return {c: _sig(cls[c][0][0][-1]) for c in SITE_CLASSES}

_SGO = {"note": ("Same technology in every run (pace, automatable share, machine growth, cap); only the elasticity of substitution "
                 "between tasks (sigma_T) moves. 'central' is the calibrated value used everywhere else on the site. Household figures "
                 "are income in 2040 as a multiple of the same household's 2025 income. central_run_2040: each plan's first listed "
                 "design; the program holds, today's owners keep their share, a middling share escapes the tax (nothing escapes for "
                 "plans with no tax). range_2040: lowest and highest across every variant, as on the plan pages. rank: plans ordered "
                 "by the central run, best first, leaving out the composite with a cap (not ranked on this site); ties within half a "
                 "percent share a rank."),
        "sigma_T": {k: rnd(v, 4) for k, v in _SG}, "worlds": {}, "plans": {}, "rank_2040_central_run": {}}
for sname, s in _SG:
    M.DEF["sigma_T"] = s; _WCACHE.clear(); _GDPN.clear()
    for wl in _SG_WORLDS:
        pc = SITE_PACES[wl]; wn = cmp_world(pc, False, False); wc = cmp_world(pc, True, False)
        _SGO["worlds"].setdefault(wl, {})[sname] = dict(
            growth_2030_40=rnd((wn["Y"][-1] / wn["Y"][ix(2030)]) ** 0.1 - 1, 3),
            growth_2030_40_under_the_cap=rnd((wc["Y"][-1] / wc["Y"][ix(2030)]) ** 0.1 - 1, 3),
            output_2040_over_2025=_sig(wn["Y"][-1] / wn["Y"][0]),
            wage_share_of_income_2035=rnd(wn["W"][ix(2035)] / wn["Yw"][ix(2035)], 3), wage_share_of_income_2040=rnd(wn["W"][-1] / wn["Yw"][-1], 3),
            machine_share_of_income_2035=_sig(wn["Mi"][ix(2035)] / wn["Yw"][ix(2035)]),
            permit_revenue_share_of_income_2032_40=_sig(wc["R"][W32_].sum() / wc["Yw"][W32_].sum()),
            output_cost_of_cap_2040=rnd(1 - wc["Y"][-1] / wn["Y"][-1], 3))
        for pk in SP_OWN:
            cell = site_cell(SP_OWN[pk], pc)
            _SGO["plans"].setdefault(pk, {}).setdefault(wl, {})[sname] = dict(
                central_run_2040=_sg_central_run(SP_OWN[pk][0][1], pc),
                range_2040={c: dict(low=cell["classes"][c]["in_2040"]["low"], high=cell["classes"][c]["in_2040"]["high"]) for c in _SG_CLS},
                collected_share_of_income_2032_40=dict(low=cell["plan"]["collected_share_of_GDP_2032_40"]["low"], high=cell["plan"]["collected_share_of_GDP_2032_40"]["high"]))
        for c in _SG_CLS:
            vals = sorted(((float(_SGO["plans"][pk][wl][sname]["central_run_2040"][c]), pk) for pk in SP_OWN if pk not in _SG_UNRANKED), reverse=True)
            ranks, prev, r_ = {}, None, 0
            for i, (v, pk) in enumerate(vals):
                if prev is None or v < prev * 0.995: r_ = i + 1; prev = v
                ranks[pk] = r_
            _SGO["rank_2040_central_run"].setdefault(wl, {}).setdefault(sname, {})[c] = ranks
M.DEF["sigma_T"] = _SG_CENTRAL; _WCACHE.clear(); _GDPN.clear()
_SGO["plans_ranked"] = len([p for p in SP_OWN if p not in _SG_UNRANKED])

# the "machine share of exactly zero" in growth/sweep_sigmaT, explained: the complements limit, not a bug (Plan A's machine path, under its cap of four times a year)
_bA_, _gA_ = M.paths(1.0)
_SGO["why_machines_earn_almost_nothing"] = {}
for sname, s in _SG:
    _o = M.run_growth(_bA_, _gA_, {"sigma_T": s}); _i = ix(2035); _N = float(_o["N"][_i]); _b = float(_bA_[_i])
    _tN = _b ** (1 / s) * _N ** ((s - 1) / s); _tH = (1 - _b) ** (1 / s)
    _SGO["why_machines_earn_almost_nothing"][sname] = dict(machines_per_worker_2035=_sig(_N), automatable_share_2035=rnd(_b, 3),
        machine_share_of_labor_income_2035=_sig(_tN / (_tN + _tH)), growth_2032_37=rnd((_o["Y"][ix(2037)] / _o["Y"][ix(2032)]) ** 0.2 - 1, 3))

# checks the copy leans on (the build of the page asserts them, so a later model change cannot leave a stale sentence)
def _sg_ratios(pa, pb, wl, snames, classes):
    a, b = _SGO["plans"][pa][wl], _SGO["plans"][pb][wl]
    return [a[sn]["central_run_2040"][c] / b[sn]["central_run_2040"][c] for sn in snames for c in classes
            if a[sn]["central_run_2040"][c] is not None and b[sn]["central_run_2040"][c]]
_LOWS = ("middle", "low")
_SGO["checks"] = dict(
    planA_same_as_no_plan_within_one_percent_every_household_at_middle_and_low={wl: all(abs(r - 1) < 0.01 for r in _sg_ratios("planA", "none", wl, _LOWS, SITE_CLASSES)) for wl in _SG_WORLDS},
    composite_with_cap_vs_composite_largest_gap_at_middle_and_low={wl: rnd(max(abs(r - 1) for r in _sg_ratios("safety_pick", "pick", wl, _LOWS, _SG_CLS)), 4) for wl in _SG_WORLDS},
    composite_with_cap_vs_composite_middle_adult_explosive_calibrated=rnd(_SGO["plans"]["safety_pick"]["explosive"]["central"]["central_run_2040"]["median_worker"] / _SGO["plans"]["pick"]["explosive"]["central"]["central_run_2040"]["median_worker"], 3),
    composite_rank_middle_adult={wl: {sn: _SGO["rank_2040_central_run"][wl][sn]["median_worker"]["pick"] for sn, _ in _SG} for wl in _SG_WORLDS},
    planA_permit_revenue_share_of_income_2032_40_max_at_middle_and_low=_sig(max(_SGO["worlds"][wl][sn]["permit_revenue_share_of_income_2032_40"] for wl in _SG_WORLDS for sn in _LOWS)),
    output_cost_of_cap_2040_max_at_middle_and_low=rnd(max(_SGO["worlds"][wl][sn]["output_cost_of_cap_2040"] for wl in _SG_WORLDS for sn in _LOWS), 4),
)
ST["task_elasticity_sensitivity"] = _SGO
