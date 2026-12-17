# Each plan against doing nothing, run by run.  exec'd at the end of site_arm.py, just before its final RP.clear() line,
# so it runs in the site's configuration.  Adds site/paired_vs_none only; nothing else in results.json changes.
#
# Pairing: every own-scale variant of a plan (design, program holds or is cut, owners keep their share or new firms
# take it, each leakage case) is set against the no-plan run with the SAME world, year, household, program switch and
# churn switch.  No plan has no tax, so the leakage case does not change it.  Each plan runs in the world it creates,
# as on the site, so a capped plan carries its own output cost.  Slow adoption folds its three paths, as its published
# range does.  The published own-scale ranges for 2040 are reproduced from the same runs as a self-check; any mismatch
# stops the build.
_PV_YEAR = 2040

def _pv_world(paces, stress=False):
    """{plan: {class: [(plan value, no-plan value), ...]}} for 2040, over every own-scale variant and every path in paces."""
    none_sp = SP_OWN["none"][0][1]
    out = {pk: {c: [] for c in SITE_CLASSES} for pk in SP_OWN}
    for pace in paces:
        base = {}
        for decay in ((False,) if stress else (False, True)):
            for churn in (False, True):
                base[(decay, churn)] = site_one(none_sp, pace, decay, churn, None, stress)[0]
        for pk, specs in SP_OWN.items():
            for design, sp in specs:
                leaks = (None, "low", "central", "high") if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else (None,)
                for decay in ((False,) if stress else (False, True)):
                    for churn in (False, True):
                        for lc in leaks:
                            cls = site_one(sp, pace, decay, churn, lc, stress)[0]
                            b = base[(decay, churn)]
                            for c in SITE_CLASSES:
                                nb = float(b[c][0][0][ix(_PV_YEAR)])
                                for path, _ex in cls[c]:
                                    out[pk][c].append((float(path[ix(_PV_YEAR)]), nb))
    return out

_PV = {}
for _wl, _pc in SITE_PACES.items(): _PV[_wl] = _pv_world([_pc])
_horizon(R2["HORIZON"])
_PV["slow_adoption"] = _pv_world(["slow_low", "slow_mid", "slow_high"])
_horizon(2040)

_pv_bad = []; _pv_n = 0
for _wl, _byp in _PV.items():
    for _pk, _byc in _byp.items():
        for _c, _runs in _byc.items():
            _pub = ST["outcomes"][_pk]["own_scale"][_wl]["classes"][_c]["in_2040"]
            _vals = [p for p, _ in _runs]; _pv_n += 1
            if not (_sig(min(_vals)) == _pub["low"] and _sig(max(_vals)) == _pub["high"]): _pv_bad.append((_wl, _pk, _c, _sig(min(_vals)), _sig(max(_vals)), _pub["low"], _pub["high"]))
if _pv_bad: raise SystemExit(f"paired_arm: {len(_pv_bad)} published 2040 ranges not reproduced, e.g. {_pv_bad[:3]}")

ST["paired_vs_none"] = {
    "note": ("Each plan against doing nothing, run by run, in 2040: the plan's income for a household divided by what the same household has with no plan "
             "in the same world, with the same program switch and the same churn switch (no plan has no tax, so the leakage case does not change it). "
             "lowest and highest are the extremes over every own-scale variant we ran (slow adoption folds its three paths); below 1 means that run leaves "
             "the household worse off than doing nothing. Every run means every run we tried: a set of switches, not odds."),
    "year": _PV_YEAR,
    "self_check": {"published_2040_ranges_reproduced": _pv_n - len(_pv_bad), "of": _pv_n},
    "ratios": {pk: {wl: {c: {"lowest": _sig(min(p / n for p, n in _PV[wl][pk][c])), "highest": _sig(max(p / n for p, n in _PV[wl][pk][c])),
                              "runs": len(_PV[wl][pk][c])} for c in SITE_CLASSES} for wl in _PV} for pk in SP_OWN if pk != "none"},
}
print(f"paired_arm: {_pv_n} published 2040 ranges reproduced", file=sys.stderr, flush=True)
