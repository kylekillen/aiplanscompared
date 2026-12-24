# Round 2 arm (7 December 2026).  exec'd at the end of site_arm.py, before RES["site"] is set.
# Two outside pieces treated as early feedback:
#   Matt Clancy, "How fast can a rich country grow?" (New Things Under the Sun, 7 Dec 2026)  -> a fifth growth world
#       ("slow adoption") run to 2060, an end-state variant in which wages do not vanish, and a second way jobs go (hiring freeze);
#   "Plan G" (Progress and Poverty, 7 Dec 2026)  -> Plan A plus a land value tax and natural-resource taxes, as a tested plan,
#       the same tax as a stand-alone instrument and as an added part of the composite and of Altman's fund.
# Adds keys under ST (= RES["site"]).  Changes no earlier number: the three switches it uses in compare.py default to the
# earlier behavior, and the eighth household is an added class.  Every new constant is tagged READ / DERIVED / ASSUMED.
import time as _time
_T0 = _time.time()
def _tick(s): print(f"[round2 {(_time.time() - _T0):6.1f}s] {s}", file=sys.stderr, flush=True)

R2 = dict(
    HORIZON=2060,                    # ASSUMED: the slow-adoption world is run to 2060 (Clancy's adoption takes 20 to 40 years from about 2030)
    ADOPT_START=2030,                # READ FRI "rapid" scenario (capabilities by the end of 2030; Clancy: "quite close to the scenario envisioned in this post")
    TASKS_AUTOMATED_END=0.95,        # READ Clancy: "eventually 95% of today's tasks get fully automated"
    ADOPT_YEARS_LOW=40,              # READ Clancy: a working lifetime, "a 40-year transition"
    ADOPT_YEARS_MID=30,              # DERIVED: midpoint of his "roughly 20-40 years"
    ADOPT_YEARS_HIGH=20,             # READ Clancy: "roughly 20-40 years"
    GROWTH_LOW=0.04, GROWTH_MID=0.06, GROWTH_HIGH=0.08,   # READ Clancy: "4-8% per year"; the middle is DERIVED (midpoint).  Pairing slow adoption with low growth is ASSUMED
    CAREER_YEARS=40,                 # READ Clancy: "the typical career is about 40 years"
    END_SIGMA=0.2,                   # READ Clancy Appendix 3: elasticity of substitution between tasks, "following Jones and Tonetti (2026)"
    END_REABSORBED=0.75,             # READ Clancy: the remaining 5% of tasks are performed by 75% of the freed-up labor
    END_MULTIPLE=32,                 # READ Clancy: GDP per person "about 32 times today's level" (checked below against his formula)
    POST_ADOPTION_MACHINE_GROWTH=1.10,   # ASSUMED: once adoption is complete the machine stock grows at the model's trend rate (his best guess is a slowdown)
    CAP_NET_GROWTH_FACTOR=3.0 / 7.0, # ASSUMED: a cap slows the machine build in the same proportion as in the explosive world (4x a year against 8x: net growth 3/7 as fast).  Plan A's literal 4x-a-year cap would not bind in this world
    LAND_RENT_SHARE_OF_INCOME_2025=0.068,    # READ Plan A authors' explorer: land_exp_share = 0.068 in 2025.  Cross-check DERIVED below from Larson's $23 trillion
    END_ADOPT_YEARS=40,              # READ Clancy: the wash-out takes a working lifetime
    END_MACHINE_GROWTH=1.25,         # ASSUMED: in the end-state variant machines are abundant (his automated tasks have "negligible cost"); results barely move between 1.15 and 3
    RESOURCE_RENT_SHARE_OF_GDP=0.0128,   # READ World Bank, total natural resources rents, United States, 2021: 1.28% of GDP (0.33 to 1.28 over 2018-21)
    LVT_RATE=0.85,                   # ASSUMED: the taxes take 85% of land and resource rents (Plan G says the rents "are captured" and gives no rate)
    LVT_RATE_LOW=0.50,               # ASSUMED: land is under-assessed and half the rent is collected
    LVT_START=2029,                  # ASSUMED: with the treaty (READ Plan G: "a US-China agreement in 2029")
    WORLD_ADULTS_M=5900.0,           # ASSUMED: about 5.9 billion adults in the world
    US_SHARE_OF_WORLD_RENTS=0.25,    # ASSUMED: the United States has a quarter of the world's land and resource rents (about its share of world output)
    LARSON_LAND_VALUE_2009_T=23.0,   # READ Larson (BEA, 2015): land of the lower 48 states worth "approximately $23 trillion in 2009"
    LAND_CAP_RATE=0.045,             # READ Plan A authors' explorer input land_cap_rate = 4.5
)
ST["round2_parameters"] = {k: (rnd(v, 4) if isinstance(v, float) else v) for k, v in R2.items()}

# ---------------------------------------------------------------- the land and resource tax
# round 8: _land_base (the sourced land and resource rent base) now lives in site_arm.py, which every land tax on the site uses.
def _mk_land_hook(rate, t0=None, net_of=0.0, worldwide=False):
    """A tax taking `rate` of land and resource rents, paid out equally to adults.  Round 8: it leaks like every other tax on
    the site (SA['LAND_LEAK']: what assessment rolls miss and what exemptions carve out; land cannot move, so nothing is lost
    abroad).  net_of: another tax already takes this share of the same rent.
    worldwide: Plan G's equal dividend for every adult on Earth; the US adult gets a head-count share of world permit money
    (READ: the US collects 35% of it) and of world land and resource taxes (ASSUMED US share of world rents)."""
    def h(sp, wd, cap, decay, churn, take, eq_cash, eq_vest, aid, tgs, av):
        land, res = _land_base(wd); on = (YRS_C >= (R2["LVT_START"] if t0 is None else t0))
        lt = rate * (land + res) * (1 - net_of) * on * (1 - SA["LAND_LEAK"].get(_LCASE[0], 0.0))
        _zr_add(rate * (1 - net_of) * on * (1 - SA["LAND_LEAK"].get(_LCASE[0], 0.0)))      # asset mix: share of land rent this tax takes
        if worldwide:
            pool = eq_cash + aid
            home = (ADULTS_C / R2["WORLD_ADULTS_M"]) * (pool / M.US_TREATY_SHARE + lt / R2["US_SHARE_OF_WORLD_RENTS"])
            return take + lt, home, eq_vest, pool + lt - home, tgs
        if sp["kind"] == "altman":     # this change (GitHub issue 7): the stake earns only what this tax leaves of company-owned rent, so the two never take more than the whole
            adj = -_STAKE_TH[0] * CP["cZ"] * lt
            return take + lt + adj, eq_cash + lt, eq_vest + adj, aid, tgs
        return take + lt, eq_cash + lt, eq_vest, aid, tgs
    return h

_PG = lambda rate, ww=False: dict(PLANS["planA"], label="Plan G", capped=True, hook=_mk_land_hook(rate, worldwide=ww))
_LT = lambda rate: dict(label="Land value tax and resource taxes, no cap", kind="custom", hook=_mk_land_hook(rate), land_leak=True)
SP_OWN["planG"] = [("Plan A plus taxes taking 85% of land and resource rents; the dividend goes to Americans as in Plan A", _PG(R2["LVT_RATE"])),
                   ("Plan A plus taxes that collect half of land and resource rents; the dividend goes to Americans as in Plan A", _PG(R2["LVT_RATE_LOW"])),
                   ("Plan A plus taxes taking 85% of land and resource rents; an equal dividend for every adult in the world", _PG(R2["LVT_RATE"], True))]
SP_OWN["land_tax"] = [("taxes taking 85% of land and resource rents, no cap and no permits", _LT(R2["LVT_RATE"])),
                      ("taxes that collect half of land and resource rents, no cap and no permits", _LT(R2["LVT_RATE_LOW"]))]
SITE_LABEL["planG"] = "Plan G (Progress and Poverty): Plan A plus a land value tax and resource taxes"
SITE_LABEL["land_tax"] = "A land value tax and resource taxes on their own (the land half of Plan G, no cap)"
# matched scale.  Plan G: the same package scaled down until it pays households what Plan A pays in the reference world.
_pgm = lambda v: dict(_PG(R2["LVT_RATE"]), payout=v)
_v, _ok = _solve(_pgm, 0.05, 1.0)
SP_MATCH["planG"] = [("Plan G's permits and taxes, with the payout scaled to what Plan A pays", _pgm(_v))]
SITE_SIZING["planG"] = dict(resized=True, parameter="share of Plan G's dividend paid out", value_needed=rnd(_v, 4), feasible=_ok,
                            paid_to_households_share_of_GDP_2032_40_in_planA_world=rnd(_spy(_pgm(_v)), 4),
                            reason="Plan G collects everything Plan A collects and more, so the matched version pays out only part of it. The mix of permit money and land money is Plan G's own.")
_v2, _ok2 = _solve(_LT, 0.01, 1.0)
SP_MATCH["land_tax"] = [("the rate needed to pay what Plan A pays, from 2029" if _ok2 else "all land and resource rents taken (still short of what Plan A pays in the explosive world)", _LT(_v2))]
SITE_SIZING["land_tax"] = dict(resized=True, parameter="share of land and resource rents taken", value_needed=rnd(_v2, 4), feasible=_ok2,
                               paid_to_households_share_of_GDP_2032_40_in_planA_world=rnd(_spy(_LT(_v2)), 4))
ST["matched_scale"]["sizing"]["planG"] = SITE_SIZING["planG"]; ST["matched_scale"]["sizing"]["land_tax"] = SITE_SIZING["land_tax"]
ST["plan_labels"] = SITE_LABEL
for pk in ("planG", "land_tax"):
    ST["outcomes"][pk] = {"own_scale": {pl_: site_cell(SP_OWN[pk], pc_) for pl_, pc_ in SITE_PACES.items()},
                          "matched_scale": {pl_: site_cell(SP_MATCH[pk], pc_) for pl_, pc_ in SITE_PACES.items()}}
    ST["fizzle_jobs_go_no_boom"][pk] = site_cell(SP_OWN[pk], "cowen", stress=True)
    ST["effective_rate_used_for_leakage"][pk] = {d: rnd(_rate(sp), 4) for d, sp in SP_OWN[pk]}
ST["conventions"]["capped_plans"] = [k for k, v in SP_OWN.items() if _capped(v[0][1])]
_tick("plan G and land tax in the four worlds")

# ---------------------------------------------------------------- generalized cell (any years, several paces folded into one range)
_R2_PLKEYS_LONG = ("paid_to_households_share_of_GDP_2032_40", "collected_share_of_GDP_2032_40", "targeted_aid_share_of_GDP_2032_40", "all_payments_share_of_GDP_2032_40", "example_job_loss_year")
def r2_cell(specs, paces, years=(2035, 2040), wins=((2028, 2040),), stress=False, plkeys=None, lean=()):
    """site_cell, generalized: several paces folded into one range (each named in the label), any reporting years, any
    worst-year windows.  lean: paces run only in the central variants (program holds or is cut; owners keep; no or middling leak)."""
    cl = {c: {} for c in SITE_CLASSES}; pls = {}; n = 0
    for pace, plab in paces:
        for design, sp in specs:
            taxed = (_rate(sp) > 0 or _capped(sp) or bool(sp.get("land_leak")))
            leaks = ((None, "low", "central", "high") if taxed else (None,)) if pace not in lean else (("central",) if taxed else (None,))
            for decay in ((False,) if stress else (False, True)):
                for churn in ((False, True) if pace not in lean else (False,)):
                    for lc in leaks:
                        cls, pl = site_one(sp, pace, decay, churn, lc, stress); n += 1
                        for c in SITE_CLASSES:
                            for path, ex in cls[c]:
                                lab = _vlabel(design, decay, churn, lc, _capped(sp), ex) + (("; " + plab) if plab else "")
                                for y in years: cl[c].setdefault(f"in_{y}", []).append((float(path[ix(y)]), lab))
                                for a_, b_ in wins:
                                    idx = [ix(y) for y in range(a_, b_ + 1)]; wy = idx[int(np.nanargmin(path[idx]))]
                                    cl[c].setdefault(f"worst_year_{a_}_{str(b_)[2:]}", []).append((float(path[wy]), lab, YEARS[wy]))
                        lab = _vlabel(design, decay, churn, lc, _capped(sp)) + (("; " + plab) if plab else "")
                        for k, v in pl.items():
                            if plkeys is None or k in plkeys: pls.setdefault(k, []).append((v, lab))
    out = {"variants_run": n, "classes": {}, "plan": {}}
    for c in SITE_CLASSES:
        out["classes"][c] = {}
        for m, vals in cl[c].items():
            lo = min(vals, key=lambda v: v[0]); hi = max(vals, key=lambda v: v[0])
            d = dict(low=_sig(lo[0]), high=_sig(hi[0]), low_when=lo[1], high_when=hi[1])
            if m.startswith("worst_year"): d["low_year"] = lo[2]; d["high_year"] = hi[2]
            out["classes"][c][m] = d
    for k, vals in pls.items():
        nn = [v for v in vals if v[0] is not None]
        if not nn: out["plan"][k] = dict(low=None, high=None, low_when="never", high_when="never"); continue
        lo = min(nn, key=lambda v: v[0]); hi = max(nn, key=lambda v: v[0]); isint = isinstance(lo[0], int)
        out["plan"][k] = dict(low=(lo[0] if isint else _sig(lo[0])), high=(hi[0] if isint else _sig(hi[0])), low_when=lo[1], high_when=hi[1])
    return out

def r2_pair(specsA, specsB, pace, years, win, nameB="Altman's fund: ", stress=False, classes=None):
    """_pair, generalized to any years: ratio of incomes, A over B, in paired runs."""
    cs = classes or (SITE_CLASSES[:5] + ("never_hired",)); acc = {c: {} for c in cs}; widx = [ix(y) for y in range(win[0], win[1] + 1)]
    for decay in ((False,) if stress else (False, True)):
        for churn in (False, True):
            for lc in (None, "low", "central", "high"):
                for dA, spA in specsA:
                    cA = site_one(spA, pace, decay, churn, lc, stress)[0]
                    for dB, spB in specsB:
                        if not decay and (spB.get("decay_stops_levy") or spB.get("vest_cut")): continue
                        cB = site_one(spB, pace, decay, churn, lc, stress)[0]
                        lab = _vlabel(nameB + dB, decay, churn, lc, False)
                        for c in cs:
                            pa, pb_ = cA[c][0][0], cB[c][0][0]
                            for y in years: acc[c].setdefault(f"in_{y}", []).append((float(pa[ix(y)] / pb_[ix(y)]), lab))
                            acc[c].setdefault(f"worst_year_{win[0]}_{str(win[1])[2:]}", []).append((float(np.nanmin(pa[widx]) / np.nanmin(pb_[widx])), lab))
    out = {}
    for c in cs:
        out[c] = {}
        for m, vals in acc[c].items():
            lo = min(vals, key=lambda v: v[0]); hi = max(vals, key=lambda v: v[0]); md = float(np.median([v[0] for v in vals]))
            out[c][m] = dict(low=_sig(lo[0]), middle=_sig(md), high=_sig(hi[0]), low_when=lo[1], high_when=hi[1], runs=len(vals),
                             reading=("first ahead in every paired run" if lo[0] > 1.02 else "second ahead in every paired run" if hi[0] < 0.98 else "mixed or within 2 percent"))
    return out

# ---------------------------------------------------------------- E. the land tax beside the two front-runners, in the four worlds
_ALT0 = SP_OWN["altman"][0][1]; _PICK = SP_OWN["pick"][0][1]
_Z0 = float(_base["wd"]["Zi"][0] / _base["wd"]["Yw"][0])      # the model's fixed-factor share of income in 2025
ST["land_base_note"] = dict(model_fixed_factor_share_of_income_2025=rnd(_Z0, 4), measured_fixed_factor_share=0.125, measured_fixed_factor_share_percent=12.5, sourced_land_rent_share=R2["LAND_RENT_SHARE_OF_INCOME_2025"], sourced_resource_rent_share=R2["RESOURCE_RENT_SHARE_OF_GDP"],
    altman_land_levy_base_share_of_income_2025_as_run_before_round_8=rnd(0.068 / 0.125 * _Z0, 4), altman_land_levy_base_share_of_income_2025_now=rnd(float((0.068 / 0.125) * _base["wd"]["Zt"][0] / _base["wd"]["Yw"][0]), 4),
    taxable_fixed_factor_share_of_income_2025_now=rnd(float(_base["wd"]["Zt"][0] / _base["wd"]["Yw"][0]), 4),
    note="Found in round 2, corrected in round 8. From section 13 until round 8 every tax on the fixed factor (Altman's land levy, his share levy, the composite's tax on capital income) was run on the model's calibrated fixed-factor income, about 21 percent of income in 2025, against a measured 12.5 percent (land 6.8, energy 5.7). The site's main runs now let a tax reach only the measured part in every world.")
_NOLAND = [("25% of capital income from 2029, no land part", dict(_PICK, hook=None))]
_PICK_LOW = [("25% of capital income, and 2.5% of the value of land and resources a year (Altman's rate), from 2029", dict(_PICK, hook=_mk_land_part(SA["LAND_PART_RATE_LOW"])))]
_PICK_HIGH = [("25% of capital income and 85% of land and resource rents, from 2029", dict(_PICK, hook=_mk_land_part(SA["LAND_PART_RATE_HIGH"])))]
_LANDSPECS = {
    "altman_as_published": [("2.5% a year in shares and on land", _ALT0)],
    "altman_without_land_levy": [("2.5% a year in shares, no land levy", dict(_ALT0, no_land=True))],
    "altman_with_full_land_tax": [("2.5% a year in shares, his land levy replaced by taxes taking 85% of land and resource rents", dict(_ALT0, no_land=True, hook=_mk_land_hook(R2["LVT_RATE"], t0=2028)))],
    "composite": SP_OWN["pick"],
    "composite_without_land_part": _NOLAND,
    "composite_land_part_low_rate": _PICK_LOW,
    "composite_land_part_high_rate": _PICK_HIGH,
    "land_tax_alone": SP_OWN["land_tax"][:1],
}
def _landshare(sp, pace, stress=False):
    """Central run: what share of the plan's payout to households is land (and resource) money, and the tax take as a share of income."""
    r_ = _site_run(sp, pace, False, False, "central", stress); wd = r_["wd"]; land, res = _land_base(wd)
    out = {}
    for y in (2030, 2035, 2040):
        t = ix(y); paid = r_["eq_cash"][t] + r_["eq_vest"][t]
        out[str(y)] = dict(paid_to_households_share_of_income=_sig(paid / wd["Yw"][t]), cash_part_share_of_payout=_sig(r_["eq_cash"][t] / paid) if paid > 0 else None,
                           land_and_resource_rent_share_of_income=_sig((land[t] + res[t]) / wd["Yw"][t]), all_fixed_factor_share_of_income=_sig(wd["Zi"][t] / wd["Yw"][t]))
    return out
ST["land_tax"] = {"note": "The land half of Plan G run without Plan A, beside each front-runner, and the composite with and without its own land part (round 8). Same variants as every other cell. 'cash_part_share_of_payout' for Altman's fund is his land levy's share of what the fund pays (the rest is company shares).",
    "outcomes": {k: dict({pl_: site_cell(v, pc_) for pl_, pc_ in SITE_PACES.items()}, fizzle_jobs_go_no_boom=site_cell(v, "cowen", stress=True)) for k, v in _LANDSPECS.items()},
    "base_and_shares_central_case": {k: {pl_: _landshare(v[0][1], pc_) for pl_, pc_ in SITE_PACES.items()} for k, v in _LANDSPECS.items()},
    "paired_composite_vs_altman_without_land_levy": dict({pl_: _pair(SP_OWN["pick"], [(d_ + "; no land levy", dict(sp_, no_land=True)) for d_, sp_ in SP_OWN["altman"]], pc_) for pl_, pc_ in SITE_PACES.items()}),
    "paired_composite_without_land_part_vs_altman": dict({pl_: _pair(_NOLAND, SP_OWN["altman"], pc_) for pl_, pc_ in SITE_PACES.items()}),
    "paired_composite_without_land_part_vs_altman_without_land_levy": dict({pl_: _pair(_NOLAND, [(d_ + "; no land levy", dict(sp_, no_land=True)) for d_, sp_ in SP_OWN["altman"]], pc_) for pl_, pc_ in SITE_PACES.items()}),
    "paired_land_tax_alone_vs_composite_without_land_part": dict({pl_: r2_pair(SP_OWN["land_tax"][:1], _NOLAND, pc_, (2030, 2035, 2040), (2028, 2040), nameB="the composite without its land part: ") for pl_, pc_ in SITE_PACES.items()}),
    "paired_land_tax_alone_vs_composite": dict({pl_: r2_pair(SP_OWN["land_tax"][:1], SP_OWN["pick"], pc_, (2030, 2035, 2040), (2028, 2040), nameB="the composite design: ") for pl_, pc_ in SITE_PACES.items()}),
    "paired_land_tax_alone_vs_composite_matched_scale": dict({pl_: r2_pair(SP_MATCH["land_tax"], SP_MATCH["pick"], pc_, (2030, 2035, 2040), (2028, 2040), nameB="the composite design: ") for pl_, pc_ in SITE_PACES.items()}),
    "paired_land_tax_alone_vs_altman": dict({pl_: r2_pair(SP_OWN["land_tax"][:1], SP_OWN["altman"], pc_, (2030, 2035, 2040), (2028, 2040)) for pl_, pc_ in SITE_PACES.items()}),
}
# ---- round 8: what the land part does to the composite (with against without, in paired runs), at three rates
def _lp_facts(pace):
    """Central run: what the composite collects and pays with and without its land part, as shares of national income."""
    w_ = _site_run(_PICK, pace, False, False, "central"); n_ = _site_run(_NOLAND[0][1], pace, False, False, "central"); wd = w_["wd"]; land, res = _land_base(wd); out = {}
    for y in ((2030, 2035, 2040) if len(YEARS) <= 16 else (2035, 2040, 2050, 2060)):
        t = ix(y); pw = w_["eq_cash"][t] + w_["eq_vest"][t]; pn = n_["eq_cash"][t] + n_["eq_vest"][t]
        out[str(y)] = dict(check_with_land_part_share_of_income=_sig(pw / wd["Yw"][t]), check_without_land_part_share_of_income=_sig(pn / n_["wd"]["Yw"][t]),
                           land_part_adds_to_check=_sig(pw / pn - 1) if pn > 0 else None, land_and_resource_rent_share_of_income=_sig((land[t] + res[t]) / wd["Yw"][t]),
                           land_part_net_revenue_share_of_income=_sig(float((w_["take"][t] - n_["take"][t]) / wd["Yw"][t])))
    return out
_LPV = {"with_land_part": SP_OWN["pick"], "without_land_part": _NOLAND, "land_part_low_rate": _PICK_LOW, "land_part_high_rate": _PICK_HIGH}
ST["composite_land_part"] = {"note": "Round 8. The composite with its land and resource part (half the rent; the capital-income tax then falls on what is left), without it, and at a low rate (Altman's 2.5 percent of value a year) and a high rate (85 percent of the rent). 'paired' is the ratio of incomes, first over second, in paired runs: same world, year, household, and the same assumptions about a later Congress, new firms and leakage.",
    "rates": dict(central=SA["LAND_PART_RATE"], high=SA["LAND_PART_RATE_HIGH"], low_share_of_rent_at_4_percent_yield=rnd(SA["ALTMAN_LAND_RATE"] / (0.04 + SA["ALTMAN_LAND_RATE"]), 3),
                  low_share_of_rent_central_case={pl_: {str(y): _sig(float(_land_rate("altman", _site_run(_PICK, pc_, False, False, "central")["wd"])[ix(y)])) for y in (2030, 2035, 2040)} for pl_, pc_ in SITE_PACES.items()},
                  over_assessment_at_which_tax_exceeds_rent=dict(central=rnd(1 / SA["LAND_PART_RATE"] - 1, 3), high=rnd(1 / SA["LAND_PART_RATE_HIGH"] - 1, 3))),
    "leakage": dict(share_of_land_and_resource_tax_not_collected=SA["LAND_LEAK"], assessment_shortfall=SA["LAND_ASSESS_SHORTFALL"], exemptions=dict(low=LV["capture"]["low"], central=LV["capture"]["central"], high=LV["capture"]["high"]),
                    capital_tax_share_not_collected_at_25_percent={c: rnd(site_levy_leak(SA["PICK_RATE"], c, SA["LEVY_REGIME_NO_TREATY"]), 3) for c in ("low", "central", "high")}),
    "outcomes": {k: dict({pl_: site_cell(v, pc_) for pl_, pc_ in SITE_PACES.items()}, fizzle_jobs_go_no_boom=site_cell(v, "cowen", stress=True)) for k, v in _LPV.items() if k != "with_land_part"},
    "paired_with_over_without": dict({pl_: r2_pair(SP_OWN["pick"], _NOLAND, pc_, (2030, 2035, 2040), (2028, 2040), nameB="the composite without its land part: ") for pl_, pc_ in SITE_PACES.items()},
                                     fizzle_jobs_go_no_boom=r2_pair(SP_OWN["pick"], _NOLAND, "cowen", (2030, 2035, 2040), (2028, 2040), nameB="the composite without its land part: ", stress=True)),
    "paired_low_rate_over_without": {pl_: r2_pair(_PICK_LOW, _NOLAND, pc_, (2030, 2035, 2040), (2028, 2040), nameB="the composite without its land part: ") for pl_, pc_ in SITE_PACES.items()},
    "paired_high_rate_over_without": {pl_: r2_pair(_PICK_HIGH, _NOLAND, pc_, (2030, 2035, 2040), (2028, 2040), nameB="the composite without its land part: ") for pl_, pc_ in SITE_PACES.items()},
    "paired_low_rate_vs_altman": {pl_: _pair(_PICK_LOW, SP_OWN["altman"], pc_) for pl_, pc_ in SITE_PACES.items()},
    "paired_high_rate_vs_altman": {pl_: _pair(_PICK_HIGH, SP_OWN["altman"], pc_) for pl_, pc_ in SITE_PACES.items()},
    "central_case_shares": {pl_: _lp_facts(pc_) for pl_, pc_ in SITE_PACES.items()},
}
# ---- round 8: the two front-runners as they ran before the correction (the calibrated base), so that the corrections page can show before and after from one file
def _before(fn):
    global CONSENSUS
    CP["Z_MEASURED_BASE"] = _Z_SAVE; _WCACHE.clear(); CONSENSUS = None
    try: return fn()
    finally: CP["Z_MEASURED_BASE"] = "all"; _WCACHE.clear(); CONSENSUS = None
_ALTLS = [(d_ + "; land levy on the sourced land base", dict(sp_, land_scale=0.125 / _Z0)) for d_, sp_ in SP_OWN["altman"]]
ST["land_correction"] = {"note": "Round 8. 'before' is the model as it ran until 7 December 2026: every tax on the fixed factor falls on the calibrated base (about 21 percent of income in 2025). 'after' is the main run now: the measured base (12.5 percent). The composite here is WITHOUT its land part on both sides, so that the only change is the correction.",
    "before": _before(lambda: dict(composite_without_land_part={pl_: site_cell(_NOLAND, pc_) for pl_, pc_ in SITE_PACES.items()}, altman={pl_: site_cell(SP_OWN["altman"], pc_) for pl_, pc_ in SITE_PACES.items()},
                                   paired_composite_without_land_part_vs_altman={pl_: _pair(_NOLAND, SP_OWN["altman"], pc_) for pl_, pc_ in SITE_PACES.items()},
                                   paired_composite_without_land_part_vs_altman_land_levy_only_corrected={pl_: _pair(_NOLAND, _ALTLS, pc_) for pl_, pc_ in SITE_PACES.items()})),
    "after": dict(composite_without_land_part={pl_: ST["composite_land_part"]["outcomes"]["without_land_part"][pl_] for pl_ in SITE_PACES}, altman={pl_: ST["outcomes"]["altman"]["own_scale"][pl_] for pl_ in SITE_PACES},
                  paired_composite_without_land_part_vs_altman=ST["land_tax"]["paired_composite_without_land_part_vs_altman"])}
_tick("land tax beside the front-runners")

# ---------------------------------------------------------------- D(ii, iii). Plan G's mechanism and its revenue claim, in our model
def _spend_shares(wd, t, bud="b50"):
    """Share of a dollar of spending that goes to housing and to positional goods at the model's prices in year t (the same
    budget shares, prices and elasticity as the price index in compare.py)."""
    m = wd["Yw"][t] / wd["Yw"][0]; pr = np.array([float(wd["pg"][t]), float(wd["ps"][t]), 7.0 ** min(1.0, math.log(max(m, 1.0001)) / math.log(15.6)), max(m, 1e-6)])     # goods and services prices from compare.price_block (1.0 unless the deflation sensitivity is on)
    w_ = _budget(bud) * pr ** 0.5; w_ = w_ / w_.sum()
    return float(w_[2]), float(w_[3])
def _mech(pace, cap):
    a_ = _site_run(SP_OWN["planA"][0][1] if cap else SP_OWN["none"][0][1], pace, False, False, None); g_ = _site_run(SP_OWN["planG" if cap else "land_tax"][0][1], pace, False, False, None)
    wd = a_["wd"]; land, res = _land_base(wd); out = {}
    for y in (2030, 2035, 2040):
        t = ix(y); h_, p_ = _spend_shares(wd, t); hm, pm = _spend_shares(wd, t, "mid40")
        out[str(y)] = dict(housing_share_of_spending_bottom_half=_sig(h_), positional_share_of_spending_bottom_half=_sig(p_), housing_share_of_spending_middle=_sig(hm),
                           land_rent_share_of_income=_sig(land[t] / wd["Yw"][t]), resource_rent_share_of_income=_sig(res[t] / wd["Yw"][t]), all_fixed_factor_share_of_income=_sig(wd["Zi"][t] / wd["Yw"][t]),
                           dividend_per_adult_without_land_tax=_sig(a_["eq_pa"][t]), dividend_per_adult_with_land_tax=_sig(g_["eq_pa"][t]),
                           land_tax_adds_to_dividend=(_sig(g_["eq_pa"][t] / a_["eq_pa"][t] - 1) if a_["eq_pa"][t] > 0 else None),
                           rent_left_with_owners_share_of_income_without=_sig((land[t] + res[t]) / wd["Yw"][t]), rent_left_with_owners_share_of_income_with=_sig((1 - R2["LVT_RATE"]) * (land[t] + res[t]) / wd["Yw"][t]))
    return out
ST["planG_mechanism"] = {"note": "Two readings of 'how much of a dividend dollar goes to land'. Spending side: the share of a household's spending that goes to housing and to positional goods at the model's prices (scarce things whose prices rise with income). Income side: land and resource rents as a share of national income. The model does not link the two: rents come from production, not from what households bid. Central run, nothing escapes.",
    "under_plan_A_cap": {pl_: _mech(pc_, True) for pl_, pc_ in SITE_PACES.items()}, "no_cap": {pl_: _mech(pc_, False) for pl_, pc_ in SITE_PACES.items()}}
# the authors' own figures (their explorer output and inputs; the text figures are in sources_read)
_ex = json.load(open(os.path.join(ROOT, "data", "explorer_planA_dump.json")))
ST["planG_claim_check"] = dict(note="Plan G says Plan A's simulation sends 30 cents of each dividend dollar to land on default settings and 50 cents in the authors' rough model. In the authors' saved explorer output the land share of spending is the series below; 0.3 is an input to their what-can-the-median-person-afford display (15% urban land plus 15% rural land), and 50% is the 'very rough model' in their economics supplement.",
    authors_explorer_land_share_of_spending={str(r_["year"]): rnd(r_["land_exp_share"], 4) for r_ in _ex["us"] if r_["year"] in (2025, 2030, 2035, 2040)},
    authors_consumer_basket_land_input=float(_ex["inputs"]["cb_land_share"]), authors_land_cap_rate_input=float(_ex["inputs"]["land_cap_rate"]),
    land_rent_check=dict(larson_land_value_2009_T=R2["LARSON_LAND_VALUE_2009_T"], rent_at_authors_cap_rate_T=rnd(R2["LARSON_LAND_VALUE_2009_T"] * R2["LAND_CAP_RATE"], 3),
                         note="DERIVED: $23 trillion of land at a 4.5% yield is about $1.0 trillion a year of rent in 2009, in an economy of about $14 trillion (the 2009 GDP figure is from memory, ASSUMED): about 7%, against the 6.8% used."))
def _revpath(sp, pace, decay):
    r_ = _site_run(sp, pace, decay, False, None); return r_["take"] / r_["wd"]["Yw"]
def _steady(pace):
    out = {}
    for nm, sp in (("planA", SP_OWN["planA"][0][1]), ("planG", SP_OWN["planG"][0][1])):
        for dn, dc in (("cap_holds", False), ("cap_undone_2036", True)):
            p_ = _revpath(sp, pace, dc)
            out[f"{nm}|{dn}"] = dict({str(y): _sig(p_[ix(y)]) for y in (2032, 2034, 2035, 2036, 2038, 2040)}, average_2036_40_over_2035=_sig(float(np.mean(p_[ix(2036):ix(2040) + 1]) / p_[ix(2035)])) if p_[ix(2035)] > 0 else None)
    return out
ST["planG_revenue_steadiness"] = {"note": "Public revenue from the plan (permits, and for Plan G the land and resource taxes) as a share of national income, by year, with the cap holding and with the cap undone in 2036 (the decay case every capped plan is run in). Central run, nothing escapes.",
    **{pl_: _steady(pc_) for pl_, pc_ in SITE_PACES.items()}}
_tick("plan G mechanism and revenue")

# ---------------------------------------------------------------- B (fast-world sensitivity). hiring freeze on the 2040 horizon
def _attrition(b):
    """Hiring freeze: firms stop hiring for automatable work and lay nobody off, so jobs can go no faster than people retire.
    READ Clancy: a 40-year career.  ASSUMED: the freeze starts in 2028 in the worlds that end in 2040, and in ADOPT_START in the
    slow-adoption world; the jobless share is the lower of the model's own job-loss path and what retirement allows."""
    start = R2["ADOPT_START"] if len(YEARS) > 16 else 2028
    return np.minimum(displaced_share(b), np.maximum(YRS_C - start, 0) / R2["CAREER_YEARS"])
PACE_C["middle_freeze"] = dict(pace=PACE_C["middle"]["pace"], p={}, d=_attrition)
RP["NO_HISTORY"] = True
ST["hiring_freeze"] = {"note": "A second way jobs go. Firms stop hiring for automatable work and lay nobody off; people age out over a 40-year career; the people without work are entrants who were never hired and have no wage history. The two 'loses the job' examples keep their jobs here. Same variants as every other cell.",
    "fast": {pk: r2_cell(SP_OWN[pk], [("middle_freeze", "")]) for pk in SP_OWN}}
ST["hiring_freeze"]["fast_world_facts"] = dict(jobless_share_2035=rnd(cmp_world("middle_freeze", False, False)["d"][ix(2035)], 3), jobless_share_2040=rnd(cmp_world("middle_freeze", False, False)["d"][-1], 3),
    jobless_share_2040_when_firms_lay_off=rnd(cmp_world("middle", False, False)["d"][-1], 3))
RP.pop("NO_HISTORY")
_tick("hiring freeze, fast world")

# ---------------------------------------------------------------- A. the slow-adoption world, on a horizon to 2060
_H16 = dict(YEARS=YEARS, W_YEARS=W_YEARS, W32_=W32_, DIV=M.DIV_SHARE, AID=M.AID_SHARE)
def _horizon(last):
    """Switch every year-indexed global between the 2025-2040 horizon and a longer one.  The other four worlds are NOT rerun on
    the long horizon: their machine paths were calibrated on 2032-37 and would compound at the same rate for twenty more years."""
    global YEARS, YRS_C, TC, W_YEARS, W32_, ix, CONSENSUS
    YEARS = list(range(2025, last + 1)); M.YEARS = YEARS; YRS_C = np.array(YEARS); TC = len(YEARS); ix = YEARS.index
    W_YEARS = [ix(y) for y in range(2028, 2041)]; W32_ = [ix(y) for y in range(2032, 2041)]      # the 2028-40 window keeps its meaning on the long horizon
    hold = lambda a: np.append(a[:16], np.full(TC - 16, a[15]))      # ASSUMED: Plan A's dividend and aid shares stay at their 2040 values
    M.DIV_SHARE = hold(_H16["DIV"]); M.AID_SHARE = hold(_H16["AID"])
    CONSENSUS = None; _WCACHE.clear(); _GDPN.clear()

def _slow_paths(T, g, capf=None):
    def f():
        s = R2["ADOPT_START"]
        b = np.array([0.05 + (R2["TASKS_AUTOMATED_END"] - 0.05) * min(max((y - s) / T, 0.0), 1.0) for y in YEARS])   # adoption in use: a straight line from today's 5% to 95% over T years (ASSUMED shape)
        gu = np.array([R2["POST_ADOPTION_MACHINE_GROWTH"] if (y < s or y >= s + T) else g for y in YEARS])
        gc = np.where(YRS_C < 2032, gu, 1 + (gu - 1) * R2["CAP_NET_GROWTH_FACTOR"])
        return b, gu, gc
    return f
def _slow_growth(T, g, p, y1):
    b, gu, _ = _slow_paths(T, g)(); o = M.run_growth(b, gu, p); s = R2["ADOPT_START"]
    return (o["Y"][ix(y1)] / o["Y"][ix(s)]) ** (1.0 / (y1 - s)) - 1
def _slow_cal(T, target, p):
    """DERIVED: the machine-stock growth rate during adoption that makes output per person grow at `target` a year on average
    from ADOPT_START to the end of adoption (or 2060 if that is later).  The model has a fixed population, so output growth is per person."""
    y1 = min(R2["ADOPT_START"] + T, R2["HORIZON"]); f_ = lambda g: _slow_growth(T, g, p, y1) - target
    lo, hi = 1.0, 6.0
    if f_(hi) < 0: return hi, False, float(f_(hi) + target)
    if f_(lo) > 0: return lo, False, float(f_(lo) + target)
    g = float(_bq(f_, lo, hi, xtol=1e-6)); return g, True, float(f_(g) + target)

_horizon(R2["HORIZON"])
_SLOW = {}
for nm, T, tg_, p_ in (("low", R2["ADOPT_YEARS_LOW"], R2["GROWTH_LOW"], {}), ("mid", R2["ADOPT_YEARS_MID"], R2["GROWTH_MID"], {}), ("high", R2["ADOPT_YEARS_HIGH"], R2["GROWTH_HIGH"], {}),
                       ("end_state", R2["END_ADOPT_YEARS"], None, {"sigma_T": R2["END_SIGMA"]})):
    if tg_ is None: g_ = R2["END_MACHINE_GROWTH"]; ok_ = True; got_ = float(_slow_growth(T, g_, p_, R2["HORIZON"]))     # not calibrated: growth is what the model gives
    else: g_, ok_, got_ = _slow_cal(T, tg_, p_)
    _SLOW[nm] = dict(T=T, target=tg_, g=g_, ok=ok_, got=got_, p=p_)
    PACE_C["slow_" + nm] = dict(pace=None, p=dict(p_), paths=_slow_paths(T, g_))
    PACE_C["slow_" + nm + "_freeze"] = dict(pace=None, p=dict(p_), paths=_slow_paths(T, g_), d=_attrition)
# end state: a quarter of the freed labor is not reabsorbed (READ: 75% is), so the jobless share is a quarter of the automated share
PACE_C["slow_end_state"]["d"] = lambda b: (1 - R2["END_REABSORBED"]) * np.maximum(b - 0.05, 0.0)
PACE_C["slow_end_state"]["no_entry"] = True     # free entry: his share left without work stays out (compare.work_pay)
_f = R2["TASKS_AUTOMATED_END"]; _r = R2["END_REABSORBED"]; _rho = (R2["END_SIGMA"] - 1) / R2["END_SIGMA"]
SLOW_PACES = [("slow_low", "slow path (4 percent a year, adoption over 40 years)"), ("slow_mid", "middle path (6 percent a year, adoption over 30 years)"), ("slow_high", "high path (8 percent a year, adoption over 20 years)")]
SLOW_YEARS = (2035, 2040, 2050, 2060); SLOW_WINS = ((2028, 2040), (2028, 2060))
def _slow_facts(pn, cap=False):
    w_ = cmp_world(pn, cap, False); Y = w_["Y"]; gr = lambda a, b: rnd((Y[ix(b)] / Y[ix(a)]) ** (1.0 / (b - a)) - 1, 4)
    return dict(growth_2030_40=gr(2030, 2040), growth_2030_50=gr(2030, 2050), growth_2030_60=gr(2030, 2060), growth_2050_60=gr(2050, 2060), output_2060_over_2025=rnd(Y[-1] / Y[0], 2), output_2040_over_2025=rnd(Y[ix(2040)] / Y[0], 2),
                tasks_automated_in_use={str(y): rnd(w_["beta"][ix(y)], 3) for y in SLOW_YEARS}, jobless_share={str(y): rnd(w_["d"][ix(y)], 3) for y in SLOW_YEARS},
                wage_share_of_income={str(y): rnd(w_["W"][ix(y)] / w_["Yw"][ix(y)], 3) for y in SLOW_YEARS}, wage_bill_over_2025={str(y): rnd(w_["W"][ix(y)] / w_["W"][0], 3) for y in SLOW_YEARS},
                fixed_factor_share_of_income={str(y): rnd(w_["Zi"][ix(y)] / w_["Yw"][ix(y)], 3) for y in SLOW_YEARS}, rate_of_return={str(y): rnd(w_["r"][ix(y)], 3) for y in SLOW_YEARS})
def _slow_yearly(pn):
    w_ = cmp_world(pn, False, False)
    return {str(YEARS[t]): dict(growth=_sig(w_["g"][t]), displaced_share_of_2025_workforce=_sig(w_["d"][t]), wage_share_of_income=_sig(w_["W"][t] / w_["Yw"][t])) for t in range(TC)}
SL = {"note": "A fifth growth world from Matt Clancy's 'How fast can a rich country grow?' (7 December 2026): machines can do everything by about 2030, but firms adopt them over 20 to 40 years, and output per person grows 4 to 8 percent a year. Run to 2060 on three paths. Ranges fold the three paths and the usual variants together; the path is named in low_when and high_when.",
      "calibration": {nm: dict(adoption_years=v["T"], growth_target=v["target"], machine_stock_growth_factor_during_adoption_DERIVED=rnd(v["g"], 4), target_reached=v["ok"], growth_achieved=rnd(v["got"], 4)) for nm, v in _SLOW.items()},
      "end_state_check": dict(clancy_multiple_READ=R2["END_MULTIPLE"], his_formula_at_his_numbers_DERIVED=rnd(((1 - _f) * ((1 - _f + _r * _f) / (1 - _f)) ** _rho) ** (1 / _rho), 2),
                              note="His Appendix 3: effective labor after automation is [(1-f) x ((1-f+rf)/(1-f))^rho]^(1/rho) with f = 0.95, r = 0.75 and an elasticity of 0.2."),
      "world_facts": {nm: _slow_facts("slow_" + nm) for nm in _SLOW}, "world_facts_under_the_cap": {nm: _slow_facts("slow_" + nm, True) for nm in ("low", "mid", "high")},
      "world_paths": {nm: _slow_yearly("slow_" + nm) for nm in _SLOW},
      "output_cost_of_cap_2040": {nm: rnd(1 - cmp_world("slow_" + nm, True, False)["Y"][ix(2040)] / cmp_world("slow_" + nm, False, False)["Y"][ix(2040)], 3) for nm in ("low", "mid", "high")},
      "output_cost_of_cap_2060": {nm: rnd(1 - cmp_world("slow_" + nm, True, False)["Y"][-1] / cmp_world("slow_" + nm, False, False)["Y"][-1], 3) for nm in ("low", "mid", "high")},
      "outcomes": {}, "end_state_variant": {}, "hiring_freeze": {}, "land_tax": {}}
_tick("slow world calibrated: " + json.dumps({k: (round(v["g"], 3), v["ok"], round(v["got"], 4)) for k, v in _SLOW.items()}))
_LEAN = ()
for pk in SP_OWN:
    SL["outcomes"][pk] = {"own_scale": r2_cell(SP_OWN[pk], SLOW_PACES, SLOW_YEARS, SLOW_WINS, lean=_LEAN),
                          "own_scale_by_path": {nm: r2_cell(SP_OWN[pk], [("slow_" + nm, "")], SLOW_YEARS, SLOW_WINS) for nm in ("low", "mid", "high")},
                          "matched_scale": (None if SP_MATCH.get(pk) is None else r2_cell(SP_MATCH[pk], [("slow_mid", "middle path")], SLOW_YEARS, SLOW_WINS, lean=("slow_mid",)))}
    _tick("slow world: " + pk)
_KEYP = ("none", "pick", "altman", "planA", "planG", "land_tax", "tiers", "nit", "job_guarantee")
for pk in _KEYP: SL["end_state_variant"][pk] = r2_cell(SP_OWN[pk], [("slow_end_state", "")], SLOW_YEARS, SLOW_WINS, lean=("slow_end_state",))
_tick("slow world: end state")
for k, v in _LANDSPECS.items(): SL["land_tax"][k] = r2_cell(v, [("slow_mid", "")], SLOW_YEARS, SLOW_WINS, lean=("slow_mid",))
SL["land_tax_base_and_shares_central_case"] = {}
for k, v in _LANDSPECS.items():
    r_ = _site_run(v[0][1], "slow_mid", False, False, "central"); wd_ = r_["wd"]; la_, re_ = _land_base(wd_)
    SL["land_tax_base_and_shares_central_case"][k] = {str(y): dict(paid_to_households_share_of_income=_sig((r_["eq_cash"][ix(y)] + r_["eq_vest"][ix(y)]) / wd_["Yw"][ix(y)]),
        cash_part_share_of_payout=(_sig(r_["eq_cash"][ix(y)] / (r_["eq_cash"][ix(y)] + r_["eq_vest"][ix(y)])) if (r_["eq_cash"][ix(y)] + r_["eq_vest"][ix(y)]) > 0 else None),
        land_and_resource_rent_share_of_income=_sig((la_[ix(y)] + re_[ix(y)]) / wd_["Yw"][ix(y)])) for y in SLOW_YEARS}
SL["paired_land_tax_alone_vs_composite"] = r2_pair(SP_OWN["land_tax"][:1], SP_OWN["pick"], "slow_mid", SLOW_YEARS, (2028, 2060), nameB="the composite design: ")
SL["paired_land_tax_alone_vs_composite_without_land_part"] = r2_pair(SP_OWN["land_tax"][:1], _NOLAND, "slow_mid", SLOW_YEARS, (2028, 2060), nameB="the composite without its land part: ")
SL["paired_land_tax_alone_vs_altman"] = r2_pair(SP_OWN["land_tax"][:1], SP_OWN["altman"], "slow_mid", SLOW_YEARS, (2028, 2060))
SL["composite_land_part"] = {"outcomes": {k: r2_cell(v, SLOW_PACES, SLOW_YEARS, SLOW_WINS) for k, v in _LPV.items() if k != "with_land_part"},
    "paired_with_over_without": r2_pair(SP_OWN["pick"], _NOLAND, "slow_mid", SLOW_YEARS, (2028, 2060), nameB="the composite without its land part: "),
    "paired_low_rate_over_without": r2_pair(_PICK_LOW, _NOLAND, "slow_mid", SLOW_YEARS, (2028, 2060), nameB="the composite without its land part: "),
    "paired_high_rate_over_without": r2_pair(_PICK_HIGH, _NOLAND, "slow_mid", SLOW_YEARS, (2028, 2060), nameB="the composite without its land part: "),
    "paired_without_land_part_vs_altman": r2_pair(_NOLAND, SP_OWN["altman"], "slow_mid", SLOW_YEARS, (2028, 2060)),
    "paired_high_rate_vs_altman": r2_pair(_PICK_HIGH, SP_OWN["altman"], "slow_mid", SLOW_YEARS, (2028, 2060)),
    "central_case_shares": _lp_facts("slow_mid")}
SL["land_correction_before"] = _before(lambda: dict(composite_without_land_part=r2_cell(_NOLAND, SLOW_PACES, SLOW_YEARS, SLOW_WINS), altman=r2_cell(SP_OWN["altman"], SLOW_PACES, SLOW_YEARS, SLOW_WINS),
    paired_composite_without_land_part_vs_altman=r2_pair(_NOLAND, SP_OWN["altman"], "slow_mid", SLOW_YEARS, (2028, 2060))))
SL["paired_composite_vs_altman"] = {"note": "Ratio of incomes, the composite design over Altman's American Equity Fund, in paired runs on the middle path. Above 1 the composite is ahead.",
    "own_scale": r2_pair(SP_OWN["pick"], SP_OWN["altman"], "slow_mid", SLOW_YEARS, (2028, 2060)),
    "own_scale_altman_given_the_same_wage_bridge": r2_pair(SP_OWN["pick"], [(d_ + "; with the composite's wage bridge added", dict(sp_, addbridge=SA["BRIDGE_RHO"])) for d_, sp_ in SP_OWN["altman"]], "slow_mid", SLOW_YEARS, (2028, 2060)),
    "own_scale_altman_without_land_levy": r2_pair(SP_OWN["pick"], [(d_ + "; no land levy", dict(sp_, no_land=True)) for d_, sp_ in SP_OWN["altman"]], "slow_mid", SLOW_YEARS, (2028, 2060))}
_tick("slow world: land and paired")
def _debt(sp, pn):
    r_ = _site_run(sp, pn, False, False, "central"); return {str(y): _sig(r_["debt_gdp"][ix(y)]) for y in SLOW_YEARS}
SL["debt_over_GDP_central_case"] = {nm: {pk: _debt(SP_OWN[pk][0][1], "slow_" + nm) for pk in ("none", "pick", "altman", "planA", "planG")} for nm in ("low", "mid", "high")}
SL["planG_revenue_steadiness"] = _steady("slow_mid")
SL["planG_mechanism"] = {"under_plan_A_cap": {str(y): v for y, v in _mech("slow_mid", True).items()}}
# B. hiring freeze in the slow-adoption world (middle path), every plan
RP["NO_HISTORY"] = True
for pk in SP_OWN: SL["hiring_freeze"][pk] = r2_cell(SP_OWN[pk], [("slow_mid_freeze", "")], SLOW_YEARS, SLOW_WINS, lean=("slow_mid_freeze",))
SL["hiring_freeze_world_facts"] = _slow_facts("slow_mid_freeze")
SL["hiring_freeze_paired_composite_vs_altman"] = r2_pair(SP_OWN["pick"], SP_OWN["altman"], "slow_mid_freeze", SLOW_YEARS, (2028, 2060))
RP.pop("NO_HISTORY")
_tick("slow world: hiring freeze")
_horizon(2040)
YEARS = _H16["YEARS"]; M.YEARS = YEARS; ix = YEARS.index; W_YEARS = _H16["W_YEARS"]; W32_ = _H16["W32_"]; M.DIV_SHARE = _H16["DIV"]; M.AID_SHARE = _H16["AID"]
ST["slow_adoption"] = SL
# filed beside the other four worlds so that every per-world table and the switcher can show it.  own_scale folds the three
# paths into one range; matched_scale is the middle path.  The 2050 and 2060 figures are extra keys in the same cells.
for pk in SP_OWN:
    ST["outcomes"][pk]["own_scale"]["slow_adoption"] = SL["outcomes"][pk]["own_scale"]
    if ST["outcomes"][pk].get("matched_scale") is not None: ST["outcomes"][pk]["matched_scale"]["slow_adoption"] = SL["outcomes"][pk]["matched_scale"]
_m = SL["world_facts"]["mid"]
ST["world_facts"]["slow_adoption"] = dict(growth_2030_40=rnd(_m["growth_2030_40"], 3), displaced_share_2035=_m["jobless_share"]["2035"], displaced_share_2040=_m["jobless_share"]["2040"],
    wage_share_of_income_2035=_m["wage_share_of_income"]["2035"], wage_share_of_income_2040=_m["wage_share_of_income"]["2040"], note="middle path")
ST["output_cost_of_cap"]["slow_adoption"] = SL["output_cost_of_cap_2040"]["mid"]
ST["pace_labels"] = dict(SITE_PACE_LABEL, slow_adoption="Slow adoption (machines can do everything by about 2030; firms take 20 to 40 years to switch; growth of 4 to 8 percent a year)")

# does any wage bridge reach someone with no wage history?  The composite with and without its bridge, for the never-hired 22-year-old
_nb = [(_PICK_LABEL + ", no bridge", dict(_PICK0))]
ST["bridge_reach_check"] = {"note": "The never-hired 22-year-old under the composite with its wage bridge and without it. If the two are equal in every run, the bridge pays this person nothing.",
    **{pl_: dict(with_bridge=site_cell(SP_OWN["pick"], pc_)["classes"]["never_hired"], without_bridge=site_cell(_nb, pc_)["classes"]["never_hired"]) for pl_, pc_ in SITE_PACES.items()}}
ST["bridge_reach_check"]["bridge_reaches_never_hired"] = any(ST["bridge_reach_check"][pl_]["with_bridge"][m][e] != ST["bridge_reach_check"][pl_]["without_bridge"][m][e]
    for pl_ in SITE_PACES for m in ("in_2035", "in_2040", "worst_year_2028_40") for e in ("low", "high"))
ST["conventions"]["window"] = "2028 to 2040 (the slow-adoption world is also reported to 2060)"
_tick("done")
