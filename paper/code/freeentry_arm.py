# Free entry into the work that remains.  exec'd at the end of site_arm.py after personal_arm.py, so it runs
# in the site's configuration.  Adds site/free_entry only: what work pays in each future under free entry (compare.FREE_ENTRY),
# how many of the displaced take the work, and the sweep over a share of the remaining work closed to newcomers (compare.GATED,
# 0 in every published run).  Restores GATED to its saved value, so nothing else in results.json changes.
_FE_G0 = GATED[0]
_FE_CPI = ST["feels_like_2026"]["cpi_2025_to_oct_2026"]
_FE_YEARS = (2030, 2035, 2040)
_FE_SHARES = (0.0, 0.05, 0.10, 0.20)
_FE_EX = {"pay_72000_saved_180000_age_47": (72e3, 180e3, 47), "pay_38000_saved_5000_age_26": (38e3, 5e3, 26)}

def _fe_pay(wd):
    out = {}
    for y in _FE_YEARS:
        t = ix(y); wp = work_pay(wd, t)
        out[str(y)] = dict(open_work=_sig(wp["open"]), moved_in_after_job_loss=_sig(wp["re"]), closed_to_newcomers=_sig(wp["gated"]),
                           wage_bill=_sig(wd["W"][t] / wd["W"][0]), jobs_gone=rnd(float(wd["d"][t]), 3), between_jobs=rnd(wp["searching"], 4),
                           wage_share_of_income=rnd(float(wd["W"][t] / wd["Yw"][t]), 4), average_income=_sig(wd["Yw"][t] / wd["Yw"][0]))
    return out

def _fe_none_res(pc):
    return _site_run(SP_OWN["none"][0][1], pc, False, False, None)

def _fe_take_work(pc):
    """Share of the displaced past the search who take the remaining work rather than the payments, no plan, 2040."""
    res = _fe_none_res(pc); wd = res["wd"]; t = TC - 1
    cmp_household(wd, t, res["eq_pa"][t], res["take"][t], res["tgs"][t], False, res["zr"][t])
    v = FE_STATS.get("take_work"); return None if v is None else rnd(v, 3)

def _fe_example(pc, sit):
    """The finder's two examples at its starting switches (program kept, a middling share escapes, owners keep), 2040, feels-like dollars."""
    out = {}
    for nm, (wage, sav, age) in _FE_EX.items():
        wage, sav = wage / _FE_CPI, sav / _FE_CPI          # the finder's inputs are late-2026 dollars, as a reader types them (personal.js)
        h = _pf_hold(sav, wage, age); row = {}
        for tag, pk, decay in (("no_plan", "none", False), ("composite_kept", "pick", False), ("composite_cut", "pick", True)):
            sp = SP_OWN[pk][0][1]; lc = "central" if (_rate(sp) > 0 or _capped(sp) or sp.get("land_leak")) else None
            res = _site_run(sp, pc, decay, False, lc)
            row[tag] = _sig(_pf_direct(sp, res, False, sit, wage, h, "") * _FE_CPI, 3)
        out[nm] = row
    return out

_FE = {"note": ("Free entry into the work that remains (compare.py FREE_ENTRY). Multiples of 2025 pay, no cap: open_work is a job anyone can "
                "move into; moved_in_after_job_loss is what someone displaced earns two years after losing the job, open pay less the long-term "
                "loss the displaced-worker studies find (REENTRY_LOSS); closed_to_newcomers is W / (1 - jobs_gone) / the 2025 wage bill, the "
                "pay every remaining job got before this change. take_work_2040: share of the displaced past their search who take the "
                "work rather than what the displaced are paid, no plan. closed_share_sweep: GATED, the share of the remaining work closed to "
                "newcomers (ASSUMED 0 in every published run), with the middle adult and the two job-loss examples (central run: first design, "
                "program kept, owners keep, a middling share escapes) and the finder's two examples (2040 feels-like dollars, its starting switches)."),
       "reentry_loss": REENTRY_LOSS, "closed_share_published": _FE_G0, "worlds": {}, "closed_share_sweep": {}}
for wl, pc in SITE_PACES.items():
    _FE["worlds"][wl] = dict(no_cap=_fe_pay(cmp_world(pc, False, False)), cap=_fe_pay(cmp_world(pc, True, False)), take_work_2040=_fe_take_work(pc))
for g in _FE_SHARES:
    GATED[0] = g; row = {}
    for wl, pc in SITE_PACES.items():
        wd = cmp_world(pc, False, False); wp = work_pay(wd, TC - 1)
        cen = {pk: _sg_central_run(SP_OWN[pk][0][1], pc) for pk in ("none", "pick")}
        row[wl] = dict(open_work_2040=_sig(wp["open"]), closed_to_newcomers_2040=_sig(wp["gated"]),
                       central_run_2040={pk: {c: cen[pk][c] for c in ("median_worker", "entry_worker", "displaced_professional")} for pk in cen},
                       finder_keeps_job_2040=_fe_example(pc, "working"), finder_loses_job_2040=_fe_example(pc, "lost"))
    _FE["closed_share_sweep"][f"{g:.2f}"] = row
GATED[0] = _FE_G0
# the sweep's first row is the published configuration: it must reproduce the published central runs and remaining-work pay
for wl in ("fast", "very_fast", "explosive"):
    assert _FE["closed_share_sweep"]["0.00"][wl]["open_work_2040"] == ST["task_elasticity_sensitivity"]["worlds"][wl]["central"]["pay_for_remaining_work_2040"], f"free_entry: {wl} open pay differs from the task-elasticity table"
    for pk in ("none", "pick"):
        assert _FE["closed_share_sweep"]["0.00"][wl]["central_run_2040"][pk]["median_worker"] == ST["task_elasticity_sensitivity"]["plans"][pk][wl]["central"]["central_run_2040"]["median_worker"], f"free_entry: {wl} {pk} central run differs"
_FE["largest_change_closed_share_0_20"] = {wl: dict(
    open_work=rnd(_FE["closed_share_sweep"]["0.20"][wl]["open_work_2040"] / _FE["closed_share_sweep"]["0.00"][wl]["open_work_2040"] - 1, 3),
    middle_adult_no_plan=rnd(_FE["closed_share_sweep"]["0.20"][wl]["central_run_2040"]["none"]["median_worker"] / _FE["closed_share_sweep"]["0.00"][wl]["central_run_2040"]["none"]["median_worker"] - 1, 3),
    middle_adult_composite=rnd(_FE["closed_share_sweep"]["0.20"][wl]["central_run_2040"]["pick"]["median_worker"] / _FE["closed_share_sweep"]["0.00"][wl]["central_run_2040"]["pick"]["median_worker"] - 1, 3))
    for wl in SITE_PACES}
_FE["closed_share_tested_max"] = max(_FE_SHARES)
_FE["example_pay_a"], _FE["example_savings_a"], _FE["example_age_a"] = _FE_EX["pay_72000_saved_180000_age_47"]
_FE["example_pay_b"], _FE["example_savings_b"], _FE["example_age_b"] = _FE_EX["pay_38000_saved_5000_age_26"]
_k0, _k1 = _FE["closed_share_sweep"]["0.00"], _FE["closed_share_sweep"][f"{max(_FE_SHARES):.2f}"]
_FE["fall_at_largest_closed_share"] = {wl: dict(
    open_work=rnd(1 - _k1[wl]["open_work_2040"] / _k0[wl]["open_work_2040"], 3),
    finder_keeps_job_no_plan={nm: rnd(1 - _k1[wl]["finder_keeps_job_2040"][nm]["no_plan"] / _k0[wl]["finder_keeps_job_2040"][nm]["no_plan"], 3) for nm in _FE_EX},
    finder_loses_job_no_plan={nm: rnd(1 - _k1[wl]["finder_loses_job_2040"][nm]["no_plan"] / _k0[wl]["finder_loses_job_2040"][nm]["no_plan"], 3) for nm in _FE_EX})
    for wl in SITE_PACES}
ST["free_entry"] = _FE
print("free_entry:", json.dumps({wl: v["no_cap"]["2040"] for wl, v in _FE["worlds"].items()}), file=sys.stderr, flush=True)
