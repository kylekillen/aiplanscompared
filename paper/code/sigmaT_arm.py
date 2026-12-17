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
            output_cost_of_cap_2040=rnd(1 - wc["Y"][-1] / wn["Y"][-1], 3),
            # What the work that remains pays: the multiple the household step (_site_arch) and the personal finder apply
            # to the pay of a worker who keeps the job, (W / (1 - d)) / W in 2025, with and without the cap; and the share of income all work earns.
            pay_for_remaining_work_2040=_sig(work_pay(wn, TC - 1)["open"]),      # free entry: open work's pay, shared with everyone who moved in
            pay_for_remaining_work_2040_under_the_cap=_sig(work_pay(wc, TC - 1)["open"]),
            work_share_of_income_2040=_sig((wn["W"][-1] + wn["Mi"][-1]) / wn["Yw"][-1], 2))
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

# What the work that remains pays: why it goes to extremes in the two fastest worlds.  Computed from the
# growth model alone (no plan runs), on each world's own path with nothing capped, so nothing else in results.json changes.
# pay_2040 is the multiple the household step applies to a worker who keeps the job: (W / (1 - d)) / W in 2025.
def _rw_world(pc, p_over=None, H=None):
    spec = PACE_C[pc]; p = dict(spec["p"]); p.update(p_over or {})
    b, _ = M.paths(spec["pace"], cap=4.0); _, g_u = M.paths(spec["pace"], cap=CP["G_UNCAPPED"])
    if H is None: o = M.run_growth(b, g_u, p); Hs = np.ones(TC)
    else:     # the same growth model with only the people still working doing the human tasks (H = 1 - d); H = 1 reproduces run_growth
        q = dict(M.DEF); q.update(p); a_, phi = q["a"], q["phi"]; rz = (q["sigma_Z"] - 1) / q["sigma_Z"]
        N, K = q["N0"], q["KY0"] * 30.6; L0, _ = M.task_labor(N, 1.0, b[0], q["sigma_T"]); M0 = K ** a_ * L0 ** (1 - a_); A = 1.0; r0 = None
        o = {k: [] for k in ("Y", "sH", "sZ")}; Hs = np.asarray(H(b), float)
        for t in range(TC):
            L, eN = M.task_labor(N, Hs[t], b[t], q["sigma_T"]); m = (K ** a_ * L ** (1 - a_)) / M0
            inner = (1 - phi) * m ** rz + phi; Y = 30.6 * A * inner ** (1 / rz); sZ = phi / inner; sK = a_ * (1 - sZ); sL = (1 - a_) * (1 - sZ)
            r = sK * Y / K - q["dK"]; r0 = r if r0 is None else r0; s = min(0.6, q["s0"] * max(r / r0, 0.05) ** q["s_eta"])
            o["Y"].append(Y); o["sH"].append(sL * (1 - eN)); o["sZ"].append(sZ)
            K = (1 - q["dK"]) * K + s * Y; N = N * g_u[t]; A *= (1 + q["gA"])
        o = {k: np.array(v) for k, v in o.items()}
    Y = o["Y"]; Yn = np.append(Y[1:], Y[-1] * Y[-1] / Y[-2]); Yw = (Yn - Y) / np.log(Yn / Y)
    W = o["sH"] / o["sH"][0] * Yw; d = displaced_share(b)
    per_head = W / Hs if H is not None else W / (1 - d)      # with H = 1 - d the human wage bill is already earned by the people working
    # free entry: the pay of open work in 2040, as compare.work_pay (the closed share at its published value)
    s40 = min(float(d[-1]), max(float(d[-1] - d[-3]), 0.0)); g_ = GATED[0]
    open40 = float(W[-1] / W[0]) * ((1 - g_) / ((1 - g_) * (1 - d[-1]) + (d[-1] - s40) * (1 - REENTRY_LOSS)) if (FREE_ENTRY and H is None) else 1.0 / (1 - d[-1]))
    return dict(pay_2040=float(per_head[-1] / per_head[0]), open_2040=open40, wage_bill_2040_over_2025=float(W[-1] / W[0]), income_2040_over_2025=float(Yw[-1] / Yw[0]),
                fixed_factor_share_2030=float(o["sZ"][ix(2030)]), fixed_factor_share_2040=float(o["sZ"][-1]), jobs_gone_2040=float(d[-1]))
_RW = {"note": ("Pay for the work that remains if nobody could move into it (the household step before free entry, site 1.13; now the pay of work closed to newcomers): "
                "(wage bill / (1 - share of workers displaced)) / the 2025 wage bill, from the growth model on each world's own path with nothing capped. "
                "central/open_pay_2040, sigma_T, sigma_Z: the pay of open work under free entry (compare.work_pay), the last two with one elasticity moved (very_fast at sigma_Z 0.9 is the explosive world). "
                "workers_only_check: the growth model run with only the people still working doing the human tasks (H = 1 - d), so output and "
                "the wage bill both answer to the smaller workforce; it is a consistency check, not a published world. "
                "if_the_displaced_shared_the_work: pay per adult of working age if everyone displaced instead shared the remaining work (the wage bill's own rise)."),
       "worlds": {}}
for wl in ("fast", "very_fast", "explosive"):
    pc = SITE_PACES[wl]; base = _rw_world(pc); wd_ = cmp_world(pc, False, False)
    assert abs(base["pay_2040"] / work_pay(wd_, TC - 1)["gated"] - 1) < 1e-9, "remaining-work pay no longer reproduces the household step's closed-work pay"
    assert abs(base["open_2040"] / work_pay(wd_, TC - 1)["open"] - 1) < 1e-9, "open-work pay no longer reproduces the household step"
    one = _rw_world(pc, H=lambda b: np.ones(len(b)))
    assert abs(one["income_2040_over_2025"] / base["income_2040_over_2025"] - 1) < 1e-9, "workers-only check no longer reproduces the growth model at H = 1"
    chk = _rw_world(pc, H=lambda b: 1 - displaced_share(b))
    q_ = dict(M.DEF); q_.update(PACE_C[pc]["p"])
    _RW["worlds"][wl] = dict(
        central=dict(sigma_T=rnd(q_["sigma_T"], 4), sigma_Z=rnd(q_["sigma_Z"], 4), pay_2040=_sig(base["pay_2040"]), wage_bill_2040_over_2025=_sig(base["wage_bill_2040_over_2025"]),
                     income_2040_over_2025=_sig(base["income_2040_over_2025"]), jobs_gone_2040=rnd(base["jobs_gone_2040"], 3),
                     # shares of national income on the site's own accounting (cmp_world: Zi, Mi, Ki and W over Yw), as everywhere else on the site
                     fixed_factor_share_2030=rnd(wd_["Zi"][ix(2030)] / wd_["Yw"][ix(2030)], 3), fixed_factor_share_2040=rnd(wd_["Zi"][-1] / wd_["Yw"][-1], 4),
                     wage_share_2040=rnd(wd_["W"][-1] / wd_["Yw"][-1], 4), machine_share_2040=rnd(wd_["Mi"][-1] / wd_["Yw"][-1], 4),
                     ordinary_capital_share_2040=rnd(wd_["Ki"][-1] / wd_["Yw"][-1], 4),
                     workers_per_job_left_2040=_sig(1 / (1 - base["jobs_gone_2040"]), 2),
                     open_pay_2040=_sig(base["open_2040"]), moved_in_pay_2040=_sig(base["open_2040"] * (1 - REENTRY_LOSS)),
                     open_over_closed_2040=_sig(base["open_2040"] / base["pay_2040"], 2), wage_bill_share_of_income_growth=_sig(base["wage_bill_2040_over_2025"] / base["income_2040_over_2025"], 2)),
        if_the_displaced_shared_the_work=dict(pay_2040=_sig(base["wage_bill_2040_over_2025"])),
        workers_only_check=dict(pay_2040=_sig(chk["pay_2040"]), income_2040_over_2025=_sig(chk["income_2040_over_2025"])),
        sigma_T={f"{s:.2f}": _sig(_rw_world(pc, {"sigma_T": s})["open_2040"]) for s in (0.2, 0.4, 0.6, 0.7, 0.85, 1.0)},      # free entry: open-work pay (before: closed)
        sigma_Z={f"{s:.2f}": _sig(_rw_world(pc, {"sigma_Z": s})["open_2040"]) for s in (0.5, 0.75, 0.9, 1.0)})
_SGO["remaining_work_pay"] = _RW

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
