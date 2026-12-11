# Referee pass on the collectability arm (1 December 2026).  exec'd at the end of collect.py.
# Adds RES["collectability_referee"] and COLLECT-REFEREE-TABLES.md.  Changes no earlier number: every sensitivity
# replaces a parameter entry, clears the two run caches, computes, then restores the entry and clears the caches again.
import copy as _cp
QF = {}
def _clear(): _CW.clear(); _SC.clear()
class _Sens:
    """Temporarily replace entries of LV / PM (never mutating the nested dicts that results.json already references)."""
    def __init__(self, lv=None, pm=None): self.lv, self.pm = lv or {}, pm or {}
    def __enter__(self):
        self.olv = {k: LV[k] for k in self.lv}; self.opm = {k: PM[k] for k in self.pm}
        LV.update(self.lv); PM.update(self.pm); _clear()
    def __exit__(self, *a): LV.update(self.olv); PM.update(self.opm); _clear()

# ------------------------------------------------------------------ R1. break-even recomputed without the search routine or the plan cache
def _be_direct(pl, wk, pc, regime, lag=1.0):
    """Grid search on direct col_run calls (step 2 points, linear interpolation), not brentq and not S()."""
    sp = plan_spec(pl, lag)
    a = summarize(col_run(pname=wk[0], cap=wk[1], decay=wk[2], churn=wk[3], pc=pc, regime=regime, lag=lag, kind="planA"))[MED]
    prev = None
    for i in range(0, 51):
        lam = i / 50.0
        v = summarize(col_run(pname=wk[0], cap=wk[1], decay=wk[2], churn=wk[3], pc=pc, regime=regime, lag=lag, lam=lam, **sp))[MED] - a
        if v <= 0:
            if prev is None: return 0.0
            return float(prev[0] + (lam - prev[0]) * prev[1] / (prev[1] - v))
        prev = (lam, v)
    return 1.0
_r1 = {}
for reg in TREATY:
    for pl in ("levy_full", "levy_pay"):
        for pc in (None,) + CASES:
            mine = {wname(w): rnd(_be_direct(pl, w, pc, reg), 3) for w in KEYW}
            theirs = BE[reg]["lag=1.0"][pl]["by_permit_case"][pc or "no leak"]["cap_worlds"]
            _r1[f"{reg}|{pl}|permit {pc or 'no leak'}"] = dict(recomputed=mine, reported={k: theirs[k] for k in mine}, max_abs_difference=rnd(max(abs(mine[k] - theirs[k]) for k in mine), 3))
QF["break_even_recomputed_one_year_lag"] = _r1
QF["break_even_recomputed_max_abs_difference"] = max(v["max_abs_difference"] for v in _r1.values())

# ------------------------------------------------------------------ R2. is "matched size" matched year by year?
def _prof(name, lag=1.0, **kw):
    r = col_run(pname=REFW[0], cap=REFW[1], decay=REFW[2], churn=REFW[3], lag=lag, **dict(plan_spec(name, lag), **kw))
    return r, {str(YEARS[t]): rnd(float(r["eq_cash"][t] / r["wd"]["Yw"][t]), 4) for t in W32_}
_pa, _pap = _prof("planA"); _lf, _lfp = _prof("levy_full"); _lp, _lpp = _prof("levy_pay")
QF["paid_to_households_share_of_GDP_by_year_one_year_lag"] = dict(planA=_pap, levy_full=_lfp, levy_pay=_lpp)
# alternative matching: equal weight on each year 2032-40 (the welfare metric is a geometric mean over years, i.e. equal year weights;
# the section's matching is a GDP-weighted sum, which the last two years dominate)
def _yrmean(r, key): return float(np.mean([r[key][t] / r["wd"]["Yw"][t] for t in W32_]))
_tA, _pA = _yrmean(_pa, "take"), _yrmean(_pa, "eq_cash")
_f_full = lambda v: _yrmean(col_run("levy", *REFW, tau=v, payout=PS_C, lag=1.0), "take") - _tA
_f_pay = lambda v: _yrmean(col_run("levy", *REFW, tau=v, lag=1.0), "eq_cash") - _pA
_alt_full, _alt_pay = _cbq(_f_full, 0.002, 0.98, xtol=1e-6), _cbq(_f_pay, 0.002, 0.98, xtol=1e-6)
def _own4(tau, payout, lc, pc, regime="near-global"):
    out = []
    for w in KEYW:
        a = summarize(col_run(pname=w[0], cap=w[1], decay=w[2], churn=w[3], pc=pc, regime=regime, lag=1.0, kind="planA"))[MED]
        b = summarize(col_run(pname=w[0], cap=w[1], decay=w[2], churn=w[3], lc=lc, pc=pc, regime=regime, lag=1.0, kind="levy", tau=tau, payout=payout))[MED]
        out.append(b / a)
    return [rnd(min(out), 3), rnd(max(out), 3), sum(1 for x in out if x > 1.0001)]
QF["matching_convention"] = dict(
    planA_mean_of_yearly_collected_share=rnd(_tA, 4), planA_mean_of_yearly_paid_share=rnd(_pA, 4),
    planA_GDP_weighted_collected_share=rnd(SIZE[1.0]["planA_collects"], 4), planA_GDP_weighted_paid_share=rnd(SIZE[1.0]["planA_pays"], 4),
    levy_rate_full_match_equal_year_weights=rnd(_alt_full, 4), levy_rate_payout_match_equal_year_weights=rnd(_alt_pay, 4),
    levy_rate_full_match_reported=rnd(SIZE[1.0]["ordinary"]["full"], 4), levy_rate_payout_match_reported=rnd(SIZE[1.0]["ordinary"]["pay"], 4),
    own4_ratio_min_max_wins={f"{nm}|{lab}": _own4(tau, po, c, c) for nm, tau, po in (("full match, reported rate", SIZE[1.0]["ordinary"]["full"], PS_C), ("full match, equal-year rate", _alt_full, PS_C),
        ("payout match, reported rate", SIZE[1.0]["ordinary"]["pay"], None), ("payout match, equal-year rate", _alt_pay, None)) for lab, c in (("no leak", None), ("central both", "central"))})

# ------------------------------------------------------------------ R3. win counts with a margin (a 1 percent win in this model is a tie)
def _margin(pl, worlds, band=0.05, **kw):
    rr = [S(pl, w, **kw)[MED] / S("planA", w, **kw)[MED] for w in worlds]
    return [sum(1 for x in rr if x > 1 + band), sum(1 for x in rr if 1 - band <= x <= 1 + band), sum(1 for x in rr if x < 1 - band)]
_NOCAP = [w for w in WORLDS if not w[1]]; _OTH = [w for w in CAPW if w[0] != "planA"]
_r3 = {}
for reg in TREATY:
    for pl in ("levy_full", "levy_pay"):
        for lc in (None,) + CASES:
            for pc in (None,) + CASES:
                if (lc is None) != (pc is None): continue
                kw = dict(lc=lc, pc=pc, regime=reg, lag=1.0)
                _r3[f"{reg}|{pl}|levy {lc or 'no leak'}|permit {pc or 'no leak'}"] = dict(no_cap_16_levy_ahead_tie_planA_ahead=_margin(pl, _NOCAP, **kw),
                    other_cap_12=_margin(pl, _OTH, **kw), authors_pace_cap_4=_margin(pl, KEYW, **kw), authors_pace_cap_4_ratio=[rnd(min(S(pl, w, **kw)[MED] / S("planA", w, **kw)[MED] for w in KEYW), 3), rnd(max(S(pl, w, **kw)[MED] / S("planA", w, **kw)[MED] for w in KEYW), 3)])
QF["counts_with_5pct_margin_one_year_lag"] = _r3
QF["section13_levy_25pct_from_2029_with_5pct_margin"] = {f"{reg}|levy {c or 'no leak'}|permit {c or 'no leak'}": dict(no_cap_16=_margin("levy25", _NOCAP, lc=c, pc=c, regime=reg, lag=1.0), other_cap_12=_margin("levy25", _OTH, lc=c, pc=c, regime=reg, lag=1.0),
    authors_pace_cap_4=_margin("levy25", KEYW, lc=c, pc=c, regime=reg, lag=1.0)) for reg in TREATY for c in (None,) + CASES}
QF["no_cap_worlds_levy_over_no_plan_ratio_central"] = {pl: [rnd(min(S(pl, w, lc="central", pc="central")[MED] / S("none", w)[MED] for w in _NOCAP), 3), rnd(max(S(pl, w, lc="central", pc="central")[MED] / S("none", w)[MED] for w in _NOCAP), 3)] for pl in ("levy_full", "levy_pay")}

# ------------------------------------------------------------------ R4. sensitivities the section did not run
def _line(regime="near-global", lc="central", pc="central", G=8.0):
    out = {}
    for pl in ("levy_full", "levy_pay"):
        kw = dict(lc=lc, pc=pc, regime=regime, lag=1.0, G=G)
        rr = [S(pl, w, **kw)[MED] / S("planA", w, **kw)[MED] for w in KEYW]
        out[pl] = dict(all_32=h2h(pl, "planA", WORLDS, **kw), cap_16=h2h(pl, "planA", CAPW, **kw), authors_pace_cap_4=h2h(pl, "planA", KEYW, **kw), authors_pace_cap_ratio=[rnd(min(rr), 3), rnd(max(rr), 3)],
                       break_even_authors_pace=[rnd(min(breakeven(pl, w, pc, regime, G=G) for w in KEYW), 3), rnd(max(breakeven(pl, w, pc, regime, G=G) for w in KEYW), 3)])
    w_ = col_world("planA", True, False, G=G, pc=pc, regime=regime); w0 = col_world("planA", True, False, G=G)
    out["permit_money_collected_over_no_leak"] = rnd(float(w_["R"][W32_].sum() / w0["R"][W32_].sum()), 3); out["off_book_share_of_stock_2040"] = rnd(float(w_["xs"][-1]), 3)
    out["levy_uncollected_blended"] = {pl: rnd(blended(plan_spec(pl, 1.0)["tau"], lc, regime, _wm, _wt), 3) for pl in ("levy_full", "levy_pay")}
    return out
_same = lambda v: dict(low=v, central=v, high=v)
SENS = {}
SENS["as reported (central both, near-global, one-year lag, 8x)"] = _line()
# (a) the levy sits on top of the existing 10 percent effective capital tax, so the whole of its rate is a new gap against a haven; the section subtracted 5 points
with _Sens(lv=dict(TAU_HAVEN=0.0)):
    SENS["levy stacks on existing tax: whole rate is the gap to a haven"] = _line()
    QF["levy_leakage_if_whole_rate_is_the_gap"] = {reg: {c: {f"{t:.3f}": rnd(blended(t, c, reg, _wm, _wt), 3) for t in (SIZE[1.0]["ordinary"]["pay"], SIZE[1.0]["ordinary"]["full"], 0.26, 0.41)} for c in CASES} for reg in ("none", "near-global")}
# (b) the permit-to-cost ratio: 1.0 (the feasible timing cuts the permit's value by more than half) and 10 (build costs fall; the model's own ratio is far higher)
for rho in (1.0, 5.0, 10.0):
    with _Sens(pm=dict(RHO=rho)): SENS[f"permit worth {rho:g}x build cost (reported: 2.5x)"] = _line()
# (c) the 12 percent cigarette anchor is the UK's, where total tax is 83.72 percent of the retail price of the most sold brand
# (READ-X: WHO report on the global tobacco epidemic 2023, UK country profile, search excerpt), i.e. 5.1 times the untaxed price, not 2
UK_RATIO = 0.8372 / (1 - 0.8372)
with _Sens(pm=dict(s2=dict(low=0.02, central=0.12 / (UK_RATIO / 2.0) ** 0.5, high=0.35 / (UK_RATIO / 2.0) ** 0.5))): SENS["cigarette anchor placed at the UK's own tax-to-cost ratio (5.1x, not 2x)"] = _line()
# (d) hidden machines cannot replicate (chips need a fab; the authors' controls are on inputs): leakage is the seed only
with _Sens(pm=dict(phi=_same(0.0))):
    SENS["hidden machines cannot replicate (input control holds)"] = _line(); SENS["hidden machines cannot replicate, permit leakage high"] = _line(pc="high")
    SENS["hidden machines cannot replicate, 16x"] = _line(G=16.0)
# (e) the authors' own detection odds for a concealed state project (20 to 85 percent within three years: roughly 7 to 45 percent a year) in place of 80/50/25
with _Sens(pm=dict(h=_same(0.15))):
    SENS["seizure 15 percent a year (authors' covert-project detection odds, mid)"] = _line(); SENS["seizure 15 percent a year, 16x"] = _line(G=16.0)
with _Sens(pm=dict(h=_same(0.15), phi=_same(1.0))): SENS["seizure 15 percent a year and hidden machines replicate freely"] = _line()
# (f) one treaty, one strength.  Strong: a treaty able to cap machines also closes 90 percent of the tax gap.  Weak: a treaty as leaky as the minimum tax also has outside production.
with _Sens(lv=dict(k=dict(LV["k"], **{"near-global": _same(0.90)}))): SENS["treaty strong for both (tax gap 90 percent closed in every case)"] = _line(); SENS["treaty strong for both, levy leakage high"] = _line(lc="high")
with _Sens(pm=dict(s_out=dict(PM["s_out"], **{"near-global": PM["s_out"]["US+China"]}))): SENS["treaty weak for both (outside production 0/5/15 percent under near-global too)"] = _line()
# (g) carve-outs are the one channel the record documents for quotas (89 percent of EU refrigerant quota free) and not for a new levy: permit 30 percent, levy 10
SENS["levy leakage central, permit high"] = _line(pc="high"); SENS["levy leakage high, permit central"] = _line(lc="high")
# (h) an entity-level accrual levy on a few very large firms: non-compliance at the 4/6/12 gradient of visible income, not 4/12/25
with _Sens(lv=dict(n=dict(low=0.01, central=0.06, high=0.12))): SENS["levy non-compliance at the visible-income rates (1/6/12 percent)"] = _line()
QF["sensitivities"] = SENS
# the three assumptions that move the own-world break-even most, one at a time and together (payout-match levy, near-global, one-year lag)
QF["break_even_range_all_permit_cases_one_year_lag"] = {reg: {pl: [min(BE[reg]["lag=1.0"][pl]["by_permit_case"][c]["authors_pace_min"] for c in ("no leak",) + CASES), max(BE[reg]["lag=1.0"][pl]["by_permit_case"][c]["authors_pace_max"] for c in ("no leak",) + CASES)] for pl in ("levy_full", "levy_pay")} for reg in TREATY}
QF["break_even_by_world_central_permit_near_global"] = {pl: BE["near-global"]["lag=1.0"][pl]["by_permit_case"]["central"]["cap_worlds"] and {k: v for k, v in BE["near-global"]["lag=1.0"][pl]["by_permit_case"]["central"]["cap_worlds"].items() if k.startswith("planA|")} for pl in ("levy_full", "levy_pay")}
RES["collectability_referee"] = QF

# ------------------------------------------------------------------ tables
_pc = lambda x, d=0: f"{100 * x:.{d}f}%"
T = ["# Referee tables for the collectability arm (generated; do not edit)", "",
     "Source: `results.json -> collectability_referee`, written by `code/collect_referee.py`. Method: TECHNICAL.md; history: CHANGELOG.md.", ""]
T += ["## KR1. Break-even recomputed", "", "Grid search on direct model calls (no root-finder, no plan cache), one-year lag. Largest absolute difference from table K6 over 64 cells: "
      + _pc(QF["break_even_recomputed_max_abs_difference"], 1) + " of the levy.", ""]
T += ["Range across all four permit cases (table K6 quotes single rows): " + "; ".join(f"{reg}, {PLAB[pl].split(',')[0]} {'full' if pl == 'levy_full' else 'payout'} match {_pc(v[0])} to {_pc(v[1])}" for reg, d in QF["break_even_range_all_permit_cases_one_year_lag"].items() for pl, v in d.items()) + ".", ""]
T += ["## KR2. Is matched size matched year by year?", "", "Share of each year's GDP paid to households, Plan A's own world, one-year lag, no leakage.", "", "| Plan | " + " | ".join(str(YEARS[t]) for t in W32_) + " |", "|---|" + "---|" * len(W32_)]
for nm, lab in (("planA", "Plan A"), ("levy_full", "Levy, full match"), ("levy_pay", "Levy, payout match")):
    T.append(f"| {lab} | " + " | ".join(_pc(QF["paid_to_households_share_of_GDP_by_year_one_year_lag"][nm][str(YEARS[t])], 1) for t in W32_) + " |")
mc = QF["matching_convention"]
T += ["", f"The section matches the GDP-weighted sum over 2032-40 (Plan A collects {_pc(mc['planA_GDP_weighted_collected_share'],1)}, pays {_pc(mc['planA_GDP_weighted_paid_share'],1)}); the welfare measure weights each year equally. "
      f"Matching the equal-weighted mean of yearly shares instead (Plan A collects {_pc(mc['planA_mean_of_yearly_collected_share'],1)}, pays {_pc(mc['planA_mean_of_yearly_paid_share'],1)}) needs a levy of {_pc(mc['levy_rate_full_match_equal_year_weights'],1)} (full match; reported {_pc(mc['levy_rate_full_match_reported'],1)}) or {_pc(mc['levy_rate_payout_match_equal_year_weights'],1)} (payout match; reported {_pc(mc['levy_rate_payout_match_reported'],1)}).", "",
      "| Levy | Leakage | Welfare ratio to Plan A in its four worlds, lowest to highest | Levy ahead, of 4 |", "|---|---|---|---|"]
for k, v in mc["own4_ratio_min_max_wins"].items(): T.append(f"| {k.split('|')[0]} | {k.split('|')[1]} | {v[0]:.2f} to {v[1]:.2f} | {v[2]} |")
T += ["", "## KR3. Win counts with a 5 percent margin", "", "One-year lag. Each cell: levy ahead by more than 5 percent / within 5 percent / Plan A ahead by more than 5 percent (median welfare 2028-40).", "",
      "| Coordination | Rival | Levy leakage | Permit leakage | 16 no-cap worlds (Plan A pays nothing) | 12 other cap worlds | 4 cap worlds at the authors' pace | ratio there |", "|---|---|---|---|---|---|---|---|"]
for k, v in QF["counts_with_5pct_margin_one_year_lag"].items():
    reg, pl, lc, pc = k.split("|"); f = lambda a: " / ".join(str(x) for x in a)
    T.append(f"| {reg} | {'full match' if pl == 'levy_full' else 'payout match'} | {lc[5:]} | {pc[7:]} | {f(v['no_cap_16_levy_ahead_tie_planA_ahead'])} | {f(v['other_cap_12'])} | {f(v['authors_pace_cap_4'])} | {v['authors_pace_cap_4_ratio'][0]:.2f} to {v['authors_pace_cap_4_ratio'][1]:.2f} |")
T += ["", "Section 13's levy at its own scale (25 percent from 2029, all paid out), same leakage case on both sides, same three columns: " + "; ".join(f"{k.replace('|', ', ')}: {' / '.join(map(str, v['no_cap_16']))}, {' / '.join(map(str, v['other_cap_12']))}, {' / '.join(map(str, v['authors_pace_cap_4']))}" for k, v in QF["section13_levy_25pct_from_2029_with_5pct_margin"].items()) + "."]
T += ["", "## KR4. Sensitivities the section did not run", "", "Central leakage on both sides, near-global, one-year lag, free growth 8x unless the row says otherwise. Each levy cell: wins of 32 / of 16 cap worlds / of the 4 at the authors' pace [welfare ratio there]; break-even there.", "",
      "| Change | Permit money collected, share of no-leak | Off-book share of machines, 2040 | Levy uncollected (full / payout rate) | Levy, full match | Levy, payout match |", "|---|---|---|---|---|---|"]
for k, v in SENS.items():
    c = lambda pl: f"{v[pl]['all_32'][0]} / {v[pl]['cap_16'][0]} / {v[pl]['authors_pace_cap_4'][0]} [{v[pl]['authors_pace_cap_ratio'][0]:.2f} to {v[pl]['authors_pace_cap_ratio'][1]:.2f}]; {_pc(v[pl]['break_even_authors_pace'][0])} to {_pc(v[pl]['break_even_authors_pace'][1])}"
    T.append(f"| {k} | {_pc(v['permit_money_collected_over_no_leak'])} | {_pc(v['off_book_share_of_stock_2040'])} | {_pc(v['levy_uncollected_blended']['levy_full'])} / {_pc(v['levy_uncollected_blended']['levy_pay'])} | {c('levy_full')} | {c('levy_pay')} |")
lk = QF["levy_leakage_if_whole_rate_is_the_gap"]
T += ["", "Levy uncollected (blended base, low / central / high) if the whole statutory rate is the gap to a haven: " + "; ".join(f"{reg}: " + ", ".join(f"at {float(t)*100:.1f}% {_pc(lk[reg]['low'][t])} / {_pc(lk[reg]['central'][t])} / {_pc(lk[reg]['high'][t])}" for t in lk[reg]["low"]) for reg in lk) + ".", ""]
open(os.path.join(ROOT, "COLLECT-REFEREE-TABLES.md"), "w").write("\n".join(T) + "\n")

# Site arm (added 2026-12-01).  Adds RES["site"]; changes nothing above.
exec(open(os.path.join(ROOT, "code", "site_arm.py")).read())
