# 8 December 2026: are you better off and by how much ("feels like $X a year"), why the composite is our choice,
# where people stand and why no plan moves them, how unequal the country ends up, and what the money buys.  exec'd by
# build_content.py after the naming table; every figure is a marker on a key in paper/results.json (rank_arm.py makes the new ones).
FLK = "site/feels_like_2026"
W4 = ["little_happens", "fast", "very_fast", "explosive"]
def _pair(klo, khi, f):
    if get(klo) > get(khi): klo, khi = khi, klo     # what an end buys can run opposite to its income: print smaller first
    a, b = fmt(get(klo), f), fmt(get(khi), f)
    return N(klo, f) if a == b else f"{N(klo, f)} to {N(khi, f)}"
def FL(pk, w, c, m="in_2040", sc="own_scale"):
    k = f"{FLK}/outcomes/{pk}/{sc}/{w}/{c}/{m}"; return _pair(k + "/low", k + "/high", "usd")
def TODAY(c): return N(f"{FLK}/base_2025_income_in_2026_dollars/{c}", "usd")
def BUY(pk, w, c, shelf):
    k = f"site/outcomes/{pk}/own_scale/{w}/classes/{c}/in_2040"; return _pair(f"{k}/buys_at_low/{shelf}", f"{k}/buys_at_high/{shelf}", "x")
def SPREAD(pk, w, field, f="pct"):
    k = f"site/outcomes/{pk}/own_scale/{w}/plan/{field}"; return _pair(k + "/low", k + "/high", f)
def RN(sid): return N(f"site/sources_read/{sid}/value", "num", "READ")
def RD(sid): k = f"site/sources_read/{sid}/value"; return f"[[${fmt(get(k), 'num')}||{k}||READ]]"
def M25(field, f="pct"): return N(f"site/rank/model_2025/{field}", f)
def PROFV(pk, w, v, m="in_2040"):
    k = f"site/asset_mix/professional_variants/{pk}/{w}/{v}/{m}"; return _pair(k + "/low", k + "/high", "x")
def FLW(pk, w, c): return FL(pk, w, c, "worst_year_2028_40")
HH = [("median_worker", "The middle adult"), ("entry_worker", "A 22-year-old who loses a first job"), ("displaced_professional", "A professional who loses the job"), ("retiree", "A retiree")]
HH8 = [(c, lab) for c, lab in CLASSES] + ([] if any(c == "never_hired" for c, _ in CLASSES) else [("never_hired", "A 22-year-old who never gets a first job")])
WNAME = {"little_happens": "Little happens", "fast": "Fast", "very_fast": "Very fast", "explosive": "Explosive"}
SH = lambda pk: NAMES[pk]["short"]
LADDER = dict(cnbc_tender="https://www.cnbc.com/2025/10/02/openai-share-sale-500-billion-valuation.html",
              wsj_600="https://finance.yahoo.com/markets/stocks/articles/600-openai-employees-scored-6-162500548.html",
              wsj_pay="https://livemint.com/global/openai-is-paying-employees-more-than-any-major-tech-startup-in-history/amp-11767145904800.html",
              cnbc_anthropic="https://www.cnbc.com/2026/11/19/anthropic-ipo-could-create-thousands-of-multimillionaire-employees.html",
              wid="https://wid.world/country/usa/", dfa="https://www.federalreserve.gov/releases/z1/dataviz/dfa/", bls="https://www.bls.gov/cpi/",
              curse="https://intelligence-curse.ai/capital/", curse_def="https://intelligence-curse.ai/defining/")

# ---------------------------------------------------------------- home: are you better off, and by how much
def better_table():
    rows = ["| Household | Today | " + " | ".join(WNAME[w] for w in W4) + " |", "|---|---|" + "---|" * len(W4)]
    for c, lab in HH:
        for pk in ("none", "pick"):
            rows.append(f"| {lab}, {'no plan' if pk == 'none' else '%%CD%%'} | {TODAY(c)} | " + " | ".join(FL(pk, w, c) for w in W4) + " |")
    return "\n".join(rows) + "\n"
BETTER = f"""## Are you better off? By how much?

The short answer: with no plan, by 2040 the typical adult is better off in three of the five futures we tested: about a third better off if little happens, about twice as well off in the fast world, and many times over in the explosive one. It is about level in the fourth, slow adoption, and worse off in the fifth, the very fast world, at about a fifth to just over half of today's income. Under the design we would choose, the very fast world runs from worse off to better off, depending on the run. Not every household does as well as the typical adult. The people a plan decides things for are the ones who lose their jobs.

Each figure below is what a year's income in 2040 would feel like in today's dollars, at late-2026 prices: the income that would give the household the same standard of living today. That standard of living includes things that go to whoever outbids everyone else, like the house in the good school district, whose price rises with everyone's income. Each is a range, from the worst to the best version of the test, because nobody knows which assumptions will hold. Slow adoption is left out of the table because its story runs to 2060; it is on [how we tested](how-we-tested.md).

**The adult in the middle**, with about {TODAY('median_worker')} a year today. With no plan, by 2040 it would feel like {FL('none','little_happens','median_worker')} a year if little happens and {FL('none','fast','median_worker')} in the fast world. In the very fast world, where machines take the jobs and the owners of land and materials take the gains, it falls to {FL('none','very_fast','median_worker')}, less than today. Under %%CD%%, the design we would choose, it is {FL('pick','very_fast','median_worker')} there. In the explosive world the middle adult's income multiplies, to {FL('none','explosive','median_worker')} a year with no plan. That figure leans hardest on our least certain assumption, that goods and services keep today's prices however fast incomes grow. It buys {BUY('none','explosive','median_worker','goods_and_services')} times today's goods and services and {BUY('none','explosive','median_worker','housing')} times today's housing, which gets dearer. As a standard of living it is {N('site/outcomes/none/own_scale/explosive/classes/median_worker/in_2040/low')} to {N('site/outcomes/none/own_scale/explosive/classes/median_worker/in_2040/high')} times today's, lower than both, because it also counts the things everyone competes for, and there the household falls back in line.

**A 22-year-old who loses a first job**, who earned about {TODAY('entry_worker')} in today's prices. After two years between jobs, they move into the work that remains, at a quarter less than their old job would now pay. With no plan, {FL('none','fast','entry_worker')} a year in the fast world, where that work still pays well, and {FL('none','very_fast','entry_worker')} in the very fast one, where it pays almost nothing and they live on today's safety net, which keeps up with the prices of goods, services and housing but replaces less than a quarter of the lost pay. Under %%CD%%, {FL('pick','fast','entry_worker')} and {FL('pick','very_fast','entry_worker')}.

**A professional who loses a well-paid job**, with about {TODAY('displaced_professional')} a year in today's prices: in 2025 their salary of {N('site/baseline_2025/professional_wage','usd','ASSUMED')}, plus what their savings earn and the rent their own house saves them, came to {N('site/feels_like_2026/base_2025_income/displaced_professional','usd')}. That rent is not cash; it is the housing they would otherwise pay for, and it rises with the price of housing, no faster. With no plan, {FL('none','fast','displaced_professional')} in the fast world, back at work, for a quarter less than their old job would now pay, in a richer economy, and {FL('none','very_fast','displaced_professional')} in the very fast one, well below today, from what their savings earn, with almost nothing from work. Leaving the house out lowers the very fast figure by about a twelfth to nearly a third. Under %%CD%%, {FL('pick','fast','displaced_professional')} and {FL('pick','very_fast','displaced_professional')}: lower in the fast world, because its taxes fall on what they own, and higher in the very fast world, where its payments outweigh its taxes.

**A retiree**, with about {TODAY('retiree')}, mostly Social Security, plus a house and a little savings. With no plan, about level with today if little happens and better off in the faster worlds: Social Security keeps up with prices, and the rent their own house saves them rises with the price of housing: {FL('none','fast','retiree')} in the fast world and {FL('none','very_fast','retiree')} in the very fast one. Under %%CD%%, {FL('pick','fast','retiree')} and {FL('pick','very_fast','retiree')}, because an equal check is large next to a small income.

{better_table()}
Every household, every plan and every world is in [someone like you](#you), and on each plan's page. How we turn income into these figures is on the page [how we tested](how-we-tested.md#where-people-stand-and-what-the-money-buys).

## Why %%CD%% is our choice

Because it does the most for people who lose their jobs with little saved, and it starts paying before they lose them. In the worst year of the very fast world, a 22-year-old who loses a first job lives on what would feel like {FLW('pick','very_fast','entry_worker')} a year under %%CD%%, against {FLW('none','very_fast','entry_worker')} with no plan and {FLW('altman','very_fast','entry_worker')} under Altman's American Equity Fund, the closest published plan. That edge in the worst years is the wage bridge, which any plan could add. By 2040 the two pay through their checks alone, and %%CD%% is still ahead in every paired run, because it taxes land more heavily: {FL('pick','very_fast','entry_worker')} under %%CD%% against {FL('altman','very_fast','entry_worker')} under Altman's fund, and nearly the same for an adult who never had a job or savings. For the adult in the middle it is about level with Altman's fund ({FL('pick','fast','median_worker')} against {FL('altman','fast','median_worker')} in the fast world). For a professional with savings and a house it costs something in the fast world ({FL('pick','fast','displaced_professional')} against {FL('none','fast','displaced_professional')} with no plan), because its taxes fall on what they own; in the very fast world it is about level with Altman's fund for them ({FL('pick','very_fast','displaced_professional')} against {FL('altman','very_fast','displaced_professional')}). That is the honest case, and it is a narrow one. We set it out in full [further down](#pick).
"""
_WHY = BETTER[BETTER.index("## Why %%CD%% is our choice"):].split("\n\n", 1)[1].strip()
WHY_PICK_PARA = "\n**Why this is our choice.** " + _WHY.replace("We set it out in full [further down](#pick).", "The full case is below and [on the home page](../home.md#pick).") + "\n"

# ---------------------------------------------------------------- home: where you stand, and why no plan moves you
MOBILITY = [
 ("pick", "No way up. Equal checks narrow the gaps, and the wage bridge keeps part of a lost wage, so it holds part of a person's old place; nothing in it lets anyone climb."),
 ("safety_pick", "The same as %%CD%%, with a cap on new machines. No way up."),
 ("planA", "No way up. Its dividend is the same for everyone, and its authors say wages and stock income would still be unequal."),
 ("altman", "No way up. Every adult gets the same distribution; the essay suggests people might spend it on schooling or starting a company, and that is all."),
 ("citizens_equity", "No way up. Everyone gets an equal stake that cannot be sold."),
 ("planG", "No way up. The land and resource dividend is the same for everyone and cannot be sold. One of its authors argues that in the long run it shrinks the gaps; in our runs, with the dividend paid to Americans, it does, at the rate we assumed for it and more at the full rate he describes, if what capital earns is competed away as he expects ([the test](plans/planG.md#the-long-run-as-one-of-its-authors-sees-it))."),
 ("sanders", "No way up of its own. His announcement says that eventually, if the AI companies keep growing fast, the fund could be used to ensure a decent standard of living for everyone, education included; it sets no route upward."),
 ("wealth_fund", "Partly. The fund pays everyone alike, but the same paper proposes help for workers to start companies, broad access to AI, and retraining."),
 ("openai_gift", "No way up. A stake for the public, paid out to everyone alike."),
 ("tiers", "Partly. Wage insurance tops up part of a lost wage, and both papers fund retraining for jobs in demand; the last stage is one floor for everyone."),
 ("ubs", "Partly. Free services are the same for everyone; its authors expect free education and transport to widen opportunity."),
 ("falc", "No way up, by design: its goal is to end class differences, not to let anyone climb them."),
 ("nit", "No way up of its own. Its payment shrinks as earnings rise, so work still pays, as long as there is work."),
 ("job_guarantee", "Partly. A guaranteed job at one flat wage, with training and apprenticeships meant as a stepping stone to better jobs."),
 ("none", "Today's ladders, work and owning things, and in a world where the jobs go, only the second is left."),
]
def mobility_list(): return "\n".join(f"- **{NAMES[pk]['title']}.** {t}" for pk, t in MOBILITY)
def spread_table(field):
    rows = ["| Plan | " + " | ".join(WNAME[w] for w in W4) + " |", "|---|" + "---|" * len(W4)]
    for p in PLANS: rows.append(f"| {NAMES[p['id']]['title']} | " + " | ".join(SPREAD(p["id"], w, field) for w in W4) + " |")
    return "\n".join(rows) + "\n"
RANK = f"""## Better off, but no higher: why no plan moves anyone up

There has always been inequality. There has also always been a way to move: work harder or better than the next person, go to school, start something, move to where the jobs are. Every plan on this site is written for a world in which paid work fades, and in that world those ways up become rare. A few remain wherever people still want a human and will pay for one, the way they pay to watch a ballplayer or hear a singer. They are narrow.

Every plan we found either takes that frozen order as given or creates it. People have a name for the fear: a permanent underclass. It does not mean being poor. It means being stuck. Luke Drago and Rudolf Laine, who call the larger danger [the intelligence curse]({LADDER['curse_def']}), warn that once machines can do the work, \"powerful actors will lose their incentive to invest in regular people,\" and that in a worse case there is \"a permanent aristocracy that was locked in based on how much capital they had at the time of labor-replacing AI\" ([source]({LADDER['curse']})). A household could have more to spend than it has ever had and still be stuck, because what matters most for standing is where you are relative to everyone else, and nobody moves.

Here is what each plan's own text offers anyone who wants to climb:

{mobility_list()}

By \"moving up\" we mean passing people who were ahead of you. A plan can shrink the gaps without changing the order, and some do: equal checks raise the bottom half's share of income. None of these plans lets anyone pass the people ahead through its payments. The few that keep an old ladder, training, help starting a company, a guaranteed job, keep a ladder into paid work, which is the thing every one of these plans expects to fade. Sam Altman has floated a "universal basic compute," a slice of AI capacity for everyone to use or sell ([source]({L['compute']})). No plan here provides one, and we have not tested it.

One of Plan G's authors claims more. Jeremy L. Amadé Hill Edwards argues that in an aligned future where competition persists once machines can do the work, what capital earns will eventually fall to the cost of replacing it, so that what is left is the rent of land and resources, which Plan G taxes and pays out equally; over time, he argues, the head start of the rich is competed away. We tested what follows if he is right. If his premise holds, the gaps between rich and poor do shrink over the long run under Plan G with the dividend paid to Americans, most of all at the full land tax he describes, and the same tax without Plan G's cap does as well; neither %%CD%% nor Altman's fund, the other designs we ran this way, shrinks them as much. Over that longer run, if today's owners keep their share of what capital earns, it also cuts the top's share, which in the tables below, to 2040, depends mostly on whether new fortunes are made. Paid to every adult in the world, as the authors propose, the gaps among Americans widen even then. Our model cannot produce his premise by itself, and with its own figures the gaps under Plan G still widen over the long run, only less than with no plan. Either way, in our model, an equal payment does not move anyone past the people ahead, and our model cannot test the way up he describes. The test, run in the one world we take to 2060, is on [the Plan G page](plans/planG.md#the-long-run-as-one-of-its-authors-sees-it).

**What our model can and cannot show.** It follows fixed examples and fixed positions (the middle adult, the top 1 percent) forward. It can show the bands squeezing together or pulling apart. It cannot show a person moving from one band to another, because nobody in it does. One figure comes close. Some things go to whoever outbids everyone else: the house in the good school district, the address everyone wants. Their price rises with everyone's income, so how much of them a household can buy is its income against the average. With no plan in the fast world, the adult in the middle ends 2040 at {BUY('none','fast','median_worker','ranked')} of its 2025 standing on that measure; under %%CD%%, {BUY('pick','fast','median_worker','ranked')}. In the explosive world it buys hundreds of times today's goods and services and with no plan it ends at {BUY('none','explosive','median_worker','ranked')} of its 2025 standing. Richer in things, no higher in line.

**How unequal the country becomes.** In our model's 2025 the top 1 percent of adults take {M25('top_1_percent_income_share')} of all income and the bottom half take {M25('bottom_half_income_share')}. We set the model up to match one published series, pre-tax national income from the World Inequality Database ({R('wid_top1_income_share_2025')} and {R('wid_bottom_half_income_share_2025')} for 2025 ([source]({LADDER['wid']}))). Series built from other methods put today's top share lower, so the comparison with the past below holds in this series, not in every one. In it, the top 1 percent's share peaked at {R('wid_top1_income_share_1928')} in 1928, the highest anywhere in the series. By income, then, the country is already about as unequal as at that 1928 peak. By wealth it is less so: in the same database the top 1 percent of adults own {R('wid_top1_wealth_share_2024')} of all wealth in its latest figure, for 2024, against {R('wid_top1_wealth_share_1929')} in 1929. Our model projects income, not wealth.

Our model's 2040 shares count wages, what savings earn, the plan's payments and today's safety net, so they are not the same measure as the published pre-tax series; read them against the model's own 2025 figures above. With no plan, if little happens, the country stays about as unequal as it is: the top 1 percent take {SPREAD('none','little_happens','top_1_percent_income_share_2040')} of income in 2040. In the faster worlds it becomes far more unequal than today: in the very fast world the top 1 percent take {SPREAD('none','very_fast','top_1_percent_income_share_2040')}, and the bottom half {SPREAD('none','very_fast','bottom_half_income_share_2040')}. The top 1 percent's average income goes from about {M25('top_1_percent_average_over_bottom_half_average','x')} times the bottom half's average today to {SPREAD('none','very_fast','top_1_percent_average_over_bottom_half_average_2040','x')} times. Under %%CD%%, the bottom half keep {SPREAD('pick','very_fast','bottom_half_income_share_2040')} there, more than today's share at the good end; at the bad end, when a later Congress cuts the check and new companies create new fortunes, the top pulls away as far as it does with no plan ({SPREAD('pick','very_fast','top_1_percent_income_share_2040')} for the top 1 percent). The top's share depends mostly on whether new fortunes are made, which no plan here changes. What a plan sets is the bottom half's share. Every plan and world is in the two tables below.

Share of all income going to the top 1 percent in 2040:

{spread_table('top_1_percent_income_share_2040')}
Share of all income going to the bottom half in 2040:

{spread_table('bottom_half_income_share_2040')}
**The last ones up.** Among the last people to make a large jump in where they stand may be the people building the systems that could take the ladder away. In October 2025 OpenAI let more than {RN('ladder_openai_tender_people')} current and former employees sell about {RD('ladder_openai_tender_bn')} billion of its shares, at a value of {RD('ladder_openai_tender_valuation_bn')} billion for the company ([source]({LADDER['cnbc_tender']}), [source]({LADDER['wsj_600']})). The Wall Street Journal found that OpenAI's stock pay averaged about {RD('ladder_openai_stock_pay_musd')} million per employee, across a staff of roughly {RN('ladder_openai_staff')}, about {RN('ladder_openai_vs_tech_times')} times the average pay per employee at a group of other large tech companies in the year before they went public ([source]({LADDER['wsj_pay']})). When Anthropic, the company whose model wrote this site, went public in November 2026, CNBC reported that, if the stock traded at {RD('ladder_anthropic_share_price_usd')} a share, its average employee "could be worth over {RD('ladder_anthropic_avg_musd')} million," with over {RN('ladder_anthropic_over_100m_people')} employees likely worth more than a hundred million dollars each ([source]({LADDER['cnbc_anthropic']})). This is no charge against anyone. It is the old ladder working one more time, for skill, timing and a stake in a company that grew fast. In the world these plans picture, it may be the last time it works.
"""

# ---------------------------------------------------------------- plan pages: what it would feel like, and what it buys
def feel_table(pk):
    rows = ["| Household | Today | " + " | ".join(WNAME[w] for w in W4) + " |", "|---|---|" + "---|" * len(W4)]
    for c, lab in HH8: rows.append(f"| {lab} | {('none; the first job would have paid ' + TODAY(c)) if c == 'never_hired' else TODAY(c)} | " + " | ".join(FL(pk, w, c) for w in W4) + " |")
    return "\n".join(rows) + "\n"
def buy_table(pk):
    rows = ["| Household | " + " | ".join(WNAME[w] for w in W4) + " |", "|---|" + "---|" * len(W4)]
    for c, lab in HH8:
        rows.append(f"| {lab} | " + " | ".join(f"Goods and services {BUY(pk,w,c,'goods_and_services')}; housing {BUY(pk,w,c,'housing')}; ranked things {BUY(pk,w,c,'ranked')}" for w in W4) + " |")
    return "\n".join(rows) + "\n"
def _where(pk, c):
    k = f"site/outcomes/{pk}/own_scale/fast/classes/{c}/in_2040"; lo, hi = get(k + "/buys_at_low/ranked"), get(k + "/buys_at_high/ranked")
    if hi < 0.95: return "it has slipped back"
    if lo > 1.05: return "it has moved up"
    if lo >= 0.95 and hi <= 1.05: return "about where it was"
    if lo >= 0.95: return "holding its place or moving up, depending on the run"
    if hi <= 1.05: return "slipping back or holding its place, depending on the run"
    return "anywhere from slipping back to moving up, depending on the run"
def picture(pk):
    return "\n".join(f"- **{lab}.** It would feel like {FL(pk,'fast',c)} a year. That buys {BUY(pk,'fast',c,'goods_and_services')} times the goods and services it bought in 2025 and {BUY(pk,'fast',c,'housing')} times the housing. For the ranked things it stands at {BUY(pk,'fast',c,'ranked')} of its 2025 place: {_where(pk, c)}." for c, lab in HH8)
def buys_section(pk):
    return f"""## What it would feel like, and what it buys

Each figure here is what a year's income in 2040 would feel like in today's dollars: the household's income multiple from the tables above, times its income in 2025, at late-2026 prices. It is what that income would buy, at today's prices, of the mix of things the household buys now. The range runs from the worst to the best version of the test.

{feel_table(pk)}
The same dollars do not stretch equally. In our model, goods and services keep their price while incomes grow, ordinary housing gets dearer as incomes rise, and ranked things (the house in the good school district, the address everyone wants) go to whoever outbids the rest, so their price rises with average income. Below, for each household, how much of each its 2040 income buys, as a multiple of what its 2025 income bought, at the low and the high end of its range. On ranked things, one means the same place in line as in 2025; above one, it has moved up on the average household; below one, it has slipped back.

{buy_table(pk)}
What that looks like in the fast world, household by household:

{picture(pk)}

How unequal the country is in 2040 under this plan: the top 1 percent take {SPREAD(pk,'fast','top_1_percent_income_share_2040')} of all income in the fast world and {SPREAD(pk,'very_fast','top_1_percent_income_share_2040')} in the very fast world, and the bottom half {SPREAD(pk,'fast','bottom_half_income_share_2040')} and {SPREAD(pk,'very_fast','bottom_half_income_share_2040')}. Today, in our model, the figures are {M25('top_1_percent_income_share')} and {M25('bottom_half_income_share')}. Every plan side by side is on [the home page](../home.md#better-off-but-no-higher-why-no-plan-moves-anyone-up).
"""

# ---------------------------------------------------------------- how we tested: the short version
HOW_RANK = f"""## Where people stand, and what the money buys

**No plan moves anyone up.** By moving up we mean passing the people ahead; a plan can shrink the gaps without changing the order. None of the plans we tested lets a person pass the people ahead through its payments, and every one of them either takes today's order as given or creates a new frozen one; the few that keep an old ladder keep a ladder into paid work. Our model cannot test mobility in any case: it follows fixed examples and fixed positions forward, so it shows the bands squeezing together or pulling apart, never a person moving between them. If we assume, as one of the authors of Plan G expects, that what capital earns is competed away, a few plans squeeze the bands together by the end of the slow-adoption world, the one world we run that far: the full land and resource tax he describes most of all, with or without Plan G's cap, paid to Americans ([the test](plans/planG.md#the-long-run-as-one-of-its-authors-sees-it)). The plan-by-plan reading is on [the home page](home.md#better-off-but-no-higher-why-no-plan-moves-anyone-up).

**Feels like.** Every household figure on this site is income in a later year divided by the same household's income in 2025, with prices adjusted for what that household buys. Multiplying it by the 2025 income gives what the later income would buy at 2025 prices; we then raise it by the change in consumer prices from the 2025 average to October 2026 (the Bureau of Labor Statistics' index for urban consumers, from {R('cpi_u_2025_annual_average','num')} to {R('cpi_u_2026_october','num')} ([source]({LADDER['bls']}))) and round to two significant figures. The ends of each dollar range are the same runs as the ends of the published range.

**What the money buys.** Our price index has three shelves that matter here, and how they move is our assumption, not a forecast. Goods and services keep their 2025 price, as the Plan A authors expect when machines make them. Ordinary housing gets dearer as average income rises, up to about seven times its 2025 price. Ranked things, which go to whoever outbids the rest, cost what average income is. For each household and each end of its range we report how much of each shelf its income buys, against 2025.

**How unequal.** The top 1 percent's share and the bottom half's share are shares of all adults' income in the model's population in 2040: wages, what savings earn, the plan's payments and today's safety net. In the model's 2025 they are {M25('top_1_percent_income_share')} and {M25('bottom_half_income_share')}, set to match published figures for 2025 of {R('wid_top1_income_share_2025')} and {R('wid_bottom_half_income_share_2025')} (pre-tax national income, World Inequality Database). Because the model's later shares include the plan's payments and the safety net, they are not the same measure as that pre-tax series, and we compare them only with the model's own 2025.
"""
