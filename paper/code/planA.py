"""Plan A economics: growth, permit, household, fiscal, political-economy blocks.
Every constant is tagged READ (read in a primary source this session), DERIVED
(arithmetic on READ numbers) or ASSUMED (my choice). Run via run_all.py.
Real 2025 dollars throughout, as in the source.
"""
import json, math, csv, os
import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
YEARS = list(range(2025, 2041))

# ----------------------------------------------------------------------------
# 0. Authors' own model output (READ: extracted from the live econ-explorer page,
#    default "Plan A" preset, US region, 2026-12-01; data/explorer_planA_dump.json)
# ----------------------------------------------------------------------------
def load_explorer():
    d = json.load(open(os.path.join(DATA, "explorer_planA_dump.json")))
    us, cost = d["us"], d["cost"]
    ex = {"year": [r["year"] for r in us]}
    ex["Y"] = np.array([r["Y_predicted"] for r in us]) / 1e12          # US GDP, Jan-1 level, $T
    ex["Yworld"] = np.array([r["Y"] for r in cost]) / 1e12
    ex["r"] = np.array([r["r"] for r in us])                           # MPK = alpha*Y/K (their "interest rate")
    ex["K"] = np.array([r.get("K_predicted", r["K"]) for r in us]) / 1e12
    ex["adults"] = np.array([r["WorkingAgePop"] for r in us]) / 1e6    # millions (16+)
    ex["human_share"] = np.array([r["human_cog_share"] + r["human_phys_share"] for r in us])
    ex["cap_share"] = np.array([r["capital_share"] for r in us])
    ex["ai_share"] = np.array([r["ai_share"] for r in us])
    ex["robot_share"] = np.array([r["robot_share"] for r in us])
    ex["lfp"] = np.array([r["participation_rate"] for r in us])
    ex["s"] = np.array([r["savings_rate_eff"] for r in us])
    ex["ubi"] = np.array([r.get("ubi_per_person", 0.0) for r in us])
    ex["permit_world"] = np.array([r["surplusTax"]["cap_trade_revenue"] for r in cost]) / 1e12
    ex["permit_us"] = np.array([r.get("_cap_trade_tax", 0.0) for r in us]) / 1e12
    ex["pp_robot"] = np.array([r["surplusTax"]["permit_price_robot"] for r in cost])
    ex["pp_chip"] = np.array([r["surplusTax"]["permit_price_ai"] for r in cost])
    ex["new_robot_world"] = np.array([r["surplusTax"]["new_Robot"] for r in cost])
    ex["new_chip_world"] = np.array([r["surplusTax"]["new_H100e"] for r in cost])
    ex["P_S"] = np.array([r["P_S"] for r in us]); ex["P_G"] = np.array([r["P_G"] for r in us])
    # window (during-year) GDP: log-mean of consecutive Jan-1 levels (the authors' own convention)
    Y = ex["Y"]; Yn = np.append(Y[1:], Y[-1] * Y[-1] / Y[-2])
    ex["Ywin"] = (Yn - Y) / np.log(Yn / Y)
    ex["dist"] = d["dist"]
    ex["inputs"] = d["inputs"]
    return ex

# READ (explorer inputs): dividend and foreign-aid shares of the US permit take, anchors 2032/2035/2040
def share_path(a32, a35, a40):
    out = []
    for y in YEARS:
        if y < 2032: out.append(0.0)
        elif y <= 2035: out.append(a32 + (a35 - a32) * (y - 2032) / 3)
        else: out.append(a35 + (a40 - a35) * (y - 2035) / 5)
    return np.array(out)
DIV_SHARE = share_path(0.25, 0.75, 0.60)      # READ explorer ubi_share_us_2032/2035/2040
AID_SHARE = share_path(0.10, 0.10, 0.30)      # READ explorer ubi_share_us_foreign_*
US_TREATY_SHARE = 0.35                        # READ explorer PERMIT_REVENUE_SPLIT (35/20/45)
AUCTION_EFF = 0.80                            # READ explorer cs_auction_eff

# ----------------------------------------------------------------------------
# 1. GROWTH BLOCK
#   Y = A * [ (1-phi) * M^rz + phi * Z^rz ]^(1/rz),   M = K^a * L^(1-a)
#   L = task aggregate over a unit continuum (elasticity sigma_T); machines N can do
#       the automated fraction beta, humans H can do any task (perfect substitutes
#       within a task).  Z = fixed factor (land/energy/materials), normalised to 1.
#   K' = (1-dK) K + s(r) Y ;  N follows the scenario (capped) path.
# ----------------------------------------------------------------------------
DEF = dict(
    a=0.43,          # READ explorer alpha (capital share of the K-L nest)
    dK=0.053,        # READ explorer delta_K
    s0=0.19,         # READ explorer savings_rate
    s_eta=0.22,      # DERIVED: explorer saving rises 0.19->0.30 while r rises 0.138->1.05
    KY0=3.12,        # READ explorer initial K/Y
    phi=0.125,       # fixed-factor income share today: land 6.8% (READ explorer land_exp_share) + energy 5.7% of GDP (READ EIA, 2023)
    sigma_Z=0.9,     # ASSUMED central; swept 0.3..1.1
    sigma_T=0.9,     # DERIVED below so human share of labour income ~15% at beta=.95 (READ Plan A)
    gA=0.012,        # ASSUMED residual TFP growth
    # Induced invention on energy and materials (a named variant, 0 = off in every published world).
    # The fixed factor is split into land (location: cannot be made) and energy and materials (can be engineered).  When on,
    # the efficiency of energy and materials, B, grows each year by induce_kappa x log2(its income share induce_lag years
    # earlier / its 2025 share), at most induce_gmax a year: the more of income the bottleneck takes, the more invention goes
    # to it (Hicks 1932; Acemoglu 2002; Popp 2002).  B multiplies energy and materials inside the fixed-factor nest; land
    # stays at 1.  With induce_kappa = 0 the code path is the original one, number for number.
    induce_kappa=0.0,    # ASSUMED; swept.  Points of extra efficiency growth a year per doubling of the share
    induce_lag=4,        # READ Popp 2002 mean lag of energy patents behind energy prices 3.71 years, rounded
    induce_gmax=0.5,     # ASSUMED ceiling on efficiency growth a year
    induce_keep_pace=False,   # bound, not a world: energy and materials' efficiency moves one for one with the machine-and-worker composite
    energy_frac=0.057 / 0.125,   # READ: energy 5.7 of the 12.5 percent fixed-factor share (land 6.8)
    # Location stops being scarce (Aschenbrenner's arc; a named variant, None = off in every published world).
    # From zrelax_from, the part zrelax_frac of the fixed factor that relaxes (1.0 = all of it; energy_frac = energy and materials
    # only, land fixed) has an efficiency B that closes zrelax_catch of its log gap to the machine-and-worker composite m each
    # year: B = m x r0 ** ((1 - catch) ** (year - zrelax_from)), r0 = B / m in the start year.  2025 is untouched.
    zrelax_from=None,    # ASSUMED (arc: 2031, robotic industry sited much more flexibly, asteroid metals)
    zrelax_frac=1.0,
    zrelax_catch=0.0,    # ASSUMED (arc: a third of the gap a year)
    N0=0.16,         # DERIVED: explorer 2025 machine human-equivalents (25.6M AI + 1.5M robots) / 168.6M workers
)

def task_labor(N, H, beta, sigma_T):
    """Effective labour and the machine share of labour income."""
    # humans help on automated tasks while machines are scarce -> linear regime
    if N / max(beta, 1e-9) <= H / max(1 - beta, 1e-9):
        L = N + H
        return L, N / L
    if abs(sigma_T - 1) < 1e-9:
        L = (N / beta) ** beta * (H / (1 - beta)) ** (1 - beta)
        return L, beta
    rho = (sigma_T - 1) / sigma_T
    tN = beta ** (1 / sigma_T) * N ** rho
    tH = (1 - beta) ** (1 / sigma_T) * H ** rho
    return (tN + tH) ** (1 / rho), tN / (tN + tH)

def run_growth(beta_path, gN_path, p=None, Y0=30.6):
    """Simulate 2025-2040.  gN_path[t] = gross growth factor of machine stock from year t to t+1."""
    q = dict(DEF); q.update(p or {})
    a, phi = q["a"], q["phi"]
    rz = (q["sigma_Z"] - 1) / q["sigma_Z"] if abs(q["sigma_Z"] - 1) > 1e-9 else 0.0
    H, Z = 1.0, 1.0
    N, K = q["N0"], q["KY0"] * Y0
    out = {k: [] for k in ("Y", "K", "N", "r", "sZ", "sK", "sN", "sH", "s", "g")}
    kap = q.get("induce_kappa", 0.0) if rz != 0.0 else 0.0
    kp = bool(q.get("induce_keep_pace")) and rz != 0.0      # bound: energy and materials keep pace with the machines and workers (B = m)
    zf = q.get("zrelax_from") if rz != 0.0 else None     # location relaxes; None in every published world
    on = kap > 0 or kp or zf is not None
    if on: out.update(sE=[], B=[]); phiE = phi * (q["zrelax_frac"] if zf is not None else q["energy_frac"]); phiL = phi - phiE; B = 1.0
    m_prev = None
    L0, _ = task_labor(N, H, beta_path[0], q["sigma_T"]); M0 = K ** a * L0 ** (1 - a)
    A = 1.0
    r0 = None
    for t in range(len(YEARS)):
        L, eN = task_labor(N, H, beta_path[t], q["sigma_T"])
        m = (K ** a * L ** (1 - a)) / M0
        if zf is not None and YEARS[t] >= zf:
            if m_prev is None: m_prev = B / m      # r0: the relaxing part's scarcity in the start year
            B = m * m_prev ** ((1 - q["zrelax_catch"]) ** (YEARS[t] - zf))
        if rz == 0.0:
            Y = Y0 * A * m ** (1 - phi); sZ = phi
        elif on:     # induced invention: land fixed at 1, energy and materials at efficiency B
            inner = (1 - phi) * m ** rz + phiL * Z ** rz + phiE * B ** rz
            Y = Y0 * A * inner ** (1 / rz); sZ = (phiL * Z ** rz + phiE * B ** rz) / inner
            out["sE"].append(phiE * B ** rz / inner); out["B"].append(B)
        else:
            inner = (1 - phi) * m ** rz + phi * Z ** rz
            Y = Y0 * A * inner ** (1 / rz); sZ = phi * Z ** rz / inner
        sK = a * (1 - sZ); sL = (1 - a) * (1 - sZ)
        sN, sH = sL * eN, sL * (1 - eN)
        r = sK * Y / K - q["dK"]
        if r0 is None: r0 = r
        s = min(0.6, (q["s0"] if q.get("s0_path") is None else q["s0_path"][t]) * max(r / r0, 0.05) ** q["s_eta"])
        for k, v in zip(("Y", "K", "N", "r", "sZ", "sK", "sN", "sH", "s"), (Y, K, N, r, sZ, sK, sN, sH, s)):
            out[k].append(v)
        if q.get("mcost") is not None:      # building and running the machines uses up output (compare.MCOST): the same saving rate, applied to what is left; None in every published run
            wsh_ = (1 - q["mcost_alpha"]) * sH / out["sH"][0]; Mi_ = (1 - wsh_) * sN / (sN + sK + sZ) * Y; c_ = float(q["mcost"](r, gN_path[t], t))
            if t == 0: mc0_ = c_ * Mi_
            K = (1 - q["dK"]) * K + s * (Y - max(c_ * Mi_ - mc0_, 0.0))
        elif q.get("crowd_path") is None: K = (1 - q["dK"]) * K + s * Y
        else: K = (1 - q["dK"]) * K + max(s - q["crowd_path"][t], 0.0) * Y      # this change: a plan's extra borrowing takes this share of output out of investment (never below zero); None in every published run
        N = N * gN_path[t]
        A *= (1 + q["gA"])
        if zf is not None: pass
        elif kp: B = m      # keep pace: next year energy and materials stand where machines and work stand this year
        elif kap > 0:
            sE0 = out["sE"][0]; j = t - int(q["induce_lag"]) + 1     # the share induce_lag years before next year
            sl = out["sE"][j] if j >= 0 else sE0
            B *= 1 + min(q["induce_gmax"], kap * max(math.log2(sl / sE0), 0.0))
    for k in out: out[k] = np.array(out[k]) if k != "g" else out[k]
    out["g"] = np.append(out["Y"][1:] / out["Y"][:-1] - 1, np.nan)
    return out

def paths(pace, cap=4.0, cap_start=2032):
    """One dial.  pace in [0,1]: 0 = 'normal technology', 1 = Plan A's capability calendar.
    beta (automatable share) rises logistically to beta_T(pace); machine stock grows at
    gN(pace) before the cap year and min(gN_free, cap) afterwards."""
    beta_T = 0.08 + 0.91 * pace                    # ASSUMED mapping; pace=1 -> 0.99 (READ: 99% late 2030s)
    mid = 2032.0 + 6 * (1 - pace)                  # ASSUMED; pace=1 -> 50% automatable in 2032 (READ Plan A)
    beta = np.array([0.05 + (beta_T - 0.05) / (1 + math.exp(-1.1 * (y - mid))) for y in YEARS])
    g_pre = 1.10 + 0.86 * pace                     # DERIVED at pace=1: N/H 0.16 (2025) -> 18 (2032; READ "3bn AI workers, 30x") = 1.96x/yr
    gN = np.array([g_pre if y < cap_start else min(cap, 1.10 + (cap - 1.10) * pace) for y in YEARS])
    return beta, gN

def solve_pace(target, lo=0.0, hi=1.0, p=None, y0=2030, y1=2040):
    def f(x):
        b, g = paths(x); o = run_growth(b, g, p)
        i0, i1 = YEARS.index(y0), YEARS.index(y1)
        return (o["Y"][i1] / o["Y"][i0]) ** (1 / (y1 - y0)) - 1 - target
    return brentq(f, lo, hi, xtol=1e-4)

def calibrate_phi(target=0.90, sigma_Z=0.9):
    """Fixed-factor share that reproduces the authors' ~90%/yr average for 2032-37 under 4x/yr machines."""
    def f(phi):
        o = run_growth(*paths(1.0), {"sigma_Z": sigma_Z, "phi": phi})
        return (o["Y"][YEARS.index(2037)] / o["Y"][YEARS.index(2032)]) ** 0.2 - 1 - target
    return brentq(f, 0.01, 0.8)

def calibrate_sigma_T(target_human_share_of_labor=0.15, beta=0.95, N_over_H=18 * 4 ** 3):
    """READ Plan A: in 2035 machines do 95% of tasks = 85% by cost weight -> humans 15% of labour income."""
    f = lambda s: (1 - task_labor(N_over_H, 1.0, beta, s)[1]) - target_human_share_of_labor
    return brentq(f, 0.3, 0.999)

def required_fixed_share(ratio=0.5, a=0.43, eN=0.85, gK_over_gN=0.5):
    """Growth accounting: dlnY = (1-sZ)[(1-a) eN dlnN + a dlnK].  Solve sZ for dlnY/dlnN = ratio."""
    return 1 - ratio / ((1 - a) * eN + a * gK_over_gN)

# ----------------------------------------------------------------------------
# 2. PERMIT BLOCK
#   Shadow value of the right to add one machine unit at t (unit lives with decay dN):
#     V_t = sum_{k>=1} q_{t+k} (1-dN)^{k-1} / prod_{j=1..k}(1+r_{t+j})  -  c_t
#   q = machine rental = sN*Y/N.  Revenue_t = eta * V_t * (N_{t+1} - (1-dN) N_t).
# ----------------------------------------------------------------------------
def permit_block(g, eta=AUCTION_EFF, dN=0.25, cost_share=0.05, horizon=5, r_override=None, leak=0.0, lag=1.0, binds=None, cost_now=None):
    """g = output of run_growth.  dN: 0.25 ASSUMED (explorer: chips 1/3, robots 1/5 READ).
    cost_share: build cost as share of one year's rental (READ supplement: 'comparatively negligible'; ASSUMED 5%).
    leak: share of new units that escape the fee (static evasion).
    lag: years between paying for the permit and the unit earning rentals.
      lag=0 is the authors' booking convention (a unit permitted in year t earns year t's rental, undiscounted);
      lag=1 is a one-year build-and-deploy lag; values in between interpolate.
    binds: optional boolean array by year: the cap holds machine growth below what would be built anyway.
      Where it is False the permit sells for about nothing (R = 0): under a cap looser than the actual pace, anyone may build."""
    Y, N, sN = g["Y"], g["N"], g["sN"]
    r = g["r"] if r_override is None else np.full(len(Y), r_override)
    T = len(Y); q = sN * Y / N
    def qx(j): return q[j] if j <= T - 1 else q[-1] * (q[-1] / q[-2]) ** (j - (T - 1))
    def rx(j): return max(r[min(j, T - 1)], 0.0)
    V0 = np.zeros(T); V1 = np.zeros(T); R = np.zeros(T)
    for t in range(T - 1):
        pv0, disc = qx(t), 1.0                      # lag 0: first rental is this year's, undiscounted
        for k in range(1, horizon):
            disc *= (1 + rx(t + k)); pv0 += qx(t + k) * (1 - dN) ** k / disc
        pv1, disc = 0.0, 1.0                        # lag 1: first rental next year, discounted
        for k in range(1, horizon + 1):
            disc *= (1 + rx(t + k)); pv1 += qx(t + k) * (1 - dN) ** (k - 1) / disc
        V0[t] = max(pv0 - cost_share * qx(t), 0.0); V1[t] = max(pv1 - (cost_share * qx(t + 1) / (1 + rx(t + 1)) if cost_now is None else cost_now * qx(t)), 0.0)      # cost_now: the build cost as a share of the build year's rental (compare.MCOST per_new_machine); None in every published run
    V = (1 - lag) * V0 + lag * V1
    for t in range(T - 1):
        newN = N[t + 1] - (1 - dN) * N[t]
        R[t] = eta * V[t] * newN * (1 - leak) if YEARS[t] >= 2032 else 0.0
    R[-1] = R[-2] * (R[-2] / R[-3]) if R[-3] > 0 else 0.0     # extrapolate terminal year
    if binds is not None: R = np.where(np.asarray(binds, bool), R, 0.0)
    Yn = np.append(Y[1:], Y[-1] * Y[-1] / Y[-2]); Ywin = (Yn - Y) / np.log(Yn / Y)
    return dict(V=V, R=R, R_over_Ywin=R / Ywin, Ywin=Ywin, q=q)

def leakage_dynamics(eps0, G_legal=4.0, G_illicit=16.0, years=8):
    """Stock-flow evasion: an unpermitted fleet starting at eps0 of the stock replicates at the
    uncapped rate.  Returns the illicit share of the machine stock by year."""
    legal, ill = 1 - eps0, eps0; out = []
    for _ in range(years + 1):
        out.append(ill / (legal + ill)); legal *= G_legal; ill *= G_illicit
    return np.array(out)

def bond_price(coupon, y, n):
    return sum(coupon / (1 + y) ** k for k in range(1, n + 1)) + 1 / (1 + y) ** n

# ----------------------------------------------------------------------------
# 3. HOUSEHOLD BLOCK
# ----------------------------------------------------------------------------
def load_wid():
    def rd(name, col=None):
        rows = list(csv.reader(open(os.path.join(DATA, "raw", name))))
        h = rows[0]; out = {}
        for r in rows[1:]:
            if r[0] == "United States":
                out[int(r[2])] = [float(x) if x not in ("", None) else np.nan for x in r[3:]]
        return h[3:], out
    h, dist = rd("owid_income-share-distribution-before-tax-wid.csv")     # top1, 90-99, middle40, bottom50
    _, t01 = rd("owid_rich_richest_0_1pct_share.csv")
    _, gini = rd("owid_gini-coefficient-before-tax-wid.csv")
    _, post = rd("owid_income-share-distribution-after-tax-wid.csv")
    yrs = sorted(dist)
    W = dict(year=np.array(yrs),
             top1=np.array([dist[y][0] for y in yrs]), next9=np.array([dist[y][1] for y in yrs]),
             mid40=np.array([dist[y][2] for y in yrs]), b50=np.array([dist[y][3] for y in yrs]),
             top01=np.array([t01.get(y, [np.nan])[0] for y in yrs]),
             gini=np.array([gini.get(y, [np.nan])[0] for y in yrs]),
             post_top1=np.array([post.get(y, [np.nan] * 4)[0] for y in yrs]),
             post_b50=np.array([post.get(y, [np.nan] * 4)[3] for y in yrs]))
    return W

def load_dfa():
    rows = list(csv.DictReader(open(os.path.join(DATA, "raw", "dfa-networth-levels.csv"))))
    last = rows[-1]["Date"]; lv = {r["Category"]: r for r in rows if r["Date"] == last}
    nw = {k: float(v["Net worth"]) / 1e6 for k, v in lv.items()}        # $T
    tot = sum(nw.values())
    mort = sum(float(v["Home mortgages"]) for v in lv.values()) / 1e6
    return dict(date=last, nw=nw, total=tot, shares={k: v / tot for k, v in nw.items()}, mortgages=mort)

BR = ["b50", "mid40", "next9", "next09", "top01"]
MASS = np.array([0.5, 0.4, 0.09, 0.009, 0.001])
NCELL = [500, 400, 90, 90, 100]

def build_population(inc_shares):
    """Synthetic adult population (1,180 cells) matching five WID bracket shares exactly.
    Returns weights w and relative income x (mean 1), plus bracket index."""
    means = np.array(inc_shares) / MASS
    w, x, b = [], [], []
    # bottom 50: linear ramp 0.05..1.95 of bracket mean (ASSUMED shape)
    u = (np.arange(NCELL[0]) + 0.5) / NCELL[0]
    x += list(means[0] * (0.05 + 1.9 * u)); w += [MASS[0] / NCELL[0]] * NCELL[0]; b += [0] * NCELL[0]
    lo = means[0] * 1.95
    for k in (1, 2, 3):
        m = means[k]; u = (np.arange(NCELL[k]) + 0.5) / NCELL[k]
        f = lambda kk: lo * (math.exp(kk) - 1) / kk - m          # log-linear quantile function within bracket
        kk = brentq(f, 1e-6, 12) if m > lo * 1.0001 else 1e-6
        v = lo * np.exp(kk * u); v *= m / v.mean()
        x += list(v); w += [MASS[k] / NCELL[k]] * NCELL[k]; b += [k] * NCELL[k]
        lo = lo * math.exp(kk)
    m = means[4]; alpha = m / (m - lo) if m > lo else 3.0        # Pareto tail from the top-0.1% threshold
    u = (np.arange(NCELL[4]) + 0.5) / NCELL[4]
    v = lo * (1 - u) ** (-1 / alpha); v *= m / v.mean()
    x += list(v); w += [MASS[4] / NCELL[4]] * NCELL[4]; b += [4] * NCELL[4]
    return np.array(w), np.array(x), np.array(b)

def ineq(w, y):
    o = np.argsort(y); w, y = w[o], y[o]
    cw = np.cumsum(w); cy = np.cumsum(w * y); tot = cy[-1]
    L = lambda p: np.interp(p, cw, cy) / tot
    gini = 1 - np.sum(w * (2 * (cy - w * y / 2) / tot))
    med = np.interp(0.5, cw, y); mean = tot / cw[-1]
    t01 = (1 - L(0.999)) * tot / 0.001
    return dict(top01=1 - L(0.999), top1=1 - L(0.99), top10=1 - L(0.9), b50=L(0.5), gini=gini,
                median=med, mean=mean, top01_avg=t01, top01_to_median=t01 / med,
                top1_to_median=(1 - L(0.99)) * tot / 0.01 / med, p90_to_median=np.interp(0.9, cw, y) / med,
                top01_to_b50avg=t01 / (L(0.5) * tot / 0.5))

def household_year(pop, base_lab, base_cap, Y, W, R, D, adults, concept="cash", wage_conc=0.0, capture=1.0,
                   rent_to_owners=0.0, equal_cap=0.0):
    """Per-adult incomes ($) by cell.
    Y: during-year GDP ($T).  W: wage bill.  R: permit fees paid.  D: dividend pool.
    concept 'cash': owners bear the fee -> private capital income = Y - W - R (floored at 0).
    concept 'explorer': the authors' distribution accounting -> capital income = Y - W - D (incomes sum to GDP).
    concept 'na': permit outlays treated as asset purchases -> capital income = Y - W (incomes sum to GDP + D).
    wage_conc: share of the wage bill re-assigned to the top decile's workers (READ Plan A: remaining wages 'may be very concentrated').
    capture: share of capital income accruing to today's wealth holders in proportion to DFA shares; the rest goes to the top 0.1% (new fortunes).
    rent_to_owners: permit rents handed to owners (free allocation), $T.
    equal_cap: share of private capital income owned equally per adult (ownership broadened by saving out of dividends)."""
    w, x, b = pop
    KI = max(Y - W - {"cash": R, "explorer": D, "na": 0.0}[concept], 0.0) + rent_to_owners
    lab_sh = np.array(base_lab, float); cap_sh = np.array(base_cap, float)
    if wage_conc > 0:
        top = np.array([0, 0, 0.6, 0.25, 0.15]); lab_sh = (1 - wage_conc) * lab_sh / lab_sh.sum() + wage_conc * top
    lab_sh = lab_sh / lab_sh.sum()
    cap_sh = capture * cap_sh / cap_sh.sum() + (1 - capture) * np.array([0, 0, 0, 0, 1.0])
    y = np.zeros(len(w))
    for k in range(5):
        idx = b == k
        rel = x[idx] / np.sum(w[idx] * x[idx])                      # within-bracket distribution
        y[idx] = (W * lab_sh[k] + (1 - equal_cap) * KI * cap_sh[k]) * rel
    y = y * 1e12 / (adults * 1e6) + (D + equal_cap * KI) * 1e12 / (adults * 1e6)
    return y, KI

# price index: goods, services, housing/land, positional
BUDGET = {  # columns: goods, services, housing, positional.
    # Housing column DERIVED from BLS Consumer Expenditure Survey 2023, shelter / total spending by income quintile
    # (READ: 25.9%, 22.9%, 21.1%, 18.7%, 18.1% from lowest to highest quintile).  Other columns ASSUMED.
    "b50":   np.array([0.35, 0.38, 0.24, 0.03]),
    "mid40": np.array([0.31, 0.41, 0.20, 0.08]),
    "next9": np.array([0.25, 0.39, 0.18, 0.18]),
    "top1":  np.array([0.12, 0.30, 0.18, 0.40]),
}
def ces_price_index(shares, prices, zeta=0.5):
    if abs(zeta - 1) < 1e-9: return float(np.exp(np.sum(shares * np.log(prices))))
    return float(np.sum(shares * prices ** (1 - zeta)) ** (1 / (1 - zeta)))

# ----------------------------------------------------------------------------
# 5. POLITICAL ECONOMY: one-shot-deviation condition for keeping the dividend share
# ----------------------------------------------------------------------------
def keep_condition(s_keep=0.75, s_div=0.25, beta_hat=0.95, h=0.5, lock_cost=0.0):
    """Incumbent coalition gets (1-s)R each period while in office.  Diverting to s_div raises the
    flow but triggers removal with per-period hazard h*E (E = effective accountability in [0,1]).
    beta_hat = (1+g)/(1+r) x regime survival.  lock_cost = one-off cost of breaking an entrenchment
    (supermajority / constitutional), in units of one period's R.
    Keep iff (1-s_keep)/(1-b) >= (1-s_div)/(1-b(1-hE)) - lock_cost.  Returns minimum E (nan if >1)."""
    keep = (1 - s_keep) / (1 - beta_hat)
    f = lambda E: keep - ((1 - s_div) / (1 - beta_hat * (1 - h * E)) - lock_cost)
    if f(0) >= 0: return 0.0
    if f(1) < 0: return float("nan")
    return brentq(f, 0, 1)


# ----------------------------------------------------------------------------
# Deal survival, from the authors' deal-decline supplement (READ): per-year hazard of decline
# 11.6% in deal years 0-2, 6.9% in years 2-5, 4.0% in years 5-10, split evenly between
# dissolution and impairment; the decomposition table dates the deal from 2029.
# ----------------------------------------------------------------------------
def deal_survival(start=2029, end=2040, dissolution_only=False):
    out = {}; surv = 1.0
    for y in range(start, end + 1):
        out[y] = surv
        k = y - start
        h = 0.116 if k < 2 else (0.069 if k < 5 else 0.040)
        if dissolution_only: h = {0.116: 0.06, 0.069: 0.035, 0.040: 0.02}[h]
        surv *= (1 - h)
    return out
