# For experts

Everything on this site is generated from one results file by code anyone can run: [the code](https://github.com/kylekillen/aiplanscompared). We would rather be corrected than believed.

## Run it

Everything is in one repository. At its top, `make` sets up a pinned Python environment, rebuilds `results.json` from the model, builds this site without its audio, and runs the verifier and the tests. The verifier fails if any figure on a page does not match the results file, or if a withdrawn claim reappears. After that, `make check-clean` confirms that the results, tables and pages committed to the repository are exactly what the code produces. The model itself, with its equations and parameters, is written out in [the technical write-up](technical.md).

## Where each claim lives

Every figure on the site is written in the content files with its key in `results.json` and one of three tags (READ, DERIVED, ASSUMED). The figures for this site are under the key `site`:

- `site/outcomes/<plan>/<own_scale or matched_scale>/<world>/classes/<household>/<measure>` holds each range and names the variant that produced each end.
- `site/matched_scale/sizing` holds what each plan's dial had to be set to.
- `site/parameters` holds every constant introduced for the site, tagged in the code.
- `site/sources_read` holds every figure we took from a source, the saved file it came from and the text around it. The build searches the saved file for it each time.
- `site/leakage_used` and `site/permit_leakage_used` hold the shares of each tax assumed to escape, taken from the study of how much tax escapes.

The technical write-up (`paper/TECHNICAL.md`, shown on [its own page](technical.md)) holds the derivations and states the model as it is now. Earlier rounds of the model, and every change made between them, are recorded in `CHANGELOG.md`; changes to these pages are in [the changelog](changelog.md).

## The model in one paragraph

A constant-elasticity growth block with machines, ordinary capital, labor and a fixed factor (land, energy, materials). A permit block that prices the right to build under a cap. A synthetic population of households built from the Federal Reserve's distributional accounts. A fiscal path. Plans are instruments: a levy on a pool, paid per adult, in cash, in kind or as a vested stake. The first four worlds are four settings of pace, and the fifth is a separate slow-adoption path run to 2060, with the "very fast" world calibrated to the growth the authors of Plan A (AI Futures Project)' own tool gives at the measured elasticity.

## Shortcuts taken for this site's figures

- Leakage is applied as a flat share of revenue, read off the curves from our study of how much tax escapes, at each plan's effective rate. That study models hidden machines dynamically; the figures for this site do not.
- Growth responds to the rate written in the law, not the rate actually paid. So leakage costs revenue in the model and does not soften the tax's effect on saving and on the building of machines. Within the tax on capital income, the part that falls on rents is not separated from the part that falls on new investment: the whole rate slows saving and the building of machines. A tax on land and natural resources alone is treated as not slowing growth, because in the model land and natural resources are not built or saved for.
- Universal Basic Services (UCL Institute for Global Prosperity) is valued at cost and funded from capital income. That funding is our assumption; the 2017 costing pays for it by cutting the income-tax personal allowance. The rate needed is approximated as the share of national income divided by [[0.5||site/parameters/UBS_TAX_BASE_SHARE||ASSUMED]].
- The share of services aimed at the poorest fifth ([[40%||site/parameters/UBS_TARGETED_SHARE||DERIVED]], from the 2017 British costing) goes to any of the three examples without work, from the year they are out of work.
- Garman's Citizens' Equity is run without its ten-year phase-in.
- Pressley's federal job guarantee produces no output in our model. Its authors describe public-service work; we did not value it. Take-up is all or nothing: the displaced only, or everyone in the workforce, which we take to mean 2025 earnings of at least [[$15,080||site/parameters/JG_MIN_PRIOR||ASSUMED]]. There is no upper limit; the job's pay works as a floor, so only people whose income would otherwise be lower gain from it.
- The retiree and the top groups are computed for the site; the other households come from the comparison's archetypes.
- The two households who lose their jobs are never rehired. They hold the typical savings of people of their age and pay in the Federal Reserve's 2025 Survey of Consumer Finances, as does the retiree, and a home they live in earns its rental value, which moves with the price of ordinary housing. Each household's 2025 income includes what its holdings earn, and every later year is measured against that total. Today's safety net fills income up to its level for all three examples without work and is never paid on top of a plan's payment. The safety net, Social Security and every plan's fixed-dollar floor rise each year with the prices of goods, services and housing and are never cut, as Social Security is by law.
- The bridge in the composite design (a tax on capital income, a tax on land and resource rents, an equal check and a wage bridge) is [[50%||site/parameters/BRIDGE_RHO||ASSUMED]] of the lost wage up to [[$100,000||site/parameters/BRIDGE_CAP||ASSUMED]], less the check, with no end date. Other rules are under `site/bridge_rule_check`.
- When a program is cut, cash payouts, bridges and floors fall to a third and the tax stays. Vested shares are assumed untouched (`VEST_HOLDS`), except that Altman's American Equity Fund is also run with new grants stopped and with the payout on vested shares cut like a check. Citizens' Equity is not given those harder cases, which flatters it.
- The negative income tax (Jacobs and Imas; Schreiber and Shapira) is run four ways and the job guarantee three: rising with prices only, and rising with average income per adult. MOSAIC's own rule ties the floor to earmarked revenue, which is not modeled, and the House resolution gives no rule for its wage. Both are paid from borrowing.
- Where displacement never passes two percent of the workforce, the two examples who lose their jobs lose them in [[2035||site/parameters/DISPLACED_FALLBACK_YEAR||ASSUMED]] by assumption.
- Altman's fund is run on all companies, with no size threshold and without his phase-in. Recipients are assumed to keep their shares.
- The government's accounts assume the debt's interest rate equals the growth rate of national income. Nothing is modeled after the end of each world's run: 2040, or 2060 in the slow-adoption world. No tax rise or spending cut ever pays the debt down.

## What we most want attacked

- **The safety value of a cap.** We did not model it. The Plan A authors' own figures (the chance of avoiding a takeover at about [[72%||site/sources_read/authors_odds_avoid_takeover_planA/value||READ]] if their whole plan is attempted, against [[50%||site/sources_read/authors_odds_avoid_takeover_planB/value||READ]] for the next strategy on their list (sabotaging China's AI program and using the lead for safety work) and [[25%||site/sources_read/authors_odds_avoid_takeover_planD/value||READ]] for an all-out race between AI companies. These are one author's rough estimates; his co-authors give somewhat higher figures for their plan and a wide spread for a race) are the only numbers we found. An independent estimate of what a cap by itself adds would be the first evidence on whether the composite with a cap (the composite design plus a limit on new AI chips and robots) is worth its cost.
- **How much of a tax on machine income escapes.** Where do AI firms book compute income today? Our curves come from corporate profit shifting and the tax gap. Our middle reading at a [[25%||site/parameters/PICK_RATE||ASSUMED]] rate is [[30%||site/leakage_used/none/central/0.25||DERIVED]].
- **Whether hidden machines can replicate.** If they can, smuggling breaks a cap outright.
- **The growth response to taxing machines.** We assume an elasticity of [[0.5||comparison/parameters/EPS||ASSUMED]]. Under the uncapped explosive world the tax in the composite design lowers 2040 output to [[84%||site/outcomes/pick/own_scale/explosive/plan/GDP_2040_over_no_plan_no_cap/low||DERIVED]] of the no-plan level.
- **The speed of uncapped growth.** We assume machines grow [[8||comparison/parameters/G_UNCAPPED||ASSUMED]]-fold a year without a cap. The cost of the cap follows from it.
- **The wage bridge.** Our rule is an assumption. At [[75%||site/parameters/BRIDGE_ALT_RHO||ASSUMED]] and no upper limit on the wage, a professional who loses the job ends 2040 in the fast world on [[0.26||site/bridge_rule_check/rules/larger_bridge_no_cap/fast/classes/displaced_professional/in_2040/low||DERIVED]] to [[0.71||site/bridge_rule_check/rules/larger_bridge_no_cap/fast/classes/displaced_professional/in_2040/high||DERIVED]] of the old income, against [[0.13||site/outcomes/pick/own_scale/fast/classes/displaced_professional/in_2040/low||DERIVED]] to [[0.34||site/outcomes/pick/own_scale/fast/classes/displaced_professional/in_2040/high||DERIVED]] under our rule; with no bridge, [[0.12||site/bridge_rule_check/rules/no_bridge/fast/classes/displaced_professional/in_2040/low||DERIVED]] to [[0.26||site/bridge_rule_check/rules/no_bridge/fast/classes/displaced_professional/in_2040/high||DERIVED]].
- **Whether vested shares survive a hostile Congress.** We run Altman's fund three ways. The paired comparison is under `site/paired_composite_vs_altman`.
- **The matching rule.** We match on the share of national income paid to households as a universal payment over 2032 to 2040, weighted by output, in one world. A year-by-year match, or a match on present-value cost to the budget, gives a different rate. The budget figures to build one are under `plan` in each cell of `site/outcomes`.
- **The land figure, and what a tax can reach.** A tax reaches only the measured part of what the model's scarce factor earns ([[12.5%||site/land_base_note/measured_fixed_factor_share_percent||READ]] of national income in 2025, not the model's [[21%||site/land_base_note/model_fixed_factor_share_of_income_2025||DERIVED]]). Whether the rest should be taxable as ordinary capital income is a judgment; runs in which a tax reaches all of it are under `site/land_correction/before`.
- **The land part.** The rate, the range for what escapes ([[5.0%||site/parameters/LAND_LEAK/low||DERIVED]] to [[48%||site/parameters/LAND_LEAK/high||DERIVED]]), the overlap with property taxes and royalties that already exist, and above all the constitutional question. The runs with and without it are under `site/composite_land_part`.
- **Who bears the tax.** Owners bear all of it in the model. Nothing is passed on to wages, prices or land values.
- **The substitution elasticity.** It decides whether the boom happens and who owns the bottleneck. It cannot be measured in advance.
- **Our rendering of plans whose authors give no numbers**: the triggered tiers (Anthropic; Jacobs and Imas), OpenAI's Public Wealth Fund, the negative income tax, Bastani's Fully Automated Luxury Communism. If you wrote one of these and we sized it wrongly, tell us the size.

## How to tell us

%%FEEDBACK_CHANNEL%%. Name the page and the figure. If you have the results file, its key is better still. Corrections are logged in [the changelog](changelog.md), with credit if you want it.
