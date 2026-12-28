# What building and running the machines costs in the four main worlds: a named sensitivity, off in every published
# figure.  exec'd at the end of site_arm.py after hidden_arm.py, so it runs in the site's configuration.  Adds site/machine_costs only;
# restores its switch.  Mechanism and sources: compare.py MCOST block.
_RC_NET = 1.0 - AUTO_COST_ENERGY
_RC_SET = {
    "off": None,
    "low": ("share", AUTO_COST_RANGE["low"] * _RC_NET, "used_up"),
    "central": ("share", AUTO_COST_RANGE["central"] * _RC_NET, "used_up"),
    "high": ("share", AUTO_COST_RANGE["high"] * _RC_NET, "used_up"),
    "high_with_power": ("share", AUTO_COST_RANGE["high"], "used_up"),      # the high share with nothing taken off for power: counts power twice, as a bound
    "suppliers": ("share", AUTO_COST_RANGE["central"] * _RC_NET, "suppliers"),
    "ordinary_return": ("ordinary_return", 1 - (1 - MCOST_DECAY) * (1 - MCOST_PRICE_FALL), "used_up"),
    "ordinary_return_fast": ("ordinary_return", 1 - (1 - MCOST_DECAY) * (1 - MCOST_PRICE_FALL_FAST), "used_up"),
    "model_return": ("model_return", 0.0, "used_up"),
    "per_new_machine": ("per_new_machine", 0.05, "used_up"),
}
_RC_YRS = (2030, 2035, 2040)
_RC_PATHS = {}      # every household's yearly path, for the worst year of the loss (not stored)
_RC_WCLS = ("entry_worker", "median_worker", "no_assets", "displaced_professional", "retiree")
def _rc_set(name):
    global CONSENSUS
    MCOST[0] = _RC_SET[name]; _WCACHE.clear(); _GDPN.clear(); CONSENSUS = None; run_plan(PLANS["none"], "cowen", False, False, False)      # the fund's 2027 price is set by buyers who know the costs

def _rc_world(wl, cap=False):
    wd = cmp_world(SITE_PACES[wl], cap, False); yw = wd["Yw"]; out = {}
    for y in _RC_YRS:
        t = ix(y); mg = float(wd.get("Mi_gross", wd["Mi"])[t]); yg = float(wd.get("Yw_gross", yw)[t]); c = float(wd["mcost"][t]) if "mcost" in wd else 0.0
        out[str(y)] = dict(machine_income_before_costs_share=rnd(mg / yg, 4), cost_share_of_machine_income=rnd(c / mg, 4), cost_share_of_output=rnd(c / yg, 4),
                           machine_share=rnd(float(wd["Mi"][t]) / float(yw[t]), 4), ordinary_capital_share=rnd(float(wd["Ki"][t]) / float(yw[t]), 4),
                           fixed_factor_share=rnd(float(wd["Zi"][t]) / float(yw[t]), 4), wage_share=rnd(float(wd["W"][t]) / float(yw[t]), 4),
                           return_on_capital=rnd(float(wd["r"][t]), 3), national_income_T=_sig(float(yw[t]), 5), wage_bill_T=_sig(float(wd["W"][t]), 5))
    return out

def _rc_peak(wl, cap):
    """The most machines earn of national income before costs, and the year."""
    wd = cmp_world(SITE_PACES[wl], cap, False); s = wd.get("Mi_gross", wd["Mi"]) / wd.get("Yw_gross", wd["Yw"]); t = int(np.argmax(s)); return dict(share=rnd(float(s[t]), 4), year=YEARS[t])

def _rc_run(sp, wl, key=None):
    pc = SITE_PACES[wl]; lc = "central" if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else None
    cls, pl = site_one(sp, pc, False, False, lc); res = _site_run(sp, pc, False, False, lc); wd = res["wd"]
    if key is not None: _RC_PATHS[key] = {k: np.array(cls[k][0][0], dtype=float) for k in SITE_CLASSES}
    return dict(households={k: _sig(cls[k][0][0][-1]) for k in SITE_CLASSES}, households_2035={k: _sig(cls[k][0][0][ix(2035)]) for k in SITE_CLASSES}, worst_year={k: _sig(np.nanmin(cls[k][0][0][W_YEARS])) for k in SITE_CLASSES},
                collected_share_of_income_2040=rnd(float(res["take"][-1] / wd["Yw"][-1]), 4), payment_per_adult_2040=_sig(float(res["eq_pa"][-1])), debt_over_income_2040=rnd(float(res["debt_gdp"][-1]), 3))

def _rc_pair(wl):
    """The composite over Altman's fund, run by run, as site/paired_composite_vs_altman, with the costs on both sides."""
    pc = SITE_PACES[wl]; acc = {c: {m: [] for m in ("in_2030", "in_2035", "in_2040", "worst_year_2028_40")} for c in SITE_CLASSES[:5]}
    for decay in (False, True):
        for churn in (False, True):
            for lc in (None, "low", "central", "high"):
                cA = site_one(SP_OWN["pick"][0][1], pc, decay, churn, lc)[0]
                for dB, spB in SP_OWN["altman"]:
                    if not decay and (spB.get("decay_stops_levy") or spB.get("vest_cut")): continue
                    cB = site_one(spB, pc, decay, churn, lc)[0]
                    for c in acc:
                        pa, pb_ = cA[c][0][0], cB[c][0][0]
                        for y in _PYEARS: acc[c][f"in_{y}"].append(float(pa[ix(y)] / pb_[ix(y)]))
                        acc[c]["worst_year_2028_40"].append(float(np.nanmin(pa[W_YEARS]) / np.nanmin(pb_[W_YEARS])))
    return {c: {m: dict(low=_sig(min(v)), middle=_sig(float(np.median(v))), high=_sig(max(v)), runs=len(v),
                        reading=("composite ahead in every paired run" if min(v) > 1.02 else "Altman's fund ahead in every paired run" if max(v) < 0.98 else "mixed or within 2 percent")) for m, v in ms.items()} for c, ms in acc.items()}

_RCO = {"note": ("What building and running the machines costs in the four main worlds: a named sensitivity, off in every published figure. "
                 "A share of machine income above its 2025 amount is spent on building, training, replacing and keeping up the machines. low, central, high: the "
                 "jobs-go-no-boom case's shares less the fifth of them that is power and sites, which energy and land owners already earn here; the spending is used "
                 "up. high_with_power: the high share with power left in, so power is counted twice. suppliers: the central amount goes to ordinary companies instead. ordinary_return: machines leave their owners only the return ordinary capital "
                 "earns, with today's fall in the price of computing; ordinary_return_fast: the same with better algorithms counted in the fall; model_return: the same with each machine's price falling as fast as what a machine earns falls in the run itself. per_new_machine: each "
                 "new machine costs 5 percent of what a machine earns in a year. crossing: the cost share, power left out, at which the land and resource tax "
                 "passes the composite in the explosive world. households: 2040 income as a multiple of the same household's 2025 income; the program holds, owners keep, a middling share escapes (as "
                 "site/human_services). worst_year: the lowest year of 2028-40. paired: the composite over Altman's fund in every paired run."),
        "settings": {k: dict(kind=v[0], value=rnd(v[1], 4), sink=v[2]) for k, v in _RC_SET.items() if v},
        "headline_share": dict(AUTO_COST_RANGE), "power_and_sites_part": AUTO_COST_ENERGY,
        "ordinary_return_inputs": dict(wear=MCOST_DECAY, price_fall=MCOST_PRICE_FALL, price_fall_fast=MCOST_PRICE_FALL_FAST),
        "worlds": {}, "worlds_with_cap": {}, "peak_machine_share": {}, "runs": {}, "ranks": {}, "ranks_2035": {}, "paired": {}, "unranked": sorted(_SG_UNRANKED)}
for _n in _RC_SET:
    _rc_set(_n)
    _RCO["worlds"][_n] = {wl: _rc_world(wl) for wl in SITE_PACES}
    _RCO["peak_machine_share"].setdefault(_n, {wl: {lab: _rc_peak(wl, cap) for lab, cap in (("no_cap", False), ("with_cap", True))} for wl in SITE_PACES})
    _RCO["worlds_with_cap"][_n] = {wl: _rc_world(wl, True) for wl in SITE_PACES}
    _RCO["runs"][_n] = {wl: {pk: _rc_run(SP_OWN[pk][0][1], wl, (_n, wl, pk)) for pk in SP_OWN} for wl in SITE_PACES}
    _RCO["ranks"][_n] = {wl: {c: _ii_rank({pk: _RCO["runs"][_n][wl][pk]["households"][c] for pk in SP_OWN}) for c in _SG_CLS} for wl in SITE_PACES}
    _RCO["ranks_2035"][_n] = {wl: {c: _ii_rank({pk: _RCO["runs"][_n][wl][pk]["households_2035"][c] for pk in SP_OWN}) for c in _SG_CLS} for wl in SITE_PACES}
    _RCO["paired"][_n] = {wl: _rc_pair(wl) for wl in SITE_PACES}
def _rc_gap(v, c, y, kind="share"):
    MCOST[0] = (kind, v, "used_up"); _WCACHE.clear()
    f = lambda pk: float(site_one(SP_OWN[pk][0][1], SITE_PACES["explosive"], False, False, "central")[0][c][0][0][ix(y)])
    return f("pick") / f("land_tax") - 1
def _rc_cross(c, y, kind="share", top=0.95):
    assert _rc_gap(0.0, c, y, kind) > 0 > _rc_gap(top, c, y, kind), "machine costs: no crossing"
    return rnd(_bq(lambda v: _rc_gap(v, c, y, kind), 0.0, top, xtol=1e-5), 4)
_RCO["crossing"] = {"no_assets_2040": _rc_cross("no_assets", 2040), "median_worker_2035": _rc_cross("median_worker", 2035)}
_RCO["crossing_build_price"] = {"no_assets_2040": _rc_cross("no_assets", 2040, "per_new_machine", 0.13), "median_worker_2035": _rc_cross("median_worker", 2035, "per_new_machine", 0.13)}
_rc_set("off")
_wd = cmp_world("planA", False, False); _qm = _wd["Mi"] / _wd["Yw"] * _wd["Y"] / np.cumprod(np.append(1.0, M.paths(1.0, cap=CP["G_UNCAPPED"])[1][:-1]))
_RCO["fall_in_earnings_per_machine_explosive"] = {str(y): rnd(1 - float(_qm[ix(y) + 1] / _qm[ix(y)]), 3) for y in (2032, 2035, 2039)}      # main run, no cap, from this year to the next
def _rc_worst(n, worlds):
    """The largest fall against the main run in any year of 2028-40, over every plan and all eight households."""
    b = None
    for wl in worlds:
        for pk in SP_OWN:
            for c in SITE_CLASSES:
                p1, p0 = _RC_PATHS[(n, wl, pk)][c], _RC_PATHS[("off", wl, pk)][c]
                for t in W_YEARS:
                    if np.isfinite(p1[t]) and np.isfinite(p0[t]) and (b is None or 1 - p1[t] / p0[t] > b[0]): b = (float(1 - p1[t] / p0[t]), YEARS[t], wl, pk, c)
    return dict(loss=rnd(b[0], 3), year=b[1], world=b[2], plan=b[3], household=b[4])
_RCO["largest_loss_any_year"] = {n: dict({wl: _rc_worst(n, (wl,)) for wl in SITE_PACES}, outside_explosive=_rc_worst(n, [w for w in SITE_PACES if w != "explosive"])) for n in _RC_SET if n != "off"}
def _rc_first(n):
    """First place in every year of 2028-40 for the three ranked households: what differs from the main run."""
    out = []
    for wl in SITE_PACES:
        for c in _SG_CLS:
            for t in W_YEARS:
                f = {m: sorted(k for k, v in _ii_rank({pk: _sig(_RC_PATHS[(m, wl, pk)][c][t]) for pk in SP_OWN}).items() if v == 1) for m in ("off", n)}
                if f["off"] != f[n]: out.append([wl, c, YEARS[t], f["off"], f[n]])
    return out
_RCO["first_place_changes_by_year"] = {n: _rc_first(n) for n in _RC_SET if n != "off"}

for _wl in SITE_PACES:      # the 'off' row is the published model
    for _pk in SP_OWN:
        for _c in SITE_CLASSES: assert _RCO["runs"]["off"][_wl][_pk]["households"][_c] == _HS["plans"]["off"][_wl][_pk][_c], f"machine costs: off-run differs {_wl} {_pk} {_c}"
    for _c in SITE_CLASSES[:5]:
        for _m, _v in _RCO["paired"]["off"][_wl][_c].items(): assert all(_v[k] == ST["paired_composite_vs_altman"]["own_scale"][_wl][_c][_m][k] for k in ("low", "middle", "high", "runs", "reading")), f"machine costs: off pairs differ {_wl} {_c} {_m}"
_RC_ON = [n for n in _RC_SET if n != "off"]
_RCO["change_vs_published"] = {n: {wl: {pk: {c: _hs_chg(_RCO["runs"][n][wl][pk]["households"][c], _RCO["runs"]["off"][wl][pk]["households"][c]) for c in SITE_CLASSES} for pk in SP_OWN} for wl in SITE_PACES} for n in _RC_ON}
_RCO["loss_vs_published"] = {n: {wl: {pk: {c: (None if v is None else rnd(-v, 3)) for c, v in d.items()} for pk, d in _RCO["change_vs_published"][n][wl].items()} for wl in SITE_PACES} for n in _RC_ON}      # positive = a fall, for the copy
_RCO["national_income_lost_2040"] = {n: {wl: rnd(1 - _RCO["worlds"][n][wl]["2040"]["national_income_T"] / _RCO["worlds"]["off"][wl]["2040"]["national_income_T"], 4) for wl in SITE_PACES} for n in _RC_ON}
_RCO["national_income_lost_with_cap"] = {y: {n: {wl: rnd(1 - _RCO["worlds_with_cap"][n][wl][y]["national_income_T"] / _RCO["worlds_with_cap"]["off"][wl][y]["national_income_T"], 4) for wl in SITE_PACES} for n in _RC_ON} for y in ("2035", "2040")}
_RCO["national_income_lost_2035"] = {n: {wl: rnd(1 - _RCO["worlds"][n][wl]["2035"]["national_income_T"] / _RCO["worlds"]["off"][wl]["2035"]["national_income_T"], 4) for wl in SITE_PACES} for n in _RC_ON}
_RCO["first_place"] = {n: {wl: {c: sorted(k for k, v in _RCO["ranks"][n][wl][c].items() if v == 1) for c in _SG_CLS} for wl in SITE_PACES} for n in _RC_SET}
_RCO["first_place_2035"] = {n: {wl: {c: sorted(k for k, v in _RCO["ranks_2035"][n][wl][c].items() if v == 1) for c in _SG_CLS} for wl in SITE_PACES} for n in _RC_SET}
_RCO["first_four"] = {n: {wl: {c: sorted(k for k, v in _RCO["ranks"][n][wl][c].items() if v <= 4) for c in _SG_CLS} for wl in SITE_PACES} for n in _RC_SET}
_RCO["rank_changes"] = {n: [[wl, c, pk, _RCO["ranks"]["off"][wl][c][pk], v] for wl in SITE_PACES for c in _SG_CLS for pk, v in _RCO["ranks"][n][wl][c].items() if v != _RCO["ranks"]["off"][wl][c][pk]] for n in _RC_ON}
_RCO["loss_2035"] = {n: {wl: {pk: {c: rnd(1 - _RCO["runs"][n][wl][pk]["households_2035"][c] / _RCO["runs"]["off"][wl][pk]["households_2035"][c], 3) for c in SITE_CLASSES} for pk in SP_OWN} for wl in SITE_PACES} for n in _RC_ON}
_RCO["paired_readings_changed"] = {n: [[wl, c, m, _RCO["paired"]["off"][wl][c][m]["reading"], v["reading"]] for wl in SITE_PACES for c in _RCO["paired"][n][wl] for m, v in _RCO["paired"][n][wl][c].items()
                                       if v["reading"] != _RCO["paired"]["off"][wl][c][m]["reading"]] for n in _RC_ON}
_RCO["largest_loss_outside_explosive_2040"] = {n: (lambda b: dict(loss=b[0], world=b[1], plan=b[2], household=b[3]))(max((v, wl, pk, c) for wl in SITE_PACES if wl != "explosive" for pk in SP_OWN for c, v in _RCO["loss_vs_published"][n][wl][pk].items() if v is not None)) for n in _RC_ON}
_RCO["largest_loss_outside_explosive_2035"] = {n: (lambda b: dict(loss=b[0], world=b[1], plan=b[2], household=b[3]))(max((v, wl, pk, c) for wl in SITE_PACES if wl != "explosive" for pk in SP_OWN for c, v in _RCO["loss_2035"][n][wl][pk].items())) for n in _RC_ON}
_RCO["largest_machine_share_outside_explosive_with_cap"] = {y: max(_RCO["worlds_with_cap"]["off"][wl][y]["machine_share"] for wl in SITE_PACES if wl != "explosive") for y in ("2030", "2035", "2040")}
_RCO["largest_machine_share_outside_explosive"] = {y: max(_RCO["worlds"]["off"][wl][y]["machine_share"] for wl in SITE_PACES if wl != "explosive") for y in ("2030", "2035", "2040")}
def _rc_lead(n, wl, c):
    """The composite over the best other ranked plan (2040, this household), less one."""
    h = {pk: _RCO["runs"][n][wl][pk]["households"][c] for pk in SP_OWN if pk not in _SG_UNRANKED}; return rnd(h["pick"] / max(v for k, v in h.items() if k != "pick") - 1, 4)
_RCO["composite_gap_to_land_tax"] = {n: {y: {c: rnd(_RCO["runs"][n]["explosive"]["pick"][k][c] / _RCO["runs"][n]["explosive"]["land_tax"][k][c] - 1, 4) for c in _SG_CLS} for y, k in (("2035", "households_2035"), ("2040", "households"))} for n in _RC_SET}
_RCO["composite_behind_land_tax"] = {n: {y: {c: rnd(-v, 4) for c, v in d.items()} for y, d in g.items()} for n, g in _RCO["composite_gap_to_land_tax"].items()}      # the same with the sign turned, for the copy
_RCO["composite_lead_2040"] = {n: {wl: {c: _rc_lead(n, wl, c) for c in _SG_CLS} for wl in SITE_PACES} for n in _RC_SET}
assert abs(100 * MCOST_PRICE_FALL - ST["sources_read"]["lashkari_compute_price_fall"]["value"]) < 1e-9 and abs(100 * MCOST_PRICE_FALL_FAST - ST["sources_read"]["lashkari_compute_price_fall_fast"]["value"]) < 1e-9, "machine costs: the price fall no longer matches the source"
ST["machine_costs"] = _RCO
print("machine costs done", file=sys.stderr, flush=True)
