# Task-elasticity sensitivity (11 December 2026): the methods-page section answering Matt Clancy's "How easy is
# it to do x instead of y?".  exec'd by build_content.py before round7_content.py (which places SG_HOW on the methods page).
# Every figure is a marker pulled from results.json (site/task_elasticity_sensitivity, made by paper/code/sigmaT_arm.py).
# The asserts below guard the prose verdicts: if a later model change makes a sentence untrue, the build stops here.
TS = "site/task_elasticity_sensitivity"
L["clancy_x_y"] = "https://mattsclancy.substack.com/p/how-easy-is-it-to-do-x-instead-of"
_TSD = get(TS)
_TSW = ("fast", "very_fast", "explosive"); _TSS = ("central", "middle", "low")
_TSWN = {"fast": "Fast", "very_fast": "Very fast", "explosive": "Explosive"}
def _tsr(wl, s, cls, pk): return _TSD["rank_2040_central_run"][wl][s][cls][pk]
def _tsv(pk, wl, s, cls): return _TSD["plans"][pk][wl][s]["central_run_2040"][cls]
# --- the verdicts the prose states
_C = _TSD["checks"]
assert all(_C["planA_same_as_no_plan_within_one_percent_every_household_at_middle_and_low"].values()), "Plan A no longer equals no plan at low task elasticity"
assert _C["planA_permit_revenue_share_of_income_2032_40_max_at_middle_and_low"] < 0.005, "Plan A's permit money is no longer near zero at low task elasticity"
assert _C["output_cost_of_cap_2040_max_at_middle_and_low"] < 0.005, "the cap costs output again at low task elasticity"
assert all(v < 0.05 for v in _C["composite_with_cap_vs_composite_largest_gap_at_middle_and_low"].values()), "composite with a cap no longer close to the composite"
assert _C["composite_with_cap_vs_composite_largest_gap_at_middle_and_low"]["fast"] == max(_C["composite_with_cap_vs_composite_largest_gap_at_middle_and_low"].values()), "the copy quotes the fast world's gap as the largest; it no longer is"
assert _tsv("safety_pick", "explosive", "central", "median_worker") < _tsv("none", "explosive", "central", "median_worker"), "composite with a cap no longer behind no plan in the explosive world at the calibrated value"
assert all(_tsr("fast", s, "median_worker", "pick") == 1 for s in _TSS), "composite no longer first for the middle adult in the fast world"
assert all(_tsr("explosive", s, "median_worker", "pick") <= 2 for s in _TSS), "composite no longer first or second in the explosive world"
assert all(_tsr("very_fast", s, "median_worker", "pick") == 3 for s in _TSS), "composite no longer third in the very fast world"
assert all(_tsr("very_fast", s, "median_worker", pk) < 3 for s in _TSS for pk in ("land_tax", "planG")), "the two plans ahead of the composite in the very fast world changed"
assert all(_tsr(wl, s, "median_worker", "planG") < _tsr(wl, "central", "median_worker", "planG") for wl in ("fast", "explosive") for s in ("middle", "low")), "Plan G no longer moves up at low task elasticity"
assert all(_tsv("none", wl, "low", "median_worker") < _tsv("none", wl, "central", "median_worker") for wl in ("fast", "explosive")), "the middle adult no longer worse off at the low value in the fast and explosive worlds"
assert all(_tsv("none", "very_fast", s, "median_worker") > 1.5 * _tsv("none", "very_fast", "central", "median_worker") for s in ("middle", "low")), "very fast world: the middle adult no longer clearly better off at low task elasticity"
assert all(_tsv("pick", "very_fast", "low", c) < _tsv("pick", "very_fast", "central", c) for c in ("entry_worker", "no_assets")), "very fast world: the composite no longer pays the jobless less at the low value"
assert _TSD["worlds"]["explosive"]["central"]["wage_share_of_income_2040"] < 0.25, "explosive world: wages no longer a small share at the calibrated value"
assert 0.4 <= _TSD["worlds"]["explosive"]["low"]["wage_share_of_income_2040"] <= 0.6, "wages no longer about half of income in the explosive world at the low value"
assert _TSD["worlds"]["explosive"]["low"]["growth_2030_40"] < 0.4 * _TSD["worlds"]["explosive"]["central"]["growth_2030_40"], "explosive-world growth no longer falls by about two thirds"

def _tsN(path, f="x", tag="DERIVED"): return N(f"{TS}/{path}", f, tag)
def _ts_world_table():
    rows = ["| World | Growth a year, 2030 to 2040: calibrated | middle value | low value | Wages' share of income in 2040: calibrated | middle value | low value |", "|---|---|---|---|---|---|---|"]
    for wl in _TSW:
        rows.append(f"| {_TSWN[wl]} | " + " | ".join(_tsN(f"worlds/{wl}/{s}/growth_2030_40", "pct") for s in _TSS) + " | " + " | ".join(_tsN(f"worlds/{wl}/{s}/wage_share_of_income_2040", "pct") for s in _TSS) + " |")
    return "\n".join(rows) + "\n"
_TSP = (("none", "No plan"), ("pick", "%%Cd%%"), ("safety_pick", "%%Cc%%"), ("planA", "Plan A"))
def _ts_plan_table(wl, cls):
    rows = ["| Plan | Calibrated value | Middle value | Low value |", "|---|---|---|---|"]
    for pk, lab in _TSP: rows.append(f"| {lab} | " + " | ".join(_tsN(f"plans/{pk}/{wl}/{s}/central_run_2040/{cls}") for s in _TSS) + " |")
    return "\n".join(rows) + "\n"

SG_HOW = f"""### How easily can one task stand in for another?

Every world above rests on a number most readers never see: how easily the economy can make do with more of one kind of work when another kind is scarce. Economists call it the elasticity of substitution between tasks. If it is high, machines that do most tasks can carry the economy, and the few tasks left to people hold little back. If it is low, the tasks people still do become bottlenecks: the economy grows only as fast as they allow, and the people who do them keep a large share of income.

In the four worlds that end in 2040 we set it at {N('growth/sigma_T_calibrated', 'num')}, the value at which people's share of pay, once machines do almost every task, matches the Plan A authors' own figure. Only the "human tasks remain" run above uses a low value, {R('clancy_appendix3_elasticity', 'num')}, taken from Matt Clancy.

In a December 2026 post, [How easy is it to do x instead of y?]({L['clancy_x_y']}), Clancy writes that "it seems plausible that it is harder to substitute one task for another than we expected a few years ago." He points to a model by the economists Jones and Tonetti whose preferred setting is that same low value, though he adds there are "probably wide error bars around that," and to a study of AI coding tools by Demirer, Musolff and Yang that comes out close to it. He is careful about how far this goes. The case, he writes, is "clearer for the broad economy than for the R&D process itself, where I think evidence pulls in different directions," and lower values "make explosive growth less likely, they don't rule it out, if a sufficiently large share of tasks are automated."

So we ran every plan again in the fast, very fast and explosive worlds with the same technology: the same share of tasks machines can do, the same number of machines, the same cap. Only this number changed, to {_tsN('sigma_T/middle', 'num', 'ASSUMED')} and to {R('clancy_appendix3_elasticity', 'num')}. Each figure below is from one run per plan, using its first listed design: the program holds, today's owners keep their share, and a middling share escapes the tax.

{_ts_world_table()}
What changed:

- **Growth in the explosive world falls by about two thirds, though it stays very fast.** At the low value, output grows about {_tsN('worlds/explosive/low/growth_2030_40', 'pct')} a year from 2030 to 2040, not {_tsN('worlds/explosive/central/growth_2030_40', 'pct')}, and wages rise to about half of all income in 2040, from {_tsN('worlds/explosive/central/wage_share_of_income_2040', 'pct')} at the calibrated value. Growth still comes, because machines take over more and more tasks and people's work is concentrated in fewer of them. What stops mattering is how many machines there are, once there are more than the automated tasks can use.
- **Growth falls in the fast world too, and most people gain less.** There it falls from {_tsN('worlds/fast/central/growth_2030_40', 'pct')} a year to {_tsN('worlds/fast/low/growth_2030_40', 'pct')}. With no plan, the middle adult ends 2040 at {_tsN('plans/none/fast/low/central_run_2040/median_worker')} times today's income in the fast world instead of {_tsN('plans/none/fast/central/central_run_2040/median_worker')}, and at {_tsN('plans/none/explosive/low/central_run_2040/median_worker')} instead of {_tsN('plans/none/explosive/central/central_run_2040/median_worker')} in the explosive world.
- **Machines earn almost nothing, so Plan A's permits sell for almost nothing.** When tasks substitute poorly and machines are plentiful, one more machine adds almost nothing to output, and so the right to build one is worth almost nothing too. At the low value, machines' share of income in 2035 in the explosive world rounds to zero, against {_tsN('worlds/explosive/central/machine_share_of_income_2035', 'pct')} at the calibrated value. That is the arithmetic of the formula, not an error in the code. Plan A's permit money falls to at most {_tsN('checks/planA_permit_revenue_share_of_income_2032_40_max_at_middle_and_low', 'pct')} of national income over 2032 to 2040 in any of the three worlds, its cap stops costing almost any output, and Plan A then leaves every household we model within one percent of where it would be with no plan.
- **That matters most for people without work.** In the explosive world at the calibrated value, Plan A's dividend lifts the 22-year-old who loses a first job to {_tsN('plans/planA/explosive/central/central_run_2040/entry_worker')} times that job's pay in 2040, against {_tsN('plans/none/explosive/central/central_run_2040/entry_worker')} with no plan. At the low value both are {_tsN('plans/planA/explosive/low/central_run_2040/entry_worker')}.
- **The cap stops costing almost anything.** At the calibrated value, %%CC%% leaves the middle adult in the explosive world behind where no plan would, because the cap shrinks the economy. At the two lower values its figures for the middle adult, the 22-year-old and the adult with no assets, in all three worlds, come within {_tsN('checks/composite_with_cap_vs_composite_largest_gap_at_middle_and_low/fast', 'pct')} of %%CD%%'s: its permits raise little, but its cap no longer holds growth back. As everywhere on this site, we do not rank the two, since the cap is there for safety, which the model does not value.
- **%%Cd%% stays at or near the top for the middle adult.** Leaving %%CC%% aside, it is first in the fast world and first or second in the explosive world at every value we tried, and third in the very fast world, behind a land and resource tax alone and Plan G. Plan G, which carries Plan A's cap, moves up in the fast and explosive worlds at the lower values, because its cap stops costing almost any output.
- **In the very fast world, the middle adult does better.** There, at the calibrated value, wages all but vanish and the owners of scarce things take the gains. At the lower values wages vanish less ({_tsN('worlds/very_fast/middle/wage_share_of_income_2040', 'pct')} and {_tsN('worlds/very_fast/low/wage_share_of_income_2040', 'pct')} of income in 2040, instead of almost none), and with no plan the middle adult ends 2040 at {_tsN('plans/none/very_fast/low/central_run_2040/median_worker')} times today's income instead of {_tsN('plans/none/very_fast/central/central_run_2040/median_worker')}. Not everyone gains there: under %%CD%% the 22-year-old who loses a first job ends at {_tsN('plans/pick/very_fast/low/central_run_2040/entry_worker')} times that job's pay instead of {_tsN('plans/pick/very_fast/central/central_run_2040/entry_worker')}, because the taxes that pay for the check have less income from capital and land to draw on.

The middle adult in the explosive world, income in 2040 as a multiple of today's:

{_ts_plan_table('explosive', 'median_worker')}
The 22-year-old who loses a first job, in the explosive world, as a multiple of that job's pay:

{_ts_plan_table('explosive', 'entry_worker')}
What this run leaves out. It keeps each world's calendar of job losses, which follows the share of tasks machines can do; if tasks are hard to substitute, firms might keep more people on, and we have not modeled that. It does not re-aim the worlds at their growth rates, because the question is what the same technology does. Our model has no research sector, so it cannot test the part Clancy calls unsettled, whether research itself speeds up. Apart from this section and the "human tasks remain" run, every figure on this site uses the calibrated value; the full results for every plan and household are in the technical write-up.

"""
