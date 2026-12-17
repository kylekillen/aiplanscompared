# What we got wrong

This review has been through eight rounds of work, four of them by a hostile referee whose job was to break it. A good deal broke. We list it here plainly, because a review that hides its corrections cannot be trusted on the rest. Nothing below was quietly edited away: the earlier text still stands in the working paper, each change marked in place.

Lines beginning "Withdrawn" quote what we said. We no longer say it. Earlier drafts called the design we chose "the pick," and the quotations keep that word.

Every change to the site since it was first built is dated in [the changelog](changelog.md).

## Round one: the first model of Plan A (AI Futures Project)

Then a referee re-ran it.

> Withdrawn: our independent model reproduces their permit revenue.

It did not. The match came from a timing error in which buyers of permits paid [[2.41||referee_revision/own_model_lag_feasibility/by_lag/lag=0.0/ratio||DERIVED]] times what the machines ever earned. On a timing that works, they pay [[0.65||referee_revision/own_model_lag_feasibility/by_lag/lag=1.0/ratio||DERIVED]] times. Every later comparison uses the timing that works.

> Withdrawn: the authors' own model has a milder version of the same error.

That sentence was an accusation with nothing a reader could check, and it was loosely worded. Here is what we found, and how to check it. We looked at the authors' published Economic Growth Explorer, using only its own output as we saved it at the start of December 2026. Its permit price counts a full year of earnings for the year the permit is bought. Its stock of machines is dated the first of January, and its code says a machine permitted during a year first appears in the next January's stock. Take a chip permit bought in 2032. The explorer prices it at [[$7,081||site/planA_timing_example/chip_permit_bought_2032/permit_price||DERIVED]], which is [[80%||site/planA_timing_example/chip_permit_bought_2032/auction_share||DERIVED]] of the discounted earnings above cost for [[2032||site/planA_timing_example/chip_permit_bought_2032/surplus_counted_in_price_first_year||DERIVED]] through [[2034||site/planA_timing_example/chip_permit_bought_2032/surplus_counted_in_price_last_year||DERIVED]]; we rebuilt that price from their own yearly figures and got [[$7,081||site/planA_timing_example/chip_permit_bought_2032/price_rebuilt_from_their_series||DERIVED]]. Counted over [[2033||site/planA_timing_example/chip_permit_bought_2032/in_fleet_first_year||DERIVED]] through [[2035||site/planA_timing_example/chip_permit_bought_2032/in_fleet_last_year||DERIVED]], the years the chip is in the stock, the same earnings come to [[$4,232||site/planA_timing_example/chip_permit_bought_2032/surplus_while_in_fleet_undiscounted||DERIVED]] before discounting and [[$2,536||site/planA_timing_example/chip_permit_bought_2032/surplus_while_in_fleet_discounted||DERIVED]] after, so that buyer pays [[2.79||site/planA_timing_example/chip_permit_bought_2032/price_over_discounted_surplus_while_in_fleet||DERIVED]] times what the chip then earns. It is not the same in every year or for every machine: a robot permit bought in 2032 costs [[$179,676||site/planA_timing_example/robot_permit_bought_2032/permit_price||DERIVED]] against [[$204,378||site/planA_timing_example/robot_permit_bought_2032/surplus_while_in_fleet_discounted||DERIVED]] of discounted earnings on the same calendar, so that buyer does not overpay. We assume a chip lasts [[3||site/planA_timing_example/chip_permit_bought_2032/life_years||DERIVED]] years and a robot [[5||site/planA_timing_example/robot_permit_bought_2032/life_years||DERIVED]], with nothing left at the end, and discount at the explorer's own interest rate. The authors may intend a different calendar from the one we read in their code, and they may have changed the explorer since. A short script that prints the full table from their numbers is part of our code, and we will send it to them with this page.

> Withdrawn: the most equal America on record.

We compared a transfer with a series measured before taxes and transfers. On the right yardstick the record for the bottom half's share of income is [[25.86||referee_revision/history_post_tax/b50_post_tax_max/1||DERIVED]] percent, set in [[1976||referee_revision/history_post_tax/b50_post_tax_max/0||DERIVED]], and Plan A's best case is roughly a tie with it.

> Withdrawn: a million showed up one time in a hundred.

That described the box we drew, not odds. We stopped calling those shares probabilities.

> Withdrawn: loosening the safety cap always raises the check.

True only because we made machines nearly free to build.

> Withdrawn: protect the share with a supermajority.

A law cannot bind a later budget. At that point we said the strongest design was shares each citizen owns outright, and that nobody had shown even that holds. A later round went further: shares protect past grants at most (see round six).

We also corrected seven citations. And we ran the authors' own tool at the measured value of the number everything turns on, how easily machines substitute for other capital. Growth fell to about [[22%||referee_revision/authors_explorer_sigma_Y_sweep/by_sigma/0.5/growth_2032_37||DERIVED]] a year. That became our "very fast" world. (That figure is for 2032 to 2037. Over 2030 to 2040, the window the rest of the site quotes, the same world grows about [[17%||site/world_growth_windows/very_fast/growth_2030_40||DERIVED]] a year. Both numbers appeared on the site without that explanation.)

## Round two: the comparison

Between the first run of the comparison and the one we reported, we changed nine things, each listed in the changelog. The largest: we had taxed half of all scarce-resource income under Altman's land levy when his text taxes land value alone. Fixing that cut the number of growth worlds in which his fund came first.

Then a second referee re-ran it.

> Withdrawn: from 2032 on, with the cap working and the deal holding, it beats every single rival.

True only on the permit timing the first referee had already found unworkable. On the workable timing Plan A's check in 2035, in our model, falls from [[$793,063||collectability/tie_out/planA_cheque_2035_section13||DERIVED]] to [[$363,100||comparison_referee/permit_timing/lag=1.0/planA_dividend_2035||DERIVED]]. Those are model outputs under the authors' explosive growth, not forecasts, and we no longer quote check sizes at all.

> Withdrawn: the best plan I could build is Plan A with three things bolted on.

The comparison had made every rival live under Plan A's cap. Give each plan the world it would create, and the same three things without Plan A do as well or better on income.

> Withdrawn: its tax costs the economy nothing while the cap binds.

The cap itself costs [[68%||collectability/deadweight/G=8/cap_costs_share_of_2040_output||DERIVED]] of 2040 output in the explosive world, on our assumption about uncapped growth.

The referee also found that our scoreboard mostly measured size. The rank correlation between a plan's size and its score was close to minus one; in today's model it is [[-1||comparison_referee/size_and_regret_rank_correlation||DERIVED]]. That is why every plan is now also run resized to one common size.

## Round three: can the tax be collected?

We had assumed capital taxes collect in full. They do not. We added estimates of how much of each tax goes uncollected, drawn from the record of older taxes. Then a third referee went through it.

> Withdrawn: the levy beat Plan A in twenty-eight to thirty-two of thirty-two worlds.

> Withdrawn: seventeen to thirty-two.

Both counts scored a win of half a percent as a win. With a margin, most of those worlds are ties. We stopped quoting win counts. The direction survived three hostile rounds; the scoreboard did not.

> Withdrawn: both leak about equally.

We had built that in. It was not a finding.

> Withdrawn: the customer-based version leaked least in every test.

Assumed, not tested. Nobody has ever run such a tax.

The referee also found an error in our formula for income shifted abroad. It moved results by a point or two and changed no conclusion. It is reported beside the original.

## Closing the gaps

> Withdrawn: DeepMind's favorite policy, free basic services, is not in the comparison.

The second half was true and is now fixed. The first half was wrong. Once we could read the full paper, its recommended sequence turned out to be unemployment insurance, then a negative income tax, then universal basic capital. Universal Basic Services (UCL Institute for Global Prosperity) is the policy that scores highest for durability, from a simulated panel of AI agents given economists' personas; it is not the one the paper recommends. We had read only the summary essay.

We had also said the primary text of Bores's AI Dividend and of Garman's universal basic capital could not be found. Both were found. Bores's contains no numbers. Garman's is now in the comparison.

One choice of ours changed during this round. We first counted a "gap year" as any year a displaced worker lived on less than half of their old income. That line sat exactly on the bridge's replacement rate, so a one percent change in prices flipped every year in or out. We now report two lines, [[50%||site/parameters/GAP_HALF||ASSUMED]] and [[25%||site/parameters/GAP_QUARTER||ASSUMED]], side by side.

## Round four: the site itself

A fourth referee went through the pages you are reading before anyone outside saw them. None of this was published; we list it anyway.

> Withdrawn: the Plan A authors say a cap lifts the odds of avoiding an AI takeover from about fifty percent to about seventy-two.

The lower figure is their estimate for their next best plan, not for a world with no plan. For an all-out race their figure is [[25%||site/sources_read/authors_odds_avoid_takeover_planD/value||READ]]. We had understated their claim. The figures are also for their whole plan, not the cap alone.

> Withdrawn: DeepMind's panel scores it the most durable policy across all three of its scenarios.

The panel is simulated: AI agents given the personas of real economists. And universal basic services has the highest overall score, not the highest in each scenario.

> Withdrawn: the low end is the levy cut to a third by a later Congress.

In the model the tax stays and what is cut is the payout, bridge included.

> Withdrawn: it stands on the firmest legal ground of any plan here.

Spending plans face no such question at all, and we are not lawyers. Every court judgment on this site is now marked as our reading.

> Withdrawn: every citizen holds one equal share that cannot be sold.

The text of Garman's Citizens' Equity that we read then, its executive summary, says citizens receive equal shares and does not say they cannot be sold. That withdrawal was itself a mistake. Garman's longer article says each citizen receives one share that is "non-transferable, non-alienable" and not subject to sale, and his monograph says a citizen's account "cannot be sold, pledged as collateral, or transferred to others." The statement stands, and the plan's page says so again.

> Withdrawn: a gesture; even every lab giving everything would not match the other plans.

It would fall short of what Plan A pays. It would beat several plans on the list. And the offer is known only from a press report.

> Withdrawn: too small a size to matter by its own arithmetic.

That was a judgment dressed as arithmetic. The proposer calls the same sums meaningful.

> Withdrawn: the pick is the plan that does acceptably in all of them.

It pays something in all of them. It does not leave every household acceptably off, and the home page now says who it fails.

The same round found that two households were mislabeled. The "entry worker" and the "displaced professional" are people who lose their jobs in the first wave, and in the model at the time they were never rehired. In the fast world they are a small minority, and the tables read as if they were typical. They are now labeled for what they are. It found that the wage bridge in the composite design (a tax on capital income, a tax on land and resource rents, an equal check and a wage bridge) had an upper limit we had not stated: it counts a lost wage only up to [[$100,000||site/parameters/BRIDGE_CAP||ASSUMED]]. It found that we had put Anthropic's capital accounts last in its ladder when its text puts them first, that we had described three Senate bills as closer to an open-ended wage bridge than they are, and that we had run the negative income tax (Jacobs and Imas; Schreiber and Shapira) and Pressley's federal job guarantee with fixed levels where their sources let them rise. Those two were flagged on their pages and, at that point, not re-run. They have been re-run since: see the next round but one.

## Round five: reading it cold

A reader who came to the draft with no background could not tell what the site was about, who had written the plans, or whose idea the winning design was. The draft opened on its verdict and called the winner "the pick," as though it were somebody's published plan. It is not.

> Withdrawn: our pick.

It is a composite that this review assembled from parts of published plans. The site now says so where the design first appears, credits each part to its source, and names the closest published plan beside it. Every plan is now introduced with its author before it is judged, and has one name used throughout.

## Round six: a review from outside

Every round above was Claude checking Claude. In December 2026 an AI model from another company, OpenAI, was given the full text of this site and asked whether it was fit to send to the plans' authors. Its answer was no, not as a ranking. We checked each of its objections against the model's code and the saved sources. Most were right. What changed:

> Withdrawn: tested best.

The label said the test had picked a winner. The text beside it said the choice was our judgment. Both could not stand. The labels now say "our choice," the rule behind the choice is written down, and the composite design and Altman's American Equity Fund are shown run by run. Those paired runs changed what we say: most of the lead of the composite design over Altman's fund is its wage bridge, which could be added to either, and by 2040 in the very fast world Altman's fund was ahead in every paired run. Round eight, below, changed that last point.

> Withdrawn: if the odds are roughly right, a few percent of income either way is a small matter.

We have no estimate of what a cap adds to safety, and our own figure for what it costs in output in the explosive world is [[68%||site/output_cost_of_cap/explosive||DERIVED]], not a few percent. We no longer rank anything on safety. The safety odds we quote are one author's estimates for Plan A as a whole, and we now say so.

> Withdrawn: this is the pace the Plan A authors expect.

The authors call their plan a recommendation, not a prediction, and their growth figure is for their plan with its cap in force.

Three errors in the model's examples, all fixed and re-run. The two people who lose their jobs kept them in the world where little happens, because job losses there never reached the level that triggers their dismissal; the table showed them gaining. They now lose their jobs in every world. Today's safety net was added on top of a plan's payment for one example and not for the other two; it now works one way for all. And free services aimed at the poorest fifth went to one example only; they now go to anyone with no job and no assets.

The negative income tax and the job guarantee were run at fixed levels although their sources let them rise. Both are now run both ways, the job guarantee is also run open to anyone in the workforce as its resolution says, and neither is ranked, because the choice between those versions is ours and not their authors'.

Wording about named plans was checked against the saved sources and corrected on the pages for Altman's fund, Sanders' AI Sovereign Wealth Fund Act, OpenAI's Public Wealth Fund, OpenAI's reported proposal, Citizens' Equity, the triggered tiers (Anthropic; Jacobs and Imas), universal basic services, Bastani's Fully Automated Luxury Communism, the negative income tax and the job guarantee. Each plan page now separates what its author proposed from what we assumed to run it. We had described the work of Korinek and Lockwood as support for taxing capital income from the start; they recommend taxes on spending first. We had called Jacobs and Imas's paper DeepMind's; it is theirs.

The reviewer was wrong, or only partly right, on some points, and we say so in our written response, which goes to the authors with this site. The largest: the middle adult was always a true weighted median, not an average of the employed and the displaced. Our word for it, "blend," was what misled.

## Round seven: two outside pieces

In December 2026 two pieces were published that bear on this review. We treated them as reviews: we checked each claim against the sources and the model, and changed the site only where a piece offered a published plan with a stated mechanism or a challenge to one of our assumptions that came with evidence.

**Matt Clancy, [How fast can a rich country grow?](https://mattsclancy.substack.com/p/how-fast-can-a-rich-country-grow).** He challenged our assumption about pace: our two fastest worlds assume firms adopt machines as fast as machines improve. He gave evidence that they would not. What we did: added a fifth world, slow adoption, run on three paths to 2060; added a run of his end state, in which wages survive; added a second way jobs go, the hiring freeze his arithmetic starts from, and an eighth household, a 22-year-old who never gets a first job; and put the economists' survey he cites on the methods page as evidence on how likely each world is. What it showed: the wage bridge in the composite design does not reach a person who was never hired, which we had not said; and over a long horizon Altman's fund pulls ahead of the composite design because it keeps growing.

**Jeremy L. Amadé Hill Edwards and Lars Doucet, [Plan G (Progress and Poverty): Avoiding Permanent Techno Feudalism](https://blog.landeconomics.org/p/plan-g-avoiding-permanent-techno).** They proposed a plan with a mechanism, so it earned the same test as the others: [Plan G](plans/planG.md) is now a tested plan. Their claim that Plan A's own simulation sends [[30||site/sources_read/planG_thirty_cents/value||READ]] to [[50||site/sources_read/planG_fifty_cents/value||READ]] cents of each dividend dollar to land holds only in part: both figures are in the Plan A authors' materials, but neither is an output of their simulation, whose own land share of spending rises from [[6.8%||site/planG_claim_check/authors_explorer_land_share_of_spending/2025||DERIVED]] to [[11%||site/planG_claim_check/authors_explorer_land_share_of_spending/2040||DERIVED]]. Their claim that land money steadies revenue as the cap loosens holds in our model, more than we expected. And testing their land tax showed two things about our own findings: the lead of Altman's fund in the very fast world came from its charge on land, and a land and resource tax alone kept pace with both leading designs, as they then stood, for the middle adult.

We also found a fault of our own. Since the first comparison, our model has started the land charge in Altman's fund from more land rent than the published figures support (about [[11%||site/land_base_note/altman_land_levy_base_share_of_income_2025_as_run_before_round_8||DERIVED]] of income, against a sourced [[6.8%||site/land_base_note/sourced_land_rent_share||READ]]). The tax in the composite design fell on the same enlarged income. We changed neither main run in that round. Round eight, next, corrects both.

## Round eight: the land figure

December 2026. This round corrects a fault of ours and changes the design we would choose.

**What was wrong.** Our model treats land, energy and materials as one scarce thing. To make growth behave, it gives that thing about [[21%||site/land_base_note/model_fixed_factor_share_of_income_2025||DERIVED]] of national income in 2025, where published accounts measure [[12.5%||site/land_base_note/measured_fixed_factor_share_percent||READ]]. Every tax in the model that fell on that income collected from the larger figure. The charge on land in Altman's fund started from land rent of about [[11%||site/land_base_note/altman_land_levy_base_share_of_income_2025_as_run_before_round_8||DERIVED]] of national income, against a published [[6.8%||site/land_base_note/sourced_land_rent_share||READ]]. The tax in the composite design fell on the same enlarged income.

**Since when.** Since the first comparison of plans, round two on this page, and so in every version of this site. We found it in round seven and changed nothing then, because correcting one design and not the other would have been unfair, and correcting both moved most of the numbers on the site. The owner of the site has since ruled that both be corrected.

**What we changed.** In every world, a tax now reaches only the measured part of that income. Land rent starts at the published share and natural-resource rent at [[1.28%||site/sources_read/worldbank_us_resource_rents_2021/value||READ]], and both grow in step with what the model says scarce things earn. This applies to every plan that touches that income: Altman's fund, the composite design and the composite with a cap (the composite design plus a limit on new AI chips and robots), Citizens' Equity, the Public Wealth Fund, Plan G and the land tax tested with it. We also stopped assuming that a tax on land collects everything it is owed.

**What moved.** The adult in the middle in 2040, as a multiple of 2025 income, before and after, with nothing else changed. The first pair of columns is the tax on capital income and the check from the composite design, before any land part was added:

| Growth world | The tax on capital income and the check, before | After | Altman's fund, before | After |
|---|---|---|---|---|
| Little happens | [[1.3||site/land_correction/before/composite_without_land_part/little_happens/classes/median_worker/in_2040/low||DERIVED]] to [[1.5||site/land_correction/before/composite_without_land_part/little_happens/classes/median_worker/in_2040/high||DERIVED]] | [[1.3||site/land_correction/after/composite_without_land_part/little_happens/classes/median_worker/in_2040/low||DERIVED]] to [[1.4||site/land_correction/after/composite_without_land_part/little_happens/classes/median_worker/in_2040/high||DERIVED]] | [[1.3||site/land_correction/before/altman/little_happens/classes/median_worker/in_2040/low||DERIVED]] to [[1.5||site/land_correction/before/altman/little_happens/classes/median_worker/in_2040/high||DERIVED]] | [[1.3||site/land_correction/after/altman/little_happens/classes/median_worker/in_2040/low||DERIVED]] to [[1.4||site/land_correction/after/altman/little_happens/classes/median_worker/in_2040/high||DERIVED]] |
| Fast | [[2.1||site/land_correction/before/composite_without_land_part/fast/classes/median_worker/in_2040/low||DERIVED]] to [[2.6||site/land_correction/before/composite_without_land_part/fast/classes/median_worker/in_2040/high||DERIVED]] | [[2.1||site/land_correction/after/composite_without_land_part/fast/classes/median_worker/in_2040/low||DERIVED]] to [[2.5||site/land_correction/after/composite_without_land_part/fast/classes/median_worker/in_2040/high||DERIVED]] | [[2.1||site/land_correction/before/altman/fast/classes/median_worker/in_2040/low||DERIVED]] to [[2.6||site/land_correction/before/altman/fast/classes/median_worker/in_2040/high||DERIVED]] | [[2.1||site/land_correction/after/altman/fast/classes/median_worker/in_2040/low||DERIVED]] to [[2.5||site/land_correction/after/altman/fast/classes/median_worker/in_2040/high||DERIVED]] |
| Very fast | [[0.42||site/land_correction/before/composite_without_land_part/very_fast/classes/median_worker/in_2040/low||DERIVED]] to [[2.1||site/land_correction/before/composite_without_land_part/very_fast/classes/median_worker/in_2040/high||DERIVED]] | [[0.33||site/land_correction/after/composite_without_land_part/very_fast/classes/median_worker/in_2040/low||DERIVED]] to [[1.5||site/land_correction/after/composite_without_land_part/very_fast/classes/median_worker/in_2040/high||DERIVED]] | [[0.52||site/land_correction/before/altman/very_fast/classes/median_worker/in_2040/low||DERIVED]] to [[2.6||site/land_correction/before/altman/very_fast/classes/median_worker/in_2040/high||DERIVED]] | [[0.39||site/land_correction/after/altman/very_fast/classes/median_worker/in_2040/low||DERIVED]] to [[1.8||site/land_correction/after/altman/very_fast/classes/median_worker/in_2040/high||DERIVED]] |
| Explosive | [[19||site/land_correction/before/composite_without_land_part/explosive/classes/median_worker/in_2040/low||DERIVED]] to [[51||site/land_correction/before/composite_without_land_part/explosive/classes/median_worker/in_2040/high||DERIVED]] | [[18||site/land_correction/after/composite_without_land_part/explosive/classes/median_worker/in_2040/low||DERIVED]] to [[44||site/land_correction/after/composite_without_land_part/explosive/classes/median_worker/in_2040/high||DERIVED]] | [[19||site/land_correction/before/altman/explosive/classes/median_worker/in_2040/low||DERIVED]] to [[45||site/land_correction/before/altman/explosive/classes/median_worker/in_2040/high||DERIVED]] | [[18||site/land_correction/after/altman/explosive/classes/median_worker/in_2040/low||DERIVED]] to [[40||site/land_correction/after/altman/explosive/classes/median_worker/in_2040/high||DERIVED]] |
| Slow adoption | [[0.92||site/slow_adoption/land_correction_before/composite_without_land_part/classes/median_worker/in_2040/low||DERIVED]] to [[1.4||site/slow_adoption/land_correction_before/composite_without_land_part/classes/median_worker/in_2040/high||DERIVED]] | [[0.91||site/slow_adoption/composite_land_part/outcomes/without_land_part/classes/median_worker/in_2040/low||DERIVED]] to [[1.4||site/slow_adoption/composite_land_part/outcomes/without_land_part/classes/median_worker/in_2040/high||DERIVED]] | [[0.94||site/slow_adoption/land_correction_before/altman/classes/median_worker/in_2040/low||DERIVED]] to [[1.4||site/slow_adoption/land_correction_before/altman/classes/median_worker/in_2040/high||DERIVED]] | [[0.93||site/slow_adoption/outcomes/altman/own_scale/classes/median_worker/in_2040/low||DERIVED]] to [[1.4||site/slow_adoption/outcomes/altman/own_scale/classes/median_worker/in_2040/high||DERIVED]] |

The very fast world moved most, because there the owners of scarce things take most of the gains. In the other worlds the change is a few percent, more at the top of the explosive world's range. The order of the two designs did not change: with only the correction made, Altman's fund is ahead in the very fast world in every paired run by 2040, as before (the ratio of the two incomes is [[0.57||site/land_tax/paired_composite_without_land_part_vs_altman/very_fast/median_worker/in_2040/low||DERIVED]] to [[0.93||site/land_tax/paired_composite_without_land_part_vs_altman/very_fast/median_worker/in_2040/high||DERIVED]], against [[0.53||site/land_correction/before/paired_composite_without_land_part_vs_altman/very_fast/median_worker/in_2040/low||DERIVED]] to [[0.90||site/land_correction/before/paired_composite_without_land_part_vs_altman/very_fast/median_worker/in_2040/high||DERIVED]] before). In round seven we wrote that this lead might not survive the correction. That was from correcting his charge on land alone; with both designs corrected, it survives.

**What we added in the same round.** The composite design now carries a tax on land and resource rents, credited to Altman's fund and to Plan G. With that part, the two designs are mixed in the very fast world by 2040 ([[0.89||site/paired_composite_vs_altman/own_scale/very_fast/median_worker/in_2040/low||DERIVED]] to [[1.5||site/paired_composite_vs_altman/own_scale/very_fast/median_worker/in_2040/high||DERIVED]]), and the composite design is ahead through 2035. The runs with and without the land part are on [the design's page](plans/composite.md#the-land-and-resource-part).

> Withdrawn: no shares are taken and no land is taxed directly, so the two legal questions do not arise.

We gave that as the reason to prefer the composite design to Altman's fund. With its land part, the composite design taxes land, and a federal tax on land value runs into the Constitution's rule on direct taxes. It now shares one of the two questions.

**What was not re-run.** The first comparison of plans and the study of how much tax escapes, rounds two and three on this page, are a record of what we found then and still use the old figure. Nothing in the tables on this site comes from them except the estimates of how much of a tax on capital income escapes.

## Round nine: savings, houses, and when new firms take over

December 2026. Two faults of ours, both raised by the owner of this site, and both now fixed and re-run.

> Withdrawn: a professional who loses the job has nothing but the safety net.

We had given the professional who earned [[$250,000||site/baseline_2025/professional_wage||ASSUMED]] a year no savings at all. Nobody on that salary in their forties looks like that. The Federal Reserve's 2025 survey of household finances puts the typical net worth for that age and pay at [[$1,091,453||site/asset_mix/scf_median_net_worth/displaced_professional||READ]], mostly retirement accounts and a house, and finds none of them with next to nothing. The professional, the 22-year-old and the retiree now hold what the survey finds for people like them, and the rent a home saves its owner counts as income that moves with the price of ordinary housing. With no plan, the professional who loses the job now keeps a real part of the old income instead of almost none of it. Our first version of this change let a home's rental value grow with what land earns, which in the very fast world rises far faster than the price of the housing the same family pays for, so homeowners showed income they would not have. Our own review caught it before it was published, and a home's value now moves with the housing price. With that fixed, the professional who loses the job ends 2040 below where they started in every world but the explosive one, and the composite design and Altman's fund come out about level for this household in the very fast world. Where the composite design costs this household is the bad end of the fast world, because its taxes on capital and land fall on their savings and their house. The home page says so under why it is our choice.

> Withdrawn: in a run where new firms take over, today's owners lose most of what they earn from the first year.

That shift was applied in full from 2025, before anything in the economy had changed, which put the retiree and, in some runs, the adult in the middle below their own 2025 incomes in the first year and inflated the richest group's gains in the world where little happens. It now starts at nothing and grows with the share of work machines can do, reaching full strength once half of all tasks can be automated. It now falls only on what companies earn: new firms do not take today's owners' houses or land. Every household now starts at its own 2025 income in every run.

## Round ten: when jobs go and no boom comes

December 2026. A fault of ours, found by our own referee while testing a plan that an AI model drew up, now fixed and re-run.

> Withdrawn: where jobs go and no boom comes, the people still working are paid the wages of those who lost their jobs.

We never wrote that sentence, but the model did it. In that case it kept the wages of the world where little happens and shared them out among the people still working, so as [[40%||comparison/stress_world_check/displaced_share/2030||DERIVED]] and later [[80%||comparison/stress_world_check/displaced_share/2040||DERIVED]] of the workforce lost their jobs, the pay of each worker left rose to cover the lost wages, and the share of income paid as wages never fell. Now the people who lose their jobs take their wages with them, and those still working earn what they would if little happened. That fix assumed output stays the same, so what the lost jobs earned went to the companies that replaced the workers with machines, and through them to whoever owns shares in those companies. The share of income paid as wages falls from [[57%||comparison/stress_world_check/wage_share/2025||DERIVED]] today to [[11%||comparison/stress_world_check/wage_share/2040||DERIVED]] by 2040. That first version also treated the whole saving as profit, and it is not: running the machines costs money. Now [[35%||comparison/stress_world_check/running_cost/share_of_saved_wages||ASSUMED]] of what the lost jobs earned pays for computing, power and upkeep, and goes to the firms that sell them and to the owners of energy and land (we assume those firms hire no one new); only the rest is profit for the companies that automate. We tried a running cost as low as [[5.0%||comparison/stress_world_check/running_cost/range/low||ASSUMED]] and as high as [[70%||comparison/stress_world_check/running_cost/range/high||ASSUMED]]. Because output stays the same, owners as a group get the same; what changes is which owners. Plans that take a share of what AI companies earn, or tax what land and energy earn, collect more in this case, and a tax on all capital income collects the same. The leading plans keep their order, and the composite design stays ahead of Altman's fund for the adult in the middle, by a little less. If running the machines used up resources instead, so that national income fell by what they cost, every plan and no plan would be poorer still; the technical write-up has that run.

What moved, in this case only. The worst year of the 22-year-old who loses a first job and of the adult with no work or savings barely moves; plans that pay a check out of what capital earns now pay them more by 2040. The adult in the middle is worse off around 2035 under every plan, at least at the low end of the range: some are still working but no longer paid the lost wages, and the rest have already lost their jobs. By 2040 the adult in the middle is better off under every plan but the job guarantee, which is unchanged, because by then most adults have lost their jobs and what they own earns more; that rise comes from our assumption about where the lost wages go. The professional who loses the job gains from their savings, by about half with no plan in 2040, though from a low starting point; the retiree gains, most of all under plans that pay a check out of what capital earns; the richest gain a great deal. Public debt is higher under every plan, about a quarter higher with no plan, because wages are taxed more heavily than what capital earns. The composite design still leaves people who lose their jobs about twice as well off as Altman's fund in their worst year, and it is still ahead of his fund for the adult in the middle in every paired run, by less than before by 2040. No other world changed.

Who ends up with the saving matters. We split the profit between AI companies and other companies in the shares of income they already earn, which puts nearly all of the profit with ordinary firms; most of the running cost goes to AI companies. If instead it all went to AI companies, the plans that own stakes in them would pay more in this case, the fund in the Sanders bill and OpenAI's gift nearly three times as much and Altman's fund somewhat more, and by 2040 the composite design and Altman's fund would be mixed for the adult in the middle (we checked that last point before adding running costs, not since). A second assumption matters as much. As everywhere on this site, we assume half of what ordinary companies earn comes through company shares and half does not. Altman's fund holds shares, so it reaches only the first half of the saving, while the composite design's tax reaches all of it; that is a large part of why the composite design stays ahead in this case. With the same wage bridge added to Altman's fund, the composite design is now ahead for the adult in the middle through 2035 in this case, and the two are mixed by 2040, where before Altman's fund with the bridge was ahead by 2040. The technical write-up has the figures.

## Things said in public that are now wrong

An earlier film about this work quotes figures that these rounds overturned, including a check size and a line calling Plan A the best plan. It has not been corrected yet. If the film and this site disagree, the site is right.

## What has never been checked

Nobody outside this project has reviewed any of it. The referees were separate runs of the same kind of AI system that built the model, told to attack it. That is better than nothing and worse than a hostile economist. If you are one: %%FEEDBACK_CHANNEL%%.
