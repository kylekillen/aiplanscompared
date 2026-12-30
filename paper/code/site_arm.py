# Site arm (1 December 2026).  exec'd at the end of collect_referee.py.
# Adds RES["site"]: every plan (including four that earlier passes left out: universal basic services, the FALC
# version, a negative income tax, a job guarantee, and the Citizens' Equity share levy) run through the SAME model,
# reported for seven household classes in four growth worlds, at the proposer's own scale and at matched scale,
# as RANGES across named assumptions.  Changes no earlier number.
# Conventions carried forward from the referee passes: permit timing is the one-year lag (the only feasible timing
# found in section 12); every plan runs in the world it would itself create (only capped plans bring the cap).
# Every new constant is tagged READ / DERIVED / ASSUMED.
import re as _re

_RP_SAVE = dict(RP); _ARCH_SAVE = dict(ARCH)
RP["PERMIT_LAG"] = 1.0
RP["ALT_LAND_NET"] = True      # this change (GitHub issue 7): Altman's stake and his land charge no longer tax the same dollar of company-owned land rent twice
# Round 8 (2026-12-07): the land figure is corrected in the site's MAIN runs.  The model's
# fixed factor (land, energy, materials) is calibrated to earn about 21% of income in 2025; published accounts measure 12.5%
# (land rent 6.8%, READ the Plan A authors' explorer; energy 5.7% of GDP, READ EIA 2023).  From here on, in every world, a tax
# reaches only the measured part, growing in step with the model's fixed-factor income (ASSUMED).  The other 8.5 points stay
# with their owners untaxed (ASSUMED: no published account says who earns them).  Sections 13 to 15 of the paper, above this
# arm, are a historical record and still run on the calibrated base.
_Z_SAVE = CP["Z_MEASURED_BASE"]; CP["Z_MEASURED_BASE"] = "all"; _WCACHE.clear(); CONSENSUS = None
ENTRY = "entry worker ($35K)"; DISP60 = "displaced worker ($60K)"; PROF = "displaced professional ($250K)"; NOAS = "adult with no work or assets"
ARCH[ENTRY] = (35e3, True)          # ASSUMED: a 22-year-old in a first job at $35,000, no assets, loses the job when displacement starts

SA = dict(
    BRIDGE_CAP=100e3,               # ASSUMED (compare.py, addbridge): the bridge insures the lost wage only up to $100,000.  Stated here so the copy can cite it; the value is the one the model already used
    BRIDGE_ALT_RHO=CP["BRIDGE_RHO"],  # READ: 75% of the lost wage, the replacement rate in the Kelly (S. 5518) and Wyden bills (site/sources_read/kelly_ui_replacement, wyden_ui_replacement).  Used only in the bridge-rule check below
    BRIDGE_RHO=0.5,                 # ASSUMED (as the comparative referee's "same bridge"): 50% of the lost wage up to $100K, reduced dollar for dollar by the cheque
    PICK_RATE=0.25, PICK_START=2029,  # ASSUMED: the levy as section 13 ran it (25% of capital income from 2029)
    UBS_LOW=0.023,                  # READ IGP 2017: "an increase in costs of 2.3% of GDP"
    UBS_MID=0.043,                  # READ (Gough 2020, CASEreport 129, citing Coote and Percy 2020): "about 4.3 per cent of GDP"
    UBS_HIGH=0.05,                  # READ Coote 2020 background paper: "estimated at around 5% of GDP"
    UBS_START=2028,                 # ASSUMED: programme year 1 in 2028, as for the other plans (Prosperity 2030's own calendar starts in 2030-31); its own ramp then applies
    UBS_TARGETED_SHARE=(13.0 + 4.0) / 42.16,   # DERIVED from READ IGP 2017: shelter 13.0 and food 4.0 of 42.16 billion pounds go to the bottom two deciles
    UBS_TAX_BASE_SHARE=0.5,         # ASSUMED: capital income averages half of all income over the window, so the rate that funds a share s of GDP is s / 0.5
    # ---- Prosperity 2030 (UCL Institute for Global Prosperity, report and models Release 1.0, 14 Dec 2026).  UBS_LOW/MID/HIGH above are the
    # forerunners (2017, 2020); they are kept for the page's history and no longer run.
    UBS_P2030_HH_Y5=0.03131 - 0.00302 - 0.00197 - 0.00305 - 0.00122,   # DERIVED from READ CSV: Y5 additions less the energy programmes, building, the housing fund and the democracy/hubs line (none valued for households in the report), the part run as household income
    UBS_P2030_ADDED_Y5=0.0313,      # READ report: "Public spending increases by 3.13% of GDP" (Y5, the programme's fifth year)
    UBS_P2030_VALUE_RATIO=1.11,     # READ report: "£85 billion a year delivers £95 billion of service value: £1.11 for every £1" (running cost; counts the value of cover, and parts that reach no household at cost).  Stated, not run (referee r1)
    UBS_P2030_CASH_RATIO=42.32 / 102.52,   # DERIVED from READ report: the Cost Effect (cash households no longer spend) £42.32bn over £102.52bn of programme spending; stated, not run
    UBS_P2030_WHOLE_Y5=0.19472,     # READ models' projection (CSV sent by the authors): whole bundle, the UK's existing services held at their share plus the additions, Y5
    UBS_P2030_UK_EXISTING=0.16341,  # READ same CSV: the UK's existing spending on the same services, 2025-26 (PESA 2026 Table 5.2)
    UBS_P2030_NC_FLAT=True,         # ASSUMED: National Contributions run as ONE flat charge on all income (wages and capital alike) that pays for the services each year.  The real schedule
                                    # rises by rank from about nothing at the bottom to 49% at the top, so a flat charge puts more of the cost on low and middle earners than the plan would
    FALC_SHARE=0.065,               # ASSUMED.  Bastani gives no cost ("I haven't costed it").  6.5% of GDP is the basic-income budget he says would buy his services instead (READ)
    NIT_FLOOR=CP["FLOOR3"],         # ASSUMED: a floor at the Tier 3 level already assumed in section 13 ($16,000, near the US poverty line for one adult)
    NIT_HIGH_MULT=6750.0 / 3324.0,  # DERIVED from READ MOSAIC: floor of 6,750 against a poverty line of 3,324 shekels a month
    JG_WAGE=25.0 * 2080,            # READ H.Res.1554: "no less than $25 per hour"; ASSUMED 2,080 hours a year
    GARMAN_LOW=0.06, GARMAN_MID=0.08, GARMAN_HIGH=0.10,   # READ Citizens' Equity executive summary: 6%, 8%, 10% effective contribution
    WEALTHFUND_SHARE=0.20,          # ASSUMED (section 13): OpenAI names no size for its public wealth fund
    RET_SS=24000.0, RET_SAVINGS_INCOME=8000.0,   # ASSUMED retiree: $24,000 Social Security (kept at its buying power since compare.INDEX_BENEFITS), plus $8,000 a year from about $200,000 of savings
    GAP_HALF=0.5, GAP_QUARTER=0.25, # ASSUMED: a "gap year" is a year in which a displaced $60K worker lives on less than half (or a quarter) of their 2025 income; both are reported
    LEVY_REGIME_NO_TREATY="none", LEVY_REGIME_TREATY="near-global",   # collectability arm's coordination regimes
    PERMIT_G="G=8",
    # ---- Astra round (2026-12-06)
    DISPLACED_FALLBACK_YEAR=2035,   # ASSUMED: where displacement never passes 2 percent of the workforce, the two "loses the job" examples lose it in 2035 anyway (the unlucky few)
    NIT_TAPER=0.5,                  # READ MOSAIC (Schreiber and Shapira): the benefit is withdrawn at 50 percent of other income
    JG_MIN_PRIOR=15080.0,           # ASSUMED: only adults whose 2025 earnings were at least a full-time federal-minimum-wage year ($7.25 x 2,080) count as in the workforce for the open-to-all job guarantee
    # ---- round 8 (2026-12-07): the land and resource part of the composite
    LAND_RENT_SHARE=0.068,          # READ Plan A authors' explorer: land rent 6.8% of income in 2025 (cross-checked in round 2 against Larson's $23 trillion of land in 2009)
    RESOURCE_RENT_SHARE=0.0128,     # READ World Bank, total natural resources rents, United States, 2021: 1.28% of GDP.  The high end of 2018-21 (0.33 to 1.28)
    RESOURCE_RENT_SHARE_LOW=0.0033, # READ World Bank, same series, 2020
    LAND_PART_RATE=0.50,            # ASSUMED, with a reason: at half the rent, a parcel has to be assessed at twice its true value before the tax takes more than the land earns
    LAND_PART_RATE_HIGH=0.85,       # ASSUMED (round 2's figure; Plan G says the rents "are captured" and gives no rate).  A parcel assessed 18% too high would owe more than its rent
    LAND_PART_RATE_LOW="altman",    # READ Altman: 2.5% of the value of land a year; DERIVED share of rent = 2.5 / (yield + 2.5), 38% at a 4% yield
    ALTMAN_LAND_RATE=0.025,
    LAND_PART_START=2029,           # ASSUMED: with the capital-income tax
    LAND_ASSESS_SHORTFALL=dict(low=0.05, central=0.10, high=0.25),   # share of true rent the assessment rolls miss.  central READ IAAO Standard on Ratio Studies: a valuation level "between 0.90 and 1.10 is considered acceptable"; low and high ASSUMED (high: rolls left stale, as the Lincoln Institute reports of Pittsburgh)
    # exemptions won politically: the same 0 / 10% / 30% as the capital tax and the permits (collectability arm, LV["capture"])
)
SA["LAND_LEAK"] = {c: rnd(1 - (1 - LV["capture"][c]) * (1 - SA["LAND_ASSESS_SHORTFALL"][c]), 4) for c in ("low", "central", "high")}   # DERIVED: share of the land and resource tax not collected
SITE_PACES = {"little_happens": "cowen", "fast": "middle", "very_fast": "measured", "explosive": "planA"}
SITE_PACE_LABEL = {"little_happens": "Little happens (growth about half a point above trend)", "fast": "Fast (about 10 percent a year)",
                   "very_fast": "Very fast (about 20 percent a year; jobs go, owners of scarce things take the gains)", "explosive": "Explosive (the Plan A authors' pace, about 90 percent a year)"}
SITE_CLASSES = ("entry_worker", "median_worker", "no_assets", "displaced_professional", "retiree", "top_1_percent", "top_0_1_percent", "never_hired")   # never_hired added in round 2 (2026-12-07)

# ---------------------------------------------------------------- leakage, taken from the collectability arm (not re-estimated)
_LR = sorted(float(k) for k in QC["levy_leakage_curve"]["none"]["central"])
def site_levy_leak(rate, case, regime):
    """DERIVED: share of a levy uncollected, interpolated on the collectability arm's blended curve (authors'-pace base mix)."""
    if case is None or rate <= 0: return 0.0
    if rate < _LR[0]: return float(blended(rate, case, regime, _wm, _wt))     # this change (GitHub issue 9): below the curve's first rate, its own formula (collect.py) instead of the first point held flat
    cur = QC["levy_leakage_curve"][regime][case]
    ys = [cur[k]["total_blended_authors_pace"] for k in sorted(cur, key=float)]
    return float(np.interp(rate, _LR, ys))
def site_permit_leak(case):
    """DERIVED: share of permit money uncollected, near-global treaty, uncapped speed 8x (collectability arm)."""
    if case is None: return 0.0
    return float(1 - QC["permit_leakage_dynamics_authors_pace"][f"near-global|{SA['PERMIT_G']}|{case}"]["permit_money_collected_over_no_leak_2032_40"])

# ---------------------------------------------------------------- hooks for plans defined here
def _hook_permits(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
    """Safety-inclusive pick: the levy and cheque, plus a cap whose permits are auctioned.  Households get Plan A's own
    share of the permit money (READ); the levy is charged on machine income net of the permit fee."""
    if not cap: return take, eq_cash, eq_vest, aid, tgs
    on = (YRS_C >= sp.get("t0", 2029)); R = wd["R"]
    adj = -sp["tau"] * np.minimum(R, wd["Mi"]) * RP["NET_M"] * on * av
    return take + R + adj, eq_cash + M.DIV_SHARE * R + adj, eq_vest, aid + M.AID_SHARE * R, tgs

def _hook_ubs(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
    """Universal basic services: services worth a share s of GDP (design 'share') or a bundle whose real cost is fixed at s of 2025
    GDP (design 'bundle'), delivered in kind and valued at cost (ASSUMED: a dollar of service is worth a dollar of income).  s may be
    the path by year (sp['path'] == 'p2030', Prosperity 2030's costed additions by programme year); then only the household service
    lines count as income and the rest is spent through 'aid'.
    Funded by a levy on capital income (ASSUMED, our convention), or with sp['fund'] == 'nc' by one flat charge on all income,
    wages and capital alike, set each year to pay for the services (our stand-in for National Contributions).  What leaks is not delivered."""
    on = (YRS_C >= sp["t0"])
    if sp.get("path") == "p2030": s = _p2030_path(sp["t0"]); s_hh = _p2030_path(sp["t0"], "household")     # rebuilt on the run's own horizon (round 2 runs to 2060)
    else: s = s_hh = sp["s"]
    base = wd["Yw"] if sp["design"] == "share" else wd["Yw"][0] * np.ones(TC)
    cost = np.minimum(s * base * on * av, np.maximum(wd["Yw"] - wd["W"], 0.0))
    hh = cost * np.where(s > 0, s_hh / np.maximum(s, 1e-12), 1.0)      # the part households receive as services; the rest (energy programmes, building) is spent but is nobody's income
    infra = (cost - hh) * (np.where(YRS_C >= CP["DECAY_YEAR"], CP["KEEP"], 1.0) if decay else 1.0)     # cut with the services when the programme is cut
    if sp.get("fund") == "nc":
        rate = cost / wd["Yw"]                                    # the flat rate on all income that pays for the programme that year
        if decay: rate = rate * np.where(YRS_C >= CP["DECAY_YEAR"], CP["KEEP"], 1.0)     # referee r10: when the programme is cut to a third, so is its charge
        out = [dict(tgs[t], wtax=float(rate[t])) for t in range(TC)]
        return take + rate * np.maximum(wd["Yw"] - wd["W"], 0.0), eq_cash + hh, eq_vest, aid + infra, out
    return take + cost, eq_cash + hh, eq_vest, aid + infra, tgs

def _hook_floor(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
    """Negative income tax (floor for everyone) or job guarantee (floor for the displaced), paid from general revenue."""
    out = list(tgs); t0 = sp.get("t0", 2028)
    for t in range(TC):
        if YEARS[t] >= t0:
            ix_ = (wd["Yw"][t] / wd["Yw"][0]) if sp.get("indexed") else float(wd["benefit_ix"][t])       # indexed: the level rises with income per adult (ASSUMED rule; see the plan page); otherwise it keeps its buying power (compare.INDEX_BENEFITS)
            fa = sp["floor_share"] * wd["Yw"][t] * SCALE_C if sp.get("floor_share") is not None else sp.get("floor_all", 0.0) * ix_
            d_ = dict(out[t], floor_all=max(out[t]["floor_all"], fa), floor_disp=max(out[t]["floor_disp"], sp.get("floor_disp", 0.0) * ix_))
            if sp.get("taper") is not None: d_["taper"] = sp["taper"]
            if sp.get("floor_work"): d_["floor_work"] = sp["floor_work"] * ix_; d_["floor_work_min"] = SA["JG_MIN_PRIOR"]
            out[t] = d_
    return take, eq_cash, eq_vest, aid, out

# ---------------------------------------------------------------- round 8: the land and resource rent base, and the composite's land part
_LCASE = [None]      # the leakage case of the run in progress (set and cleared by _site_run)
def _land_base(wd):
    """Rent a land value tax and a resource (severance) tax can reach, $T a year.  Anchored on sourced figures for 2025: land rent
    6.8% of income (READ, the Plan A authors' explorer), resource rents 1.28% (READ World Bank, 2021).  Each then grows in step
    with the model's fixed-factor income (ASSUMED: land and resources keep their share of it)."""
    z0 = float(wd["Zi"][0] / wd["Yw"][0])      # the model's fixed-factor share of income in 2025 (calibrated, above the measured 12.5%)
    return SA["LAND_RENT_SHARE"] / z0 * wd["Zi"], SA["RESOURCE_RENT_SHARE"] / z0 * wd["Zi"]
def _land_rate(rate, wd):
    """Share of the rent taken each year.  'altman': 2.5% of land VALUE a year, which is 2.5 / (yield + 2.5) of the rent (DERIVED;
    ASSUMED yield = the model's rate of return, never below 4%), the rule his own land charge has used since section 13."""
    if rate == "altman": return np.array([SA["ALTMAN_LAND_RATE"] / (max(r_, 0.04) + SA["ALTMAN_LAND_RATE"]) for r_ in wd["r"]])
    return rate * np.ones(TC)
def _land_tax(rate, wd, t0):
    """What the land and resource tax collects: the rate times the rent, less what the assessment rolls miss and what
    exemptions carve out in the leakage case of this run (none when 'nothing escapes')."""
    land, res = _land_base(wd)
    return _land_rate(rate, wd) * (land + res) * (YRS_C >= t0) * (1 - SA["LAND_LEAK"].get(_LCASE[0], 0.0))
def _mk_land_part(rate, t0=None):
    """The composite's land part.  The land tax is paid first and deducted before the capital-income tax is worked out, as a
    property tax is deducted by a landlord or a business today: the capital tax falls only on the rent the land tax leaves."""
    def h(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
        t0_ = SA["LAND_PART_START"] if t0 is None else t0
        lt = _land_tax(rate, wd, t0_); adj = -sp["tau"] * lt * (YRS_C >= sp.get("t0", 2029)) * av
        _zr_add(_land_rate(rate, wd) * (YRS_C >= t0_) * (1 - SA["LAND_LEAK"].get(_LCASE[0], 0.0)) * (1 - sp["tau"] * (YRS_C >= sp.get("t0", 2029)) * av))   # asset mix: share of land rent this part takes
        return take + lt + adj, eq_cash + lt + adj, eq_vest, aid, tgs
    return h
def _chain(*hooks):
    def h(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
        for hk in hooks: take, eq_cash, eq_vest, aid, tgs = hk(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av)
        return take, eq_cash, eq_vest, aid, tgs
    return h
_LP = _mk_land_part(SA["LAND_PART_RATE"])
_PICK_LABEL = "25% of capital income and half of land and resource rents, from 2029"

def _ubs(s, design="share", t0=None, label="Universal basic services", path=None, value=1.0, fund="capital"):
    t0 = SA["UBS_START"] if t0 is None else t0
    if path == "p2030": s = float(np.mean(_p2030_path(t0)[[ix(y) for y in range(2028, 2041)]]))      # DERIVED: the path's average share over the window, for the tax rate the run carries
    r = s if fund == "nc" else s / SA["UBS_TAX_BASE_SHARE"]       # nc: a flat charge on all income is about the share of GDP it pays for
    return dict(label=label, kind="custom", hook=_hook_ubs, s=s, design=design, t0=t0, taxes=(r, r), rate=r, target=True, path=path, value=value, fund=fund)

# Prosperity 2030's costed additions, % of that year's GDP by programme year (READ, the models' projection CSV sent by the authors with the report's
# release; Y5 = 3.13 matches the report's "Public spending increases by 3.13% of GDP").  Programme year 1 = UBS_START here (the report's own calendar
# starts in 2030-31).  Between the published years the share is interpolated in a straight line (DERIVED).
_P2030_PTS = {}
_P2030_YEARS = [1, 2, 3, 4, 5, 10, 21, 30, 40]
_P2030_EMBED = { "Added: Housing (Community Housing Fund, capital)": [ 0.003, 0.108, 0.213, 0.293, 0.305, 0.305, 0.301, 0.308, 0.317 ], "Added: Energy programmes (Energy for the Future, GB Energy Network)": [ 0.0, 0.135, 0.191, 0.246, 0.302, 0.302, 0.141, 0.144, 0.148 ], "Added: Local democracy, service hubs, end-of-life care, skills centres": [ 0.003, 0.109, 0.116, 0.115, 0.122, 0.122, 0.12, 0.123, 0.126 ], "Added: Building: buses, depots, bus lanes, hub fit-out": [ 0.004, 0.213, 0.207, 0.202, 0.197, 0.016, 0.054, 0.055, 0.057 ], "Added by the programme, total": [ 0.329, 1.89, 2.297, 2.962, 3.131, 3.149, 3.302, 3.652, 4.094 ] }   # READ: the rows of the authors' projection CSV this model uses (the CSV itself is not redistributed here)
def _p2030_rows():
    import csv as _csv
    fn = os.path.join(ROOT, "..", "sources", "prosperity2030", "p2030_service_shares_release1.csv")
    if not os.path.exists(fn): return [["row", "basis"] + ["Y%d (x)" % y for y in _P2030_YEARS]] + [[k, ""] + [str(v) for v in vs] for k, vs in _P2030_EMBED.items()]
    return list(_csv.reader(open(fn, newline="")))
def _p2030_points():  # (defined before _ubs is first called)
    import csv as _csv
    rows = _p2030_rows()
    hdr = rows[0]; yrs = [int(h.split()[0][1:]) for h in hdr[2:]]
    for r_ in rows[1:]:
        if r_ and r_[0].strip() == "Added by the programme, total": return dict(zip(yrs, [float(v) / 100 for v in r_[2:]]))
    raise SystemExit("Prosperity 2030 CSV: total row missing")
_P2030_NOT_HH = ("Added: Energy programmes (Energy for the Future, GB Energy Network)", "Added: Building: buses, depots, bus lanes, hub fit-out",
                 "Added: Housing (Community Housing Fund, capital)", "Added: Local democracy, service hubs, end-of-life care, skills centres")   # referee r2-2: the report values none of these for households (line 2203)   # referee r5: spent on infrastructure and transition, not services a household uses (report: "does not reach households")
_P2030_HH = {}
def _p2030_hh_points():
    import csv as _csv
    rows = _p2030_rows(); yrs = [int(h.split()[0][1:]) for h in rows[0][2:]]
    tot = _p2030_points(); out = dict(tot); hit = 0
    for r_ in rows[1:]:
        if r_ and r_[0].strip() in _P2030_NOT_HH:
            hit += 1
            for y_, v_ in zip(yrs, r_[2:]): out[y_] -= float(v_) / 100
    assert hit == len(_P2030_NOT_HH), "Prosperity 2030 CSV: infrastructure rows missing"
    return out
def _p2030_path(t0=None, part="total"):
    t0 = SA["UBS_START"] if t0 is None else t0
    if not _P2030_PTS: _P2030_PTS.update(_p2030_points())
    if not _P2030_HH: _P2030_HH.update(_p2030_hh_points())
    pts = _P2030_PTS if part == "total" else _P2030_HH
    ks = sorted(pts); n = np.array([y - t0 + 1 for y in YEARS], dtype=float)
    return np.where(n >= 1, np.interp(n, ks, [pts[k] for k in ks]), 0.0)
P2030_PATH = "p2030"
_P2030_PTS.update(_p2030_points())
assert abs(_P2030_PTS[5] - SA["UBS_P2030_ADDED_Y5"]) < 0.0001, ("CSV Y5 does not match the report's 3.13%", _P2030_PTS[5])

SP_OWN = {
    "none":        [("as is", PLANS["none"])],
    "pick":        [(_PICK_LABEL, dict(PLANS["levyubi"], tau=SA["PICK_RATE"], t0=SA["PICK_START"], addbridge=SA["BRIDGE_RHO"], rate=SA["PICK_RATE"], hook=_LP))],
    "safety_pick": [(_PICK_LABEL + ", plus auctioned permits", dict(PLANS["levyubi"], tau=SA["PICK_RATE"], t0=SA["PICK_START"], addbridge=SA["BRIDGE_RHO"], rate=SA["PICK_RATE"], hook=_chain(_hook_permits, _LP), capped=True))],
    "planA":       [("as published", dict(PLANS["planA"], capped=True))],
    "altman":      [("2.5% a year; shares already handed out are left alone", dict(PLANS["altman"], rate_for_leak=True)),
                    ("2.5% a year; a later Congress stops new share grants in 2036", dict(PLANS["altman"], rate_for_leak=True, decay_stops_levy=True)),
                    ("2.5% a year; a later Congress taxes back two thirds of what handed-out shares pay from 2036", dict(PLANS["altman"], rate_for_leak=True, vest_cut=True))],
    "sanders":     [("the bill's payout as we read it (5% of fund value, never more than the fund earns that year)", dict(PLANS["levy50early"], payrule="5pct_mv", rate_for_leak=True)),
                    ("our variant: all the stake's income paid out", dict(PLANS["levy50early"], rate_for_leak=True))],
    "citizens_equity": [(f"{int(v*100)}% of company shares", dict(label="Citizens' Equity (Garman)", kind="stake", theta=v, start=2027, cls="index", hold="standing", mode="levy", vested=True, rate_for_leak=True))
                        for v in (SA["GARMAN_LOW"], SA["GARMAN_MID"], SA["GARMAN_HIGH"])],
    "wealth_fund": [("20% index fund bought 2027", PLANS["buy20early"]), ("20% index fund bought 2033", PLANS["buy20late"])],
    "openai_gift": [("5% of today's labs", PLANS["gift5"])],
    "tiers":       [("as rendered in section 13", dict(PLANS["tiers"], rate_for_leak=True)), ("with capital accounts seeded from 2027", dict(PLANS["tiers"], tier1_stake=CP["TIER3_STAKE"], rate_for_leak=True))],
    "bridge":      [("75% of the lost wage", PLANS["bridge"])],
    "ubs":         [("Prosperity 2030's added services as costed, cost rising with incomes, paid by a tax on capital income", _ubs(None, path=P2030_PATH)),
                    ("the same services paid by one flat charge on all income (our stand-in for National Contributions)", _ubs(None, path=P2030_PATH, fund="nc")),
                    ("the same services at a fixed real cost, growing only with need (the report's own rule)", _ubs(None, "bundle", path=P2030_PATH))],
    "falc":        [("services worth 6.5% of GDP", _ubs(SA["FALC_SHARE"], label="FALC services (Bastani)")), ("a fixed bundle costing 6.5% of 2025 GDP", _ubs(SA["FALC_SHARE"], "bundle", label="FALC services (Bastani)"))],
    "nit":         [("floor at the poverty line, rising with prices only, a plain top-up", dict(label="Negative income tax", kind="custom", hook=_hook_floor, floor_all=SA["NIT_FLOOR"])),
                    ("floor at about twice the poverty line, rising with prices only, a plain top-up", dict(label="Negative income tax", kind="custom", hook=_hook_floor, floor_all=SA["NIT_FLOOR"] * SA["NIT_HIGH_MULT"])),
                    ("floor at the poverty line rising with income per adult, withdrawn at 50 cents on the dollar", dict(label="Negative income tax", kind="custom", hook=_hook_floor, floor_all=SA["NIT_FLOOR"], indexed=True, taper=SA["NIT_TAPER"])),
                    ("floor at about twice the poverty line rising with income per adult, withdrawn at 50 cents on the dollar", dict(label="Negative income tax", kind="custom", hook=_hook_floor, floor_all=SA["NIT_FLOOR"] * SA["NIT_HIGH_MULT"], indexed=True, taper=SA["NIT_TAPER"]))],
    "job_guarantee": [("$25 an hour, rising with prices only, taken only by people who lost a job", dict(label="Federal job guarantee", kind="custom", hook=_hook_floor, floor_disp=SA["JG_WAGE"], jg=True)),
                      ("$25 an hour, rising with prices only, open to anyone in the workforce", dict(label="Federal job guarantee", kind="custom", hook=_hook_floor, floor_disp=SA["JG_WAGE"], floor_work=SA["JG_WAGE"], jg=True)),
                      ("$25 an hour rising with income per adult, open to anyone in the workforce", dict(label="Federal job guarantee", kind="custom", hook=_hook_floor, floor_disp=SA["JG_WAGE"], floor_work=SA["JG_WAGE"], indexed=True, jg=True))],
}
SITE_LABEL = {"none": "No plan", "pick": "The pick: broad levy, equal cheque, shrinking wage bridge", "safety_pick": "The safety-inclusive pick: the same package plus a cap with auctioned permits",
              "planA": "Plan A (AI Futures Project)", "altman": "Altman's share-and-land levy", "sanders": "Sanders' sovereign wealth fund (S. 4825)",
              "citizens_equity": "Citizens' Equity / universal basic capital (Garman)", "wealth_fund": "A bought public wealth fund (OpenAI's proposal, sized by us)",
              "openai_gift": "OpenAI's five percent equity offer", "tiers": "Triggered tiers (Anthropic, DeepMind)", "bridge": "Open-ended wage-replacement bridge at 75 percent (not a published proposal; kin to three 2026 Senate bills)",
              "ubs": "Universal basic services", "falc": "Fully Automated Luxury Communism (Bastani)", "nit": "Negative income tax", "job_guarantee": "Federal job guarantee"}
def _capped(sp): return bool(sp.get("capped"))
def _rate(sp):
    if sp.get("rate") is not None: return sp["rate"]
    if sp.get("rate_for_leak"): return plan_taxes(sp)[1]
    return 0.0

# ---------------------------------------------------------------- matched scale: pay households what Plan A pays, from 2032
def _spy(sp): r_ = run_plan(sp, *REFW); return float((r_["eq_cash"] + r_["eq_vest"])[W32_].sum() / r_["wd"]["Yw"][W32_].sum())
S_TPAY = _spy(PLANS["planA"])
def _solve(mk, lo, hi):
    f_ = lambda v: _spy(mk(v)) - S_TPAY
    ok = f_(hi) > 0
    return (float(_bq(f_, lo, hi, xtol=1e-5)) if ok else hi), bool(ok)
SP_MATCH = {}; SITE_SIZING = {}
def _reg(pk, what, mk, lo, hi, lab):
    v, ok = _solve(mk, lo, hi)
    sp = dict(mk(v)); 
    if sp.get("kind") == "levyubi": sp["rate"] = v
    SP_MATCH[pk] = [(lab, sp)]
    SITE_SIZING[pk] = dict(resized=True, parameter=what, value_needed=rnd(v, 4), feasible=ok, paid_to_households_share_of_GDP_2032_40_in_planA_world=rnd(_spy(sp), 4))
_reg("pick", "tax rate on capital income, with the rate on land and resource rents kept at twice that,", lambda v: dict(PLANS["levyubi"], tau=v, t0=2032, addbridge=SA["BRIDGE_RHO"], hook=_mk_land_part(min(2 * v, 0.95), t0=2032)), 0.005, 0.95, "matched rates, from 2032")
_reg("altman", "annual share-and-land levy rate", lambda v: dict(PLANS["altman"], rate=v, t0=2032, rate_for_leak=True), 0.0005, 0.90, "matched rate, from 2032")
_reg("sanders", "share of AI-firm equity taken", lambda v: dict(PLANS["levy50early"], theta=v, start=2032, rate_for_leak=True), 0.005, 1.0, "matched stake, from 2032")
_reg("citizens_equity", "share of company shares taken", lambda v: dict(label="Citizens' Equity (Garman)", kind="stake", theta=v, start=2032, cls="index", hold="standing", mode="levy", vested=True, rate_for_leak=True), 0.005, 1.0, "matched stake, from 2032")
_reg("openai_gift", "share of today's labs given", lambda v: dict(PLANS["gift5"], theta=v, start=2032), 0.005, 1.0, "matched gift, from 2032")
SP_MATCH["ubs"] = [("services worth what Plan A pays out, from 2032", _ubs(S_TPAY, t0=2032))]
SP_MATCH["falc"] = [("services worth what Plan A pays out, from 2032", _ubs(S_TPAY, t0=2032, label="FALC services (Bastani)"))]
for pk in ("ubs", "falc"): SITE_SIZING[pk] = dict(resized=True, parameter="services as a share of GDP", value_needed=rnd(S_TPAY, 4), feasible=True, paid_to_households_share_of_GDP_2032_40_in_planA_world=rnd(S_TPAY, 4))
SP_MATCH["planA"] = SP_OWN["planA"]; SITE_SIZING["planA"] = dict(resized=False, reason="Plan A is the yardstick every other plan is matched to.", paid_to_households_share_of_GDP_2032_40_in_planA_world=rnd(S_TPAY, 4))
SP_MATCH["safety_pick"] = [("permit money only, levy rate zero", dict(PLANS["levyubi"], tau=0.0, t0=2032, addbridge=SA["BRIDGE_RHO"], rate=0.0, hook=_hook_permits, capped=True))]
SITE_SIZING["safety_pick"] = dict(resized=True, parameter="levy rate on capital income", value_needed=0.0, feasible=True, reason="The permit money alone already pays what Plan A pays, so the matched version is Plan A's cheque plus the wage bridge.",
                                  paid_to_households_share_of_GDP_2032_40_in_planA_world=rnd(_spy(SP_MATCH["safety_pick"][0][1]), 4))
def _spy_t(sp): r_ = run_plan(sp, *REFW); return float(r_["tcost"][W32_].sum() / r_["wd"]["Yw"][W32_].sum())
_nitm = lambda v: dict(label="Negative income tax", kind="custom", hook=_hook_floor, floor_share=v, taper=SA["NIT_TAPER"], t0=2032)
_fn = lambda v: _spy_t(_nitm(v)) - S_TPAY
_nit_ok = _fn(3.0) > 0; _nit_v = float(_bq(_fn, 0.001, 3.0, xtol=1e-5)) if _nit_ok else 3.0
SP_MATCH["nit"] = [("floor sized to cost what Plan A pays out, from 2032, withdrawn at 50 cents on the dollar", _nitm(_nit_v))]
SITE_SIZING["nit"] = dict(resized=True, parameter="floor as a share of average income per adult", value_needed=rnd(_nit_v, 4), feasible=bool(_nit_ok), matched_on="cost of the floor (it pays no universal check)",
                          cost_of_floor_share_of_GDP_2032_40_in_planA_world=rnd(_spy_t(_nitm(_nit_v)), 4), reason="Matched on what the floor costs, since it pays nothing to people above it. Paid from general revenue, as in the run at its own size.")
for pk, why in (("none", "Nothing to resize."), ("wealth_fund", "A purchase pays out what is left after the debt is served, which depends on the price paid; resizing it is not a like-for-like match."),
                ("tiers", "Not matched. It is insurance whose cost follows the number of people displaced; its cost in each run is reported instead."), ("bridge", "Not matched. It is insurance whose cost follows the number of people displaced."),
                ("job_guarantee", "Not matched. Its cost depends on how many people take the job, which the source does not say and this model cannot predict; its cost in each run is reported instead.")):
    SP_MATCH[pk] = None; SITE_SIZING[pk] = dict(resized=False, reason=why)

# ---------------------------------------------------------------- one run -> the seven classes
_base = run_plan(PLANS["none"], "cowen", False, False, False)
_w0, _y0, _ = cmp_household(_base["wd"], 0, 0.0, 0.0, _tg(), False); _s0 = M.ineq(_w0, _y0)
TOP1_0 = _s0["top1"] * _s0["mean"] / 0.01; TOP01_0 = _s0["top01_avg"]; KI_0 = float(_base["wd"]["Yw"][0] - _base["wd"]["W"][0])
RET_0 = SA["RET_SS"] + SA["RET_SAVINGS_INCOME"]
_GDPN = {}
def _gdp_noplan(pace):
    if pace not in _GDPN: _GDPN[pace] = float(cmp_world(pace, False, False)["Y"][ix(2040)])      # round 2: 2040 by index (the same year as before on the 2040 horizon)
    return _GDPN[pace]

# ---------------------------------------------------------------- asset mix (2026-12-08)
# What the example households own, READ from the Fed's 2025 Survey of Consumer Finances summary extract (SCFP2025.csv, 2025
# dollars; tools/scf_groups.py).  Each holding is the group's median net worth times the group's typical mix (the
# mix of the members between the 25th and 75th percentile of net worth); vehicles and consumer debts are left out (they earn
# nothing in the model).  Off (PLANS_ASSET_MIX=0): every example holds nothing, and the retiree's $8,000 tracks all capital income.
AM = dict(
    YIELD=dict(corp=0.04, home=0.03, other_re=0.04, cash=0.01),   # ASSUMED 2025 real yields: 4% on company shares and business (the retiree's
                                    # $8,000 on $200,000 before this change); 3% imputed rent net of upkeep on a home; 4% net on rental property; 1% real on cash
    RET_CORP=0.7,                   # ASSUMED: retirement accounts hold 70% company shares and funds, 30% bonds and cash (a target-date mix at about 47)
    HOLD={                          # READ SCF 2025: median net worth x typical mix share, dollars
        PROF: dict(retirement=421301, equity=60030, cash=109145, home=343808, other_re=197553, business=12006),   # wage $200-300K, head aged 40-54 (median 47): net worth median $1,091,453; mix .386/.055/.100/.315/.181/.011
        ENTRY: dict(retirement=811, equity=26, cash=4173, home=811, other_re=0, business=157),                   # head aged 20-25, wage $20-50K: net worth median $13,082; mix .062/.002/.319/.062/0/.012 (the rest is cars less debts)
        DISP60: dict(retirement=33350, equity=5843, cash=14252, home=75109, other_re=6841, business=2993),       # families at the 40th-60th income percentile with wages: median $142,522; mix .234/.041/.100/.527/.048/.021
        "retiree": dict(retirement=14390, equity=5056, cash=16141, home=142348, other_re=3889, business=194),    # aged 65-79, retired, Social Security and pensions $15-45K: median $194,464; mix .074/.026/.083/.732/.020/.001
    },
    VARIANTS={                      # stated variants of the professional, reported apart from the main range
        "no_savings": None,         # the professional as run before this change: nothing saved
        "home_not_counted": dict(retirement=421301, equity=60030, cash=109145, home=0, other_re=197553, business=12006),   # the main holding without the home's imputed rent (how much of the result rests on counting it)
        "age_30_39": dict(retirement=241415, equity=48428, cash=117094, home=247920, other_re=53487, business=6505),   # READ SCF 2025, wage $200-300K, head 30-39: median $722,800; mix .334/.067/.162/.343/.074/.009
    },
)
def asset_paths(wd, take, zr, churn):
    """Per-dollar income index of each class, 1.0 in 2025: (corporate, land).  Corporate: the corporate part of capital income
    after the plan's taxes, times the share today's holders keep under churn.  Land: the housing part (rental value, moving with the housing price), after land taxes."""
    kh, ke = np.zeros(TC), np.zeros(TC)
    for t in range(TC): kh[t], ke[t] = class_income(wd, t, take[t], zr[t])
    keep = np.array([churn_keep(wd, t, churn) for t in range(TC)])
    if not churn and DRIFT[0] != 0.0: keep = keep * np.array([drift_factors(wd, t)[0] for t in range(TC)])     # this change: the wealth-drift sensitivity (off in every published run); the examples are all below the top 1 percent
    return ke / ke[0] * keep, kh / kh[0]
def asset_income(hold, corp, land):
    """Income from a holding in each year, 2025 dollars before the consumer-price deflator."""
    if not hold or not ASSET_MIX: return np.zeros(TC)
    y = AM["YIELD"]; r = hold["retirement"]
    c = (r * AM["RET_CORP"] + hold["equity"] + hold["business"]) * y["corp"]
    k = (r * (1 - AM["RET_CORP"]) + hold["cash"]) * y["cash"]
    h = hold["home"] * y["home"] + hold["other_re"] * y["other_re"]
    return c * corp + h * land + k

exec(open(os.path.join(ROOT, "code", "rank_arm.py")).read())    # rank, spread, what it buys, feels-like dollars (adds keys only)

def _floor_work(tg, wage):
    """The guaranteed job's pay for someone whose 2025 pay was `wage`: the same rule as cmp_household (compare.py), open only to people
    who earned at least floor_work_min in 2025 ."""
    return tg.get("floor_work", 0.0) if wage >= tg.get("floor_work_min", 0.0) else 0.0
def _site_arch(wd, eqs, tgs, mult=None, ainc=None, people=None, keep=False):
    """Astra round (2026-12-06).  The four asset-less examples, computed here and not in cmp_archetypes, with three changes:
    (1) the two "loses the job" examples lose it in every world: the year displacement passes 2 percent of the workforce, or
    SA['DISPLACED_FALLBACK_YEAR'] where it never does (before, they silently kept the job in the "little happens" world);
    (2) one rule for today's safety net for all four: it fills income up to $8,000 and is not paid on top of a plan's
    payment (before, the adult with no work got it on top and the two displaced examples did not);
    (3) mult: services aimed at the poorest fifth reach anyone with no job and no assets at the time, not one example only.
    people / keep (the personal finder): other (name, 2025 wage) pairs, and a worker who keeps the job; the defaults are
    the four examples, unchanged."""
    d = wd["d"]; td0 = next((t for t in range(TC) if d[t] >= 0.02), None); td = td0 if td0 is not None else ix(SA["DISPLACED_FALLBACK_YEAR"])
    if RP.get("NO_HISTORY") or keep: td = TC       # round 2: hiring freeze, nobody is laid off, so the examples with a job keep it
    out = {}
    for nm, wage in (people or ((ENTRY, 35e3), (DISP60, 60e3), (PROF, 250e3), (NOAS, 0.0))):
        path = []
        for t in range(TC):
            tg = tgs[t]; nojob = (wage == 0) or t >= td; e = eqs[t] * (mult if (mult is not None and nojob) else 1.0)
            a = float(ainc[nm][t]) if (ainc is not None and nm in ainc) else 0.0     # asset mix: income from what the household owns
            fl = exist_floor(wd, t)      # today's safety net that year (compare.py; kept at its buying power since this change)
            if wage == 0: y = max(float(_nit(np.array([e + a]), tg)[0]), fl)     # a = 0 for the example with no assets; the personal finder's never-hired reader may own something
            elif t >= td:
                y = float(_targeted(np.array([wage]), np.array([e + a]), e, t - td < 2, tg, fl)[0])
                wre = work_pay(wd, t)["re"]       # free entry: two years after the job loss, the remaining work at the common pay less the re-entry loss, if it pays more
                if t - td >= 2 and wre > 0:
                    y = max(y, float(_nit(np.array([wage * wre * (1 - tg.get("wtax", 0.0)) + eqs[t] + a]), tg)[0]), _floor_work(tg, wage), fl)
            else:
                widx = work_pay(wd, t)["open"]    # free entry: the pay of open work, shared with everyone who moved into it
                y = max(float(_nit(np.array([wage * widx * (1 - tg.get("wtax", 0.0)) + e + a]), tg)[0]), _floor_work(tg, wage), fl)     # wtax: a tax on wages
            path.append(y / wd["pidx_b"][t])
        out[nm] = np.array(path)
    return out, YEARS[min(td, TC - 1)], td0 is not None

def _site_run(sp, pace, decay, churn, lcase, stress=False):
    cap = _capped(sp); regime = SA["LEVY_REGIME_TREATY"] if cap else SA["LEVY_REGIME_NO_TREATY"]
    RP["AVOID_LEVY"] = site_levy_leak(_rate(sp), lcase, regime); RP["AVOID_PERMIT"] = site_permit_leak(lcase) if cap else 0.0
    if HIDDEN_MODE[0] is not None and cap and lcase is not None: HIDDEN[0] = (lcase, HIDDEN_MODE[0]); RP["AVOID_PERMIT"] = 0.0     # this change: the flat share is replaced by the hidden fleet's own path (off in every published run)
    RP["DECAY_STOPS_LEVY"] = bool(sp.get("decay_stops_levy")); CP["VEST_HOLDS"] = not sp.get("vest_cut")
    RP["LAND_AV"] = 1 - SA["LAND_LEAK"].get(lcase, 0.0)      # Altman's land charge leaks as every other land tax on the site: rolls and exemptions, not shifting abroad
    _LCASE[0] = lcase      # round 8: the land and resource tax leaks in the same case as everything else in the run
    if sp["kind"] == "altman" and lcase is not None: AV_PATH[0] = 1 - np.array([site_levy_leak(float(v_), lcase, regime) for v_ in altman_stake(sp, decay and RP["DECAY_STOPS_LEVY"])])     # this change: what escapes follows the stake of the year
    try: res = run_plan(sp, pace, cap, decay, churn, stress)
    finally: AV_PATH[0] = None; HIDDEN[0] = None
    _LCASE[0] = None; RP["LAND_AV"] = None
    RP["DECAY_STOPS_LEVY"] = False; CP["VEST_HOLDS"] = True
    return res

Y2025_TOL = 0.005     # half of the site's last shown digit: the four worlds' own 2025 output and prices differ by up to a few tenths of a percent (not churn); a churn switch applied from 2025 failed by 0.2
_Y2025 = dict(runs=0, churn_runs=0, max_abs_deviation=0.0)
def site_one(sp, pace, decay, churn, lcase, stress=False):
    res = _site_run(sp, pace, decay, churn, lcase, stress); wd = res["wd"]; eq = res["eq_pa"]; pb = wd["pidx_b"]
    corp_ix, land_ix = asset_paths(wd, res["take"], res["zr"], churn)     # asset mix: what a 2025 dollar of each class earns in this run
    ainc = {nm: asset_income(AM["HOLD"][nm], corp_ix, land_ix) for nm in (ENTRY, DISP60, PROF)}
    A0 = {nm: float(asset_income(AM["HOLD"][nm], np.ones(TC), np.ones(TC))[0]) for nm in (ENTRY, DISP60, PROF, "retiree")}   # 2025 income from assets
    a, tdy, hit = _site_arch(wd, eq, res["tgs"], ainc=ainc); alts = [(a, "")]
    if sp.get("target"):     # services targeted at the poorest fifth as in the 2017 costing: the targeted share is spread over a fifth of adults
        mult = (1 - SA["UBS_TARGETED_SHARE"]) + SA["UBS_TARGETED_SHARE"] / 0.2
        alts = [(a, "services spread evenly"), (_site_arch(wd, eq, res["tgs"], mult, ainc=ainc)[0], "services aimed at the poorest fifth, as in the 2017 costing")]
    cls = {"entry_worker": [(x[ENTRY] / (35e3 + A0[ENTRY]), ex) for x, ex in alts], "median_worker": [(res["med"] / MED0 / wd["pidx"], "")],
           "displaced_professional": [(x[PROF] / (250e3 + A0[PROF]), ex) for x, ex in alts]}
    if sp.get("_variants"):   # asset mix: the professional's stated variants (no savings; earlier in career), reported apart
        for vk, hv in AM["VARIANTS"].items():
            av_ = asset_income(hv, corp_ix, land_ix); a0_ = float(asset_income(hv, np.ones(TC), np.ones(TC))[0])
            xv = _site_arch(wd, eq, res["tgs"], ainc={PROF: av_})[0]
            cls["professional_" + vk] = [(xv[PROF] / (250e3 + a0_), "")]
    na = [(x[NOAS] / CP["EXIST_FLOOR"], ex) for x, ex in alts]
    if sp.get("jg"):         # an adult with no work who can take the guaranteed job
        jw = np.array([res["tgs"][t]["floor_disp"] for t in range(TC)])
        na = [(a[NOAS] / CP["EXIST_FLOOR"], "the adult cannot work"), (np.maximum(a[NOAS], jw / pb) / CP["EXIST_FLOOR"], "the adult can take the guaranteed job")]
    cls["no_assets"] = na
    # round 2 (2026-12-07): a 22-year-old who never gets a first job.  No wage history and no assets, so the payments are those of the adult
    # with no work or assets; measured against the $35,000 first job (ASSUMED reference).  A job guarantee open to anyone can be taken.
    nh = [(x[NOAS] / 35e3, ex) for x, ex in alts]
    if sp.get("jg"):
        jw2 = np.array([res["tgs"][t].get("floor_work", 0.0) for t in range(TC)])
        nh = [(a[NOAS] / 35e3, "the 22-year-old does not take a guaranteed job"), (np.maximum(a[NOAS], jw2 / pb) / 35e3, "the 22-year-old takes the guaranteed job where it is open to people with no work history")]
    cls["never_hired"] = nh
    KI = np.maximum(wd["Yw"] - wd["W"] - res["take"], 0.0)
    keep = np.array([churn_keep(wd, t, churn) for t in range(len(KI))])     # owner's fix (2026-12-08): churn phases in with automation when CHURN_PHASE_IN (compare.py); 1.0 in 2025
    ss = SA["RET_SS"] * wd["benefit_ix"]      # Social Security keeps its buying power (compare.INDEX_BENEFITS, owner's call 11 Dec 2026)
    # this change (GitHub issue 3): a floor a plan pays to every adult (floor_all: the negative income tax, the tiers' top tier) reaches the
    # retiree as it reaches every other adult in cmp_household; until site 1.22 the retiree line left it out
    if ASSET_MIX: cls["retiree"] = [(np.array([float(_nit(np.array([v_]), res["tgs"][t_])[0]) for t_, v_ in enumerate(ss + asset_income(AM["HOLD"]["retiree"], corp_ix, land_ix) + eq)]) / pb / (SA["RET_SS"] + A0["retiree"]), "")]   # asset mix: Social Security plus what the typical retiree owns (mostly a home)
    else: cls["retiree"] = [((ss + SA["RET_SAVINGS_INCOME"] * (KI / KI_0) * keep + eq) / pb / RET_0, "")]
    t1 = np.full(TC, np.nan); t01 = np.full(TC, np.nan)
    ptop = wd["pidx_top"] if TOP_BASKET else wd["pidx"]     # the top groups' own basket (compare.TOP_BASKET, owner's call 11 Dec 2026)
    for t in range(W_YEARS[0], TC):       # round 2: to the end of the horizon (the same years as W_YEARS on the 2040 horizon)
        w_, y_, _c = cmp_household(wd, t, eq[t], res["take"][t], res["tgs"][t], churn, res["zr"][t]); s_ = M.ineq(w_, y_)
        t1[t] = s_["top1"] * s_["mean"] / 0.01 / ptop[t] / TOP1_0; t01[t] = s_["top01_avg"] / ptop[t] / TOP01_0
    cls["top_1_percent"] = [(t1, "")]; cls["top_0_1_percent"] = [(t01, "")]
    _rank_capture(wd, cls, churn, res, eq)     # rank and "what it buys": adds nothing to cls; see rank_arm.py
    # owner's fix (2026-12-08): 2025 is 1.0 for every household in every run, by construction.  Checked here on every run (the top groups'
    # published paths start in 2028, so their 2025 value is computed for the check only); the worst gap is stored and tested.
    w_, y_, _c = cmp_household(wd, 0, eq[0], res["take"][0], res["tgs"][0], churn, res["zr"][0]); s_ = M.ineq(w_, y_)
    dev = [(abs(s_["top1"] * s_["mean"] / 0.01 / ptop[0] / TOP1_0 - 1), "top_1_percent"), (abs(s_["top01_avg"] / ptop[0] / TOP01_0 - 1), "top_0_1_percent")]
    for c_, paths_ in cls.items():
        if c_ == "never_hired": continue      # measured against the $35,000 first job they never get, not against their own 2025 income: below 1 by definition
        for p_, ex_ in paths_:
            if np.isfinite(p_[0]): dev.append((abs(float(p_[0]) - 1), c_ + (" (" + ex_ + ")" if ex_ else "")))
    worst = max(dev)
    _Y2025["runs"] += 1; _Y2025["max_abs_deviation"] = max(_Y2025["max_abs_deviation"], float(worst[0]))
    if churn: _Y2025["churn_runs"] += 1
    assert worst[0] < Y2025_TOL or not CHURN_PHASE_IN, ("2025 is not 1.0 for every household", worst, sp.get("label"), pace, decay, churn, lcase, [(round(float(v), 4), k) for v, k in dev])
    paid = res["eq_cash"] + res["eq_vest"]
    d60 = a[DISP60] / (60e3 + A0[DISP60])
    first = next((YEARS[t] for t in W_YEARS if eq[t] / pb[t] >= 0.1 * MED0), None)
    allt = paid + res["tcost"] + res["aid"]; nc = -res["plan_net"]; disc = np.cumprod([1 + max(wd["r"][t], 0.02) for t in W_YEARS])
    Yw_ = wd["Yw"]; W28 = np.array(W_YEARS)
    pl = dict(paid_to_households_share_of_GDP_2032_40=float(paid[W32_].sum() / wd["Yw"][W32_].sum()), collected_share_of_GDP_2032_40=float(res["take"][W32_].sum() / wd["Yw"][W32_].sum()),
              targeted_aid_share_of_GDP_2032_40=float(res["tcost"][W32_].sum() / wd["Yw"][W32_].sum()),
              all_payments_share_of_GDP_2032_40=float(allt[W32_].sum() / Yw_[W32_].sum()), all_payments_share_of_GDP_2028_40=float(allt[W28].sum() / Yw_[W28].sum()),
              net_cost_to_the_budget_present_value_share_of_GDP_2028_40=float((nc[W28] / disc).sum() / (Yw_[W28] / disc).sum()),
              net_cost_to_the_budget_worst_year_share_of_GDP=float((nc / Yw_)[W28].max()),
              gap_years_below_half_2028_40=int(sum(1 for t in W_YEARS if d60[t] < SA["GAP_HALF"])), gap_years_below_quarter_2028_40=int(sum(1 for t in W_YEARS if d60[t] < SA["GAP_QUARTER"])), displaced_worker_worst_year_income_vs_2025=float(d60[W_YEARS].min()),
              first_year_cheque_reaches_a_tenth_of_2025_median=first, jobs_start_to_go=res["displaced_year"], example_job_loss_year=int(tdy),
              debt_over_GDP_2040=float(res["debt_gdp"][ix(2040)]), bottom_half_share_2040=float(res["b50"][ix(2040)]), bottom_half_share_min_2028_40=float(res["b50"][W_YEARS].min()),
              GDP_2040_over_no_plan_no_cap=float(wd["Y"][ix(2040)] / _gdp_noplan(pace)))
    pl.update(_RANK_LAST["ineq"])          # spread from bottom to top in 2040 (top 1 percent's share, bottom half's share, Gini, ratio)
    return cls, pl

def _sig(v, n=3):
    if v is None: return None
    v = float(v)
    if v == 0 or not np.isfinite(v): return 0.0 if v == 0 else None
    return float(f"{v:.{n}g}")
def _vlabel(design, decay, churn, lcase, capped, extra=""):
    bits = [design]
    bits.append(("the cap and the programme are undone from 2036" if capped else "the programme is cut to a third from 2036") if decay else ("the cap and the programme hold" if capped else "the programme holds"))
    bits.append(("new firms take a growing share of what today's companies earn" if CHURN_PHASE_IN else "new firms take most capital income from today's owners") if churn else "today's owners keep their share")
    bits.append({None: "nothing escapes the tax", "low": "little escapes the tax", "central": "a middling share escapes the tax", "high": "a large share escapes the tax"}[lcase])
    if extra: bits.append(extra)
    return "; ".join(bits)
_EXTRA = {("no_assets", 1): {"target": "services aimed at the poorest fifth, as in the 2017 costing", "jg": "the adult can take the guaranteed job"}}

def site_cell(specs, pace, stress=False):
    """All variants of one plan at one scale in one growth world -> ranges with the driving assumption named."""
    cl = {c: {m: [] for m in ("in_2035", "in_2040", "worst_year_2028_40")} for c in SITE_CLASSES}; pls = {}
    n = 0; shl = {}
    for design, sp in specs:
        leaks = (None, "low", "central", "high") if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else (None,)
        for decay in ((False,) if stress else (False, True)):
            for churn in (False, True):
                for lc in leaks:
                    cls, pl = site_one(sp, pace, decay, churn, lc, stress); n += 1
                    for c in SITE_CLASSES:
                        for k_, (path, ex) in enumerate(cls[c]):
                            lab = _vlabel(design, decay, churn, lc, _capped(sp), ex)
                            shl.setdefault(c, []).append(_RANK_LAST["shelves"][c][k_])
                            wy = W_YEARS[int(np.nanargmin(path[W_YEARS]))]
                            cl[c]["in_2035"].append((float(path[ix(2035)]), lab)); cl[c]["in_2040"].append((float(path[-1]), lab)); cl[c]["worst_year_2028_40"].append((float(path[wy]), lab, YEARS[wy]))
                    lab = _vlabel(design, decay, churn, lc, _capped(sp))
                    for k, v in pl.items(): pls.setdefault(k, []).append((v, lab))
    out = {"variants_run": n, "classes": {}, "plan": {}}
    for c in SITE_CLASSES:
        out["classes"][c] = {}
        for m, vals in cl[c].items():
            lo = min(vals, key=lambda v: v[0]); hi = max(vals, key=lambda v: v[0])
            d = dict(low=_sig(lo[0]), high=_sig(hi[0]), low_when=lo[1], high_when=hi[1])
            if m == "worst_year_2028_40": d["low_year"] = lo[2]; d["high_year"] = hi[2]
            if m == "in_2040":     # what the income buys at each end of the range (the run that set that end)
                ilo = min(range(len(vals)), key=lambda i: vals[i][0]); ihi = max(range(len(vals)), key=lambda i: vals[i][0])
                d["buys_at_low"] = shl[c][ilo]; d["buys_at_high"] = shl[c][ihi]
            out["classes"][c][m] = d
    for k, vals in pls.items():
        nn = [v for v in vals if v[0] is not None]
        if not nn: out["plan"][k] = dict(low=None, high=None, low_when="never in 2028-40", high_when="never in 2028-40"); continue
        lo = min(nn, key=lambda v: v[0]); hi = max(nn, key=lambda v: v[0])
        isint = isinstance(lo[0], int)
        out["plan"][k] = dict(low=(lo[0] if isint else _sig(lo[0])), high=(hi[0] if isint else _sig(hi[0])), low_when=lo[1], high_when=hi[1])
        if len(nn) < len(vals): out["plan"][k]["never_in_some_variants"] = True
    return out

ST = {"conventions": dict(permit_timing_lag_years=1.0, each_plan_runs_in_the_world_it_creates=True, capped_plans=[k for k, v in SP_OWN.items() if _capped(v[0][1])],
        unit="real income as a multiple of the same household's 2025 income (1.0 = no change); consumption-basket prices as in section 13",
        range_rule="lowest and highest value across every variant run; the variant that produced each end is named in low_when / high_when",
        variants="programme holds or is cut from 2036; today's owners keep their share of capital income, or new firms take a growing share of its corporate part as work is automated, until today's owners keep a fifth; none / low / central / high leakage from the collectability arm; plus the proposer's own design options",
        window="2028 to 2040"),
      "parameters": {k: (rnd(v, 4) if isinstance(v, float) else v) for k, v in SA.items()},
      "class_definitions": {
        "entry_worker": "ASSUMED. A 22-year-old in a first job paying $35,000, holding what the typical person that age on that wage holds (a few thousand dollars, mostly cash; READ from the 2025 Survey of Consumer Finances). Loses the job the year displacement passes 2 percent of the workforce (2035 where it never does); before that the wage moves with the average wage. After two years looking for work, moves into the remaining work at the open-work pay multiple times the old wage, less 25 percent, unless the plan's payments to the displaced are larger. In worlds where few jobs go this is the unlucky minority, not the typical young worker.",
        "median_worker": "The adult at the exact middle when all 299 million adults in the model's population are lined up by income in that year. The population is split into people still in work and people displaced (recently, and longer ago), each with their own wages, benefits and capital income; taxes and benefits are worked out group by group and the weighted median is taken. Not the same person from year to year, and an adult, not a household.",
        "no_assets": "ASSUMED. An adult with no job and no assets, living on today's safety net (valued at $8,000 a year in 2025, rising with consumer prices and never cut). The safety net fills income up to that level; it is not paid on top of a plan's payment.",
        "displaced_professional": ("ASSUMED wage, READ holdings. A professional earning $250,000 in 2025, aged 40 to 54, holding what the typical professional on that wage holds in the Fed's 2025 Survey of Consumer Finances (median net worth about $1.1 million: retirement accounts, a home, some rental property, cash). Displaced the year displacement passes 2 percent of the workforce (2035 where it never does); after two years moves into the remaining work on the same terms as the 22-year-old. Income counts the holdings' earnings, including the rental value of the home they live in." if ASSET_MIX else
                                   "ASSUMED. A professional earning $250,000 in 2025, no assets counted, displaced the year displacement passes 2 percent of the workforce (2035 where it never does); after two years moves into the remaining work on the same terms as the 22-year-old."),
        "retiree": ("ASSUMED Social Security, READ holdings. A retiree with $24,000 of Social Security (rising with consumer prices, as the law provides) who owns what the typical retiree on that income owns in the 2025 Survey of Consumer Finances (median net worth about $194,000, mostly a paid-off home), with the home's rental value counted as income." if ASSET_MIX else
                    "ASSUMED. A retiree with $24,000 of Social Security (rising with consumer prices, as the law provides) and $8,000 a year from savings, which moves with total capital income after the plan's tax."),
        "top_1_percent": "The average adult in the top 1 percent of the model's income distribution in that year (not the same people as today's top 1 percent when new firms displace old ones). Measured against the prices of what the top 1 percent buy (two fifths ranked goods).",
        "top_0_1_percent": "The average adult in the top 0.1 percent of the model's income distribution in that year. Measured against the prices of what the top 1 percent buy.",
        "never_hired": "ASSUMED. A 22-year-old who never gets a first job: no wage history, no assets. Income is measured against the $35,000 first job this person did not get (1.0 = what that job paid in 2025). Receives what an adult with no work and no assets receives; wage-linked aid (unemployment insurance, a wage bridge) pays nothing because there is no prior wage."},
      "baseline_2025": dict(median_income=rnd(MED0, 0), top_1_percent_average=rnd(TOP1_0, 0), top_0_1_percent_average=rnd(TOP01_0, 0), entry_wage=35000, professional_wage=250000, retiree_income=RET_0, no_assets_income=CP["EXIST_FLOOR"]),
      "pace_labels": SITE_PACE_LABEL, "plan_labels": SITE_LABEL,
      "matched_scale": dict(target_paid_to_households_share_of_GDP_2032_40=rnd(S_TPAY, 4), reference_world="authors' pace, cap binds, deal holds, old equity keeps value, one-year permit lag", sizing=SITE_SIZING),
      "leakage_used": {reg: {c: {f"{r:.2f}": rnd(site_levy_leak(r, c, reg), 3) for r in (0.05, 0.10, 0.25, 0.40)} for c in ("low", "central", "high")} for reg in ("none", "near-global")},
      "permit_leakage_used": {c: rnd(site_permit_leak(c), 3) for c in ("low", "central", "high")},
      "effective_rate_used_for_leakage": {pk: {d: rnd(_rate(sp), 4) for d, sp in v} for pk, v in SP_OWN.items() if pk != "altman"},
      "altman_stake_by_year_used_for_leakage": {str(y_): rnd(float(v_), 4) for y_, v_ in zip(YEARS, altman_stake(PLANS["altman"]))},      # his stake grows every year, and so does what escapes (_site_run)
      "outcomes": {}, "fizzle_jobs_go_no_boom": {}}
for pk in SP_OWN:
    ST["outcomes"][pk] = {"own_scale": {pl_: site_cell(SP_OWN[pk], pc_) for pl_, pc_ in SITE_PACES.items()},
                          "matched_scale": (None if SP_MATCH[pk] is None else {pl_: site_cell(SP_MATCH[pk], pc_) for pl_, pc_ in SITE_PACES.items()})}
    # off-dial stress world from section 13: jobs go on the early calendar, growth stays at the "little happens" pace
    ST["fizzle_jobs_go_no_boom"][pk] = site_cell(SP_OWN[pk], "cowen", stress=True)

# ---------------------------------------------------------------- site referee: does the bridge rule matter?
def _bridge_hook(rho, cap):
    def h(sp, wd, capd, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
        out = list(tgs)
        for t in range(TC):
            if YEARS[t] >= 2028: out[t] = _tg(rho, cap, False, True, CP["FLOOR3"] * float(wd["benefit_ix"][t]), 0.0)     # the floor keeps its buying power (compare.INDEX_BENEFITS)
        return take, eq_cash, eq_vest, aid, out
    return h
_PICK0 = dict(PLANS["levyubi"], tau=SA["PICK_RATE"], t0=SA["PICK_START"], rate=SA["PICK_RATE"], hook=_LP)      # round 8: the composite's taxes (land part included) with no bridge
_BR = {"no_bridge": [(_PICK_LABEL + ", no bridge", dict(_PICK0))],
       "larger_bridge_no_cap": [(_PICK_LABEL + ", bridge at 75% of the lost wage with no wage cap, reduced by the cheque", dict(_PICK0, hook=_chain(_LP, _bridge_hook(SA["BRIDGE_ALT_RHO"], 1e12))))],
       "larger_bridge_same_cap": [(_PICK_LABEL + ", bridge at 75% of the lost wage up to $100,000, reduced by the cheque", dict(_PICK0, addbridge=SA["BRIDGE_ALT_RHO"]))]}
ST["bridge_rule_check"] = {"note": "The pick's levy and cheque with a different wage bridge. Same variants and worlds as site/outcomes/pick/own_scale. ASSUMED rules; the reference rule is 50% of the lost wage up to $100,000, reduced by the cheque.",
                           "rules": {k: dict({pl_: site_cell(v, pc_) for pl_, pc_ in SITE_PACES.items()}, fizzle_jobs_go_no_boom=site_cell(v, "cowen", stress=True)) for k, v in _BR.items()}}

# headline comparisons the copy leans on, computed here so that every sentence has a key
def _mid(pk, scale, pace, c, m):
    d = ST["outcomes"][pk][scale][pace]["classes"][c][m]; return d["low"], d["high"]
ST["output_cost_of_cap"] = {pl_: rnd(1 - cmp_world(pc_, True, False)["Y"][-1] / _gdp_noplan(pc_), 3) for pl_, pc_ in SITE_PACES.items()}
ST["world_facts"] = {pl_: dict(growth_2030_40=rnd((cmp_world(pc_, False, False)["Y"][-1] / cmp_world(pc_, False, False)["Y"][ix(2030)]) ** 0.1 - 1, 3),
                               displaced_share_2035=rnd(cmp_world(pc_, False, False)["d"][ix(2035)], 3), displaced_share_2040=rnd(cmp_world(pc_, False, False)["d"][-1], 3),
                               wage_share_of_income_2035=rnd(cmp_world(pc_, False, False)["W"][ix(2035)] / cmp_world(pc_, False, False)["Yw"][ix(2035)], 3),
                               wage_share_of_income_2040=rnd(cmp_world(pc_, False, False)["W"][-1] / cmp_world(pc_, False, False)["Yw"][-1], 3)) for pl_, pc_ in SITE_PACES.items()}

# ---------------------------------------------------------------- Outside-review round (2026-12-06): paired comparison, accounts, yearly paths
_PYEARS = (2030, 2035, 2040)
def _pair(specsA, specsB, pace, stress=False):
    """Composite against Altman's fund run by run: the same world, the same assumptions on both sides, the ratio of the two
    incomes (composite over Altman's fund; above 1 the composite is ahead)."""
    acc = {c: {m: [] for m in ("in_2030", "in_2035", "in_2040", "worst_year_2028_40")} for c in SITE_CLASSES[:5]}
    for decay in ((False,) if stress else (False, True)):
        for churn in (False, True):
            for lc in (None, "low", "central", "high"):
                for dA, spA in specsA:
                    cA = site_one(spA, pace, decay, churn, lc, stress)[0]
                    for dB, spB in specsB:
                        if not decay and spB.get("decay_stops_levy") or (not decay and spB.get("vest_cut")): continue   # these differ from the first design only when the program is cut
                        cB = site_one(spB, pace, decay, churn, lc, stress)[0]
                        lab = _vlabel("Altman's fund: " + dB, decay, churn, lc, False)
                        for c in acc:
                            pa, pb_ = cA[c][0][0], cB[c][0][0]
                            for y in _PYEARS: acc[c][f"in_{y}"].append((float(pa[ix(y)] / pb_[ix(y)]), lab))
                            acc[c]["worst_year_2028_40"].append((float(np.nanmin(pa[W_YEARS]) / np.nanmin(pb_[W_YEARS])), lab))
    out = {}
    for c in acc:
        out[c] = {}
        for m, vals in acc[c].items():
            lo = min(vals, key=lambda v: v[0]); hi = max(vals, key=lambda v: v[0]); md = float(np.median([v[0] for v in vals]))
            out[c][m] = dict(low=_sig(lo[0]), middle=_sig(md), high=_sig(hi[0]), low_when=lo[1], high_when=hi[1], runs=len(vals),
                             reading=("composite ahead in every paired run" if lo[0] > 1.02 else "Altman's fund ahead in every paired run" if hi[0] < 0.98 else "mixed or within 2 percent"))
    return out
def _yearly(sp, pace, stress=False):
    c = site_one(sp, pace, False, False, "central", stress)[0]
    return {k: {str(YEARS[t]): _sig(c[k][0][0][t]) for t in W_YEARS} for k in ("median_worker", "entry_worker", "displaced_professional", "no_assets", "retiree")}
ST["paired_composite_vs_altman"] = {"note": "Ratio of incomes, the composite design over Altman's American Equity Fund, in paired runs: same growth world, same year, same household, same assumptions about a later Congress, new firms and leakage. Above 1 the composite is ahead. 'middle' is the median of the paired runs.",
    "own_scale": dict({pl_: _pair(SP_OWN["pick"], SP_OWN["altman"], pc_) for pl_, pc_ in SITE_PACES.items()}, fizzle_jobs_go_no_boom=_pair(SP_OWN["pick"], SP_OWN["altman"], "cowen", True)),
    "matched_scale": {pl_: _pair(SP_MATCH["pick"], SP_MATCH["altman"], pc_) for pl_, pc_ in SITE_PACES.items()},
    "own_scale_altman_given_the_same_wage_bridge": dict({pl_: _pair(SP_OWN["pick"], [(d_ + "; with the composite's wage bridge added", dict(sp_, addbridge=SA["BRIDGE_RHO"])) for d_, sp_ in SP_OWN["altman"]], pc_) for pl_, pc_ in SITE_PACES.items()},
        fizzle_jobs_go_no_boom=_pair(SP_OWN["pick"], [(d_ + "; with the composite's wage bridge added", dict(sp_, addbridge=SA["BRIDGE_RHO"])) for d_, sp_ in SP_OWN["altman"]], "cowen", True)),
    "yearly_paths_central_case": {"note": "One run each: the program holds, today's owners keep their share, a middling share escapes the tax. Income as a multiple of the same household's 2025 income.",
        "own_scale": {pl_: dict(composite=_yearly(SP_OWN["pick"][0][1], pc_), altman=_yearly(SP_OWN["altman"][0][1], pc_), no_plan=_yearly(SP_OWN["none"][0][1], pc_)) for pl_, pc_ in SITE_PACES.items()},
        "matched_scale": {pl_: dict(composite=_yearly(SP_MATCH["pick"][0][1], pc_), altman=_yearly(SP_MATCH["altman"][0][1], pc_)) for pl_, pc_ in SITE_PACES.items()}}}

def _accounts(sp, pace, stress=False):
    """Yearly federal accounts in one central run, every line a share of that year's national income."""
    res = _site_run(sp, pace, False, False, "central", stress); wd = res["wd"]; Yw_ = wd["Yw"]
    KIn = np.maximum(Yw_ - wd["W"] - res["take"], 0.0); rev = CP["TAU_LAB"] * wd["W"] + CP["TAU_CAP"] * KIn
    spend = (rev[0] + PRIM_DEF * Yw_[0]) * (1 + CP["SPEND_G"]) ** np.arange(TC)
    out = {}
    for t in W_YEARS:
        out[str(YEARS[t])] = dict(existing_taxes=_sig(rev[t] / Yw_[t]), existing_spending=_sig(spend[t] / Yw_[t]), plan_tax_collected=_sig(res["take"][t] / Yw_[t]),
            checks_paid=_sig((res["eq_cash"][t] + res["eq_vest"][t]) / Yw_[t]), bridge_and_floor_paid=_sig(res["tcost"][t] / Yw_[t]),
            deficit_before_interest=_sig((spend[t] - rev[t] - res["plan_net"][t]) / Yw_[t]), interest_rate_assumed=_sig(max(wd["g"][t], 0.02)), growth_of_national_income=_sig(wd["g"][t]),
            debt_at_start_of_year_over_national_income=_sig(res["debt_gdp"][t]))
    return out
ST["government_accounts"] = {"note": "ASSUMED financing rule, the same for every plan: existing federal taxes are 25 percent of wages and 10 percent of capital income left after the plan's tax; existing spending starts from the 2025 level and grows 2 percent a year in real terms; whatever a plan pays out beyond what it collects is borrowed; the debt carries an interest rate equal to the growth rate of national income, never below 2 percent. No tax rise or spending cut is modeled, in the window or after 2040.",
    "composite": dict({pl_: _accounts(SP_OWN["pick"][0][1], pc_) for pl_, pc_ in SITE_PACES.items()}, fizzle_jobs_go_no_boom=_accounts(SP_OWN["pick"][0][1], "cowen", True)),
    "no_plan": dict({pl_: _accounts(SP_OWN["none"][0][1], pc_) for pl_, pc_ in SITE_PACES.items()}, fizzle_jobs_go_no_boom=_accounts(SP_OWN["none"][0][1], "cowen", True))}

def _wpath(pc_, cap=False):
    w_ = cmp_world(pc_, cap, False)
    return {str(YEARS[t]): dict(growth=_sig(w_["g"][t]), displaced_share_of_2025_workforce=_sig(w_["d"][t]), wage_share_of_income=_sig(w_["W"][t] / w_["Yw"][t])) for t in range(TC)}
ST["world_paths"] = dict({pl_: _wpath(pc_) for pl_, pc_ in SITE_PACES.items()}, explosive_under_the_cap=_wpath("planA", True))
def _gr(pc_, cap, y0, y1): w_ = cmp_world(pc_, cap, False); return rnd((w_["Y"][ix(y1)] / w_["Y"][ix(y0)]) ** (1.0 / (y1 - y0)) - 1, 3)
ST["world_growth_windows"] = {"note": "Average yearly growth of output over two windows. 2032-37 is the window the Plan A authors quote and the one the 'very fast' world was calibrated on; 2030-40 is the window the site quotes for every world.",
    **{pl_: dict(growth_2030_40=_gr(pc_, False, 2030, 2040), growth_2032_37=_gr(pc_, False, 2032, 2037)) for pl_, pc_ in SITE_PACES.items()},
    "explosive_under_the_cap": dict(growth_2030_40=_gr("planA", True, 2030, 2040), growth_2032_37=_gr("planA", True, 2032, 2037)),
    "very_fast_calibration_target_2032_37": 0.215}

# ---------------------------------------------------------------- Astra round: the permit-timing check on the Plan A authors' published explorer, from their numbers only
def _timing_example():
    """One permit bought in 2032, from the authors' saved explorer output alone (data/explorer_planA_dump.json; same arithmetic as
    code/planA_timing_example.py, which prints the full table).  The explorer's permit price counts the surplus of the purchase
    year and the L-1 years after it; its stock is dated January 1, so a unit permitted in year t is in the fleet from t+1."""
    d_ = json.load(open(os.path.join(ROOT, "data", "explorer_planA_dump.json"))); row = {c["year"]: c for c in d_["cost"]}; last = d_["cost"][-1]["year"]
    def disc(t0, y):
        f = 1.0
        for j in range(t0 + 1, y + 1): f /= 1.0 + row[j]["r"]
        return f
    out = {}
    for nm, sk, pk_, dk in (("chip", "surplus_per_chip_yr", "permit_price_ai", "delta_ai"), ("robot", "surplus_per_robot_yr", "permit_price_robot", "delta_robot")):
        L = max(1, round(1.0 / d_["costSideParams"][dk])); t0 = 2032; price = row[t0]["surplusTax"][pk_]; eta = row[t0]["surplusTax"]["auction_efficiency"]
        A = [y for y in range(t0, t0 + L) if y <= last]; B = [y for y in range(t0 + 1, t0 + 1 + L) if y <= last]
        out[f"{nm}_permit_bought_2032"] = dict(life_years=int(L), auction_share=float(eta), permit_price=float(round(price, 0)),
            price_rebuilt_from_their_series=float(round(eta * sum(row[y][sk] * disc(t0, y) for y in A), 0)),
            surplus_counted_in_price_first_year=int(A[0]), surplus_counted_in_price_last_year=int(A[-1]), in_fleet_first_year=int(B[0]), in_fleet_last_year=int(B[-1]),
            surplus_while_in_fleet_undiscounted=float(round(sum(row[y][sk] for y in B), 0)), surplus_while_in_fleet_discounted=float(round(sum(row[y][sk] * disc(t0, y) for y in B), 0)),
            price_over_discounted_surplus_while_in_fleet=rnd(price / sum(row[y][sk] * disc(t0, y) for y in B), 2))
    return out
ST["planA_timing_example"] = dict(note="Every figure is taken or summed from the authors' Economic Growth Explorer output (default Plan A preset), saved 1 December 2026. Dollars per unit. Discounted at the explorer's own interest rate from 2032. A straight cut-off at the end of the unit's life, no residual value.", **_timing_example())

# ---------------------------------------------------------------- READ figures used in the site copy, each checked against the saved source text
_SRC = os.path.join(ROOT, "..", "sources")
_READ = [  # id, value, file (under ../sources), regex that must be found in the saved text
 ("ubs_igp_share_of_gdp", 2.3, "gaps/igp2017_social_prosperity_ubs.txt", r"2\.3\s*%\s+of\s+GDP"),
 ("ubs_igp_total_bn_pounds", 42.16, "gaps/igp2017_social_prosperity_ubs.txt", r"42\.16"),
 ("ubs_coote_percy_share_of_gdp", 4.3, "gaps/gough2020_case_report129.txt", r"4\.3\s+per\s+cent\s+of\s+GDP"),
 ("ubs_coote_share_of_gdp_round", 5, "gaps/coote2020_prime_background_paper.txt", r"around\s+5%\s+of\s+GDP"),
 # Prosperity 2030: the report as published 14 Dec 2026, and the models' projection CSV the authors sent with it
 ("p2030_added_share_y5", 3.13, "prosperity2030/report/llms-full.txt", r"Public spending increases by 3\.13% of GDP"),
 ("p2030_value_ratio", 1.09, "prosperity2030/report/llms-full.txt", r"a ratio of 1\.09"),
 ("p2030_value_ratio_running", 1.11, "prosperity2030/report/llms-full.txt", r"£1\.11 for every £1"),
 ("p2030_service_effect_bn", 74.81, "prosperity2030/report/llms-full.txt", r"for \*\*£74\.81 billion \(2\.3% GDP\)"),
 ("p2030_energy_prog_y5", 0.302, "prosperity2030/p2030_service_shares_release1.csv", r"GB Energy Network\)\",\"Release 1\.0, % of that year's GDP\",0\.0,0\.135,0\.191,0\.246,0\.302"),
 ("p2030_building_y5", 0.197, "prosperity2030/p2030_service_shares_release1.csv", r"hub fit-out\",\"Release 1\.0, % of that year's GDP\",0\.004,0\.213,0\.207,0\.202,0\.197"),
 ("p2030_spending_bn", 102.52, "prosperity2030/report/llms-full.txt", r"against £102\.52 billion for the services"),
 ("p2030_cost_effect_bn", 42.32, "prosperity2030/report/llms-full.txt", r"£42\.32 billion at Y5"),
 ("p2030_tax_take_y5", 4.75, "prosperity2030/report/llms-full.txt", r"tax take\) increases by 4\.75% of GDP"),
 ("p2030_nc_incomes_y5", 3.69, "prosperity2030/report/llms-full.txt", r"3\.69% GDP from National Contributions on incomes"),
 ("p2030_fiscal_space_y5", 1.3, "prosperity2030/report/llms-full.txt", r"fiscal space for national priorities: \*\*1\.3% GDP"),
 ("p2030_nc_top_rate", 49, "prosperity2030/report/llms-full.txt", r"Rates run from 0% at the bottom to 49% at the top"),
 ("p2030_services_only_base_rate", 34.3, "prosperity2030/report/llms-full.txt", r"NC Base and Top rates set to 34\.3% and 48%"),
 ("p2030_whole_bundle_y5", 19.472, "prosperity2030/p2030_service_shares_release1.csv", r"Whole bundle,% of GDP,16\.67,18\.231,18\.638,19\.303,19\.472"),
 ("p2030_uk_existing_share", 16.341, "prosperity2030/p2030_service_shares_release1.csv", r"held at 2025-26 share\",16\.341"),
 ("p2030_care_y5", 0.772, "prosperity2030/p2030_service_shares_release1.csv", r"Added: Care \(Universal Care Service\),\"Release 1\.0, % of that year's GDP\",0\.0,0\.167,0\.285,0\.726,0\.772"),
 ("p2030_added_y2", 1.89, "prosperity2030/p2030_service_shares_release1.csv", r"Added by the programme, total\",\"Release 1\.0, % of GDP\",0\.329,1\.89"),
 ("falc_services_count", 5, "gaps/bastani2019_falc_book.txt", r"only\s+five\s+need\s+be\s+established"),
 ("falc_ubi_budget_share_of_gdp", 6.5, "gaps/bastani2019_falc_book.txt", r"6\.5\s+per\s+cent"),
 ("falc_not_costed", None, "gaps/bastani_ted_transcript_rosetta.txt", r"haven.t\s+costed\s+it"),
 ("deepmind_ubs_durability_mild", 73.0, "gaps/economic-policy-for-agi-ssrn.txt", r"73\.0\s+under\s+mild"),
 ("deepmind_ubs_durability_moderate", 74.0, "gaps/economic-policy-for-agi-ssrn.txt", r"74\.0\s+under\s+moderate"),
 ("deepmind_ubs_durability_transformation", 78.0, "gaps/economic-policy-for-agi-ssrn.txt", r"78\.0\s+under\s+transformation"),
 ("deepmind_ubs_net_approval_points", 55.1, "gaps/economic-policy-for-agi-ssrn.txt", r"\+55\.1\s+percentage\s+points"),
 ("deepmind_ubi_net_approval_points", 7.4, "gaps/economic-policy-for-agi-ssrn.txt", r"\+7\.4\s+percentage\s+points"),
 ("deepmind_sequence_nit", None, "gaps/economic-policy-for-agi-ssrn.txt", r"negative\s+income\s+tax\s+\(NIT\)"),
 ("deepmind_token_taxes_dominated", None, "gaps/economic-policy-for-agi-ssrn.txt", r"are\s+dominated\s+by\s+the\s+previously\s+listed\s+alternatives"),
 ("deepmind_pages", 45, "gaps/wb-ssrn-abstract", r"45\s+Pages"),
 ("cowen_ai_growth_boost_points", 0.5, "gaps/f16-cowen-ai-takeoff-relatively-slow.txt", r"boost\s+economic\s+growth\s+rates\s+by\s+half\s+a\s+percentage\s+point\s+a\s+year"),
 ("job_guarantee_wage_per_hour", 25, "gaps/f01-hres1554-pressley-job-guarantee.txt", r"\$25\s+per\s+hour"),
 ("citizens_equity_low_rate", 6, "gaps/f09-garman-ce-exec-summary.txt", r"6%\s+effective\s+rate"),
 ("citizens_equity_mid_rate", 8, "gaps/f09-garman-ce-exec-summary.txt", r"8%\s+effective\s+rate"),
 ("citizens_equity_high_rate", 10, "gaps/f09-garman-ce-exec-summary.txt", r"10%\s+effective\s+rate"),
 ("citizens_equity_own_payout_low", 700, "gaps/f09-garman-ce-exec-summary.txt", r"\$700\s+annually"),
 ("citizens_equity_own_payout_high", 1556, "gaps/f09-garman-ce-exec-summary.txt", r"\$1,556\s+annually"),
 ("mosaic_floor_shekels_month", 6750, "gaps/f02-mosaic-schreiber-shapira-model.txt", r"6,750"),
 ("mosaic_poverty_line_shekels_month", 3324, "gaps/f02-mosaic-schreiber-shapira-model.txt", r"3,324"),
 ("windfall_clause_top_bracket", 50, "gaps/f05-windfall-clause-report-2020.txt", r"10%\S100%\s+50%"),
 ("anthropic_fund_initial_share", 5, "gaps/f05-anthropic-public-benefit-fund-2026.txt", r"5%\s+of\s+Anthropic.s\s+shares"),
 ("yang_dividend_per_month", 1000, "gaps/f16-yang-freedom-dividend-faq.txt", r"\$1,000\s+per\s+month"),
 ("yang_vat_rate", 10, "gaps/f16-yang-freedom-dividend-faq.txt", r"Value\s+Added\s+Tax\s+of\s+10\s+percent"),
 ("musk_universal_high_income", None, "gaps/f07-musk-x-post-uhi.txt", r"Universal\s+HIGH\s+INCOME"),
 ("schatz_booker_top_rate", 8, "gaps/f01-s5664-future-of-workers-act.txt", r"8\s+percent\s+of\s+so\s+much"),
 ("schatz_booker_wage_topup", 75, "gaps/f01-s5664-future-of-workers-act.txt", r"75\s+percent\s+of\s+the\s+difference"),
 ("kelly_data_tax_dollars", 1.10, "gaps/f03-kelly-s5518-section-by-section.txt", r"\$1\.10"),
 ("kelly_ui_replacement", 75, "gaps/f03-kelly-s5518-section-by-section.txt", r"replacement\s+rate\s+to\s+75\s+percent"),
 ("wyden_ui_replacement", 75, "gaps/f14-wyden-sowa-section-by-section.txt", r"replace\s+75\s+percent"),
 ("nj_compute_tax_rate", 10, "gaps/f03-nj-s4712-ai-compute-tax.txt", r"tax\s+of\s+10\s+percent"),
 ("litan_cost_bn", 60, "gaps/f06-brookings-transition-insurance.txt", r"\$60\s+billion"),
 ("sanders_32_hours", 32, "gaps/f11-s5384-thirty-two-hour-workweek-act.txt", r"32\s+hours"),
 ("byrne_fund_bn_pounds", 100, "gaps/f10-byrne-national-ai-dividend-fund.txt", r"£100\s+billion"),
 ("bores_no_numbers_modest_tax", None, "gaps/f08-bores-ai-dividend-policy.txt", r"modest\s+tax\s+on\s+AI\s+consumption"),
 ("grt_robot_tax_2018", 5.1, "gaps/f03-guerreiro-rebelo-teles-w23806.txt", r"5\.1,\s+2\.2,\s+and\s+0\.6\s+percent"),
 ("sanders_equity_share", 50, "rivals/sanders-s4825-bill.txt", r"50\s+percent\s+of\s+all\s+outstanding\s+equity"),
 ("sanders_payout_rule", 5, "rivals/sanders-s4825-bill.txt", r"5\s+percent\s+of\s+the\s+average\s+market\s+value"),
 ("sanders_own_fund_trillion", 7, "rivals/sanders-summary.txt", r"\$7\s+trillion"),
 ("sanders_own_payment", 1000, "rivals/sanders-summary.txt", r"\$1,000"),
 ("altman_rate", 2.5, "rivals/altman-moores-law.txt", r"2\.5%\s+of\s+their\s+market\s+value"),
 ("altman_own_payment", 13500, "rivals/altman-moores-law.txt", r"\$13,500"),
 ("openai_offer_share", 5, "rivals/cnbc-openai-5pct.txt", r"5%"),
 ("openai_offer_value_bn", 42.6, "rivals/cnbc-openai-5pct.txt", r"\$42\.6\s+billion"),
 ("anthropic_tier1_unemployment", 5, "rivals/anthropic-epf.txt", r"~5%\s+unemployment"),
 ("anthropic_tier2_unemployment", 10, "rivals/anthropic-epf.txt", r"~10%\s+unemployment"),
 ("anthropic_not_ready", None, "rivals/anthropic-epf.txt", r"not\s+yet\s+ready\s+to\s+advocate\s+specific\s+policies"),
 ("casar_token_rate", 2, "rivals/casar-hr10044-bill.txt", r"2\s+percent"),
 ("deepmind_ubc_durability_transformation", 93.5, "rivals/deepmind-essay.txt", r"93\.5"),
 ("authors_odds_avoid_takeover_planA", 72, "comparing-possible-plans.txt", r"72%\s+50%\s+45%\s+40%\s+25%"),
 ("authors_odds_avoid_takeover_planB", 50, "comparing-possible-plans.txt", r"72%\s+50%\s+45%\s+40%\s+25%"),
 ("authors_odds_avoid_takeover_planD", 25, "comparing-possible-plans.txt", r"72%\s+50%\s+45%\s+40%\s+25%"),
 ("authors_odds_planA_happens_low", 3, "comparing-possible-plans.txt", r"Thomas\s+\S\s+Plan\s+A:\s+3%"),
 ("authors_odds_planA_happens_high", 15, "comparing-possible-plans.txt", r"Daniel\s+\S\s+Plan\s+A:\s+15%"), # ---- Astra round (2026-12-06): figures and phrases newly quoted in the copy
 ("sanders_revenue_threshold_musd", 200, "rivals/sanders-s4825-bill.txt", r"exceed\s+\$200,000,000"),
 ("sanders_authorized_not_ordered", None, "rivals/sanders-s4825-bill.txt", r"authorized\s+to\s+be\s+appropriated\s+from\s+the\s+Fund"),
 ("tcherneva_wage_per_hour", 15, "gaps/f01-tcherneva-levy-wp902-2018.txt", r"\$15\s+per\s+hour\s+plus\s+benefits"),
 ("tcherneva_workers_low_m", 11, "gaps/f01-tcherneva-levy-wp902-2018.txt", r"11\s+to\s+16\s+million\s+people"),
 ("tcherneva_workers_high_m", 16, "gaps/f01-tcherneva-levy-wp902-2018.txt", r"11\s+to\s+16\s+million\s+people"),
 ("tcherneva_cost_low", 1.3, "gaps/f01-tcherneva-levy-wp902-2018.txt", r"1\.3\s+percent\s+to\s+2\.4\s+percent\s+of\s+GDP"),
 ("tcherneva_cost_high", 2.4, "gaps/f01-tcherneva-levy-wp902-2018.txt", r"1\.3\s+percent\s+to\s+2\.4\s+percent\s+of\s+GDP"),
 ("job_guarantee_anyone", None, "gaps/f01-hres1554-pressley-job-guarantee.txt", r"anyone\s+who\s+wants\s+to\s+undertake\s+paid\s+work"),
 ("job_guarantee_wage_adjusted", None, "gaps/f01-hres1554-pressley-job-guarantee.txt", r"adjusted\s+on\s+a\s+regular\s+basis\s+to\s+ensure\s+a\s+rising\s+standard\s+of\s+living"),
 ("mosaic_taper", 50, "gaps/f02-mosaic-schreiber-shapira-model.txt", r"tapers\s+at\s+rate\s+\S+\s+=\s+50%"),
 ("igp_allowance_from_pounds", 11500, "gaps/igp2017_social_prosperity_ubs.txt", r"reduced\s+from\s+£11,500\s+to\s+£4,300"),
 ("igp_allowance_to_pounds", 4300, "gaps/igp2017_social_prosperity_ubs.txt", r"reduced\s+from\s+£11,500\s+to\s+£4,300"),
 ("bastani_2023_services_bn_pounds", 170, "gaps/bastani2023_newstatesman_ubs.txt", r"£170bn"),
 ("garman_non_transferable", None, "gaps/f09-garman-ce-article-v3.txt", r"non-transferable,\s+non-alienable"),
 ("garman_account_cannot_be_sold", None, "gaps/f09-garman-ce-monograph.txt", r"cannot\s+be\s+sold,\s+pledged\s+as\s+collateral,\s+or\s+transferred"),
 ("altman_citizens_over_18", 18, "rivals/altman-moores-law.txt", r"citizens\s+over\s+18"),
 ("altman_above_a_valuation", None, "rivals/altman-moores-law.txt", r"above\s+a\s+certain\s+valuation"),
 ("altman_phase_in_gdp", 50, "rivals/altman-moores-law.txt", r"GDP\s+increases\s+by\s+50%"),
 ("planA_growth_2032_37", 90, "economics-of-plan-a.txt", r"roughly\s+90%\s+yearly\s+growth\s+in\s+real\s+output\s+from\s+2032\s+to\s+2037"),
 ("planA_not_a_prediction", None, "../planA.txt", r"recommendation,\s+not\s+a\s+prediction"),
 ("authors_odds_one_author", None, "comparing-possible-plans.txt", r"How\s+the\s+plans\s+compare\s+according\s+to\s+Eli"),
 ("authors_odds_conditional", None, "comparing-possible-plans.txt", r"conditional\s+on\s+the\s+government\s+and/or\s+leading\s+companies\s+attempting"),
 ("openai_offer_not_agreed", None, "rivals/cnbc-openai-5pct.txt", r"not\s+clear\s+whether\s+any\s+of\s+these\s+groups\s+would\s+agree"),
 ("growiec_instrument", None, "rivals/growiec-2609.14750.txt", r"indexed\s+to\s+capital\s+income\s+and\s+financed\s+from\s+capital\s+taxes"),
 ("korinek_lockwood_second_best", None, "rivals/korinek-lockwood-w34873.txt", r"second-best\s+tool\s+for\s+redistribution"),
]
exec(open(os.path.join(ROOT, "code", "round2_read.py")).read())    # round 2: appends to _READ
exec(open(os.path.join(ROOT, "code", "round8_read.py")).read())    # round 8: appends to _READ
exec(open(os.path.join(ROOT, "code", "deflation_read.py")).read())    # appends to _READ
_READ += RANK_READ                                                  # price change, published inequality shares, AI lab pay
# asset mix: what the examples own, and the professional's stated variants, run over the same variants as the main ranges
def _variant_ranges(specs, pace):
    cl = {}
    for design, sp in specs:
        leaks = (None, "low", "central", "high") if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else (None,)
        for decay in (False, True):
            for churn in (False, True):
                for lc in leaks:
                    cls, _ = site_one(dict(sp, _variants=True), pace, decay, churn, lc)
                    for c in ["displaced_professional"] + ["professional_" + k for k in AM["VARIANTS"]]:
                        for path, ex in cls[c]:
                            lab = _vlabel(design, decay, churn, lc, _capped(sp), ex)
                            for m, v in (("in_2035", path[ix(2035)]), ("in_2040", path[-1]), ("worst_year_2028_40", np.nanmin(path[W_YEARS]))):
                                cl.setdefault(c, {}).setdefault(m, []).append((float(v), lab))
    return {c: {m: dict(low=_sig(min(v)[0]), high=_sig(max(v)[0]), low_when=min(v)[1], high_when=max(v)[1]) for m, v in ms.items()} for c, ms in cl.items()}
if ASSET_MIX:
    _a0 = lambda h: float(asset_income(h, np.ones(TC), np.ones(TC))[0])
    ST["asset_mix"] = {"note": "What the example households own (Federal Reserve, Survey of Consumer Finances 2025, summary extract; median net worth times the typical mix of each group) and what each class earns: company shares, funds and business earn the corporate part of capital income after the plan's taxes (and lose to new firms under churn); a home and rental property earn their rental value, which moves with the price of ordinary housing, less land taxes; cash and bonds earn a fixed 1 percent. Income from assets is counted in the household's 2025 income, so every multiple is still against the same household's 2025 income. The professional's two stated variants (nothing saved, as every run before this change; and the same wage at 30 to 39) are reported here, apart from the main range.",
        "source": "https://www.federalreserve.gov/econres/files/scfp2025excel.zip (SCFP2025.csv); wealth-group housing shares: Distributional Financial Accounts, " + str(dfa["date"]),
        "yields_2025": AM["YIELD"], "retirement_accounts_in_company_shares": AM["RET_CORP"],
        "scf_median_net_worth": {"displaced_professional": 1091453, "entry_worker": 13082, "displaced_worker_60k": 142522, "retiree": 194464, "professional_age_30_39": 722800},   # READ SCF 2025 (comments at AM above)
        "holdings": {k: dict(v, income_from_assets_2025=round(_a0(v))) for k, v in (("displaced_professional", AM["HOLD"][PROF]), ("entry_worker", AM["HOLD"][ENTRY]), ("displaced_worker_60k", AM["HOLD"][DISP60]), ("retiree", AM["HOLD"]["retiree"]), ("professional_age_30_39", AM["VARIANTS"]["age_30_39"]))},
        "wealth_group_housing_share_dfa": dict(zip(("bottom_50", "next_40", "next_9", "next_0_9", "top_0_1"), [rnd(float(v), 3) for v in H_SH])), "housing_share_all": rnd(H_AGG, 3),
        "professional_variants": {pk: {pl_: _variant_ranges(SP_OWN[pk], pc_) for pl_, pc_ in SITE_PACES.items()} for pk in ("none", "pick", "altman", "planA")}}
    def _ix_note(pc_):
        r_ = _site_run(SP_OWN["none"][0][1], pc_, False, False, None); ci, li = asset_paths(r_["wd"], r_["take"], r_["zr"], False)
        return {str(y): dict(corporate_income_per_2025_dollar=rnd(float(ci[ix(y)]), 3), land_income_per_2025_dollar=rnd(float(li[ix(y)]), 3), housing_price_per_2025=rnd(housing_price(float(r_["wd"]["Yw"][ix(y)] / r_["wd"]["Yw"][0])), 3), consumer_prices_bottom_half=rnd(float(r_["wd"]["pidx_b"][ix(y)]), 3)) for y in (2030, 2035, 2040)}
    ST["asset_mix"]["class_paths_no_plan_owners_keep"] = {pl_: _ix_note(pc_) for pl_, pc_ in SITE_PACES.items()}

ST["sources_read"] = {}
# The source documents are not shipped (copyright): sources/MANIFEST.json lists them with links and hashes, and `make sources`
# fetches them.  When a saved text is absent, the last verified record in sources/read_checks.json is used unchanged, so
# results.json is the same with or without the documents; with them present, every pattern is searched again here.
_RC_PATH = os.path.join(_SRC, "read_checks.json")
_RC = json.load(open(_RC_PATH))["checks"] if os.path.exists(_RC_PATH) else {}
_N_FALLBACK = 0
for sid, val, fn, pat in _READ:
    _d = os.path.join(_SRC, os.path.dirname(fn))
    cands = [fn] if os.path.exists(os.path.join(_SRC, fn)) else (sorted(os.path.join(os.path.dirname(fn), f) for f in os.listdir(_d) if f.startswith(os.path.basename(fn)) and f.endswith(".txt")) if os.path.isdir(_d) else [])
    if not cands and sid in _RC:
        ST["sources_read"][sid] = {k: v for k, v in _RC[sid].items() if k != "saved_sha256"}; _N_FALLBACK += 1
        continue
    found = False; used = fn
    for c_ in cands:
        txt = open(os.path.join(_SRC, c_), errors="replace").read()
        m_ = _re.search(pat, txt)
        if m_: found = True; used = c_; quote = " ".join(txt[max(0, m_.start() - 80): m_.end() + 80].split()); break
    ST["sources_read"][sid] = dict(value=val, file="sources/" + used, pattern=pat, found_in_saved_text=found, context=(quote if found else None))
ST["sources_read_all_found"] = all(v["found_in_saved_text"] for v in ST["sources_read"].values())
if _N_FALLBACK: print(f"sources: {_N_FALLBACK} of {len(_READ)} quote checks taken from sources/read_checks.json (documents not fetched; run `make sources` to re-check them)", flush=True)

# Round 2 (2026-12-07): the slow-adoption world, the hiring freeze, Plan G and the land and resource tax.  Adds keys under RES["site"]; changes nothing above.
exec(open(os.path.join(ROOT, "code", "round2_arm.py")).read())

# owner's fix (2026-12-08): churn phases in with the automatable share of work (ASSUMED, CHURN_FULL_BETA in compare.py); the share of capital income
# today's holders keep in a churn run, by world and year, and the check that 2025 is 1.0 for every household in every run.
if CHURN_PHASE_IN:      # on since the owner's go (2026-12-08)
  ST["churn_phase_in"] = dict(full_strength_when_automatable_share_reaches=CHURN_FULL_BETA, share_kept_by_todays_holders_at_full_strength=CHURN_KEEP_FULL,
      share_kept_by_todays_holders={pl_: {y: rnd(1 - (1 - CHURN_KEEP_FULL) * float(cmp_world(pc_, False, False)["churn_phase"][ix(y)]), 3) for y in (2025, 2028, 2030, 2032, 2035, 2040)} for pl_, pc_ in SITE_PACES.items()})
  ST["check_2025_is_one"] = dict(runs_checked=_Y2025["runs"], churn_runs_checked=_Y2025["churn_runs"], max_abs_deviation_from_one=_sig(_Y2025["max_abs_deviation"], 2), tolerance=Y2025_TOL, passed=_Y2025["max_abs_deviation"] < Y2025_TOL)

rank_post(ST)
RES["site"] = ST
# task-elasticity sensitivity in the fast worlds: adds site/task_elasticity_sensitivity only
exec(open(os.path.join(ROOT, "code", "sigmaT_arm.py")).read())
# cheaper machine-made goods, scarce goods and credentials: adds site/deflation_sensitivity only (env PLANS_DEFL_ARM=0 skips it)
if os.environ.get("PLANS_DEFL_ARM", "1") == "1": exec(open(os.path.join(ROOT, "code", "deflation_arm.py")).read())
# Jeremy Edwards's long-run claim for Plan G: adds site/georgist_check only
exec(open(os.path.join(ROOT, "code", "georgist_arm.py")).read())
# each plan against doing nothing, run by run: adds site/paired_vs_none only
exec(open(os.path.join(ROOT, "code", "paired_arm.py")).read())
# the home page household finder's band edges: adds site/find_yourself only
exec(open(os.path.join(ROOT, "code", "chooser_arm.py")).read())
exec(open(os.path.join(ROOT, "code", "personal_arm.py")).read())     # the home page's personal finder (adds site/personal_finder only)
exec(open(os.path.join(ROOT, "code", "freeentry_arm.py")).read())    # free entry into the remaining work: what work pays, and the closed-work sweep (adds site/free_entry only)
exec(open(os.path.join(ROOT, "code", "induced_arm.py")).read())     # bottlenecks attract invention: a named variant (adds site/induced_invention only)
exec(open(os.path.join(ROOT, "code", "arc_arm.py")).read())         # Aschenbrenner's arc: a named variant of the explosive world (adds site/aschenbrenner_arc only)
exec(open(os.path.join(ROOT, "code", "svc_arm.py")).read())         # the rich's spending buys human services: a named variant (adds site/human_services only)
exec(open(os.path.join(ROOT, "code", "drift_arm.py")).read())       # wealth drifts to the top as returns rise: a named sensitivity (adds site/wealth_drift only)
exec(open(os.path.join(ROOT, "code", "borrow_arm.py")).read())      # what a plan's borrowing costs : a named sensitivity (adds site/borrowing_costs only)
exec(open(os.path.join(ROOT, "code", "hidden_arm.py")).read())      # hidden machines under a cap (same change, GitHub issue 9): a named variant (adds site/hidden_machines only)
exec(open(os.path.join(ROOT, "code", "runcost_arm.py")).read())     # what building and running the machines costs: a named sensitivity (adds site/machine_costs only)
exec(open(os.path.join(ROOT, "code", "reentry_arm.py")).read())     # how big a pay cut people take when they move into the remaining work: a named sensitivity (adds site/reentry_loss_sensitivity only)
# restore the globals this arm touched, so anything exec'd after it sees the earlier state
RP.clear(); RP.update(_RP_SAVE); ARCH.clear(); ARCH.update(_ARCH_SAVE); CP["Z_MEASURED_BASE"] = _Z_SAVE; _WCACHE.clear(); CONSENSUS = None
