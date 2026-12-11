"""Regenerates paper/results.json, the figures and the generated tables.  Usage: make model  (or, from paper/: python code/run_all.py)"""
import json, os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import planA as M
from planA import YEARS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FIG = os.path.join(ROOT, "figures"); os.makedirs(FIG, exist_ok=True)
RES = {}
ix = YEARS.index
rnd = lambda v, n=3: (None if v is None or (isinstance(v, float) and math.isnan(v)) else round(float(v), n))
arr = lambda a, n=3: [rnd(v, n) for v in a]

ex = M.load_explorer()
wid = M.load_wid()
dfa = M.load_dfa()

# =============================== 0. what the authors' own model says ===============================
A = {}
A["US_GDP_jan1_T"] = dict(zip(YEARS, arr(ex["Y"], 1)))
A["US_GDP_window_T"] = dict(zip(YEARS, arr(ex["Ywin"], 1)))
A["growth_2032_2037_avg"] = rnd((ex["Y"][ix(2037)] / ex["Y"][ix(2032)]) ** 0.2 - 1)
A["growth_2037_2040_avg"] = rnd((ex["Y"][ix(2040)] / ex["Y"][ix(2037)]) ** (1 / 3) - 1)
A["multiple_2025_2040"] = rnd(ex["Y"][-1] / ex["Y"][0], 0)
A["interest_rate_MPK"] = dict(zip(YEARS, arr(ex["r"])))
A["K_over_Y"] = dict(zip(YEARS, arr(ex["K"] / ex["Y"], 2)))
A["human_wage_share"] = dict(zip(YEARS, arr(ex["human_share"])))
A["labour_force_participation"] = dict(zip(YEARS, arr(ex["lfp"])))
A["permit_revenue_US_T"] = dict(zip(YEARS, arr(ex["permit_us"], 1)))
A["permit_over_window_GDP_US"] = dict(zip(YEARS, arr(ex["permit_us"] / ex["Ywin"])))
A["permit_over_jan1_GDP_US"] = dict(zip(YEARS, arr(ex["permit_us"] / ex["Y"])))
A["permit_price_robot"] = dict(zip(YEARS, arr(ex["pp_robot"], 0)))
A["permit_price_chip"] = dict(zip(YEARS, arr(ex["pp_chip"], 0)))
A["dividend_per_adult"] = dict(zip(YEARS, arr(ex["ubi"], 0)))
A["div_share"] = dict(zip(YEARS, arr(M.DIV_SHARE))); A["aid_share"] = dict(zip(YEARS, arr(M.AID_SHARE)))
# check of the published 2032 figures (READ Plan A text: caps 80M robots, 5bn H100e; ~$200K, ~$10K; $50T)
i32 = ix(2032)
A["check_2032"] = dict(
    robots_new_US=rnd(M.US_TREATY_SHARE * ex["new_robot_world"][i32] / 1e6, 1),
    chips_new_US_bn=rnd(M.US_TREATY_SHARE * ex["new_chip_world"][i32] / 1e9, 2),
    robot_fee_T=rnd(M.US_TREATY_SHARE * ex["new_robot_world"][i32] * ex["pp_robot"][i32] / 1e12, 1),
    chip_fee_T=rnd(M.US_TREATY_SHARE * ex["new_chip_world"][i32] * ex["pp_chip"][i32] / 1e12, 1),
    text_arithmetic_T=rnd(80e6 * 200e3 / 1e12 + 5e9 * 10e3 / 1e12, 1))
# the authors' own distribution module
def ex_dist(i):
    hh = ex["dist"][i]["households"]; w = np.array([0.01] * 99 + [0.001] * 10); y = np.array([h["total"] for h in hh])
    s = M.ineq(w, y); s["gini_reported"] = ex["dist"][i]["gini_income"]
    s["ubi_share_of_income"] = float(np.sum(w * np.array([h["ubi"] for h in hh])) / np.sum(w * y))
    s["sum_income_T"] = float(np.sum(w * y) * ex["adults"][i] / 1e6)
    return {k: rnd(v, 4) for k, v in s.items()}
A["authors_distribution"] = {y: ex_dist(ix(y)) for y in (2025, 2030, 2032, 2035, 2040)}
# flow of funds 2035 (READ numbers; identity check)
i = ix(2035); Yw = ex["Ywin"][i]; R = ex["permit_us"][i]
wages = ex["human_share"][i] * Yw; IK = ex["s"][i] * Yw; D = M.DIV_SHARE[i] * R; aid = M.AID_SHARE[i] * R; gov = R - D - aid
gross_cap = Yw - wages
A["flow_of_funds_2035_T"] = dict(GDP_window=rnd(Yw, 1), wages=rnd(wages, 1), gross_capital_land_income=rnd(gross_cap, 1),
    permit_fees=rnd(R, 1), K_investment=rnd(IK, 1), owners_cash_after_permits_and_investment=rnd(gross_cap - R - IK, 1),
    dividend=rnd(D, 1), foreign_aid=rnd(aid, 1), gov_residual=rnd(gov, 1),
    household_income_wages_plus_dividend=rnd(wages + D, 1),
    consumption_implied=rnd(Yw - IK - gov - aid, 1),
    required_household_saving=rnd(wages + D + max(gross_cap - R - IK, 0) - (Yw - IK - gov - aid), 1),
    required_saving_rate_out_of_dividend=rnd((wages + D - (Yw - IK - gov - aid)) / D, 3))
RES["authors_model"] = A

# =============================== 1. growth block ===============================
G = {}
sT = M.calibrate_sigma_T()
G["sigma_T_calibrated"] = rnd(sT)
M.DEF["sigma_T"] = sT
G["measured_fixed_share_run"] = (lambda o: dict(growth_2032_37=rnd((o["Y"][ix(2037)] / o["Y"][ix(2032)]) ** 0.2 - 1), multiple_2040=rnd(o["Y"][-1] / o["Y"][0], 0)))(M.run_growth(*M.paths(1.0)))
PHI_STAR = M.calibrate_phi(0.90, 0.9); G["phi_star_for_90pct_growth_at_sigmaZ_0.9"] = rnd(PHI_STAR)
G["phi_star_at_sigmaZ_1.0"] = rnd(M.calibrate_phi(0.90, 1.0)); G["phi_star_at_sigmaZ_0.7"] = rnd(M.calibrate_phi(0.90, 0.7))
MEASURED_PHI = 0.125
M.DEF["phi"] = PHI_STAR
# identification: fixed-factor share needed for "machines 4x -> output 2x"
G["required_fixed_share"] = {
    "capital_keeps_pace(gK=gY)": rnd(M.required_fixed_share(0.5, 0.43, 0.85, 0.5)),
    "capital_lags_as_in_explorer(gK/gN=0.2)": rnd(M.required_fixed_share(0.5, 0.43, 0.85, 0.2)),
    "explorer_no_fixed_factor_elasticity": rnd((1 - 0.43) * 0.85 + 0.43 * 0.2)}
# explorer's own decomposition of 2032-37: K grows far slower than Y
G["explorer_gK_2032_2037"] = rnd((ex["K"][ix(2037)] / ex["K"][ix(2032)]) ** 0.2 - 1)
# three worlds on one dial
worlds = {}
p_cowen = M.solve_pace(0.025, 0.0, 0.6)        # baseline ~2.0% + 0.5pt  (READ Cowen: +0.5pt/yr)
base = M.run_growth(*M.paths(0.0)); G["baseline_growth_2030_40"] = rnd((base["Y"][-1] / base["Y"][ix(2030)]) ** 0.1 - 1)
p_mid = M.solve_pace(0.10, 0.0, 1.0)
for name, pc in (("cowen", p_cowen), ("middle", p_mid), ("planA", 1.0)):
    b, g = M.paths(pc); o = M.run_growth(b, g); worlds[name] = o
    G[name] = dict(pace=rnd(pc), beta_2035=rnd(b[ix(2035)]), gN=rnd(g[-1], 2),
                   growth_2030_40=rnd((o["Y"][-1] / o["Y"][ix(2030)]) ** 0.1 - 1),
                   growth_2032_37=rnd((o["Y"][ix(2037)] / o["Y"][ix(2032)]) ** 0.2 - 1),
                   Y_2035=rnd(o["Y"][ix(2035)], 1), Y_2040=rnd(o["Y"][-1], 1), r_2035=rnd(o["r"][ix(2035)]),
                   human_share_2035=rnd(o["sH"][ix(2035)]), fixed_share_2035=rnd(o["sZ"][ix(2035)]),
                   growth_by_year=dict(zip(YEARS[:-1], arr(o["g"][:-1]))))
# sweep sigma_Z and phi under Plan A's machine path: when does 4x machines give 2x output?
sweep = []
for sz in (0.3, 0.5, 0.7, 0.9, 1.0, 1.1):
    for phi in (0.05, 0.13, 0.25, 0.37):
        o = M.run_growth(*M.paths(1.0), {"sigma_Z": sz, "phi": phi})
        sweep.append(dict(sigma_Z=sz, phi=phi, g_2032_37=rnd((o["Y"][ix(2037)] / o["Y"][ix(2032)]) ** 0.2 - 1),
                          g_2038_40=rnd((o["Y"][-1] / o["Y"][ix(2038)]) ** 0.5 - 1), sZ_2037=rnd(o["sZ"][ix(2037)]),
                          mult_2040=rnd(o["Y"][-1] / o["Y"][0], 0)))
G["sweep_sigmaZ_phi"] = sweep
# sigma_T sweep (weak links): with sigma_T well below 1 machines stop being the binding constraint
G["sweep_sigmaT"] = []
for s in (0.2, 0.5, 0.8, sT, 1.0, 1.2):
    o = M.run_growth(*M.paths(1.0), {"sigma_T": s}); pb = M.permit_block(o, lag=0.5)
    G["sweep_sigmaT"].append(dict(sigma_T=rnd(s), g_2032_37=rnd((o["Y"][ix(2037)] / o["Y"][ix(2032)]) ** 0.2 - 1),
        human_share_2035=rnd(o["sH"][ix(2035)]), machine_share_2035=rnd(o["sN"][ix(2035)]),
        permit_over_GDP_2035=rnd(pb["R_over_Ywin"][ix(2035)])))
# uncapped: machine growth needed for a one-month output doubling (x4096/yr)
o = worlds["planA"]; i = ix(2035); el = (1 - o["sZ"][i]) * ((1 - 0.43) * o["sN"][i] / (o["sN"][i] + o["sH"][i]) + 0.43)
G["uncapped"] = dict(output_elasticity_to_machines_with_K_keeping_pace=rnd(el),
    machine_multiple_per_year_for_x4096=float(f"{4096 ** (1 / el):.3g}"),
    machine_doubling_days=rnd(365 * math.log(2) / (math.log(4096) / el), 1),
    energy_multiple_in_one_year_at_authors_elasticity_0p4=rnd(5000 ** 0.4, 1))
RES["growth"] = G

fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for name, c in (("cowen", "tab:gray"), ("middle", "tab:blue"), ("planA", "tab:red")):
    ax[0].semilogy(YEARS, worlds[name]["Y"], c=c, lw=2, label=f"this paper: {name} (pace={G[name]['pace']})")
ax[0].semilogy(YEARS, ex["Y"], "k--", lw=1.5, label="authors' explorer, Plan A (US)")
ax[0].set_title("US output, $T (2025 dollars): one dial, three worlds"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
for sz, c in ((0.3, "tab:purple"), (0.5, "tab:blue"), (0.9, "tab:green"), (1.0, "tab:orange"), (1.1, "tab:red")):
    o = M.run_growth(*M.paths(1.0), {"sigma_Z": sz}); ax[1].plot(YEARS[:-1], 100 * o["g"][:-1], c=c, label=f"sigma_Z={sz}")
ax[1].plot(YEARS[:-1], 100 * (ex["Y"][1:] / ex["Y"][:-1] - 1), "k--", label="authors' explorer")
ax[1].axhline(100, c="gray", lw=.6); ax[1].set_ylim(0, 320)
ax[1].set_title("Plan A machine path (4x/yr): output growth %/yr by fixed-factor substitutability"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_growth.png"), dpi=130); plt.close()

# =============================== 2. permit block ===============================
P = {}
o = worlds["planA"]; pb = M.permit_block(o, lag=0.5)
P["model_permit_over_GDP_by_lag"] = {f"lag={l}": dict(zip(YEARS[7:], arr(M.permit_block(o, lag=l)["R_over_Ywin"][7:]))) for l in (0.0, 0.5, 1.0)}
P["model_permit_over_GDP"] = dict(zip(YEARS, arr(pb["R_over_Ywin"])))
P["model_r"] = dict(zip(YEARS, arr(o["r"])))
P["model_machine_share"] = dict(zip(YEARS, arr(o["sN"])))
P["low_r_5pct_permit_over_GDP_2035"] = rnd(M.permit_block(o, r_override=0.05, lag=0.5)["R_over_Ywin"][ix(2035)])
P["myopic_1yr_permit_over_GDP_2035"] = rnd(M.permit_block(o, horizon=1, lag=0.5)["R_over_Ywin"][ix(2035)])
# revenue vs cap tightness
caps = [1.1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 12, 16, 32, 64]
lf = []
for c in caps:
    b, g = M.paths(1.0, cap=c); oo = M.run_growth(b, g); pp = M.permit_block(oo, lag=0.5)
    div = M.US_TREATY_SHARE / M.US_TREATY_SHARE * pp["R"] * M.DIV_SHARE / 300e6 * 1e12   # US-only economy in this block
    lf.append(dict(cap=c, rev_over_GDP_2035=rnd(pp["R_over_Ywin"][ix(2035)]), rev_2035_T=rnd(pp["R"][ix(2035)], 1),
                   cum_rev_2032_39_T=rnd(pp["R"][ix(2032):ix(2040)].sum(), 0), GDP_2035=rnd(oo["Y"][ix(2035)], 1),
                   GDP_2040=rnd(oo["Y"][-1], 0), dividend_2035=rnd(div[ix(2035)], 0),
                   cum_dividend_2032_39=rnd(div[ix(2032):ix(2040)].sum(), 0), r_2035=rnd(oo["r"][ix(2035)])))
P["cap_sweep"] = lf
best_share = max(lf, key=lambda d: d["rev_over_GDP_2035"]); best_abs = max(lf, key=lambda d: d["cum_rev_2032_39_T"])
P["revenue_max_cap_by_share_of_GDP"] = best_share["cap"]; P["revenue_max_cap_by_cumulative_dollars"] = best_abs["cap"]
# leakage: static and stock-flow
P["static_leak"] = {str(l): rnd(M.permit_block(o, leak=l, lag=0.5)["R"][ix(2035)] / pb["R"][ix(2035)]) for l in (0.05, 0.1, 0.25, 0.5)}
P["stockflow_leak_illicit_share_by_year"] = {f"eps0={e},G_illicit={gi}": arr(M.leakage_dynamics(e, 4.0, gi, 6))
                                             for e in (0.001, 0.01, 0.05) for gi in (8.0, 16.0)}
def years_to_half(e, gi):
    s = M.leakage_dynamics(e, 4.0, gi, 30); k = np.argmax(s >= 0.5); return int(k)
P["years_until_illicit_fleet_is_half_the_stock"] = {f"eps0={e},G_illicit={gi}": years_to_half(e, gi)
                                                    for e in (0.0001, 0.001, 0.01, 0.05) for gi in (6.0, 8.0, 16.0)}
# grandfathering / free allocation: each 1% of permits given away
P["value_of_1pct_free_allocation_T"] = {y: rnd(0.01 * ex["permit_us"][ix(y)] / M.AUCTION_EFF, 2) for y in (2032, 2035, 2040)}
P["deployer_retained_surplus_T (1-eta)"] = {y: rnd(ex["permit_us"][ix(y)] * (1 - M.AUCTION_EFF) / M.AUCTION_EFF, 1) for y in (2032, 2035, 2040)}
RES["permit"] = P

fig, ax = plt.subplots(1, 2, figsize=(12, 4.4))
for l_, c_ in ((0.0, "tab:red"), (0.5, "tab:orange"), (1.0, "tab:blue")):
    ax[0].plot(YEARS, 100 * M.permit_block(o, lag=l_)["R_over_Ywin"], c=c_, lw=2, label=f"this paper, build lag {l_:g} yr")
ax[0].plot(YEARS, 100 * ex["permit_us"] / ex["Ywin"], "k--", label="authors' explorer (US share / US GDP)")
ax[0].set_xlim(2031, 2040); ax[0].set_title("Permit revenue, % of during-year GDP"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
ax2 = ax[1].twinx()
ax[1].semilogx(caps, [100 * d["rev_over_GDP_2035"] for d in lf], "r-o", label="revenue % of GDP, 2035 (left)")
ax2.loglog(caps, [d["cum_dividend_2032_39"] for d in lf], "b-s", label="cumulative dividend per adult 2032-39, $ (right)")
ax[1].axvline(4, c="gray", ls=":"); ax[1].set_xlabel("cap on machine growth, x per year (Plan A = 4)")
ax[1].set_title("Is there a revenue-maximising cap?"); ax[1].legend(fontsize=8, loc="upper left"); ax2.legend(fontsize=8, loc="lower right"); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig2_permits.png"), dpi=130); plt.close()

json.dump(RES, open(os.path.join(ROOT, "results.json"), "w"), indent=1)
if __name__ == "__main__" and "--part1" in sys.argv:
    print(json.dumps({k: RES[k] for k in ("growth", "permit")}, indent=1)[:9000]); print(json.dumps(A["check_2032"]), json.dumps(A["flow_of_funds_2035_T"]), A["authors_distribution"])
    sys.exit()
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_part2.py")).read())
