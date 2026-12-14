# Georgist arm (14 Dec 2026).  exec'd at the end of site_arm.py, after the deflation arm and before
# `RP.clear(); RP.update(_RP_SAVE)`.  Adds ST["georgist_check"] only (RES["site"] is the same object); changes no earlier number.
# Tests the long-run claim of Jeremy L. Amade Hill Edwards (Plan G co-author, X, 11 Dec 2026): in the long run capital's net
# return falls to its replacement cost and the rest of output flows to rents, so Plan G with a 100 percent land and resource tax,
# paid out equally, reduces inequality over time and offers a way up.  Reported as income spread (Gini, top 1 percent share, bottom
# half share) and rank movement among the model's fixed groups.  Record: plans-model/georgist-check/FINDINGS.md.
GEO = dict(ERODE_START=2030,        # ASSUMED (his "long run"): competition starts eroding capital's net return in 2030 ...
           ERODE_FULL=2060,         # ASSUMED: ... and by 2060 capital earns only what it costs to replace and run
           MACHINE_COST_SHARE=AUTO_COST_RANGE["central"],   # ASSUMED: building, running and replacing machines costs 35% of what they earn (the site's running-cost figure, borrowed); run also at 5% and 70%
           DK=M.DEF["dK"])          # READ explorer: ordinary capital wears out at 5.3% a year, so r/(r + 5.3%) of its income is net return
_GLR = [False]
_cmp_world_geo0 = cmp_world; _land_base_geo0 = _land_base
def _g_erode(y): return min(max((y - GEO["ERODE_START"]) / (GEO["ERODE_FULL"] - GEO["ERODE_START"]), 0.0), 1.0)
def cmp_world(pname, cap, decay, tauK=0.0, tauM=0.0, stress=False):
    """The assumed long-run world: what capital loses to competition becomes rent a land and resource tax can reach.  Permit
    money is already public and is not eroded.  Nobody's income before tax changes; only what a tax can reach."""
    wd = _cmp_world_geo0(pname, cap, decay, tauK, tauM, stress)
    if not _GLR[0]: return wd
    wd = dict(wd); e = np.array([_g_erode(y) for y in YEARS]); rr = np.maximum(wd["r"], 0.0)
    SM = e * (1 - GEO["MACHINE_COST_SHARE"]) * np.maximum(wd["Mi"] - wd["R"], 0.0); SK = e * wd["Ki"] * rr / (rr + GEO["DK"]); S = SM + SK
    wd["Mi"] = wd["Mi"] - SM; wd["Ki"] = wd["Ki"] - SK; wd["Zi"] = wd["Zi"] + S; wd["Zt"] = wd["Zt"] + S; wd["S_rent"] = S
    return wd
def _land_base(wd):
    S = wd.get("S_rent")
    if S is None: return _land_base_geo0(wd)
    z0 = float(wd["Zi"][0] / wd["Yw"][0])
    return SA["LAND_RENT_SHARE"] / z0 * (wd["Zi"] - S) + S, SA["RESOURCE_RENT_SHARE"] / z0 * (wd["Zi"] - S)
_GPL = {"none": SP_OWN["none"][0][1], "planA": SP_OWN["planA"][0][1], "planG": SP_OWN["planG"][0][1], "planG_100": _PG(1.0), "planG_100_world": _PG(1.0, True),
        "land_tax_100": _LT(1.0), "pick": SP_OWN["pick"][0][1], "altman": SP_OWN["altman"][0][1]}
def _g_pct(w, y):
    o = np.argsort(y, kind="mergesort"); cw = np.cumsum(w[o]) - w[o] / 2; p = np.empty_like(y); p[o] = cw / w.sum(); return p
def _g_one(sp, pace, churn, lcase, years):
    res = _site_run(sp, pace, False, churn, lcase); wd = res["wd"]; eq = res["eq_pa"]; n = len(pop[0]); out = {}
    w0, y0, _ = cmp_household(wd, 0, eq[0], res["take"][0], res["tgs"][0], churn, res["zr"][0]); base = y0[:n]
    for y in years:
        t = ix(y); w_, y_, _c = cmp_household(wd, t, eq[t], res["take"][t], res["tgs"][t], churn, res["zr"][t]); s_ = M.ineq(w_, y_)
        pa, pb = _g_pct(w_, np.tile(base, len(w_) // n)), _g_pct(w_, y_); tot = w_.sum()
        out[str(y)] = dict(gini=_sig(s_["gini"]), top_1_percent_share=_sig(s_["top1"]), bottom_half_share=_sig(s_["b50"]), payment_per_adult=_sig(eq[t]),
                           bottom_fifth_now_in_top_fifth=_sig(float(np.sum(w_ * ((pa < 0.2) & (pb >= 0.8))) / tot)),
                           rent_share_of_income=_sig(float(sum(_land_base(wd))[t] / wd["Yw"][t])), wage_share_of_income=_sig(float(wd["W"][t] / wd["Yw"][t])),
                           net_return_on_capital=_sig(float(wd["r"][t])), scarce_factor_share_of_income=_sig(float(wd["Zi"][t] / wd["Yw"][t])))
    return out
def _g_block(worlds, years):
    return {wn: {pk: {("new_firms_take_over" if ch else "owners_keep"): _g_one(sp, pace, ch, "central", years) for ch in (False, True)} for pk, sp in _GPL.items()} for wn, pace in worlds.items()}
GC = {"note": "Jeremy Edwards's long-run claim for Plan G, tested. Income spread among adults (Gini; top 1 percent and bottom half shares of income), the program holds, a middling share of each tax escapes. model_as_is: the model's own capital returns. assumed_long_run: his reasoning, ASSUMED: from 2030 to 2060 competition erodes capital's net return to its replacement cost and what it loses becomes rent a land and resource tax can reach. planG_100 is Plan G at a 100 percent rate (the traditional rate he describes); land_tax_100 is that tax with no cap or permits.",
      "assumptions": {k: (_sig(v) if isinstance(v, float) else v) for k, v in GEO.items()}}
_W4G = {"little_happens": "cowen", "fast": "middle", "very_fast": "measured", "explosive": "planA"}
for _m in (False, True):
    _GLR[0] = _m; _WCACHE.clear(); CONSENSUS = None
    GC[("assumed_long_run" if _m else "model_as_is")] = {"to_2040": _g_block(_W4G, (2025, 2030, 2035, 2040))}
_horizon(R2["HORIZON"])
_SLG = {"slow_low": "slow_low", "slow_mid": "slow_mid", "slow_high": "slow_high"}
for _m in (False, True):
    _GLR[0] = _m; _WCACHE.clear(); CONSENSUS = None
    GC[("assumed_long_run" if _m else "model_as_is")]["to_2060"] = _g_block(_SLG, (2025, 2030, 2040, 2050, 2060))
GC["machine_cost_range_middle_path_2060"] = {}
for _mc in (AUTO_COST_RANGE["low"], AUTO_COST_RANGE["high"]):
    GEO["MACHINE_COST_SHARE"] = _mc; _GLR[0] = True; _WCACHE.clear(); CONSENSUS = None
    GC["machine_cost_range_middle_path_2060"][str(_mc)] = {pk: _g_one(_GPL[pk], "slow_mid", False, "central", (2060,))["2060"] for pk in ("planG_100", "land_tax_100", "pick", "altman")}
GEO["MACHINE_COST_SHARE"] = AUTO_COST_RANGE["central"]; _GLR[0] = False
_horizon(2040)
YEARS = _H16["YEARS"]; M.YEARS = YEARS; ix = YEARS.index; W_YEARS = _H16["W_YEARS"]; W32_ = _H16["W32_"]; M.DIV_SHARE = _H16["DIV"]; M.AID_SHARE = _H16["AID"]
cmp_world = _cmp_world_geo0; _land_base = _land_base_geo0; _WCACHE.clear(); CONSENSUS = None
ST["georgist_check"] = GC
