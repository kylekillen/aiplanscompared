# Round seven (December 2026): copy and tables for the slow-adoption world, the hiring freeze, the eighth
# household, Plan G and the land and resource tax.  exec'd by build_content.py after its helpers (N, R, P, rng, prng, frng, L) are
# defined.  Every figure is a marker pulled from results.json by key, like the rest of the site.
_CFG7 = json.load(open(os.path.join(HERE, "site.config.json")))
SLOW_NAME = _CFG7["slow_adoption_world"]["short"]; SLOW_LOWER = SLOW_NAME[0].lower() + SLOW_NAME[1:]
PACES.append("slow_adoption"); PACE_SHORT["slow_adoption"] = SLOW_NAME
CLASSES.append(("never_hired", "22-year-old who never gets a first job"))
L.update(clancy="https://mattsclancy.substack.com/p/how-fast-can-a-rich-country-grow", clancy_site="https://www.newthingsunderthesun.com/pub/7er9kgur",
         planG="https://blog.landeconomics.org/p/plan-g-avoiding-permanent-techno", fri="https://forecastingresearch.org/research/economic-effects-of-ai",
         worldbank_rents="https://data.worldbank.org/indicator/NY.GDP.TOTL.RT.ZS?locations=US", larson="https://www.bea.gov/research/papers/2015/new-estimates-value-land-united-states")
SLW = "site/slow_adoption"; RP7 = "site/round2_parameters"; LT = "site/land_tax"
def Q(name, f="pct", tag="ASSUMED"): return N(f"{RP7}/{name}", f, tag)
def kv(key, f="x"): return f"{N(key + '/low', f)} to {N(key + '/high', f)}"
def scell(pk, cls, m, block="outcomes", tail="/own_scale"): return kv(f"{SLW}/{block}/{pk}{tail}/classes/{cls}/{m}")
_PL7 = [("none", "No plan"), ("pick", "%%Cd%%"), ("altman", "Altman's fund"), ("planA", "Plan A"), ("planG", "Plan G"), ("land_tax", "A land and resource tax alone")]
def slow_table(cls, plans=_PL7, block="outcomes", tail="/own_scale", years=("in_2040", "in_2050", "in_2060")):
    rows = ["| Plan | " + " | ".join("In " + y[3:] for y in years) + " |", "|---|" + "---|" * len(years)]
    for pk, lab in plans: rows.append(f"| {lab} | " + " | ".join(scell(pk, cls, y, block, tail) for y in years) + " |")
    return "\n".join(rows) + "\n"
def slow_plan_table(pk):
    rows = ["| Household | In 2040 | In 2050 | In 2060 |", "|---|---|---|---|"]
    for c, lab in CLASSES: rows.append(f"| {lab} | " + " | ".join(scell(pk, c, y) for y in ("in_2040", "in_2050", "in_2060")) + " |")
    return "Most of what happens in this world happens after 2040, so here it is on its own, across its three paths and every variant.\n\n" + "\n".join(rows) + "\n"
def slow_paths_table():
    rows = ["| Path | Growth a year, 2030 to 2040 | Growth a year, 2030 to 2060 | Output in 2060 against 2025 | Displaced, 2040 | Displaced, 2060 | Wages' share of income in 2040 | Wages' share of income in 2060 |", "|---|---|---|---|---|---|---|---|"]
    for nm, lab in (("low", "Low"), ("mid", "Middle"), ("high", "High"), ("end_state", "Human tasks remain")):
        b = f"{SLW}/world_facts/{nm}"
        rows.append(f"| {lab} | {N(b + '/growth_2030_40', 'pct')} | {N(b + '/growth_2030_60', 'pct')} | {N(b + '/output_2060_over_2025', 'x')} | {N(b + '/jobless_share/2040', 'pct')} | {N(b + '/jobless_share/2060', 'pct')} | {N(b + '/wage_share_of_income/2040', 'pct')} | {N(b + '/wage_share_of_income/2060', 'pct')} |")
    return "\n".join(rows) + "\n"
_ALLP7 = [("none", "No plan"), ("pick", "%%Cd%%"), ("safety_pick", "%%Cc%%"), ("altman", "Altman's fund"), ("planA", "Plan A"), ("planG", "Plan G"), ("sanders", "The Sanders bill"), ("citizens_equity", "Citizens' Equity"),
          ("wealth_fund", "The Public Wealth Fund"), ("openai_gift", "OpenAI's equity proposal"), ("tiers", "The triggered tiers"), ("ubs", "Universal basic services"), ("falc", "Bastani's program"), ("nit", "The negative income tax"), ("job_guarantee", "The job guarantee")]
def never_table():
    rows = ["| Plan | Fast world, 2040 | " + SLOW_NAME + ", 2040 | " + SLOW_NAME + ", 2060 |", "|---|---|---|---|"]
    for pk, lab in _ALLP7:
        rows.append(f"| {lab} | {kv(f'site/hiring_freeze/fast/{pk}/classes/never_hired/in_2040')} | {kv(f'{SLW}/hiring_freeze/{pk}/classes/never_hired/in_2040')} | {kv(f'{SLW}/hiring_freeze/{pk}/classes/never_hired/in_2060')} |")
    return "\n".join(rows) + "\n"
_LK = [("composite", "%%Cd%%"), ("composite_without_land_part", "%%Cd%% without its land part"), ("altman_as_published", "Altman's fund"), ("altman_without_land_levy", "Altman's fund without its charge on land"),
       ("land_tax_alone", "A land and resource tax alone")]      # round eight: the composite now carries a land part; the row without it replaces the old "with the land tax added" row
def land_table(cls="median_worker", m="in_2040"):
    rows = ["| Design | Little happens | Fast | Very fast | Explosive | " + SLOW_NAME + ", middle path | " + SLOW_NAME + ", middle path, in 2060 |", "|---|---|---|---|---|---|---|"]
    for k, lab in _LK:
        rows.append(f"| {lab} | " + " | ".join(kv(f"{LT}/outcomes/{k}/{w}/classes/{cls}/{m}") for w in ("little_happens", "fast", "very_fast", "explosive")) + f" | {kv(f'{SLW}/land_tax/{k}/classes/{cls}/{m}')} | {kv(f'{SLW}/land_tax/{k}/classes/{cls}/in_2060')} |")
    return "\n".join(rows) + "\n"
def steady_table():
    rows = ["| Growth world | Plan A, cap holds: 2035 | 2040 | Plan A, cap undone in 2036: 2040 | Plan G, cap holds: 2035 | 2040 | Plan G, cap undone in 2036: 2036 | 2040 |", "|---|---|---|---|---|---|---|---|"]
    for w in ("little_happens", "fast", "very_fast", "explosive"):
        b = f"site/planG_revenue_steadiness/{w}"; g = lambda s, y: N(f"{b}/{s}/{y}", "pct")
        rows.append(f"| {PACE_SHORT[w]} | {g('planA|cap_holds', 2035)} | {g('planA|cap_holds', 2040)} | {g('planA|cap_undone_2036', 2040)} | {g('planG|cap_holds', 2035)} | {g('planG|cap_holds', 2040)} | {g('planG|cap_undone_2036', 2036)} | {g('planG|cap_undone_2036', 2040)} |")
    b = f"{SLW}/planG_revenue_steadiness"; g = lambda s, y: N(f"{b}/{s}/{y}", "pct")
    rows.append(f"| {SLOW_NAME} | {g('planA|cap_holds', 2035)} | {g('planA|cap_holds', 2040)} | {g('planA|cap_undone_2036', 2040)} | {g('planG|cap_holds', 2035)} | {g('planG|cap_holds', 2040)} | {g('planG|cap_undone_2036', 2036)} | {g('planG|cap_undone_2036', 2040)} |")
    return "\n".join(rows) + "\n"
def mech_table():
    rows = ["| Growth world | Housing's share of a lower-income household's spending, 2035 | Land rent as a share of all income, 2035 | 2040 | Resource rent as a share of all income, 2040 |", "|---|---|---|---|---|"]
    for w in ("little_happens", "fast", "very_fast", "explosive"):
        b = f"site/planG_mechanism/under_plan_A_cap/{w}"
        rows.append(f"| {PACE_SHORT[w]} | {N(b + '/2035/housing_share_of_spending_bottom_half', 'pct')} | {N(b + '/2035/land_rent_share_of_income', 'pct')} | {N(b + '/2040/land_rent_share_of_income', 'pct')} | {N(b + '/2040/resource_rent_share_of_income', 'pct')} |")
    return "\n".join(rows) + "\n"
CK = "site/planG_claim_check"; PVL = "site/land_tax"
_cl = lambda sid, f="int": R("clancy_" + sid, f)
CLANCY_LINK = f"[How fast can a rich country grow?]({L['clancy']})"
PLANG_LINK = f"[Plan G: Avoiding Permanent Techno Feudalism]({L['planG']})"

# ------------------------------------------------------------------ home page
R7_HOME_WORLD = (f"- **{SLOW_NAME}.** Machines can do everything by about {Q('ADOPT_START', 'int')}, but firms take {_cl('years_low')} to {_cl('years_high')} years to switch over. Output per person grows {_cl('growth_low', 'raw_pct')} to {_cl('growth_high', 'raw_pct')} a year, "
    f"far above today and far below our two fastest worlds. On the middle of the three paths we ran, growth is about {N('site/world_facts/slow_adoption/growth_2030_40', 'pct')} a year from 2030 to 2040 and still rising, and by 2040 about {N('site/world_facts/slow_adoption/displaced_share_2040', 'pct')} of today's workforce has been displaced. "
    f"This world comes from the economist Matt Clancy's {CLANCY_LINK}, published in December 2026. Most of what happens in it happens after 2040, so it is the one world we run to 2060.")
R7_HOME_HOUSEHOLD = (f"- **A 22-year-old who never gets a first job.** Firms can stop hiring for work a machine can do without laying anyone off. This person has no job, no savings and no wage history. "
    f"We measure the income against the {N('site/baseline_2025/entry_wage', 'usd', 'ASSUMED')} first job the person did not get.")
_p60 = f"{SLW}/paired_composite_vs_altman/own_scale/median_worker"
_nl = f"{PVL}/paired_composite_vs_altman_without_land_levy/very_fast/median_worker"
_lc = f"{PVL}/paired_land_tax_alone_vs_composite/very_fast/median_worker"
assert all(get(f"site/georgist_check/model_as_is/to_2060/slow_mid/{_p}/owners_keep/2060/gini") > get(f"site/georgist_check/model_as_is/to_2060/slow_mid/{_p}/owners_keep/2025/gini") for _p in ("planG_100", "planG", "land_tax_100", "pick", "altman", "none", "planA")), "georgist check: the gap no longer widens under every plan (model as is, slow middle path, 2060)"
assert get("comparison/stress_world_check/other_allocation/plans/altman") != get("comparison/stress_world_check/this_allocation/plans/altman"), "the other-allocation stress run is a copy of the main one"
R7_HOME_FINDINGS = f"""### The slow world, and someone never hired

Two published pieces shape this part of the test. In {CLANCY_LINK}, the economist Matt Clancy argues that even if machines could do everything tomorrow, firms would take decades to switch, and growth would be fast but nowhere near the pace of our two fastest worlds; his argument is the fifth future, the {SLOW_LOWER} world. In {PLANG_LINK}, Jeremy L. Amadé Hill Edwards and Lars Doucet argue that Plan A needs a tax on land and natural resources, because that is where the gains end up; [Plan G](plans/planG.md) is tested like every other plan, and its land tax is run beside the two designs above. Three things come out of the slow world and of a second way jobs can go. What comes out about land is in the section after this one.

**In the slow world the two designs are close until 2040, and then Altman's fund tends to pull ahead.** In the {SLOW_LOWER} world, on its middle path, the middle adult's income under %%CD%% is {kv(_p60 + '/in_2040')} of what it is under Altman's fund in 2040, {kv(_p60 + '/in_2050')} in 2050 and {kv(_p60 + '/in_2060')} in 2060. Altman's fund is ahead in the middle of the paired runs from 2050, and by more in 2060; %%CD%% stays ahead in some, among them runs in which a large share of the tax escapes. The reason is size, not the difference between a tax and shares: his fund takes a further slice of every large company each year and keeps growing, while our taxes stay at fixed rates. A longer horizon favors whichever design keeps growing.

**In that world the checks are small before 2040.** Adoption is still young. In 2040 the 22-year-old who loses a first job, back at work for less than that job paid, has {scell('pick', 'entry_worker', 'in_2040')} of that job's pay under %%CD%% and {scell('altman', 'entry_worker', 'in_2040')} under Altman's fund, against {scell('none', 'entry_worker', 'in_2040')} with no plan. By 2060 the figures are {scell('pick', 'entry_worker', 'in_2060')} and {scell('altman', 'entry_worker', 'in_2060')}.

**The wage bridge does not reach someone who was never hired.** It replaces part of a lost wage, and a person with no wage history has none to replace. We checked it directly: in every run, the 22-year-old who never gets a first job has the same income under %%CD%% with its bridge and without it. The check still reaches them. Two published designs would reach them with more: a floor under every income and a job open to anyone, each tested on its own page ([the negative income tax](plans/nit.md), [the job guarantee](plans/job-guarantee.md)). The table is on [the methods page](how-we-tested.md#a-second-way-jobs-go).
"""

# ------------------------------------------------------------------ how we tested
R7_HOW_WORLD = f"""- **{SLOW_NAME}.** From Matt Clancy's {CLANCY_LINK}. Growth of about {N('site/world_facts/slow_adoption/growth_2030_40', 'pct')} a year from 2030 to 2040 on the middle path, and faster after. About {N('site/world_facts/slow_adoption/displaced_share_2040', 'pct')} displaced by 2040."""
R7_HOW_SLOW = f"""### The slow-adoption world, in detail

Clancy's argument is that the ability to automate and the act of automating are different things. Firms adopt slowly, the parts not yet automated hold back the parts that are, and countries with every reason to copy a richer country's technology still take generations to do it. His best guess, if machines could suddenly do everything more cheaply than people, is growth of {_cl('growth_low', 'raw_pct')} to {_cl('growth_high', 'raw_pct')} a year in output per person for roughly {_cl('years_low')} to {_cl('years_high')} years, and then, more likely than not, a slowdown.

What we took from him, and what we added:

- **Read from his post.** The growth range. The adoption period. That {_cl('tasks_automated', 'raw_pct')} of today's tasks are automated in the end. That a working life is about {_cl('career_years')} years. His end state, in which the tasks left to people absorb {_cl('freed_labor_reabsorbed', 'raw_pct')} of the workers machines free up, tasks substitute poorly for one another (an elasticity of {R('clancy_appendix3_elasticity', 'num')}, from his third appendix) and output per person ends about {_cl('end_state_multiple')} times today's. We reproduced that last figure from his formula and got {N(SLW + '/end_state_check/his_formula_at_his_numbers_DERIVED', 'x')}.
- **Ours.** Three paths: {N(RP7 + '/GROWTH_LOW', 'pct', 'READ')} a year with adoption spread over {Q('ADOPT_YEARS_LOW', 'int', 'READ')} years, {N(RP7 + '/GROWTH_MID', 'pct')} over {Q('ADOPT_YEARS_MID', 'int', 'DERIVED')}, and {N(RP7 + '/GROWTH_HIGH', 'pct', 'READ')} over {Q('ADOPT_YEARS_HIGH', 'int', 'READ')}. Pairing slow adoption with low growth is our choice. Adoption starts in {Q('ADOPT_START', 'int')} and rises in a straight line. In each path we set how fast the stock of machines grows so that average growth over the adoption period hits the target, and once adoption is complete machines grow at the model's ordinary rate, which is the slowdown he expects. The model has a fixed population, so its output growth is growth per person.
- **A fourth run, "human tasks remain."** His end state with his own numbers: adoption over {Q('END_ADOPT_YEARS', 'int', 'READ')} years, his elasticity, machines plentiful, and a quarter of the workers machines free up left without work. Here wages do not vanish. We did not aim it at a growth rate; the model gives about {N(SLW + '/world_facts/end_state/growth_2030_60', 'pct')} a year from 2030 to 2060.

{slow_paths_table()}
On the three paths the displaced are everyone who lost the job they had; most of them move into other work two years later, at lower pay. In the run in which human tasks remain they are the share his end state leaves without work for good. On the first three paths wages still fall away as adoption completes, later than in the faster worlds but as far. On the fourth the wage bill grows with the economy, and the plans matter mostly to the minority left without work.

**Why only this world runs to 2060.** The other four worlds were built on the years 2032 to 2037. Their machine counts multiply at a fixed rate each year, and running them for two more decades would compound those rates far past anything their sources describe. So they stop in 2040, and this world shows 2040 beside 2050 and 2060.

**The cap in this world.** Plan A caps the growth of machines at a multiple no path here comes near, so read literally its cap would not bind and its permits would sell for nothing. We instead assumed, as in the other slower worlds, a cap that slows the build in the same proportion as in the explosive world. That is generous to Plan A and to Plan G. On that assumption the cap costs {N(SLW + '/output_cost_of_cap_2040/low', 'pct')} to {N(SLW + '/output_cost_of_cap_2040/high', 'pct')} of output by 2040 and {N(SLW + '/output_cost_of_cap_2060/low', 'pct')} to {N(SLW + '/output_cost_of_cap_2060/high', 'pct')} by 2060.

The middle adult, as a multiple of 2025 income, across all three paths and every variant:

{slow_table('median_worker')}
The 22-year-old who loses a first job, as a multiple of that job's pay:

{slow_table('entry_worker')}
And in the "human tasks remain" run, the middle adult:

{slow_table('median_worker', [p for p in _PL7 if p[0] != 'land_tax'] + [('land_tax', 'A land and resource tax alone')], 'end_state_variant', '')}
### How likely is each world? The evidence

We do not put odds on the worlds, and we do not weight the results into one ranking. Here is what others have said, so that readers can weigh them.

- **A survey of economists.** The Forecasting Research Institute asked {R('fri_economists', 'int')} academic economists in [a 2026 study]({L['fri']}). On average they gave {R('fri_prob_slow')} to slow progress in AI by 2030, {R('fri_prob_moderate')} to moderate progress and {R('fri_prob_rapid')} to rapid progress, the case in which machines beat people at most mental and physical tasks. Even in that rapid case their middle forecast for growth around 2050 was {R('fri_rapid_growth_2050_median')} a year, and the typical economist's own range of doubt ran from {R('fri_rapid_growth_2050_low')} to {R('fri_rapid_growth_2050_high')}; pooling all of their answers, one chance in ten was given to growth above {R('fri_rapid_growth_2050_pooled_90th')}. Their forecast with no scenario given was {R('fri_unconditional_growth')}. These are forecasts of total output, not output per person, and the survey told respondents that adoption could lag ability.
- **Clancy.** If machines can suddenly do everything: {_cl('growth_low', 'raw_pct')} to {_cl('growth_high', 'raw_pct')} a year per person for {_cl('years_low')} to {_cl('years_high')} years. If AI arrives without capable robots, he expects roughly {R('clancy_appendix1_ai_only_low')} to {R('clancy_appendix1_ai_only_high')}. He leans on four kinds of evidence: his own arithmetic of a workforce replaced over a working life ({_cl('washout_growth', 'raw_pct')} a year), a simulation by the economists Jones and Tonetti (growth rising from about {_cl('jones_tonetti_from', 'raw_pct')} to {_cl('jones_tonetti_to', 'raw_pct')}), the survey above, and the fastest catch-up countries on record ({R('clancy_catchup_10yr')} a year for ten years, {R('clancy_catchup_20yr')} over two decades).
- **Economists writing for Anthropic.** In [Understanding the acceleration in AI capabilities](https://www.anthropic.com/research/acceleration-in-ai-capabilities), published by Anthropic in December 2026, Charles I. Jones, Johannes Hermle, Benjamin F. Jones, Anton Korinek, Christopher Tonetti and Peter McCrory model how AI that does more of the work of building AI could speed up its own progress; they write that the views are their own, not necessarily the company's. Their subjective guess, which they tie to the absence of further efforts to pace AI progress, is "a better than even chance" that by the end of {R('anthropic_accel_better_than_even_2028', 'int')} AI will be "vastly more capable than the best humans at most cognitive tasks." They caution that their model could give a misleading impression of what this does to the economy, "since intelligence is not GDP," and that "it's possible to have rapid improvements in AI without correspondingly rapid, near-term improvements in economy-wide productivity or life expectancy." Their paper is about how soon AI could do most mental work; it does not say how fast output would follow, or how fast firms would put that ability to use, which is Clancy's question.
- **The Plan A authors.** Their explosive world, roughly {R('planA_growth_2032_37')} a year from 2032 to 2037 under their cap, is what they project for their own plan, which they call a recommendation, not a prediction.

Set side by side: the economists surveyed put most of their weight on something between our little-happens and fast worlds; Clancy's range sits in the slow-adoption world; the economists writing for Anthropic give a better than even chance, as their own subjective guess and absent further efforts to pace AI progress, that AI far surpasses people at most mental work within about two years, and warn that output need not follow quickly, so their paper speaks to when our faster worlds could begin, not to which of them follows; the very fast and explosive worlds are the outer cases. A plan that only works in the outer cases is a bet, and so is one that only works if nothing much happens.

{SG_HOW}{DF_HOW}## A second way jobs go

Every run above assumes people are laid off. Clancy's arithmetic starts from another picture: firms stop hiring for work a machine can do and lay nobody off, and the workforce shrinks only as people retire, over a working life of about {_cl('career_years')} years. The cost then falls on people who never get a first job. We ran this hiring freeze in the {SLOW_LOWER} world (middle path) and, as a check, in the fast world. In these runs the two examples who lose a job keep theirs, and the people without work have no wage history, so unemployment insurance and wage bridges pay them nothing. In the fast world so few jobs go by 2040 ({N('site/hiring_freeze/fast_world_facts/jobless_share_2040', 'pct')} of the workforce) that retirement keeps up, and the only difference is who the people without work are.

What each plan leaves the 22-year-old who never gets a first job, as a multiple of what that job would have paid:

{never_table()}
The low end of nearly every row is the same, a little under a quarter of the first job's pay: that is today's safety net, and it is what this person has whenever a plan's payment is small, cut, or not yet started. No wage bridge on this site reaches this person, including the one in %%CD%%. The plans that do the most are the ones that set a floor under every income or offer a job to anyone, and the plans that pay a large check to everyone."""
R7_HOW_HOUSEHOLD = (f"- **A 22-year-old who never gets a first job.** No job, no assets and no wage history. Receives whatever an adult with no work and no assets receives; anything tied to a past wage pays nothing. "
    f"Income is shown against the {N('site/baseline_2025/entry_wage', 'usd', 'ASSUMED')} first job the person did not get, so one means what that job paid in 2025.")

# ------------------------------------------------------------------ corrections page
R7_CORRECTIONS = f"""## Round seven: two outside pieces

In December 2026 two pieces were published that bear on this review. We treated them as reviews: we checked each claim against the sources and the model, and changed the site only where a piece offered a published plan with a stated mechanism or a challenge to one of our assumptions that came with evidence.

**Matt Clancy, {CLANCY_LINK}.** He challenged our assumption about pace: our two fastest worlds assume firms adopt machines as fast as machines improve. He gave evidence that they would not. What we did: added a fifth world, slow adoption, run on three paths to 2060; added a run of his end state, in which wages survive; added a second way jobs go, the hiring freeze his arithmetic starts from, and an eighth household, a 22-year-old who never gets a first job; and put the economists' survey he cites on the methods page as evidence on how likely each world is. What it showed: the wage bridge in %%CD%% does not reach a person who was never hired, which we had not said; and over a long horizon Altman's fund tends to pull ahead of %%CD%% because it keeps growing.

**Jeremy L. Amadé Hill Edwards and Lars Doucet, {PLANG_LINK}.** They proposed a plan with a mechanism, so it earned the same test as the others: [Plan G](plans/planG.md) is now a tested plan. Their claim that Plan A's own simulation sends {R('planG_thirty_cents', 'int')} to {R('planG_fifty_cents', 'int')} cents of each dividend dollar to land holds only in part: both figures are in the Plan A authors' materials, but neither is an output of their simulation, whose own land share of spending rises from {N(CK + '/authors_explorer_land_share_of_spending/2025', 'pct')} to {N(CK + '/authors_explorer_land_share_of_spending/2040', 'pct')}. Their claim that land money steadies revenue as the cap loosens holds in our model, more than we expected. And testing their land tax showed two things about our own findings: the lead of Altman's fund in the very fast world came from its charge on land, and a land and resource tax alone kept pace with both leading designs, as they then stood, for the middle adult.

We also found a fault of our own. Since the first comparison, our model has started the land charge in Altman's fund from more land rent than the published figures support (about {N('site/land_base_note/altman_land_levy_base_share_of_income_2025_as_run_before_round_8', 'pct')} of income, against a sourced {N('site/land_base_note/sourced_land_rent_share', 'pct', 'READ')}). The tax in %%CD%% fell on the same enlarged income. We changed neither main run in that round. Round eight, next, corrects both.

"""

# ------------------------------------------------------------------ Plan G
_gA = "site/outcomes/planG/own_scale"
PLAN_G = dict(id="planG", tier="also_ran", name="Plan G (Progress and Poverty)",
  verdict="Plan A with a tax on land and natural resources added. With the dividend kept at home it pays more than Plan A in every world we ran, and the land money keeps coming if the cap is undone. With the equal worldwide dividend its authors ask for, an American gets much less. It still needs Plan A's treaty, and in the United States a federal tax on land value faces a constitutional question.",
  what="Everything in Plan A (a treaty, a cap on new AI chips and robots, auctioned permits, a dividend), plus a tax on the rental value of land and taxes on natural resources as they are extracted. All of it is paid into the same dividend.",
  who=[dict(who="Jeremy L. Amadé Hill Edwards and Lars Doucet, Plan G: Avoiding Permanent Techno Feudalism, in Progress and Poverty, the publication of the Center for Land Economics", link=L["planG"]),
       dict(who="The plan it amends: AI Futures Project, Plan A", link=L["planA"]),
       dict(who="Land rent today: the Plan A authors' own growth explorer, checked against William Larson's estimate of the value of American land for the Bureau of Economic Analysis", link=L["larson"]),
       dict(who="Resource rents today: the World Bank's estimate of natural resource rents in the United States", link=L["worldbank_rents"])],
  pays=(f"Plan A's share of permit money, plus the land and resource taxes. The authors give no rate and no dollar figure of their own. As we ran it, it pays households {prng('planG','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} of national income over 2032 to 2040 in the explosive world and {prng('planG','own_scale','little_happens','paid_to_households_share_of_GDP_2032_40')} if little happens, "
        f"where Plan A alone pays {prng('planA','own_scale','little_happens','paid_to_households_share_of_GDP_2032_40')}. The low ends are the version the authors ask for, an equal dividend for every adult in the world."),
  assumed=(f"Almost every number. The authors say the rents of land and resources are captured; we assumed the taxes take {Q('LVT_RATE')} of them, with a second run at {Q('LVT_RATE_LOW')} for land that is valued too low. We started land rent at {N('site/land_base_note/sourced_land_rent_share', 'pct', 'READ')} of income and resource rent at {R('worldbank_us_resource_rents_2021')}, the published figures for today, and let both grow in step with what the model says land, energy and materials earn. "
           f"In our runs {_LLT8}. We started it in {Q('LVT_START', 'int')}, with the treaty. For the worldwide dividend we assumed about {Q('WORLD_ADULTS_M', 'num')} million adults in the world and that the United States holds {Q('US_SHARE_OF_WORLD_RENTS')} of the world's land and resource rents. "
           "We did not model the plan's replacement of income, sales and capital taxes, its leases on resources in space, or its argument that a fair share for every country makes a treaty easier to sign."),
  politics=dict(law="Plan A's implementing law, plus a tax on land value and taxes on resource extraction in every country that joins.",
                treaty=f"Yes, the same treaty as Plan A, and a harder one: every country would also agree to pool land and resource taxes into one dividend. The five people who give odds in Plan A's supplement put the chance of Plan A happening at {HAPPENS}; nobody has given odds for Plan G.",
                court="A serious question in the United States. The Constitution requires a federal direct tax to be divided among the states by population, and a tax on land has been the textbook direct tax since the founding. The Sixteenth Amendment lifted that rule for taxes on income, not for taxes on land. So a federal land value tax would need a constitutional amendment, or a division among the states that would tax poor and rich states at very different rates, or it would have to be done by the states, which already tax property. Royalties on federal land and state taxes on extraction already exist. This is our reading as non-lawyers."),
  threats=dict(evasion="Land cannot move or hide, which is the plan's strength. The weak point is valuation: the tax is only as good as the assessment of what bare land would rent for, and owners contest assessments.",
               repeal="Landowners are numerous, and most households' wealth is their home. A tax that takes most of the rent of land takes most of its sale value. The dividend is an ordinary appropriation, like Plan A's.",
               capital_flight="None for the land tax. The permit half has Plan A's problem: machines built outside the treaty pay nothing.",
               smuggling=f"For the permits, as in Plan A: our middle case loses {N('site/permit_leakage_used/central','pct')} of the permit money.",
               other="An equal dividend worldwide means most of what is collected in a rich country is paid abroad. In our runs that version is the low end of every range."),
  fizzle=f"No better than Plan A for the people who lose work. In the world where jobs go and growth does not, the worst year for the 22-year-old who loses a first job is {frng('planG','entry_worker')} of today's income, against {frng('planA','entry_worker')} under Plan A: neither has a wage bridge or a floor, so that worst year is today's safety net.",
  safety=dict(does="The same cap as Plan A, with the same odds claimed for it by one of Plan A's authors. The Plan G authors add an argument we did not test: that a worldwide dividend gives every country a reason to join and so slows the race.",
              does_not="It does not work without the treaty. If the cap is undone the land money continues, but the safety purpose is gone.", note="We did not model safety for any plan, and we do not rank any plan on it."),
  unknowns=["Whether land and resources keep their share of what scarce things earn as machines spread. The plan's case rests on it; our model assumes it.", "How much of the rent a real assessment system would capture.",
            "Whether a federal land value tax can be made lawful in the United States.", "Whether any country would agree to pay most of its land tax abroad.", "Everything unknown about Plan A's permits."],
  change_mind=["A legal opinion on the direct-tax question.", "Evidence on how much rent land value taxes have collected where they exist.", "A version from the authors with a rate, a start date and a rule for sharing between countries."])
CAST_G = dict(full="Plan G (Progress and Poverty)", short="Plan G", by="Jeremy L. Amadé Hill Edwards and Lars Doucet.",
   who_line="Writers in the tradition of Henry George, the American economist who argued that the rent of land belongs to everyone. Doucet is the author of a book on land value taxes; the piece appeared in Progress and Poverty, the publication of the Center for Land Economics.",
   when="December 2026.", where=[("Plan G: Avoiding Permanent Techno Feudalism", L["planG"])],
   gist="Keep Plan A's treaty, cap, permit auction and dividend, and add a tax on the value of land and taxes on natural resources, paid into the same dividend and shared equally by every person in the world. As machines make labor and ordinary capital cheap, the authors argue, value flows to land and resources, so a dividend without a land tax is partly handed back to landowners.")

def _geo_g(mode, h, w, p, y, f="gini", fmt_="num", c="owners_keep"): return N(f"site/georgist_check/{mode}/{h}/{w}/{p}/{c}/{y}/{f}", fmt_)
def _geo_g_mc(mc): return N(f"site/georgist_check/machine_cost_range_middle_path_2060/{mc}/land_tax_100/gini", "num")
_ms = "site/planG_mechanism/under_plan_A_cap"
PLAN_G["extra"] = f"""### What the authors claim, and what we found

**The claim about Plan A's own numbers.** The authors write that Plan A's simulation sends {R('planG_thirty_cents', 'int')} cents of every dividend dollar to land on default settings, and {R('planG_fifty_cents', 'int')} in the Plan A authors' rough model. We traced both. The first is an input, not a result: the Plan A authors' display of what a typical person could afford assumes {R('planA_basket_urban_land')} of spending on urban land and {R('planA_basket_rural_land')} on rural land. The second is a sketch in their economics supplement, in which the share of spending on land rises from {R('planA_rough_land_share_from')} to {R('planA_rough_land_share_to')}. In the output of their simulation, which we saved, land's share of spending is {N(CK + '/authors_explorer_land_share_of_spending/2025', 'pct')} in 2025, {N(CK + '/authors_explorer_land_share_of_spending/2035', 'pct')} in 2035 and {N(CK + '/authors_explorer_land_share_of_spending/2040', 'pct')} in 2040. So the direction is right, on the Plan A authors' own account, and the size is overstated as a description of their simulation. The Plan A authors themselves expect land prices to rise many times over.

**The mechanism, in our model.** Our model has land, energy and materials as one scarce factor whose income rises as machines multiply. Two measures of how much of a dividend ends up with landowners, under Plan A's cap:

{mech_table()}
The two measures are separate in the model: rents come from production, and we do not trace a household's rent check to a landlord. On either measure the authors' point stands in the very fast and explosive worlds and is modest in the slower ones. A tax taking {Q('LVT_RATE')} of land and resource rents leaves owners the remainder, and adds to the dividend: in the explosive world in 2040 the land money comes to {N(_ms + '/explosive/2040/land_tax_adds_to_dividend', 'x')} times Plan A's dividend, paid on top of it, and in the slower worlds, where permits sell for little, nearly all of Plan G's dividend is land money.

**Does land money steady the revenue?** The authors argue that permit money is a wasting base and land a growing one. Public revenue from each plan, as a share of national income:

{steady_table()}
In our runs the claim holds. Plan A's revenue falls to nothing if the cap is undone, and drifts down as a share of income in most worlds even while the cap holds. Plan G's stays close to level while the cap holds and keeps most of its revenue when the cap goes. It does not fully replace the permit money in the explosive world.

### The land tax without Plan A

Land cannot be moved abroad or hidden, which bears on the question this review has left open about taxes on capital. So we also ran the land and resource tax alone, with no treaty, cap or permits, beside the two leading designs. %%Cd%% carries a land part of its own, at a lower rate, and the table shows it with and without that part. The middle adult in 2040, as a multiple of 2025 income (the last two columns are the middle path of the slow-adoption world with a middling share of each tax escaping; the others are full ranges):

{land_table()}
Alone, it keeps pace with Altman's fund for the middle adult, and with %%CD%% without its land part. Against %%CD%% with its land part, it is a little behind in the early years, ahead in every paired run in the very fast world in 2035, and about level with it there by 2040. Resized to pay what Plan A pays, it needs {N('site/matched_scale/sizing/land_tax/value_needed', 'pct')} of land and resource rents. It has no wage bridge, so in every world but the very fast one people who lose their jobs do worse under it in their first years than under %%CD%%. These runs rest on the same assumptions as Plan G's: the rate, the range for how much escapes, and land keeping its share of what scarce things earn.

### Plan G and the land tax in the slow-adoption world, to 2060

{slow_table('median_worker', [('planA', 'Plan A'), ('planG', 'Plan G'), ('land_tax', 'A land and resource tax alone'), ('none', 'No plan')])}

### The long run, as one of its authors sees it

Jeremy L. Amadé Hill Edwards, one of Plan G's authors, replied on X to our note about this page that Plan G "is the one plan that offers not only a way up, but an inherent mechanism to reduce inequality in the long run." His reasoning, "presuming an aligned post-ASI future where competition persists" (ASI is artificial superintelligence): he expects competition in automating the production of capital itself to push what capital earns down, eventually, "towards mere replacement cost," so that "the remainder of production flows to economic rents." In the traditional version, he wrote, the land value tax would take the whole rent, there would be no taxes on capital or labor, and "the entire product, less the replacement cost of capital, is equally divided." He grants that taxing capital or handing out shares now "would mitigate worsening inequality during the take-off." We tested what follows if he is right.

**What we ran.** Plan G at the full rate of the traditional version he describes (a tax on all of the rent of land and resources), with the dividend paid to Americans (the authors propose paying it to every adult in the world; that run is below); the same tax alone, without Plan A's cap and permits; Plan G at the rate we assumed for it above, which taxes most but not all of the rent; and %%CD%% and Altman's fund beside them. We did not run the other plans on this site this way. We ran them to 2040 in the four main worlds and to 2060 on the three paths of the slow-adoption world, the one world we run that far. We measure how unequal yearly incomes among American adults are with the Gini index, which runs from zero (everyone has the same income) to one (one person has all of it); higher is more unequal. In 2025 it is {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'none', '2025')} for every plan. His mechanism is about wealth, which our model holds fixed for each group, so we measure income. Each land tax pays what it collects on top of today's taxes, and as everywhere on this site a middling share of the rent escapes it; replacing today's taxes with the land tax, as the traditional version would, leaves less to pay out if today's public spending is kept.

**His premise.** Our model cannot produce it by itself: nothing in it makes builders of capital compete away what capital earns, so what capital earns ends higher than today in every world but one. In the very fast world scarce land, energy and materials end up with nearly all income by 2040, which is his end point reached by scarcity, but a land and resource tax reaches only {_geo_g('model_as_is', 'to_2040', 'very_fast', 'none', '2040', 'rent_share_of_income', 'pct')} of income there. So we also ran his premise as an assumption: from 2030 to 2060, what capital earns above the cost of replacing and running it shrinks to nothing and becomes rent the tax can reach. He says the remainder flows to economic rents; that a land and resource tax can reach all of it is our assumption, and it favors the land tax. This changes nobody's income before tax; it changes only what a tax can collect. Two things follow that tilt the comparison. The first favors the land tax: the income we move into rent is held mostly at the top, while in his story those who occupy the best locations pay. The second favors %%CD%% over Altman's fund: it enlarges the base of the composite's tax while shrinking that of Altman's fund, which taxes land by its value and reaches only a small part of the new rent.

**In the long run (middle path of the slow-adoption world, 2060, where today's owners keep their share of what capital earns).**

- With the model's own returns, the gap widens under every plan: Plan G at the full rate {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'planG_100', '2060')}, Plan G at the rate we assumed for it {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'planG', '2060')}, the tax alone {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'land_tax_100', '2060')}, %%CD%% {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'pick', '2060')}, Altman's fund {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'altman', '2060')}, no plan {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'none', '2060')}. Here the part of Plan G taken from Plan A, a cap that slows the machines and so keeps more people earning, with the permit money paid out, does more than its land tax (Plan A alone: {_geo_g('model_as_is', 'to_2060', 'slow_mid', 'planA', '2060')}, against the tax alone above).
- With his premise assumed, the gap narrows under Plan G and under the tax alone, where the land tax itself does the work, and by less under %%CD%%; under Altman's fund it widens: Plan G at the full rate {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100', '2060')}, Plan G at the rate we assumed for it {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG', '2060')}, the tax alone {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'land_tax_100', '2060')}, %%CD%% {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'pick', '2060')}, Altman's fund {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'altman', '2060')}. Under Plan G at the full rate the top one percent's share of income goes from {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100', '2025', 'top_1_percent_share', 'pct')} to {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100', '2060', 'top_1_percent_share', 'pct')}, and the bottom half's from {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100', '2025', 'bottom_half_share', 'pct')} to {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100', '2060', 'bottom_half_share', 'pct')}. Plan G at the full rate and the tax alone end as the least unequal of the plans we ran this way on all three paths, and less unequal than %%CD%% and Altman's fund at both the low and the high running cost we test for machines (from {_geo_g_mc('0.05')} to {_geo_g_mc('0.7')} for the tax alone). If new firms take over instead, every figure is higher and the top's share grows, but Plan G at the full rate and the tax alone still end below today's ({_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100', '2060', c='new_firms_take_over')} and {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'land_tax_100', '2060', c='new_firms_take_over')}).
- Paid equally to every adult in the world, as the authors propose, the gap among Americans widens even with his premise: {_geo_g('assumed_long_run', 'to_2060', 'slow_mid', 'planG_100_world', '2060')}. We do not measure inequality across the world.

During the take-off, to 2040, the gap widens in every world with no plan. Under Plan G at the full rate, with the model's own returns, it ends below today's in half of our runs and above it in the other half, the higher ones where growth is fastest or new firms take over; with his premise assumed, it ends below today's in most of them. He allows that it may widen during the take-off.

**A way up?** Our model cannot say. Its people are fixed groups, and it holds each group's share of wealth fixed, so it cannot test the mechanism he describes: the rich spending down their savings to outbid everyone else for the best locations, and people choosing how much of their dividend to spend on where they live. An equal payment, however large, leaves everyone in the same place in line, and because our groups are fixed, no one in the bottom fifth can reach the top fifth in any of our runs; that is a limit of the model, not a finding about the plan.

**Our reading.** If what capital earns is competed away, as he expects, a full tax on land and resource rents paid to Americans shrinks the income gap over the long run more than %%CD%% or Altman's fund, the other designs we ran this way, with or without Plan A's cap. That premise is his, not our model's, and the evidence on it is mixed: the return capital must earn has fallen in the United States, but what it no longer needs to earn has gone to profits that one study ties to firms facing less competition ([source](https://onlinelibrary.wiley.com/doi/10.1111/jofi.12909)), which a tax on land does not reach.
"""
R7_EXTRA = {
 "pick": f"""### Who the bridge does not reach

The bridge replaces part of a lost wage. A person who was never hired has no wage to replace. We checked it directly: in every run, the 22-year-old who never gets a first job has the same income under this design with its bridge and without it. If firms stop hiring before they lay anyone off, this is the group that bears the cost.

What in this design reaches that person is the equal check, and nothing else. In the fast world it leaves them in 2040 at {rng('pick', 'own_scale', 'fast', 'never_hired')} of what a first job would have paid, against {N('site/outcomes/none/own_scale/fast/classes/never_hired/in_2040/low')} with no plan. At the low end, where a later Congress has cut the program and much of the tax escapes, that is no better than today's safety net.

Two published designs would do more for this person: a floor under every income ([the negative income tax](nit.md)) and a job open to anyone ([the job guarantee](job-guarantee.md)). What each leaves that person is on [the methods page](../how-we-tested.md#a-second-way-jobs-go). We have not added either to this design.""",
 "altman": f"""**What the charge on land does.** We ran the fund with and without its charge on land. In the very fast world, where owners of scarce things take the gains, the charge on land is most of what the fund pays: without it the middle adult's income in 2035 is {kv(LT + '/outcomes/altman_without_land_levy/very_fast/classes/median_worker/in_2035')} times the 2025 level, against {kv(LT + '/outcomes/altman_as_published/very_fast/classes/median_worker/in_2035')} with it. In the other worlds it matters little by 2040. The charge starts from the published figure for the rent of land, {N('site/land_base_note/sourced_land_rent_share', 'pct', 'READ')} of national income in 2025; the sources are on [the methods page](../how-we-tested.md#what-land-and-natural-resources-earn). The full comparison is on [the Plan G page](planG.md#the-land-tax-without-plan-a).""",
 "planA": f"""**A published response.** In December 2026 two writers proposed an amended version, [Plan G](planG.md), which adds a tax on land and natural resources to this plan. Their claim about this plan's own numbers, and what we found when we checked it, are on that page.""",
}
