# Collectability arm (1 December 2026).  exec'd at the end of compare.py, after compare_referee.py.
# Adds RES["collectability"], COLLECT-TABLES.md and figures fig10..fig12.  Changes no earlier number:
# it defines its own world and plan functions (col_*) and never mutates CP, RP, TAB or any earlier table.
# Question: how much escapes a broad capital-income levy, how much escapes a machine permit, and does that
# flip the levy-versus-Plan-A ranking of section 13.11?  Both instruments get the same enforcement case and the
# same coordination regime in every run.  Every constant is tagged READ (primary text saved under
# ../sources/collect/ or ../sources/ and the quoted figure checked in the saved text), READ-X (seen only in a
# search-engine excerpt of the source; the direct fetch was blocked), DERIVED or ASSUMED.
from scipy.optimize import brentq as _cbq

CASES = ("low", "central", "high")
REGIMES = ("none", "US-only", "US+China", "near-global")
TREATY = ("US+China", "near-global")            # regimes in which a cap, a permit and a shared machine registry can exist

# ------------------------------------------------------------------ levy leakage
LV = dict(
    # (a) domestic non-compliance, independent of the rate.  READ IRS Pub. 5784 table 2-4 (tax years 2014-16), net
    # misreporting percentage: dividends and interest 4%; partnership / S-corporation / estate and trust income 12%;
    # capital gains 18%; income with little or no information reporting 55%.  low = dividends; central = pass-throughs;
    # high = ASSUMED blend (three quarters at the capital-gains rate, a fifth at the no-reporting rate).
    n=dict(low=0.04, central=0.12, high=0.25),
    # (b) share of the base that is only reached when the owner realises a gain or takes a distribution (ASSUMED design
    # quality: 0 = fully accrual / entity-level levy) and the elasticity of realisations to the rate.  READ Agersnap and
    # Zidar (NBER w27705): ten-year elasticity of revenue to the rate -0.3 to -0.5, revenue-maximising rate 38 to 47
    # percent; READ-X (Princeton summary of the same paper): the Joint Committee on Taxation scores with -0.70.
    omega=dict(low=0.0, central=0.15, high=0.30),
    e_real=dict(low=0.3, central=0.5, high=0.7),
    TAU_REAL0=0.22,   # READ-X (Zidar note): elasticities evaluated at a 22 percent rate
    # (c) international shifting and relocation: share of the base lost = 1 - exp(-eps * mobility * differential).
    # eps is a semi-elasticity of the whole reported base to the tax differential, DERIVED three ways from READ figures:
    #   low 0.32: Torslov-Wier-Zucman (2021 draft): US domestic profits would be 10% higher without shifting -> base loss
    #             9.1% at a 35% US rate against havens taxing under 5% (differential 0.30): -ln(0.909)/0.30.
    #   central 1.0: Clausing (2020): US loss "about a third of federal corporate tax revenues" in 2017 -> base loss 25%
    #             at the same differential: -ln(0.75)/0.30 = 0.96; Beer-de Mooij-Liu (IMF WP/18/168) meta-analysis
    #             consensus semi-elasticity 1.0 (READ-X) for affiliates' reported profits.
    #   high 1.5: Beer-de Mooij-Liu abstract (READ): 1.5 "for the most recent year", and rising over time.
    eps=dict(low=0.32, central=1.0, high=1.5),
    TAU_HAVEN=0.05,   # READ-X Torslov-Wier-Zucman slides: havens "impose low rates of <5%"
    # (d) mobility of each base relative to today's corporate base (ASSUMED; the AI-economy unknown).  Machines:
    # low 0.5 = compute is physically traceable and there are few, huge taxpayers; central 1 = like today's
    # multinationals; high 2 = datacentres and robot factories can be sited anywhere and avoidance is AI-run.
    # Ordinary capital: 1 (it IS today's base).  Fixed factor (land, energy, materials): 0.25, taxable at source.
    mob=dict(M=dict(low=0.5, central=1.0, high=2.0), K=dict(low=1.0, central=1.0, high=1.0), Z=dict(low=0.25, central=0.25, high=0.25)),
    # (e) share of the differential that coordination closes.  near-global: READ EU Tax Observatory, Global Tax Evasion
    # Report 2024: the 140-country minimum tax, "initially expected to increase global corporate tax revenues by close to
    # 10%", had its expected revenue cut "by a factor of 2" by loopholes and "by a factor of 3" against a comprehensive
    # design -> central 0.5, high-leak 0.33; low-leak 0.9 ASSUMED (a design without the loopholes).  READ Mayer Brown /
    # OECD, 5 January 2026: US-parented groups are now excluded from the minimum tax's two main rules.
    # US+China: ASSUMED 0.6 of the near-global figure (third countries remain available).  none, US-only: 0.
    k={"none": dict(low=0.0, central=0.0, high=0.0), "US-only": dict(low=0.0, central=0.0, high=0.0),
       "US+China": dict(low=0.54, central=0.30, high=0.20), "near-global": dict(low=0.90, central=0.50, high=0.33)},
    # (f) capture: share of the base carved out by exemptions won politically.  Applied IDENTICALLY to permits given
    # away free.  ASSUMED 0 / 10% / 30%.  READ-X EIA, Doors Wide Open (2019): 89% of EU HFC quota is grandfathered free to
    # incumbents; READ (paper section 7) about EUR 200B of EU ETS allowances given free since 2008.
    capture=dict(low=0.0, central=0.10, high=0.30),
    # (g) destination-based design (tax where the buyers are, with investment expensed): no shifting channel by
    # construction (READ-X Auerbach, Devereux, Keen and Vella: "robust against avoidance through inter-company
    # transactions"; fraud of the VAT kind, "disguising domestic sales as exports, can be expected").  ASSUMED fraud rate.
    dest_fraud=dict(low=0.04, central=0.10, high=0.20),
    # (h) reporting error on a levy assessed per registered machine: READ IRS, 1% with withholding, 6% with reporting.
    reg_err=dict(low=0.01, central=0.04, high=0.06),
)
# ------------------------------------------------------------------ permit leakage
PM = dict(
    # (a) share of new machine units that reach the stock without a permit when the permit costs twice the unit's
    # build cost (smuggling, under-declared capability per chip, off-book builds).  Anchors, all high tax-to-cost goods:
    #   low 2%: READ authors' covert-projects supplement: Epoch's median is that 3.2% of compute sold to end-2025 was
    #           smuggled to China (80% interval 1.7 to 6.4), 2% assumed under Plan A; diversion of new chips "approximately
    #           zero" under their fab controls.
    #   central 12%: READ HMRC via ASH (2026): 12% of UK cigarettes illicit in 2024-25 after 25 years of enforcement (20%
    #           in 2000-01; hand-rolling tobacco 61% then, 19% now); READ-X NRC (2015): 8.5 to 21% of the US cigarette
    #           market; READ Agnew et al. (2009): illegal and unreported fishing 13 to 31% of catch, mean 18%; READ EIA
    #           (2019): illegal HFCs "more than 16%" of the 2018 EU quota; READ-X EIA/UNEP: illegal CFC trade 15 to 20%
    #           of legal trade at its 1990s peak; READ CNAS (2025): smuggled chips a median 6 to 10% of China's 2024 compute.
    #   high 35%: READ-X NRC: illicit share "as high as 45 percent in high-tax states, such as New York"; READ-X EIA:
    #           illegal refrigerant 50 to 80% of the Greek, Bulgarian and Romanian markets; CNAS upper bound 30 to 40%.
    s2=dict(low=0.02, central=0.12, high=0.35),
    RHO_EXP=0.5,      # ASSUMED: the illicit share rises with the square root of the tax-to-cost ratio
    RHO=2.5,          # DERIVED midpoint of READ (paper section 10e): the permit is 1.4 to 3.6 times the 2025 unit cost
    # (b) yearly chance that an off-book machine is found and seized, and the share of the free replication rate an
    # off-book fleet can reach while hiding (ASSUMED).  READ HMRC outputs 2025-26: 1.9 billion cigarettes seized against
    # 1.9 billion illicit ones smoked, i.e. about half of attempted supply intercepted in a mature regime -> central 0.5.
    h=dict(low=0.8, central=0.5, high=0.25),
    phi=dict(low=0.25, central=0.5, high=0.75),
    # (c) production outside the treaty, as a share of new units, growing with no seizure risk but the same supply
    # penalty (ASSUMED).  near-global: none.  US+China: READ authors' verification supplement: enforcing the permit
    # "might be very difficult if robot and/or AI compute production happens all over the world".
    s_out={"US+China": dict(low=0.0, central=0.05, high=0.15), "near-global": dict(low=0.0, central=0.0, high=0.0)},
    dN=0.25,          # ASSUMED in section 4 (explorer: chips 1/3, robots 1/5, READ)
    ETA=M.AUCTION_EFF # READ explorer: the auction captures 80% of the permit's value
)
# ------------------------------------------------------------------ deadweight
DW = dict(   # elasticity of the saving rate (ordinary capital) and of the uncapped machine build to (1 - tax rate)
    # ordinary capital: the model's saving-rate elasticity e implies a long-run capital-stock elasticity of e/(1-0.43).
    #   low 0.17 -> 0.30: READ Chodorow-Reich, Smith, Zidar and Zwick: the 2017 cut (35% to 21%, keep-rate +21.5%, plus
    #            expensing) raises long-run domestic corporate capital 6.4% in general equilibrium -> 0.064/0.215 = 0.30.
    #   central 0.5 -> 0.88 (section 13's value): READ Jakobsen, Jakobsen, Kleven and Zucman: long-run elasticity of
    #            taxable wealth to the after-tax return 0.77 (moderately wealthy) and 1.15 (very wealthy).
    #   high 0.65 -> 1.15.
    # machines: low 0 = the return is rent far above build cost, so a tax on it does not slow the build (READ Korinek and
    #   Lockwood: "taxing rents involves no efficiency cost"; READ authors: build cost "comparatively negligible");
    #   central 0.5 (section 13); high 1.0 = machines are bought out of their own after-tax earnings (an "AK" economy;
    #   READ Korinek and Lockwood: taxes on the normal return "discourage accumulation and reduce growth");
    #   extreme 2.0 = the referee's stress value.
    low=dict(eK=0.17, eM=0.0), central=dict(eK=0.5, eM=0.5), high=dict(eK=0.65, eM=1.0), extreme=dict(eK=0.65, eM=2.0))
G_SET = (6.0, 8.0, 16.0, 64.0)   # ASSUMED uncapped machine growth, x a year, at the authors' pace (section 12 swept the same values).
                                 # READ authors: robots could double in "a few days to a year"; AI population 100x a year.

OPT = dict(zmob=None,        # sensitivity: mobility of the fixed-factor base (None = 0.25; 1.0 = the bottleneck is as mobile as ordinary capital)
           dist_eff=False,   # sensitivity: saving and machine-building respond to the rate actually paid, not the statutory rate
           net=1.0)          # sensitivity: share of gross machine and ordinary-capital income the law's base reaches (0.6 = net of depreciation, the referee's figure in 13.11, from memory)
def levy_D(tau, c):
    """Domestic leakage: non-compliance plus deferral of the realisation-based part of the base."""
    shrink = (max(tau, LV["TAU_REAL0"]) / LV["TAU_REAL0"]) ** (-LV["e_real"][c])
    return 1 - (1 - LV["n"][c]) * (1 - LV["omega"][c] * (1 - shrink))
def levy_S(tau, base, c, regime):
    """International leakage: paper shifting, re-domiciling and physically siting the asset abroad."""
    d = max(tau - LV["TAU_HAVEN"], 0.0) * (1 - LV["k"][regime][c])
    mob = OPT["zmob"] if (base == "Z" and OPT["zmob"] is not None) else LV["mob"][base][c]
    return 1 - math.exp(-LV["eps"][c] * mob * d)
def levy_keep(tau, base, c, regime):
    """Share of the statutory liability on one base that an ordinary (source/residence) levy collects."""
    if c is None: return 1.0
    return (1 - LV["capture"][c]) * (1 - levy_D(tau, c)) * (1 - levy_S(tau, base, c, regime))
def permit_seed(rho, c): return 0.0 if c is None else min(0.9, PM["s2"][c] * (rho / 2.0) ** PM["RHO_EXP"])

def illicit_path(g_legal, g_free, c, regime, rho, start=2032, stop=None):
    """Legal stock follows g_legal.  From `start`, a share seed(rho) of new units is built or diverted off the books
    and the off-book fleet replicates at (1-h)(1+phi(g_free-1)); outside-treaty production is seeded at s_out and
    replicates at 1+phi(g_free-1).  Returns total growth factors, the legal share of new units, the off-book share of
    the stock."""
    n = len(g_legal); gt = np.array(g_legal, float).copy(); lshare = np.ones(n); xs = np.zeros(n)
    if c is None: return gt, lshare, xs
    s = permit_seed(rho, c); so = PM["s_out"].get(regime, dict(low=0, central=0, high=0))[c]; dN = PM["dN"]
    N, I, O = 1.0, 0.0, 0.0
    for t in range(n):
        xs[t] = (I + O) / (N + I + O); Nn = N * g_legal[t]
        on = YEARS[t] >= start and (stop is None or YEARS[t] < stop)
        if on:
            newN = max(Nn - (1 - dN) * N, 0.0); rep = 1 + PM["phi"][c] * (g_free[t] - 1)
            In = I * (1 - PM["h"][c]) * rep + s / (1 - s) * newN; On = O * rep + so / (1 - so) * newN
        else: In, On = I * g_legal[t], O * g_legal[t]
        tot0, tot1 = N + I + O, Nn + In + On
        if tot1 / tot0 > max(g_free[t], g_legal[t]):       # the off-book fleet cannot outgrow the physical limit
            sc = (max(g_free[t], g_legal[t]) * tot0 - Nn) / max(In + On, 1e-12); In *= sc; On *= sc; tot1 = Nn + In + On
        gt[t] = tot1 / tot0; newT = tot1 - (1 - dN) * tot0
        lshare[t] = min(1.0, max(Nn - (1 - dN) * N, 0.0) / newT) if (on and newT > 0) else 1.0
        N, I, O = Nn, In, On
    return gt, lshare, xs

_CW = {}
def col_world(pname, cap, decay, tauK=0.0, tauM=0.0, eK=0.5, eM=0.5, G=8.0, lag=1.0, pc=None, regime="near-global", reg_levy=None):
    """cmp_world with the deadweight elasticities, the uncapped speed and the permit timing explicit, plus an off-book
    machine fleet.  With pc=None, eK=eM=CP['EPS'], G=CP['G_UNCAPPED'] and lag=RP['PERMIT_LAG'] it returns cmp_world's numbers
    (checked below).  reg_levy=(tau, case): no cap, but a levy per registered machine creates its own off-book fleet."""
    key = (pname, cap, decay, round(tauK, 5), round(tauM, 5), eK, eM, G, lag, pc, regime, reg_levy, GS_DEFL[0], EDU_POS[0])
    if key in _CW: return _CW[key]
    spec = PACE_C[pname]; p = dict(spec["p"])
    if tauK > 0: p["s0"] = M.DEF["s0"] * (1 - tauK) ** eK
    b, g_c = M.paths(spec["pace"], cap=4.0); _, g_free = M.paths(spec["pace"], cap=G)
    g_u = np.where(YRS_C < 2032, g_free, 1 + (g_free - 1) * (1 - tauM) ** eM)
    g_cap = np.minimum(g_c, g_u)
    ls = np.ones(TC); xs = np.zeros(TC)
    if cap:
        gt, ls, xs = illicit_path(g_cap, g_free, pc, regime, PM["RHO"], 2032, CP["DECAY_YEAR"] if decay else None)
        g = gt if not decay else np.where(YRS_C < CP["DECAY_YEAR"], gt, g_u)
        gh = illicit_path(g_cap, g_free, pc, regime, PM["RHO"], 2032, None)[0] if decay else g
    elif reg_levy is not None and reg_levy[1] is not None:
        g, _, xs = illicit_path(g_u, g_free, reg_levy[1], "near-global", PM["RHO"] * reg_levy[0] / PM["ETA"], 2032, None); gh = g
    else: g = g_u; gh = g
    o = M.run_growth(b, g, p)
    Y = o["Y"]; Yn = np.append(Y[1:], Y[-1] * Y[-1] / Y[-2]); Yw = (Yn - Y) / np.log(Yn / Y)
    wsh = (1 - ALPHA_CAP) * o["sH"] / o["sH"][0]; nonw = o["sN"] + o["sK"] + o["sZ"]; W = wsh * Yw
    wd = dict(Y=Y, Yw=Yw, W=W, r=o["r"], g=Yn / Y - 1, beta=b, srate=o["s"], xs=xs, ls=ls,
              Mi=(1 - wsh) * o["sN"] / nonw * Yw, Ki=(1 - wsh) * o["sK"] / nonw * Yw, Zi=(1 - wsh) * o["sZ"] / nonw * Yw)
    wd["Zt"] = wd["Zi"]
    R = np.zeros(TC)
    if cap:
        oh = M.run_growth(b, gh, p) if decay else o
        R = M.permit_block(oh, eta=PM["ETA"], lag=lag)["R"].copy()
        if decay: R[YRS_C >= CP["DECAY_YEAR"]] = 0.0
    wd["R_all"] = R                                   # what an auction of every new unit, legal or not, would raise
    wd["R"] = R * ls * (1 - (LV["capture"][pc] if pc else 0.0))     # collected: legal units only, less permits given away
    wd["d"] = displaced_share(b); wd["u"] = 0.043 + wd["d"]
    mr = Yw / Yw[0]
    price_block(wd, mr)     # compare.py: the same price indexes, and the benefit index, as every other run
    _CW[key] = wd; return wd

def col_finish(wd, take, eq_cash, aid, decay, churn, zr=None):
    """The tail of run_plan (households, fiscal path, archetypes), unchanged."""
    z = lambda: np.zeros(TC); eq_cash = eq_cash.copy(); tgs = [_tg() for _ in range(TC)]
    if decay:
        for t in range(TC):
            if YEARS[t] >= CP["DECAY_YEAR"]: eq_cash[t] *= CP["KEEP"]
    eq_pa = eq_cash * SCALE_C; med, b50, t01m, b50avg, tcost = z(), z(), z(), z(), z()
    for t in range(TC):
        w_, y_, c_ = cmp_household(wd, t, eq_pa[t], take[t], tgs[t], churn, 0.0 if zr is None else float(zr[t]))
        s_ = M.ineq(w_, y_); med[t] = s_["median"]; b50[t] = s_["b50"]; t01m[t] = s_["top01_to_median"]; b50avg[t] = s_["b50"] * s_["mean"] / 0.5; tcost[t] = c_
    KIn = np.maximum(wd["Yw"] - wd["W"] - take, 0.0); rev = CP["TAU_LAB"] * wd["W"] + CP["TAU_CAP"] * KIn
    S0 = rev[0] + PRIM_DEF * wd["Yw"][0]; spend = S0 * (1 + CP["SPEND_G"]) ** np.arange(TC)
    plan_net = take - eq_cash - aid - tcost; D = DEBT0; debt = z()
    for t in range(TC):
        debt[t] = D; D = max(D * (1 + max(wd["g"][t], 0.02)) + spend[t] - rev[t] - plan_net[t], 0.0)
    arch, td = cmp_archetypes(wd, eq_pa, tgs)
    return dict(wd=wd, med=med, b50=b50, t01m=t01m, b50avg=b50avg, eq_pa=eq_pa, take=take, tcost=tcost, plan_net=plan_net,
                debt_gdp=debt / wd["Y"], arch=arch, displaced_year=td, info={}, aid=aid, eq_cash=eq_cash, eq_vest=z())

PS_C = np.where(YRS_C >= 2032, M.DIV_SHARE, 0.0)        # READ: Plan A's household share of permit money, year by year
def col_run(kind, pname, cap, decay, churn, tau=0.0, payout=None, design="ordinary", lc=None, pc=None, regime="near-global",
            dw="central", G=8.0, lag=1.0, lam=None, div_scale=1.0, t0=2032):
    """kind: 'none' | 'planA' | 'levy' | 'hybrid' (permit auction + levy on what is left).
    design: 'ordinary' (profits taxed where booked or where the owner lives) | 'registry' (machine income assessed per
    registered machine on the treaty's registry; other bases as ordinary) | 'dest' (cash-flow levy where the buyers are).
    lc / pc: levy / permit leakage case (None = none).  lam: uniform levy leakage that overrides lc (break-even search)."""
    e = DW[dw]; lev = kind in ("levy", "hybrid"); dist = lev and design != "dest"
    tK, tM = (tau, tau) if dist else (0.0, 0.0)          # ASSUMED, as in section 13: the statutory rate drives the growth response
    if dist and OPT["dist_eff"] and lc is not None: tK, tM = tau * levy_keep(tau, "K", lc, regime), tau * levy_keep(tau, "M", lc, regime)
    reg = (tau, pc) if (lev and design == "registry" and not cap) else None
    wd = col_world(pname, cap, decay, tK, tM, e["eK"], e["eM"], G, lag, pc if cap else None, regime, reg)
    z = lambda: np.zeros(TC); take, eq_cash, aid = z(), z(), z(); on = (YRS_C >= t0)
    auction = cap and kind in ("planA", "hybrid")
    if auction:
        take += wd["R"]; eq_cash += PS_C * div_scale * wd["R"]; aid += M.AID_SHARE * wd["R"]
    if lev:
        Mb = np.maximum(wd["Mi"] - (wd["R"] if auction else 0.0), 0.0)
        if lam is not None: kM = kK = kZ = (1 - lam) * np.ones(TC)
        elif design == "dest":
            kM = kK = kZ = None
        else:
            kK = levy_keep(tau, "K", lc, regime) * np.ones(TC); kZ = levy_keep(tau, "Z", lc, regime) * np.ones(TC)
            if design == "registry" and (regime in TREATY) and lc is not None:
                kM = (1 - LV["capture"][lc]) * (1 - LV["reg_err"][lc]) * (1 - wd["xs"])
            else:
                kM = levy_keep(tau, "M", lc, regime) * (1 - wd["xs"])       # off-book machines pay no levy either
        if design == "dest" and lam is None:
            base = np.maximum(wd["Yw"] - wd["W"] - wd["srate"] * wd["Yw"] - (wd["R"] if auction else 0.0), 0.0)   # sales less wages less investment
            lv = tau * base * (1 - (LV["dest_fraud"][lc] if lc else 0.0)) * (1 - (LV["capture"][lc] if lc else 0.0)) * on
        else: lv = tau * (OPT["net"] * Mb * kM + OPT["net"] * wd["Ki"] * kK + wd["Zt"] * kZ) * on
        take += lv; eq_cash += lv * (1.0 if payout is None else payout)
    return col_finish(wd, take, eq_cash, aid, decay, churn, (tau * kZ * on) if (lev and design != "dest" and kZ is not None) else None)   # asset mix: the share of land rent the levy takes

# ------------------------------------------------------------------ tie-out with the referee pass (no leakage, lag 0.5)
QC = {"parameters": dict(levy={k: v for k, v in LV.items()}, permit={k: (v if not isinstance(v, np.floating) else float(v)) for k, v in PM.items()}, deadweight=DW, uncapped_growth_set=list(G_SET))}
_a0 = summarize(col_run("planA", *REFW, lag=0.5)); _a1 = TAB["planA"][wname(REFW)]
_l0 = summarize(col_run("levy", "planA", False, False, False, tau=0.25, t0=2029, lag=0.5)); _l1 = TAB["levyubi"][wname(("planA", False, False, False))]
QC["tie_out"] = dict(planA_ref_world_median_here=rnd(_a0[MED], 6), planA_ref_world_median_section13=rnd(_a1[MED], 6),
    levy25_no_cap_median_here=rnd(_l0[MED], 6), levy25_no_cap_median_section13=rnd(_l1[MED], 6),
    planA_cheque_2035_here=rnd(_a0["payment_per_adult_2035"], 0), planA_cheque_2035_section13=rnd(_a1["payment_per_adult_2035"], 0))
assert abs(_a0[MED] - _a1[MED]) < 1e-9 and abs(_l0[MED] - _l1[MED]) < 1e-9, "collect.py does not reproduce section 13 at zero leakage"

# ------------------------------------------------------------------ matched sizes (statutory, no leakage, Plan A's own world)
def _shares(r):
    return float(r["take"][W32_].sum() / r["wd"]["Yw"][W32_].sum()), float(r["eq_cash"][W32_].sum() / r["wd"]["Yw"][W32_].sum())
SIZE = {}
for lag in (1.0, 0.5):
    tA, pA = _shares(col_run("planA", *REFW, lag=lag)); row = dict(planA_collects=tA, planA_pays=pA)
    for nm, design in (("ordinary", "ordinary"), ("dest", "dest")):
        f_full = lambda v: _shares(col_run("levy", *REFW, tau=v, payout=PS_C, design=design, lag=lag))[0] - tA
        f_pay = lambda v: _shares(col_run("levy", *REFW, tau=v, design=design, lag=lag))[1] - pA
        row[nm] = dict(full=(_cbq(f_full, 0.002, 0.98, xtol=1e-6) if f_full(0.98) > 0 else None), pay=(_cbq(f_pay, 0.002, 0.98, xtol=1e-6) if f_pay(0.98) > 0 else None))
    hp = lambda v: _shares(col_run("hybrid", *REFW, tau=v, div_scale=0.5, lag=lag))[1] - pA      # half the permit dividend + a levy paying the other half
    row["hybrid_levy_rate"] = _cbq(hp, 0.0005, 0.98, xtol=1e-6)
    SIZE[lag] = row
QC["matched_sizes"] = {f"lag={lag}": dict(planA_collects_share_of_GDP_2032_40=rnd(v["planA_collects"], 4), planA_pays_households=rnd(v["planA_pays"], 4),
    levy_rate_full_match=rnd(v["ordinary"]["full"], 4), levy_rate_payout_match=rnd(v["ordinary"]["pay"], 4),
    destination_levy_rate_full_match=rnd(v["dest"]["full"], 4) if v["dest"]["full"] else None, destination_levy_rate_payout_match=rnd(v["dest"]["pay"], 4) if v["dest"]["pay"] else None,
    hybrid_levy_rate_with_half_permit_dividend=rnd(v["hybrid_levy_rate"], 4)) for lag, v in SIZE.items()}

def plan_spec(name, lag=1.0):
    """Named plans of this section -> keyword arguments for col_run."""
    s = SIZE[lag]
    return {"planA": dict(kind="planA"), "none": dict(kind="none"),
            "levy_full": dict(kind="levy", tau=s["ordinary"]["full"], payout=PS_C), "levy_pay": dict(kind="levy", tau=s["ordinary"]["pay"]),
            "reg_full": dict(kind="levy", tau=s["ordinary"]["full"], payout=PS_C, design="registry"), "reg_pay": dict(kind="levy", tau=s["ordinary"]["pay"], design="registry"),
            "dest_pay": dict(kind="levy", tau=(s["dest"]["pay"] or 0.98), design="dest"),      # 0.98 if no rate below 100% can match
            "levy25": dict(kind="levy", tau=0.25, t0=2029),        # section 13's levy at its own scale: 25 percent from 2029, all paid out
            "hybrid": dict(kind="hybrid", tau=s["hybrid_levy_rate"], div_scale=0.5),
            "hybrid_reg": dict(kind="hybrid", tau=s["hybrid_levy_rate"], div_scale=0.5, design="registry")}[name]
PLAB = {"planA": "Plan A (permits + dividend)", "none": "No plan", "levy_full": "Levy, full match (same collected, Plan A's payout share)", "levy_pay": "Levy, payout match (pays out everything)",
        "reg_full": "Registry levy, full match", "reg_pay": "Registry levy, payout match", "dest_pay": "Destination-based cash-flow levy, payout match",
        "hybrid": "Hybrid: permits (half the dividend) + levy for the other half", "hybrid_reg": "Hybrid with the levy on the registry"}
_SC = {}
def S(name, wk, lc=None, pc=None, regime="near-global", dw="central", G=8.0, lag=1.0, lam=None, enacted=False):
    """Summary of one named plan in one world.  enacted=True: only Plan A and the hybrids bring the cap."""
    sp = plan_spec(name, lag); cap = wk[1]
    if enacted: cap = sp["kind"] in ("planA", "hybrid")
    if regime not in TREATY: cap = False               # no treaty, no cap, no permit
    if sp["kind"] in ("planA", "none"): lc = None      # permit-only plans have no levy to leak
    if not cap and sp.get("design") != "registry": pc = None   # no cap and no registry: no off-book fleet
    key = (name, wk[0], cap, wk[2], wk[3], lc, pc, regime, dw, G, lag, lam, OPT["zmob"], OPT["dist_eff"], OPT["net"], GS_DEFL[0], EDU_POS[0])
    if key not in _SC:
        _SC[key] = summarize(col_run(pname=wk[0], cap=cap, decay=wk[2], churn=wk[3], lc=lc, pc=pc, regime=regime, dw=dw, G=G, lag=lag, lam=lam, **sp))
    return _SC[key]
CAPW = [w for w in WORLDS if w[1]]; KEYW = [w for w in WORLDS if w[1] and w[0] == "planA"]; SCEN16 = [(p_, True, d_, h_) for p_ in PACE_C for d_ in (False, True) for h_ in (False, True)]
def h2h(a, b, worlds, metric=MED, **kw):
    """[worlds where plan a beats plan b, worlds where b beats a]."""
    en = kw.pop("enacted", False)
    va = [S(a, w, enacted=en, **kw)[metric] for w in worlds]; vb = [S(b, w, enacted=en, **kw)[metric] for w in worlds]
    return [sum(1 for x, y in zip(va, vb) if x > y * 1.0001), sum(1 for x, y in zip(va, vb) if y > x * 1.0001)]

# ------------------------------------------------------------------ 1. the leakage curves
RATES = (0.10, 0.15, 0.20, 0.26, 0.30, 0.41, 0.50, 0.60)
_rw = col_world(*REFW[:3], lag=1.0); _wm = {b: float(_rw[k][W32_].sum()) for b, k in (("M", "Mi"), ("K", "Ki"), ("Z", "Zt"))}; _wt = sum(_wm.values())
_cw = col_world("cowen", False, False); _wc = {b: float(_cw[k][W32_].sum()) for b, k in (("M", "Mi"), ("K", "Ki"), ("Z", "Zt"))}; _wct = sum(_wc.values())
def blended(tau, c, regime, wts, tot): return 1 - sum(wts[b] * levy_keep(tau, b, c, regime) for b in wts) / tot
QC["levy_leakage_curve"] = {reg: {c: {f"{t:.2f}": dict(domestic=rnd(levy_D(t, c), 3), capture=LV["capture"][c], shifting_machines=rnd(levy_S(t, "M", c, reg), 3), shifting_ordinary_capital=rnd(levy_S(t, "K", c, reg), 3),
        shifting_fixed_factor=rnd(levy_S(t, "Z", c, reg), 3), total_machines=rnd(1 - levy_keep(t, "M", c, reg), 3), total_ordinary_capital=rnd(1 - levy_keep(t, "K", c, reg), 3), total_fixed_factor=rnd(1 - levy_keep(t, "Z", c, reg), 3),
        total_blended_authors_pace=rnd(blended(t, c, reg, _wm, _wt), 3), total_blended_cowen_pace=rnd(blended(t, c, reg, _wc, _wct), 3)) for t in RATES} for c in CASES} for reg in REGIMES}
QC["levy_base_mix_2032_40"] = dict(authors_pace_cap={b: rnd(v / _wt, 3) for b, v in _wm.items()}, cowen_no_cap={b: rnd(v / _wct, 3) for b, v in _wc.items()})
# revenue-maximising statutory rate implied by each curve (static: leakage only), blended base at the authors' pace
def _peak(c, reg):
    ts = np.linspace(0.02, 0.98, 193); rv = [t * (1 - blended(t, c, reg, _wm, _wt)) for t in ts]; i = int(np.argmax(rv)); return rnd(float(ts[i]), 2), rnd(float(rv[i]), 3)
def _peakM(c, reg):
    ts = np.linspace(0.02, 0.98, 193); rv = [t * levy_keep(t, "M", c, reg) for t in ts]; i = int(np.argmax(rv)); return rnd(float(ts[i]), 2)
QC["levy_static_revenue_peak"] = {reg: {c: dict(blended_base_rate=_peak(c, reg)[0], machine_base_rate=_peakM(c, reg)) for c in CASES} for reg in REGIMES}
RHOS = (1.0, 1.4, 2.0, 2.5, 3.0, 3.6, 5.0)
QC["permit_leakage_curve"] = dict(share_of_new_units_off_book={c: {f"{r:.1f}": rnd(permit_seed(r, c), 3) for r in RHOS} for c in CASES},
    off_book_net_growth_factor={f"G={G:g}": {c: rnd((1 - PM["h"][c]) * (1 + PM["phi"][c] * (G - 1)), 2) for c in CASES} for G in G_SET},
    seizure_rate_needed_for_the_cap_to_hold={f"G={G:g}": {c: rnd(max(0.0, 1 - 4.0 / (1 + PM["phi"][c] * (G - 1))), 2) for c in CASES} for G in G_SET},
    seizure_rate_needed_if_off_book_replicates_freely={f"G={G:g}": rnd(1 - 4.0 / G, 2) for G in G_SET})
_ip = {}
for reg in TREATY:
    for G in G_SET:
        for c in CASES:
            w_ = col_world("planA", True, False, G=G, pc=c, regime=reg); w0 = col_world("planA", True, False, G=G)
            _ip[f"{reg}|G={G:g}|{c}"] = dict(off_book_share_of_stock={y: rnd(w_["xs"][ix(y)], 3) for y in (2033, 2035, 2038, 2040)},
                permit_money_collected_over_no_leak_2032_40=rnd(float(w_["R"][W32_].sum() / w0["R"][W32_].sum()), 3),
                permit_money_collected_over_no_leak_2035=rnd(float(w_["R"][ix(2035)] / w0["R"][ix(2035)]), 3),
                GDP_2040_over_no_leak=rnd(float(w_["Y"][-1] / w0["Y"][-1]), 2), machine_growth_2036=rnd(float(w_["Y"][ix(2037)] / w_["Y"][ix(2036)]), 2))
QC["permit_leakage_dynamics_authors_pace"] = _ip

# ------------------------------------------------------------------ 2. the 32-world rerun at matched size
LEVIES = ("levy_full", "levy_pay", "reg_full", "reg_pay", "dest_pay", "hybrid", "hybrid_reg")
def grid(regime, lag=1.0, dw="central", G=8.0, metric=MED, plans=LEVIES):
    out = {}
    for pl in plans:
        out[pl] = {}
        for lc in (None,) + CASES:
            for pc in (None,) + CASES:
                if (lc is None) != (pc is None): continue
                kw = dict(lc=lc, pc=pc, regime=regime, dw=dw, G=G, lag=lag, metric=metric)
                kw2 = {k: v for k, v in kw.items() if k != "metric"}; rr = [S(pl, w, **kw2)[metric] / S("planA", w, **kw2)[metric] for w in KEYW]
                out[pl][f"levy {lc or 'no leak'} | permit {pc or 'no leak'}"] = dict(authors_pace_cap_ratio_levy_over_planA=[rnd(min(rr), 3), rnd(max(rr), 3)], all_32=h2h(pl, "planA", WORLDS, **kw), cap_16=h2h(pl, "planA", CAPW, **kw), authors_pace_cap_4=h2h(pl, "planA", KEYW, **kw),
                    as_enacted_16=h2h(pl, "planA", SCEN16, enacted=True, **kw))
    return out
QC["rerun"] = {reg: {f"lag={lag}": {m: grid(reg, lag=lag, metric=m) for m in ((MED, MED32) if lag == 1.0 else (MED,))} for lag in (1.0, 0.5)} for reg in TREATY}
# levels in Plan A's own world
def levels(name, lc, pc, regime, lag=1.0, dw="central", G=8.0, wk=REFW, enacted=False):
    sp = plan_spec(name, lag); cap = wk[1] if not enacted else sp["kind"] in ("planA", "hybrid")
    if regime not in TREATY: cap = False
    r = col_run(pname=wk[0], cap=cap, decay=wk[2], churn=wk[3], lc=lc, pc=pc, regime=regime, dw=dw, G=G, lag=lag, **sp); s = summarize(r); wd = r["wd"]
    return dict(statutory_rate=rnd(sp.get("tau", 0.0), 3), collected_share_of_GDP_2032_40=rnd(float(r["take"][W32_].sum() / wd["Yw"][W32_].sum()), 4), paid_share_of_GDP_2032_40=rnd(float(r["eq_cash"][W32_].sum() / wd["Yw"][W32_].sum()), 4),
        collected_T_2035=rnd(float(r["take"][ix(2035)]), 1), cheque_2035=rnd(s["payment_per_adult_2035"], 0), cheque_2040=rnd(s["payment_per_adult_2040"], 0), b50_share_2035=rnd(s["b50_share_2035"], 4), b50_share_2040=rnd(s["b50_share_2040"], 4),
        worst_group=s["worst_group"], worst_group_real_income=rnd(s["worst_group_real_income"], 0), median_2028_40=rnd(s[MED], 3), median_2032_40=rnd(s[MED32], 3), bottom_half_2028_40=rnd(s[METRICS[1]], 3), GDP_2040_T=rnd(s["GDP_2040"], 0),
        off_book_share_of_machines_2035=rnd(float(wd["xs"][ix(2035)]), 3))
QC["levels_planA_own_world"] = {reg: {f"lag={lag}": {pl: {(c or "no leak"): levels(pl, c, c, reg, lag) for c in (None,) + CASES} for pl in ("planA",) + LEVIES} for lag in (1.0, 0.5)} for reg in TREATY}
QC["levels_by_pace_central_near_global_lag1"] = {pn: {pl: {(c or "no leak"): levels(pl, c, c, "near-global", 1.0, wk=(pn, True, False, False)) for c in (None,) + CASES} for pl in ("planA", "levy_pay", "reg_pay", "hybrid")} for pn in PACE_C}

# ------------------------------------------------------------------ 3. break-even leakage
def breakeven(pl, wk, pc, regime, lag=1.0, dw="central", G=8.0, metric=MED, enacted=False):
    """Uniform share of the levy that must go uncollected for Plan A (with permit leakage case pc) to tie it."""
    a = S("planA", wk, pc=pc, regime=regime, dw=dw, G=G, lag=lag, enacted=enacted)[metric]
    f = lambda lam: S(pl, wk, pc=pc, regime=regime, dw=dw, G=G, lag=lag, lam=round(lam, 4), enacted=enacted)[metric] - a
    if f(0.0) <= 0: return 0.0
    if f(1.0) >= 0: return 1.0
    return float(_cbq(f, 0.0, 1.0, xtol=2e-3))
def evidence_band(pl, regime, lag=1.0):
    tau = plan_spec(pl, lag)["tau"]; return {c: rnd(blended(tau, c, regime, _wm, _wt), 3) for c in CASES}
BE = {}
for reg in TREATY:
    BE[reg] = {}
    for lag in (1.0, 0.5):
        BE[reg][f"lag={lag}"] = {}
        for pl in ("levy_full", "levy_pay"):
            blk = dict(statutory_rate=rnd(plan_spec(pl, lag)["tau"], 3), evidence_band_ordinary_levy_blended_base=evidence_band(pl, reg, lag), by_permit_case={})
            for pc in (None,) + CASES:
                be = {wname(w): rnd(breakeven(pl, w, pc, reg, lag), 3) for w in (CAPW if lag == 1.0 else KEYW)}
                be2 = {wname(w): rnd(breakeven(pl, w, pc, reg, lag, metric=MED32), 3) for w in KEYW}
                ben = {wname(w): rnd(breakeven(pl, w, pc, reg, lag, enacted=True), 3) for w in SCEN16 if w[0] == "planA"}
                blk["by_permit_case"][pc or "no leak"] = dict(cap_worlds=be, authors_pace_min=min(be[wname(w)] for w in KEYW), authors_pace_max=max(be[wname(w)] for w in KEYW),
                    other_paces_min=(min(v for k, v in be.items() if not k.startswith("planA|")) if lag == 1.0 else None), authors_pace_2032_40=be2, authors_pace_as_enacted_levy_has_no_cap=ben)
            BE[reg][f"lag={lag}"][pl] = blk
QC["break_even_levy_leakage"] = BE

# ------------------------------------------------------------------ 4. deadweight: the levy's growth cost and the cap's
NOCAP_A = ("planA", False, False, False)
dwt = {}
for G in G_SET:
    g0 = S("none", NOCAP_A, G=G)["GDP_2040"]; gc = S("none", REFW, G=G)["GDP_2040"]
    row = dict(GDP_2040_no_cap_no_tax_T=rnd(g0, 0), GDP_2040_under_cap_T=rnd(gc, 0), cap_costs_share_of_2040_output=rnd(1 - gc / g0, 3), levy={})
    for d in DW:
        row["levy"][d] = {}
        for pl, lag_ in (("levy_full", 1.0), ("levy_pay", 1.0), ("levy_full", 0.5), ("levy_pay", 0.5)):
            if lag_ == 0.5 and G != 8.0: continue
            s_ = S(pl, NOCAP_A, dw=d, G=G, lag=lag_); a_ = S("planA", REFW, G=G, lag=lag_); pl0 = pl; pl = f"{pl}|lag={lag_}"
            _k = dict(dw=d, G=G, lag=lag_)
            row["levy"][d][pl] = dict(statutory_rate=rnd(plan_spec(pl0, lag_)["tau"], 3), GDP_2040_T=rnd(s_["GDP_2040"], 0), levy_costs_share_of_2040_output=rnd(1 - s_["GDP_2040"] / g0, 3), median_2028_40=rnd(s_[MED], 3), median_2032_40=rnd(s_[MED32], 3),
                planA_median_2028_40=rnd(a_[MED], 3), planA_median_2032_40=rnd(a_[MED32], 3), no_plan_median_2028_40=rnd(S("none", NOCAP_A, G=G)[MED], 3),
                as_enacted_16_levy_wins_planA_wins=h2h(pl0, "planA", SCEN16, enacted=True, **_k), as_enacted_16_central_leak=h2h(pl0, "planA", SCEN16, enacted=True, lc="central", pc="central", **_k),
                as_enacted_authors_pace_4=h2h(pl0, "planA", [w for w in SCEN16 if w[0] == "planA"], enacted=True, **_k), as_enacted_authors_pace_4_2032_40=h2h(pl0, "planA", [w for w in SCEN16 if w[0] == "planA"], enacted=True, metric=MED32, **_k),
                beats_no_plan_in_16_no_cap_worlds=h2h(pl0, "none", [w for w in WORLDS if not w[1]], **_k))
    dwt[f"G={G:g}"] = row
QC["deadweight"] = dwt
_ec = {d: dict(saving_rate_elasticity=DW[d]["eK"], implied_long_run_capital_stock_elasticity=rnd(DW[d]["eK"] / (1 - M.DEF["a"]), 2), machine_build_elasticity=DW[d]["eM"]) for d in DW}
QC["deadweight_cases"] = _ec

# ------------------------------------------------------------------ 5. no treaty: what a levy collects alone
NT = {}
for reg in ("none", "US-only"):
    NT[reg] = {}
    for pn in PACE_C:
        wk = (pn, False, False, False); NT[reg][pn] = {}
        for pl0, lag_ in (("levy_pay", 1.0), ("dest_pay", 1.0), ("reg_pay", 1.0), ("levy_pay", 0.5), ("dest_pay", 0.5), ("levy_full", 0.5)):
            pl = f"{pl0}|rate={plan_spec(pl0, lag_)['tau']:.3f}"; NT[reg][pn][pl] = {}
            for c in (None,) + CASES:
                r = col_run(pname=pn, cap=False, decay=False, churn=False, lc=c, pc=c, regime=reg, lag=lag_, **plan_spec(pl0, lag_)); s = summarize(r)
                NT[reg][pn][pl][c or "no leak"] = dict(share_of_statutory_levy_collected=None, collected_share_of_GDP_2032_40=rnd(float(r["take"][W32_].sum() / r["wd"]["Yw"][W32_].sum()), 4), cheque_2035=rnd(s["payment_per_adult_2035"], 0),
                    b50_share_2040=rnd(s["b50_share_2040"], 4), median_2028_40=rnd(s[MED], 3), no_plan_median_2028_40=rnd(S("none", wk)[MED], 3), GDP_2040_T=rnd(s["GDP_2040"], 0))
for reg in NT:
    for pn in NT[reg]:
        for pl in NT[reg][pn]:
            for c in NT[reg][pn][pl]: NT[reg][pn][pl][c]["share_of_statutory_levy_collected"] = rnd(NT[reg][pn][pl][c]["collected_share_of_GDP_2032_40"] / NT[reg][pn][pl]["no leak"]["collected_share_of_GDP_2032_40"], 3)
QC["no_treaty"] = NT

# ------------------------------------------------------------------ 6. which single assumptions flip the result
def flipline(opt=None, **kw):
    base = dict(lc="central", pc="central", regime="near-global", dw="central", G=8.0, lag=1.0); base.update(kw); out = {}
    old = dict(OPT); OPT.update(opt or {})
    for pl in ("levy_full", "levy_pay", "reg_pay", "hybrid"):
        out[pl] = dict(all_32=h2h(pl, "planA", WORLDS, **base), cap_16=h2h(pl, "planA", CAPW, **base), authors_pace_cap_4=h2h(pl, "planA", KEYW, **base),
                       authors_pace_cap_4_2032_40=h2h(pl, "planA", KEYW, metric=MED32, **base), as_enacted_16=h2h(pl, "planA", SCEN16, enacted=True, **base))
        rr = [S(pl, w, **base)[MED] / S("planA", w, **base)[MED] for w in KEYW]; out[pl]["authors_pace_cap_ratio_levy_over_planA"] = [rnd(min(rr), 3), rnd(max(rr), 3)]
    OPT.update(old)
    return out
QC["single_assumption_flips"] = {
    "central everything (near-global, lag 1, G=8)": flipline(),
    "permit timing: half-year lag (the convention behind '28 to 32 of 32')": flipline(lag=0.5),
    "levy leakage high, permit central": flipline(lc="high"),
    "levy leakage high, permit low": flipline(lc="high", pc="low"),
    "levy leakage low, permit high": flipline(lc="low", pc="high"),
    "coordination: US+China only": flipline(regime="US+China"),
    "coordination: US+China, levy leakage high, permit low": flipline(regime="US+China", lc="high", pc="low"),
    "uncapped speed 16x": flipline(G=16.0),
    "uncapped speed 6x": flipline(G=6.0),
    "deadweight high (machines bought from their own after-tax earnings)": flipline(dw="high"),
    "deadweight extreme (elasticity 2)": flipline(dw="extreme"),
    "deadweight low (machine income is rent)": flipline(dw="low"),
    "the bottleneck base is as mobile as ordinary capital": flipline(opt=dict(zmob=1.0)),
    "bottleneck mobile and levy leakage high": flipline(opt=dict(zmob=1.0), lc="high"),
    "growth responds to the rate actually paid, levy leakage high": flipline(opt=dict(dist_eff=True), lc="high"),
    "the levy's base is net income (60% of gross on machines and ordinary capital), same rates": flipline(opt=dict(net=0.6)),
    "net-income base and levy leakage high": flipline(opt=dict(net=0.6), lc="high"),
    "everything against the levy (leak high, permit low, deadweight extreme, half-year lag, US+China)": flipline(lc="high", pc="low", dw="extreme", lag=0.5, regime="US+China"),
    "everything against the permit (leak low, permit high, deadweight low, 16x)": flipline(lc="low", pc="high", dw="low", G=16.0),
}
# section 13's own levy (25 percent from 2029, not matched to Plan A's size) under the same leakage grid
QC["section13_levy_at_its_own_scale"] = {reg: {f"lag={lag}": grid(reg, lag=lag, plans=("levy25",))["levy25"] for lag in (1.0, 0.5)} for reg in TREATY}
RES["collectability"] = QC
exec(open(os.path.join(ROOT, "code", "collect_tables.py")).read())

# Referee pass on the collectability arm (added 2026-12-01).  Adds RES["collectability_referee"] and COLLECT-REFEREE-TABLES.md; changes nothing above.
exec(open(os.path.join(ROOT, "code", "collect_referee.py")).read())
