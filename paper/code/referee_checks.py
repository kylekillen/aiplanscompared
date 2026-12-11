# Referee revision (exec'd at the end of run_part2.py). Added 2026-12-01 by the referee pass; see CHANGELOG.md.
# Nothing here changes an earlier number: every result is written under RES["referee_revision"].
RV = {}
_dump = json.load(open(os.path.join(M.DATA, "explorer_planA_dump.json"))); _cost = _dump["cost"]; _T = len(_cost)
_r = np.array([c["r"] for c in _cost]); _sc = np.array([c["surplus_per_chip_yr"] for c in _cost]); _sr = np.array([c["surplus_per_robot_yr"] for c in _cost])
_nH = np.array([c["surplusTax"]["new_H100e"] for c in _cost]); _nR = np.array([c["surplusTax"]["new_Robot"] for c in _cost])
_Hs = np.array([c["H100e"] for c in _cost]); _Qs = np.array([c["Q_robot"] for c in _cost])
_rev = np.array([c["surplusTax"]["cap_trade_revenue"] for c in _cost]) / 1e12
_Yw = np.array([c["Y"] for c in _cost]) / 1e12; _Ywn = np.append(_Yw[1:], _Yw[-1] ** 2 / _Yw[-2]); _YwinW = (_Ywn - _Yw) / np.log(_Ywn / _Yw)
_ETA = M.AUCTION_EFF
def _ext(a, j): return a[j] if j < _T else a[-1] * (a[-1] / a[-2]) ** (j - _T + 1)      # geometric extrapolation past 2040 (ASSUMED)
def _rx(j): return _r[min(j, _T - 1)]
def _price(t, L, s, start=0, extrap=False):
    """READ explorer costSide.js applyForwardPermitPricing: sum_{k=0..L-1} s(t+k)/prod_{j=1..k}(1+r(t+j)).
    start=1 shifts the whole lifetime one year later (unit built during t first earns in t+1)."""
    sm, disc = 0.0, 1.0
    for k in range(0, L + start):
        if k > 0: disc *= (1 + _rx(t + k))
        if k < start: continue
        if t + k >= _T and not extrap: break
        sm += _ext(s, t + k) / disc
    return sm
def _revenue(start, extrap):
    return np.array([_ETA * (_price(t, 3, _sc, start, extrap) * _nH[t] + _price(t, 5, _sr, start, extrap) * _nR[t]) / 1e12 if YEARS[t] >= 2032 else 0.0 for t in range(_T)])
def _lint(a, x):
    j = int(math.floor(x)); f = x - j
    return math.exp((1 - f) * math.log(max(_ext(a, j), 1e-9)) + f * math.log(max(_ext(a, j + 1), 1e-9)))
def _cumr(x0, x1, n=8):
    xs = np.linspace(x0, x1, n + 1); return np.trapezoid([math.log(1 + _rx(int(math.floor(x + 1e-12)))) for x in xs], xs)
def _cont_price(t, L, s, stock):
    """Timing-consistent price: units arrive through year t with density ~exp(g u) (g = log stock growth), each earns its
    own L years from its arrival date at the log-interpolated per-unit surplus, discounted continuously from the purchase date."""
    g = math.log(_ext(stock, t + 1) / stock[t]); us_ = np.linspace(0.0125, 0.9875, 40); w_ = np.exp(g * us_); w_ /= w_.sum(); tot = 0.0
    for u, wt in zip(us_, w_):
        tau = t + u; xs = np.linspace(0, L, 20 * L + 1)
        tot += wt * np.trapezoid([_lint(s, tau + x) * math.exp(-_cumr(tau, tau + x)) for x in xs], xs)
    return tot
_A = _revenue(0, False); _Ae = _revenue(0, True); _B = _revenue(1, True)
_C = np.array([_ETA * (_cont_price(t, 3, _sc, _Hs) * _nH[t] + _cont_price(t, 5, _sr, _Qs) * _nR[t]) / 1e12 if YEARS[t] >= 2032 else 0.0 for t in range(_T)])
assert np.allclose(_A, _rev, rtol=1e-3), "authors' permit formula did not reproduce from the dump"
_divf = lambda X: {y: rnd(M.US_TREATY_SHARE * X[ix(y)] * 1e12 * M.DIV_SHARE[ix(y)] / (ex["adults"][ix(y)] * 1e6), 0) for y in (2032, 2033, 2034, 2035, 2038, 2040)}
_four = (("authors", _A), ("authors_plus_tail", _Ae), ("lag1", _B), ("timing_consistent", _C))
RV["authors_permit_timing"] = dict(
    note="World permit revenue recomputed from the authors' own per-unit surplus, interest-rate and new-unit series (READ explorer dump). "
         "'authors' = their formula (a unit built during year t is credited year t's full surplus, undiscounted); 'authors_plus_tail' adds the "
         "post-2040 tail they truncate (geometric extrapolation, ASSUMED); 'lag1' starts the lifetime in t+1; 'timing_consistent' integrates over arrival dates within the year.",
    formula_reproduces_dump=True,
    world_revenue_T={k: dict(zip(YEARS[7:], arr(X[7:], 1))) for k, X in _four},
    share_of_world_window_GDP={k: dict(zip(YEARS[7:], arr(X[7:] / _YwinW[7:], 2))) for k, X in _four},
    ratio_to_authors={k: dict(zip(YEARS[7:], arr(X[7:] / _A[7:], 2))) for k, X in _four[1:]},
    us_dividend_per_adult={k: _divf(X) for k, X in _four},
    fleet_surplus_flow_jan1_world_T=dict(zip(YEARS[7:], arr((_sc * _Hs + _sr * _Qs)[7:] / 1e12, 1))))
# 2035 distribution if the permit take is the timing-consistent one
def _scen_scaled(year, k):
    i = ix(year); Y = ex["Ywin"][i]; W = ex["human_share"][i] * Y; R = ex["permit_us"][i] * k; D = M.DIV_SHARE[i] * R
    y, _ = M.household_year(pop, lab_sh, cap_sh, Y, W, R, D, ex["adults"][i], concept="explorer")
    return {kk: rnd(v, 4) for kk, v in M.ineq(pop[0], y).items()}
RV["household_2035_timing_consistent_permits"] = _scen_scaled(2035, _C[ix(2035)] / _A[ix(2035)])
RV["household_2032_timing_consistent_permits"] = _scen_scaled(2032, _C[ix(2032)] / _A[ix(2032)])

# the authors' own explorer re-run with a lower capital-labour elasticity (READ: live explorer, US view, 2026-12-01; data/explorer_sigma_sweep.json)
_sw = json.load(open(os.path.join(M.DATA, "explorer_sigma_sweep.json"))); _sd = json.load(open(os.path.join(M.DATA, "explorer_sigma_detail.json")))
_o = {}
for sg, dd in _sw.items():
    Rr = {r_["year"]: r_ for r_ in dd["rows"]}
    _o[sg] = dict(growth_2032_37=rnd((Rr[2037]["Y"] / Rr[2032]["Y"]) ** 0.2 - 1), multiple_2025_2040=rnd(Rr[2040]["Y"] / Rr[2025]["Y"], 1),
                  US_GDP_2035_T=rnd(Rr[2035]["Y"] / 1e12, 1), capital_share_2035=rnd(Rr[2035]["ks"]), human_share_2035=rnd(Rr[2035]["hs"]),
                  explorer_reported_dividend_2035=rnd(Rr[2035]["ubi"], 0), explorer_reported_US_permit_take_2035_T=rnd(Rr[2035]["tax"] / 1e12, 1))
for sg in ("0.5", "0.3", "1.1"):
    u35 = [u for u in _sd[sg]["us"] if u["year"] == 2035][0]; c35 = [c for c in _sd[sg]["cost"] if c["year"] == 2035][0]
    mi = (u35["ai"] + u35["rob"]) * u35["Y"] / 1e12
    _o[sg].update(machine_income_share_2035=rnd(u35["ai"] + u35["rob"]), US_machine_income_2035_T=rnd(mi, 1),
                  dividend_if_permits_capture_one_year_of_US_machine_income=rnd(0.75 * mi * 1e12 / (ex["adults"][ix(2035)] * 1e6), 0),
                  world_GDP_2035_in_cost_side_run_T=rnd(c35["Y"] / 1e12, 0))
RV["authors_explorer_sigma_Y_sweep"] = dict(by_sigma=_o,
    warning="At sigma_Y below 1 the explorer's permit module is priced off a world run whose output barely falls (world GDP 2035 stays near $1,100-1,400T "
            "while US GDP falls to $55-92T), so its reported dividend exceeds what US machine income could pay; the 'one year of machine income' line is the consistent bound.")

# feasibility of this paper's own lag conventions: can buyers recoup what they pay?
_o2 = {}
_g = worlds["planA"]; _mi = _g["sN"] * M.permit_block(_g)["Ywin"]
for l_ in (0.0, 0.5, 1.0):
    pbb = M.permit_block(_g, lag=l_); s_, e_ = ix(2032), ix(2040)
    _o2[f"lag={l_}"] = dict(sum_permit_revenue_2032_39=rnd(pbb["R"][s_:e_].sum(), 0), sum_machine_income_2032_39=rnd(_mi[s_:e_].sum(), 0),
                            ratio=rnd(pbb["R"][s_:e_].sum() / _mi[s_:e_].sum(), 2), dividend_2035=rnd(0.75 * pbb["R"][ix(2035)] * 1e12 / 299e6, 0))
RV["own_model_lag_feasibility"] = dict(by_lag=_o2, machine_income_share_2035=rnd(_g["sN"][ix(2035)]),
    note="A ratio above 1 means permit buyers pay more over 2032-39 than all machines earn over 2032-39; with interest near the growth rate the post-2039 tail cannot make that up. Only the one-year lag is feasible.")

# cap sweep with a positive build cost pinned by free entry at an uncapped growth factor G_free
_caps = [1.5, 2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 64]; _o3 = {}
def _gross(c):
    oo = M.run_growth(*M.paths(1.0, cap=c)); V = M.permit_block(oo, cost_share=0.0, lag=1.0)["V"]
    newN = np.append(oo["N"][1:] - 0.75 * oo["N"][:-1], 0.0); return V, newN
_grossc = {c: _gross(c) for c in set(_caps) | {6, 8, 16, 64}}
for Gf in (6, 8, 16, 64):
    costp = _grossc[Gf][0]; rows = []
    for c in _caps:
        if c > Gf: continue
        V, newN = _grossc[c]; Rv = _ETA * np.maximum(V - costp, 0) * newN
        rows.append(dict(cap=c, rev_2035_T=rnd(Rv[ix(2035)], 1), cum_rev_2032_39_T=rnd(Rv[ix(2032):ix(2040)].sum(), 0), dividend_2035=rnd(0.75 * Rv[ix(2035)] * 1e12 / 299e6, 0)))
    _o3[f"G_free={Gf}"] = dict(rows=rows, revenue_max_cap_2035=max(rows, key=lambda d_: d_["rev_2035_T"])["cap"], revenue_max_cap_cumulative=max(rows, key=lambda d_: d_["cum_rev_2032_39_T"])["cap"])
RV["cap_sweep_with_free_entry_cost"] = dict(by_G_free=_o3, note="Build cost per unit set so the permit is worth zero when the cap equals the uncapped growth factor G_free (ASSUMED values); one-year lag.")

# Monte Carlo variants, same seed and ranges: (b) conditional on the capability calendar arriving (pace = 1), (c) also with the feasible one-year lag
def _mc(fix):
    rng_ = np.random.default_rng(20261201); dv = []; b5 = []
    for _ in range(NDRAW):
        q_ = {k: rng_.uniform(*RANGES[k]) for k in RANGES}; q_.update(fix); h_ = headline(q_); dv.append(h_["dividend_2035"]); b5.append(h_["b50_share"])
    dv = np.array(dv); b5 = np.array(b5)
    return dict(fixed=fix, dividend_p5_p50_p95=[rnd(np.percentile(dv, p), 0) for p in (5, 50, 95)], share_ge_1M=rnd(np.mean(dv >= 1e6)), share_ge_100K=rnd(np.mean(dv >= 1e5)),
                share_ge_30K=rnd(np.mean(dv >= 3e4)), b50_share_p50=rnd(np.median(b5)))
RV["monte_carlo_variants"] = {"original_all_free": _mc({}), "pace_fixed_at_1": _mc({"pace": 1.0}), "pace_1_and_lag_1": _mc({"pace": 1.0, "lag": 1.0})}
RV["monte_carlo_range_asymmetry"] = {k: dict(lo=RANGES[k][0], hi=RANGES[k][1], central=rnd(CENTRAL[k]), central_at_edge=bool(CENTRAL[k] in RANGES[k])) for k in RANGES}

# history on a like-for-like basis: the dividend is a transfer, so the right comparator is the post-tax-and-transfer series
_k = int(np.nanargmax(wid["post_b50"]))
RV["history_post_tax"] = dict(b50_post_tax_max=(int(wid["year"][_k]), rnd(wid["post_b50"][_k], 2)), b50_post_tax_latest=(int(wid["year"][-1]), rnd(wid["post_b50"][-1], 2)),
    top1_post_tax_latest=rnd(wid["post_top1"][-1], 2), top1_post_tax_min=(int(wid["year"][int(np.nanargmin(wid["post_top1"]))]), rnd(np.nanmin(wid["post_top1"]), 2)))

# debt to 2032 if Treasuries roll at a 2% real rate rather than the model's marginal product of capital (8.5% in 2025)
_D = DEBT0
for t_, y_ in enumerate(YEARS):
    if y_ >= 2032: break
    _D = _D * 1.02 + PRIM_DEF * ex["Ywin"][t_]
RV["debt_2032_at_2pct_real_T"] = rnd(_D, 1); RV["debt_2032_at_model_rates_T"] = rnd(base_debt[ix(2032)], 1)
RES["referee_revision"] = RV
