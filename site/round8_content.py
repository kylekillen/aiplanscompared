# Round eight (7 December 2026): the land figure corrected in the main runs, and a tax on land and resource
# rents added to the composite design.  exec'd by build_content.py right after round7_content.py.  Every figure is a marker
# pulled from results.json by key, like the rest of the site.
CLP = "site/composite_land_part"; LCR = "site/land_correction"; SP8 = "site/parameters"; LBN = "site/land_base_note"
_W4 = ("little_happens", "fast", "very_fast", "explosive")
def S8(name, f="pct", tag="ASSUMED"): return N(f"{SP8}/{name}", f, tag)
L.update(iaao="https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf", gao_take="https://www.gao.gov/assets/gao-07-676r.pdf",
         lincoln_lvt="https://lincolninst.edu/publications/policy-focus-reports/assessing-theory-practice-land-value-taxation")
LAND_LEAK_TXT = (f"between {S8('LAND_LEAK/low', 'pct', 'DERIVED')} and {S8('LAND_LEAK/high', 'pct', 'DERIVED')} of it goes uncollected, with a middle reading of {S8('LAND_LEAK/central', 'pct', 'DERIVED')}")
CAP_LEAK_TXT = f"{N('site/leakage_used/none/low/0.25','pct')} to {N('site/leakage_used/none/high/0.25','pct')}, with a middle reading of {N('site/leakage_used/none/central/0.25','pct')}"

_LPV8 = [("without_land_part", "Without the land part"), ("land_part_low_rate", "Land part at Altman's rate (the low alternative)"), (None, "Land part at half the rent (as we run it)"),
         ("land_part_high_rate", f"Land part at {S8('LAND_PART_RATE_HIGH')} of the rent (the high alternative)")]
def lp_table(cls="median_worker", m="in_2040"):
    """The composite without its land part and at three rates, one household, one year, five worlds."""
    rows = ["| Version of the design | Little happens | Fast | Very fast | Explosive | " + SLOW_NAME + " |", "|---|---|---|---|---|---|"]
    for k, lab in _LPV8:
        four = [kv(f"site/outcomes/pick/own_scale/{w}/classes/{cls}/{m}") if k is None else kv(f"{CLP}/outcomes/{k}/{w}/classes/{cls}/{m}") for w in _W4]
        slow = kv(f"{SLW}/outcomes/pick/own_scale/classes/{cls}/{m}") if k is None else kv(f"{SLW}/composite_land_part/outcomes/{k}/classes/{cls}/{m}")
        rows.append(f"| {lab} | " + " | ".join(four) + f" | {slow} |")
    return "\n".join(rows) + "\n"
def lp_paired_table(cls="median_worker", which="paired_with_over_without"):
    """Income with the land part divided by income without it, in paired runs."""
    rows = ["| Growth world | In 2030 | In 2035 | In 2040 |", "|---|---|---|---|"]
    for w in _W4 + ((FIZ,) if which == "paired_with_over_without" else ()):
        rows.append(f"| {'Jobs go, no boom' if w == FIZ else PACE_SHORT[w]} | " + " | ".join(kv(f"{CLP}/{which}/{w}/{cls}/{m}", "pct") for m in ("in_2030", "in_2035", "in_2040")) + " |")
    return "\n".join(rows) + "\n"
def corr_table(cls="median_worker", m="in_2040"):
    """Before and after the correction, with nothing else changed: the composite's tax and check without any land part, and Altman's fund."""
    rows = ["| Growth world | The tax on capital income and the check, before | After | Altman's fund, before | After |", "|---|---|---|---|---|"]
    for w in _W4:
        rows.append(f"| {PACE_SHORT[w]} | {kv(f'{LCR}/before/composite_without_land_part/{w}/classes/{cls}/{m}')} | {kv(f'{LCR}/after/composite_without_land_part/{w}/classes/{cls}/{m}')} | {kv(f'{LCR}/before/altman/{w}/classes/{cls}/{m}')} | {kv(f'{LCR}/after/altman/{w}/classes/{cls}/{m}')} |")
    b = f"{SLW}/land_correction_before"
    rows.append(f"| {SLOW_NAME} | {kv(f'{b}/composite_without_land_part/classes/{cls}/{m}')} | {kv(f'{SLW}/composite_land_part/outcomes/without_land_part/classes/{cls}/{m}')} | {kv(f'{b}/altman/classes/{cls}/{m}')} | {kv(f'{SLW}/outcomes/altman/own_scale/classes/{cls}/{m}')} |")
    return "\n".join(rows) + "\n"
# the land comparison table used on the home page and the Plan G page (replaces round seven's rows)
_LK[:] = [("composite", "%%Cd%%"), ("composite_without_land_part", "%%Cd%% without its land part"), ("altman_as_published", "Altman's fund"), ("altman_without_land_levy", "Altman's fund without its charge on land"),
          ("land_tax_alone", "A land and resource tax alone")]

_wo = f"{CLP}/paired_with_over_without"; _swo = f"{SLW}/composite_land_part/paired_with_over_without"
_nla = f"{PVL}/paired_composite_without_land_part_vs_altman/very_fast/median_worker"
_lca = f"{PVL}/paired_land_tax_alone_vs_composite/very_fast/median_worker"
_pvf = f"{PV}/own_scale/very_fast/median_worker"
_cs = f"{CLP}/central_case_shares"

LEGAL8 = f"""**The legal question, which is this design's main open risk.** We are not lawyers; this is our reading, and no lawyer has checked it. The Constitution says a federal "direct tax" must be shared out among the states in proportion to their populations, and a tax on the value of land is the oldest example of one. Shared out that way, the same tax would fall at a far higher rate in a state with many people and cheap land than in a state with few people and expensive land, which is why Congress has not used one since the Civil War. The Sixteenth Amendment lifted that rule for taxes on incomes, and only for those. We see three routes, and none is easy.

- **Through the income tax.** Congress could tax at a higher rate the rent and royalties that owners of land and resources actually receive. That reaches rented land and producing wells. It does not obviously reach what an owner-occupied home or an idle lot could earn and does not, because nobody received that money, and that is a large part of what land is worth.
- **Through the states.** Every state already taxes property and could move that tax onto land. Congress could reward the states that do. That takes many legislatures, and the money would arrive state by state, not as one national check, unless the states agreed to pool it.
- **By amending the Constitution.**

The resource half is easier. Royalties on federal land and waters are already federal, states already tax what is taken out of the ground, and a federal tax on extraction would, in our reading, be an excise, which only has to be the same across the country.

Altman's fund faces the same question on its charge on land, so this question gives no reason to prefer one design to the other. If the land part were struck down or never passed, what would be left is the design in the rows marked "without the land part" on this page."""

R8_PICK_LAND = f"""### The land and resource part

**What it is.** A yearly tax on what land and natural resources earn their owners. For land that means the rent of the bare site, leaving out whatever has been built on it. For oil, gas, minerals and timber it means what they sell for beyond the cost of getting them out. The money goes into the same equal check as the tax on capital income.

**Whose idea it is.** Not ours. Sam Altman's American Equity Fund charges landowners {R('altman_rate')} of the value of their land every year ([source]({L['altman']})). Jeremy L. Amadé Hill Edwards and Lars Doucet, in {PLANG_LINK}, argue that any dividend paid in an economy run by machines needs a tax on land and natural resources beside it, because that is where the gains end up; our test of their plan is on [the Plan G page](planG.md). Both belong to a tradition that goes back to the American economist Henry George. The rate, the start date and the way this tax fits with the tax on capital income are ours.

**Why it is here.** Run alone, a tax on land and resource rents keeps pace with the rest of this design for the adult in the middle ([the runs are on the Plan G page](planG.md#the-land-tax-without-plan-a)). Every tax on this site reaches only the published share of what land and resources earn; the sources are on [the methods page](../how-we-tested.md#what-land-and-natural-resources-earn).

**What it adds, and where.** It makes the check larger in every world: in the middle case for 2030, about {N(_cs + '/fast/2030/land_part_adds_to_check', 'pct')} larger. How much that matters to a household depends on the world. The table shows income with the land part as a percentage of income without it, for the adult in the middle, in paired runs (the same world, year and assumptions on both sides). Anything above a hundred percent means the land part helps.

{lp_paired_table('median_worker')}
Where little happens, in the fast world and in the {SLOW_LOWER} world (where the same figure is {kv(_swo + '/median_worker/in_2040', 'pct')} in 2040 and {kv(_swo + '/median_worker/in_2060', 'pct')} in 2060), the land part is worth a few percent to the adult in the middle by 2040. Where jobs go and no boom comes it is worth little to that adult: income with it is {kv(_wo + '/fizzle_jobs_go_no_boom/median_worker/in_2035', 'pct')} of income without it in 2035, and {kv(_wo + '/fizzle_jobs_go_no_boom/median_worker/in_2040', 'pct')} in 2040, a little below income without it in some runs and a little above in others. By then most adults have lost their jobs and live on the check, the bridge and what they own, and the tax on land reaches what they own. In the very fast world, where the owners of scarce things take most of the gains, it is worth far more: {kv(_wo + '/very_fast/median_worker/in_2035', 'pct')} in 2035. In the explosive world it is in between. So the land part earns its place mainly in the worlds where land and resources take the gains. Elsewhere it is a small addition that brings a hard legal question with it. It also has a cost for homeowners. We count the rent a home saves its owner as income, so a tax on land reaches it. The professional with typical savings, much of them a house and rental property, is worse off with the land part than without it in every paired run where little happens, in the fast world and where jobs go with no boom; in the two fastest worlds and in slow adoption the larger check makes it mixed for them: in the very fast world in 2040, income with it is {kv(_wo + '/very_fast/displaced_professional/in_2040', 'pct')} of income without it. For the retiree, whose savings are mostly a home, by 2040 it is mixed where little happens and in the fast world, and ahead in every paired run in the very fast and explosive worlds and where jobs go with no boom.

It does little in the first years for someone who has lost a job in the slower worlds. The wage bridge is reduced dollar for dollar by the check, so for that person a bigger check mostly means a smaller bridge: for the 22-year-old who loses a first job where little happens, the same figure in 2035 is {N(_wo + '/little_happens/entry_worker/in_2035/low', 'pct')} in the least favorable run and {N(_wo + '/little_happens/entry_worker/in_2035/high', 'pct')} in the most.

**With it, without it, and at other rates.** The adult in the middle in 2040, as a multiple of 2025 income:

{lp_table()}
**The rate, and why.** We take {S8('LAND_PART_RATE')} of the rent. Nobody knows the right rate, and the table above shows a lower and a higher one for that reason. Our reason for the middle one is this. The tax is charged on an assessor's estimate of what each piece of land would rent for, and estimates miss. The assessors' own professional standard accepts estimates for vacant land that are off, parcel by parcel, by an average of {R('iaao_cod_vacant_low', 'num')} to {R('iaao_cod_vacant_high', 'num')} percent ([source]({L['iaao']})). At half the rent, a parcel has to be valued at twice what it is worth before the tax takes more than the land earns. At the high rate, an estimate {N(CLP + '/rates/over_assessment_at_which_tax_exceeds_rent/high', 'pct')} too high does that, and an owner taxed above what the land earns has every reason to walk away from it. The low rate is Altman's: {R('altman_rate')} of the land's value a year, which comes to {N(CLP + '/rates/low_share_of_rent_at_4_percent_yield', 'pct')} of the rent when land yields four percent a year and less when returns are higher. We tax resource rents at the same rate as land.

**It will not all be collected.** Land cannot be moved abroad, which is its advantage over the tax on capital income. It can be valued too low, and legislatures write exemptions. So in our runs {LAND_LEAK_TXT}. For the tax on capital income the same figures are {CAP_LEAK_TXT}. The middle reading for land combines two things: assessments that miss {S8('LAND_ASSESS_SHORTFALL/central')} of the true rent, which is the bottom of the band the assessors' standard calls acceptable (a valuation level between {R('iaao_level_low', 'num')} and {R('iaao_level_high', 'num')}), and the same share lost to exemptions that we assume for every tax on this site. The low and high readings are our assumptions; the high one is a system whose valuations are left to go stale. A Lincoln Institute report describes that in Pittsburgh, where infrequent and inaccurate assessments came before the end of the city's higher tax on land ([source]({L['lincoln_lvt']})).

Resource rents are harder to pin down than land rents. The World Bank's estimate for the United States ran from {R('worldbank_us_resource_rents_2020')} of national income in 2020 to {R('worldbank_us_resource_rents_2021')} in 2021, and we start from the higher figure. Governments already collect a good part of these rents: one of the studies gathered by the Government Accountability Office put the government's share of the cash from oil and gas in the Gulf of Mexico at {R('gao_take_gulf_of_mexico', 'num')} percent, and Norway's at {R('gao_take_norway', 'num')} ([source]({L['gao_take']})). Local property taxes already take part of the rent of land, too. Our tax comes on top of both and we did not model the overlap, so what it adds is somewhat overstated.

**No rent is taxed twice at the full rate.** The land tax is paid first and comes off income before the tax on capital income is worked out, the way a landlord or a business deducts property tax today. On a dollar of land rent, the land tax takes half, and the tax on capital income takes {P('PICK_RATE')} of the half that is left.

{LEGAL8}"""

R8_EXTRA = {
 "pick": R8_PICK_LAND,
 "safety_pick": f"""**The land part.** This design carries the same tax on land and resource rents as %%CD%%, and with it the same open legal question. The rate, the reasons for it, and the runs without it are on [that design's page](composite.md#the-land-and-resource-part).""",
}

# ------------------------------------------------------------------ home page
R8_HOME_LAND = f"""### Land and natural resources

**What a tax can reach.** Our model treats land, energy and materials as one scarce thing, and to make growth behave it gives that thing a larger share of national income than published accounts measure: about {N(LBN + '/model_fixed_factor_share_of_income_2025', 'pct0')} in 2025, against a measured {N(LBN + '/measured_fixed_factor_share_percent', 'raw_pct', 'READ')}. A tax that collected from the larger figure would flatter Altman's fund, which charges land, and %%CD%%, whose tax falls on all capital income. So in every run on this site a tax reaches only the measured part. Within it, the rent of land starts at {N(LBN + '/sourced_land_rent_share', 'pct', 'READ')} of national income and the rent of natural resources at {R('worldbank_us_resource_rents_2021')}. The sources are on [the methods page](how-we-tested.md#what-land-and-natural-resources-earn).

**The land part.** %%Cd%% carries a tax on land and resource rents: {S8('LAND_PART_RATE')} of them, an idea it takes from Altman's fund and from the authors of Plan G. Run alone, such a tax keeps pace with Altman's fund and with the rest of this design. The adult in the middle in 2040, as a multiple of 2025 income, with the land part, without it, and at a lower and a higher rate:

{lp_table()}
**Whether the land part earns its place.** It raises the check in every world. For the adult in the middle it is worth a few percent where little happens, in the fast world and in the {SLOW_LOWER} world (income with it is {kv(_wo + '/fast/median_worker/in_2035', 'pct')} of income without it in the fast world in 2035). In the very fast world it is worth far more ({kv(_wo + '/very_fast/median_worker/in_2035', 'pct')} in 2035), and in the explosive world it is in between ({kv(_wo + '/explosive/median_worker/in_2035', 'pct')}). Where jobs go and no boom comes, it is worth little to the adult in the middle: in 2040, income with it is a little below income without it in some runs and a few percent above in others. It helps mainly where land and resources take the gains. It is not free for everyone: a tax on land falls on homeowners too, since we count the rent a home saves its owner as income. The professional with typical savings, much of them a house and rental property, is worse off with the land part than without it in every paired run where little happens, in the fast world and where jobs go with no boom; in the two fastest worlds and in slow adoption the larger check makes it mixed for them (in the very fast world in 2040, income with it is {kv(_wo + '/very_fast/displaced_professional/in_2040', 'pct')} of income without it). For the retiree, whose savings are mostly a home, by 2040 it is mixed where little happens and in the fast world, and ahead in every paired run in the very fast and explosive worlds and where jobs go with no boom. It also brings a constitutional question, which is this design's main open risk; both are set out on [the design's own page](plans/composite.md#the-land-and-resource-part).

**Where the two leading designs stand.** With its land part, %%CD%% is ahead of Altman's fund for the adult in the middle through 2035, in every paired run, in each of the four worlds that end in 2040. By 2040 the order is mixed in all four; in the very fast world the ratio is {kv(_pvf + '/in_2040')}. Without its land part, Altman's fund is ahead in the very fast world in every paired run in 2035 and in 2040: in 2040, income under the tax on capital income and the check is {kv(_nla + '/in_2040')} of income under his fund. So in that world Altman's fund leads unless %%CD%% taxes land as well. In that world, whichever design collects more of what land and resources earn comes out ahead. Resized to pay the same, Altman's fund is still ahead there, and in the {SLOW_LOWER} world it tends to pull ahead after 2040. Tax or shares is not settled.

**A tax on land and resources alone.** With no tax on other capital and no wage bridge, a tax taking {Q('LVT_RATE')} of land and resource rents is ahead of Altman's fund for the adult in the middle in every paired run in 2030 in those four worlds and in 2035 in the three faster ones. By 2040 it is still ahead in every paired run in the very fast world and mixed in the others. Against %%CD%% it is behind in the early years (by a few percent where little happens and in the fast world, by more in the explosive world), about level by 2040 in those three worlds, and ahead in the very fast world in 2035 ({kv(_lca + '/in_2035', 'pct')} of the figure under %%CD%%), and still ahead there by 2040 ({kv(_lca + '/in_2040', 'pct')}). In the {SLOW_LOWER} world it is behind both by 2060. It has no wage bridge, so the 22-year-old who loses a job does worse under it than under %%CD%% in every world but the very fast one, and there too in the first years. The professional, who owns a house and rental property, does worse under it in the very fast world too in the early years and the worst year, and about the same by 2035, mixed by 2040.

Three cautions about everything on this site that touches land. The rates are ours. Part of any such tax will go uncollected, and we have only a rough range for how much. And a federal tax on land value faces a constitutional question that no lawyer has looked at for us.

The adult in the middle in 2040, as a multiple of 2025 income, under each design. The first four columns are ranges over the runs of this comparison, which hold some settings fixed, so they can be narrower than the full ranges on each plan's page. The last two are narrower: the middle path of the {SLOW_LOWER} world, with a middling share of each tax escaping.

{land_table()}
"""

# ------------------------------------------------------------------ how we tested
R8_HOW_LAND = f"""## What land and natural resources earn

Several plans here tax land or natural resources, so the model needs a figure for what they earn today and a rule for how that grows.

- **The rent of land today: {N(LBN + '/sourced_land_rent_share', 'pct', 'READ')} of national income.** Read from the Plan A authors' own growth explorer, which gives that share for 2025. We checked it against a second source: an estimate by William Larson for the Bureau of Economic Analysis that the land of the contiguous United States was worth about {R('larson_land_value_2009_trillion', 'num')} trillion dollars in 2009 ([source]({L['larson']})). At the explorer's yield of {N('site/planG_claim_check/authors_land_cap_rate_input', 'raw_pct', 'READ')} a year that is about {N('site/planG_claim_check/land_rent_check/rent_at_authors_cap_rate_T', 'x')} trillion dollars of rent a year, close to the same share of that year's economy.
- **The rent of natural resources today: {R('worldbank_us_resource_rents_2021')} of national income.** The World Bank's estimate for the United States in 2021 ([source]({L['worldbank_rents']})). It is the top of the recent range: the same series gives {R('worldbank_us_resource_rents_2020')} for 2020.
- **How they grow. Assumed.** Both grow in step with what the model says land, energy and materials earn together. In the very fast world that becomes most of national income: in the middle case land and resource rents are {N(_cs + '/very_fast/2040/land_and_resource_rent_share_of_income', 'pct')} of it in 2040, against {N(_cs + '/little_happens/2040/land_and_resource_rent_share_of_income', 'pct')} where little happens. If machines turn out to need little land, those figures are too high, and so is everything a land tax pays in the faster worlds.
- **What a tax can reach.** The model gives land, energy and materials together about {N(LBN + '/model_fixed_factor_share_of_income_2025', 'pct0')} of national income in 2025. Published accounts measure {N(LBN + '/measured_fixed_factor_share_percent', 'raw_pct', 'READ')}: the rent of land, plus what the country spends on energy. The model's figure is higher because that setting is what makes its growth match the worlds above. Every tax on this site reaches only the measured part, in every world. The rest stays with its owners, untaxed, in our runs. That is an assumption, and a cautious one for every plan that taxes capital. If the taxes reached all of it, the figures would be higher; [the changelog](changelog.md) links to both sets.
- **What escapes.** For every tax on land and resource rents on this site, {LAND_LEAK_TXT}. The reasoning is on [the page for %%CD%%](plans/composite.md#the-land-and-resource-part).

One input does not use the measured figure. The estimates of how much of a tax on capital income escapes come from a separate study in this project, which weighted land, machines and other capital by the model's larger figure for land.

"""

# ------------------------------------------------------------------ corrections page
R8_CORRECTIONS = f"""## Round eight: the land figure

December 2026. This round corrects a fault of ours and changes the design we would choose.

**What was wrong.** Our model treats land, energy and materials as one scarce thing. To make growth behave, it gives that thing about {N(LBN + '/model_fixed_factor_share_of_income_2025', 'pct0')} of national income in 2025, where published accounts measure {N(LBN + '/measured_fixed_factor_share_percent', 'raw_pct', 'READ')}. Every tax in the model that fell on that income collected from the larger figure. The charge on land in Altman's fund started from land rent of about {N(LBN + '/altman_land_levy_base_share_of_income_2025_as_run_before_round_8', 'pct')} of national income, against a published {N(LBN + '/sourced_land_rent_share', 'pct', 'READ')}. The tax in %%CD%% fell on the same enlarged income.

**Since when.** Since the first comparison of plans, round two on this page, and so in every version of this site. We found it in round seven and changed nothing then, because correcting one design and not the other would have been unfair, and correcting both moved most of the numbers on the site. The owner of the site has since ruled that both be corrected.

**What we changed.** In every world, a tax now reaches only the measured part of that income. Land rent starts at the published share and natural-resource rent at {R('worldbank_us_resource_rents_2021')}, and both grow in step with what the model says scarce things earn. This applies to every plan that touches that income: Altman's fund, %%CD%% and %%CC%%, Citizens' Equity, the Public Wealth Fund, Plan G and the land tax tested with it. We also stopped assuming that a tax on land collects everything it is owed.

**What moved.** The adult in the middle in 2040, as a multiple of 2025 income, before and after, with nothing else changed. The first pair of columns is the tax on capital income and the check from %%CD%%, before any land part was added:

{corr_table()}
The very fast world moved most, because there the owners of scarce things take most of the gains. In the other worlds the change is a few percent, more at the top of the explosive world's range. The order of the two designs did not change: with only the correction made, Altman's fund is ahead in the very fast world in every paired run by 2040, as before (the ratio of the two incomes is {kv(_nla + '/in_2040')}, against {kv(LCR + '/before/paired_composite_without_land_part_vs_altman/very_fast/median_worker/in_2040')} before). In round seven we wrote that this lead might not survive the correction. That was from correcting his charge on land alone; with both designs corrected, it survives.

**What we added in the same round.** %%Cd%% now carries a tax on land and resource rents, credited to Altman's fund and to Plan G. With that part, the two designs are mixed in the very fast world by 2040 ({kv(_pvf + '/in_2040')}), and %%CD%% is ahead through 2035. The runs with and without the land part are on [the design's page](plans/composite.md#the-land-and-resource-part).

> Withdrawn: no shares are taken and no land is taxed directly, so the two legal questions do not arise.

We gave that as the reason to prefer %%CD%% to Altman's fund. With its land part, %%CD%% taxes land, and a federal tax on land value runs into the Constitution's rule on direct taxes. It now shares one of the two questions.

**What was not re-run.** The first comparison of plans and the study of how much tax escapes, rounds two and three on this page, are a record of what we found then and still use the old figure. Nothing in the tables on this site comes from them except the estimates of how much of a tax on capital income escapes.

"""

R8_EXPERTS = (f"- **The land figure, and what a tax can reach.** A tax reaches only the measured part of what the model's scarce factor earns ({N(LBN + '/measured_fixed_factor_share_percent', 'raw_pct', 'READ')} of national income in 2025, not the model's {N(LBN + '/model_fixed_factor_share_of_income_2025', 'pct0')}). Whether the rest should be taxable as ordinary capital income is a judgment; runs in which a tax reaches all of it are under `site/land_correction/before`.\n"
    f"- **The land part.** The rate, the range for what escapes ({S8('LAND_LEAK/low', 'pct', 'DERIVED')} to {S8('LAND_LEAK/high', 'pct', 'DERIVED')}), the overlap with property taxes and royalties that already exist, and above all the constitutional question. The runs with and without it are under `site/composite_land_part`.\n")
