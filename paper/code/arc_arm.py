# Aschenbrenner's arc: a named variant of the explosive world.  exec'd at the end of site_arm.py after
# induced_arm.py, so it runs in the site's configuration.  Adds site/aschenbrenner_arc only; every switch it moves is restored.
#
# The arc, paraphrased from Leopold Aschenbrenner's investor letter (Situational Awareness LP, Letter 5, 24 Nov 2026, pp. 29-31,
# 98-101, 115-119): while AI improves itself, how fast people can build fabs, power and data centers limits compute; once AI
# designs the chips and robots build the fabs and data centers (he says by 2028/29) that limit goes; robotic industry can be
# sited much more flexibly.  In the model (planA.run_growth; N = machine workers in human-equivalents, chips x algorithms):
#   - the explosive world (its sigma_Z and the Plan A authors' calendar: half of tasks automatable in 2032), with
#   - a supply limit: from 2028 until the release year, machine workers grow at most window_pace a year (central 2.3x, Epoch
#     AI's installed-compute trend; range 2x, 4x).  It is a ceiling: on this calendar machines grow about 2x a year until 2032
#     anyway, so it binds only from 2032, when the explosive world's machines would start growing 8x a year;
#   - release (central 2033, range 2031, 2036): machine workers grow 8x a year again, the model's own uncapped pace;
#   - location: land, energy and materials return toward 2025's proportions from 2031, closing a third of the gap a year
#     (zrelax_*); variants: only energy and materials relax (land fixed), nothing relaxes, the very fast world's sigma_Z;
#   - in years the supply limit binds, a tax on machine income does not slow supply (compare.py fab_bound; ASSUMED);
#   - Plan A's cap as written (4x from 2032); under the binding-cap permit rule (compare.PERMIT_BIND, standard) its permits
#     sell for nothing in a year the cap is no tighter than the supply limit.
_AR_SZ_EXP = M.DEF["sigma_Z"]
_AR_SZ_VF = PACE_C["measured"]["p"]["sigma_Z"]
_AR_EF = M.DEF["energy_frac"]
_AR_REL = dict(zrelax_from=2031, zrelax_frac=1.0, zrelax_catch=0.33)
_AR_YRS = np.array(M.YEARS)

def _ar_base():
    b, _gc4 = M.paths(1.0, cap=4.0); _, gu8 = M.paths(1.0, cap=CP["G_UNCAPPED"]); return b, gu8.astype(float)

def _ar_paths(g_win, release, start=2028):
    def f():
        b, gu8 = _ar_base()
        win = (_AR_YRS >= start) & (_AR_YRS < release)
        gu = np.where(win, np.minimum(gu8, g_win), gu8)
        gc = np.where(_AR_YRS < 2032, gu, np.minimum(gu, 4.0))      # Plan A's cap as written, from 2032
        return b, gu.astype(float), gc.astype(float)
    return f

def _ar_spec(g_win=2.3, release=2033, rel=None, sz=None):
    p = dict(_AR_REL if rel is None else rel); p["sigma_Z"] = _AR_SZ_EXP if sz is None else sz
    _b, gu8 = _ar_base()
    fab = (_AR_YRS >= 2028) & (_AR_YRS < release) & (gu8 > g_win + 1e-9)       # years the supply limit binds
    return dict(pace=1.0, p=p, paths=_ar_paths(g_win, release), fab_bound=fab)

# name: (pace key, spec); the two published worlds come first as a check that nothing published moves
_AR_W = {
    "very_fast": ("measured", None), "explosive": ("planA", None),
    "arc_central": ("arc_c", _ar_spec()),
    "arc_window_2x": ("arc_w2", _ar_spec(g_win=2.0)),
    "arc_window_4x": ("arc_w4", _ar_spec(g_win=4.0)),
    "arc_release_2031": ("arc_r31", _ar_spec(release=2031)),
    "arc_release_2036": ("arc_r36", _ar_spec(release=2036)),
    "arc_land_fixed": ("arc_lf", _ar_spec(rel=dict(_AR_REL, zrelax_frac=_AR_EF))),
    "arc_no_relax": ("arc_nr", _ar_spec(rel={})),
    "arc_very_fast_sigmaZ": ("arc_vsz", _ar_spec(sz=_AR_SZ_VF)),
    "arc_very_fast_sigmaZ_land_fixed": ("arc_vszlf", _ar_spec(sz=_AR_SZ_VF, rel=dict(_AR_REL, zrelax_frac=_AR_EF))),
}
_AR_SETTINGS = {k: dict(window_pace=g, release=r, relaxes=rx, elasticity=el, relax_from=2031, relax_share_of_gap_a_year=0.33)
                for k, (g, r, rx, el) in {
                    "arc_central": (2.3, 2033, "land, energy and materials", "explosive"),
                    "arc_window_2x": (2.0, 2033, "land, energy and materials", "explosive"),
                    "arc_window_4x": (4.0, 2033, "land, energy and materials", "explosive"),
                    "arc_release_2031": (2.3, 2031, "land, energy and materials", "explosive"),
                    "arc_release_2036": (2.3, 2036, "land, energy and materials", "explosive"),
                    "arc_land_fixed": (2.3, 2033, "energy and materials only", "explosive"),
                    "arc_no_relax": (2.3, 2033, "nothing", "explosive"),
                    "arc_very_fast_sigmaZ": (2.3, 2033, "land, energy and materials", "very fast"),
                    "arc_very_fast_sigmaZ_land_fixed": (2.3, 2033, "energy and materials only", "very fast")}.items()}
for _k, (_pc, _sp) in _AR_W.items():
    if _sp is not None: PACE_C[_pc] = _sp

def _ar_world_paths(pc):
    spec = PACE_C[pc]
    if spec.get("paths") is not None: return spec["paths"]()
    b, g_c = M.paths(spec["pace"], cap=4.0); _, g_u = M.paths(spec["pace"], cap=CP["G_UNCAPPED"]); return b, g_u, g_c

_AR_YR_P = (2030, 2032, 2033, 2035, 2040)
_AR_CLS = ("median_worker", "never_hired", "displaced_professional", "top_1_percent")

def _ar_cells(sp, pc):
    leaky = (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak"))
    lc = "central" if leaky else None
    cls, pl = site_one(sp, pc, False, False, lc)
    res = _site_run(sp, pc, False, False, lc); wd = res["wd"]; eq = res["eq_pa"]
    out = {c: {str(y): _sig(cls[c][0][0][ix(y)], 3) for y in _AR_YR_P} for c in _AR_CLS}
    out["central_run_2040_2sf"] = {c: _sig(cls[c][0][0][-1]) for c in SITE_CLASSES}      # for the check against published cells
    out["take_share"] = {str(y): rnd(float(res["take"][ix(y)] / wd["Yw"][ix(y)]), 4) for y in range(2028, 2041)}
    iq = {}
    for y in _AR_YR_P:
        t = ix(y); w_, y_, _c = cmp_household(wd, t, eq[t], res["take"][t], res["tgs"][t], False, res["zr"][t]); s_ = M.ineq(w_, y_)
        iq[str(y)] = dict(gini=rnd(float(s_["gini"]), 3), top1=rnd(float(s_["top1"]), 3), b50=rnd(float(s_["b50"]), 3))
    out["ineq"] = iq
    return out

def _ar_world(pc):
    wd = cmp_world(pc, False, False); Yw = wd["Yw"]
    b, gu, gc = _ar_world_paths(pc); p = PACE_C[pc]["p"]
    o = M.run_growth(b, gu, p); Y, K, N, s = o["Y"], o["K"], o["N"], o["s"]
    Mi, Ki = o["sN"] * Y, o["sK"] * Y; q = Mi / N; dK = M.DEF["dK"]
    fab = PACE_C[pc].get("fab_bound")
    fab = np.zeros(len(Y), bool) if fab is None else np.asarray(fab, bool)
    last_fab = int(_AR_YRS[fab][-1]) if fab.any() else None
    # a year's growth factor sets the NEXT year's machine stock, so the limit shows a year later: the window is the years after a bound year
    win = np.append(False, fab[:-1])
    # Fortunes made in the window (the years after a bound growth factor, when the stock is held back): (a) the machines built by
    # its end, which never wear out in the growth model, as a share of all machine workers; (b) savings out of window-year machine
    # income, at the model's saving rate of income, either
    # reinvesting the same share of their return (as everyone in the model does) or every dollar of it; shares of ordinary capital.
    kw = kf = 0.0; Kw = np.zeros(len(Y)); Kf = np.zeros(len(Y))
    for t in range(len(Y)):
        Kw[t] = kw; Kf[t] = kf
        rk = Ki[t] / K[t]; inc = Mi[t] if win[t] else 0.0
        kw = (1 - dK) * kw + s[t] * (inc + rk * kw)
        kf = (1 - dK) * kf + s[t] * inc + rk * kf
    out = {}
    for y in range(2028, 2041):
        t = ix(y)
        fleet = float(N[ix(last_fab + 1)] / N[t]) if (last_fab is not None and y > last_fab) else None
        out[str(y)] = dict(income=_sig(Yw[t] / Yw[0], 3), machine_growth=rnd(float(gu[t]), 3), supply_limit_binds=bool(fab[t]), window=bool(win[t]),
                           compute=rnd(float(wd["Mi"][t] / Yw[t]), 4), capital=rnd(float(wd["Ki"][t] / Yw[t]), 4),
                           land_resources=rnd(float(wd["Zi"][t] / Yw[t]), 4), land_taxable=rnd(float(wd["Zt"][t] / Yw[t]), 4),
                           work=rnd(float(wd["W"][t] / Yw[t]), 4),
                           rent_per_unit_vs_2028=_sig(q[t] / q[ix(2028)], 2),
                           window_machines_share_of_fleet=(None if fleet is None else _sig(fleet, 2)),
                           window_savings_share_of_capital=rnd(float(Kw[t] / K[t]), 5),
                           window_savings_all_returns_reinvested_share_of_capital=rnd(float(Kf[t] / K[t]), 5))
    return out, dict(last_supply_bound_year=last_fab)

_AR = {"note": ("Aschenbrenner's arc: a named variant of the explosive world, off in every published figure. Explosive world "
                "(its sigma_Z and calendar) with a supply limit on machine workers of window_pace a year from 2028 until the release year (a "
                "ceiling: it binds only where the explosive path would grow faster, i.e. from 2032), then 8x a year; land, energy and materials "
                "return toward 2025's proportions from 2031, their efficiency closing a third of the remaining log gap to the machine-and-worker composite a year; in supply-bound years a tax on machine income "
                "does not slow supply. Shares are of national income on the site's accounting (cmp_world Mi, Ki, Zi, W over Yw); compute = "
                "machine income. rent_per_unit: machine income per machine worker, 2028 = 1. window_machines_share_of_fleet: machine workers "
                "built by the end of the window (the years after a bound growth factor, when the stock is held back) over all machine workers (they never "
                "wear out in the growth model). window_savings: savings out of window-year machine income at the model's saving rate, earning capital's return (reinvesting the saving "
                "rate of it, or all of it), over ordinary capital. Plan cells: each plan's first listed design, program kept, owners keep, a "
                "middling share escapes (as site/task_elasticity_sensitivity), multiples of the household's 2025 income. "
                "planA_old_permit_pricing: Plan A and Plan G with a permit priced whether or not the cap binds."),
       "settings": _AR_SETTINGS, "worlds": {}, "supply": {}, "plans": {}, "ranks": {}, "planA_old_permit_pricing": {}}
_AR_PLANS = [pk for pk in SP_OWN]
_AR["unranked"] = sorted(_SG_UNRANKED)
for _wl, (_pc, _sp) in _AR_W.items():
    _WCACHE.clear(); _GDPN.clear()
    _AR["worlds"][_wl], _AR["supply"][_wl] = _ar_world(_pc)
    _AR["plans"][_wl] = {pk: _ar_cells(SP_OWN[pk][0][1], _pc) for pk in _AR_PLANS}
    _AR["ranks"][_wl] = {c: {str(y): _ii_rank({pk: _AR["plans"][_wl][pk][c][str(y)] for pk in _AR_PLANS}) for y in _AR_YR_P} for c in _AR_CLS}
    if _wl in ("arc_central", "arc_release_2036"):
        PERMIT_BIND[0] = False; _WCACHE.clear(); _GDPN.clear()
        _AR["planA_old_permit_pricing"][_wl] = {pk: _ar_cells(SP_OWN[pk][0][1], _pc) for pk in ("planA", "planG")}
        PERMIT_BIND[0] = True; _WCACHE.clear(); _GDPN.clear()
for _k, (_pc, _sp) in _AR_W.items():
    if _sp is not None: PACE_C.pop(_pc, None)
_WCACHE.clear(); _GDPN.clear()

# the published worlds, run through this arm, must reproduce every published central-run cell (and the permit rule is standard)
for _wl in ("very_fast", "explosive"):
    for _pk in _AR_PLANS:
        for _c in SITE_CLASSES:
            if _pk not in ST["task_elasticity_sensitivity"]["plans"]: continue
            _pub = ST["task_elasticity_sensitivity"]["plans"][_pk][_wl]["central"]["central_run_2040"][_c]
            assert _AR["plans"][_wl][_pk]["central_run_2040_2sf"][_c] == _pub, f"arc: {_wl} {_pk} {_c} differs from the published cell"
for _wl in _AR["plans"]:
    for _pk in _AR["plans"][_wl]: _AR["plans"][_wl][_pk].pop("central_run_2040_2sf", None)

# summaries the copy leans on
_ARW = _AR["worlds"]; _ARC_ = _ARW["arc_central"]
def _ar_pct(v, n=1): return float(f"{100 * float(v):.{n}f}")
_AR["summary"] = dict(
    supply_bound_years={wl: [y for y in range(2028, 2041) if _ARW[wl][str(y)]["supply_limit_binds"]] for wl in _ARW if wl.startswith("arc_")},
    window_years={wl: [y for y in range(2028, 2041) if _ARW[wl][str(y)]["window"]] for wl in _ARW if wl.startswith("arc_")},
    land_fixed_middle_adult_no_plan_vs_explosive_2040=rnd(float(_AR["plans"]["arc_land_fixed"]["none"]["median_worker"]["2040"]) / float(_AR["plans"]["explosive"]["none"]["median_worker"]["2040"]) - 1, 3),
    compute_peak_percent={wl: _ar_pct(max(_ARW[wl][str(y)]["compute"] for y in range(2028, 2041)), 0) for wl in _ARW},
    compute_peak_year={wl: max(range(2028, 2041), key=lambda y: _ARW[wl][str(y)]["compute"]) for wl in _ARW},
    work_low_percent={wl: _ar_pct(min(_ARW[wl][str(y)]["work"] for y in range(2028, 2041)), 1) for wl in _ARW},
    work_low_year={wl: min(range(2028, 2041), key=lambda y: _ARW[wl][str(y)]["work"]) for wl in _ARW},
    planA_take_2032_percent=_ar_pct(_AR["plans"]["arc_central"]["planA"]["take_share"]["2032"], 1),
    planA_take_2032_old_pricing_percent=_ar_pct(_AR["planA_old_permit_pricing"]["arc_central"]["planA"]["take_share"]["2032"], 0),
    pick_take_2029_32_min_percent=_ar_pct(min(_AR["plans"]["arc_central"]["pick"]["take_share"][str(y)] for y in range(2029, 2033)), 0),
    pick_take_2029_32_max_percent=_ar_pct(max(_AR["plans"]["arc_central"]["pick"]["take_share"][str(y)] for y in range(2029, 2033)), 0),
    window_savings_central_release_percent=_ar_pct(_ARC_["2034"]["window_savings_share_of_capital"], 1),
    window_savings_central_2040_percent=_ar_pct(_ARC_["2040"]["window_savings_share_of_capital"], 2),
    window_savings_central_2040_all_reinvested_percent=_ar_pct(_ARC_["2040"]["window_savings_all_returns_reinvested_share_of_capital"], 2),
    pick_take_2029_32_explosive_max_percent=_ar_pct(max(_AR["plans"]["explosive"]["pick"]["take_share"][str(y)] for y in range(2029, 2033)), 0),
)
_AR["shares_2040_percent"] = {wl: {k: _ar_pct(_ARW[wl]["2040"][k], 1) for k in ("compute", "capital", "land_resources", "work")} for wl in _ARW}
_AR["rank_2040_middle_adult"] = {wl: _AR["ranks"][wl]["median_worker"]["2040"] for wl in _AR["ranks"]}
ST["aschenbrenner_arc"] = _AR
print("aschenbrenner_arc:", json.dumps(_AR["summary"]), json.dumps(_AR["shares_2040_percent"]), file=sys.stderr, flush=True)
print("aschenbrenner_arc ranks 2040:", json.dumps(_AR["rank_2040_middle_adult"]), file=sys.stderr, flush=True)
for _wl in ("arc_central", "arc_release_2036"):
    print("aschenbrenner_arc", _wl, json.dumps({y: {k: _ARW[_wl][y][k] for k in ("compute", "work", "land_resources", "rent_per_unit_vs_2028", "window_machines_share_of_fleet", "window_savings_share_of_capital", "window_savings_all_returns_reinvested_share_of_capital", "machine_growth")} for y in ("2030", "2032", "2033", "2034", "2035", "2036", "2037", "2040")}), file=sys.stderr, flush=True)
