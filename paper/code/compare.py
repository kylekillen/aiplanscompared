# Comparative arm (added 2026-12-01; exec'd by run_part2.py after referee_checks.py).
# Adds RES["comparison"] and figures fig6..fig9.  Changes nothing above it.
# Same growth block (M.run_growth, M.paths), permit block (M.permit_block), synthetic population
# (pop, lab_sh, cap_sh) and price index (M.ces_price_index, M.BUDGET) as the rest of the paper.
# Every constant below is tagged READ (primary text saved under ../sources/rivals/), DERIVED or ASSUMED.
from scipy.optimize import brentq as _bq

CP = dict(
    G_UNCAPPED=8.0,     # ASSUMED machine growth x/yr at pace=1 with no cap (referee sweep used 6..64)
    EPS=0.5,            # ASSUMED elasticity of saving / uncapped machine build to (1 - tax rate on the return)
    KEEP=1.0 / 3.0,     # ASSUMED share of an appropriated cash programme that survives "decay" (paper: 25/75)
    DECAY_YEAR=2036,    # ASSUMED (authors: ~40% chance the deal has declined by 2035, READ deal-decline supplement)
    VEST_HOLDS=True,    # ASSUMED individually vested shares are not cut in the decay worlds (nobody has shown this)
    AVOID=0.0,          # ASSUMED avoidance of every compulsory instrument, permits included (paper central leak = 0)
    cK=0.5, cZ=0.4,     # ASSUMED share of ordinary-capital / fixed-factor income earned through corporate equity
    LAM_AI=0.8,         # ASSUMED share of machine income earned by the firms S.4825 covers (data centres, compute, AI services, robotics: READ bill sec. 5000E(c)(2))
    LAM_LABS=0.35,      # ASSUMED share of machine income earned by today's named model developers
    TERMINAL_PE=15.0,   # ASSUMED price/earnings multiple applied at the 2040 horizon
    ERP=0.04,           # ASSUMED equity risk premium over the model's rate of return
    TAU_LAB=0.25, TAU_CAP=0.10,   # ASSUMED effective federal tax rates on wages and on capital income (Anthropic, READ: labour rates "substantially exceed" capital)
    SPEND_G=0.02,       # ASSUMED real growth of non-plan federal spending
    EXIST_UI=0.10, EXIST_UI_CAP=6000.0, EXIST_FLOOR=8000.0,  # ASSUMED current law: ~40% x 26 weeks spread over two years; SNAP + Medicaid value
    UI_RHO=0.45, UI_CAP=30000.0, RELIEF=12000.0, FLOOR3=16000.0, TIER3_STAKE=0.10,   # ASSUMED renderings (UI_CAP is the largest annual benefit): neither Anthropic nor DeepMind states a level
    Z_MEASURED_BASE=False,  # sensitivity: in the Cowen and middle worlds, levies reach only the measured 12.5% fixed-factor share, not the calibrated one
    BOTTLENECK_K=False, # sensitivity: in the measured-elasticity world, 85% of fixed-factor income is instead ordinary (corporate, mobile, untaxed-by-land-levy) capital
    AI_VALUE_2026=14.0, # DERIVED from READ: Sanders values 50% of covered AI firms at $7T "at current valuations"
    BRIDGE_RHO=0.75,    # READ: 75% replacement of the lost wage, the rate in two 2026 Senate bills (Kelly, S. 5518; Wyden); see site/sources_read/kelly_ui_replacement and wyden_ui_replacement
)
# Referee switches (added by the comparative referee pass; every default reproduces the pre-referee numbers).
RP = dict(
    PERMIT_LAG=0.5,     # years between paying for a permit and the unit earning (0.5 = section 8 central; 1.0 = the only feasible timing found in section 12)
    AVOID_PERMIT=None,  # avoidance of permits alone (None = CP["AVOID"])
    AVOID_LEVY=None,    # avoidance of levies and share levies alone (None = CP["AVOID"])
    NET_K=1.0, NET_M=1.0,   # share of gross ordinary-capital / machine income that an income levy or an equity stake can reach (1 = gross, as in the first comparison)
    PRE2032=False,      # True: a standing levy slows the uncapped machine build from 2029, not only from 2032
    LAND_AV=None,       # this change (GitHub issue 7): share of Altman's land charge collected (None = the same as his share levy, as in sections 13 to 15)
    ALT_LAND_NET=False, # same change: True = the fund's stake earns only what the land charge leaves of company-owned land rent
    DECAY_STOPS_LEVY=False,  # True: in decay worlds an accruing share levy (Altman) stops accruing in DECAY_YEAR
)
ADULTS_C = 299.0        # READ (paper section 8 uses 299 million adults)
YRS_C = np.array(YEARS); TC = len(YEARS)
W_YEARS = [ix(y) for y in range(2028, 2041)]

# ------------------------------------------------------------------ worlds
def _g3237(o): return (o["Y"][ix(2037)] / o["Y"][ix(2032)]) ** 0.2 - 1
# "measured elasticity" pace: Plan A's capability calendar, but output growth 2032-37 held to the 21.5%/yr the
# authors' own explorer gives at a capital-labour elasticity of 0.5 (READ referee_revision).  In this paper's
# growth block that is delivered by a low fixed-factor substitution elasticity, so the bottleneck owner is the
# fixed factor (land, energy, materials, and by extension non-machine property) rather than ordinary capital.
SZ_MEAS = _bq(lambda sz: _g3237(M.run_growth(*M.paths(1.0), {"sigma_Z": sz})) - 0.215, 0.05, 0.9)
PACE_C = {"cowen": dict(pace=p_cowen, p={}), "middle": dict(pace=p_mid, p={}),
          "measured": dict(pace=1.0, p={"sigma_Z": SZ_MEAS}), "planA": dict(pace=1.0, p={})}
PACE_LABEL = {"cowen": "Cowen (+0.5pt)", "middle": "middle (~10%/yr)", "measured": "measured elasticity (~20%/yr)", "planA": "authors (~90%/yr)"}

# displacement calendar: share of the 2025 workforce displaced = kd * (automatable share L years earlier - today's)
_bA = M.paths(1.0)[0]; _dA = displaced_A / LF[0]
def displaced_share(beta):
    """DERIVED: the authors' own pairing of automatable share and displaced share of the 2025 workforce (explorer labour
    force, READ), interpolated.  Exact on Plan A's calendar; ASSUMED to carry over to slower paces."""
    return np.interp(beta, _bA, _dA)
NOBOOM_COHERENT = os.environ.get("PLANS_NOBOOM_COHERENT", "1") == "1"   # (11 Dec 2026): in the jobs-go-no-boom world the displaced take their wages with them; =0 restores the old world
NOBOOM_TO = os.environ.get("PLANS_NOBOOM_TO", "split")                 # where the lost wages go: "split" (machine and ordinary capital income in their existing shares) or "machine"
# 11 Dec 2026: running the machines costs money.  In the jobs-go-no-boom world a share AUTO_COST of the wages
# saved by automating is spent on running the machines that do the work (compute, energy, upkeep); only the rest is the
# automating firms' profit.  Low 0.05: the Plan A authors call the cost of producing the AI and robots "comparatively negligible"
# (READ economics-of-plan-a; 0.05 is the build-cost share their permit block already uses, ASSUMED there).  High 0.70:
# "expert reports put cost savings at about 30% of labour costs" for robots (READ Acemoglu 2024, The Simple Macroeconomics of
# AI), so running the machine costs about 70% of the wage it replaces (his AI figure, 27%, measures workers helped by AI, not a
# running cost).  Central 0.35: ASSUMED, half of the high end: for software the machine's own cost is tiny (GDPval's naive
# ratio, READ gdpval_naive_cost_ratio_gpt5), robots cost most of the wage, and nothing measures the mix of jobs lost early.  AUTO_COST=0 restores the release
# before this card exactly.  Where the spending goes (ASSUMED, the model's own factor structure): AUTO_COST_ENERGY of it to
# the owners of energy and land (fixed-factor income), the rest to the owners of the machines (machine income: AI firms, chip
# and robot makers).  Supplier sectors hire nobody new here (ASSUMED: they are capital-intensive; any jobs they made would be a
# partial re-absorption, which this case rules out); this understates wages a little.
AUTO_COST = [float(os.environ.get("PLANS_AUTO_COST", "0.35"))]
AUTO_COST_RANGE = dict(low=0.05, central=0.35, high=0.70)
AUTO_COST_ENERGY = float(os.environ.get("PLANS_AUTO_COST_ENERGY", "0.2"))   # ASSUMED: power and sites are about a fifth of running costs
AUTO_SINK = [os.environ.get("PLANS_AUTO_SINK", "suppliers")]   # "suppliers" (central: the spending is the suppliers' income) or "lost" (sensitivity: it is used up, and national income is that much lower)
D_EARLY = displaced_E / LF[0]                                                     # paper's "jobs go 2028-30" calendar (ASSUMED there)

# Free entry into the work that remains.  The growth step counts every worker as available for the human tasks (H = 1,
# planA.run_growth), so its wage bill W is what all the work people still do earns when everyone who wants work competes for it
# (the task model with one wage and mobile labour: Acemoglu and Restrepo 2019, "Automation and New Tasks", JEP 33(2); Korinek and
# Suh 2024).  Before this card the household step paid W only to the 1 - d still in their old jobs, so pay per remaining worker
# rose about five times in the fastest worlds, as if nobody displaced could move into the work that is left.  Now (FREE_ENTRY):
#   - a worker displaced in the last two years is between jobs (the same two-year window as unemployment insurance below) and
#     lives on what the plan and today's safety net pay the displaced;
#   - after that the displaced move into the remaining work at the common pay, less REENTRY_LOSS: READ Jacobson, LaLonde and
#     Sullivan 1993 (sources/freeentry/jls1993-upjohn.txt), high-tenure displaced workers' "long-term losses average 25 percent
#     per year", ASSUMED to carry over to work left by machines; or they stay on the displaced payments if those pay more;
#   - the wage bill is shared over everyone working, counted in units of 2025 pay: (1 - g)(1 - d) still in their old jobs plus
#     (d - searching)(1 - REENTRY_LOSS) who moved in.  ASSUMED: everyone not searching is counted as wanting work, even where
#     a plan pays the displaced more than the work does (in the very fast world, where work pays almost nothing; the bill is
#     then shared over more people than take it, which understates pay per worker there; the stored share who prefer the
#     payments measures it);
#   - GATED (the owner's exception, a sensitivity; 0 in every published run): a share g of the remaining work is closed to newcomers
#     (licences, long training, rare skill; Autor 2024, "expertise commands a market premium if it is both necessary ... and
#     relatively scarce", sources/freeentry/autor-2024-noema.txt).  Its holders are the share g of those still in their old
#     jobs and they keep the share g of the wage bill, so they earn W / (1 - d), the pay before this card.
# Nobody is counted as jobless after the search, so the model's "displaced" are underemployed: in work, at thinner pay than
# their old job's.  The unemployment rate a plan's trigger reads (wd["u"]) counts only the people
# still looking (searching_share), not every job lost to machines.  In the round-2 hiring-freeze world (RP NO_HISTORY) firms hire nobody, so entry is closed by
# construction and the old split holds.  Env PLANS_FREE_ENTRY=0 restores site 1.13.
FREE_ENTRY = os.environ.get("PLANS_FREE_ENTRY", "1") == "1"
REENTRY_LOSS = 0.25                                       # READ Jacobson, LaLonde and Sullivan 1993 (site/sources_read/jls_displaced_long_term_loss)
GATED = [float(os.environ.get("PLANS_GATED", "0"))]       # ASSUMED 0; swept 0 to 20 percent in site/free_entry
FE_STATS = {}                                             # filled by cmp_household: share of the displaced past the search who take the work
def searching_share(wd, t):
    d = wd["d"]; return min(float(d[t]), max(float(d[t]) - float(d[max(t - 2, 0)]), 0.0))
def work_pay(wd, t):
    """Multiples of 2025 pay in year t: open (a job anyone can move into), re (someone who moved in after losing a job: open
    less REENTRY_LOSS; 0 where nobody can move in), gated (a job closed to newcomers, W / (1 - d) / W in 2025), searching share."""
    d = float(wd["d"][t]); wb = float(wd["W"][t] / wd["W"][0]); gated = wb / max(1.0 - d, 1e-9)
    if not FREE_ENTRY or RP.get("NO_HISTORY") or wd.get("no_entry"): return dict(open=gated, re=0.0, gated=gated, searching=d)
    g = GATED[0]; s = searching_share(wd, t)
    units = (1.0 - g) * (1.0 - d) + (d - s) * (1.0 - REENTRY_LOSS)
    op = wb * (1.0 - g) / max(units, 1e-9)
    return dict(open=op, re=op * (1.0 - REENTRY_LOSS), gated=gated, searching=s)

# Spending of the rich buys human services (a named variant, OFF in every published run: SVC[0] = 0).
# Lichtinger, Hosseini, Imas and Moll (2026, "AI and the Distribution of Prosperity", section 3.3) argue that what the winners
# spend on decides whether new demand reaches workers.  Hubmer (2023, Econometrica 91(1)) finds that richer households spend more
# of their budgets on labor-intensive goods and services: READ "the gap between the 90th and 10th percentile amounts to 6–8
# percentage points" of the labor share of the consumption basket (sources/hubmer-2023/Hubmer_RPT.txt), close to log-linear
# "except for the top percentiles", where it flattens; he treats linear readings as upper bounds for that reason.  Slopes read
# off the fitted lines of his Figure 21 (ASSUMED readings of a chart): about 0.033 per log point of after-tax INCOME (panel a,
# SVC_SLOPE_INCOME, the central setting, since the model moves each group's income) and about 0.05 per log point of SPENDING
# (panel b, SVC_SLOPE_SPENDING, the high setting).  In the published model the top groups' rising spending buys output made with
# the economy's own mix of machines, capital, fixed factors and work (and ranked goods, which only re-price).  With SVC[0] > 0:
#   - each top group (next 9, top 1 less the top 0.1, top 0.1 percent; SVC_GROUPS) spends (1 - saving rate) of its pre-plan
#     income (today's owners keep their share; a plan that taxes them is not netted out, which overstates their spending under
#     such plans), and the labor share of what it buys rises by SVC[0] per log point its income has grown since 2025, at most
#     SVC_CAP[0] log points either way (ASSUMED: at the central slope about the gap Hubmer finds between the 90th and 10th
#     percentiles; it already takes the richest households past the range he observed; None = no cap);
#   - that extra labor content is paid as wages for human services (ASSUMED: this increment stays human, because buyers want a
#     person, although the published worlds automate today's services like everything else), added to the wage bill W, and taken
#     from machine, capital and fixed-factor income (and a cap's permit revenue, which is part of machine income) in their shares
#     that year.  ASSUMED: output and the work people do are unchanged, so the rich bid up the price of people's time rather than
#     pulling them from other tasks (where those tasks hold growth back, as in the explosive world, output would be lower), and the
#     labor share of their spending is fixed however dear that time becomes;
#   - under free entry the added wage bill is shared over everyone in open work, the displaced included, so it raises the pay of
#     open work rather than creating jobs at old pay (the owner's ruling on free entry).
# Saving rates READ Dynan, Skinner and Zeldes (2004, JPE 112(2)): "37 percent for those in the top 5 percent of the income
# distribution and 51 percent for those in the top 1 percent" (sources/hubmer-2023/dynan-skinner-zeldes-2004.txt); the next 9
# percent are given the top-5-percent rate (overstates their saving, understates their spending).  Applying the rates to all
# model income, including company earnings never paid out, overstates spending.  Not modeled: the feedback of the shift on the
# top's own income (which it lowers), and the same income effect for the bottom 90 percent (larger where their income grows,
# smaller where it falls).
SVC = [float(os.environ.get("PLANS_SVC_SLOPE", "0"))]
SVC_SLOPE_INCOME = 0.033
SVC_SLOPE_SPENDING = 0.05
SVC_CAP = [2.0]
SVC_GROUPS = (2, 3, 4)
SVC_SAVE = (0.0, 0.0, 0.37, 0.51, 0.51)
def svc_shift(wd):
    """Move the added labor content of the top groups' spending into the wage bill (SVC, above).  Returns the added wages, $T."""
    W, Yw = wd["W"], wd["Yw"]; T = len(Yw); lab = lab_sh / lab_sh.sum(); cs = cap_sh / cap_sh.sum()
    if ASSET_MIX:
        hs = cs * H_SH / np.sum(cs * H_SH); es = cs * (1 - H_SH) / np.sum(cs * (1 - H_SH))
        kc = np.array([class_income(wd, t, 0.0, 0.0) for t in range(T)])
        capk = lambda k: hs[k] * kc[:, 0] + es[k] * kc[:, 1]
    else:
        capk = lambda k: cs[k] * np.maximum(Yw - W, 0.0)
    add = np.zeros(T)
    for k in SVC_GROUPS:
        inc = lab[k] * W + capk(k); lg = np.log(np.maximum(inc, 1e-12) / inc[0])
        if SVC_CAP[0] is not None: lg = np.clip(lg, -SVC_CAP[0], SVC_CAP[0])
        add = add + SVC[0] * lg * (1.0 - SVC_SAVE[k]) * inc
    nonw = wd["Mi"] + wd["Ki"] + wd["Zi"]
    assert np.all(add < nonw), "svc: added wages exceed non-wage income"
    f = 1.0 - add / nonw
    wd["W"] = W + add
    for k_ in ("Mi", "Ki", "Zi", "Zt", "R"): wd[k_] = wd[k_] * f
    wd["svc_add"] = add
    return add

# Binding-cap permit rule (standard, env PLANS_PERMIT_BIND=0 prices a permit whether or not the cap binds):
# a permit sells for something only in a year the cap holds machine growth below what would be built under the plan anyway.
# It changes no published figure (the cap binds from 2032 in every published world); it matters where fabs and power, not
# the cap, set the pace.
PERMIT_BIND = [os.environ.get("PLANS_PERMIT_BIND", "1") == "1"]
# What a plan's borrowing costs (this change, GitHub issue 8; a named sensitivity, OFF in every published run: CROWD, MSLOW and
# FUND_SPREAD are None).  In the published runs whatever a plan pays out beyond what it collects is borrowed, and the borrowing slows
# nothing.  Here the plan's EXTRA debt (its debt less the debt of the same world with no plan) has two costs:
#   - each dollar of extra deficit, interest included, takes BORROW kappa dollars out of investment in ordinary capital that year.  READ
#     Huntley (2014, CBO Working Paper 2014-02): "for each dollar's increase in the federal deficit, the effect on investment ranges
#     from a decrease of 15 cents to a decrease of 50 cents, with a central estimate of a decrease of 33 cents", and a lower deficit
#     has about the opposite effect ("approximately symmetric"), so a plan that borrows less than no plan gains a little capital;
#   - each percentage point of extra debt over income raises the interest rate on the debt by BORROW slope.  READ Neveu and Schafer
#     (2024, CBO Working Paper 2024-05): 2 basis points; READ Laubach (2009): 3 to 4; READ Engen and Hubbard (2004): about three.
# ASSUMED: rules measured on small changes in debt hold for very large ones; no default, no tax rise and no spending cut follows;
# the lenders' interest income is not counted for any household.  The path is found by iteration in borrow_arm.py.
CROWD = [None]            # share of output taken out of ordinary investment, by year (a tuple)
MSLOW = [None]            # the high setting: machine building (growth of the fleet, uncapped path) scaled by year (a tuple)
FUND_SPREAD = [None]      # a bought fund: what its own purchase adds to the Treasury's rate, by year (an array)
# Hidden machines under a cap (same change, GitHub issue 9; a named variant, OFF in every published run: HIDDEN and HIDDEN_MODE are
# None).  The published household runs take a flat share off permit revenue, worked out in the explosive world, and leave output as if
# every machine obeyed the cap.  Here the hidden fleet is followed year by year with the collectability arm's own model
# (collect.illicit_path: a share of new machines is built off the books, some are found and seized, the rest multiply), and its output
# counts.  Modes: "same" = the same first-year evasion in every world; "binds" = that evasion scaled by how much machine growth the cap
# removes, against the authors' pace (ASSUMED, linear: zero where the cap removes nothing, one where it holds 8 times a year to 4);
# "fixed" = as "binds", with the cap at Plan A's literal four times a year in every world instead of scaled down with the pace.
HIDDEN = [None]           # (leakage case, mode) of the run in progress; set and cleared by site_arm._site_run
HIDDEN_MODE = [None]
def hidden_growth(spec, g_cap, decay):
    """(growth of the whole fleet, hidden ones included; the hidden fleet's record).  Hidden machines grow toward the untaxed, uncapped path."""
    case, mode = HIDDEN[0]
    _, g_free = M.paths(spec["pace"], cap=CP["G_UNCAPPED"]); i = ix(2032)
    w = 1.0 if mode == "same" else float(np.clip((g_free[i] - g_cap[i]) / (CP["G_UNCAPPED"] - 4.0), 0.0, 1.0))
    if w <= 0.0: return g_cap, dict(legal=np.ones(TC), xs=np.zeros(TC), seed=0.0)
    rho = PM["RHO"] * w ** (1.0 / PM["RHO_EXP"])          # the first-year share is proportional to rho ** RHO_EXP, so this scales it by w
    gt, legal, xs = illicit_path(g_cap, g_free, case, "near-global", rho, 2032, CP["DECAY_YEAR"] if decay else None)
    return gt, dict(legal=legal, xs=xs, seed=permit_seed(rho, case))
# What building and running the machines costs in the main worlds (a named sensitivity, OFF in every published run:
# MCOST[0] = None).  In the published main worlds the machine stock grows on its set path at no cost, so machine income is gross.  Here a
# share of it is spent on building, training, replacing and keeping up the machines.
#   - The share uses the round numbers of AUTO_COST_RANGE (5, 35 and 70 percent, ASSUMED) to span a range.  They are borrowed, not measured:
#     in the jobs-go-no-boom case they are what a firm pays for a machine against the wage it replaces, which is not an owner's cost
#     against what the machine earns, and nothing found measures the second for a whole economy.  Less the fifth
#     of it that is power and sites (AUTO_COST_ENERGY): in the main worlds the owners of energy, land and materials already earn their
#     own share of income (Zi), so charging power again would count it twice.
#   - Base: machine income (Mi), as in the georgist arm (GEO["MACHINE_COST_SHARE"], which takes nothing off for power).
#   - Only costs above their 2025 amount are charged: the 2025 fleet's costs are already inside the 2025 accounts every household starts
#     from, so 2025 is unchanged for everyone.
#   - sink "used_up": the spending takes output that nobody then earns as income.  National income falls by it, investment in ordinary
#     capital falls with it (same saving rate, planA.run_growth), and the debt's interest rate follows the lower growth.  Overstates the
#     loss where the fleet is growing, since building an extra machine leaves its owner with a machine.
#   - sink "suppliers": the same amount goes from the owners of machines to ordinary companies (Ki); national income is unchanged.
#   - kind "ordinary_return": instead of a fixed share, machines earn their owners only the return ordinary capital earns that year, r, on
#     their price: the cost share is dn / (r + dn), with dn = a machine's yearly loss of value, 1 - (1 - wear)(1 - price fall): wear 0.25
#     (ASSUMED, the permit block's) and the fall in the price of computing, 0.264 (READ Lashkari, Li, Qiu and Thompson 2026, after Del Sozzo
#     and others 2025) or 0.74 with better algorithms (READ, the same paper's alternative).  No energy adjustment: dn holds no power.
#   - kind "per_new_machine": the bill follows the machines built, not what the fleet earns: each new machine costs MCOST value times what
#     a machine earns in a year (0.05, the permit block's own build cost, after the Plan A authors' "comparatively negligible"), and new
#     machines are growth plus replacement of the quarter that wears out.  Building only: no training, upkeep or power.
#   - kind "model_return": as ordinary_return, but a machine's price falls as fast as what a machine earns falls in this very run (its
#     rental sN Y / N), instead of at today's pace.  Solved by repetition, because the charge moves the path a little.
#   - A plan's tax or stake reaches machine income after these costs (a business deducts them), and a permit is worth what a machine earns
#     after them (its published build cost, 5 percent of a year's rental, is then dropped so it is not charged twice; under
#     per_new_machine the permit takes off the same bill that income is charged, a share of the build year's rental).  A permit covers one machine
#     over its life; the machine that replaces it needs, and pays for, its own.
# ASSUMED: the share is the same in every year; the pace of machine building and job losses is each world's premise and does not slow.
MCOST = [None]            # (kind, value, sink): ("share", 0.28, "used_up"), ("share", 0.28, "suppliers"), ("ordinary_return", dn, "used_up"), ("per_new_machine", 0.05, "used_up")
MCOST_DECAY, MCOST_PRICE_FALL, MCOST_PRICE_FALL_FAST = 0.25, 0.264, 0.74
def mcost_share(mc, r, gn):
    """Cost as a share of machine income.  r: the return on ordinary capital; gn: next year's machines over this year's."""
    if mc[0] == "share": return mc[1] * np.ones_like(r)
    if mc[0] == "per_new_machine": return mc[1] * np.maximum(gn - (1.0 - MCOST_DECAY), 0.0)
    return mc[1] / (np.maximum(r, 0.0) + mc[1])
def mcost_path(mc, o):
    if mc[0] == "model_return":
        q_ = o["sN"] * o["Y"] / o["N"]; f_ = q_[1:] / q_[:-1]; dn = np.maximum(1.0 - (1.0 - MCOST_DECAY) * np.append(f_, f_[-1]), 0.0)
        return dn / np.maximum(np.maximum(o["r"], 0.0) + dn, 1e-12)
    gn = o["N"][1:] / o["N"][:-1]; return mcost_share(mc, o["r"], np.append(gn, gn[-1]))
def mcost_grow(b, g, p, mc):
    """run_growth with the charge taken out of what is left to save (mc None or paid to suppliers: the published run)."""
    if mc is None or mc[2] != "used_up": return M.run_growth(b, g, p)
    p = dict(p, mcost_alpha=ALPHA_CAP)
    if mc[0] != "model_return": return M.run_growth(b, g, dict(p, mcost=lambda r_, gn_, t_: mcost_share(mc, r_, gn_)))
    o = M.run_growth(b, g, p)
    for _ in range(60):
        c_ = mcost_path(mc, o); o = M.run_growth(b, g, dict(p, mcost=lambda r_, gn_, t_: c_[t_]))
        if np.max(np.abs(mcost_path(mc, o) - c_)) < 1e-9: return o
    raise AssertionError("machine costs: the model's own price fall did not settle")
def mcost_rate(mc, o):
    """Cost charged as a share of machine income, by year, from a growth run."""
    wsh = (1 - ALPHA_CAP) * o["sH"] / o["sH"][0]; Mi = (1 - wsh) * o["sN"] / (o["sN"] + o["sK"] + o["sZ"]) * o["Y"]; c = mcost_path(mc, o) * Mi
    return np.maximum(c - c[0], 0.0) / Mi
def mcost_charge(wd, mc, o):
    c = mcost_path(mc, o) * wd["Mi"]; cost = np.maximum(c - c[0], 0.0); wd["mcost"] = cost; wd["Mi_gross"] = wd["Mi"]; wd["Yw_gross"] = wd["Yw"]
    wd["Mi"] = wd["Mi"] - cost
    if mc[2] == "suppliers": wd["Ki"] = wd["Ki"] + cost; return
    wd["Y"] = wd["Y"] * (1.0 - cost / wd["Yw"]); wd["Yw"] = wd["Yw"] - cost
    Y_ = wd["Y"]; wd["g"] = np.append(Y_[1:], Y_[-1] * Y_[-1] / Y_[-2]) / Y_ - 1      # growth, and so the debt's interest rate, follows the lower income
_WCACHE = {}
STAKE_PATH = [None]  # this change (GitHub issue 7): the stake a growing share levy (Altman) holds in each year.  When set, its drag on machine building and saving follows that year's stake; None = one average rate for every year, as in sections 13 to 15
def altman_stake(sp, stops=False):
    """Share of company equity Altman's fund holds in each year (READ: 2.5% of market value a year, paid in shares)."""
    rt = sp.get("rate", 0.025); a0 = sp.get("t0", 2028)
    return np.array([1 - (1 - rt) ** ((min(y, CP["DECAY_YEAR"]) if stops else y) - (a0 - 1)) if y >= a0 else 0.0 for y in YEARS])
TM_FROM = [None]     # this change: the first year a plan's tax on machines applies, where that is later than 2032 (the tiers' stake starts only when unemployment triggers it); None = as before
def cmp_world(pname, cap, decay, tauK=0.0, tauM=0.0, stress=False):
    key = (pname, cap, decay, round(tauK, 4), round(tauM, 4), stress, None if STAKE_PATH[0] is None else tuple(np.round(STAKE_PATH[0], 6)), TM_FROM[0], PERMIT_BIND[0], SVC[0], SVC_CAP[0], CP["G_UNCAPPED"], CP["EPS"], tuple(sorted(RP.items(), key=lambda kv: kv[0])), CP["Z_MEASURED_BASE"], GS_DEFL[0], EDU_POS[0], (AUTO_COST[0] if stress else 0.0), (AUTO_SINK[0] if stress else ""), CROWD[0], MSLOW[0], HIDDEN[0], None if stress else MCOST[0])
    if key in _WCACHE: return _WCACHE[key]
    spec = PACE_C[pname]; p = dict(spec["p"])
    if tauK > 0: p["s0"] = M.DEF["s0"] * (1 - tauK) ** CP["EPS"]
    if spec.get("paths") is not None: b, g_u, g_c = spec["paths"]()      # round 2 (2026-12-07): a world that states its own adoption and machine paths; default None changes nothing
    else: b, g_c = M.paths(spec["pace"], cap=4.0); _, g_u = M.paths(spec["pace"], cap=CP["G_UNCAPPED"])
    g_u = np.where(YRS_C < max(2029 if RP["PRE2032"] else 2032, TM_FROM[0] or 0), g_u, 1 + (g_u - 1) * (1 - tauM) ** CP["EPS"])      # taxed machines are built more slowly when nothing caps them
    if spec.get("fab_bound") is not None: g_u = np.where(spec["fab_bound"], spec["paths"]()[1], g_u)     # Aschenbrenner's arc: in years fabs and power set the pace, a tax falls on the rent, not on how many get built
    if STAKE_PATH[0] is not None:     # the same two rules, year by year
        th_ = STAKE_PATH[0]; p["s0_path"] = M.DEF["s0"] * (1 - th_ * CP["cK"]) ** CP["EPS"]
        g0_ = spec["paths"]()[1] if spec.get("paths") is not None else M.paths(spec["pace"], cap=CP["G_UNCAPPED"])[1]
        gt_ = np.where(YRS_C < (2029 if RP["PRE2032"] else 2032), g0_, 1 + (g0_ - 1) * (1 - th_) ** CP["EPS"])
        g_u = gt_ if spec.get("fab_bound") is None else np.where(spec["fab_bound"], g0_, gt_)
    if CROWD[0] is not None: p["crowd_path"] = CROWD[0]                                  # this change: what the plan's extra borrowing takes out of investment
    if MSLOW[0] is not None: g_u = 1 + (g_u - 1) * np.array(MSLOW[0])                   # same change, high setting only: machine building slows with it
    if cap and HIDDEN[0] is not None and HIDDEN[0][1] == "fixed": g_c = np.where(YRS_C < 2032, g_c, 4.0)     # same change: the cap as Plan A states it, four times a year in every world
    g_cap = np.minimum(g_c, g_u); hid = None
    if cap and HIDDEN[0] is not None: g_cap0 = g_cap; g_cap, hid = hidden_growth(spec, g_cap, decay)
    if cap and not decay: g = g_cap
    elif cap and decay: g = np.where(YRS_C < CP["DECAY_YEAR"], g_cap, g_u)
    else: g = g_u
    mc = None if stress else MCOST[0]                                                    # building and running costs; None in every published run
    o = mcost_grow(b, g, p, mc)
    Y = o["Y"]; Yn = np.append(Y[1:], Y[-1] * Y[-1] / Y[-2]); Yw = (Yn - Y) / np.log(Yn / Y)
    wsh = (1 - ALPHA_CAP) * o["sH"] / o["sH"][0]; nonw = o["sN"] + o["sK"] + o["sZ"]
    W = wsh * Yw
    wd = dict(Y=Y, Yw=Yw, W=W, r=o["r"], g=Yn / Y - 1, beta=b,
              Mi=(1 - wsh) * o["sN"] / nonw * Yw, Ki=(1 - wsh) * o["sK"] / nonw * Yw, Zi=(1 - wsh) * o["sZ"] / nonw * Yw)
    if CP["BOTTLENECK_K"] and pname == "measured":
        wd["Ki"] = wd["Ki"] + 0.85 * wd["Zi"]; wd["Zi"] = 0.15 * wd["Zi"]
    if CP["Z_MEASURED_BASE"] == "all":     # round 8 (2026-12-07): the site's main runs.  In EVERY world a tax reaches only the part of fixed-factor income that published accounts measure: 12.5% of income in 2025 (land 6.8, energy 5.7), growing in step with the model's fixed-factor income (ASSUMED)
        wd["Zt"] = wd["Zi"] * (0.125 / float(wd["Zi"][0] / Yw[0]))
    else:
        wd["Zt"] = wd["Zi"] * ((0.125 / M.DEF["phi"]) if (CP["Z_MEASURED_BASE"] and pname in ("cowen", "middle")) else 1.0)   # fixed-factor income a levy can reach
    R = np.zeros(TC)
    if cap:
        oh = mcost_grow(b, g_cap, p, mc) if decay else o                              # decay is unanticipated: permits priced on the cap-holds path
        bld = mc is not None and mc[0] == "per_new_machine"
        if mc is not None and not bld: oh = dict(oh, sN=oh["sN"] * (1.0 - mcost_rate(mc, oh)))            # same card: a permit is worth what the machine earns after its costs
        R = M.permit_block(oh, eta=M.AUCTION_EFF, lag=RP["PERMIT_LAG"], **({} if mc is None else dict(cost_share=mc[1], cost_now=mc[1]) if bld else dict(cost_share=0.0)), binds=((g_cap if hid is None else g_cap0) < g_u - 1e-6) if PERMIT_BIND[0] else None)["R"].copy() * (1 - (CP["AVOID"] if RP["AVOID_PERMIT"] is None else RP["AVOID_PERMIT"]))
        if decay: R[YRS_C >= CP["DECAY_YEAR"]] = 0.0
        if hid is not None: R = R * hid["legal"] * (1 - LV["capture"][HIDDEN[0][0]]); wd["xs"] = hid["xs"]; wd["hid_seed"] = hid["seed"]     # this change: only machines on the books pay, less the permits given away
    wd["R"] = R; wd["sv"] = o["s"]      # the run's own saving rate, after its taxes
    if mc is not None: mcost_charge(wd, mc, o); Yw = wd["Yw"]
    wd["churn_phase"] = churn_phase(b)
    wd["d"] = D_EARLY.copy() if stress else (spec["d"](b) if spec.get("d") is not None else displaced_share(b))     # round 2: a world may state its own job-loss path
    wd["no_entry"] = bool(spec.get("no_entry")) or bool(stress)      # the jobs-go-no-boom case's premise is that the displaced stay out; free entry: a world whose job-loss path already says who is left without work
    if stress and NOBOOM_COHERENT:
        # "Jobs go, no boom" made coherent (11 Dec 2026; referee ref-1 on the AI's-plan card).  Before this fix the
        # stress world changed only the job-loss calendar: W stayed the little-happens wage bill and cmp_household split it among the
        # 1 - d still working, so each remaining worker's pay rose to absorb the displaced workers' wages and the wage share never fell.
        # Now: the extra jobs lost (beyond those the little-happens world itself displaces, d_base) take their wages with them.  Those
        # still working earn exactly what the little-happens world pays a worker; the lost wages W x (d - d_base)/(1 - d_base) become
        # machine income, because output is that world's output (ASSUMED: the machines that replaced the workers do their work at the
        # same output; the alternative, output falling with the jobs, would make every plan and no plan poorer still).
        # ASSUMED: no re-absorption.  The displaced stay displaced on the early calendar, as before; a partial re-absorption would be a
        # lower d, not a higher wage for those still working.  Off (env PLANS_NOBOOM_COHERENT=0) restores the old world exactly.
        d_base = spec["d"](b) if spec.get("d") is not None else displaced_share(b)
        lost = wd["W"] * np.clip(wd["d"] - d_base, 0.0, 1.0) / np.maximum(1.0 - d_base, 1e-9)
        # Who gets the lost wages (referee ref-1/ref-2, 11 Dec): in a world with no boom the firms that automate are ordinary firms, so
        # the saving is split between machine income and ordinary capital income in the shares the two already have that year
        # (ASSUMED: automating changes nothing about who owns capital).  PLANS_NOBOOM_TO=machine books it all as machine income
        # (the first version of this fix; kept as a sensitivity, it favors plans that own stakes in AI firms).
        if NOBOOM_TO == "machine": sm = np.ones_like(lost)
        else: sm = wd["Mi"] / np.maximum(wd["Mi"] + wd["Ki"], 1e-12)
        # Running costs: AUTO_COST of the lost wages pays for running the machines; it goes to their suppliers
        # (machine income, and energy and land owners as fixed-factor income, of which the levy-reachable part Zt rises in step).
        # Only the rest is the automating firms' saving, split as above.
        spent = lost * AUTO_COST[0]; profit = lost - spent
        zr_ = wd["Zt"] / np.maximum(wd["Zi"], 1e-12)
        wd["W"] = wd["W"] - lost
        if AUTO_SINK[0] == "lost":      # sensitivity: the running cost is used up; nobody earns it and national income falls by it
            wd["Mi"] = wd["Mi"] + profit * sm; wd["Ki"] = wd["Ki"] + profit * (1 - sm)
            wd["Y"] = wd["Y"] - spent * wd["Y"] / wd["Yw"]; wd["Yw"] = wd["Yw"] - spent; Yw = wd["Yw"]
            _Y = wd["Y"]; wd["g"] = np.append(_Y[1:], _Y[-1] * _Y[-1] / _Y[-2]) / _Y - 1     # referee ref-11: growth (and so the debt's interest rate) follows the lower income
        else:
            wd["Mi"] = wd["Mi"] + profit * sm + spent * (1 - AUTO_COST_ENERGY)
            wd["Ki"] = wd["Ki"] + profit * (1 - sm)
            wd["Zi"] = wd["Zi"] + spent * AUTO_COST_ENERGY; wd["Zt"] = wd["Zi"] * zr_
        wd["d_base"] = d_base; wd["auto_cost"] = AUTO_COST[0]
    if SVC[0] != 0.0: svc_shift(wd)                                                 # this change: a named variant; off in every published run
    wd["u"] = 0.043 + wd["d"]                                                       # READ Gizmodo/BLS: unemployment 4.3% at publication; ASSUMED all displaced are counted
    if FREE_ENTRY and not wd["no_entry"] and not RP.get("NO_HISTORY"):     # free entry: only the people still looking are unemployed (a plan's unemployment trigger reads this)
        wd["u"] = 0.043 + np.array([searching_share(wd, t) for t in range(len(wd["d"]))])
    mr = Yw / Yw[0]
    price_block(wd, mr)
    _WCACHE[key] = wd; return wd

def price_block(wd, mr):
    """The consumer price indexes of one run (2026-12-11).  Four shelves: goods, services, ordinary housing,
    ranked (positional) goods.  Goods and services cost 1 in the model's 2025-dollar unit unless the deflation sensitivity is on
    (gs_prices); housing follows housing_price; ranked goods cost what average income is.  pidx: the middle group's basket;
    pidx_b: the bottom half's; pidx_top: the top 1 percent's (used for the top 1 and top 0.1 percent when TOP_BASKET).
    benefit_ix: what Social Security, today's safety net and the plans' fixed-dollar floors are multiplied by: a consumer price
    index over goods, services and housing with the bottom half's weights (ranked goods left out: an official index has no shelf
    priced at average income), never falling (INDEX_BENEFITS; 1.0 in every year when off)."""
    pg, ps = gs_prices(mr); wd["pg"], wd["ps"] = pg, ps
    pv = lambda i, m: np.array([pg[i], ps[i], housing_price(m), max(m, 1e-6)])
    wd["pidx"] = np.array([M.ces_price_index(_budget("mid40"), pv(i, m), 0.5) for i, m in enumerate(mr)])
    wd["pidx_b"] = np.array([M.ces_price_index(_budget("b50"), pv(i, m), 0.5) for i, m in enumerate(mr)])
    wd["pidx_top"] = np.array([M.ces_price_index(_budget("top1"), pv(i, m), 0.5) for i, m in enumerate(mr)])
    b3 = _budget("b50")[:3] / _budget("b50")[:3].sum()
    wd["cpi"] = np.array([M.ces_price_index(b3, pv(i, m)[:3], 0.5) for i, m in enumerate(mr)])
    wd["benefit_ix"] = np.maximum.accumulate(wd["cpi"]) if INDEX_BENEFITS else np.ones(len(mr))
    return wd

# Owner's calls of 11 Dec 2026, ON by default:
# INDEX_BENEFITS: Social Security, today's safety net and every plan's fixed-dollar floor (FLOOR3, RELIEF, the negative income
#   tax's and the job guarantee's fixed versions) keep their buying power: each year they are multiplied by benefit_ix, a consumer
#   price index over goods, services and housing (bottom-half weights), never cut when it falls (READ: Social Security's
#   cost-of-living adjustment follows consumer prices and is never negative; ASSUMED: the same rule for food, health and housing
#   aid and for the plans' floors, and this index as the stand-in for the official one).  Amounts a plan ties to income per adult
#   or to national income are unchanged.  Before: all were held at their 2025 amount in the model's unit.
#   Env PLANS_INDEX_BENEFITS=0 restores the old runs.
# TOP_BASKET: the top 1 and top 0.1 percent are deflated with their own basket (BUDGET["top1"], 40 percent ranked goods), not the
#   middle group's.  Env PLANS_TOP_BASKET=0 restores the old runs.
INDEX_BENEFITS = os.environ.get("PLANS_INDEX_BENEFITS", "1") == "1"
TOP_BASKET = os.environ.get("PLANS_TOP_BASKET", "1") == "1"
# Deflation sensitivity, OFF in every published main run: goods and services also get cheaper against the
# model's unit, along the same shape as the housing path: price = END ** min(1, ln(m) / ln(15.6)), m = average income against
# 2025.  ASSUMED cases, not forecasts: 'moderate' END 0.5, 'large' END 0.1.  Only meaningful as "measured output misses some of
# what machines deliver" (incomes are counted in a goods-and-services unit).  GS_DEFL[0] is read at run time; the arm in
# deflation_arm.py moves it and clears the world caches.  EDU_POS[0]: schooling (READ BLS CE 2023, 2.1 percent of spending)
# moved from the services shelf to the ranked shelf in every basket.
GS_DEFL_END = {"none": 1.0, "moderate": 0.5, "large": 0.1}
GS_DEFL = [os.environ.get("PLANS_GS_DEFL", "none")]
EDU_POS = [False]; EDU_SHARE = 0.021
def gs_prices(mr):
    end = GS_DEFL_END[GS_DEFL[0]]
    if end == 1.0: return np.ones(len(mr)), np.ones(len(mr))
    ph = np.array([min(1.0, max(0.0, math.log(float(m))) / math.log(15.6)) if m > 1.0 else 0.0 for m in mr])     # exactly 1 in 2025
    return end ** ph, end ** ph
def _budget(k):
    s = M.BUDGET[k]
    return s + np.array([0.0, -EDU_SHARE, 0.0, EDU_SHARE]) if EDU_POS[0] else s
def exist_floor(wd, t):
    """Today's safety net in year t, in the model's 2025-dollar unit."""
    return CP["EXIST_FLOOR"] * float(wd["benefit_ix"][t])

def housing_price(mr):
    """Price of ordinary housing relative to 2025 when average income is mr times its 2025 level: rises with average income, to
    at most seven times once income is 15.6 times 2025 (ASSUMED).  One path for the consumer basket AND for a home's rental value
    (owner-occupied housing is priced at what the household would pay to rent it; referee, 8 Dec 2026)."""
    return 7.0 ** min(1.0, math.log(max(mr, 1.0001)) / math.log(15.6))

# ------------------------------------------------------------------ households
def _cells(capture):
    w, x, b = pop; lab = lab_sh / lab_sh.sum()
    cap_ = capture * cap_sh / cap_sh.sum() + (1 - capture) * np.array([0, 0, 0, 0, 1.0])
    lc = np.zeros(len(w)); cc = np.zeros(len(w))
    for k in range(5):
        i = b == k; rel = x[i] / np.sum(w[i] * x[i]); lc[i] = lab[k] * rel; cc[i] = cap_[k] * rel
    return lc, cc
CELLS = {False: _cells(1.0), True: _cells(0.2)}       # churn worlds at full strength: 20% of capital income stays with today's holders (paper variant "legacy_capture_20pct")
CHURN_KEEP_FULL = 0.2                                  # the end-state value, unchanged by the phase-in
# Churn phase-in (owner's fix, 2026-12-08; ON by default since the owner's go the same day):
# ASSUMED: "churn" (new entrants take capital income from today's owners) phases in with the automatable share of work, from zero at
# the 2025 share to its full strength (today's holders keep 20%) once half of tasks can be done by machines, the authors' own milestone
# for the transformation being under way (READ Plan A: 50% automatable in 2032).  Reason: churn is caused by the transformation, so it
# cannot bite before the economy has changed, and 2025 is then 1.0 for every household in every run.  Off: churn is a switch applied in
# full from 2025 (every run before this fix).  Turned on by the environment variable PLANS_CHURN_PHASE_IN=1 or by setting this to True.
CHURN_PHASE_IN = os.environ.get("PLANS_CHURN_PHASE_IN", "1") == "1"     # ON since 2026-12-08 (owner's go); env PLANS_CHURN_PHASE_IN=0 restores the old full-from-2025 churn
CHURN_FULL_BETA = 0.5

def churn_phase(beta):
    """How far churn has gone in each year (0 none, 1 full).  Phase-in on: 0 in 2025 by construction, 1 once half of tasks are
    automatable.  Off: 1 in every year, as before the fix."""
    b = np.asarray(beta, dtype=float)
    if not CHURN_PHASE_IN: return np.ones_like(b)
    return np.clip((b - b[0]) / max(CHURN_FULL_BETA - b[0], 1e-9), 0.0, 1.0)

def _phase(wd):
    if "churn_phase" not in wd: wd["churn_phase"] = churn_phase(wd["beta"])     # worlds built outside cmp_world (collect.py) carry beta too
    return wd["churn_phase"]

def churn_keep(wd, t, churn):
    """Share of capital income today's holders keep in year t: 1 without churn; 1 -> 0.2 as churn phases in."""
    if not churn: return 1.0
    ph = float(_phase(wd)[t])
    return CHURN_KEEP_FULL if ph >= 1.0 else 1.0 - (1.0 - CHURN_KEEP_FULL) * ph

def _cells_t(wd, t, churn):
    """Household cells in year t.  _cells is linear in the capture share, so the phased cells are an exact blend."""
    if not churn: return drift_cells(wd, t, CELLS[False])      # this change: unchanged unless the wealth-drift sensitivity is on
    ph = float(_phase(wd)[t]); (lc, c0), (_, c1) = CELLS[False], CELLS[True]
    if ph >= 1.0: return CELLS[True]          # exactly the pre-fix cells at full strength
    return lc, c0 + ph * (c1 - c0)
SCALE_C = 1e12 / (ADULTS_C * 1e6)

# ------------------------------------------------------------------ asset mix (2026-12-08)
# Before this switch every dollar of household wealth earned the same economy-wide capital-income path (Yw - W - take).
# With it, wealth is split into two classes that earn different paths:
#   housing (real estate less home mortgages) earns the housing-price path: its rental value moves with the price of ordinary
#     housing in the consumer basket (housing_price), less the share of land rent a plan's land tax takes (ASSUMED; until the
#     8 Dec review it moved with the model's fixed-factor income, which by 2040 in the very fast world grows four times faster
#     than the housing price the same owner pays, booking the gap as income; churn never moves it, because new firms do not
#     take today's owners' homes);
#   everything else (corporate equities and funds, pensions, unincorporated business, deposits and bonds) earns the rest of
#     capital income, the corporate path, and is the part churn hands to new fortunes.
# Each wealth group's housing share is READ from the Fed's Distributional Financial Accounts (the same file and quarter the
# model's wealth shares come from).  Both classes earn the same yield in 2025 (ASSUMED), so every 2025 number is unchanged.
# On by default since the owner's go (2026-12-08).  Env PLANS_ASSET_MIX=0 turns it off: every number as before the change.
import csv
ASSET_MIX = os.environ.get("PLANS_ASSET_MIX", "1") == "1"     # ON since 2026-12-08 (owner's go); env PLANS_ASSET_MIX=0 restores asset-less examples and one capital-income path
AV_PATH = [None]      # this change: share of a growing share levy collected in each year (site_arm._site_run sets it for Altman's fund); None = one rate for the run
_STAKE_TH = [None]
_ZR_HOOK = [None]     # set by a site hook that taxes land (round 8 land part), read and cleared by run_plan
def _zr_add(a): _ZR_HOOK[0] = np.asarray(a, float) + (0.0 if _ZR_HOOK[0] is None else _ZR_HOOK[0])
def _dfa_housing_share():
    rows = list(csv.DictReader(open(os.path.join(M.DATA, "raw", "dfa-networth-levels.csv"))))
    last = rows[-1]["Date"]; lv = {r["Category"]: r for r in rows if r["Date"] == last}
    return np.array([(float(lv[g]["Real estate"]) - float(lv[g]["Home mortgages"])) / float(lv[g]["Net worth"])
                     for g in ("Bottom50", "Next40", "Next9", "RemainingTop1", "TopPt1")])
H_SH = _dfa_housing_share()                                   # READ DFA 2026:Q2: 0.39, 0.31, 0.17, 0.13, 0.066
H_AGG = float(np.sum(cap_sh / cap_sh.sum() * H_SH))           # DERIVED: housing share of all household net worth (0.19)
def _cells_mix(capture):
    """Cells for the two classes: (labour, housing, corporate).  Churn (capture < 1) moves only the corporate class."""
    w, x, b = pop; lab = lab_sh / lab_sh.sum(); cs = cap_sh / cap_sh.sum()
    hs = cs * H_SH / np.sum(cs * H_SH); es = cs * (1 - H_SH) / np.sum(cs * (1 - H_SH))
    es = capture * es + (1 - capture) * np.array([0, 0, 0, 0, 1.0])
    lc, hc, ec = np.zeros(len(w)), np.zeros(len(w)), np.zeros(len(w))
    for k in range(5):
        i = b == k; rel = x[i] / np.sum(w[i] * x[i]); lc[i] = lab[k] * rel; hc[i] = hs[k] * rel; ec[i] = es[k] * rel
    return lc, hc, ec
CELLS_MIX = {False: _cells_mix(1.0), True: _cells_mix(CHURN_KEEP_FULL)}
def _cells_mix_t(wd, t, churn):
    if not churn: return drift_cells(wd, t, CELLS_MIX[False])      # this change: unchanged unless the wealth-drift sensitivity is on
    ph = float(_phase(wd)[t]); (lc, hc, e0), (_, _, e1) = CELLS_MIX[False], CELLS_MIX[True]
    if ph >= 1.0: return CELLS_MIX[True]
    return lc, hc, e0 + ph * (e1 - e0)
# ------------------------------------------------------------------ wealth drift (a named sensitivity, OFF in every published run)
# Moll, Rachel and Restrepo (2022, Econometrica 90(6), "Uneven Growth"): automation raises the demand for capital and, because the
# supply of capital slopes up, "permanently increases returns to wealth"; households "receive a higher return to their assets and
# grow their fortunes more rapidly" (sources/mrr-2022/UG.txt), so wealth concentrates at the top.  In the published model each
# wealth group's share of company wealth is fixed unless churn moves it, so the "today's owners keep their share" runs have no such
# drift.  With DRIFT[0] > 0, in runs where today's owners keep their share (churn off) ONLY:
#   - the top 1 percent's share of company wealth (the corporate class of the asset mix; all wealth when ASSET_MIX is off) is raised
#     by the ratio the companion tool of Lichtinger, Hosseini, Imas and Moll (2026, ai-distribution.org, built on Moll, Rachel and
#     Restrepo's household and asset-market calibration) gives at the most automation it allows, ownership unchanged: READ top 1
#     percent wealth share 0.269 before, 0.371 after (sources/moll-2026/runs/broad_tier__full_automation__max_the_tool_allows_.json),
#     a ratio of 1.38, raised to the power DRIFT[0] (1 = the tool's figure; 2 = twice its change in logs, ASSUMED as an extrapolation
#     for worlds that automate far more than the tool can, which tops out near 44 percent of tasks done by machines);
#   - ASSUMED: it phases in with churn's own phase (zero in 2025, in full once half of tasks are automatable).  The tool's figure is
#     a comparison of long-run equilibria, and Moll, Rachel and Restrepo say their theory "cannot generate rapid transition dynamics
#     of top income inequality", so reaching it within a few years overstates the drift by 2040 (the direction of the error);
#   - applying the ratio to our higher starting share (0.36 of company wealth from the Fed's Distributional Financial Accounts,
#     against the tool's 0.27) moves more points than the tool's own change (ASSUMED; overstates);
#   - the share gained comes from every group below the top 1 percent in proportion to its holding, and is split within the top 1
#     percent as today (ASSUMED; understates the top 0.1 percent's part, since the tool's Pareto tail also steepens);
#   - the example households (all below the top 1 percent) see their company holdings earn the same fall (asset_paths, site_arm.py).
# Total capital income, output and every plan's take are unchanged: only who among today's owners receives company income moves.
DRIFT = [float(os.environ.get("PLANS_WEALTH_DRIFT", "0"))]
DRIFT_TOP1_BEFORE = 0.269
DRIFT_TOP1_AFTER = 0.371
DRIFT_RATIO = DRIFT_TOP1_AFTER / DRIFT_TOP1_BEFORE
DRIFT_TOOL_CHI = 0.066                     # READ: the share of the calculator's households that can hold company shares (same file)
DRIFT_TOOL_K_BEFORE, DRIFT_TOOL_K_AFTER = 2.97, 5.15   # READ: the calculator's capital before and after (same file); reported, not used
DRIFT_TOP = (3, 4)
def _drift_corp_shares():
    cs = cap_sh / cap_sh.sum()
    return cs * (1 - H_SH) / np.sum(cs * (1 - H_SH)) if ASSET_MIX else cs
DRIFT_S1_0 = float(np.sum(_drift_corp_shares()[list(DRIFT_TOP)]))     # DERIVED: the top 1 percent's share of company wealth in 2025 (0.36)
def drift_top1_share(wd, t):
    """The top 1 percent's share of company wealth in year t of a run where today's owners keep their share."""
    if DRIFT[0] == 0.0: return DRIFT_S1_0
    ph = float(_phase(wd)[t])
    return min(DRIFT_S1_0 * DRIFT_RATIO ** (DRIFT[0] * ph), 0.95)
def drift_factors(wd, t):
    """(below the top 1 percent, the top 1 percent): each group's company income as a multiple of what it is without the drift."""
    s1 = drift_top1_share(wd, t)
    return (1.0 - s1) / (1.0 - DRIFT_S1_0), s1 / DRIFT_S1_0
def drift_cells(wd, t, cells):
    """Household cells with the corporate (last) cell scaled by the drift; the cells are unchanged when DRIFT is off."""
    if DRIFT[0] == 0.0: return cells
    kb, kt = drift_factors(wd, t)
    f = np.where(pop[2] >= DRIFT_TOP[0], kt, kb)
    return tuple(cells[:-1]) + (cells[-1] * f,)
def class_income(wd, t, take, zr):
    """(housing, corporate) capital income in year t, $T.  zr: share of land rent the plan's land taxes take that year."""
    KI = max(wd["Yw"][t] - wd["W"][t] - take, 0.0)
    KH = H_AGG * float(wd["Yw"][0] - wd["W"][0]) * housing_price(float(wd["Yw"][t] / wd["Yw"][0])) * (1.0 - min(max(zr, 0.0), 1.0))
    KH = min(KH, KI)
    return KH, KI - KH

def _nit(x, tg):
    """Astra round (2026-12-06).  Floor for everyone with a withdrawal rate: the payment is floor minus taper times other
    income.  taper = 1 (the default, and every earlier run) is a plain top-up to the floor."""
    tp = tg.get("taper", 1.0)
    return x + np.maximum(tg["floor_all"] - tp * x, 0.0)

def _targeted(prior, base, eq_pa, recent, tg, floor=None):
    """Income of a displaced adult.  prior: 2025 wage; base: capital income + equal payments.  floor: today's safety net that
    year (exist_floor; None = the 2025 amount, as before this change)."""
    floor = CP["EXIST_FLOOR"] if floor is None else floor
    if RP.get("NO_HISTORY"): prior = np.zeros_like(prior)        # round 2: hiring freeze.  The jobless are entrants who were never hired; no prior wage, so no unemployment insurance and no wage bridge
    tr = np.minimum(CP["EXIST_UI"] * prior, CP["EXIST_UI_CAP"]) if recent else np.zeros_like(prior)
    if tg["rho"] > 0 and (recent or not tg["recent_only"]):
        pl = tg["rho"] * np.minimum(prior, tg["cap"])
        if tg["net"]: pl = np.maximum(pl - eq_pa, 0.0)
        tr = np.maximum(tr, pl)
    x = _nit(base + tr, tg)      # Astra round: with no "taper" key this is max(x, floor_all), as before
    return np.maximum(np.maximum(x, tg["floor_disp"]), floor)

def cmp_household(wd, t, eq_pa, take, tg, churn, zr=0.0):
    if FREE_ENTRY and not RP.get("NO_HISTORY") and not wd.get("no_entry"): return _cmp_household_fe(wd, t, eq_pa, take, tg, churn, zr)
    w = pop[0]; d = float(wd["d"][t])
    if ASSET_MIX:
        lc, hc, ec = _cells_mix_t(wd, t, churn); KH, KE = class_income(wd, t, take, zr)
        capinc = (KH * hc + KE * ec) * SCALE_C
    else:
        lc, cc = _cells_t(wd, t, churn)
        KI = max(wd["Yw"][t] - wd["W"][t] - take, 0.0)
        capinc = KI * cc * SCALE_C
    prior = wd["W"][0] * lc * SCALE_C
    _pre = wd["W"][t] * lc * SCALE_C / max(1 - d, 1e-9) * (1 - tg.get("wtax", 0.0)) + capinc + eq_pa     # wtax: a plan's flat charge on wages (National Contributions stand-in); 0 for every other plan
    ws = [w * (1 - d)]; ys = [np.maximum(_nit(_pre, tg), np.where(prior >= tg.get("floor_work_min", 0.0), tg.get("floor_work", 0.0), 0.0))]
    cost = float(np.sum(ws[0] * (ys[0] - _pre))) * ADULTS_C * 1e6 / 1e12
    if d > 0:
        rec = min(1.0, max(d - float(wd["d"][max(t - 2, 0)]), 0.0) / d)
        for frac, recent in ((d * rec, True), (d * (1 - rec), False)):
            if frac <= 1e-12: continue
            base = capinc + eq_pa; y = _targeted(prior, base, eq_pa, recent, tg, exist_floor(wd, t))
            ws.append(w * frac); ys.append(y); cost += float(np.sum(w * frac * (y - base))) * ADULTS_C * 1e6 / 1e12
    return np.concatenate(ws), np.concatenate(ys), cost

def _cmp_household_fe(wd, t, eq_pa, take, tg, churn, zr=0.0):
    """cmp_household with free entry into the remaining work (FREE_ENTRY, above)."""
    w = pop[0]; d = float(wd["d"][t]); wp = work_pay(wd, t)
    if ASSET_MIX:
        lc, hc, ec = _cells_mix_t(wd, t, churn); KH, KE = class_income(wd, t, take, zr)
        capinc = (KH * hc + KE * ec) * SCALE_C
    else:
        lc, cc = _cells_t(wd, t, churn)
        KI = max(wd["Yw"][t] - wd["W"][t] - take, 0.0)
        capinc = KI * cc * SCALE_C
    prior = wd["W"][0] * lc * SCALE_C; wt = 1 - tg.get("wtax", 0.0)
    fw = np.where(prior >= tg.get("floor_work_min", 0.0), tg.get("floor_work", 0.0), 0.0)
    def working(m):
        pre = prior * m * wt + capinc + eq_pa
        return pre, np.maximum(_nit(pre, tg), fw)
    ws, ys, cost = [], [], 0.0; K = ADULTS_C * 1e6 / 1e12
    g = GATED[0]
    for frac, m in (((1 - d) * (1 - g), wp["open"]), ((1 - d) * g, wp["gated"])):
        if frac <= 1e-12: continue
        pre, y = working(m); ws.append(w * frac); ys.append(y); cost += float(np.sum(w * frac * (y - pre))) * K
    FE_STATS["take_work"] = None
    if d > 0:
        rec = min(1.0, max(d - float(wd["d"][max(t - 2, 0)]), 0.0) / d)
        for frac, recent in ((d * rec, True), (d * (1 - rec), False)):
            if frac <= 1e-12: continue
            base = capinc + eq_pa; yb = _targeted(prior, base, eq_pa, recent, tg, exist_floor(wd, t))
            if recent or wp["re"] <= 0:
                ws.append(w * frac); ys.append(yb); cost += float(np.sum(w * frac * (yb - base))) * K; continue
            pre, yw = working(wp["re"]); tw = yw >= yb
            y = np.where(tw, yw, yb); ref = np.where(tw, pre, base)
            ws.append(w * frac); ys.append(y); cost += float(np.sum(w * frac * (y - ref))) * K
            FE_STATS["take_work"] = float(np.sum(w * (yw > yb * (1 + 1e-6))) / np.sum(w))     # strictly better off at work (where both are a floor, the person is counted as not taking it)
    return np.concatenate(ws), np.concatenate(ys), cost

ARCH = {"displaced worker ($60K)": (60e3, True), "displaced professional ($250K)": (250e3, True),     # ASSUMED archetypes (paper section 6.4)
        "employed worker ($60K)": (60e3, False), "adult with no work or assets": (0.0, False)}
def cmp_archetypes(wd, eqs, tgs):
    """Real (consumption-equivalent, bottom-half basket) income in 2025 dollars of four asset-less archetypes."""
    d = wd["d"]; td = next((t for t in range(TC) if d[t] >= 0.02), None)       # displaced the year displacement passes 2% of the workforce (ASSUMED)
    out = {}
    for nm, (wage, disp) in ARCH.items():
        y0 = max(wage, CP["EXIST_FLOOR"]); path = []
        for t in range(TC):
            wp = work_pay(wd, t); widx = wp["open"]      # free entry: the pay of open work (FREE_ENTRY off: (W / (1 - d)) / W in 2025, as before)
            fl = exist_floor(wd, t)
            if wage == 0: y = max(fl + eqs[t], tgs[t]["floor_all"])
            elif disp and td is not None and t >= td:
                y = float(_targeted(np.array([wage]), np.array([eqs[t]]), eqs[t], t - td < 2, tgs[t], fl)[0])
                if t - td >= 2 and wp["re"] > 0: y = max(y, wage * wp["re"] * (1 - tgs[t].get("wtax", 0.0)) + eqs[t], tgs[t]["floor_all"], fl)     # moved into the remaining work
            else: y = max(wage * widx * (1 - tgs[t].get("wtax", 0.0)) + eqs[t], tgs[t]["floor_all"], fl)
            path.append(y / wd["pidx_b"][t])
        out[nm] = np.array(path)
    return out, (YEARS[td] if td is not None else None)

# ------------------------------------------------------------------ plans
def _tg(rho=0.0, cap=1e12, recent_only=False, net=False, floor_disp=0.0, floor_all=0.0):
    return dict(rho=rho, cap=cap, recent_only=recent_only, net=net, floor_disp=floor_disp, floor_all=floor_all)

def _class_income(wd, cls, auction):
    Mn = np.maximum(wd["Mi"] - (wd["R"] if auction else 0.0), 0.0) * RP["NET_M"]
    if cls == "labs": return CP["LAM_LABS"] * Mn
    if cls == "ai": return CP["LAM_AI"] * Mn
    return Mn + CP["cK"] * wd["Ki"] * RP["NET_K"] + CP["cZ"] * wd["Zt"]                       # "index": all corporate equity

def _iota(kind, start, churn):
    """Share of a class's income still earned by the firms the fund holds.  ASSUMED: a standing rule follows
    whoever is big (1.0); a one-time holding keeps everything if old equity keeps its value, and under churn
    falls linearly over eight years to 25% (named firms) or 50% (a listed index, which misses pre-listing gains)."""
    if kind == "standing" or not churn: return np.ones(TC)
    floor = 0.25 if kind == "named" else 0.5
    return np.array([1.0 if y < start else max(floor, 1.0 - (1.0 - floor) * (y - start) / 8.0) for y in YEARS])

def _mv(wd, inc, t0, erp=None):
    """Market value at Jan-1 of YEARS[t0] of an income stream: later years discounted at the model return + ERP, 2040 capitalised at TERMINAL_PE."""
    v = 0.0; disc = 1.0
    for t in range(t0, TC):
        disc *= 1 + max(wd["r"][t], 0.02) + (CP["ERP"] if erp is None else (erp[t] if isinstance(erp, np.ndarray) else erp)); v += inc[t] / disc
    return v + CP["TERMINAL_PE"] * inc[-1] / disc

PLANS = {
    "none":         dict(label="No plan", kind="none"),
    "planA":        dict(label="Plan A: permits + dividend", kind="planA", auction=True),
    "gift5":        dict(label="5% gift of today's labs, 2027 (OpenAI offer)", kind="stake", theta=0.05, start=2027, cls="labs", hold="named", mode="gift", vested=False),
    "buy20early":   dict(label="20% index fund bought 2027 at consensus prices", kind="stake", theta=0.20, start=2027, cls="index", hold="index", mode="buy_early", vested=True),
    "buy20late":    dict(label="20% index fund bought 2033 at then-prices", kind="stake", theta=0.20, start=2033, cls="index", hold="index", mode="buy_late", vested=True),
    "levy50early":  dict(label="50% AI-firm share levy 2027, standing (Sanders)", kind="stake", theta=0.50, start=2027, cls="ai", hold="standing", mode="levy", vested=False),
    "levy50late":   dict(label="50% AI-firm share levy 2033, standing", kind="stake", theta=0.50, start=2033, cls="ai", hold="standing", mode="levy", vested=False),
    "altman":       dict(label="2.5%/yr share levy + land levy (Altman)", kind="altman"),
    "levyubi":      dict(label="25% capital-income levy + UBI", kind="levyubi", tau=0.25),
    "tiers":        dict(label="Triggered tiers (Anthropic/DeepMind)", kind="tiers"),
    "bridge":       dict(label="75% wage-linked bridge", kind="bridge"),
}
def prime_spec(theta, rho, tauZ):
    return dict(label=f"Plan A-prime (stake {int(theta*100)}%, bridge {int(rho*100)}%, bottleneck levy {int(tauZ*100)}%)", kind="prime", theta=theta, rho=rho, tauZ=tauZ, auction=True)

def plan_taxes(sp):
    """(tauK, tauM): effective standing tax on the return to new ordinary capital and to new machines.  One-time
    gifts, purchases, permit fees under a binding cap, and levies on the fixed factor do not distort (ASSUMED)."""
    k = sp["kind"]
    if sp.get("taxes") is not None: return sp["taxes"]      # site arm: a plan defined outside this file states its own rates; default None changes nothing
    if k == "stake" and sp["mode"] == "levy": return (sp["theta"] * CP["cK"], sp["theta"]) if sp["cls"] == "index" else (0.0, sp["theta"] * CP["LAM_AI"])
    if k == "altman":
        th = float(np.mean([(1 - (1 - sp.get("rate", 0.025)) ** (y - (sp.get("t0", 2028) - 1)) if y >= sp.get("t0", 2028) else 0.0) for y in range(2028, 2041)]))   # DERIVED: average stake over 2028-40 (0.12 at 2.5%)
        return (th * CP["cK"], th)
    if k == "levyubi": return (sp["tau"], sp["tau"])
    if k == "tiers" and sp.get("rate_for_leak"): return (0.0, (sp.get("tier1_stake") or CP["TIER3_STAKE"]) * CP["LAM_AI"])     # this change (GitHub issue 6): the tiers' stake is a share levy on AI firms like Sanders'; before site 1.22 it neither leaked nor slowed machine building
    if k == "prime": return (sp["theta"] * CP["cK"], sp["theta"])
    return (0.0, 0.0)

CONSENSUS = None
def run_plan(sp, pname, cap, decay, churn, stress=False):
    global CONSENSUS
    tK, tM = plan_taxes(sp)
    if sp["kind"] == "altman" and RP["ALT_LAND_NET"]: STAKE_PATH[0] = altman_stake(sp, decay and RP["DECAY_STOPS_LEVY"]); tK = tM = 0.0     # site runs: year by year (above)
    if sp["kind"] == "tiers" and tM > 0 and not sp.get("tier1_stake"):     # the stake exists only from the year the top tier switches on
        u_ = cmp_world(pname, cap, decay, 0.0, 0.0, stress)["u"]; t3_ = next((t for t in range(TC) if u_[t] >= 0.15), None)
        if t3_ is None: tM = 0.0
        else: TM_FROM[0] = max(2032, YEARS[t3_])
    try: wd = cmp_world(pname, cap, decay, tK, tM, stress)
    finally: TM_FROM[0] = None; STAKE_PATH[0] = None
    if CONSENSUS is None: CONSENSUS = cmp_world("cowen", False, False)
    k = sp["kind"]; auction = bool(sp.get("auction")) and cap
    z = lambda: np.zeros(TC)
    eq_cash, eq_vest, take, aid, extra = z(), z(), z(), z(), z()
    zr = z()       # asset mix: share of land rent taken by the plan's land and fixed-factor taxes, by year (used only when ASSET_MIX)
    _ZR_HOOK[0] = None
    tgs = [_tg() for _ in range(TC)]; info = {}
    av = 1 - (CP["AVOID"] if RP["AVOID_LEVY"] is None else RP["AVOID_LEVY"])
    if AV_PATH[0] is not None: av = AV_PATH[0]
    if k == "planA" and auction:
        take += wd["R"]; eq_cash += (M.DIV_SHARE if sp.get("div_share") is None else sp["div_share"]) * wd["R"]; aid += M.AID_SHARE * wd["R"]
    elif k == "stake":
        s = ix(sp["start"]); cls = _class_income(wd, sp["cls"], False)
        inc = sp["theta"] * cls * _iota(sp["hold"], sp["start"], churn) * (YRS_C >= sp["start"])
        if sp["mode"] == "levy": inc = inc * av
        if sp["mode"].startswith("buy"):
            ref = CONSENSUS if sp["mode"] == "buy_early" else wd
            P = sp["theta"] * _mv(ref, _class_income(ref, sp["cls"], False), s)
            # The purchase is debt-financed.  The public keeps the share phi of the stake's income that is left after the
            # debt is served, with service spread in proportion to income: phi = 1 - price / (value of the income at the
            # Treasury's rate).  phi < 0 means the fund overpaid and the Treasury covers the difference.
            safe = _mv(wd, inc, s, erp=0.0 if FUND_SPREAD[0] is None else FUND_SPREAD[0]); phi = 1 - P / max(safe, 1e-9); net = phi * inc
            info["price_paid_T"] = P; info["market_value_in_this_world_T"] = _mv(wd, inc, s); info["value_at_treasury_rate_T"] = safe; info["share_of_stake_income_kept"] = phi
            inc = np.maximum(net, 0.0); extra += np.maximum(-net, 0.0)
        take += inc
        pay = inc
        if sp.get("payrule") == "5pct_mv":
            pay = np.minimum(inc, np.array([0.05 * _mv(wd, inc, t) if YEARS[t] >= sp["start"] else 0.0 for t in range(TC)]))
            info["fund_value_T"] = {YEARS[t]: float(_mv(wd, inc, t)) for t in range(TC) if YEARS[t] in (2028, 2030, 2035, 2040)}
        if sp["vested"]: eq_vest += pay
        else: eq_cash += pay
    elif k == "altman":
        rt = sp.get("rate", 0.025)
        a0 = sp.get("t0", 2028)
        th = np.array([1 - (1 - rt) ** (min(y, CP["DECAY_YEAR"]) - (a0 - 1) if (decay and RP["DECAY_STOPS_LEVY"]) else y - (a0 - 1)) if y >= a0 else 0.0 for y in YEARS])           # READ: 2.5% of market value a year, paid in shares
        inc = th * _class_income(wd, "index", False) * av
        land = (0.068 / 0.125) * wd["Zt"] * np.array(   # DERIVED: land is 6.8 of the 12.5 points of fixed-factor income (READ, section 5); Altman taxes land only
[rt / (max(r_, 0.04) + rt) if y >= a0 else 0.0 for y, r_ in zip(YEARS, wd["r"])]) * (av if RP["LAND_AV"] is None else RP["LAND_AV"])   # READ 2.5% of land value; DERIVED share of rent = t/(yield + t); ASSUMED yield = max(r, 4%)
        if sp.get("no_land"): land = land * 0.0                 # round 2: the fund run without its land levy; default changes nothing
        if sp.get("land_scale") is not None: land = land * sp["land_scale"]   # round 2 sensitivity: his land levy on the sourced land base; default None changes nothing
        _STAKE_TH[0] = th * av     # read by a hook that adds a land tax of its own to this fund (round2_arm._mk_land_hook)
        if RP["ALT_LAND_NET"]: inc = inc - th * av * CP["cZ"] * land      # the land charge is paid first and deducted, as a business deducts property tax (the composite's rule, site_arm._mk_land_part); cZ of land rent is earned by companies
        take += inc + land; eq_vest += inc; eq_cash += land                                              # READ: distributed "in dollars and company shares" into citizens' accounts
        zr += land / np.maximum((0.068 / 0.125) * wd["Zt"], 1e-12)
    elif k == "levyubi":
        lv = sp["tau"] * (wd["Mi"] * (1.0 - wd["xs"] if "xs" in wd else 1.0) * RP["NET_M"] + wd["Ki"] * RP["NET_K"] + wd["Zt"]) * (YRS_C >= sp.get("t0", 2029)) * av
        take += lv; eq_cash += lv
        zr += sp["tau"] * (YRS_C >= sp.get("t0", 2029)) * av
    elif k == "tiers":
        t2 = next((t for t in range(TC) if wd["u"][t] >= 0.10), None); t3 = next((t for t in range(TC) if wd["u"][t] >= 0.15), None)
        for t in range(TC):
            bx = float(wd["benefit_ix"][t])     # fixed-dollar floors keep their buying power (INDEX_BENEFITS)
            if t3 is not None and t >= t3: tgs[t] = _tg(CP["UI_RHO"], CP["UI_CAP"] / CP["UI_RHO"], True, False, CP["FLOOR3"] * bx, CP["FLOOR3"] * bx)
            elif t2 is not None and t >= t2: tgs[t] = _tg(CP["UI_RHO"], CP["UI_CAP"] / CP["UI_RHO"], True, False, CP["RELIEF"] * bx, 0.0)
        if sp.get("tier1_stake"):    # referee steelman: Anthropic's Tier 1 capital accounts, seeded with AI-firm equity before disruption is visible (READ)
            inc = sp["tier1_stake"] * _class_income(wd, "ai", False) * (YRS_C >= 2027) * av
            take += inc; eq_vest += inc
        elif t3 is not None:
            inc = CP["TIER3_STAKE"] * _class_income(wd, "ai", False) * (YRS_C >= YEARS[t3]) * av
            take += inc; eq_vest += inc
        info["tier2_year"] = YEARS[t2] if t2 is not None else None; info["tier3_year"] = YEARS[t3] if t3 is not None else None
    elif k == "bridge":
        for t in range(TC):
            if YEARS[t] >= 2028: tgs[t] = _tg(CP["BRIDGE_RHO"])
    elif k == "prime":
        if auction: take += wd["R"]; eq_cash += 0.60 * wd["R"]; aid += M.AID_SHARE * wd["R"]
        inc = sp["theta"] * _class_income(wd, "index", auction) * (YRS_C >= sp.get("t0", 2028)) * av
        bz = sp["tauZ"] * wd["Zt"] * (YRS_C >= sp.get("t0", 2028)) * av
        take += inc + bz; eq_vest += inc; eq_cash += bz
        zr += sp["tauZ"] * (YRS_C >= sp.get("t0", 2028)) * av
        for t in range(TC):
            if YEARS[t] >= 2028: tgs[t] = _tg(sp["rho"], 100e3, False, True, CP["FLOOR3"] * float(wd["benefit_ix"][t]), 0.0)   # ASSUMED $100K cap on the insured wage; floor as Tier 3 (keeps its buying power)
    if sp.get("hook") is not None:        # site arm: a plan defined outside this file; default None changes nothing
        take, eq_cash, eq_vest, aid, tgs = sp["hook"](sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av)
        if _ZR_HOOK[0] is not None: zr = zr + _ZR_HOOK[0]; _ZR_HOOK[0] = None     # a hook's land tax (the composite's land part)
        extra = extra - np.array([tgs[t].get("wtax", 0.0) for t in range(TC)]) * wd["W"]     # a flat charge on wages is revenue to the budget (zero for every plan without one)
    if sp.get("payout") is not None:      # referee: pay households only this share of what is collected; the rest stays with the Treasury
        eq_cash = eq_cash * sp["payout"]; eq_vest = eq_vest * sp["payout"]
    if sp.get("addbridge") and k != "prime":   # referee: the netted, capped wage bridge that Plan A-prime carries, granted to any plan
        for t in range(TC):
            if YEARS[t] >= 2028: tgs[t] = _tg(sp["addbridge"], 100e3, False, True, CP["FLOOR3"] * float(wd["benefit_ix"][t]), 0.0)
    if decay:
        for t in range(TC):
            if YEARS[t] >= CP["DECAY_YEAR"]:
                eq_cash[t] *= CP["KEEP"]
                if not CP["VEST_HOLDS"]: eq_vest[t] *= CP["KEEP"]
                tgs[t] = dict(tgs[t], rho=tgs[t]["rho"] * CP["KEEP"], floor_disp=tgs[t]["floor_disp"] * CP["KEEP"], floor_all=tgs[t]["floor_all"] * CP["KEEP"])
                if "floor_work" in tgs[t]: tgs[t]["floor_work"] = tgs[t]["floor_work"] * CP["KEEP"]     # the job open to anyone is cut too (fixed 11 Dec 2026)
    eq_pa = (eq_cash + eq_vest) * SCALE_C
    med, b50, t01m, b50avg, tcost = z(), z(), z(), z(), z()
    for t in range(TC):
        w_, y_, c_ = cmp_household(wd, t, eq_pa[t], take[t], tgs[t], churn, zr[t])
        s_ = M.ineq(w_, y_); med[t] = s_["median"]; b50[t] = s_["b50"]; t01m[t] = s_["top01_to_median"]
        b50avg[t] = s_["b50"] * s_["mean"] / 0.5; tcost[t] = c_
    # fiscal path: r = g on public debt (floor 2%), ASSUMED
    KIn = np.maximum(wd["Yw"] - wd["W"] - take, 0.0)
    rev = CP["TAU_LAB"] * wd["W"] + CP["TAU_CAP"] * KIn
    S0 = rev[0] + PRIM_DEF * wd["Yw"][0]; spend = S0 * (1 + CP["SPEND_G"]) ** np.arange(TC)
    plan_net = take - eq_cash - eq_vest - aid - tcost - extra
    D = DEBT0; debt = z()
    for t in range(TC):
        debt[t] = D; D = max(D * (1 + max(wd["g"][t], 0.02)) + spend[t] - rev[t] - plan_net[t], 0.0)
    arch, td = cmp_archetypes(wd, eq_pa, tgs)
    return dict(wd=wd, med=med, b50=b50, t01m=t01m, b50avg=b50avg, eq_pa=eq_pa, take=take, tcost=tcost, plan_net=plan_net,
                debt_gdp=debt / wd["Y"], arch=arch, displaced_year=td, info=info, aid=aid, eq_cash=eq_cash, eq_vest=eq_vest, tgs=tgs, zr=zr)

# baselines for consumption-equivalent multiples: 2025, no plan (identical in every world)
_b0 = run_plan(PLANS["none"], "cowen", False, False, False)
MED0, B50AVG0 = _b0["med"][0], _b0["b50avg"][0]

def summarize(res):
    wd = res["wd"]; ce = res["med"] / MED0 / wd["pidx"]; ceb = res["b50avg"] / B50AVG0 / wd["pidx"]
    worst = min(((nm, YEARS[t], float(p[t])) for nm, p in res["arch"].items() for t in W_YEARS), key=lambda v: v[2])
    rel = min(((nm, YEARS[t], float(p[t] / max(ARCH[nm][0], CP["EXIST_FLOOR"]))) for nm, p in res["arch"].items() for t in W_YEARS), key=lambda v: v[2])
    W32 = [ix(y) for y in range(2032, 2041)]
    gm = lambda a: float(np.exp(np.mean(np.log(np.maximum(a[W_YEARS], 1e-9)))))
    costpk = int(np.argmin((res["plan_net"] / wd["Yw"])[W_YEARS])); 
    return dict(median_CE_geomean_2028_40=gm(ce), bottom_half_CE_geomean_2028_40=gm(ceb),
        median_CE_2035=float(ce[ix(2035)]), median_CE_2040=float(ce[-1]), median_CE_worst=float(ce[W_YEARS].min()), median_CE_worst_year=YEARS[W_YEARS[int(np.argmin(ce[W_YEARS]))]],
        b50_share_2035=float(res["b50"][ix(2035)]), b50_share_2040=float(res["b50"][-1]), b50_share_min=float(res["b50"][W_YEARS].min()),
        top01_to_median_2035=float(res["t01m"][ix(2035)]), top01_to_median_2040=float(res["t01m"][-1]),
        payment_per_adult_2030=float(res["eq_pa"][ix(2030)]), payment_per_adult_2035=float(res["eq_pa"][ix(2035)]), payment_per_adult_2040=float(res["eq_pa"][-1]),
        worst_group=worst[0], worst_year=worst[1], worst_group_real_income=worst[2],
        biggest_fall_group=rel[0], biggest_fall_year=rel[1], biggest_fall_vs_own_2025=rel[2],
        median_CE_geomean_2032_40=float(np.exp(np.mean(np.log(np.maximum(ce[W32], 1e-9))))),
        debt_over_GDP_2035=float(res["debt_gdp"][ix(2035)]), debt_over_GDP_2040=float(res["debt_gdp"][-1]), debt_over_GDP_max=float(res["debt_gdp"].max()),
        plan_net_fiscal_worst_share_of_GDP=float((res["plan_net"] / wd["Yw"])[W_YEARS][costpk]), plan_net_fiscal_worst_year=YEARS[W_YEARS[costpk]],
        public_take_over_GDP_2030=float(res["take"][ix(2030)] / wd["Yw"][ix(2030)]), public_take_over_GDP_2035=float(res["take"][ix(2035)] / wd["Yw"][ix(2035)]), public_take_over_GDP_2040=float(res["take"][-1] / wd["Yw"][-1]),
        GDP_2035=float(wd["Y"][ix(2035)]), GDP_2040=float(wd["Y"][-1]), info={k: (float(v) if isinstance(v, (float, np.floating)) else v) for k, v in res["info"].items()})

WORLDS = [(p_, c_, d_, h_) for p_ in ("cowen", "middle", "measured", "planA") for c_ in (True, False) for d_ in (False, True) for h_ in (False, True)]
def wname(wk): return f"{wk[0]}|{'cap' if wk[1] else 'nocap'}|{'decays' if wk[2] else 'holds'}|{'churn' if wk[3] else 'keeps'}"
METRICS = ("median_CE_geomean_2028_40", "bottom_half_CE_geomean_2028_40", "worst_group_real_income", "median_CE_geomean_2032_40")

def evaluate(plans):
    return {pk: {wname(wk): summarize(run_plan(sp, *wk)) for wk in WORLDS} for pk, sp in plans.items()}

def regret(table, metric, plans=None):
    plans = list(plans or table); out = {"by_world": {}, "by_plan": {}}
    for wn in [wname(w) for w in WORLDS]:
        best = max(plans, key=lambda p: table[p][wn][metric]); bv = table[best][wn][metric]
        out["by_world"][wn] = dict(best=best, best_value=bv, regret={p: 1 - table[p][wn][metric] / bv for p in plans})
    for p in plans:
        rg = [out["by_world"][wn]["regret"][p] for wn in out["by_world"]]
        wv = [table[p][wn][metric] for wn in out["by_world"]]
        out["by_plan"][p] = dict(max_regret=max(rg), mean_regret=float(np.mean(rg)), worlds_best=sum(1 for wn in out["by_world"] if out["by_world"][wn]["best"] == p),
                                 worst_world=list(out["by_world"])[int(np.argmax(rg))], worst_case_value=min(wv), worst_case_world=list(out["by_world"])[int(np.argmin(wv))])
    out["minimax_plan"] = min(plans, key=lambda p: out["by_plan"][p]["max_regret"])
    out["maximin_plan"] = max(plans, key=lambda p: out["by_plan"][p]["worst_case_value"])
    return out

def choose_prime(base_table):
    """The hybrid is searched over a declared 3 x 2 x 2 grid (stake 10/20/30%, bridge 50/75%, bottleneck levy 0/25%);
    nothing outside the grid was tried.  In this model more redistribution almost always scores better, so the
    lowest-regret design is simply the largest.  Rule used instead: the SMALLEST design (stake, then levy, then
    bridge) whose worst-case regret is within one point of the best on the grid for all three metrics."""
    grid = {}; cands = []
    for th in (0.10, 0.20, 0.30):
        for tz in (0.0, 0.25):
            for rho in (0.50, 0.75):
                sp = prime_spec(th, rho, tz); tab = dict(base_table); tab["prime"] = evaluate({"prime": sp})["prime"]
                sc = tuple(regret(tab, m)["by_plan"]["prime"]["max_regret"] for m in METRICS[:3])
                grid[f"stake={th}|bridge={rho}|bottleneck_levy={tz}"] = dict(zip(("max_regret_median", "max_regret_bottom_half", "max_regret_worst_group"), sc))
                cands.append((sc, sp, tab["prime"]))
    best = [min(c[0][i] for c in cands) for i in range(3)]
    pick = next(c for c in cands if all(c[0][i] <= best[i] + 0.01 for i in range(3)))
    return pick[1], pick[2], grid

def full_run():
    tab = evaluate(PLANS); sp, ptab, grid = choose_prime(tab); tab["prime"] = ptab
    return tab, sp, grid

TAB, PRIME_SPEC, PRIME_GRID = full_run()
ALLP = dict(PLANS); ALLP["prime"] = PRIME_SPEC
r3 = lambda d: {k: (rnd(v, 4) if isinstance(v, (float, np.floating)) else ({kk: (rnd(vv, 4) if isinstance(vv, (float, np.floating)) else vv) for kk, vv in v.items()} if isinstance(v, dict) else v)) for k, v in d.items()}

C = {"parameters": {k: (rnd(v, 4) if isinstance(v, float) else v) for k, v in CP.items()}}
C["calibration"] = dict(sigma_Z_for_measured_elasticity_world=rnd(SZ_MEAS),
    displacement_vs_explorer={y: dict(explorer=rnd(_dA[ix(y)]), here=rnd(displaced_share(_bA)[ix(y)])) for y in (2030, 2032, 2034, 2036, 2038, 2040)},
    baseline_2025=dict(median_income=rnd(MED0, 0), bottom_half_average=rnd(B50AVG0, 0)))
# tie-out with section 8: Plan A's 2035 dividend in the central world must equal robustness.central.dividend_2035
_t = run_plan(PLANS["planA"], "planA", True, False, False)
C["tie_out"] = dict(planA_dividend_2035_here=rnd(_t["eq_pa"][ix(2035)], 0), paper_section8_central=rnd(RB["central"]["dividend_2035"], 0),
                    GDP_2035_here=rnd(_t["wd"]["Y"][ix(2035)], 1), paper_GDP_2035=rnd(RB["central"]["GDP_2035"], 1))
C["worlds"] = {}
for pn in PACE_C:
    for cp_ in (True, False):
        wd = cmp_world(pn, cp_, False)
        C["worlds"][f"{pn}|{'cap' if cp_ else 'nocap'}"] = dict(growth_2030_40=rnd((wd["Y"][-1] / wd["Y"][ix(2030)]) ** 0.1 - 1), growth_2032_37=rnd((wd["Y"][ix(2037)] / wd["Y"][ix(2032)]) ** 0.2 - 1),
            GDP_2035_T=rnd(wd["Y"][ix(2035)], 1), GDP_2040_T=rnd(wd["Y"][-1], 1), displaced_share={y: rnd(wd["d"][ix(y)]) for y in (2030, 2033, 2035, 2040)},
            wage_share_2035=rnd(wd["W"][ix(2035)] / wd["Yw"][ix(2035)]), machine_share_2035=rnd(wd["Mi"][ix(2035)] / wd["Yw"][ix(2035)]),
            ordinary_capital_share_2035=rnd(wd["Ki"][ix(2035)] / wd["Yw"][ix(2035)]), fixed_factor_share_2035=rnd(wd["Zi"][ix(2035)] / wd["Yw"][ix(2035)]),
            permit_revenue_share_2035=rnd(wd["R"][ix(2035)] / wd["Yw"][ix(2035)]), rate_of_return_2035=rnd(wd["r"][ix(2035)]))
C["plans"] = {k: v["label"] for k, v in ALLP.items()}
C["prime_spec"] = {k: v for k, v in PRIME_SPEC.items()}; C["prime_grid"] = {k: r3(v) for k, v in PRIME_GRID.items()}
C["outcomes"] = {pk: {wn: r3(v) for wn, v in TAB[pk].items()} for pk in TAB}
C["regret"] = {}
for m in METRICS:
    rg = regret(TAB, m)
    C["regret"][m] = dict(minimax_plan=rg["minimax_plan"], maximin_plan=rg["maximin_plan"], by_plan={p: r3(v) for p, v in rg["by_plan"].items()},
        by_world={wn: dict(best=v["best"], best_value=rnd(v["best_value"], 4), regret={p: rnd(x, 4) for p, x in v["regret"].items()}) for wn, v in rg["by_world"].items()})
    rgx = regret(TAB, m, [p for p in TAB if p != "prime"])
    C["regret"][m]["excluding_prime"] = dict(minimax_plan=rgx["minimax_plan"], maximin_plan=rgx["maximin_plan"], by_plan={p: r3(v) for p, v in rgx["by_plan"].items()},
        best_by_world={wn: v["best"] for wn, v in rgx["by_world"].items()})
# Plan A against each rival, world by world
C["planA_head_to_head"] = {m: {p: dict(worlds_rival_beats_planA=sum(1 for wn in TAB[p] if TAB[p][wn][m] > TAB["planA"][wn][m] * 1.0001),
    worlds_planA_beats_rival=sum(1 for wn in TAB[p] if TAB["planA"][wn][m] > TAB[p][wn][m] * 1.0001)) for p in TAB if p != "planA"} for m in METRICS}

# off-dial stress world: jobs go on the early calendar, growth stays at the Cowen pace
STRESS = {pk: summarize(run_plan(sp, "cowen", False, False, False, stress=True)) for pk, sp in ALLP.items()}
C["stress_jobs_go_no_boom"] = {pk: r3(v) for pk, v in STRESS.items()}
if NOBOOM_COHERENT:      # the world itself, so the write-up can show the wage share falling with the jobs
    _wds = cmp_world("cowen", False, False, stress=True); _wdl = cmp_world("cowen", False, False)
    C["stress_world_check"] = dict(
        displaced_share={str(y): rnd(_wds["d"][ix(y)]) for y in (2028, 2029, 2030, 2033, 2035, 2040)},
        displaced_share_little_happens={str(y): rnd(_wdl["d"][ix(y)], 4) for y in (2030, 2035, 2040)},
        wage_share={str(y): rnd(_wds["W"][ix(y)] / _wds["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        wage_share_little_happens={str(y): rnd(_wdl["W"][ix(y)] / _wdl["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        machine_share={str(y): rnd(_wds["Mi"][ix(y)] / _wds["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        ordinary_capital_share={str(y): rnd(_wds["Ki"][ix(y)] / _wds["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        ordinary_capital_share_little_happens={str(y): rnd(_wdl["Ki"][ix(y)] / _wdl["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        lost_wages_to={"rule": NOBOOM_TO},
        fixed_factor_share={str(y): rnd(_wds["Zi"][ix(y)] / _wds["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        fixed_factor_share_little_happens={str(y): rnd(_wdl["Zi"][ix(y)] / _wdl["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        machine_share_little_happens={str(y): rnd(_wdl["Mi"][ix(y)] / _wdl["Yw"][ix(y)]) for y in (2025, 2030, 2035, 2040)},
        running_cost=dict(share_of_saved_wages=AUTO_COST[0], range=AUTO_COST_RANGE, to_energy_and_land=AUTO_COST_ENERGY,
                          spent_share_of_income={str(y): rnd(float(((_wdl["W"] - _wds["W"]))[ix(y)] * AUTO_COST[0] / _wds["Yw"][ix(y)])) for y in (2030, 2035, 2040)}),
        pay_per_remaining_worker_over_little_happens={str(y): rnd(work_pay(_wds, ix(y))["open"] / work_pay(_wdl, ix(y))["open"], 4) for y in (2030, 2035, 2040)})
    # Sensitivity (referee r2-3): the same case with every lost wage booked as machine income (PLANS_NOBOOM_TO=machine), for the plans
    # that own stakes in AI firms or levy all capital.  Changes nothing above: the stress cache entries are cleared before and after.
    def _clear_stress():
        for k_ in [k_ for k_ in _WCACHE if k_[5]]: del _WCACHE[k_]
    _to_saved = NOBOOM_TO; _clear_stress(); NOBOOM_TO = "split" if _to_saved == "machine" else "machine"
    C["stress_world_check"]["other_allocation"] = dict(rule=NOBOOM_TO, plans={pk: {k_: rnd(v_, 4) for k_, v_ in summarize(run_plan(ALLP[pk], "cowen", False, False, False, stress=True)).items()
                                                                                    if k_ in ("public_take_over_GDP_2040", "payment_per_adult_2040", "median_CE_2040", "median_CE_geomean_2028_40")}
                                                                               for pk in ("levy50early", "gift5", "altman", "levyubi", "none")})
    C["stress_world_check"]["this_allocation"] = dict(rule=_to_saved, plans={pk: {k_: rnd(v_, 4) for k_, v_ in STRESS[pk].items()
                                                                                   if k_ in ("public_take_over_GDP_2040", "payment_per_adult_2040", "median_CE_2040", "median_CE_geomean_2028_40")}
                                                                              for pk in ("levy50early", "gift5", "altman", "levyubi", "none")})
    NOBOOM_TO = _to_saved; _clear_stress()
    # The running-cost range.  The same case with the low and high running cost, for every plan (the central
    # run is STRESS above).  The cache key carries AUTO_COST, so nothing above changes.
    _ac_saved = AUTO_COST[0]; C["stress_world_check"]["running_cost_range"] = {}
    _KEEP = ("public_take_over_GDP_2040", "payment_per_adult_2040", "median_CE_2040", "median_CE_geomean_2028_40")
    for _lab in ("low", "high"):
        AUTO_COST[0] = AUTO_COST_RANGE[_lab]
        _w_ = cmp_world("cowen", False, False, stress=True)
        C["stress_world_check"]["running_cost_range"][_lab] = dict(share_of_saved_wages=AUTO_COST[0],
            machine_share_2040=rnd(_w_["Mi"][ix(2040)] / _w_["Yw"][ix(2040)]), ordinary_capital_share_2040=rnd(_w_["Ki"][ix(2040)] / _w_["Yw"][ix(2040)]),
            fixed_factor_share_2040=rnd(_w_["Zi"][ix(2040)] / _w_["Yw"][ix(2040)]),
            plans={pk: {k_: rnd(v_, 4) for k_, v_ in summarize(run_plan(ALLP[pk], "cowen", False, False, False, stress=True)).items() if k_ in _KEEP} for pk in ALLP})
    AUTO_COST[0] = _ac_saved
    _sink_saved = AUTO_SINK[0]; AUTO_SINK[0] = "lost"; _w_ = cmp_world("cowen", False, False, stress=True)
    C["stress_world_check"]["running_cost_range"]["central_used_up"] = dict(share_of_saved_wages=AUTO_COST[0],
        national_income_over_little_happens_2040=rnd(_w_["Yw"][ix(2040)] / cmp_world("cowen", False, False)["Yw"][ix(2040)], 4),
        plans={pk: {k_: rnd(v_, 4) for k_, v_ in summarize(run_plan(ALLP[pk], "cowen", False, False, False, stress=True)).items() if k_ in _KEEP} for pk in ALLP})
    AUTO_SINK[0] = _sink_saved
    C["stress_world_check"]["running_cost_range"]["central"] = dict(share_of_saved_wages=AUTO_COST[0],
        plans={pk: {k_: rnd(v_, 4) for k_, v_ in STRESS[pk].items() if k_ in _KEEP} for pk in ALLP})

# price paid: what a stake costs shareholders (levy) or the Treasury (purchase), early versus late
PR = {}
for pn in PACE_C:
    wd = cmp_world(pn, False, False); row = {}
    for cls in ("ai", "index"):
        inc = _class_income(wd, cls, False); cinc = _class_income(CONSENSUS, cls, False)
        row[cls] = dict(value_2027_at_consensus_prices_T=rnd(_mv(CONSENSUS, cinc, ix(2027)), 1), value_2027_if_market_knew_T=rnd(_mv(wd, inc, ix(2027)), 1),
                        value_2033_T=rnd(_mv(wd, inc, ix(2033)), 1), class_income_2035_T=rnd(inc[ix(2035)], 1), class_income_2035_share_of_GDP=rnd(inc[ix(2035)] / wd["Yw"][ix(2035)], 3))
    row["levy_50pct_ai_cost_to_shareholders_T"] = dict(early_at_2026_valuations_READ=rnd(0.5 * CP["AI_VALUE_2026"], 1), early_2027_model_consensus=rnd(0.5 * row["ai"]["value_2027_at_consensus_prices_T"], 1),
        late_2033=rnd(0.5 * row["ai"]["value_2033_T"], 1), late_2033_over_GDP_2033=rnd(0.5 * row["ai"]["value_2033_T"] / wd["Yw"][ix(2033)], 2), late_over_early_READ=rnd(row["ai"]["value_2033_T"] / CP["AI_VALUE_2026"], 1))
    row["levy_20pct_index_cost_to_shareholders_T"] = dict(early_2027=rnd(0.2 * row["index"]["value_2027_at_consensus_prices_T"], 1), late_2033=rnd(0.2 * row["index"]["value_2033_T"], 1), late_2033_over_GDP_2033=rnd(0.2 * row["index"]["value_2033_T"] / wd["Yw"][ix(2033)], 2))
    row["late_over_early_cost_ratio"] = dict(ai=rnd(row["ai"]["value_2033_T"] / row["ai"]["value_2027_at_consensus_prices_T"], 1), index=rnd(row["index"]["value_2033_T"] / row["index"]["value_2027_at_consensus_prices_T"], 1))
    for pk in ("buy20early", "buy20late"):
        rr_ = run_plan(PLANS[pk], pn, False, False, False)
        row[pk] = dict(price_paid_T=rnd(rr_["info"]["price_paid_T"], 1), market_value_in_this_world_T=rnd(rr_["info"]["market_value_in_this_world_T"], 1), share_of_stake_income_kept=rnd(rr_["info"]["share_of_stake_income_kept"], 3),
                       payment_per_adult_2035=rnd(rr_["eq_pa"][ix(2035)], 0), payment_per_adult_2040=rnd(rr_["eq_pa"][-1], 0))
    PR[pn] = row
C["price_paid"] = PR
C["price_paid_checks_against_read_figures"] = dict(sanders_fund_T_READ=7.0, implied_AI_firm_value_mid_2026_T_DERIVED=14.0, model_AI_class_value_2027_consensus_T=PR["cowen"]["ai"]["value_2027_at_consensus_prices_T"],
    altman_2021_US_market_cap_T_READ=50.0, model_index_value_2027_consensus_T=PR["cowen"]["index"]["value_2027_at_consensus_prices_T"], openai_5pct_T_READ=0.0426)
# rivals' own headline figures against the model
_a = run_plan(PLANS["altman"], "cowen", False, False, False); _s = run_plan(PLANS["levy50early"], "cowen", False, False, False)
C["rival_headlines_vs_model"] = dict(altman_READ_per_adult_a_decade_on=13500, altman_model_cowen_2038=rnd(_a["eq_pa"][ix(2038)], 0),
    sanders_READ_per_person_at_start=1000, sanders_model_income_share_cowen_2028=rnd(_s["eq_pa"][ix(2028)], 0),
    sanders_5pct_of_market_value_rule_cowen_2028=rnd(0.05 * 0.5 * _mv(CONSENSUS, _class_income(CONSENSUS, "ai", False), ix(2028)) * SCALE_C, 0),
    sanders_5pct_rule_at_bills_own_7T_per_adult_DERIVED=rnd(0.05 * 7.0 * SCALE_C, 0), sanders_5pct_rule_at_bills_own_7T_per_resident_DERIVED=rnd(0.05 * 7.0e12 / 340e6, 0))

# sensitivity: does the ranking survive the comparison's own assumptions?
def _sens(**kw):
    global CONSENSUS, TAB_S
    old = {k: CP[k] for k in kw}; CP.update(kw); CONSENSUS = None; _WCACHE.clear()
    tab = evaluate(PLANS); tab["prime"] = evaluate({"prime": PRIME_SPEC})["prime"]
    out = {}
    for m in METRICS:
        rg = regret(tab, m); rgx = regret(tab, m, [p for p in tab if p != "prime"])
        out[m] = dict(minimax=rg["minimax_plan"], minimax_excluding_prime=rgx["minimax_plan"], planA_max_regret=rnd(rg["by_plan"]["planA"]["max_regret"], 3), prime_max_regret=rnd(rg["by_plan"]["prime"]["max_regret"], 3),
                      worlds_planA_best_excluding_prime=rgx["by_plan"]["planA"]["worlds_best"], worlds_best_excluding_prime={p: v["worlds_best"] for p, v in rgx["by_plan"].items() if v["worlds_best"]})
    CP.update(old); CONSENSUS = None; _WCACHE.clear()
    return out
C["sensitivity"] = {"no behavioural response (EPS=0)": _sens(EPS=0.0), "strong behavioural response (EPS=1)": _sens(EPS=1.0),
    "uncapped machines 16x": _sens(G_UNCAPPED=16.0), "vesting fails in decay worlds": _sens(VEST_HOLDS=False),
    "30% avoidance of every compulsory instrument": _sens(AVOID=0.30), "decay keeps two thirds": _sens(KEEP=2.0 / 3.0),
    "bottleneck is ordinary capital, not land": _sens(BOTTLENECK_K=True),
    "levies reach only the measured fixed-factor share in slow worlds": _sens(Z_MEASURED_BASE=True)}
C["calibration"]["fixed_factor_share_parameter_used"] = rnd(M.DEF["phi"]); C["calibration"]["fixed_factor_share_measured"] = 0.125

# ---- take-matched rivals: each scalable rival resized so that, in Plan A's own world (authors' pace, cap binds, deal
# holds, old equity keeps value), it takes the same share of 2032-40 GDP as Plan A's permits do.  Then run in all 32 worlds.
REFW = ("planA", True, False, False); W32_ = [ix(y) for y in range(2032, 2041)]
def _take_ratio(sp):
    r_ = run_plan(sp, *REFW); return float(r_["take"][W32_].sum() / r_["wd"]["Yw"][W32_].sum())
TARGET_TAKE = _take_ratio(PLANS["planA"])
MSPEC = {"levyubi": (lambda v: dict(PLANS["levyubi"], tau=v), 0.01, 0.95, "capital-income levy rate"),
         "levyindex": (lambda v: dict(label="index share levy", kind="stake", theta=v, start=2027, cls="index", hold="standing", mode="levy", vested=True), 0.01, 1.0, "share of all corporate equity"),
         "levyai": (lambda v: dict(PLANS["levy50early"], theta=v), 0.01, 1.0, "share of AI-firm equity"),
         "altman": (lambda v: dict(PLANS["altman"], rate=v), 0.001, 0.60, "annual share-and-land levy rate")}
MATCHED = {}; MINFO = {}
for nm, (mk, lo, hi, what) in MSPEC.items():
    f_ = lambda v: _take_ratio(mk(v)) - TARGET_TAKE
    v_ = _bq(f_, lo, hi, xtol=1e-4) if f_(hi) > 0 else hi
    MATCHED[nm] = mk(v_); MINFO[nm] = dict(parameter=what, value_needed=rnd(v_, 3), take_achieved_share_of_GDP_2032_40=rnd(_take_ratio(mk(v_)), 3), feasible=bool(f_(hi) > 0),
                                             authors_scale=dict(levyubi=0.25, levyindex=None, levyai=0.50, altman=0.025)[nm])
MPLANS = {"none": PLANS["none"], "planA": PLANS["planA"], "tiers": PLANS["tiers"], "bridge": PLANS["bridge"]}; MPLANS.update({"m_" + k: v for k, v in MATCHED.items()})
MTAB = evaluate(MPLANS)
C["take_matched"] = dict(planA_take_share_of_GDP_2032_40_in_its_own_world=rnd(TARGET_TAKE, 3), sizing=MINFO, regret={}, head_to_head={})
for m in METRICS:
    rg = regret(MTAB, m)
    C["take_matched"]["regret"][m] = dict(minimax_plan=rg["minimax_plan"], by_plan={p: r3(v) for p, v in rg["by_plan"].items()}, best_by_world={wn: v["best"] for wn, v in rg["by_world"].items()})
    C["take_matched"]["head_to_head"][m] = {p: dict(worlds_rival_beats_planA=sum(1 for wn in MTAB[p] if MTAB[p][wn][m] > MTAB["planA"][wn][m] * 1.0001),
        worlds_planA_beats_rival=sum(1 for wn in MTAB[p] if MTAB["planA"][wn][m] > MTAB[p][wn][m] * 1.0001)) for p in MTAB if p != "planA"}
C["take_matched"]["reference_world_outcomes"] = {p: r3(MTAB[p][wname(REFW)]) for p in MTAB}
C["take_matched"]["GDP_2040_by_plan_in_authors_no_cap_world"] = {p: rnd(MTAB[p][wname(("planA", False, False, False))]["GDP_2040"], 0) for p in MTAB}
RES["comparison"] = C

# ------------------------------------------------------------------ figures
ORDER = ["none", "planA", "gift5", "buy20early", "buy20late", "levy50early", "levy50late", "altman", "levyubi", "tiers", "bridge", "prime"]
SHORT = {"none": "No plan", "planA": "Plan A", "gift5": "5% gift (OpenAI)", "buy20early": "20% index, bought 2027", "buy20late": "20% index, bought 2033", "levy50early": "50% AI levy 2027 (Sanders)",
         "levy50late": "50% AI levy 2033", "altman": "Altman 2.5%/yr + land", "levyubi": "25% capital levy + UBI", "tiers": "Triggered tiers", "bridge": "75% bridge", "prime": "Plan A-prime"}
wns = [wname(w) for w in WORLDS]
fig, axs = plt.subplots(1, 3, figsize=(21, 6.2))
for a_, m, ttl in zip(axs, METRICS[:3], ("Regret: median welfare, 2028-40", "Regret: bottom-half welfare, 2028-40", "Regret: worst-off group's worst year")):
    mat = np.array([[C["regret"][m]["by_world"][wn]["regret"][p] for wn in wns] for p in ORDER])
    im = a_.imshow(mat, aspect="auto", cmap="RdYlGn_r", vmin=0, vmax=1)
    a_.set_xticks(range(len(wns))); a_.set_xticklabels([w.replace("|", " ") for w in wns], rotation=90, fontsize=6)
    a_.set_yticks(range(len(ORDER))); a_.set_yticklabels([SHORT[p] for p in ORDER] if a_ is axs[0] else [], fontsize=8); a_.set_title(ttl + "\n(0 = best plan in that world; 1 = loses everything the best plan delivers)", fontsize=9)
    for i_ in range(mat.shape[0]):
        for j_ in range(mat.shape[1]):
            if mat[i_, j_] < 0.0005: a_.text(j_, i_, "*", ha="center", va="center", fontsize=9)
plt.colorbar(im, ax=axs, fraction=0.012); plt.savefig(os.path.join(FIG, "fig6_regret.png"), dpi=130, bbox_inches="tight"); plt.close()

PCOL = {"none": "0.55", "planA": "tab:red", "gift5": "tab:pink", "buy20early": "tab:green", "buy20late": "yellowgreen", "levy50early": "tab:purple", "levy50late": "plum",
        "altman": "tab:orange", "levyubi": "tab:blue", "tiers": "tab:olive", "bridge": "tab:cyan", "prime": "black"}
fig, axs = plt.subplots(2, 4, figsize=(20, 8.5)); cols = [PCOL[p] for p in ORDER]
for j_, pn in enumerate(PACE_C):
    for i_, (cp_, lab) in enumerate(((True, "cap binds"), (False, "no cap"))):
        a_ = axs[i_, j_]
        for c_, p in zip(cols, ORDER):
            r_ = run_plan(ALLP[p], pn, cp_, False, False); a_.semilogy(YEARS[3:], np.maximum(r_["arch"]["displaced worker ($60K)"][3:] / 60e3, 1e-3), color=c_, lw=2.4 if p in ("planA", "prime") else 1.2, ls="-" if p in ("planA", "prime", "none") else "--", label=SHORT[p])
        a_.axhline(1, c="k", lw=.6); a_.set_title(f"{PACE_LABEL[pn]}, {lab}: displaced $60K worker", fontsize=9); a_.grid(alpha=.3); a_.set_ylim(0.05, 300)
axs[0, 0].legend(fontsize=6, ncol=2); axs[0, 0].set_ylabel("real income / own 2025 income"); axs[1, 0].set_ylabel("real income / own 2025 income")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig7_displaced_worker.png"), dpi=130); plt.close()

fig, axs = plt.subplots(1, 2, figsize=(15, 5.2)); xw = np.arange(len(PACE_C)); bw = 0.07
for a_, cp_ in zip(axs, (True, False)):
    for n_, (c_, p) in enumerate(zip(cols, ORDER)):
        a_.bar(xw + (n_ - 5.5) * bw, [100 * TAB[p][wname((pn, cp_, False, False))]["b50_share_2040"] for pn in PACE_C], bw, color=c_, label=SHORT[p])
    a_.axhline(100 * 0.2586, c="k", ls=":", lw=1); a_.text(-0.45, 26.5, "post-tax record, 1976", fontsize=7)
    a_.set_xticks(xw); a_.set_xticklabels([PACE_LABEL[p] for p in PACE_C], fontsize=8); a_.set_title(f"Bottom-50% income share in 2040, % ({'cap binds' if cp_ else 'no cap'}; deal holds, old equity keeps value)", fontsize=9); a_.grid(alpha=.3, axis="y")
axs[0].legend(fontsize=6.5, ncol=2); plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig8_bottom_half.png"), dpi=130); plt.close()

fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
for a_, cls, ttl in zip(axs, ("ai", "index"), ("50% of the AI-firm class (Sanders)", "20% of all corporate equity")):
    th = 0.5 if cls == "ai" else 0.2
    e_ = [th * (CP["AI_VALUE_2026"] if cls == "ai" else PR[pn][cls]["value_2027_at_consensus_prices_T"]) for pn in PACE_C]; l_ = [th * PR[pn][cls]["value_2033_T"] for pn in PACE_C]
    a_.bar(xw - 0.2, e_, 0.4, label="taken early: mid-2026 valuations (READ)" if cls == "ai" else "taken in 2027, at prices that expect the Cowen world", color="tab:blue"); a_.bar(xw + 0.2, l_, 0.4, label="taken in 2033, once the world is known", color="tab:red")
    a_.set_yscale("log"); a_.set_xticks(xw); a_.set_xticklabels([PACE_LABEL[p] for p in PACE_C], fontsize=7); a_.set_title(f"What the stake costs its owners, $T: {ttl}", fontsize=9); a_.legend(fontsize=7); a_.grid(alpha=.3, axis="y")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig9_price_paid.png"), dpi=130); plt.close()

# tables for COMPARE-TABLES.md
exec(open(os.path.join(ROOT, "code", "compare_tables.py")).read())

# Referee pass on the comparison (added 2026-12-01).  Adds RES["comparison_referee"] and COMPARE-REFEREE-TABLES.md; changes nothing above.
exec(open(os.path.join(ROOT, "code", "compare_referee.py")).read())

# Collectability arm (added 2026-12-01).  Adds RES["collectability"], COLLECT-TABLES.md and figures 10-12; changes nothing above.
exec(open(os.path.join(ROOT, "code", "collect.py")).read())
