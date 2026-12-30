# How big a pay cut do people take when they move into the remaining work?  exec'd at the end of site_arm.py after runcost_arm.py,
# so it runs in the site's configuration.  Adds site/reentry_loss_sensitivity only; REENTRY_LOSS (compare.py, 0.25 in every
# published run) is restored to its saved value.  Settings: READ Levy Yeyati and Trupkin (2026), Table 1, earnings kept by workers
# displaced and back at work, January 2024 CPS supplement: 0.950 at ages 20-34, 0.917 at 35-54, 0.740 at 55-67.  The last is about
# the published 0.25, so the sweep runs the first two, and ASSUMED 0.50 for someone whose skills the machines made worthless.
_RL_SAVE = REENTRY_LOSS
_RL_SET = {"published": _RL_SAVE, "young": 0.05, "prime_age": 0.083, "half": 0.50}
_RL_CLS = ("median_worker", "entry_worker", "displaced_professional", "no_assets", "never_hired")
_RL = {"note": ("How much less someone who moves into the remaining work earns than people who kept the same kind of job (compare.py "
                "REENTRY_LOSS). plans: each plan's first listed design, program kept, owners keep, a middling share escapes (as "
                "site/task_elasticity_sensitivity), 2040 income as a multiple of the same household's 2025 income. open_pay and "
                "moved_in_pay: multiples of 2025 pay in 2040, no plan, no cap."),
       "settings": dict(_RL_SET), "worlds": {}, "plans": {}, "ranks": {}, "unranked": sorted(_SG_UNRANKED)}
for _n, _v in _RL_SET.items():
    REENTRY_LOSS = _v; _WCACHE.clear(); _GDPN.clear()
    _RL["worlds"][_n] = {}
    for wl, pc in SITE_PACES.items():
        _wp = work_pay(cmp_world(pc, False, False), TC - 1)
        _RL["worlds"][_n][wl] = dict(open_pay=_sig(_wp["open"], 3), moved_in_pay=_sig(_wp["re"], 3))
    _RL["plans"][_n] = {}
    for wl, pc in SITE_PACES.items():
        _RL["plans"][_n][wl] = {}
        for pk in SP_OWN:
            _r = _sg_central_run(SP_OWN[pk][0][1], pc); _RL["plans"][_n][wl][pk] = {c: _r[c] for c in _RL_CLS}
    _RL["ranks"][_n] = {}
    for wl in SITE_PACES:
        _RL["ranks"][_n][wl] = {}
        for c in _SG_CLS:
            _vals = {}
            for pk in SP_OWN: _vals[pk] = _RL["plans"][_n][wl][pk][c]
            _RL["ranks"][_n][wl][c] = _ii_rank(_vals)
REENTRY_LOSS = _RL_SAVE; _WCACHE.clear(); _GDPN.clear()
# the published row must reproduce the published runs, and the switch must bite
for wl in ("fast", "very_fast", "explosive"):
    for pk in SP_OWN:
        if pk in ST["task_elasticity_sensitivity"]["plans"]:
            for c in _RL_CLS:
                assert _RL["plans"]["published"][wl][pk][c] == ST["task_elasticity_sensitivity"]["plans"][pk][wl]["central"]["central_run_2040"][c], f"reentry loss: {wl} {pk} {c} differs from the published run"
    assert _RL["worlds"]["young"][wl]["open_pay"] != _RL["worlds"]["half"][wl]["open_pay"], f"reentry loss: no effect in {wl}"
def _rl_chg(a, b): return rnd(float(a) / float(b) - 1, 3) if (a is not None and b) else None
def _rl_first(n, wl, c): return sorted(k for k, v in _RL["ranks"][n][wl][c].items() if v == 1)
_RL["change_vs_published"], _RL["first_same"], _RL["ranks_same"] = {}, {}, {}
for _n in _RL_SET:
    if _n == "published": continue
    _RL["change_vs_published"][_n], _RL["first_same"][_n], _RL["ranks_same"][_n] = {}, {}, {}
    for wl in SITE_PACES:
        _w1, _w0 = _RL["worlds"][_n][wl], _RL["worlds"]["published"][wl]
        _row = dict(open_pay=_rl_chg(_w1["open_pay"], _w0["open_pay"]), moved_in_pay=_rl_chg(_w1["moved_in_pay"], _w0["moved_in_pay"]))
        for pk in SP_OWN:
            _row[pk] = {}
            for c in _RL_CLS: _row[pk][c] = _rl_chg(_RL["plans"][_n][wl][pk][c], _RL["plans"]["published"][wl][pk][c])
        _RL["change_vs_published"][_n][wl] = _row
        _RL["first_same"][_n][wl], _RL["ranks_same"][_n][wl] = {}, {}
        for c in _SG_CLS:
            _RL["first_same"][_n][wl][c] = _rl_first(_n, wl, c) == _rl_first("published", wl, c)
            _RL["ranks_same"][_n][wl][c] = _RL["ranks"][_n][wl][c] == _RL["ranks"]["published"][wl][c]
ST["reentry_loss_sensitivity"] = _RL
print("reentry worlds:", json.dumps(_RL["worlds"]), file=sys.stderr, flush=True)
