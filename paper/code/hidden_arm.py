# Hidden machines under a cap : a named variant, off in every published figure.  exec'd at the end of
# site_arm.py after borrow_arm.py.  Adds site/hidden_machines only; restores its switch.  Mechanism: compare.py HIDDEN block.
_HM_SET = (("off", None), ("same", "same"), ("binds", "binds"), ("fixed", "fixed"))
_HM_CASES = ("central", "high")
_HM_CAPPED = tuple(pk for pk in SP_OWN if _capped(SP_OWN[pk][0][1]))
def _hm_run(sp, wl, case):
    pc = _BC_WL[wl]; stress = wl == "fizzle"; lc = case if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else None
    cls, pl = site_one(sp, pc, False, False, lc, stress); out = dict(households={k: _sig(cls[k][0][0][-1]) for k in SITE_CLASSES})
    if _capped(sp):
        wd = _site_run(sp, pc, False, False, lc, stress)["wd"]; w0 = _site_run(sp, pc, False, False, None, stress)["wd"]; xs = wd.get("xs", np.zeros(TC))
        out.update(output_2040_T=float(wd["Y"][-1]), hidden_share_of_machines={str(y): rnd(float(xs[ix(y)]), 3) for y in (2033, 2035, 2040)}, hidden_share_of_new_machines_at_first=rnd(float(wd.get("hid_seed", 0.0)), 3),
                   permit_money_share_of_income_2032_40=rnd(float(wd["R"][W32_].sum() / wd["Yw"][W32_].sum()), 4),
                   permit_money_over_no_evasion=rnd(float(wd["R"][W32_].sum() / w0["R"][W32_].sum()), 3) if w0["R"][W32_].sum() > 0 else None,
                   permit_money_over_no_evasion_2040=rnd(float(wd["R"][-1] / w0["R"][-1]), 3) if w0["R"][-1] > 0 else None,
                   output_over_every_machine_obeys_2040=rnd(float(wd["Y"][-1] / w0["Y"][-1]), 3), output_over_no_cap_2040=rnd(float(wd["Y"][-1] / _gdp_noplan(pc)), 3))
    return out
_HM = {"note": ("Hidden machines under a cap : a named variant, off in every published figure. off: the published rule, a flat share "
                "off permit money and no added output. same: the collectability arm's hidden fleet, followed year by year, its output counted. binds: the same with "
                "first-year evasion scaled by how much machine growth the cap removes. fixed: as binds, with the cap at four times a year in every world. "
                "central and high: how much escapes, for every plan's tax too. households as site/borrowing_costs."),
       "capped_plans": list(_HM_CAPPED), "runs": {}, "ranks": {}, "unranked": sorted(_SG_UNRANKED)}
for _case in _HM_CASES:
    _HM["runs"][_case] = {}; _HM["ranks"][_case] = {}; _un = {}
    for _n, _m in _HM_SET:
        HIDDEN_MODE[0] = _m; _WCACHE.clear()
        _HM["runs"][_case][_n] = {wl: {pk: _hm_run(SP_OWN[pk][0][1], wl, _case) for pk in _HM_CAPPED} for wl in _BC_WL}
        if _n == "off": _un = {wl: {pk: _hm_run(SP_OWN[pk][0][1], wl, _case)["households"] for pk in SP_OWN if pk not in _HM_CAPPED} for wl in _BC_WL}      # a plan with no cap is the same in every mode
        _HM["ranks"][_case][_n] = {wl: {c: _ii_rank({**{pk: _un[wl][pk][c] for pk in _un[wl]}, **{pk: _HM["runs"][_case][_n][wl][pk]["households"][c] for pk in _HM_CAPPED}}) for c in _SG_CLS} for wl in _BC_WL}
HIDDEN_MODE[0] = None; _WCACHE.clear()
for _wl in SITE_PACES:
    for _pk in _HM_CAPPED: assert _HM["runs"]["central"]["off"][_wl][_pk]["households"] == {c: _HS["plans"]["off"][_wl][_pk][c] for c in SITE_CLASSES}, f"hidden machines: off-run differs {_wl} {_pk}"
# the hidden fleet is the collectability arm's: same share off the books in the explosive world
for _case in _HM_CASES:
    assert abs(_HM["runs"][_case]["same"]["explosive"]["planA"]["hidden_share_of_machines"]["2035"] - QC["permit_leakage_dynamics_authors_pace"][f"near-global|G=8|{_case}"]["off_book_share_of_stock"][2035]) < 1e-9, "hidden machines: fleet differs from the collectability arm"
_HM["first_place"] = {cs: {n: {wl: {c: sorted(k for k, v in _HM["ranks"][cs][n][wl][c].items() if v == 1) for c in _SG_CLS} for wl in _BC_WL} for n, _ in _HM_SET} for cs in _HM_CASES}
_HM["first_four"] = {cs: {n: {wl: {c: sorted(k for k, v in _HM["ranks"][cs][n][wl][c].items() if v <= 4) for c in _SG_CLS} for wl in _BC_WL} for n, _ in _HM_SET} for cs in _HM_CASES}
_HM["change_vs_published"] = {cs: {n: {wl: {pk: {c: _hs_chg(_HM["runs"][cs][n][wl][pk]["households"][c], _HM["runs"][cs]["off"][wl][pk]["households"][c]) for c in SITE_CLASSES} for pk in _HM_CAPPED} for wl in _BC_WL} for n, _ in _HM_SET if n != "off"} for cs in _HM_CASES}
_HM["output_added_2040"] = {cs: {n: {wl: {pk: rnd(_HM["runs"][cs][n][wl][pk]["output_over_every_machine_obeys_2040"] - 1, 3) for pk in _HM_CAPPED} for wl in _BC_WL} for n, _ in _HM_SET if n != "off"} for cs in _HM_CASES}
for _cs in _HM_CASES:      # rounded for the file, after the comparisons
    for _n in _HM["runs"][_cs]:
        for _wl in _BC_WL:
            for _pk in _HM_CAPPED: _HM["runs"][_cs][_n][_wl][_pk]["output_2040_T"] = _sig(_HM["runs"][_cs][_n][_wl][_pk]["output_2040_T"], 5)
ST["hidden_machines"] = _HM
print("hidden machines done", file=sys.stderr, flush=True)
