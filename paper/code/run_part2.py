# Part 2 (exec'd by run_all.py): households, fiscal, political economy, robustness, Plan A-prime.
# =============================== 3. household block ===============================
H = {}
last = int(wid["year"][-1]); j = -1
inc_sh = np.array([wid["b50"][j], wid["mid40"][j], wid["next9"][j], wid["top1"][j] - wid["top01"][j], wid["top01"][j]]) / 100
dsh = dfa["shares"]; cap_sh = np.array([dsh["Bottom50"], dsh["Next40"], dsh["Next9"], dsh["RemainingTop1"], dsh["TopPt1"]])
ALPHA_CAP = 0.43                                              # READ explorer alpha: non-labour share of income today
lab_sh = inc_sh - ALPHA_CAP * cap_sh; assert (lab_sh > 0).all()
pop = M.build_population(inc_sh)
H["calibration"] = dict(wid_year=last, income_shares=dict(zip(M.BR, arr(inc_sh, 4))), dfa_date=dfa["date"],
    dfa_networth_total_T=rnd(dfa["total"], 1), wealth_shares=dict(zip(M.BR, arr(cap_sh, 4))),
    implied_labour_income_shares=dict(zip(M.BR, arr(lab_sh / lab_sh.sum(), 4))), dfa_home_mortgages_T=rnd(dfa["mortgages"], 2))

def scen(year, concept="explorer", div_mult=1.0, **kw):
    i = ix(year); Y = ex["Ywin"][i]; W = ex["human_share"][i] * Y; R = ex["permit_us"][i]; D = M.DIV_SHARE[i] * R * div_mult
    y, KI = M.household_year(pop, lab_sh, cap_sh, Y, W, R, D, ex["adults"][i], concept=concept, **kw)
    s = M.ineq(pop[0], y); s["KI_T"] = KI; s["dividend"] = D * 1e12 / (ex["adults"][i] * 1e6)
    s["neg_capital_income_T"] = min(Y - W - R, 0.0)
    return y, s
base_y, base_s = scen(2025)
H["baseline_2025_model"] = {k: rnd(v, 4) for k, v in base_s.items()}
H["baseline_check_vs_WID_gini"] = dict(model=rnd(base_s["gini"]), wid=rnd(wid["gini"][j]))
H["planA"] = {}
for yr in (2030, 2032, 2033, 2034, 2035, 2036, 2037, 2038, 2040):
    H["planA"][yr] = {c: {k: rnd(v, 4) for k, v in scen(yr, c)[1].items()} for c in ("explorer", "na", "cash")}
H["variants_2035"] = {
    "no_dividend_rents_to_owners": {k: rnd(v, 4) for k, v in scen(2035, "na", div_mult=0.0)[1].items()},
    "dividend_cut_to_25pct": {k: rnd(v, 4) for k, v in scen(2035, "explorer", div_mult=0.25 / 0.75)[1].items()},
    "wages_concentrated": {k: rnd(v, 4) for k, v in scen(2035, "explorer", wage_conc=0.6)[1].items()},
    "legacy_capture_20pct": {k: rnd(v, 4) for k, v in scen(2035, "explorer", capture=0.2)[1].items()}}
# 2040 with the horizon-truncation artifact removed: permit take set to 2038's ratio to during-year GDP
def scen_2040_corrected(concept="explorer", share=None, **kw):
    i = ix(2040); i38 = ix(2038); Y = ex["Ywin"][i]; W = ex["human_share"][i] * Y
    R = ex["permit_us"][i38] / ex["Ywin"][i38] * Y; D = (M.DIV_SHARE[i] if share is None else share) * R
    y, KI = M.household_year(pop, lab_sh, cap_sh, Y, W, R, D, ex["adults"][i], concept=concept, **kw)
    s_ = M.ineq(pop[0], y); s_["dividend"] = D * 1e12 / (ex["adults"][i] * 1e6); s_["permit_over_GDP_used"] = R / Y
    return {k: rnd(v, 4) for k, v in s_.items()}
H["y2040_truncation_corrected"] = {"share_60pct_authors_path": scen_2040_corrected(), "share_held_at_75pct": scen_2040_corrected(share=0.75)}
# ownership broadened by the saving the flow-of-funds identity requires (13% of new capital financed by households in 2035)
fof = A["flow_of_funds_2035_T"]; EQ = fof["required_household_saving"] / (fof["permit_fees"] + fof["K_investment"])
H["household_financed_share_of_capital_formation_2035"] = rnd(EQ, 3)
H["y2040_broadened_ownership"] = {f"equal_cap={e:.2f}": {k: rnd(v, 4) for k, v in scen(2040, "explorer", equal_cap=e)[1].items()} for e in (EQ, 0.30, 0.50)}
H["variants_2040"] = {"dividend_cut_to_25pct": {k: rnd(v, 4) for k, v in scen(2040, "explorer", div_mult=0.25 / 0.60)[1].items()},
                      "no_dividend_rents_to_owners": {k: rnd(v, 4) for k, v in scen(2040, "na", div_mult=0.0)[1].items()}}
# history
def at(y): k = list(wid["year"]).index(y); return dict(top01=rnd(wid["top01"][k], 2), top1=rnd(wid["top1"][k], 2), b50=rnd(wid["b50"][k], 2),
    gini=rnd(wid["gini"][k]), top01avg_to_b50avg=rnd((wid["top01"][k] / 0.1) / (wid["b50"][k] / 50), 0), post_tax_b50=rnd(wid["post_top1"][k] and wid["post_b50"][k], 2))
H["history"] = {y: at(y) for y in (1913, 1928, 1945, 1955, 1965, 1975, 1980, 2000, 2007, last)}
H["history_extremes"] = dict(b50_max=(int(wid["year"][np.nanargmax(wid["b50"])]), rnd(np.nanmax(wid["b50"]), 2)),
    b50_min=(int(wid["year"][np.nanargmin(wid["b50"])]), rnd(np.nanmin(wid["b50"]), 2)),
    top1_min=(int(wid["year"][np.nanargmin(wid["top1"])]), rnd(np.nanmin(wid["top1"]), 2)),
    top1_max=(int(wid["year"][np.nanargmax(wid["top1"])]), rnd(np.nanmax(wid["top1"]), 2)),
    top01_min=(int(wid["year"][np.nanargmin(wid["top01"])]), rnd(np.nanmin(wid["top01"]), 2)),
    top01_max=(int(wid["year"][np.nanargmax(wid["top01"])]), rnd(np.nanmax(wid["top01"]), 2)))

# welfare: consumption-equivalent income with a four-good price index
i35, i25 = ix(2035), ix(2025)
mean_ratio = {yr: (ex["Ywin"][ix(yr)] / ex["adults"][ix(yr)]) / (ex["Ywin"][i25] / ex["adults"][i25]) for yr in (2035, 2040)}
def prices(yr, view, housing=7.0):
    i = ix(yr); pos = mean_ratio[yr]                               # positional goods are priced by the bidders (definition)
    if view == "explorer": g, s = ex["P_G"][i] / ex["P_G"][i25], ex["P_S"][i] / ex["P_S"][i25]     # READ explorer sector prices
    else: g, s = 0.5, 0.3                                           # ASSUMED magnitudes for the supplement's prose ("goods and services fall")
    return np.array([g, s, housing, pos])
H["price_vectors_2035"] = {v: arr(prices(2035, v), 2) for v in ("explorer", "prose")}
y35, s35 = scen(2035); y40, s40 = scen(2040)
def types(y):
    w = pop[0]; o = np.argsort(y); cw = np.cumsum(w[o]); ys = y[o]
    q = lambda p: float(np.interp(p, cw, ys))
    return {"p10": q(0.10), "median": q(0.5), "p90": q(0.9), "p99": q(0.99), "p99.9": q(0.999)}
bud = {"p10": "b50", "median": "mid40", "p90": "next9", "p99": "top1", "p99.9": "top1"}
t25, t35, t40 = types(base_y), types(y35), types(y40)
H["welfare_2035"] = {}
for view in ("explorer", "prose"):
    for housing in (7.0, 40.0):
        for zeta in (0.5, 1.0):
            key = f"{view}|housing x{housing:g}|zeta={zeta}"
            H["welfare_2035"][key] = {t: dict(income_2025=rnd(t25[t], 0), income_2035=rnd(t35[t], 0),
                dollar_multiple=rnd(t35[t] / t25[t], 1),
                price_index=rnd(M.ces_price_index(M.BUDGET[bud[t]], prices(2035, view, housing), zeta), 2),
                CE_multiple=rnd(t35[t] / t25[t] / M.ces_price_index(M.BUDGET[bud[t]], prices(2035, view, housing), zeta), 1),
                CE_multiple_excluding_positional=rnd(t35[t] / t25[t] / M.ces_price_index(M.BUDGET[bud[t]][:3] / M.BUDGET[bud[t]][:3].sum(), prices(2035, view, housing)[:3], zeta), 1))
                for t in t25}
H["rank_income_relative_to_mean"] = {t: dict(y2025=rnd(t25[t] / base_s["mean"], 2), y2035=rnd(t35[t] / s35["mean"], 2), y2040=rnd(t40[t] / s40["mean"], 2)) for t in t25}
RES["household"] = H

fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for a_, key, ttl in ((ax[0], "top01", "Top 0.1% income share, %"), (ax[1], "top1", "Top 1% income share, %"), (ax[2], "b50", "Bottom 50% income share, %")):
    a_.plot(wid["year"], wid[key], "k-", lw=1.6, label="US pre-tax national income (WID, via OWID)")
    for c, mk, lab in (("explorer", "ro", "Plan A, authors' accounting"), ("na", "b^", "Plan A, owners' income gross of permit outlays"), ("cash", "gs", "Plan A, owners' income net of permit outlays")):
        a_.plot([2032, 2035, 2040], [100 * H["planA"][y][c][key] for y in (2032, 2035, 2040)], mk, ms=7, label=lab)
    a_.plot([2035], [100 * H["variants_2035"]["no_dividend_rents_to_owners"][key]], "kx", ms=9, mew=2, label="same world, no dividend (2035)")
    a_.plot([2035, 2040], [100 * A["authors_distribution"][y][key] for y in (2035, 2040)], "m*", ms=9, label="authors' own distribution module")
    a_.set_title(ttl); a_.grid(alpha=.3); a_.set_xlim(1910, 2042)
ax[0].legend(fontsize=6.5, loc="upper center")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_inequality_history.png"), dpi=130); plt.close()

# =============================== 4. fiscal and monetary block ===============================
F = {}
dump = json.load(open(os.path.join(M.DATA, "explorer_planA_dump.json")))
conv = np.array([(r["surplusTax"]["conventional_ps_tax"] + r["surplusTax"]["labor_tax"] + r["surplusTax"]["gst_revenue"]) / 1e12 for r in dump["cost"]]) * ex["Y"] / ex["Yworld"]
LF = np.array([168.6, 168.4, 168.0, 167.4, 166.5, 164.0, 159.0, 151.0, 140.0, 126.0, 108.0, 88.0, 66.0, 47.0, 37.0, 33.3])   # READ explorer params_us "Human Labor Force", millions
WBAR = 98.7e3                         # READ explorer wbar (labour income per worker, 2025)
DEBT0 = ex["Y"][0] * 0.998            # READ CBO Monthly Budget Review, FY2025: debt held by the public 99.8% of GDP
PRIM_DEF = 0.027                      # DERIVED from CBO FY2025: deficit 5.9% of GDP less net interest 3.2% of GDP; ASSUMED to persist until 2032
R_us = ex["permit_us"]; Dv = M.DIV_SHARE * R_us; Aid = M.AID_SHARE * R_us; Resid = R_us - Dv - Aid
budget = []
for t, y in enumerate(YEARS):
    budget.append(dict(year=y, GDP_jan1=rnd(ex["Y"][t], 1), GDP_window=rnd(ex["Ywin"][t], 1), conventional_taxes_all_gov=rnd(conv[t], 1),
        permit_fees=rnd(R_us[t], 1), dividend=rnd(Dv[t], 1), foreign_transfer=rnd(Aid[t], 1), residual=rnd(Resid[t], 1),
        dividend_per_adult=rnd(Dv[t] * 1e6 / ex["adults"][t], 0), mpk_rate=rnd(ex["r"][t]), growth=rnd(ex["Y"][min(t + 1, 15)] / ex["Y"][t] - 1)))
F["budget"] = budget
F["published_checks"] = dict(total_rev_2030=rnd(conv[ix(2030)], 1), total_rev_2032=rnd(conv[ix(2032)] + R_us[ix(2032)], 1), total_rev_2034=rnd(conv[ix(2034)] + R_us[ix(2034)], 1))
F["residual_share_of_permits"] = {y: rnd(1 - M.DIV_SHARE[ix(y)] - M.AID_SHARE[ix(y)], 2) for y in (2032, 2033, 2034, 2035, 2040)}
def debt_path(extra=None, rate="model", use_resid=True, growth_world="planA"):
    D = DEBT0; out = []
    for t, y in enumerate(YEARS):
        out.append(D)
        rr = max(ex["r"][t] - 0.053, 0.02) if rate == "model" else 0.02
        d = PRIM_DEF * ex["Ywin"][t] if y < 2032 else 0.0
        d += (extra[t] if extra is not None else 0.0)
        D = D * (1 + rr) + d - (Resid[t] if use_resid else 0.0)
        D = max(D, 0.0)
    return np.array(out)
base_debt = debt_path()
F["debt_no_bridge_T"] = dict(zip(YEARS, arr(base_debt, 1)))
F["debt_over_GDP_no_bridge"] = dict(zip(YEARS, arr(base_debt / ex["Y"], 2)))
F["debt_if_no_residual_used_model_rates_over_GDP"] = dict(zip(YEARS, arr(debt_path(use_resid=False) / ex["Y"], 2)))
div_pa = Dv * 1e12 / (ex["adults"] * 1e6)
displaced_A = np.maximum(LF[0] - LF, 0)                                           # Plan A calendar (READ explorer)
early_frac = {2028: 0.10, 2029: 0.25, 2030: 0.40}                                 # ASSUMED "jobs go 2028-30" calendar
displaced_E = np.array([max(LF[0] * early_frac.get(y, 0.40 if y > 2030 else 0.0), displaced_A[t]) for t, y in enumerate(YEARS)])
def bridge_cost(displaced, rho, net=True, y0=2028, y1=2033):
    c = np.zeros(16)
    for t, y in enumerate(YEARS):
        if y0 <= y <= y1: c[t] = displaced[t] * 1e6 * max(rho * WBAR - (div_pa[t] if net else 0.0), 0.0) / 1e12
    return c
F["bridge"] = {}
for cal, disp in (("planA_calendar", displaced_A), ("early_calendar", displaced_E)):
    for rho in (0.5, 0.75, 1.0):
        c = bridge_cost(disp, rho); dm = debt_path(extra=c); peak = int(np.argmax(dm - base_debt))
        # accumulated bridge borrowing at model rates up to end-2031, before any permit revenue
        acc = 0.0
        for t, y in enumerate(YEARS):
            if y <= 2031: acc = acc * (1 + max(ex["r"][t] - 0.053, 0.02)) + c[t]
        F["bridge"][f"{cal}|{int(rho*100)}%"] = dict(cost_by_year_T={y: rnd(c[t], 2) for t, y in enumerate(YEARS) if c[t] > 0},
            total_2028_33_T=rnd(c.sum(), 2), share_of_2030_GDP=rnd(c.sum() / ex["Y"][ix(2030)], 3),
            borrowed_with_interest_by_end_2031_T=rnd(acc, 2), residual_2032_T=rnd(Resid[ix(2032)], 1), residual_2033_T=rnd(Resid[ix(2033)], 1),
            debt_cleared_year=int(YEARS[int(np.argmax(dm <= 1e-9))]) if (dm <= 1e-9).any() else None,
            max_extra_debt_T=rnd((dm - base_debt).max(), 2), max_extra_debt_year=YEARS[peak])
# displaced people (millions)
F["displaced_millions"] = dict(planA={y: rnd(displaced_A[ix(y)], 1) for y in range(2028, 2036)}, early={y: rnd(displaced_E[ix(y)], 1) for y in range(2028, 2036)})
# what if the explosion does not arrive
cw, mw = worlds["cowen"], worlds["middle"]
def no_explosion(world, disp, rho, rate, years=range(2028, 2041)):
    D = DEBT0 * (world["Y"][ix(2027)] / world["Y"][0]); extra = 0.0   # start from ~100% of GDP in 2027
    D0 = D
    for y in years:
        t = ix(y); c = disp[t] * 1e6 * rho * WBAR / 1e12
        D = D * (1 + rate) + PRIM_DEF * world["Y"][t] + c
    return dict(debt_over_GDP_2040=rnd(D / world["Y"][-1], 2), annual_bridge_cost_2033_T=rnd(disp[ix(2033)] * 1e6 * rho * WBAR / 1e12, 2),
                annual_bridge_cost_share_of_GDP_2033=rnd(disp[ix(2033)] * 1e6 * rho * WBAR / 1e12 / world["Y"][ix(2033)], 3), GDP_2040=rnd(world["Y"][-1], 1))
zero = np.zeros(16)
F["no_explosion"] = {
    "cowen_world|no displacement (bridge never triggers)": no_explosion(cw, zero, 0.75, 0.02),
    "cowen_world|early displacement happens anyway|75%|bridge kept to 2040": no_explosion(cw, displaced_E, 0.75, 0.03),
    "cowen_world|early displacement|75%|bridge stops after 2033": no_explosion(cw, np.where(np.array(YEARS) <= 2033, displaced_E, 0), 0.75, 0.03),
    "middle_world|early displacement|75%|bridge kept to 2040": no_explosion(mw, displaced_E, 0.75, 0.05),
    "middle_world|early displacement|75%|bridge stops after 2033": no_explosion(mw, np.where(np.array(YEARS) <= 2033, displaced_E, 0), 0.75, 0.05),
    "middle_world|no bridge": no_explosion(mw, zero, 0.75, 0.05)}
# present value in 2028 of the permit take, at the authors' own interest rates
pv = 0.0; disc = 1.0
for y in range(2029, 2041):
    disc *= (1 + max(ex["r"][ix(y)] - 0.053, 0.02)); pv += R_us[ix(y)] / disc
F["PV_2028_of_permit_take_at_model_rates_T"] = rnd(pv, 1)
F["PV_2028_of_residual_2032_33_only_T"] = rnd(sum(Resid[ix(y)] / np.prod([1 + max(ex["r"][ix(k)] - 0.053, 0.02) for k in range(2029, y + 1)]) for y in (2032, 2033)), 1)
# monetary: deflation and long nominal assets
F["real_output_multiple_2035"] = dict(jan1=rnd(ex["Y"][i35] / ex["Y"][0], 1), window=rnd(ex["Ywin"][i35] / ex["Ywin"][0], 1))
F["fixed_money_price_level_2035"] = rnd(ex["Ywin"][0] / ex["Ywin"][i35], 3)
F["real_burden_of_400K_mortgage_2035_fixed_money"] = rnd(400e3 * ex["Ywin"][i35] / ex["Ywin"][0], 0)
F["bond_prices_per_100_face"] = {f"10y 4% coupon at yield {int(y*100)}%": rnd(100 * M.bond_price(0.04, y, 10), 1) for y in (0.04, 0.2, 0.5, 1.0)}
F["bond_prices_per_100_face"].update({f"30y 6% mortgage-like at yield {int(y*100)}%": rnd(100 * M.bond_price(0.06, y, 30), 1) for y in (0.06, 0.2, 0.5, 1.0)})
F["home_mortgages_outstanding_T"] = rnd(dfa["mortgages"], 2)
RES["fiscal"] = F

fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
yy = np.array(YEARS)
ax[0].semilogy(yy, ex["Ywin"], "k-", label="GDP (during year)"); ax[0].semilogy(yy[7:], R_us[7:], "r-", label="permit fees (US 35% of world)")
ax[0].semilogy(yy[7:], Dv[7:], "b-", label="citizen's dividend"); ax[0].semilogy(yy[7:], Resid[7:], "g-", label="residual (not dividend, not aid)")
ax[0].semilogy(yy[7:], Aid[7:], "m-", label="foreign transfer"); ax[0].semilogy(yy, conv, "c--", label="conventional taxes (zeroed from 2034 in explorer)")
ax[0].set_ylim(1, 2e4); ax[0].set_title("Plan A budget, $T (authors' explorer numbers)"); ax[0].legend(fontsize=7); ax[0].grid(alpha=.3)
for cal, ls in (("planA_calendar", "-"), ("early_calendar", "--")):
    for rho, c in ((0.5, "tab:green"), (0.75, "tab:orange"), (1.0, "tab:red")):
        cst = bridge_cost(displaced_A if cal == "planA_calendar" else displaced_E, rho)
        ax[1].plot(yy[3:10], cst[3:10], ls, c=c, label=f"{cal.split('_')[0]} {int(rho*100)}%")
ax[1].plot(yy[3:10], Resid[3:10], "k:", lw=2, label="permit residual available")
ax[1].set_ylim(0, 12); ax[1].set_title("Wage-replacement bridge: annual cost vs residual, $T"); ax[1].legend(fontsize=7); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_fiscal.png"), dpi=130); plt.close()

# gap-year shortfalls by archetype
def shortfall(wage, t_disp, bridge=0.0, div=div_pa, y_end=2036):
    tot = 0.0; yrs = 0; path = {}
    for y in range(t_disp, y_end + 1):
        inc = max(div[ix(y)], bridge * wage) if bridge > 0 else div[ix(y)]
        gap = max(wage - inc, 0.0); tot += gap; yrs += gap > 0; path[y] = rnd(inc, 0)
    return dict(cumulative_shortfall=rnd(tot, 0), years_below_old_wage=int(yrs), income_path=path)
GAP = {}
for nm, wg in (("worker_60K", 60e3), ("professional_250K", 250e3)):          # ASSUMED archetype wages
    for td in (2028, 2030):
        GAP[f"{nm}|displaced_{td}|PlanA"] = shortfall(wg, td)
        GAP[f"{nm}|displaced_{td}|bridge75"] = shortfall(wg, td, 0.75)
RES["gap_years"] = GAP

# =============================== 5. political economy ===============================
PE = {}
PE["min_accountability_to_keep_75pct"] = {f"beta_hat={b}|h={h}|lock={lk}": rnd(M.keep_condition(0.75, 0.25, b, h, lk))
    for b in (0.99, 0.95, 0.9, 0.8, 0.6) for h in (0.5, 0.25) for lk in (0.0, 2.0)}
PE["beta_hat_from_authors_model"] = {y: rnd((1 + (ex["Y"][ix(y) + 1] / ex["Y"][ix(y)] - 1)) / (1 + max(ex["r"][ix(y)] - 0.053, 0)), 2) for y in (2033, 2035, 2037, 2039)}
PE["state_revenue_from_citizens_share"] = {y: rnd(conv[ix(y)] / (conv[ix(y)] + R_us[ix(y)]), 3) for y in (2030, 2032, 2033, 2034, 2035)}
PE["authors_own_dividend_share_path"] = {y: rnd(M.DIV_SHARE[ix(y)], 2) for y in (2032, 2035, 2038, 2040)}
PE["one_pct_of_permits_T"] = P["value_of_1pct_free_allocation_T"]
chip_rev = ex["pp_chip"] * ex["new_chip_world"] / 1e12; rob_rev = ex["pp_robot"] * ex["new_robot_world"] / 1e12
us_paid = 0.70 * chip_rev + 0.15 * rob_rev      # READ default scenario: US share of compute 70%, of robots 15%
PE["international"] = dict(
    treaty_split="35/20/45 (READ explorer code; its comment notes the authors' quoted 35/25/45 summed to 105%)",
    us_located_deployers_pay_T={y: rnd(us_paid[ix(y)], 1) for y in (2032, 2033, 2034, 2035, 2040)},
    us_treasury_receives_T={y: rnd(R_us[ix(y)], 1) for y in (2032, 2033, 2034, 2035, 2040)},
    us_paid_over_us_window_GDP={y: rnd(us_paid[ix(y)] / ex["Ywin"][ix(y)], 2) for y in (2032, 2033, 2034, 2035, 2040)},
    us_gdp_share_of_world={y: rnd(ex["Y"][ix(y)] / ex["Yworld"][ix(y)], 3) for y in (2025, 2032, 2035, 2040)},
    us_dividend_2035=rnd(div_pa[i35], 0),
    row_own_dividend_2035_per_adult=rnd(0.45 * ex["permit_world"][i35] * 0.75 * 1e12 / 5e9, 0),      # READ: ~5bn adults in rest of world
    us_aid_2035_per_foreign_adult=rnd(Aid[i35] * 1e12 / 5e9, 0),
    us_aid_2032_per_foreign_adult=rnd(Aid[ix(2032)] * 1e12 / 5e9, 0),
    us_aid_2032_per_foreign_adult_ex_china_4bn=rnd(Aid[ix(2032)] * 1e12 / 4e9, 0),
    per_adult_treaty_claim_ratio_US_to_RoW=rnd((0.35 / 0.299) / (0.45 / 5.0), 1),
    share_sums={y: rnd(M.DIV_SHARE[ix(y)] + M.AID_SHARE[ix(y)], 2) for y in (2032, 2035, 2040)})
RES["political_economy"] = PE

# =============================== 6. robustness ===============================
PHI_STAR = M.calibrate_phi(0.90, 0.9)
CENTRAL = dict(pace=1.0, cap=4.0, sigma_Z=0.9, phi=PHI_STAR, sigma_T=sT, eta=0.8, lag=0.5, leak=0.0, div_share=0.75, housing=7.0, capture=1.0)
RANGES = dict(pace=(0.6, 1.0), cap=(2.0, 6.0), sigma_Z=(0.5, 1.1), phi=(0.10, 0.40), sigma_T=(0.5, 1.1), eta=(0.3, 0.9),
              lag=(0.0, 1.0), leak=(0.0, 0.5), div_share=(0.25, 0.75), housing=(2.0, 40.0), capture=(0.2, 1.0))
def headline(q):
    b, g = M.paths(q["pace"], cap=q["cap"]); o = M.run_growth(b, g, {"sigma_Z": q["sigma_Z"], "phi": q["phi"], "sigma_T": q["sigma_T"]})
    pp = M.permit_block(o, eta=q["eta"], lag=q["lag"], leak=q["leak"]); i = ix(2035)
    Yw = pp["Ywin"][i]; R = pp["R"][i]; D = q["div_share"] * R; W = (1 - ALPHA_CAP) * o["sH"][i] / o["sH"][0] * Yw   # wage share scaled from today's 57%
    y, _ = M.household_year(pop, lab_sh, cap_sh, Yw, W, R, D, 299.0, concept="explorer", capture=q["capture"])
    s = M.ineq(pop[0], y)
    y0 = o["Y"][0] / 270.7 * 1e6; mr = (Yw / 299.0) / (o["Y"][0] / 270.7)
    pidx = M.ces_price_index(M.BUDGET["mid40"], np.array([1.0, 1.0, q["housing"] ** min(1.0, math.log(max(mr, 1.0001)) / math.log(15.6)), max(mr, 1e-6)]), 0.5)
    ce = (s["median"] / base_s["median"] * (30.6 / o["Y"][0])) / pidx
    return dict(dividend_2035=D * 1e12 / 299e6, b50_share=s["b50"], top1_share=s["top1"], top01_to_median=s["top01_to_median"],
                median_CE_multiple=ce, permit_over_GDP=R / Yw, growth_2032_37=(o["Y"][ix(2037)] / o["Y"][ix(2032)]) ** 0.2 - 1, GDP_2035=o["Y"][i])
cen = headline(CENTRAL)
RB = {"central_params": {k: rnd(v) for k, v in CENTRAL.items()}, "central": {k: rnd(v, 4) for k, v in cen.items()}}
torn = {}
for k, (lo, hi) in RANGES.items():
    a_, b_ = headline({**CENTRAL, k: lo}), headline({**CENTRAL, k: hi})
    torn[k] = dict(lo=lo, hi=hi, dividend=(rnd(a_["dividend_2035"], 0), rnd(b_["dividend_2035"], 0)), b50=(rnd(a_["b50_share"], 3), rnd(b_["b50_share"], 3)),
                   median_CE=(rnd(a_["median_CE_multiple"], 2), rnd(b_["median_CE_multiple"], 2)), growth=(rnd(a_["growth_2032_37"], 2), rnd(b_["growth_2032_37"], 2)))
RB["tornado"] = torn
rng = np.random.default_rng(20261201); NDRAW = 4000; draws = []
for _ in range(NDRAW):
    q = {k: rng.uniform(*RANGES[k]) for k in RANGES}; h = headline(q); h.update(q); draws.append(h)
col = lambda k: np.array([d[k] for d in draws])
qs = lambda k: {f"p{p}": rnd(np.percentile(col(k), p), 4) for p in (5, 25, 50, 75, 95)}
b50_peak = float(np.nanmax(wid["b50"])) / 100
RB["monte_carlo"] = dict(n=NDRAW, dividend_2035=qs("dividend_2035"), b50_share=qs("b50_share"), top1_share=qs("top1_share"),
    median_CE_multiple=qs("median_CE_multiple"), growth_2032_37=qs("growth_2032_37"), permit_over_GDP=qs("permit_over_GDP"),
    P_dividend_ge_1M=rnd(np.mean(col("dividend_2035") >= 1e6)), P_dividend_ge_100K=rnd(np.mean(col("dividend_2035") >= 1e5)),
    P_dividend_ge_30K=rnd(np.mean(col("dividend_2035") >= 3e4)),
    P_b50_share_above_postwar_peak=rnd(np.mean(col("b50_share") > b50_peak)), postwar_peak_b50=rnd(b50_peak, 4),
    P_median_CE_ge_2x=rnd(np.mean(col("median_CE_multiple") >= 2)), P_median_CE_below_1=rnd(np.mean(col("median_CE_multiple") < 1)),
    P_growth_ge_50pct=rnd(np.mean(col("growth_2032_37") >= 0.5)))
# rank correlations: which inputs drive the dividend
from scipy.stats import spearmanr
RB["spearman_with_dividend"] = {k: rnd(spearmanr(col(k), col("dividend_2035"))[0], 2) for k in RANGES}
RB["spearman_with_b50_share"] = {k: rnd(spearmanr(col(k), col("b50_share"))[0], 2) for k in RANGES}
# single-assumption flips
flips = {}
for k, v in (("sigma_T", 0.2), ("sigma_Z", 0.5), ("lag", 1.0), ("leak", 0.5), ("div_share", 0.25), ("eta", 0.3), ("pace", 0.6), ("cap", 2.0)):
    h = headline({**CENTRAL, k: v}); flips[f"{k}={v}"] = dict(dividend_2035=rnd(h["dividend_2035"], 0), b50_share=rnd(h["b50_share"], 3), growth=rnd(h["growth_2032_37"], 2), median_CE=rnd(h["median_CE_multiple"], 2))
RB["single_assumption_flips"] = flips
RES["robustness"] = RB

fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
ks = sorted(RANGES, key=lambda k: abs(math.log10(max(torn[k]["dividend"][1], 1) / max(torn[k]["dividend"][0], 1))))
for n, k in enumerate(ks):
    lo, hi = torn[k]["dividend"]; ax[0].barh(n, math.log10(max(hi, 1)) - math.log10(max(lo, 1)), left=math.log10(max(lo, 1)), color="tab:red" if hi < lo else "tab:blue")
ax[0].axvline(math.log10(cen["dividend_2035"]), c="k", ls=":"); ax[0].set_yticks(range(len(ks))); ax[0].set_yticklabels([f"{k} [{RANGES[k][0]:g}..{RANGES[k][1]:g}]" for k in ks], fontsize=8)
ax[0].set_xlabel("log10 of 2035 dividend per adult ($)"); ax[0].set_title("Tornado: 2035 dividend (this paper's model)"); ax[0].grid(alpha=.3)
ax[1].hist(np.log10(np.maximum(col("dividend_2035"), 1)), bins=60, color="tab:gray")
for v, c, l in ((1e6, "r", "$1M (Plan A)"), (1e5, "orange", "$100K"), (50e3, "g", "today's median income")): ax[1].axvline(math.log10(v), c=c, label=l)
ax[1].set_xlabel("log10 of 2035 dividend per adult ($)"); ax[1].set_title(f"Monte Carlo, {NDRAW} draws over 11 parameters"); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_robustness.png"), dpi=130); plt.close()

# =============================== 7. Plan A-prime ===============================
AP = {}
DIV_PRIME = np.array([0.0 if y < 2032 else 0.60 for y in YEARS])          # fixed, chartered share from day one (vs 25% -> 75% -> 60%)
div_prime = DIV_PRIME * R_us * 1e12 / (ex["adults"] * 1e6)
AP["dividend_per_adult"] = {y: dict(planA=rnd(div_pa[ix(y)], 0), prime=rnd(div_prime[ix(y)], 0)) for y in (2032, 2033, 2034, 2035, 2037, 2040)}
for nm, wg in (("worker_60K", 60e3), ("professional_250K", 250e3)):
    for td in (2028, 2030):
        AP[f"{nm}|displaced_{td}"] = dict(planA=shortfall(wg, td)["cumulative_shortfall"], prime=shortfall(wg, td, 0.75, div_prime)["cumulative_shortfall"],
                                          planA_years_below=shortfall(wg, td)["years_below_old_wage"], prime_years_below=shortfall(wg, td, 0.75, div_prime)["years_below_old_wage"])
c_prime = np.zeros(16)
for t, y in enumerate(YEARS):
    if 2028 <= y <= 2034: c_prime[t] = displaced_E[t] * 1e6 * max(0.75 * WBAR - div_prime[t], 0.0) / 1e12
AP["bridge_cost_early_calendar_T"] = {y: rnd(c_prime[ix(y)], 2) for y in range(2028, 2035)}
AP["bridge_total_T"] = rnd(c_prime.sum(), 1)
AP["residual_share_prime"] = {y: rnd(1 - 0.60 - M.AID_SHARE[ix(y)], 2) for y in (2032, 2035, 2040)}
def expected_div(hazard, keep_frac=0.25 / 0.75, years=range(2033, 2041), div=div_pa):
    surv = 1.0; tot = 0.0; full = 0.0
    for y in years:
        surv *= (1 - hazard); tot += div[ix(y)] * (surv + (1 - surv) * keep_frac); full += div[ix(y)]
    return tot / full
AP["expected_share_of_promised_dividends_2033_40"] = {f"hazard={h}": rnd(expected_div(h), 3) for h in (0.005, 0.03, 0.10, 0.20)}   # ASSUMED hazards
AP["prob_diverted_by_2040"] = {f"hazard={h}": rnd(1 - (1 - h) ** 8, 3) for h in (0.005, 0.03, 0.10, 0.20)}
yP, sP = M.household_year(pop, lab_sh, cap_sh, ex["Ywin"][i35], ex["human_share"][i35] * ex["Ywin"][i35], R_us[i35], 0.60 * R_us[i35], ex["adults"][i35], concept="explorer")
AP["inequality_2035_prime"] = {k: rnd(v, 4) for k, v in M.ineq(pop[0], yP).items()}
y4, _ = M.household_year(pop, lab_sh, cap_sh, ex["Ywin"][-1], ex["human_share"][-1] * ex["Ywin"][-1], R_us[-1], 0.60 * R_us[-1], ex["adults"][-1], concept="explorer")
AP["inequality_2040_prime"] = {k: rnd(v, 4) for k, v in M.ineq(pop[0], y4).items()}
# permit design fix: forward auctions with delivery lag priced in -> revenue under lag 0.5 / 1 in this paper's model
om = M.run_growth(*M.paths(1.0), {"sigma_Z": 0.9, "phi": PHI_STAR})
AP["matched_model"] = dict(phi_star=rnd(PHI_STAR), growth_by_year=dict(zip(YEARS[:-1], arr(om["g"][:-1], 2))), multiple_2040=rnd(om["Y"][-1] / om["Y"][0], 0),
    r=dict(zip(YEARS, arr(om["r"], 2))), fixed_share=dict(zip(YEARS, arr(om["sZ"], 2))), human_share=dict(zip(YEARS, arr(om["sH"], 3))), machine_share=dict(zip(YEARS, arr(om["sN"], 2))),
    permit_over_GDP={f"lag={l}": dict(zip(YEARS[7:], arr(M.permit_block(om, lag=l)["R_over_Ywin"][7:], 2))) for l in (0.0, 0.5, 1.0)},
    permit_over_GDP_lag0_r5pct=dict(zip(YEARS[7:], arr(M.permit_block(om, lag=0.0, r_override=0.05)["R_over_Ywin"][7:], 2))),
    permit_over_GDP_lag1_myopic=dict(zip(YEARS[7:], arr(M.permit_block(om, lag=1.0, horizon=1)["R_over_Ywin"][7:], 2))))
sv = M.deal_survival(); sd = M.deal_survival(dissolution_only=True)
AP["authors_deal_survival"] = dict(p_no_decline={y: rnd(sv[y], 3) for y in (2032, 2035, 2038, 2040)}, p_not_dissolved={y: rnd(sd[y], 3) for y in (2032, 2035, 2038, 2040)})
AP["expected_share_of_promised_dividends_if_dissolution_ends_them"] = rnd(sum(div_pa[ix(y)] * sd[y] for y in range(2032, 2041)) / sum(div_pa[ix(y)] for y in range(2032, 2041)), 3)
RES["planA_prime"] = AP

# Referee revision block (added 2026-12-01; see CHANGELOG.md). Adds RES["referee_revision"]; changes nothing above.
exec(open(os.path.join(ROOT, "code", "referee_checks.py")).read())

# Comparative arm (added 2026-12-01; see CHANGELOG.md). Adds RES["comparison"] and figures 6-9; changes nothing above.
exec(open(os.path.join(ROOT, "code", "compare.py")).read())

json.dump(RES, open(os.path.join(ROOT, "results.json"), "w"), indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
print("OK: wrote results.json and", len(os.listdir(FIG)), "figures")
