"""Builds the site dossier (content only) from paper/results.json.  No number is typed by hand: every figure in
site-data.json and in the markdown is pulled from results.json by key and written as a marker
    [[displayed value||key in results.json||TAG]]        TAG = READ / DERIVED / ASSUMED
so the site build can render the value and keep the pointer (tooltip, footnote, link to the code).
Usage: paper/.venv-paper/bin/python site/build_content.py     (then site/verify_site_data.py)"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); OUT = os.path.join(HERE, "content")
os.makedirs(os.path.join(OUT, "plans"), exist_ok=True)
RES = json.load(open(os.path.join(ROOT, "paper", "results.json"))); S = RES["site"]

def get(key):
    x = RES
    for p in key.split("/"):
        x = x[int(p)] if isinstance(x, list) else x[p]
    return x
def _mult(v):
    v = float(f"{v:.2g}")
    if v >= 10: return f"{int(round(v)):,}"
    if v >= 1: return f"{v:.1f}"
    if v >= 0.1: return f"{v:.2f}"
    if v >= 0.01: return f"{v:.3f}"
    if v >= 0.001: return f"{v:.4f}"
    if v <= 0: return "0"
    import math as _m
    return f"{v:.{1 - int(_m.floor(_m.log10(v)))}f}"
def fmt(v, f):
    if v is None: return "none"
    if f == "x": return _mult(v)
    if f == "pct": return (f"{100*v:.1f}%" if abs(100 * v) < 10 else f"{100*v:.0f}%")
    if f == "pct0": return f"{100*v:.0f}%"
    if f == "raw_pct": return f"{v:g}%"
    if f == "int": return f"{int(round(v))}"
    if f == "usd": return f"${v:,.0f}"
    if f == "num": return f"{v:,g}" if isinstance(v, float) and v != int(v) else f"{int(v):,}"
    raise ValueError(f)
def N(key, f="x", tag="DERIVED"): return f"[[{fmt(get(key), f)}||{key}||{tag}]]"
def num(key, tag="DERIVED"): return {"value": get(key), "key": key, "tag": tag}
PT = {"BRIDGE_CAP": "ASSUMED", "BRIDGE_ALT_RHO": "ASSUMED", "BRIDGE_RHO": "ASSUMED", "PICK_RATE": "ASSUMED", "PICK_START": "ASSUMED", "UBS_LOW": "READ", "UBS_MID": "READ", "UBS_HIGH": "READ", "UBS_START": "ASSUMED", "UBS_TARGETED_SHARE": "DERIVED", "UBS_P2030_ADDED_Y5": "READ", "UBS_P2030_HH_Y5": "DERIVED", "UBS_P2030_VALUE_RATIO": "READ", "UBS_P2030_CASH_RATIO": "DERIVED", "UBS_P2030_WHOLE_Y5": "READ", "UBS_P2030_UK_EXISTING": "READ",
      "FALC_SHARE": "ASSUMED", "NIT_FLOOR": "ASSUMED", "NIT_HIGH_MULT": "DERIVED", "JG_WAGE": "DERIVED", "GARMAN_LOW": "READ", "GARMAN_MID": "READ", "GARMAN_HIGH": "READ", "WEALTHFUND_SHARE": "ASSUMED",
      "RET_SS": "ASSUMED", "RET_SAVINGS_INCOME": "ASSUMED", "GAP_HALF": "ASSUMED", "GAP_QUARTER": "ASSUMED", "NIT_TAPER": "READ", "DISPLACED_FALLBACK_YEAR": "ASSUMED", "JG_MIN_PRIOR": "ASSUMED"}
def P(name, f="pct"): return N(f"site/parameters/{name}", f, PT[name])
def R(sid, f="raw_pct"): return N(f"site/sources_read/{sid}/value", f, "READ")
def rng(pk, scale, pace, cls, metric="in_2040"):
    k = f"site/outcomes/{pk}/{scale}/{pace}/classes/{cls}/{metric}"
    return f"{N(k + '/low')} to {N(k + '/high')}"
def prng(pk, scale, pace, field, f="pct"):
    k = f"site/outcomes/{pk}/{scale}/{pace}/plan/{field}"
    return f"{N(k + '/low', f)} to {N(k + '/high', f)}"
def frng(pk, cls, metric="worst_year_2028_40"):
    k = f"site/fizzle_jobs_go_no_boom/{pk}/classes/{cls}/{metric}"
    return f"{N(k + '/low')} to {N(k + '/high')}"

# free entry into the remaining work: the verdicts the home page states about the two job-loss examples
_oc = lambda pk, wl, c: get(f"site/outcomes/{pk}/own_scale/{wl}/classes/{c}/in_2040")
_oc2 = lambda pk, wl, c: get(f"site/bridge_rule_check/rules/{pk}/{wl}/classes/{c}/in_2040")
assert _oc("none", "fast", "entry_worker")["low"] > 1.0 and _oc("none", "very_fast", "entry_worker")["high"] < 0.25, "the 22-year-old no longer does well in the fast world and lives on the safety net in the very fast one"
assert _oc("none", "fast", "displaced_professional")["low"] > 1.0 and _oc("none", "very_fast", "displaced_professional")["high"] < 0.8 and _oc("none", "little_happens", "displaced_professional")["low"] > 0.9, "the professional no longer recovers where work pays and stays well below today in the very fast world"
assert all(_oc("pick", "fast", "displaced_professional")[e] < _oc("none", "fast", "displaced_professional")[e] for e in ("low", "high")) and all(_oc("pick", "very_fast", "displaced_professional")[e] > _oc("none", "very_fast", "displaced_professional")[e] for e in ("low", "high")), "the composite no longer costs the professional in the fast world and helps in the very fast one"
assert _oc("none", "fast", "displaced_professional")["low"] > 1.0 and _oc("none", "fast", "entry_worker")["low"] > 1.0, "they no longer recover in the fast world with no plan"
_oc3 = lambda r, wl, c: get(f"site/bridge_rule_check/rules/{r}/{wl}/classes/{c}/in_2040")
assert _oc3("larger_bridge_no_cap", "very_fast", "displaced_professional")["high"] > _oc("pick", "very_fast", "displaced_professional")["high"] and all(_oc("pick", "very_fast", "displaced_professional")[e] == _oc3("no_bridge", "very_fast", "displaced_professional")[e] for e in ("low", "high")), "the bridge sensitivity no longer reads: larger bridge above ours, ours the same as none, in the very fast world"
assert _oc("pick", "very_fast", "displaced_professional")["high"] < 1.0 and _oc2("larger_bridge_no_cap", "very_fast", "displaced_professional")["high"] < 1.0 and _oc("pick", "fast", "entry_worker")["low"] > 1.0, "who it does not rescue: the very fast figures are no longer below today, or the fast ones no longer above"

# the paired verdicts against Altman's fund for the two who lose a job, in 2040
_pv = lambda wl, c: get(f"site/paired_composite_vs_altman/own_scale/{wl}/{c}/in_2040")
assert all(_pv(wl, "displaced_professional")["high"] < 1.0 for wl in ("little_happens", "fast")) and all(_pv(wl, "displaced_professional")["low"] < 1.0 < _pv(wl, "displaced_professional")["high"] for wl in ("very_fast", "explosive")), "the professional's 2040 order against Altman's fund changed"
assert all(_pv(wl, "entry_worker")["low"] < 1.0 < _pv(wl, "entry_worker")["high"] for wl in ("little_happens", "fast", "explosive")) and _pv("very_fast", "entry_worker")["low"] > 1.0 and _pv("very_fast", "no_assets")["low"] > 1.0, "the 22-year-old's 2040 order against Altman's fund is no longer ahead in the very fast world and mixed in the others"

def brng(rule, world, cls, metric="in_2040"):
    k = f"site/bridge_rule_check/rules/{rule}/{world}/classes/{cls}/{metric}"
    return f"{N(k + '/low')} to {N(k + '/high')}"
def bdebt(rule):
    k = f"site/bridge_rule_check/rules/{rule}/fizzle_jobs_go_no_boom/plan/debt_over_GDP_2040"
    return f"{N(k + '/low')} to {N(k + '/high')}"
def fdebt(pk):
    k = f"site/fizzle_jobs_go_no_boom/{pk}/plan/debt_over_GDP_2040"
    return f"{N(k + '/low')} to {N(k + '/high')}"
PACES = ["little_happens", "fast", "very_fast", "explosive"]
PACE_SHORT = {"little_happens": "Little happens", "fast": "Fast", "very_fast": "Very fast", "explosive": "Explosive"}
CLASSES = [("entry_worker", "22-year-old who loses a first job"), ("median_worker", "The middle adult"), ("no_assets", "Adult with no assets"), ("displaced_professional", "Professional who loses the job"),
           ("retiree", "Retiree with modest savings"), ("top_1_percent", "Top 1 percent"), ("top_0_1_percent", "Top 0.1 percent")]
CAP_COST = N("site/output_cost_of_cap/explosive", "pct")
ODDS = f"at about {R('authors_odds_avoid_takeover_planA')} if their whole plan is attempted, against {R('authors_odds_avoid_takeover_planB')} for the next strategy on their list (sabotaging China's AI program and using the lead for safety work) and {R('authors_odds_avoid_takeover_planD')} for an all-out race between AI companies. These are one author's rough estimates; his co-authors give somewhat higher figures for their plan and a wide spread for a race"
HAPPENS = f"{R('authors_odds_planA_happens_low')} to {R('authors_odds_planA_happens_high')}"
SAFETY_NONE = dict(does="Nothing. It sets no limit on how fast machines are built.", does_not="It does not slow the build, verify anything or buy time for safety work.",
                   note="We did not model safety for any plan, and we do not rank any plan on it.")
L = dict(  # links.  verified=False means the URL follows a known pattern but was not opened when the link was added
    planA="https://ai-2040.com/", planA_econ="https://ai-2040.com/supplements/economics-of-plan-a", planA_compare="https://ai-2040.com/supplements/comparing-possible-plans",
    openai_paper="https://cdn.openai.com/pdf/561e7512-253e-424b-9734-ef4098440601/Industrial%20Policy%20for%20the%20Intelligence%20Age.pdf", anthropic_epf="https://www.anthropic.com/policy-on-the-ai-exponential/epf",
    tcherneva="https://www.levyinstitute.org/pubs/wp_902.pdf", altman="https://moores.samaltman.com/", sanders_release="https://www.sanders.senate.gov/press-releases/news-sanders-introduces-legislation-to-create-7-trillion-ai-sovereign-wealth-fund/",
    openai_cnbc="https://www.cnbc.com/2026/07/02/openai-proposes-us-government-own-5percent-stake-to-address-political-blowback.html", openai_tc="https://techcrunch.com/2026/07/02/openai-proposed-donating-5-of-its-equity-to-a-us-sovereign-wealth-fund/",
    deepmind_essay="https://institute.deepmind.com/essays/economic-policy-for-agi", deepmind_ssrn="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7470000", garman="https://citizensequity.org/docs/CE-exec-summary.pdf",
    igp="https://discovery.ucl.ac.uk/id/eprint/10080175/1/universal_basic_services_-_the_institute_for_global_prosperity_.pdf", coote="https://www.primeeconomics.org/wp-content/uploads/2020/12/Background-Paper-Nov-20.pdf",
    p2030="https://report.prosperity2030.uk/", gough="https://sticerd.lse.ac.uk/dps/case/cr/casereport129.pdf", bastani="https://thetedkarchive.com/library/aaron-bastani-fully-automated-luxury-communism.pdf", mosaic="https://shapiraniv.com/publications/mosaic-model.pdf",
    pressley="https://www.congress.gov/119/bills/hres1554/BILLS-119hres1554ih.htm", schatz="https://www.congress.gov/119/bills/s5664/BILLS-119s5664is.htm", kelly="https://www.kelly.senate.gov/wp-content/uploads/2026/09/Make-AI-Work-For-Americans-Act-Section-by-Section.pdf",
    wyden="https://www.finance.senate.gov/wp-content/uploads/2026/10/102326_stability_and_opportunity_for_workers_act_section-by-section.pdf", brookings="https://www.brookings.edu/articles/ai-workforce-policy-framework/",
    windfall="https://cdn.governance.ai/Windfall-Clause-Report.pdf", anthropic_fund="https://www.anthropic.com/news/public-benefit-fund", yang="https://2020.yang2020.com/what-is-freedom-dividend-faq/", musk="https://x.com/elonmusk/status/2044990537145753894",
    nj="https://pub.njleg.gov/bills/2026/S5000/4712_I1.HTM", litan="https://www.brookings.edu/articles/a-detailed-affordable-plan-for-transition-insurance-in-the-ai-era/", s5384="https://www.congress.gov/119/bills/s5384/BILLS-119s5384is.htm",
    byrne="https://liambyrne.substack.com/p/a-piece-of-the-machine", bores="https://www.alexbores.nyc/files/Bores-Dividend_Policy.pdf", grt="https://www.nber.org/system/files/working_papers/w23806/w23806.pdf",
    newsom="https://www.gov.ca.gov/2019/02/12/state-of-the-state-address/", compute="https://www.businessinsider.com/openai-sam-altman-universal-basic-income-idea-compute-gpt-7-2024-5", ubc_unicef="https://self.xyz/blog/unicef-digital-inclusion-connect-and-compute-foundation-and-self-labs-to-bring-sovereign-ai-and-universal-basic-compute-to-emerging-markets", pitis="https://silviupitis.com/blog/2026/who-owns-the-ai-economy")

# ---- Astra round: paired comparison, government accounts, yearly paths
PV = "site/paired_composite_vs_altman"; AMX = "site/asset_mix"
def pr(scale, pace, cls, m):
    k = f"{PV}/{scale}/{pace}/{cls}/{m}"; return f"{N(k + '/low')} to {N(k + '/high')}"
FIZ = "fizzle_jobs_go_no_boom"
def paired_table(scale, cls, fizzle=True):
    rows = ["| Growth world | In 2030 | In 2035 | In 2040 | Worst year |", "|---|---|---|---|---|"]
    for p_ in ["little_happens", "fast", "very_fast", "explosive"] + ([FIZ] if fizzle else []):
        rows.append(f"| {'Jobs go, no boom' if p_ == FIZ else PACE_SHORT[p_]} | " + " | ".join(pr(scale, p_, cls, m) for m in ("in_2030", "in_2035", "in_2040", "worst_year_2028_40")) + " |")
    return "\n".join(rows) + "\n"
def acct_table(plan, world):
    b = f"site/government_accounts/{plan}/{world}"
    rows = ["| Year | Plan's tax collected | Checks paid | Bridge and safety net paid | Shortfall before interest | Debt at the start of the year |", "|---|---|---|---|---|---|"]
    for y in range(2028, 2041, 2):
        rows.append(f"| {y} | {N(f'{b}/{y}/plan_tax_collected','pct')} | {N(f'{b}/{y}/checks_paid','pct')} | {N(f'{b}/{y}/bridge_and_floor_paid','pct')} | {N(f'{b}/{y}/deficit_before_interest','pct')} | {N(f'{b}/{y}/debt_at_start_of_year_over_national_income','x')} |")
    return "\n".join(rows) + "\n"
def path_table(field, f="pct"):
    rows = ["| Year | Little happens | Fast | Very fast | Explosive | Explosive, under a cap |", "|---|---|---|---|---|---|"]
    for y in range(2028, 2041):
        rows.append(f"| {y} | " + " | ".join(N(f"site/world_paths/{w}/{y}/{field}", f) for w in ("little_happens", "fast", "very_fast", "explosive", "explosive_under_the_cap")) + " |")
    return "\n".join(rows) + "\n"
def loss_year(pace): return N(f"site/outcomes/none/own_scale/{pace}/plan/example_job_loss_year/low", "int")
# Round seven (December 2026): the slow-adoption world, the hiring freeze, the eighth household, Plan G and the land tax
_LLT8 = (f"between {N('site/parameters/LAND_LEAK/low', 'pct', 'DERIVED')} and {N('site/parameters/LAND_LEAK/high', 'pct', 'DERIVED')} of the land and resource taxes goes uncollected, with a middle reading of {N('site/parameters/LAND_LEAK/central', 'pct', 'DERIVED')}")
exec(open(os.path.join(HERE, "sigmaT_content.py")).read())      # task-elasticity sensitivity (SG_HOW, placed by round7_content.py)
exec(open(os.path.join(HERE, "deflation_content.py")).read())   # prices, credentials, indexed benefits (DF_HOW, placed by round7_content.py)
exec(open(os.path.join(HERE, "round7_content.py")).read())
# Round eight (December 2026): the land figure corrected in the main runs; a tax on land and resource rents added to the composite
exec(open(os.path.join(HERE, "round8_content.py")).read())

LEAK = f"On the evidence we collected, a tax at this rate loses somewhere between {N('site/leakage_used/none/low/0.25','pct')} and {N('site/leakage_used/none/high/0.25','pct')} of what it is owed, with a middle reading of {N('site/leakage_used/none/central/0.25','pct')}."
PLANS = [
 dict(id="pick", tier="winner", name="%%Cd%%: a broad levy, an equal check, a shrinking wage bridge",
  verdict="Our choice, and a judgment. A payment to every adult, funded by a tax on what capital earns and a higher tax on what land and natural resources earn, plus a wage bridge. Run by run against Altman's fund it is ahead through 2035 and, in the two fastest worlds, for people who lose their jobs in their worst years, and level with it by 2040; over a slower, longer transition Altman's fund tends to pull ahead. Much of its lead comes from the wage bridge, which could be added to any plan, and in the very fast world from its tax on land, which raises a constitutional question.",
  what="A moderate tax on what capital earns (profits, interest, rents, the income of machines) and a higher tax on what land and natural resources earn, with no exemptions, both paid out to every adult in equal checks. Beside them sits a wage bridge: a payment to people who lose their jobs, replacing part of the wage they lost, which shrinks as the check grows.",
  who=[dict(who="Nobody has published this design as a plan. This review assembled it, and its parts come from the sources below.", link=None),
       dict(who="A tax on capital income paid out as equal checks: Growiec, Prettner and Szkróbka, three economists who survey the published options and find that only those aimed at who owns capital, or at what it earns, keep working when machines do all the work. This is one they name. The other is giving everyone a share of ownership, which they note is the only one of the policies they review that changes who owns capital, not just who gets the income. They give no rate and no amounts", link="https://arxiv.org/abs/2609.14750"),
       dict(who="The equal payment to every adult: Altman's American Equity Fund, the closest published plan, which collects from companies and land and pays every adult", link=L["altman"]),
       dict(who="The tax on land: Altman's American Equity Fund again, which charges landowners a share of the value of their land every year", link=L["altman"]),
       dict(who="The tax on land and natural resources: Plan G, by Jeremy L. Amadé Hill Edwards and Lars Doucet, who argue that a dividend in an economy run by machines needs one beside it", link=L["planG"]),
       dict(who="How to tax when wages shrink: the economists Anton Korinek and Lee Lockwood, Public Finance in the Age of AI. They would rely on taxes on spending first and tax AI capital directly only later. Our design taxes capital income from the start, which they do not recommend", link="https://www.nber.org/papers/w34873"),
       dict(who="The wage bridge: FUTURE of Workers Act, S. 5664 (Schatz, Booker)", link=L["schatz"]), dict(who="The wage bridge: Make AI Work for Americans Act, S. 5518 (Kelly)", link=L["kelly"]),
       dict(who="The wage bridge: Stability and Opportunity for Workers Act (Wyden, Bennet, Schumer, Warren)", link=L["wyden"]), dict(who="The wage bridge: the wage insurance in Anthropic's Economic Policy Framework (2026)", link=L["anthropic_epf"])],
  pays=f"Nobody proposed this design, so there is no author's figure to quote. We ran it at {P('PICK_RATE')} of capital income and {N('site/parameters/LAND_PART_RATE', 'pct', 'ASSUMED')} of land and resource rents, both from {P('PICK_START','int')}, all of it paid out, plus a bridge replacing {P('BRIDGE_RHO')} of a lost wage, counted only up to a wage of {P('BRIDGE_CAP','usd')} and reduced dollar for dollar by the check. The bridge has no end date in the model. Once someone moves into the work that remains, it pays only where it is more than the new pay: it works as a guarantee, not as a top-up of a lower wage. The public proposals it borrows from are built differently. The Kelly and Wyden bills raise unemployment benefits to {R('kelly_ui_replacement')} of prior weekly earnings for at least half a year. The Schatz and Booker bill pays {R('schatz_booker_wage_topup')} of the gap between the old wage and a new, lower one, for three years. Anthropic's framework lists wage insurance that is time-limited and capped. None of them is open-ended. Ours is, at a lower rate. So a professional who earned {N('site/baseline_2025/professional_wage','usd','ASSUMED')} gets a bridge worth a fifth of the old salary at most, and in the very fast world, where the work left pays almost nothing, ends 2040 at {rng('pick','own_scale','very_fast','displaced_professional')} of their 2025 income. With the bridge at {P('BRIDGE_ALT_RHO')} and no upper limit on the wage, that becomes {brng('larger_bridge_no_cap','very_fast','displaced_professional')}, at a price: if jobs go without a boom, public debt in 2040 is {bdebt('larger_bridge_no_cap')} times national income, against {fdebt('pick')} with the bridge we ran and {N('site/fizzle_jobs_go_no_boom/none/plan/debt_over_GDP_2040/high')} with no plan. We do not know which bridge is right. The same bridge can be added to any plan here, and when we add it to Altman's fund most of the gap between the two designs closes. Over the years from 2032 to 2040 that pays households {prng('pick','own_scale','little_happens','paid_to_households_share_of_GDP_2032_40')} of national income if little happens and {prng('pick','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} if growth is explosive. The range is mostly about how much of the two taxes escapes.",
  assumed="Everything. The two rates, the start date, the size of the bridge and the choice to pay the whole of both taxes out are ours.",
  extra=f"""**The tax on capital income, in plain words.** What is taxed: the income that ownership earns inside the country in a year. That means company profits, rents, interest and what machines earn for their owners. What is deducted: wages and the other running costs of a business. It sits on top of the taxes that exist now: in the model today's federal taxes keep running, at {N('comparison/parameters/TAU_LAB','pct','ASSUMED')} of wages and {N('comparison/parameters/TAU_CAP','pct','ASSUMED')} of whatever capital income is left after the new tax. We have not written a statute, and the model's tax base is cruder than any law would be. It is all income that is not wages, as the national accounts measure it. That counts the rent homeowners save by owning their homes, which no income tax collects today, and it does not count gains on assets that rise in value. It taxes income before wear and tear on equipment is deducted; a law would deduct it and would need a higher rate to pay the same check. We have not rerun the site's figures on a narrower base.

**What the model captures about that tax, and what it does not.** It captures three things: a share of the tax goes uncollected (the evasion range below); saving and the building of machines both fall as the rate rises; and so output is lower than with no tax. In the explosive world the tax leaves 2040 output at {N('site/outcomes/pick/own_scale/explosive/plan/GDP_2040_over_no_plan_no_cap/low','pct0')} of what it would be with no plan. It does not capture who really bears the tax. We assume the owners of capital bear all of it. In practice some of a tax like this can be passed on in lower wages, higher prices or lower land values, and we have no estimate of how much. It does not tell income that is only booked abroad from factories and data centers that truly move. And it responds to the rate written in the law, not to the lower rate actually paid. Economists outside this project have not checked any of these choices.

**How the bridge is paid for.** The check is paid from the two taxes, dollar for dollar. The bridge is not: it is paid from general revenue, and whatever the government spends beyond what it collects is borrowed. The rule is the same for every plan on this site. Existing spending grows a little each year, existing taxes fall as wages fall, and the debt carries an interest rate equal to the growth rate of national income. We model no tax increase and no spending cut to pay the debt down, during these years or after. That is a gap, not a finding that none is needed. Nor does the debt slow growth in these figures. [A separate run](../how-we-tested.md#what-does-borrowing-cost) charges for that, and it counts against this design: where jobs go and no boom comes, output in 2040 is {N('site/borrowing_costs/output_lost_2040/central/fizzle/pick', 'pct')} lower in its middle setting and {N('site/borrowing_costs/output_lost_2040/high/fizzle/pick', 'pct')} lower in its harsh one. In the explosive world the harsh setting takes {N('site/borrowing_costs/output_lost_2040/high/explosive/pick', 'pct0')} of output, and the land and resource tax passes this design for the adult with no work or savings. The government's books, year by year, in the hard case where jobs go and no boom comes, each figure a share of that year's national income except the last, which is debt as a multiple of national income:

{acct_table('composite', FIZ)}
The same books in the fast growth world:

{acct_table('composite', 'fast')}
In these tables the bridge column also holds today's safety net and unemployment insurance for people who have lost their jobs.""",
  politics=dict(law="An act of Congress for the tax on capital income, the check and the bridge. The tax on land is harder, and may not be something Congress can do by an ordinary law; the routes are set out under the land and resource part above. We are not lawyers.", treaty="None needed to start. Agreements with other countries reduce how much income moves abroad.", court="Low for the tax on capital income, in our reading: it is a tax on income, and no shares are taken. Serious for the tax on land: a federal tax on the value of land runs into the Constitution's rule on how direct taxes are shared out among the states. That is the main open legal risk in this design. Altman's fund faces the same question, and a second one this design does not: whether the government may take shares without paying for them."),
  threats=dict(evasion=LEAK + f" That is the tax on capital income. Of the tax on land and resource rents, {LAND_LEAK_TXT}: land cannot move abroad, but it can be valued too low or exempted.", repeal=f"A later Congress can cut it. In our runs a cut of the check and the bridge to a third from {N('comparison/parameters/DECAY_YEAR','int','ASSUMED')}, with the tax left in place, is one of the two things that set the low end of most ranges. In the fast world that cut lands the year after jobs start to go.", capital_flight="Machine income may be easy to book abroad. Nobody knows how easy. This is the largest unknown on the tax side.", smuggling="Not applicable. There is no cap to smuggle around.",
               other="Legislatures write exemptions. A high rate that leaks badly can leave households worse off than no plan, which is why the rate is moderate and the base broad. A check can be cut by a later Congress. So can a share plan: shares already handed out may be hard to take back, but nothing stops a later Congress from ending new grants or taxing what the shares pay. We run Altman's fund all three ways."),
  fizzle=f"If little happens, it is a modest transfer: the middle adult ends 2040 at {rng('pick','own_scale','little_happens','median_worker')} times today's income, against {rng('none','own_scale','little_happens','median_worker')} with no plan, and public debt in 2040 is {prng('pick','own_scale','little_happens','debt_over_GDP_2040','x')} times national income against {N('site/outcomes/none/own_scale/little_happens/plan/debt_over_GDP_2040/high')} with no plan. The dangerous case is jobs going without a boom. There the bridge carries people through the first years after they lose their jobs, and the check, which grows as the companies that replaced them earn more, carries the later ones: a displaced worker who earned a median wage lives on {N('site/fizzle_jobs_go_no_boom/pick/plan/displaced_worker_worst_year_income_vs_2025/low')} of the old income in the worst year, and public debt reaches {fdebt('pick')} times national income by 2040, against {N('site/fizzle_jobs_go_no_boom/none/plan/debt_over_GDP_2040/high')} with no plan.",
  safety=SAFETY_NONE,
  unknowns=["Whether a federal tax on land value can be made lawful at all, and by which route.", "How much of the rent of land a real assessment would capture, and whether land and resources keep their share of what scarce things earn.", "How much machine income can be moved abroad or hidden.", "How much a tax on machine income slows the building of machines.", f"What it costs to build and run the machines, which our main runs leave out. In [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, this design loses ground to the land and resource tax. In 2040 it already trails that tax for the middle adult and the entry-level worker, and it falls further behind. Its lead for the adult with no work or savings shrinks from {N('site/machine_costs/composite_gap_to_land_tax/off/2040/no_assets', 'pct')} to {N('site/machine_costs/composite_gap_to_land_tax/central/2040/no_assets', 'pct')} in the middle setting. That lead is gone once costs other than power take more than {N('site/machine_costs/crossing/no_assets_2040', 'pct0')} of what machines earn, or once each new machine costs more than about {N('site/machine_costs/crossing_build_price/no_assets_2040', 'pct')} of what a machine earns in a year. Three of the settings we ran go past that point.", "Whether Congress would keep the base broad.", "How likely each growth world is.",
            "What the right bridge is: how much of a lost wage, up to what wage, and for how long. Ours is an assumption, and it leaves high earners who lose their jobs far below where they were.",
            "Whether shares handed to citizens are safer from a later Congress than a check. If they are, and the same wage bridge is added, Altman's fund is the better build of the same idea.", "Who really bears the tax. We assume owners do. If part of it lands on wages or prices, every household figure here is too high."],
  change_mind=["A legal opinion that the tax on land cannot be done by any route. That would leave the design as it is in the rows marked without the land part.", "Evidence that capital income at these rates cannot be collected: for example, AI firms already booking most compute income outside the country.", "Evidence that taxing machine income slows growth far more than our middle case.", "A credible estimate that a cap buys a great deal of safety, which would move the choice to %%CC%%."]),
 dict(id="safety_pick", tier="safety_pick", name="%%Cc%%: the same package plus a cap with auctioned permits",
  verdict=f"%%Cd%%, plus a limit on how fast machines are built. Nobody, including us, has an estimate of how much safety the limit adds, so we do not rank it. What we can show is its cost: in the explosive world it lowers 2040 output by {CAP_COST} in our model.",
  what="Everything in %%CD%%, plus an international cap on new AI chips and robots. The right to build under the cap is auctioned, and the households' share of that money goes into the same check.",
  who=[dict(who="The cap and the permit auction are Plan A's, from the AI Futures Project", link=L["planA"]), dict(who="The authors' own odds are in their supplement comparing possible plans", link=L["planA_compare"]), dict(who="The two taxes, the check and the wage bridge are %%CD%%'s", link=None)],
  pays=f"The two taxes and the wage bridge as in %%CD%%, plus Plan A's own household share of the permit money. In the explosive world that pays households {prng('safety_pick','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} of national income over 2032 to 2040. In our model the cap also lowers 2040 output by {CAP_COST} in that world, so the check is a larger share of a smaller economy.",
  assumed="The two taxes, the check and the bridge exactly as in %%CD%%, with Plan A's cap and permit auction added, and nothing else from Plan A: none of its openness about research and none of its other safeguards. Resized to pay what Plan A pays, both tax rates fall to zero, because the permit money alone already pays that much. The resized version is then Plan A's check plus the wage bridge, so it pays out more in total than Plan A does, and the two are not equal in cost.",
  politics=dict(law="An act of Congress for the tax, and a law in each country to put the cap into force.", treaty=f"Yes, and a hard one: a verified agreement among the countries that can build advanced chips. The Plan A authors put the chance of their plan happening at {HAPPENS}.", court="Low for the tax on capital income. Serious for the tax on land, as for %%CD%%. The permit is a new kind of property and untested."),
  threats=dict(evasion=LEAK, repeal="If the treaty dissolves, the permit money stops. The tax and the check keep paying, which is the point of carrying both.", capital_flight="As for %%CD%%.",
               smuggling=f"A machine built off the books escapes the fee and the cap. If hidden machines can build more hidden machines, smuggling breaks the cap itself. Our middle case loses {N('site/permit_leakage_used/central','pct')} of the permit money; the grim case loses {N('site/permit_leakage_used/high','pct')}.", other="A leaking cap is a safety failure before it is an income failure."),
  fizzle="If growth fizzles the cap does not bind, the permits are worth little, and this is %%CD%% with extra machinery. The cost of having built the treaty is political, not economic.",
  safety=dict(does=f"It is one of two designs here that include a cap on how fast machines are built. The Plan A authors proposed more than a cap: a verified international slowdown together with full openness about AI research. One of them, Eli Lifland, puts the chance of avoiding an AI takeover {ODDS}. This design keeps only the cap and the permit auction. The authors give no figure for a cap by itself, so none of their odds can be claimed for it.",
              does_not="It does not guarantee the cap holds, and it does nothing if hidden machines multiply faster than inspectors find them.", note=f"We did not model safety. We do not know how much of the authors' estimated benefit comes from the cap and how much from the rest of their plan, so we cannot say whether this design is better or worse than %%CD%%. In the explosive world the cap lowers 2040 output by {CAP_COST} in our model. A reader has to weigh that cost against a safety gain nobody has measured."),
  unknowns=["The safety value of the cap. Never modeled here.", "Whether hidden machines can replicate.", "How fast uncapped machines would grow, which sets what the cap costs.", "Whether other countries would sign and keep signing.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/safety_pick/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/safety_pick/households/no_assets', 'num')}."],
  change_mind=["An independent estimate of what the cap does to the odds of catastrophe, in either direction.", "Measured chip smuggling under the export controls of 2026 to 2028.", "A pilot machine registry showing whether machines can be counted at all."]),
 dict(id="planA", tier="runner_up", name="Plan A (AI Futures Project)",
  verdict="A safety plan with a check attached. On income alone it does no better than a tax on capital income, and it pays nothing unless the treaty happens.",
  what="An international deal caps new AI chips and robots. Governments auction the permits and pay a fixed share of the money to every adult.",
  who=[dict(who="AI Futures Project, Plan A", link=L["planA"]), dict(who="Its economics supplement", link=L["planA_econ"]), dict(who="Its supplement comparing possible plans, the source of the authors' odds", link=L["planA_compare"])],
  pays=f"A share of permit money, from 2032. In its own world it pays households {N('site/matched_scale/target_paid_to_households_share_of_GDP_2032_40','pct')} of national income over 2032 to 2040 on the only permit timing we found workable, before anything leaks. In the three slower worlds the cap barely binds and it pays {prng('planA','own_scale','fast','paid_to_households_share_of_GDP_2032_40')} or less.",
  assumed="The permit auction and the households' share of the money, as the authors publish them, on the one permit timing we found workable: a permit bought in one year earns from the next. The cap only bites where machines would otherwise multiply faster than it allows, so in the three slower worlds, where we scale the cap to each world's pace, it pays little. For the same reason, a cap looser than the pace that chip factories and power allow catches nothing while computing power is scarce: in our run of Leopold Aschenbrenner's arc, where the supply of chips and power holds machines to about [[2.3||site/aschenbrenner_arc/settings/arc_central/window_pace||ASSUMED]] times a year until robots take over building them, the permits it sells in 2032, which pay for the machines added over the year the limit holds them back, sell for nothing ([Aschenbrenner's arc](../how-we-tested.md#aschenbrenner-s-arc)). We ran no other part of the plan.",
  politics=dict(law="Implementing law in each country, and a rule fixing the households' share.", treaty=f"Yes. The plan is a treaty; without one, none of it happens. The five people who give odds in its supplement put the chance of it happening at {HAPPENS}.", court="The check is an ordinary appropriation. Alaska's dividend formula was law for decades until a governor halved it."),
  threats=dict(evasion="The permit is worth several times what a chip or robot costs to make. Taxes that steep breed smuggling.", repeal="The authors' own figures imply a real chance the deal has broken down or been gutted within a decade.", capital_flight="Machines built outside the treaty pay nothing.",
               smuggling=f"See %%CC%%: our middle case loses {N('site/permit_leakage_used/central','pct')} of the permit money.", other="The published plan has no income support before the first check."),
  fizzle=f"It promises a share, so it costs little if the boom never comes. But then it pays almost nothing: in the world where jobs go and growth does not, the worst year for the 22-year-old who loses a first job is {frng('planA','entry_worker')} of today's income, the same as with no plan.",
  safety=dict(does=f"This is what the plan is for: a verified international slowdown together with full openness about AI research. One of its authors, Eli Lifland, puts the chance of avoiding an AI takeover {ODDS}.", does_not="It does not work if the deal is not signed, and a leaking cap fails on safety first.", note="The odds are the authors' own, for their whole plan, if it is attempted. We did not model them."),
  unknowns=["Whether the technology arrives on the authors' calendar.", "Whether the auction captures the share of value the authors assume.", "Whether the cap can be enforced.", "The safety value of the cap.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/planA/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/planA/households/no_assets', 'num')}."],
  change_mind=["The authors publishing the model behind their safety odds.", "Evidence that a permit on a physical machine leaks far less than a tax on income."]),
 PLAN_G,
 dict(id="altman", tier="runner_up", name="Altman's share-and-land levy",
  verdict="The closest published plan to %%CD%%. Run by run it is behind through 2035 and, in the two fastest worlds, for people who lose their jobs in their worst years, because it has no wage bridge, and level with %%CD%% by 2040. Over a slower, longer transition it tends to pull ahead, because it takes a further slice every year. Its open questions are legal.",
  what=f"Each year, companies above a certain value hand over new shares worth {R('altman_rate')} of their market value, and owners of private land pay {R('altman_rate')} of its value in cash. The shares and cash go into a fund, which pays them out each year to every adult citizen. He gives no number for the size a company must reach. The rates would be phased in, reaching the full rate only after the economy has grown by {R('altman_phase_in_gdp')}.",
  who=[dict(who="Sam Altman, Moore's Law for Everything (2021)", link=L["altman"]), dict(who="Kin: Silviu Pitis, Who Owns the AI Economy? (2026)", link=L["pitis"])],
  pays=f"New shares from large companies every year, plus a charge on land. Altman's own figure is about {R('altman_own_payment','usd')} a year for each adult, about ten years after the plan starts. That figure is his, not ours, and it measures something different from ours: the value of the shares and cash handed over each year. In our runs it pays households {prng('altman','own_scale','little_happens','paid_to_households_share_of_GDP_2032_40')} of national income if little happens and {prng('altman','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} in the explosive world.",
  assumed="His charge on companies applies to all of them, at the full rate from 2028, with no phase-in. People keep the shares they are given, and we count as household income what those shares earn, not what they would sell for. It has no wage bridge, because the essay proposes none. Where a later Congress turns against the program, we run it three ways: shares already handed out are left alone; new share grants stop; or two thirds of what the handed-out shares pay is taxed back, the same cut we apply to a check.",
  politics=dict(law="An act of Congress.", treaty="None.", court="Contested, in our reading. Taking shares invites a challenge under the Constitution's rule against taking property without paying for it, and a federal tax on land may run into its rule on how direct taxes are shared out among the states. The essay does not take up either question. We are not lawyers."),
  threats=dict(evasion="Firms can stay private, split up or move abroad to stay under the threshold. The essay sees this coming and sketches answers: letting what is owed build up on large private firms until they list, and a test based on revenue earned in America. Neither has been tried.", repeal="Shares already handed to citizens may be harder to take back than a check. At most that protects past grants. It does not protect future grants, and it does not stop a later Congress from taxing what the shares pay. We run all three cases.", capital_flight="Companies can move their listing. Land cannot move.", smuggling="Not applicable.", other="In our run people's holdings build slowly, so the early years pay little. Altman's own phase-in, which we left out, would make the early years smaller still."),
  fizzle=f"It holds up well when little happens, because land and existing companies still earn. If jobs go without a boom it has no bridge: the worst year for the 22-year-old who loses a first job is {frng('altman','entry_worker')} of today's income.",
  safety=SAFETY_NONE, unknowns=["Whether courts allow share and land levies.", "How much company value flees the threshold.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/altman/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/altman/households/no_assets', 'num')}."], change_mind=["A court ruling, or a credible legal design, that settles those two constitutional questions."]),
 dict(id="citizens_equity", tier="runner_up", name="Citizens' Equity, or universal basic capital (Garman)",
  verdict=f"The right family, the ownership stake. Small at the rates its author uses: by his own estimate, {R('citizens_equity_own_payout_low','usd')} to {R('citizens_equity_own_payout_high','usd')} a year for each citizen.",
  what=f"Companies hand over a share of everything they have issued to investors (common and preferred stock, corporate bonds, warrants, and possibly executives' pay contracts) to a national fund, scaled by how much of their sales are made at home. His three scenarios use effective rates of {R('citizens_equity_low_rate')} to {R('citizens_equity_high_rate')}. Every citizen holds one equal share in the fund. It cannot be sold, pledged or passed on, and it pays out from what the fund earns. Companies would be brought in over ten years, the largest first.",
  who=[dict(who="Mark Garman, Citizens' Equity (formerly Universal Basic Capital)", link=L["garman"]), dict(who="Jacobs and Imas's paper names universal basic capital as its backstop for full transformation", link=L["deepmind_ssrn"]), dict(who="Anthropic's first tier proposes universal capital accounts", link=L["anthropic_epf"])],
  pays=f"Dividends on the fund. The proposer's own estimate is {R('citizens_equity_own_payout_low','usd')} to {R('citizens_equity_own_payout_high','usd')} a year per citizen. In our runs it pays households {prng('citizens_equity','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} of national income in the explosive world.",
  assumed=f"The rate is applied to company shares only, and in full from 2027, with no phase-in. Leaving out the phase-in flatters the plan. Leaving out bonds, warrants and pay contracts makes it smaller than the proposal; we have not measured by how much. On that basis, to pay what Plan A pays it would need {N('site/matched_scale/sizing/citizens_equity/value_needed','pct')} of all company shares.",
  politics=dict(law="An act of Congress.", treaty="None.", court="Contested, in our reading. A compulsory transfer of securities invites the same challenge as taking shares: that it takes property without paying for it. The proposal rests it on federal power over interstate commerce. We are not lawyers."),
  threats=dict(evasion="Firms restructure to shrink measured domestic sales.", repeal="A stake held in each citizen's name is the hardest form to repeal, if it is truly owned.", capital_flight="The domestic-sales rule is meant to blunt this. Untested.", smuggling="Not applicable.", other="A share its owner can never sell is a new kind of property. Whether courts and later Congresses would treat it as the owner's is untested."),
  fizzle=f"Small either way. If jobs go without a boom, the worst year for the 22-year-old who loses a first job is {frng('citizens_equity','entry_worker')} of today's income.",
  safety=SAFETY_NONE, unknowns=["Whether a non-transferable stake survives in court and in Congress.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/citizens_equity/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/citizens_equity/households/no_assets', 'num')}."], change_mind=["A version at several times the size, with a legal design that holds."]),
 dict(id="sanders", tier="also_ran", name="Sanders' AI sovereign wealth fund (S. 4825)",
  verdict="A very large stake in too narrow a base, paid out by a rule that releases little of it.",
  what=f"Any company with more than {R('sanders_revenue_threshold_musd','num')} million dollars a year in revenue from AI (data centers, AI computing hardware, AI services, advanced robots) must issue new shares to the Treasury until the government holds {R('sanders_equity_share')} of it, and must top that up whenever it issues more shares. A public fund holds the shares. Each year Congress is allowed, but not required, to take out an amount equal to {R('sanders_payout_rule')} of the fund's value, for direct payments to the public and for other spending on living standards, split as Congress decides.",
  who=[dict(who="Senator Bernie Sanders, American A.I. Sovereign Wealth Fund Act, S. 4825", link=L["sanders_release"])],
  pays=f"The senator's summary says the payout could give everyone in America more than {R('sanders_own_payment','usd')} a year at the start. That figure is in the summary, not in the bill. In our runs its own payments to households over 2032 to 2040 come to {prng('sanders','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} of national income in the explosive world, up to {N('site/outcomes/sanders/own_scale/slow_adoption/plan/paid_to_households_share_of_GDP_2032_40/high','pct')} in the slow-adoption world (there both ends use the bill's payout as we read it, the high end on that world's faster growth path) and at most {N('site/outcomes/sanders/own_scale/very_fast/plan/paid_to_households_share_of_GDP_2032_40/high','pct')} in the little-happens, fast and very fast worlds.",
  assumed="Congress releases the full amount every year, up to what the fund's shares earn that year, and all of it goes out as equal checks. That limit is our own strict reading, not the bill's words: the bill says no payout may require selling the fund's shares ([bill text](https://www.congress.gov/119/bills/s4825/BILLS-119s4825is.htm)), so in our runs the fund pays the smaller of the two, and income it does not pay out is not carried into later years. In the early years of the faster worlds, and in the fast world through 2032, that is well below the full amount; by 2040 the full amount is the smaller in the little-happens, fast, very fast and explosive worlds. That is the low end of our range. For the high end we used a rule of our own that is not in the bill: the fund pays out everything its shares earn.",
  politics=dict(law="An act of Congress.", treaty="None.", court="High, in our reading. Taking half of a company's shares is the plainest case on this list of taking property without paying for it. We are not lawyers."),
  threats=dict(evasion="The base is firms that sell AI. Income moves to firms that merely use it, and this levy does not follow.", repeal="The bill does not order the payout. It allows Congress to release it each year, so each Congress has to vote the money.", capital_flight="A levy this large is a strong reason to incorporate elsewhere.", smuggling="Not applicable.", other="In the very fast world the gains go to owners of scarce things outside the AI firms, and this levy does not reach them."),
  fizzle=f"If little happens the fund is small. If jobs go without a boom, the worst year for the 22-year-old who loses a first job is {frng('sanders','entry_worker')} of today's income.",
  safety=SAFETY_NONE, unknowns=["Where the income from AI will actually be booked.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/sanders/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/sanders/households/no_assets', 'num')}."], change_mind=["A broader base, and a payout rule tied to what the stake earns."]),
 dict(id="wealth_fund", tier="also_ran", name="A bought public wealth fund (OpenAI's proposal, sized by us)",
  verdict="OpenAI names the idea and little else. As we ran it, almost everything depends on the price paid for the shares.",
  what="A public fund that gives every citizen a stake in the growth AI brings, invested in a broad mix of AI companies and the companies that use AI, with returns that could be paid straight to citizens. The paper gives no size, no date and no way of paying for it. It says policymakers and AI companies should work out together how to start the fund.",
  who=[dict(who="OpenAI, Industrial Policy for the Intelligence Age (2026)", link=L["openai_paper"])],
  pays="Returns from the fund, which the paper says could be distributed directly to citizens. It gives no figure.",
  assumed=f"Everything about size, money and timing. The government borrows to buy {P('WEALTHFUND_SHARE')} of all listed companies, in 2027 or in 2033, and pays citizens whatever the shares earn beyond the cost of the debt. Bought before the market expects fast growth, the fund gains. Bought later at a fair price, the public gets the extra return that shares usually pay over government debt, and carries the risk that goes with it: in a bad outcome the shares earn less than the debt costs and taxpayers make up the difference. Our model has no bad luck in it, so it shows that extra return as if it were certain. In the explosive world the fund pays {prng('wealth_fund','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} of national income.",
  politics=dict(law="An act of Congress and a very large borrowing.", treaty="None.", court="Low. It is a purchase."),
  threats=dict(evasion="None. Nothing is compelled.", repeal="A fund can be raided or sold.", capital_flight="None.", smuggling="Not applicable.", other="If new firms displace the ones the fund holds, the stake earns less."),
  fizzle="If little happens, the fund earns little more than the debt costs, and in some of our runs less.",
  safety=SAFETY_NONE, unknowns=["The price paid, which is everything.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/wealth_fund/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/wealth_fund/households/no_assets', 'num')}."], change_mind=["A funded proposal with a size and a date."]),
 dict(id="openai_gift", tier="also_ran", name="OpenAI's five percent equity proposal",
  verdict="Small. Even every lab giving everything would fall short of what Plan A pays.",
  what=f"According to a Financial Times report carried by CNBC and TechCrunch, OpenAI's chief executive suggested in early talks with the administration that the government hold {R('openai_offer_share')} of OpenAI through a national fund, and that other leading American AI companies give up similar stakes. No other company has said it would. CNBC wrote that it is not clear whether any of them would agree. OpenAI did not respond to CNBC's request for comment and has published nothing on it.",
  who=[dict(who="Reported by CNBC", link=L["openai_cnbc"]), dict(who="Reported by TechCrunch", link=L["openai_tc"])],
  pays=f"CNBC put the stake at about {R('openai_offer_value_bn','num')} billion dollars. In our runs the proposal, extended to all of today's labs, pays households at most {N('site/outcomes/openai_gift/own_scale/explosive/plan/paid_to_households_share_of_GDP_2032_40/high','pct')} of national income even in the explosive world. Giving all of every lab still falls short of Plan A's payout.",
  assumed="Every one of today's leading AI companies gives the same share, in 2027, and the fund pays out what the shares earn. That is the reported proposal carried out in full, which nobody has agreed to.",
  politics=dict(law="Probably an act of Congress to receive it.", treaty="None.", court="None. It is a gift."),
  threats=dict(evasion="None.", repeal="The donor sets the terms.", capital_flight="None.", smuggling="Not applicable.", other="It covers today's labs. Tomorrow's winners may be other firms."),
  fizzle="Nothing changes.", safety=SAFETY_NONE, unknowns=["Whether today's labs are where the value ends up.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/openai_gift/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/openai_gift/households/no_assets', 'num')}."], change_mind=["An offer at many times the size, binding on the whole industry."]),
 dict(id="tiers", tier="also_ran", name="Triggered tiers (Anthropic, DeepMind)",
  verdict="Sensible insurance with no numbers. It tells you when to act and not what anyone gets.",
  what="Two ladders of responses that step up as the job market worsens. Anthropic's is keyed to the unemployment rate: capital accounts for citizens start at once, before disruption shows; longer unemployment insurance and basic-needs relief come as unemployment nears ten percent; beyond that, benefits converge on a common floor. The ladder in Jacobs and Imas's paper is keyed to three scenarios read from several indicators: unemployment insurance and the earned income credit first, then a negative income tax, then universal basic capital. Neither states a benefit level.",
  who=[dict(who="Anthropic, Economic Policy Framework (2026)", link=L["anthropic_epf"]), dict(who="Jacobs and Imas (economists at Google DeepMind, writing in their own names), Economic Policy for AGI (2026)", link=L["deepmind_ssrn"]), dict(who="DeepMind Institute essay", link=L["deepmind_essay"])],
  pays=f"Neither paper says what anyone would get. Anthropic describes a baseline at about {R('anthropic_tier1_unemployment')} unemployment, a second tier at about {R('anthropic_tier2_unemployment')}, and a third when unemployment passes its historical peaks. For that third tier it proposes extending existing support toward a common floor, and says it is not yet ready to advocate specific new taxes or redistribution.",
  assumed=f"One combined ladder standing in for both papers. It switches on at two levels of unemployment that we chose, pays benefit levels that we chose, and seeds Anthropic's capital accounts either from 2027 or only at the top tier. The unemployment it reads counts people still looking for work, not those who have moved into other work after losing a job, so it falls again once a wave of job losses passes; a tier, once switched on, stays on. On the slow-adoption paths job losses come gradually, so the upper tiers switch on late or never and the plan pays less there. The benefits are paid from general revenue; the stake in AI firms slows the building of machines, as any tax on it does here. In our rendering it pays households {prng('tiers','own_scale','explosive','paid_to_households_share_of_GDP_2032_40')} of national income in the explosive world. Because every number is ours, the ranges below test our stand-in, not either paper.",
  politics=dict(law="An act of Congress with automatic triggers.", treaty="None.", court="Low."),
  threats=dict(evasion="Little for the benefits, which are spending. The stake in AI firms is a tax, and our runs let part of it escape, as they do for every plan that taxes companies.", repeal="Triggers can be suspended when they become expensive.", capital_flight="Not applicable.", smuggling="Not applicable.", other="It is paid from general revenue that is itself falling as wages fall."),
  fizzle=f"This is the world it was built for. If jobs go without a boom, the worst year for the 22-year-old who loses a first job is {frng('tiers','entry_worker')} of today's income, about double the no-plan figure and still a hard landing.",
  safety=SAFETY_NONE, unknowns=["The benefit levels, which the proposers do not give.", f"What it costs to build and run the machines, which our main runs leave out. In the middle setting of [a separate run](../how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines), in the explosive world, the adult with no work or savings ends 2040 at {N('site/machine_costs/runs/central/explosive/tiers/households/no_assets', 'num')} times today's income under the version of this plan we rank by, instead of {N('site/machine_costs/runs/off/explosive/tiers/households/no_assets', 'num')}."], change_mind=["Published levels and a funding source."]),
 dict(id="ubs", tier="also_ran", name="Universal basic services",
  verdict=f"A floor of free basics that anyone can use, and judged here as one. It is meant to cut what everyone, and above all the poorest, pays for essentials, and it does not depend on a boom. Its authors argue that public services, with AI capacity the country controls, are how a society should take AI's gains; they call capital stakes and a basic income flawed because both depend on a financial system they see as one of the structures most likely to be hit by AI. Our model cannot value that capacity. The current design adds spending of about {P('UBS_P2030_ADDED_Y5')} of national income, of which about {P('UBS_P2030_HH_Y5')} is in lines the report counts as reaching households, and in our runs that does not share out a boom the way the larger cash plans do.",
  what="Instead of a check, the public provides the basics free where they are used: free local buses, basic household energy, water, phone and internet access, public broadcasting without a license fee, free personal care for people who need it, school meals and community food centers, and homes for people without a secure one, on top of the health care and schooling a country like Britain already provides. In its authors' words: \"Not universal provision, just universal access. A floor beyond which people cannot fall, but also available and accessible to all who want them.\"",
  who=[dict(who="UCL Institute for Global Prosperity, Prosperity 2030 (December 2026): the current, fully costed design, for Britain", link=L["p2030"]),
       dict(who="Its forerunners: UCL Institute for Global Prosperity, Social Prosperity for the Future (2017)", link=L["igp"]), dict(who="Coote and Percy, The Case for Universal Basic Services (2020), as costed in Coote's background paper", link=L["coote"]), dict(who="Gough, citing the same costing", link=L["gough"]),
       dict(who="Jacobs and Imas (economists at Google DeepMind, writing in their own names): their simulated panel of economists gives it the highest overall durability score, though it is not in their recommended sequence", link=L["deepmind_ssrn"])],
  pays=f"Services. The current design adds spending of {R('p2030_added_share_y5')} of national income by the program's fifth year, on services and on building and energy programs, on top of the {P('UBS_P2030_UK_EXISTING')} Britain already spends on health, schooling, social care, social housing, public transport and the other services a full bundle covers; the whole bundle comes to about {P('UBS_P2030_WHOLE_Y5')}. It raises taxes to pay for it, mainly through National Contributions, which replace income tax, National Insurance and the taxes on gains, dividends and inheritance with one schedule on all income, whatever its source, rising from nothing at the bottom to {R('p2030_nc_top_rate')} at the top. A charge on company profits above a normal return, taxes on the value of homes and business property, and higher duties on flying go with it. In the program's fifth year the reforms raise {R('p2030_tax_take_y5')} of national income in new revenue, a charge on benefits included, and, after the services, the building and some tax reliefs it counts as spending, leave {R('p2030_fiscal_space_y5')} for other national priorities. The earlier costings put the added services at {R('ubs_igp_share_of_gdp')} (2017) to about {R('ubs_coote_share_of_gdp_round')} (2020); they priced a different bundle. There is no American costing.",
  assumed=f"We ran the spending the current design adds, year by year as its models cost it. Its own calendar starts in 2030; we start in {P('UBS_START','int')}, as for the other plans. The services build up over the first years, because care and housing take time. We counted a dollar of service as a dollar of income, but only for the lines the report counts as reaching households: by the fifth year that is {P('UBS_P2030_HH_Y5')} of national income, and the energy programs, the building of buses, depots and hubs, the housing fund and the local democracy and service hubs are paid for but counted as no one's income, since the report does not value them for households either. Part of the digital line and of care also reaches no particular household; we did not separate it. Three versions: the cost rises with incomes and a tax on capital income pays for it, our convention for every plan here; the same program paid by one flat charge on all income, wages and capital alike, our stand-in for National Contributions; and the same program at a fixed real cost that grows only with need, the report's own rule. Each version is run twice: with the services spread evenly over everyone, and with part of them aimed at the poorest. The real National Contributions schedule rises with income and also charges cash benefits; since that schedule starts from nothing at the bottom, our flat charge puts more of the cost on low earners than the plan would, and it leaves today's safety net uncharged. We did not model the charge on company profits or the property taxes. As for every plan here, today's safety net is not paid on top of a plan's payments, so services spread evenly do not lift an adult with no job and no assets above it; only the version that aims services at the poorest does. That version uses the share the 2017 costing aimed at the poorest fifth, since the current report gives no comparable figure for its own bundle. We ran only the added services, on top of what America already provides. An American version of the whole bundle would likely cost more and give more, since America provides less of it free today, but nobody has costed it; our run resized to pay out what Plan A pays, services worth about {N('site/matched_scale/target_paid_to_households_share_of_GDP_2032_40','pct')} of national income, is the nearest we have.",
  politics=dict(law="Many acts, a reform of the whole income tax, and the building of housing and services, which takes years.", treaty="None.", court="Low."),
  threats=dict(evasion="As for any tax on capital income, at a lower rate. The authors' own tax reaches wages as well as capital income.", repeal="In Jacobs and Imas's paper a simulated panel (AI agents given the personas of real economists, not the economists themselves) gives it the highest overall durability score, steady across all three scenarios. In the paper's national survey the public likes it far more than cash.", capital_flight="As for any tax on capital income, at a lower rate.", smuggling="Not applicable.", other="Delivery. Care and housing take years to build and staff; in the current costing they are the slowest to arrive, while water and household energy reach full size in the second year and digital access, buses and school meals start in the first."),
  fizzle=f"Services do not depend on a boom. If jobs go without one, an adult with no assets is at {frng('ubs','no_assets','in_2040')} of today's living standard by 2040. The low end is the services spread evenly, which do not lift that adult above today's safety net; the high end is the services aimed at the poorest.",
  safety=SAFETY_NONE, unknowns=[f"Whether a dollar of service is worth a dollar of income. The report counts households receiving {P('UBS_P2030_VALUE_RATIO','num')} pounds of value for each pound the services cost to run, a count that includes the value of being covered and, at cost, parts that reach no particular household. In cash, about {P('UBS_P2030_CASH_RATIO','pct0')} of what the whole program spends comes back to households as bills they no longer pay; that is our ratio of two of the report's figures. We counted a dollar as a dollar.", "What the whole bundle would cost, and give, in America, where much of what Britain provides free is paid for privately.", "Whether the services keep up when wages and the prices of land and energy rise. We priced them as a share of income, or at a fixed real cost, not as homes, energy and hours of care at each world's prices."],
  change_mind=["An American costing of the whole bundle.", "A run that gives the services to the households that use them, such as families with young children and older people who need care, whom our examples do not include."]),
 dict(id="falc", tier="also_ran", name="Fully Automated Luxury Communism (Bastani)",
  verdict="Universal basic services plus public ownership. The author gives no cost. We tested only the services, at a size we chose.",
  what=f"Bastani's program has {R('falc_services_count','int')} free universal services (housing, transportation, education, healthcare, information), local public banks and a preference for worker-owned firms. He has said he has not costed it.",
  who=[dict(who="Aaron Bastani, Fully Automated Luxury Communism (2019)", link=L["bastani"])],
  pays="Free services, and a change in who owns firms and banks. He gives no cost and names no tax to pay for it.",
  assumed=f"Only the services. We set them at {P('FALC_SHARE')} of national income. That figure comes from Bastani, but not as the price of his program: in the book it is the cost of a basic income he argues against, and in a 2023 article he argues that what such a basic income would cost in Britain, which he puts at {R('bastani_2023_services_bn_pounds','num')} billion pounds a year, would be better spent on free services. We paid for it with a tax on capital income, as for every plan here; that is our choice, not his. The public banks, the worker-owned firms and the end of outsourcing are not in the model.",
  politics=dict(law="A program for a parliament over many years.", treaty="None.", court="Depends on how firms are taken into public ownership."),
  threats=dict(evasion="As for any tax on capital income.", repeal="As for universal basic services.", capital_flight="A stated aim of public ownership is a strong reason for capital to leave first.", smuggling="Not applicable.", other="The ownership side is not modeled at all."),
  fizzle=f"As for universal basic services: if jobs go without a boom an adult with no assets ends up at {frng('falc','no_assets')} of today's living standard at worst.",
  safety=SAFETY_NONE, unknowns=["Everything about cost, by the author's own account.", "What public ownership would do to output."], change_mind=["A costing."]),
 dict(id="nit", tier="also_ran", name="Negative income tax",
  verdict="A floor under every income. What it does in a boom depends on whether the floor rises, and the published designs differ on that. We show both and do not rank it.",
  what=f"A guaranteed minimum income, paid through the tax system and withdrawn gradually as other income rises. Schreiber and Shapira's MOSAIC model, worked out for Israel, withdraws {R('mosaic_taper')} of the benefit for each extra unit earned, after a small exempt amount. It pays for the floor from earmarked revenue (a sales tax that rises as AI lowers prices, plus the growth in corporate and capital gains tax receipts) and resets the floor each year to whatever that revenue covers. Jacobs and Imas recommend turning the earned income credit into a negative income tax if disruption is moderate; they give no floor, no withdrawal rate and no funding source.",
  who=[dict(who="Jacobs and Imas (economists at Google DeepMind, writing in their own names), Economic Policy for AGI (2026)", link=L["deepmind_ssrn"]), dict(who="Schreiber and Shapira, the MOSAIC model (2026)", link=L["mosaic"])],
  pays=f"A payment to people below the floor and nothing to people above the point where it runs out. MOSAIC's floor in its central scenario is about {P('NIT_HIGH_MULT','x')} times Israel's poverty line (a floor of {R('mosaic_floor_shekels_month','num')} shekels a month against a poverty line of {R('mosaic_poverty_line_shekels_month','num')}). Jacobs and Imas give no figure.",
  assumed=f"Four versions, because the sources differ and one gives no numbers. Two have a floor that rises with prices only, at about the American poverty line ({P('NIT_FLOOR','usd')} a year) and at about {P('NIT_HIGH_MULT','x')} times that, with a dollar of benefit withdrawn for each dollar of other income. Under that rule extra work does not pay until income passes the floor; neither source proposes it, and we keep these two versions only as the low end of the bracket. Two have the same starting floors rising in step with average income per adult, withdrawn at {P('NIT_TAPER')} of other income, which is MOSAIC's rate. The rising floor is our stand-in for MOSAIC's rule, which ties the floor to earmarked tax revenue; we did not build its taxes. All four are paid from general revenue, which is our choice, so the cost shows up as public debt. In our main runs that debt has no cost of its own: it does not slow growth or raise interest rates, while plans that tax companies or capital income are charged for the growth the tax costs. So this plan looks better here, next to those, than it would if it had to be paid for. [A separate run](../how-we-tested.md#what-does-borrowing-cost) charges for borrowing; the generous version, with a larger floor that rises with average income, loses much more there than the version we rank by in most worlds. Over 2032 to 2040, payments to people below the floor (today's safety net included) come to {prng('nit','own_scale','fast','targeted_aid_share_of_GDP_2032_40')} of national income in the fast world and {prng('nit','own_scale','explosive','targeted_aid_share_of_GDP_2032_40')} in the explosive one, and public debt in 2040 is {prng('nit','own_scale','fast','debt_over_GDP_2040','x')} times national income in the fast world. In most ranges below the low end is a floor rising with prices only and the high end one rising with average income. That choice is ours, not the authors', so the ranges are not a ranking of their designs.",
  politics=dict(law="An act of Congress.", treaty="None.", court="Low."),
  threats=dict(evasion="Hidden income, as with any means test.", repeal="The simulated panel in Jacobs and Imas's paper scores it less durable as disruption deepens.", capital_flight="Not applicable.", smuggling="Not applicable.", other="The spread between our runs with a floor rising with prices only and those rising with average income is most of the story in the fast worlds. MOSAIC's own floor rises and falls with its earmarked revenue, and we have not modeled those revenue streams for the United States."),
  fizzle=f"Good. If jobs go without a boom the worst year for the 22-year-old who loses a first job is {frng('nit','entry_worker')} of today's income, depending on the height of the floor.",
  safety=SAFETY_NONE, unknowns=["The level of the floor, how fast it is withdrawn, and what funds it once wages fall. One of the two sources leaves all three open.", "Which tax pays for it, and whether a floor is the best use of the money. In [a 2026 working paper](https://ideas.repec.org/p/grz/wpaper/2026-30.html) that has not yet been peer reviewed, the economist Alexander Hansak asks what a higher tax on consumption should pay for, in a model of working lives fitted to American data. Paying for an income guarantee with that tax, and not with a tax on earnings, leaves people entering working life better off in his model, and at the same guarantee it supports more productive capital. But using the money to cut the tax on earnings, with unemployment insurance kept, delivers about four fifths of that advantage, or more than half of it when benefits and pensions are indexed, meaning raised regularly by a set rule. Replacing unemployment insurance with the guarantee raises the gain further, chiefly because people work shorter weeks, though it moves support away from people who have just lost a job, and joblessness lasts longer. MOSAIC's sales tax is a tax on consumption. Our runs raise no tax for this plan, so its cost shows up as public debt, and our model has no consumption tax; they cannot test any of this. We have read only the abstract."], change_mind=["A run of MOSAIC's own revenue rule with American numbers, by its authors or anyone else."]),
 dict(id="job_guarantee", tier="also_ran", name="Federal job guarantee",
  verdict="Strong protection for people who can work. What it costs and what it pays depend on how many people take the job and how fast the wage rises. The resolution says neither, so we show a wide bracket and do not rank it.",
  what=f"The federal government offers a job to any adult who wants one, full time or part time, on public projects such as care, schools, repairs, housing and conservation. The House resolution of 2026 sets pay at no less than {R('job_guarantee_wage_per_hour','usd')} an hour, raised regularly so that living standards keep rising, with health insurance, paid leave and retirement benefits. It is added to the existing safety net and does not replace it.",
  who=[dict(who="Representative Ayanna Pressley, H.Res. 1554 (2026)", link=L["pressley"]), dict(who=f"Pavlina Tcherneva, The Job Guarantee: Design, Jobs, and Implementation (Levy Institute, 2018). Her design is the model for the resolution but pays less: {R('tcherneva_wage_per_hour','usd')} an hour plus benefits. For the job market of 2018 she estimated {R('tcherneva_workers_low_m','num')} to {R('tcherneva_workers_high_m','num')} million workers and a direct cost of {R('tcherneva_cost_low')} to {R('tcherneva_cost_high')} of national income", link=L["tcherneva"])],
  pays="A wage, for work. The resolution gives no cost and names no tax; it says Congress would fund the program permanently.",
  assumed=f"Three versions. In all of them the job pays {P('JG_WAGE','usd')} a year at the start ({R('job_guarantee_wage_per_hour','usd')} an hour, full time), and we leave out the benefits. In the first, only people who have lost a job take it, and the wage is fixed after inflation. In the second, anyone in the workforce who earns less can take it too. In the third, the wage also rises in step with average income per adult, which is our reading of a rising standard of living; the resolution gives no rule. The program is paid for by borrowing, and in our main runs borrowing has no cost of its own: it does not slow growth or raise interest rates, while plans that tax companies or capital income are charged for the growth the tax costs. That flatters this plan next to those. [A separate run](../how-we-tested.md#what-does-borrowing-cost) charges for borrowing; the generous version, open to everyone in the workforce with a wage that rises with average income, loses much more there than the version we rank by in most worlds. We count the work as producing nothing, which the authors would dispute: Tcherneva estimates that it adds to output. We do not model what private employers would do when the government offers that wage. Over 2032 to 2040 the program, with today's safety net, pays out {prng('job_guarantee','own_scale','fast','targeted_aid_share_of_GDP_2032_40')} of national income in the fast world and {prng('job_guarantee','own_scale','explosive','targeted_aid_share_of_GDP_2032_40')} in the explosive one, all of it borrowed in our model. The width of those ranges is our uncertainty about who takes the job and how the wage rises, not a finding about the plan.",
  politics=dict(law="An act of Congress. The 2026 text is a resolution, not a bill.", treaty="None.", court="Low."),
  threats=dict(evasion="Not applicable.", repeal="Expensive exactly when revenue is weakest.", capital_flight="Not applicable.", smuggling="Not applicable.", other="Jacobs and Imas's paper reports low scores for it in all three scenarios from its simulated panel of economists, citing waste and market distortion. For an adult who cannot work the job itself does nothing; the resolution leaves the existing safety net in place for them."),
  fizzle=f"If jobs go without a boom it gives the best outcome here for a displaced entry worker, {frng('job_guarantee','entry_worker')} of today's income at worst, and public debt reaches {N('site/fizzle_jobs_go_no_boom/job_guarantee/plan/debt_over_GDP_2040/high','x')} times national income by 2040.",
  safety=SAFETY_NONE, unknowns=["How many people would take the job.", "How the wage would rise.", "Whether guaranteed jobs produce anything of value once machines do most work."], change_mind=["A costed bill with a funding source."]),
 dict(id="none", tier="no_plan", name="No plan",
  verdict="The baseline. Fine if little happens. In every world where jobs go, people without assets fall to the safety net while owners gain.",
  what="Today's law: short unemployment insurance and the existing safety net. Nothing new is taxed or paid.",
  who=[dict(who="Current law", link=None)], pays="Nothing new.",
  assumed=f"Today's law carried forward: unemployment insurance that runs out, and a safety net we value at {N('site/baseline_2025/no_assets_income','usd','ASSUMED')} a year in 2025 for an adult with nothing else, rising with prices. The safety net fills income up to that level; it is not paid on top of other income.",
  politics=dict(law="None.", treaty="None.", court="None."), threats=dict(evasion="Not applicable.", repeal="Not applicable.", capital_flight="Not applicable.", smuggling="Not applicable.", other="The threat is the outcome itself."),
  fizzle=f"If little happens, almost nothing is lost. If jobs go without a boom, the worst year for the 22-year-old who loses a first job is {frng('none','entry_worker')} of today's income.",
  safety=SAFETY_NONE, unknowns=["How likely each world is."], change_mind=["Not applicable."]),
]

# ------------------------------------------------------------------ names, people and output rules (pass 3)
# One naming table for the whole site. Every plan has a full name that carries its proposer, one short form, and a title.
# The first mention of a plan on any page is its full name (wording.apply_first_mentions does it; the verifier checks it).
# The working name of the design that tested best lives in site.config.json and reaches the copy through the %%CD%% tokens.
import sys
sys.path.insert(0, HERE)
import wording
CFG = json.load(open(os.path.join(HERE, "site.config.json")))
_C, _K = CFG["composite"], CFG["composite_with_cap"]
cap1 = lambda s: s[0].upper() + s[1:]
TOKENS = {"%%CD%%": _C["short"], "%%Cd%%": cap1(_C["short"]), "%%CD_FULL%%": _C["full"], "%%CD_TITLE%%": _C["title"],
          "%%CC%%": _K["short"], "%%Cc%%": cap1(_K["short"]), "%%CC_FULL%%": _K["full"], "%%CC_TITLE%%": _K["title"]}
_MARK = re.compile(r"(\[\[[^\[\]]*\]\])")
# The home page's sentence about the code: it says "anyone can run" only once the repository is public (code_url in site.config.json).
TOKENS["%%CODE_HOME%%"] = ("The code that builds every page, which anyone can run, is linked from the page [for experts](for-experts.md)." if CFG.get("code_url") else
                           "The code that builds every page will be public when the site launches; the page [for experts](for-experts.md) describes it.")
def fill(t):
    for k, v in TOKENS.items(): t = t.replace(k, v)
    return "".join(seg if i % 2 else wording.us(seg) for i, seg in enumerate(_MARK.split(t)))
def fill_all(x):
    if isinstance(x, dict): return {k: (v if k in ("key", "link", "id", "page") else fill_all(v)) for k, v in x.items()}
    if isinstance(x, list): return [fill_all(v) for v in x]
    return fill(x) if isinstance(x, str) else x
PAGE_SLUG = {"pick": "composite", "safety_pick": "composite-with-cap"}
def slug_of(pid): return PAGE_SLUG.get(pid, pid.replace("_", "-"))
DM = "Julian Jacobs and Alex Imas, economists at Google DeepMind writing in their own names"
CAST = {
 "pick": dict(full="%%CD_FULL%%", short="%%CD%%", title="%%CD_TITLE%%", by="This review. Nobody has published it as a plan.",
   who_line="It is a composite. We assembled it from parts of the published plans on this list, and each part is credited to its source where the design is discussed.", when="Assembled for this review in 2026.", where=[],
   gist="Tax what capital earns (profits, interest, rents, the income of machines) at one moderate rate, and what land and natural resources earn at a higher one, with no exemptions. Pay all of it out to every adult in equal checks. Beside that, pay people who lose their jobs part of the wage they lost."),
 "safety_pick": dict(full="%%CC_FULL%%", short="%%CC%%", title="%%CC_TITLE%%", by="This review, using the limit on machines proposed in Plan A (AI Futures Project).",
   who_line="Also a composite. Nobody has published it in this form.", when="Assembled for this review in 2026.", where=[],
   gist="Everything in %%CD%%, plus an agreement between countries to limit how many new AI chips and robots are built each year. The right to build them is auctioned, and the money goes into the same check."),
 "planA": dict(full="Plan A (AI Futures Project)", short="Plan A", by="The AI Futures Project.",
   who_line="A nonprofit research group led by Daniel Kokotajlo, a former researcher at OpenAI. It also published AI 2027, a widely read scenario of how fast AI might advance.", when="2026.", where=[("AI 2040: Plan A", L["planA"]), ("its economics supplement", L["planA_econ"])],
   gist="The countries able to build advanced AI chips sign a treaty that limits how many new chips and robots are made each year. Governments auction the right to build them and pay a fixed share of the money to every adult. The authors call that payment a Citizen's Dividend."),
 "planG": CAST_G,
 "altman": dict(full="Altman's American Equity Fund", short="Altman's fund", by="Sam Altman.",
   who_line="The chief executive of OpenAI, the company that makes ChatGPT. He published this as an essay under his own name.", when="March 2021.", where=[("Moore's Law for Everything", L["altman"])],
   gist=f"Every year, companies above a certain value hand over {R('altman_rate')} of their value in new shares, and landowners pay {R('altman_rate')} of the value of their land. It all goes into a fund, which he calls the American Equity Fund, and the fund pays it out each year, in shares and cash, to every adult citizen."),
 "citizens_equity": dict(full="Garman's Citizens' Equity", short="Citizens' Equity", by="Mark Garman.",
   who_line="An emeritus professor of finance at the University of California, Berkeley. He first called the idea universal basic capital.", when="2025 and 2026.", where=[("Citizens' Equity: executive summary", L["garman"])],
   gist="Companies hand a share of their own stocks and bonds to a national fund, in proportion to how much they sell in the country. Every citizen holds an equal share of the fund and is paid from what it earns."),
 "sanders": dict(full="Sanders' AI Sovereign Wealth Fund Act", short="the Sanders bill", by="Senator Bernie Sanders.",
   who_line="An independent senator from Vermont.", when="June 2026.", where=[("American A.I. Sovereign Wealth Fund Act, S. 4825: the senator's announcement", L["sanders_release"])],
   gist=f"AI companies with more than {R('sanders_revenue_threshold_musd','num')} million dollars a year in AI revenue hand the Treasury new shares until the government owns {R('sanders_equity_share')} of each. A public fund holds the shares, and Congress may release an amount equal to {R('sanders_payout_rule')} of the fund's value each year for payments to the public and other spending."),
 "wealth_fund": dict(full="OpenAI's Public Wealth Fund", short="the Public Wealth Fund", by="OpenAI.",
   who_line="The company that makes ChatGPT.", when="April 2026.", where=[("Industrial Policy for the Intelligence Age", L["openai_paper"])],
   gist="Set up a public fund that gives every citizen a stake in the growth AI brings, and pay what the fund earns to citizens. The paper gives no size and no way of paying for it. We had to choose both, so what we tested is a fund that borrows money to buy a share of the stock market."),
 "openai_gift": dict(full="OpenAI's reported five percent equity proposal", short="OpenAI's equity proposal", by="OpenAI, according to the Financial Times.",
   who_line="This one is known only from press reports. OpenAI has not published it.", when="July 2026.", where=[("CNBC's account of the Financial Times report", L["openai_cnbc"]), ("TechCrunch's account", L["openai_tc"])],
   gist=f"As reported, OpenAI suggested handing the government {R('openai_offer_share')} of its own shares through a national fund, and proposed that other American AI companies do the same. None of them has agreed to."),
 "tiers": dict(full="the triggered tiers (Anthropic; Jacobs and Imas)", short="the triggered tiers", by=f"Anthropic; and, separately, {DM}.",
   who_line="Anthropic is the AI company that makes Claude. Jacobs and Imas are economists who work at Google DeepMind, which is Google's AI lab, and also hold university positions. Their paper says its views are their own and not their employer's.", when="June 2026 and September 2026.", where=[("Anthropic's Economic Policy Framework", L["anthropic_epf"]), ("Economic Policy for AGI", L["deepmind_ssrn"])],
   gist="Decide in advance what help switches on as the job market worsens. The two papers order the steps differently. Anthropic: capital accounts for every citizen now; longer unemployment insurance at about ten percent unemployment; beyond that, benefits that converge on a common floor, and new taxes it says it is not yet ready to specify. Jacobs and Imas: better unemployment insurance and a larger earned income credit first; a negative income tax if disruption is moderate; a capital stake for everyone if wages come apart from growth. Neither says how much anyone would get. We ran one stand-in for both, and its amounts and trigger points are ours."),
 "ubs": dict(full="Universal Basic Services (UCL Institute for Global Prosperity)", short="universal basic services", by="The Institute for Global Prosperity at University College London (Prosperity 2030, December 2026); earlier, Anna Coote and Andrew Percy.",
   who_line="A British university research institute and its partners. The current design is a fully costed program for Britain. A short section on AI argues that with public AI capacity \"the fruits will be harvested by the society as a whole,\" and that capital stakes and a basic income share a flaw: they depend on a financial system AI may disrupt.", when="2017, 2020 and December 2026.", where=[("Prosperity 2030", L["p2030"]), ("Social Prosperity for the Future: A Proposal for Universal Basic Services", L["igp"]), ("Coote's background paper", L["coote"])],
   gist="Instead of sending money, provide the basics free where they are used: care, local buses, household energy and water, phone and internet, school meals, and homes for people who need them, on top of health care and schooling. Paid for mainly by National Contributions, one schedule on all income whatever its source, rising with income."),
 "falc": dict(full="Bastani's Fully Automated Luxury Communism", short="Bastani's program", by="Aaron Bastani.",
   who_line="A British journalist and a founder of Novara Media.", when="2019.", where=[("Fully Automated Luxury Communism: A Manifesto", L["bastani"])],
   gist="In a society where machines do most of the work: free universal services, local public banks and a preference for firms owned by their workers. He has said he has not worked out what it would cost."),
 "nit": dict(full="the negative income tax (Jacobs and Imas; Schreiber and Shapira)", short="the negative income tax", by=f"Daniel Schreiber and Niv Shapira of the MOSAIC AI Policy Institute; and {DM}.",
   who_line="A nonprofit policy institute in Israel, and two economists who work at Google's AI lab. The idea of a negative income tax is much older than either paper.", when="January 2026 and September 2026.", where=[("The MOSAIC Model", L["mosaic"]), ("Economic Policy for AGI", L["deepmind_ssrn"])],
   gist="Set a guaranteed minimum income. People with little or no income get a payment that brings them up toward it, and the payment shrinks gradually as their other income rises, so that working always pays."),
 "job_guarantee": dict(full="Pressley's federal job guarantee", short="the job guarantee", by="Representative Ayanna Pressley. We also drew on a design published by the economist Pavlina Tcherneva.",
   who_line="Pressley is a Democratic member of Congress from Massachusetts. Tcherneva is an economist at Bard College.", when="September 2026 for the resolution; 2018 for the design.", where=[("H.Res. 1554", L["pressley"]), ("The Job Guarantee: Design, Jobs, and Implementation", L["tcherneva"])],
   gist=f"The federal government offers a job on public projects to any adult who wants one, paying no less than {R('job_guarantee_wage_per_hour','usd')} an hour, raised regularly, with benefits."),
 "none": dict(full="no plan (today's law)", short="no plan", by="Nobody. This is the law as it stands.",
   who_line="Every plan on this site is measured against it.", when="Today.", where=[], where_note="The law as it stands.",
   gist="Unemployment insurance that runs out after some months, and the safety net that already exists. Nothing new is taxed and nothing new is paid."),
}
for p in PLANS:
    c = CAST[p["id"]]; p["cast"] = c; p["name"] = c.get("title") or cap1(c["full"])
    if p["id"] in R8_EXTRA: p["extra"] = (p.get("extra", "") + "\n\n" + R8_EXTRA[p["id"]]).strip()      # round eight
    if p["id"] in R7_EXTRA: p["extra"] = (p.get("extra", "") + "\n\n" + R7_EXTRA[p["id"]]).strip()      # round seven
NAMES = {p["id"]: dict(full=fill(p["cast"]["full"]), short=fill(p["cast"]["short"]), title=fill(p["name"])) for p in PLANS}
# December 2026: are you better off and by how much, why our choice, where people stand, what the money buys
exec(open(os.path.join(HERE, "rank_content.py")).read())
NAMES["none"]["exempt"] = True
WARN = []
def emit(rel, text):
    text = wording.apply_first_mentions(fill(text), NAMES, WARN)
    if "%%C" in text: raise SystemExit(f"{rel}: unfilled name token")
    open(os.path.join(OUT, rel), "w").write(text)
def where_md(c):
    return "; ".join(f"[{t}]({u})" for t, u in c["where"]) if c["where"] else c.get("where_note", "Not published anywhere as a single plan.")
TIER = dict(CFG["tier_labels"])     # working labels, the owner's to overrule (site.config.json)
H_PICK = CFG["findings_heading"]; H_CAP = CFG["cap_heading"]

NOT_ENTERED = [
 dict(name="Windfall Clause", who="O'Keefe and co-authors, Future of Humanity Institute (2020)", link=L["windfall"], nearest="pick",
      why=f"A voluntary pledge by a single firm to give away a rising share of very large profits, up to {R('windfall_clause_top_bracket')} in the top bracket of the report's illustrative schedule. It names no payee and no country, and we found no firm that has signed one. It is a promise, not a plan a legislature could pass."),
 dict(name="Anthropic Public Benefit Fund", who="Anthropic (2026)", link=L["anthropic_fund"], nearest="openai_gift",
      why=f"Anthropic committed {R('anthropic_fund_initial_share')} of its shares, subject to stockholder approval, to a fund it wholly owns. It has published no payout rule and no formula for who benefits. In the model it would behave like OpenAI's equity proposal."),
 dict(name="Freedom Dividend with a value-added tax", who="Andrew Yang (2020; restated 2026)", link=L["yang"], nearest="pick",
      why=f"A fixed {R('yang_dividend_per_month','usd')} a month for every adult, funded by a {R('yang_vat_rate')} tax on consumption. It is a fixed sum, not a share, so it does not grow with what machines earn, and it was designed before the AI question. The equal check in %%CD%% is its descendant."),
 dict(name="Universal high income", who="Elon Musk (2026)", link=L["musk"], nearest="none", why="A post saying federal checks are the best answer to AI unemployment. It gives no amount and no funding source. There is nothing to model."),
 dict(name="AI Dividend", who="Alex Bores (2026)", link=L["bores"], nearest="tiers", why="Triggers, a modest tax on AI use and warrants in frontier firms. We read the full text this time. It contains no rate, no amount and no threshold, so it cannot be run."),
 dict(name="Robot, token and compute taxes as stand-alone plans", who="Gates (2017); Guerreiro, Rebelo and Teles; Casar's H.R. 10044; New Jersey S4712; Kelly's S. 5518", link=L["grt"], nearest="pick",
      why=f"These tax the machine or its output. The bills spend the money mostly on jobs, training or help for workers who lose their jobs, not on households at large: Casar's bill, for one, puts its tax into a trust fund for grants that create jobs ([bill text](https://www.congress.gov/119/bills/hr10044/BILLS-119hr10044ih.htm)). New Jersey's bill taxes the value generated by AI computer processing at {R('nj_compute_tax_rate')}. The academic case is for a small, temporary tax: about {R('grt_robot_tax_2018')} at first, falling to nothing. Jacobs and Imas's paper judges taxes on AI inputs to be dominated by ordinary taxes on corporate and top incomes and on land. A broad tax on capital income reaches the same money with less distortion."),
 dict(name="Data dividends", who="Newsom (2019); Lanier and Weyl; Yang's Data Dividend Project", link=L["newsom"], nearest="none", why="Payments to people for the data that trains the machines. Proposed several times and never specified. No version states a rate or a payment."),
 dict(name="Universal basic compute", who="Sam Altman (2024); UNICEF Digital Inclusion with two partners (announced August 2026)", link=L["compute"], nearest="ubs", why=f"Every person gets a slice of AI computing power to use or sell. In August 2026 UNICEF Digital Inclusion, the Connect and Compute Foundation and Self Labs announced that they would work with governments to prototype national programs, with the ambition of a live program from late 2026 ([announcement]({L['ubc_unicef']})). That is a plan to build a prototype, not a running one, and as of December 2026 we found no sign that a program had launched. No quantity per person has been proposed. It is closest to a universal basic service with one item in the bundle."),
 dict(name="Brookings: brakes, steers, buffers, shifts", who="Briggs, Brookings (2026)", link=L["brookings"], nearest="tiers", why="A useful way to sort responses into four kinds. It is a taxonomy with no quantities, and its authors do not present it as a plan."),
 dict(name="Transition insurance", who="Robert Litan, Brookings (2026)", link=L["litan"], nearest="pick", why=f"Wage insurance, training accounts and a hiring credit, costed at about {R('litan_cost_bn','num')} billion dollars a year at a sustained six percent unemployment. It is targeted insurance sized for an ordinary downturn. The wage bridge inside %%CD%% is the nearest thing we modeled."),
 dict(name="A shorter work week", who="Senator Sanders, S. 5384 (2026)", link=L["s5384"], nearest="none", why=f"Lowers the standard week to {R('sanders_32_hours','int')} hours with no loss of pay. It shares work, not income, and has no tax or transfer. It helps only while there are jobs to share."),
 dict(name="National AI Dividend Fund (United Kingdom)", who="Liam Byrne MP (2026)", link=L["byrne"], nearest="wealth_fund", why=f"A public fund of about {R('byrne_fund_bn_pounds','num')} billion pounds paying a one-off grant to each young adult. A backbench idea with no rates for the charges that feed it."),
 dict(name="A computing-power tax that runs a town's basic services", who="William Leung (2026), a preprint that has not been peer reviewed", link="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7828021", nearest="ubs", why="Data centers would pay their tax in computing power instead of money, and that power would run an automated supply chain for a compact town that provides basic housing, dining halls, preventive clinics and free transit. We have read only the abstract, which gives no tax rate, no cost and no number of people served, so there is nothing in it we can run. The nearest thing we tested is universal basic services."),
 dict(name="Automation dividend, wage insurance and a shorter week", who="Tanmay Bhardwaj (2026), a preprint that has not been peer reviewed", link="https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7818858", nearest="pick", why="An extra tax on the profits of highly automated firms, paid out as an equal sum per person, together with wage insurance for workers in the most exposed occupations, benefits that follow the worker, and a shorter week phased in only as measured productivity rises. A trigger would tighten or relax the policy as jobs are actually displaced, not as forecasts say. The author reads the evidence so far as reallocation, not collapse, and says that favors conditional, adjustable tools over an unconditional basic income. We have read only the abstract. It gives no rates or amounts, and says that the figures in the paper are stylized illustrations, not estimates. The nearest things we tested are %%CD%%, which joins an equal check to a wage bridge but pays for the check from broader taxes and for the bridge from general revenue and borrowing, and [the triggered tiers](plans/tiers.md), which step up as unemployment rises and, in our version, stay on once switched on. Neither has a shorter week or benefits that follow the worker."),
 dict(name="Government and party proposals in 2026", who="South Korea, California, the United Kingdom, the European Union, China", link=None, nearest="none", why="We found floated ideas (an AI national dividend in Korea, a study order in California, a digital levy for the European budget) and no enacted or numbered plan that pays households. Each is listed in GAPS.md with its source."),
]
SEARCHED = ["Job guarantee tied to AI", "Negative income tax as an AI response", "Robot, token and compute taxes (federal and state bills)", "Data dividends", "The Windfall Clause and any firm that adopted one", "Brookings papers of 2026 on AI and work",
            "Musk's universal high income", "The primary text of Bores's AI Dividend", "The primary text of Garman's universal basic capital", "Proposals by governments and parties in 2026 (United States, United Kingdom, European Union, South Korea, India, China, Ireland, Wales)",
            "Shorter work week", "Universal basic compute", "Baby bonds, Trump accounts and Alaska-style dividends framed around AI", "Wage insurance and AI adjustment assistance", "Worker ownership and sectoral bargaining framed around AI",
            "Anything else, including Yang's Freedom Dividend, Korinek and Stiglitz, and notes from the IMF and OECD", "Jacobs and Imas's full paper on SSRN, by seven routes", "Universal basic services and its costings; Bastani's book"]

# ------------------------------------------------------------------ site-data.json
def outcomes(pk, scale):
    o = S["outcomes"][pk][scale]
    if o is None: return {"not_applicable": S["matched_scale"]["sizing"][pk]["reason"]}
    out = {}
    for pace in PACES:
        base = f"site/outcomes/{pk}/{scale}/{pace}"; cell = {"world": pace, "variants_run": num(base + "/variants_run"), "classes": {}}
        for c, _ in CLASSES:
            cell["classes"][c] = {}
            for m in ("in_2035", "in_2040", "worst_year_2028_40"):
                k = f"{base}/classes/{c}/{m}"; src = get(k)
                cell["classes"][c][m] = dict(low=num(k + "/low"), high=num(k + "/high"), low_when=src["low_when"], high_when=src["high_when"])
                fk = f"{FLK}/outcomes/{pk}/{scale}/{pace}/{c}/{m}"     # what the range would feel like, in late-2026 dollars a year
                cell["classes"][c][m]["feels_like_dollars_a_year_2026"] = dict(low=num(fk + "/low"), high=num(fk + "/high"))
                if m == "in_2040" and "buys_at_low" in src:          # and what the income buys, shelf by shelf, at each end
                    cell["classes"][c][m]["what_it_buys_vs_2025"] = {end: {s: num(f"{k}/buys_at_{end}/{s}") for s in ("goods_and_services", "housing", "ranked")} for end in ("low", "high")}
                if m == "worst_year_2028_40": cell["classes"][c][m].update(low_year=num(k + "/low_year"), high_year=num(k + "/high_year"))
        cell["plan_level"] = {f: dict(low=num(f"{base}/plan/{f}/low"), high=num(f"{base}/plan/{f}/high"), low_when=get(f"{base}/plan/{f}/low_when"), high_when=get(f"{base}/plan/{f}/high_when")) for f in get(base + "/plan")}
        out[pace] = cell
    return out
def sizing(pk):
    z = S["matched_scale"]["sizing"][pk]; base = f"site/matched_scale/sizing/{pk}"
    return {k: (num(f"{base}/{k}", "DERIVED") if isinstance(v, (int, float)) and not isinstance(v, bool) else v) for k, v in z.items()}
def fizz(pk):
    base = f"site/fizzle_jobs_go_no_boom/{pk}"
    return dict(world="Jobs go on an early calendar and growth stays near trend",
                classes={c: dict(low=num(f"{base}/classes/{c}/worst_year_2028_40/low"), high=num(f"{base}/classes/{c}/worst_year_2028_40/high"), measure="worst year, 2028 to 2040, as a multiple of 2025 income") for c, _ in CLASSES},
                public_debt_over_national_income_2040=dict(low=num(f"{base}/plan/debt_over_GDP_2040/low"), high=num(f"{base}/plan/debt_over_GDP_2040/high")))
def gap(pk):
    out = {}
    for pace in PACES:
        b = f"site/outcomes/{pk}/own_scale/{pace}/plan"
        out[pace] = {f: dict(low=num(f"{b}/{f}/low"), high=num(f"{b}/{f}/high")) for f in ("gap_years_below_half_2028_40", "gap_years_below_quarter_2028_40", "jobs_start_to_go", "first_year_cheque_reaches_a_tenth_of_2025_median", "displaced_worker_worst_year_income_vs_2025")}
    return out
DATA = dict(
  meta=dict(generated_by="site/build_content.py from paper/results.json", marker_syntax="Inside any string, a figure is written as two opening square brackets, the displayed value, two vertical bars, the key in results.json, two vertical bars, the tag, and two closing square brackets.",
            tags=dict(READ="read in a saved primary source; the model checks the figure against the saved text on every build", DERIVED="computed by the model or by arithmetic on READ and ASSUMED inputs", ASSUMED="our choice, because no source gives a number"),
            unit=S["conventions"]["unit"], range_rule=S["conventions"]["range_rule"], variants=S["conventions"]["variants"], window=S["conventions"]["window"],
            honest_framing="Our choice is the best we can tell from a model with wide unknowns, and it is a judgment, not a result the test forces. It is a composite this review assembled, not any one person's published plan. Outcomes are ranges across named assumptions, never promises.",
            classes={c: dict(label=lab, definition=S["class_definitions"][c]) for c, lab in CLASSES},
            worlds={p: dict(label=S["pace_labels"][p], growth_2030_40=num(f"site/world_facts/{p}/growth_2030_40"), displaced_share_of_workforce_2035=num(f"site/world_facts/{p}/displaced_share_2035"),
                            displaced_share_of_workforce_2040=num(f"site/world_facts/{p}/displaced_share_2040"), wage_share_of_income_2040=num(f"site/world_facts/{p}/wage_share_of_income_2040"), output_cost_of_cap_2040=num(f"site/output_cost_of_cap/{p}")) for p in PACES},
            matched_scale=dict(rule="Each plan resized so that its universal payment to households is the same share of national income over 2032 to 2040 as Plan A pays in Plan A's own world, starting in 2032. The match is made in that one world and on that one payment; it does not equalize what plans cost in other worlds, and it does not count wage bridges or floors.", target=num("site/matched_scale/target_paid_to_households_share_of_GDP_2032_40"))),
  plans=[dict(id=p["id"], tier=p["tier"], name=p["name"], verdict_one_line=p["verdict"], what_it_is=p["what"], proposed_by=p["who"], what_it_pays_and_from_what=p["pays"], what_we_assumed_to_run_it=p["assumed"],
              outcomes=dict(own_scale=outcomes(p["id"], "own_scale"), matched_scale=outcomes(p["id"], "matched_scale")), matched_scale_sizing=sizing(p["id"]), gap_years=gap(p["id"]),
              what_must_happen_politically=p["politics"], what_threatens_it=p["threats"], if_growth_fizzles=dict(text=p["fizzle"], jobs_go_no_boom=fizz(p["id"])), safety=p["safety"],
              biggest_unknowns=p["unknowns"], what_would_change_our_mind=p["change_mind"], page="plans/" + slug_of(p["id"]) + ".md", full_name=p["cast"]["full"], short_name=p["cast"]["short"],
              cast=dict(by=p["cast"]["by"], who=p["cast"]["who_line"], when=p["cast"]["when"], where=[dict(title=t, link=u) for t, u in p["cast"]["where"]], proposes=p["cast"]["gist"])) for p in PLANS],
  names=NAMES, tier_labels=TIER,
  not_entered=[dict(name=x["name"], proposed_by=x["who"], link=x["link"], why_not_a_contender=x["why"], nearest_modeled_plan=x["nearest"]) for x in NOT_ENTERED],
  searched=SEARCHED)
DATA = fill_all(DATA)
json.dump(DATA, open(os.path.join(OUT, "site-data.json"), "w"), indent=1, ensure_ascii=False)

# ------------------------------------------------------------------ markdown
def table(pk, scale, metric):
    if S["outcomes"][pk][scale] is None: return "*Not resized.* " + S["matched_scale"]["sizing"][pk]["reason"] + "\n"
    rows = ["| Household | " + " | ".join(PACE_SHORT[p] for p in PACES) + " |", "|---|" + "---|" * len(PACES)]
    for c, lab in CLASSES: rows.append(f"| {lab} | " + " | ".join(rng(pk, scale, p, c, metric) for p in PACES) + " |")
    return "\n".join(rows) + "\n"
def drivers(pk, scale):
    if S["outcomes"][pk][scale] is None: return ""
    out = []
    for p in PACES:
        d = get(f"site/outcomes/{pk}/{scale}/{p}/classes/median_worker/in_2040")
        out.append(f"- **{PACE_SHORT[p]}.** Low end: {d['low_when']}. High end: {d['high_when']}.")
    return "\n".join(out) + "\n"
UNIT = "Each figure is a household's real income as a multiple of that same household's income in 2025. One means no change, two means double. For the middle adult and the two top groups, who are not the same people from year to year, it is that position's income against the same position in 2025. Each cell is a range: the lowest and the highest result across every version of the test we ran."
WORLDS_LINE = ("The five growth worlds are five assumptions about how fast AI changes the economy: little happens; fast growth; very fast growth, in which jobs go and the owners of scarce things take the gains; slow adoption, in which machines can do everything but firms take decades to switch; "
               "and explosive growth, a pace taken from the Plan A authors' projection for their own plan. The eight households, and the worlds, are described on [the home page](../home.md#five-futures-eight-households).")
PROPOSED_LABEL = {"pick": "What the design pays", "safety_pick": "What the design pays", "none": "What today's law pays"}
def split_pays(p):
    """Figures from our own runs do not belong under the author's name: cut the pays text where our runs begin."""
    if p["id"] in PROPOSED_LABEL: return p["pays"], ""
    for cut in (" In our runs", " In its own world", " In our rendering"):
        i = p["pays"].find(cut)
        if i > 0: return p["pays"][:i], " " + p["pays"][i + 1:]
    return p["pays"], ""
def cost_line(pk):
    f = lambda w, k, fm="pct": prng(pk, "own_scale", w, k, fm)
    return (f"Everything paid to households from 2028 to 2040 (the plan's own payments plus today's safety net and unemployment benefits) comes to {f('fast','all_payments_share_of_GDP_2028_40')} of national income in the fast world "
            f"and {f('explosive','all_payments_share_of_GDP_2028_40')} in the explosive one. Net of what the plan collects, its cost to the budget in its most expensive year is {f('fast','net_cost_to_the_budget_worst_year_share_of_GDP')} of national income "
            f"in the fast world and {f('explosive','net_cost_to_the_budget_worst_year_share_of_GDP')} in the explosive one, and public debt in 2040 is {f('fast','debt_over_GDP_2040','x')} times national income in the fast world. "
            "Each household's worst year along the way is charted below, beside the 2040 figures.")
def threat_lines(p):
    out = [f"- **{lab}.** {p['threats'][k]}" for lab, k in (("Evasion", "evasion"), ("Repeal", "repeal"), ("Capital flight", "capital_flight"), ("Smuggling", "smuggling"), ("Also", "other")) if not p["threats"][k].startswith("Not applicable")]
    return "\n".join(out)
def plan_page(p):
    pk = p["id"]; z = S["matched_scale"]["sizing"][pk]; c = p["cast"]
    who = "\n".join(f"- {w['who']}" + (f" ([source]({w['link']}))" if w["link"] else "") for w in p["who"])
    gaps = "\n".join(f"- **{PACE_SHORT[w]}.** Years below {P('GAP_HALF')} of 2025 income: {prng(pk,'own_scale',w,'gap_years_below_half_2028_40','int')}. Years below {P('GAP_QUARTER')}: {prng(pk,'own_scale',w,'gap_years_below_quarter_2028_40','int')}." for w in PACES)
    target = N('site/matched_scale/target_paid_to_households_share_of_GDP_2032_40','pct')
    why = ("A bigger plan pays more, whatever its design. So we also ran most plans at one common size: resized so that the plan pays households the same share of national income "
           f"as Plan A pays in the explosive growth world in our model, {target} over 2032 to 2040. The match is made on that payment, in that world. It is not a match of total cost.")
    if z.get("resized"):
        ms = why + f" For this plan that means setting its size (the {z['parameter']}) to {N(f'site/matched_scale/sizing/{pk}/value_needed','pct')}, starting in 2032."
        if z.get("feasible") is False: ms += " Even at the maximum it falls short, so the resized figures below are the maximum."
        if z.get("reason"): ms += " " + z["reason"]
    else: ms = why + " " + z["reason"]
    return f"""# {p['name']}

- **Proposed by.** {c['by']}
- **Who that is.** {c['who_line']}
- **When.** {c['when']}
- **Where to read it.** {where_md(c)}
- **What it proposes.** {p['what']}

*{TIER[p['tier']]}.* {p['verdict']}
{WHY_PICK_PARA if pk == 'pick' else ''}
## Sources, and plans like it

{who}

## What it pays, and from what

**{PROPOSED_LABEL.get(pk, 'What the author proposed')}.** {split_pays(p)[0]}

**What we assumed to run it.** {p['assumed']}{split_pays(p)[1]}

**What it costs in our runs.** {cost_line(pk)}

{p.get('extra', '')}

## What it looks like for eight households, in five growth worlds

{UNIT} {WORLDS_LINE}

### As we ran it, in 2040

{table(pk, 'own_scale', 'in_2040')}
### As we ran it, the worst year between 2028 and 2040

{table(pk, 'own_scale', 'worst_year_2028_40')}
What sets the ends of the range for the middle adult:

{drivers(pk, 'own_scale')}
### Resized to pay what Plan A pays, in 2040

{ms}

{table(pk, 'matched_scale', 'in_2040')}
### In the slow-adoption world, to 2060

{slow_plan_table(pk)}
{buys_section(pk)}
## The gap years

This section follows one more example, a mid-wage worker who loses the job: someone who earned a middling wage in 2025, loses the job to a machine the year job losses begin, looks for work for two years and then, in our model, moves into the work that remains at a quarter less than their old job would now pay, unless the plan pays more. This is not the middle adult of the charts above, who is whoever sits at the middle of all incomes that year. We count the years between 2028 and 2040 in which the mid-wage worker who loses the job lives on less than a set share of the 2025 wage.

{gaps}

## What has to happen politically

- **Law.** {p['politics']['law']}
- **Treaty.** {p['politics']['treaty']}
- **Court risk.** {p['politics']['court']}

## What threatens it

{threat_lines(p)}

## If growth fizzles

{p['fizzle']}

Worst year for each household if jobs go and the boom does not come:

| Household | Worst year, 2028 to 2040 |
|---|---|
""" + "\n".join(f"| {lab} | {frng(pk, c_)} |" for c_, lab in CLASSES) + f"""

## Safety

Safety, on this site, means lowering the chance that AI systems slip out of human control.

- **What it does.** {p['safety']['does']}
- **What it does not do.** {p['safety']['does_not']}
- **Note.** {p['safety']['note']}

## Biggest unknowns

""" + "\n".join(f"- {u}" for u in p["unknowns"]) + """

## What would change our mind

""" + "\n".join(f"- {u}" for u in p["change_mind"]) + """

*Tell us what we got wrong: %%FEEDBACK_CHANNEL%%.*
"""
for p in PLANS: emit(os.path.join("plans", slug_of(p["id"]) + ".md"), plan_page(p))
for f in os.listdir(os.path.join(OUT, "plans")):   # a plan taken off the list must not leave its page behind
    if f.endswith(".md") and f[:-3] not in {slug_of(p["id"]) for p in PLANS}: os.remove(os.path.join(OUT, "plans", f))

BY = {p["id"]: p for p in PLANS}
def line(pk): return f"- **[{BY[pk]['name']}](plans/{slug_of(pk)}.md).** {BY[pk]['verdict']}"
def cast_md():
    out = []
    for fid, f in CFG["families"].items():
        out.append(f"### {f['label']}\n\n*{f['what']}*\n")
        for pid in f["plans"]:
            p = BY[pid]; c = p["cast"]
            out.append(f"**[{p['name']}](plans/{slug_of(pid)}.md).** Proposed by: {c['by']} {c['who_line']} When: {c['when']} Where to read it: {where_md(c)}. What it proposes: {c['gist']}\n")
    return "\n".join(out)
WF = "site/world_facts"
def world_line(p, extra=""):
    return f"Growth of about {N(WF+'/'+p+'/growth_2030_40','pct')} a year from 2030 to 2040. By 2040 about {N(WF+'/'+p+'/displaced_share_2040','pct')} of today's workforce has been displaced.{extra}"
# The count of published plans tested, derived from the plan list (every plan page except our two composites and "no plan"), spelled out
# because the verifier allows no untraced digit on this page.  Cross-checked against the families in site.config.json.
_OURS = {"pick", "safety_pick", "none"}
_TESTED = [p["id"] for p in PLANS if p["id"] not in _OURS]
assert sorted(_TESTED) == sorted(pid for f in CFG["families"].values() for pid in f["plans"] if pid not in _OURS), "plan list and families disagree"
_NUMW = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
N_TESTED_WORD = _NUMW[len(_TESTED)]
HOME = f"""# %%SITE_NAME%%

*%%BYLINE%%*

## The question

If AI starts doing the work people are paid for, how do people keep an income?

It could happen slowly or fast. It could reach a few kinds of work or most of them. Either way the question is the same, because most households live on a paycheck, and a paycheck depends on someone needing your work. This site looks at what would happen to that income, and at what each published plan to protect it would do, for people in very different positions: a 22-year-old starting out, a worker in mid-career, a well-paid professional, a retiree, someone with no savings, and the very wealthy.

{BETTER}
## Why ask now

Because the people building AI say it is coming. Sam Altman, who runs OpenAI, wrote in 2021: "Software that can think and learn will do more and more of the work that people now do. Even more power will shift from labor to capital." ([source]({L['altman']})) Anthropic, another of the leading AI companies, wrote in June 2026 that "evidence from the US already suggests that entry-level workers in occupations most exposed to AI have seen weaker employment growth in recent years," and that economists' forecasts run "from modest productivity-driven growth to scenarios where economic output doubles but wages collapse." ([source]({L['anthropic_epf']}))

Nobody knows how fast it goes, or how far. The same people say that too. Two economists at Google DeepMind, Julian Jacobs and Alex Imas, call the economic effects "very uncertain" and allow that the gains and the disruption "could fail to materialize as expected." ([source]({L['deepmind_essay']})) OpenAI writes: "No one knows exactly how this transition will unfold." ([source]({L['openai_paper']})) And Anthropic: "We cannot know today which scenario will unfold, but we believe this uncertainty warrants preparation."

We take that last sentence as our starting point. Nothing on this site is a forecast. We do not say that AI will take most jobs, or when. We test every plan at five different speeds, from a future where little changes to one where the economy grows faster than it ever has, and we put no odds on any of them.

## What has been proposed

Quite a lot. Two AI companies, OpenAI and Anthropic, have each published a policy paper, and two economists who work at a third, Google DeepMind, have written one in their own names. Senator Bernie Sanders has introduced a bill. Senators Brian Schatz, Mark Kelly and Ron Wyden have bills to support workers who lose their jobs (we did not test those as plans, but we borrowed from them), and Representative Ayanna Pressley has put a resolution before the House. Sam Altman wrote an essay under his own name. A research group called the AI Futures Project drew up a plan built around an international treaty, and Jeremy L. Amadé Hill Edwards and Lars Doucet have proposed a version of it, Plan G, that also taxes land and natural resources. Mark Garman, a finance professor at Berkeley, has added an answer. So have a research institute at University College London and Aaron Bastani, the author of a political manifesto.

They do not agree. Some would tax the owners of capital and send everyone a check. Some would give every citizen shares. Some would guarantee a job, or provide housing and transportation free. One would slow the machines down. We found {N_TESTED_WORD} with enough detail to test. For a few of them we had to supply numbers their authors left out, and we say where. Each one is introduced [below](#meet-the-plans-and-the-people), with who wrote it and what it says, before we say anything about how it did.

## What this site does

It runs every one of those plans through the same model of the economy and holds each to the same standard. For each plan it shows who gains and who loses, across eight kinds of household and five possible futures. It says which design we would choose, and keeps that choice apart from what the test itself shows. And it says what a test like this cannot tell you.

One thing to know before you read on. The design we would choose is not any one person's published plan. It is a composite that this review assembled from parts of several published plans, and for lack of a better name we call it %%CD_FULL%%. Under it, what capital earns is taxed at one moderate rate and what land and natural resources earn at a higher one, the money goes to every adult in equal checks, and people who lose their jobs are paid part of the wage they lost. That last payment is the wage bridge. We say [further down](#whose-idea-is-it) where each part comes from. The published plan closest to it is Altman's American Equity Fund. The test does not clearly separate the two, and we show them side by side.

## Who did the work, and how much to trust it

AI agents did the work. They built the model, ran it and wrote these pages, with a person directing them. All of them were copies of Claude, an AI model made by Anthropic, which is one of the companies whose proposals are reviewed here. Other copies of Claude, told to act as hostile referees, attacked the results four times. Then an AI model from a different company, OpenAI, which is also reviewed here, read the whole site and judged that it was not fit to send to the plans' authors as a ranking. This version answers that review. Many claims did not survive these rounds, and every correction is listed on the page called [what we got wrong](what-we-got-wrong.md). No economist outside this project has reviewed any of it yet.

So treat this as a careful first attempt that shows its work, not as settled economics. Every number on these pages comes out of one build of the model, which runs every plan many times over, and a checking program stops the site from being built if any page disagrees with that run. Where a figure comes from a published source, we say so, and where it is our own assumption, we say that too. The methods are on the page called [how we tested](how-we-tested.md). %%CODE_HOME%%

## How to read this site

Start with the plans and the people behind them. Then come two short explanations you will need for every chart: the five futures we tested and the eight household examples we use. After that, the findings: the design we would choose and what the test does and does not show about it, the same design with a cap on AI added (a cap is aimed at the risk that AI systems slip out of human control), the close alternatives, and every plan side by side. Each plan has its own page, and every plan page has the same sections in the same order. The site ends with what we do not know and what we got wrong.

Three habits to know about. We report what happens to a household as a multiple of its own income in 2025: one means no change, two means double, a half means half. We give ranges, not single numbers, because the answer depends on things nobody knows. And where you see a dollar figure for what a plan would pay, it is either the proposer's own claim or an assumption we have labeled as ours. It is never our prediction of what anyone would get.

## Words we use

- **Capital income.** What ownership earns, as opposed to what work earns: profits, rents, interest and the earnings of machines.
- **Rent of land and natural resources.** What an owner earns from owning a site, or a deposit of oil, gas or minerals, apart from anything built or done there.
- **National income.** Everything the country earns in a year.
- **Levy.** Any compulsory charge set by law. A tax is a levy paid in money. Some plans here collect shares in companies instead of money, and for those we say levy.
- **Cap.** A limit, agreed between countries, on how many new AI chips and robots may be built each year.
- **Permit.** The right to build one of those chips or robots under a cap. Governments would sell permits at auction.
- **Wage bridge.** A payment to someone who has lost a job, replacing part of the wage they lost. We sometimes shorten it to "the bridge."
- **Displaced.** Out of a job because a machine now does it. In our model a displaced worker looks for work for two years, then moves into the work that remains at a quarter less than their old job would now pay, unless a plan pays more. Where that work pays almost nothing, as in the very fast world, that is harsh, and we say so where it matters.
- **Growth world.** One of the five futures we tested. They are described [below](#five-futures-eight-households).
- **Published plan.** A proposal that someone has put their name to in public. %%Cd%% is not one.

## Meet the plans and the people

Here is every plan we tested: who proposed it, when, where you can read it, and what it says. No judgments yet. The plans fall into six families, and each family keeps one color and one mark everywhere on this site.

{cast_md()}
## Five futures, eight households

Every chart on this site uses the same five futures and the same eight households. Here they are, once.

**Five futures.** We call them growth worlds. They differ in how fast the economy grows and in how many people lose their jobs to AI. We do not say which is likely.

- **Little happens.** {world_line('little_happens')} This is close to the economy we have now.
- **Fast.** {world_line('fast')}
- **Very fast.** {world_line('very_fast')} Machines take the jobs, but land, energy and materials stay scarce and hold the boom back, and most of the gains go to whoever owns them.
- **Explosive.** {world_line('explosive')} As many jobs go as in the very fast world, and the economy grows far faster. We took this world from the Plan A authors' own growth model. They project output growing roughly {R('planA_growth_2032_37')} a year from 2032 to 2037 if their treaty is in force and its cap is holding the build of machines down. That is their projection for their own plan, which they call a recommendation and not a prediction. Most plans here have no cap, and without one our version of their model grows faster still in those years: about {N('site/world_growth_windows/explosive/growth_2032_37','pct0')} a year, against {N('site/world_growth_windows/explosive_under_the_cap/growth_2032_37','pct0')} with the cap. Nothing like either has ever happened.
{R7_HOME_WORLD}

We also ran one hard case by itself: people lose their jobs as early as they do in the very fast world, and the boom never comes. The people who lose their jobs take their wages with them. Those still working are paid about what they would be if little happened. We assume output stays the same. Running the machines that do the lost jobs' work costs money: we assume {N('comparison/stress_world_check/running_cost/share_of_saved_wages', 'pct', 'ASSUMED')} of what those jobs earned is spent on computing, power and upkeep, and goes to the firms that sell them and to the owners of energy and land (we assume those firms hire no one new). The rest goes to the companies that replaced the workers with machines, and through them to whoever owns shares in those companies. The share of income paid as wages falls from {N('comparison/stress_world_check/wage_share/2025', 'pct')} today to {N('comparison/stress_world_check/wage_share/2040', 'pct')} by 2040. It appears on every plan's page under "If growth fizzles."

**Eight households.** Each is an example we made up, not a real person, and six of the eight are single adults. We did not follow real households over time.

- **A 22-year-old who loses a first job.** The job paid {N('site/baseline_2025/entry_wage','usd','ASSUMED')}. A net worth of about {N(AMX + '/scf_median_net_worth/entry_worker','usd','READ')}, mostly a car and some cash, which is typical at that age and pay. Loses the job in the year job losses reach two percent of the workforce, looks for work for two years, then moves into the work that remains at a quarter less than their old job would now pay.
- **The middle adult.** Line up every adult in the country by income in a given year; this is the one at the exact middle. The model's population contains people still working and people who have lost their jobs, each group with its own wages, benefits and savings income, and the middle is found after working out every group's taxes and benefits. It is whoever is in the middle that year, not one person followed over time, and it is an adult, not a household.
- **An adult with no assets.** No job and no savings, living on today's safety net, which we value at {N('site/baseline_2025/no_assets_income','usd','ASSUMED')} a year in 2025 and which rises with the prices of goods, services and housing.
- **A professional who loses the job.** Earned {N('site/baseline_2025/professional_wage','usd','ASSUMED')} in 2025, is in their forties, loses the job in the year job losses reach two percent of the workforce and, two years later, moves into the work that remains on the same terms. Owns what is typical for someone that age on that pay: a median net worth of {N(AMX + '/scf_median_net_worth/displaced_professional','usd','READ')}, mostly retirement accounts and a home, plus some rental property and cash. Those keep earning after the job is gone.
- **A retiree with modest savings.** Lives on Social Security, which keeps up with prices as the law requires, and owns what is typical for a retiree on that income: mostly a home, and a little savings.
- **The top 1 percent.** The average adult in that group in that year. The group's members change; it is not today's top 1 percent followed forward. Measured against what the top 1 percent buy, of which two fifths are things whose price rises with everyone's income.
- **The top 0.1 percent.** The same, for that smaller group.
{R7_HOME_HOUSEHOLD}

**What the households own.** The savings of the 22-year-old, the professional and the retiree are what the Federal Reserve's 2025 Survey of Consumer Finances finds for people like them ([source](https://www.federalreserve.gov/econres/scfindex.htm)). We count a home people live in as earning an income: the rent they would otherwise pay for it. That is how the national accounts treat a home. It is not cash, and in the model it moves with the price of ordinary housing, the same price the household pays for housing in its own budget, so a house shields its owner from dearer housing and adds nothing beyond that. Company shares and funds earn what companies earn, and cash earns a little interest.

Two of these, the 22-year-old and the professional, are the people a plan has to catch. They lose their jobs in the year job losses first reach two percent of the workforce, which is {loss_year('very_fast')} in the very fast and explosive worlds and {loss_year('fast')} in the fast world. If little happens, job losses never reach that level, and we have them lose their jobs in {loss_year('little_happens')} anyway, as the unlucky few. For two years they look for work and get what today's law gives (a small unemployment benefit, and beneath it a safety net worth {N('site/baseline_2025/no_assets_income','usd','ASSUMED')} a year) unless the plan being tested pays more. Today's safety net fills income up to that level; it is not paid on top of a plan's payment. Then they move into the work that remains, at a quarter less than their old job would now pay (our assumption, set from a study of laid-off workers), unless what the plan pays people who lost work is more ([what the work that remains pays](how-we-tested.md#what-the-work-that-remains-pays)). Where little happens and in the fast world, that brings them back to about today's income or above: with no plan, the professional ends 2040 on about {N('site/outcomes/none/own_scale/little_happens/classes/displaced_professional/in_2040/low')} of 2025 income if little happens and {rng('none','own_scale','fast','displaced_professional')} in the fast world. In the very fast world work pays almost nothing, so the 22-year-old ends up on the safety net, and the same savings leave the professional at {rng('none','own_scale','very_fast','displaced_professional')} of 2025 income with no plan at all, far below the old salary. As the economy booms, the things machines cannot make more of, housing above all, get more expensive. Today's safety net and Social Security keep up with the prices of goods, services and housing: in the model, as Social Security does by law, they rise each year with those prices and are never cut when prices fall. They do not keep up with the things everyone competes for, like the house in the good school district, whose price follows average income. So where average income soars, an adult on the safety net falls behind: by 2040, with no plan, the safety net buys {N('site/outcomes/none/own_scale/very_fast/classes/no_assets/in_2040/low')} of today's standard of living in the very fast world and {N('site/outcomes/none/own_scale/explosive/classes/no_assets/in_2040/low')} in the explosive one.

{RANK}
## {H_PICK}

**A moderate tax on what capital earns and a higher tax on what land and natural resources earn, both paid to every adult in equal checks, with a wage bridge that shrinks as the check grows.**

In a sentence: a fixed share of what capital, land and natural resources earn goes to every adult, equally, starting before the jobs go, whoever ends up owning what AI makes valuable.

**Whose idea is it?** Not any one person's. Nobody has published this design as a plan. We assembled it from parts that have been published, which is why we call it %%CD%%. The closest published description of its main part, a tax on capital income paid out as equal checks that rise with that income, is in a 2026 survey by three economists, Jakub Growiec, Klaus Prettner and Maciej Szkróbka ([source](https://arxiv.org/abs/2609.14750)). They find that only policies aimed at who owns capital, or at what it earns, still work when machines do nearly all the work, and name this as one of them; they give no rate, and they note that giving people ownership directly is the only policy they review that changes who owns capital, not just who gets the income. Anton Korinek and Lee Lockwood, two economists who study the same problem ([source](https://www.nber.org/papers/w34873)), would time it differently from this design: while AI is displacing workers they would rely mainly on taxes on spending, and tax AI capital directly only later. Taxing capital income from the start, as this design does, departs from their advice. The equal payment to every adult is also in Altman's American Equity Fund ([source]({L['altman']})). The tax on land and resource rents comes from two published sources: Altman's fund, which charges landowners a share of the value of their land every year, and Plan G, by Jeremy L. Amadé Hill Edwards and Lars Doucet ([source]({L['planG']})), which argues that a dividend in an economy run by machines needs a tax on land and natural resources beside it. The wage bridge borrows from three Senate bills of 2026 (from Schatz and Booker, from Kelly, and from Wyden, Bennet, Schumer and Warren) and from the wage insurance in Anthropic's Economic Policy Framework, though ours is built differently from all of them. Putting the parts together was our doing. So were the two tax rates, the start date and the size of the bridge.

**The closest published plan.** Altman's American Equity Fund. It collects shares and a charge on land where %%CD%% collects a tax on capital income and a tax on land and resource rents, and like %%CD%% it pays every adult equally. It has no wage bridge. Read [the full review of Altman's fund](plans/altman.md).

**What the test shows.** We ran the two designs against each other run by run: the same growth world, the same year, the same household, the same assumptions on both sides. Three things come out. First, people who lose their jobs usually do better under %%CD%% in their worst year, often about twice as well, and the reason is the wage bridge, which Altman's fund does not have. That holds in every paired run in the very fast and explosive worlds and where jobs go with no boom. The exceptions are runs in the two slower worlds in which a later Congress cuts the bridge and leaves handed-out shares alone. By 2040, once they are back at work, the order changes for the two who lose a job: the professional with typical savings is behind under %%CD%% where little happens and in the fast world, because its taxes fall on what they own, and ahead in some paired runs and behind in others in the very fast and explosive worlds; the 22-year-old is ahead in every paired run in the very fast world, and ahead in some and behind in others in the other three (we come back to this below). Second, through 2035 the adult in the middle is ahead under %%CD%% in every paired run in each of the four worlds that end in 2040, by a modest margin in the two slower ones and by much more in the two faster ones. It starts at its full rates, and a share fund builds up slowly. Third, by 2040 the order is mixed in all four: in the very fast world the middle adult under %%CD%% ends 2040 at {pr('own_scale','very_fast','median_worker','in_2040')} times the figure under Altman's fund. Without its tax on land, %%CD%% is behind Altman's fund in the very fast world by 2040 in every paired run; the land part is what closes the gap, and it is explained [below](#land-and-natural-resources). The tables are [further down](#the-two-designs-run-by-run).

**What the test does not show.** It does not show that a tax and a check beat a share fund. When we give Altman's fund the same wage bridge, most of the gap closes: in the hard case where jobs go and no boom comes, the 22-year-old's worst year under %%CD%% is {pr('own_scale_altman_given_the_same_wage_bridge', FIZ, 'entry_worker', 'worst_year_2028_40')} times the figure under Altman's fund with the bridge, which is to say about the same. What the test supports is narrower than a ranking: a payment to every adult that rises with what capital, land and natural resources earn, plus a wage bridge for people who lose their jobs. It does not settle whether the payment is better collected as taxes or as shares. Resized to pay the same, Altman's fund is ahead in the very fast world, and over the longer horizon of the slow-adoption world it tends to pull ahead after 2040.

**The rule we used to choose.** A choice needs a rule, and this is ours, written down after the fact. We asked three questions in this order. Does the design protect people who lose their jobs in their worst year, including when jobs go and no boom comes? Does it pay from the start, before the jobs go? Where does the adult in the middle end up in 2040? %%Cd%% wins the first in most runs, as the published designs stand, and the second. On the third the two are mixed in every world we ran to 2040, and Altman's fund tends to be ahead once the horizon runs past 2040. Resized to pay the same, his fund is ahead in the very fast world. A reader who cares most about the long run has reason to prefer Altman's fund. Between %%CD%% and Altman's fund with a wage bridge added, the test gives us no good reason to choose. One reason from outside the model favors the tax version, and it is a weak one. Altman's fund raises two questions a court would have to settle (whether the government may take shares without paying for them, and whether it may tax land directly). With its tax on land, %%CD%% raises the second question too. What separates them is that %%CD%% takes no shares, and that its tax on land could be dropped, or left to the states, without touching the rest. We are not lawyers. This is our judgment, not a result of the test, and it is a close call.

This is the best we can tell from a model with wide unknowns. It is a finding about structure, not a promise of any sum.

**Who it does not rescue.** Two rows of the table below need care. They are people who lose their jobs in the first wave. The 22-year-old has almost no savings; the professional has a typical professional's savings, which keep earning but replace only part of the old salary. Where work still pays they recover even with no plan: in the fast growth world, where about {N('site/world_facts/fast/displaced_share_2040','pct')} of the workforce is displaced by 2040, they move into the work that remains, and with no plan the 22-year-old ends 2040 at {rng('none','own_scale','fast','entry_worker')} of today's income and the professional at {rng('none','own_scale','fast','displaced_professional')} ({rng('pick','own_scale','fast','entry_worker')} and {rng('pick','own_scale','fast','displaced_professional')} under %%CD%%). In the very fast world work pays almost nothing, and what they have is what they own and what the plan pays. There, under %%CD%% as we ran it, the professional who earned {N('site/baseline_2025/professional_wage','usd','ASSUMED')} ends 2040 at {rng('pick','own_scale','very_fast','displaced_professional')} of today's income, below today in every run, and the 22-year-old at {rng('pick','own_scale','very_fast','entry_worker')}. That is the model's honest answer, not a slip. The bridge we ran replaces {P('BRIDGE_RHO')} of a lost wage, counted only up to {P('BRIDGE_CAP','usd')}, less the check; and at the low end a later Congress cuts check and bridge to a third the year after jobs start to go. A larger bridge, at {P('BRIDGE_ALT_RHO')} with no upper limit on the wage, lifts that professional to {brng('larger_bridge_no_cap','very_fast','displaced_professional')}, still below today. It also costs more: if jobs go without a boom, public debt in 2040 is {bdebt('larger_bridge_no_cap')} times national income, against {fdebt('pick')} with our bridge and {N('site/fizzle_jobs_go_no_boom/none/plan/debt_over_GDP_2040/high')} with no plan. We do not know the right bridge.

**Who pays for it.** A professional with typical savings pays for part of this design. In the very fast world, with no plan, their savings and their house leave them at {rng('none','own_scale','very_fast','displaced_professional')} of 2025 income by 2040. Under %%CD%% they end at {rng('pick','own_scale','very_fast','displaced_professional')}: its taxes on what capital and land earn fall on their savings and their house, and by 2040 the check makes up that loss and often more. Where it costs them is the fast world, {rng('pick','own_scale','fast','displaced_professional')} against {rng('none','own_scale','fast','displaced_professional')} with no plan. In the very fast world, under Altman's fund, they end at {rng('altman','own_scale','very_fast','displaced_professional')}. For this household, by 2040 in the very fast world, income under %%CD%% is {pr('own_scale','very_fast','displaced_professional','in_2040')} times the figure under Altman's fund. In their worst year %%CD%% is still ahead, because of the bridge. We think a reader who owns a house and retirement savings should know this.

What it looks like in 2040, as a multiple of each household's income today, with the tax on capital income at {P('PICK_RATE')} and the tax on land and resource rents at {N('site/parameters/LAND_PART_RATE', 'pct', 'ASSUMED')}, both from {P('PICK_START','int')}:

{table('pick', 'own_scale', 'in_2040')}
For comparison, with no plan:

{table('none', 'own_scale', 'in_2040')}
These are ranges, and wide ones. At the low end a later Congress cuts the check and the bridge to a third while keeping the tax, and a large share of the tax escapes. At the high end the program holds and nothing escapes. The [full page](plans/{slug_of('pick')}.md) also shows each household's worst year along the way, what the tax is and is not, and the government's books year by year. For people who lose a job, the worst year matters more than where they end up in 2040.

{R7_HOME_FINDINGS}
{R8_HOME_LAND}
### The two designs, run by run

Each figure is income under %%CD%% divided by income under Altman's fund, in the same run. Above one, %%CD%% is ahead; below one, Altman's fund is. Each cell is the lowest and highest ratio across every paired run. Where a later Congress turns against the programs, Altman's fund is run three ways: handed-out shares left alone, new grants stopped, or what the shares pay taxed back as hard as a check is cut.

The middle adult:

{paired_table('own_scale', 'median_worker')}
The 22-year-old who loses a first job:

{paired_table('own_scale', 'entry_worker')}
The 22-year-old again, with the same wage bridge added to Altman's fund:

{paired_table('own_scale_altman_given_the_same_wage_bridge', 'entry_worker')}
And the middle adult when both designs are resized to pay what Plan A pays, starting in 2032:

{paired_table('matched_scale', 'median_worker', False)}
On that last table: resized, both start later and at a lower rate, and Altman's fund is ahead of %%CD%% in the very fast world by a wide margin (the middle adult ends 2040 at {rng('pick','matched_scale','very_fast','median_worker')} times today's income under %%CD%% and {rng('altman','matched_scale','very_fast','median_worker')} under Altman's fund). The two are matched in the explosive world only. In the very fast world most of the gains go to owners of land, energy and materials; Altman's stake keeps growing every year, while the two taxes in %%CD%%, at their resized rates, take a fixed, smaller share.

**What has to happen.** An act of Congress for the tax on capital income, the check and the bridge. No treaty. The tax on land needs more: a federal tax on the value of land runs into the Constitution's rule on direct taxes, and the routes around that rule are set out on [the design's own page](plans/{slug_of('pick')}.md#the-land-and-resource-part). It is the main open legal risk in the design.

**What threatens it.** Exemptions written in by Congress. Income booked abroad. Repeal. Neither this tax nor any other on this list collects itself: on our reading of the evidence a tax at this rate loses between {N('site/leakage_used/none/low/0.25','pct')} and {N('site/leakage_used/none/high/0.25','pct')} of what it is owed to avoidance, exemptions and income moved abroad. The tax on land and resource rents loses less in our runs, because land cannot move, but it can be valued too low or exempted, and a court could strike it down.

**If growth fizzles.** If little happens it is a modest transfer. The hard case is jobs going without a boom. Then the bridge carries people through the first years after they lose their jobs, and the check, which grows as the companies that replaced them earn more, carries the later ones: a mid-wage worker who loses the job lives on about {N('site/fizzle_jobs_go_no_boom/pick/plan/displaced_worker_worst_year_income_vs_2025/low')} of the old income in the worst year, and public debt in 2040 reaches {fdebt('pick')} times national income, against {N('site/fizzle_jobs_go_no_boom/none/plan/debt_over_GDP_2040/high')} with no plan. The bridge is paid for by borrowing, and we model no tax to pay that debt down.

**What it says about safety.** Nothing. It does not slow the machines.

## {H_CAP}

**%%Cd%%, plus an international cap on new AI chips and robots, with the permits auctioned and the money added to the same check.**

A cap is aimed at one risk: that AI systems slip out of human control. Two designs on this site include one, Plan A (AI Futures Project), whose idea it is, and this one. We do not rank either on safety, because nobody, including us, has an estimate of how much safety a cap adds. The only figures we found are the Plan A authors' own. One of them, Eli Lifland, puts the chance of avoiding an AI takeover {ODDS}. Those figures are for their whole plan, attempted in full, which is far more than a cap. They are not estimates for a cap by itself or for this design. We did not model it, and we know of nobody outside their group who has checked it.

What we can show is the cost. In our model the cap lowers output in 2040 by {CAP_COST} in the explosive growth world, and by {N('site/output_cost_of_cap/fast','pct')} in the fast one. The first figure is very large, and it rests on a guess about how fast machines would multiply with no cap. Output is not the same thing as household income, but a loss on that scale is not a small matter and we no longer describe it as one. The cap also needs a treaty that its own authors give a {HAPPENS} chance of happening. Whether the cap is worth its cost depends on a safety gain that nobody has measured. [Full page](plans/{slug_of('safety_pick')}.md).

## Every plan, side by side

**Close alternatives**

{line('planA')}
{line('altman')}
{line('citizens_equity')}

**Also tested**

{line('sanders')}
{line('wealth_fund')}
{line('openai_gift')}
{line('tiers')}
{line('ubs')}
{line('falc')}
{line('nit')}
{line('job_guarantee')}

**The baseline**

{line('none')}

**Looked at and not tested.** The Windfall Clause, data dividends, robot and token taxes, universal basic compute, Musk's universal high income and several others either pay something other than households or give no numbers to run. Each gets a paragraph and a source in [how we tested](how-we-tested.md).

## What we do not know

- **Whether a cap buys safety, and how much.** We never modeled it, and we found no estimate for a cap by itself. Everything in %%CC%% hangs on it.
- **Whether a tax and a check, or a fund of shares, is the better way to pay everyone.** With the same wage bridge on both, our test does not separate them.
- **Whether a federal tax on land value can be made lawful, and how much rent it would really collect.** No lawyer has looked at the first for us. The second has only a rough range.
- **Who really bears a tax on capital income.** We assume its owners do.
- **How much escapes the tax.** Every estimate we used of how much tax goes uncollected is an assumption drawn from older taxes. None has been measured for an AI economy.
- **How fast things go.** We do not say how likely each growth world is. %%Cd%% pays something in every one of them. It is not the best in each, and it does not make every household whole in any of them.
- **How much taxing machines slows the building of them.**
- **Whether a dollar of free services is worth a dollar of income.**
- **What the right wage bridge is.** How much of a lost wage, up to what wage, for how long. Ours is an assumption, and the outcomes for people who lose their jobs turn on it.

If you can settle any of these, or think we got something wrong, tell us: %%FEEDBACK_CHANNEL%%. Name the page and the figure you mean. How to check our numbers is on the page [for experts](for-experts.md).
"""
emit("home.md", HOME)


WF = "site/world_facts"
HOW = f"""# How we tested

{HOW_RANK}
## One standard for every plan

A plan, for us, is a rule that collects money from some pool and pays it to people. We wrote each proposal down in those terms, using its authors' own words and numbers where they give them. Where they give none, we said so and chose a number ourselves, marked as ours.

Every figure on this site carries one of three tags. **READ** means we read it in a saved copy of the source, and the model checks it against that copy every time it is rebuilt. **DERIVED** means the model computed it. **ASSUMED** means it is our choice.

## Five worlds

We do not know how fast AI will change the economy, so we ran five cases.

- **Little happens.** Growth of about {N(WF+'/little_happens/growth_2030_40','pct')} a year from 2030 to 2040. By 2040 about {N(WF+'/little_happens/displaced_share_2040','pct')} of today's workforce has been displaced.
- **Fast.** Growth of about {N(WF+'/fast/growth_2030_40','pct')} a year. About {N(WF+'/fast/displaced_share_2040','pct')} displaced by 2040.
- **Very fast.** Growth of about {N(WF+'/very_fast/growth_2030_40','pct')} a year. Jobs go on the Plan A authors' calendar, {N(WF+'/very_fast/displaced_share_2040','pct')} of the workforce by 2040, but machines substitute for other things only as easily as decades of measurement say. The gains go to whoever owns what is still scarce: land, energy, materials.
- **Explosive.** About {N(WF+'/explosive/growth_2030_40','pct')} a year from 2030 to 2040, with no cap on machines. The world is built on the Plan A authors' growth model. Their own figure, roughly {R('planA_growth_2032_37')} a year from 2032 to 2037, is for their plan with its cap in force; under the cap our version gives {N('site/world_growth_windows/explosive_under_the_cap/growth_2032_37','pct0')} for those years, and without it {N('site/world_growth_windows/explosive/growth_2032_37','pct0')}. They present it as what would follow from their plan, not as a forecast of what will happen.
{R7_HOW_WORLD}

We do not put odds on these. A plan that only works in one of them is a bet.

Two different figures for the very fast world appear on this site, and both are right. Its growth averages about {N('site/world_growth_windows/very_fast/growth_2032_37','pct0')} a year over 2032 to 2037, the window it was built on (measured from the start of 2032 to the start of 2037, which is the five yearly figures for 2032 through 2036 in the table below), and about {N('site/world_growth_windows/very_fast/growth_2030_40','pct0')} a year over 2030 to 2040, the window we quote for every world. Where each world comes from: little happens is trend growth plus the {R('cowen_ai_growth_boost_points','num')} of a percentage point a year that the economist Tyler Cowen has suggested AI will add, which he calls "very much a guess" ([source](https://marginalrevolution.com/marginalrevolution/2025/02/why-i-think-ai-take-off-is-relatively-slow.html)); fast is a pace we chose to sit between the others; very fast is the Plan A authors' own model with one setting changed, how easily machines stand in for land, energy and materials, moved to the value decades of measurement give for past technologies (whether that value holds for machines not yet built is unknown); explosive is their model as published. Year by year, the growth of national income in each world:

{path_table('growth')}
And the share of the 2025 workforce that has lost its job to a machine by each year:

{path_table('displaced_share_of_2025_workforce')}
At these rates the explosive world multiplies output several hundred times over in ten years. Incomes of hundreds of times today's on this site are that arithmetic at work, not something we have corroborated. We vary how fast growth is and who owns the gains together, world by world; we did not vary each separately, and the one world with early job losses and slow growth is the hard case shown on each plan's page under the heading about growth fizzling.

{R7_HOW_SLOW}

{R8_HOW_LAND}## Eight households

- **A 22-year-old who loses a first job.** The job paid {N('site/baseline_2025/entry_wage','usd','ASSUMED')}; savings of {N(AMX + '/scf_median_net_worth/entry_worker','usd','READ')}, the typical figure at that age and pay, mostly cash and a car. Loses it the year job losses reach two percent of the workforce ({loss_year('very_fast')} in the very fast and explosive worlds, {loss_year('fast')} in the fast world, and {loss_year('little_happens')} by assumption where they never reach that level). Before that the wage moves with the average wage. After it: a small unemployment benefit for two years while looking for work, with the safety net beneath it, unless the plan pays more; then work in what remains at a quarter less than their old job would now pay, or the plan's payments if those are larger. Where few jobs go, this is the unlucky minority, not the typical young worker: in the fast world about {N(WF+'/fast/displaced_share_2040','pct')} of the workforce is displaced by 2040.
- **The middle adult.** The weighted median of the model's population of adults in each year. The population is built from the published shares of wages and of wealth held by five groups, from the bottom half to the top tenth of a percent. In each year a share of every group is displaced, split into people displaced in the last two years and people displaced earlier, and each of these cells gets its own wage or benefit, its own capital income and the plan's payments. Taxes and benefits are worked out cell by cell and the median is taken across all cells. An earlier draft called this a blend, which was the wrong word: it is not an average of the employed and the displaced. Two limits remain. Everyone in a group has the same chance of losing a job, and the units are adults, with no pooling of income inside households.
- **An adult with no assets.** No job, no savings, living on today's safety net. Today's safety net fills income up to {N('site/baseline_2025/no_assets_income','usd','ASSUMED')} a year in 2025, rising with prices, for every example while it is without work; it is not paid on top of a plan's payment. An earlier version added it on top for this adult and not for the other two, which was inconsistent.
- **A professional who loses the job.** Earned {N('site/baseline_2025/professional_wage','usd','ASSUMED')} in 2025, loses the job in the same year as the 22-year-old and, two years later, moves into the work that remains on the same terms. In their forties or early fifties, with the typical net worth for that age and pay, {N(AMX + '/scf_median_net_worth/displaced_professional','usd','READ')}: retirement accounts, a home, rental property, cash and a little business. In 2025 those earn {N(AMX + '/holdings/displaced_professional/income_from_assets_2025','usd','DERIVED')} a year on top of the salary. The same professional with nothing saved is kept in the results file as a stated variant.
- **A retiree with modest savings.** {P('RET_SS','usd')} of Social Security in 2025, rising with prices and never cut, as the law provides, and the typical holdings of a retiree on that income, a net worth of {N(AMX + '/scf_median_net_worth/retiree','usd','READ')}, nearly three quarters of it the value of a home they own. In 2025 those earn {N(AMX + '/holdings/retiree/income_from_assets_2025','usd','DERIVED')} a year, most of it the rent the retiree does not pay.
- **The top 1 percent** and **the top 0.1 percent.** The average adult in each group in that year. When new firms displace old ones these are not the same people as today. Their income is measured against the prices of what the top 1 percent buy, two fifths of it ranked things, not against the middle group's basket.

**What the households own, and what it earns.** The holdings above are the median net worth of each group in the Federal Reserve's 2025 Survey of Consumer Finances, split the way the typical member of the group holds it ([source](https://www.federalreserve.gov/econres/scfindex.htm)). Each kind of holding earns its own path. Company shares, funds and business earn what companies earn after the plan's taxes, and they are the part that new firms can take. A home earns the rent its owner would otherwise pay, and rental property earns its rent; both move with the price of ordinary housing, after any tax on land. Cash and bonds earn a small fixed interest. We count the rental value of a home people live in as income, as the national accounts do. In the very fast world, where what land earns grows far faster than the price of housing, tying a home to the housing price keeps the house from counting as a windfall. The same split, homes against everything else, is used for every wealth group in the population, with each group's share of wealth in housing read from the Federal Reserve's Distributional Financial Accounts.

We report each household's real income as a multiple of its own income in 2025. Prices are adjusted for the fact that machine-made things get cheap and housing does not.

## Two sizes

A bigger plan pays more. In our first comparison, bigger plans scored better almost perfectly in order, which told us nothing about design. So most plans are run twice: as we ran them at the author's size (or, where the author gave none, at a size we chose and say is ours), and resized so that the plan's universal payment is the same share of national income as Plan A pays in its own world, {N('site/matched_scale/target_paid_to_households_share_of_GDP_2032_40','pct')} over 2032 to 2040, starting in 2032. For %%CD%% that means a tax rate of {N('site/matched_scale/sizing/pick/value_needed','pct')}.

Be clear about what this match is and is not. It equalizes one payment, in one world, over one window. It does not equalize what plans cost the budget. It does not hold in the other three worlds, where the same resized plans pay different shares. It leaves wage bridges out, so %%CC%% resized is Plan A's check plus a bridge and pays out more than Plan A. It weights years by the size of the economy, so in the explosive world the last few years dominate. The negative income tax pays no universal check, so we matched it on cost instead: a floor of {N('site/matched_scale/sizing/nit/value_needed','pct')} of average income per adult costs what Plan A pays out. Three plans are not resized at all, and their pages say so: the triggered tiers, the job guarantee and the Public Wealth Fund. For every plan in every world, the results file also holds all payments to households, the net cost to the budget in present value and in the worst year, and public debt in 2040; the worst year for each household is on each plan's page beside the 2040 figure.

## Each plan in the world it creates

Plan A brings a cap on machines, and the cap slows growth. Other plans bring no cap. So Plan A and %%CC%% are run under the cap, and every other plan without it. In our model the cap lowers 2040 output by {CAP_COST} in the explosive world. That depends on how fast uncapped machines would grow, which nobody knows.

## Ranges, not answers

For each plan, world and household we ran every combination of these:

- The program holds, or a later Congress cuts what it pays (checks, bridges and floors) to a third from {N('comparison/parameters/DECAY_YEAR','int','ASSUMED')} while any tax stays. Shares already handed to citizens are assumed safe from the cut, which favors the plans that pay in shares; for Altman's fund we also run two harder cases, in which new share grants stop, or what the handed-out shares pay is taxed back by two thirds. For capped plans, the treaty holds or dissolves then.
- Today's owners keep their share of what companies earn, or new firms take a growing share of it as work is automated, until today's owners keep a fifth. That shift starts at nothing in 2025 and reaches full strength once half of all tasks can be done by machines, the milestone the Plan A authors use. Homes and land stay with their owners either way.
- Nothing escapes the tax, or a little, a middling share, or a large share. For a tax of {P('PICK_RATE')} those are {N('site/leakage_used/none/low/0.25','pct')}, {N('site/leakage_used/none/central/0.25','pct')} and {N('site/leakage_used/none/high/0.25','pct')}. For permit money they are {N('site/permit_leakage_used/low','pct')}, {N('site/permit_leakage_used/central','pct')} and {N('site/permit_leakage_used/high','pct')}.
- Any options in the proposer's own design.

We report the lowest and the highest result and name the combination behind each. We do not report a middle, because we do not know the odds. A plan with several versions shows a wider range for that reason alone, and a plan with no tax has nothing to leak, so the ranges are not equally wide for the same reasons.

## What we looked at and did not enter

"We looked at everything suggested" has to be earned. We searched these families:

""" + "\n".join(f"- {s}" for s in SEARCHED) + """

Four proposals entered the model from this search: universal basic services, Bastani's program, a negative income tax and a federal job guarantee. Citizens' Equity is run from its primary text. The rest are below, with two proposals our daily search found later, each with the reason it was not tested.

""" + "\n\n".join(f"**{x['name']}** ({x['who']}" + (f"; [source]({x['link']})" if x["link"] else "") + f"). {x['why']}" for x in NOT_ENTERED) + f"""

## What Jacobs and Imas's paper recommends

Jacobs and Imas's paper, Economic Policy for AGI, is often cited for universal basic services, but that is not its first recommendation. Its recommended sequence is better unemployment insurance and the earned income credit first, then a negative income tax, then universal basic capital as a backstop. Universal basic services is the policy that scores highest overall for durability ({R('deepmind_ubs_durability_mild','num')}, {R('deepmind_ubs_durability_moderate','num')} and {R('deepmind_ubs_durability_transformation','num')} on a hundred-point scale across its three scenarios). Those scores come from a simulated panel, AI agents given the personas of real economists, not from the economists themselves. In the paper's national survey the public likes services far more than cash: net approval of {R('deepmind_ubs_net_approval_points','num')} points against {R('deepmind_ubi_net_approval_points','num')} for a universal basic income. The paper gives no cost for any policy. Our copy of the paper came from a public replication archive, since the publisher's site blocks automated readers; it matches the published abstract and page count, and we could not compare it with the publisher's current file.

## What the model cannot do

It cannot tell you whether explosive growth is possible. It cannot value safety. It cannot say who really bears a tax. It has no bad luck in it: every asset earns its expected return. Its households are sketches, not people. And every result moves with assumptions we have listed and you can change: see [for experts](for-experts.md).

It also leaves out forces that the economist Matt Clancy lists in [Twelve things missing from standard task-based models of automation and growth](https://mattsclancy.substack.com/p/twelve-things-missing-from-standard), published in December 2026. He writes about task-based models in general, not about ours. Ours shares their core, the share of tasks machines can do and how easily one task stands in for another, but it has no research sector, so the items on his list about where new ideas come from, such as limits on the data that discovery needs or AI drawing on more knowledge than any person can hold, do not arise in it at all. His other items include the time it takes to put a technology to use, a shift toward health, safety and leisure as people grow richer, a growing taste for the familiar, new kinds of goods, the cost of defending against harm from AI, and how politics responds. He sorts the list into forces that seem most likely to slow growth, one that seems most likely to speed it, and others that could go either way, and adds that "the effect sizes here are hard to judge" and that he does not think "one should simply add up the votes for and against." His own intuitions, he writes, point toward "growth is hard to dramatically shift," but he thinks a main takeaway is "a great deal of uncertainty" about how this plays out if AI keeps advancing as fast as it has. Our slow-adoption world, drawn from an earlier piece of his, takes up part of one item, firms putting machines to use more slowly than machines improve; it does not model the turn against automation he suggests could come once wages fall. Our "human tasks remain" run is close to one side of his item on new goods, where demand shifts toward goods that need people to make them; he notes that new goods that machines can make in full could pull the other way. The others are not modeled as such, and the post gives no economy-wide figures we could use to set a run for them.

The listen button on each page plays a synthetic voice reading the page text.
"""
emit("how-we-tested.md", HOW)

RR = "referee_revision"
WRONG = f"""# What we got wrong

This review has been through eight rounds of work, four of them by a hostile referee whose job was to break it. A good deal broke. We list it here plainly, because a review that hides its corrections cannot be trusted on the rest. Nothing below was quietly edited away: the earlier text still stands in the working paper, each change marked in place.

Lines beginning "Withdrawn" quote what we said. We no longer say it. Earlier drafts called the design we chose "the pick," and the quotations keep that word.

Every change to the site since it was first built is dated in [the changelog](changelog.md).

## Round one: the first model of Plan A

Then a referee re-ran it.

> Withdrawn: our independent model reproduces their permit revenue.

It did not. The match came from a timing error in which buyers of permits paid {N(RR+'/own_model_lag_feasibility/by_lag/lag=0.0/ratio','num')} times what the machines ever earned. On a timing that works, they pay {N(RR+'/own_model_lag_feasibility/by_lag/lag=1.0/ratio','num')} times. Every later comparison uses the timing that works.

> Withdrawn: the authors' own model has a milder version of the same error.

That sentence was an accusation with nothing a reader could check, and it was loosely worded. Here is what we found, and how to check it. We looked at the authors' published Economic Growth Explorer, using only its own output as we saved it at the start of December 2026. Its permit price counts a full year of earnings for the year the permit is bought. Its stock of machines is dated the first of January, and its code says a machine permitted during a year first appears in the next January's stock. Take a chip permit bought in 2032. The explorer prices it at {N('site/planA_timing_example/chip_permit_bought_2032/permit_price','usd')}, which is {N('site/planA_timing_example/chip_permit_bought_2032/auction_share','pct0')} of the discounted earnings above cost for {N('site/planA_timing_example/chip_permit_bought_2032/surplus_counted_in_price_first_year','int')} through {N('site/planA_timing_example/chip_permit_bought_2032/surplus_counted_in_price_last_year','int')}; we rebuilt that price from their own yearly figures and got {N('site/planA_timing_example/chip_permit_bought_2032/price_rebuilt_from_their_series','usd')}. Counted over {N('site/planA_timing_example/chip_permit_bought_2032/in_fleet_first_year','int')} through {N('site/planA_timing_example/chip_permit_bought_2032/in_fleet_last_year','int')}, the years the chip is in the stock, the same earnings come to {N('site/planA_timing_example/chip_permit_bought_2032/surplus_while_in_fleet_undiscounted','usd')} before discounting and {N('site/planA_timing_example/chip_permit_bought_2032/surplus_while_in_fleet_discounted','usd')} after, so that buyer pays {N('site/planA_timing_example/chip_permit_bought_2032/price_over_discounted_surplus_while_in_fleet','num')} times what the chip then earns. It is not the same in every year or for every machine: a robot permit bought in 2032 costs {N('site/planA_timing_example/robot_permit_bought_2032/permit_price','usd')} against {N('site/planA_timing_example/robot_permit_bought_2032/surplus_while_in_fleet_discounted','usd')} of discounted earnings on the same calendar, so that buyer does not overpay. We assume a chip lasts {N('site/planA_timing_example/chip_permit_bought_2032/life_years','int')} years and a robot {N('site/planA_timing_example/robot_permit_bought_2032/life_years','int')}, with nothing left at the end, and discount at the explorer's own interest rate. The authors may intend a different calendar from the one we read in their code, and they may have changed the explorer since. A short script that prints the full table from their numbers is part of our code, and we will send it to them with this page.

> Withdrawn: the most equal America on record.

We compared a transfer with a series measured before taxes and transfers. On the right yardstick the record for the bottom half's share of income is {N(RR+'/history_post_tax/b50_post_tax_max/1','num')} percent, set in {N(RR+'/history_post_tax/b50_post_tax_max/0','int')}, and Plan A's best case is roughly a tie with it.

> Withdrawn: a million showed up one time in a hundred.

That described the box we drew, not odds. We stopped calling those shares probabilities.

> Withdrawn: loosening the safety cap always raises the check.

True only because we made machines nearly free to build.

> Withdrawn: protect the share with a supermajority.

A law cannot bind a later budget. At that point we said the strongest design was shares each citizen owns outright, and that nobody had shown even that holds. A later round went further: shares protect past grants at most (see round six).

We also corrected seven citations. And we ran the authors' own tool at the measured value of the number everything turns on, how easily machines substitute for other capital. Growth fell to about {N(RR+'/authors_explorer_sigma_Y_sweep/by_sigma/0.5/growth_2032_37','pct')} a year. That became our "very fast" world. (That figure is for 2032 to 2037. Over 2030 to 2040, the window the rest of the site quotes, the same world grows about {N('site/world_growth_windows/very_fast/growth_2030_40','pct0')} a year. Both numbers appeared on the site without that explanation.)

## Round two: the comparison

Between the first run of the comparison and the one we reported, we changed nine things, each listed in the changelog. The largest: we had taxed half of all scarce-resource income under Altman's land levy when his text taxes land value alone. Fixing that cut the number of growth worlds in which his fund came first.

Then a second referee re-ran it.

> Withdrawn: from 2032 on, with the cap working and the deal holding, it beats every single rival.

True only on the permit timing the first referee had already found unworkable. On the workable timing Plan A's check in 2035, in our model, falls from {N('collectability/tie_out/planA_cheque_2035_section13','usd')} to {N('comparison_referee/permit_timing/lag=1.0/planA_dividend_2035','usd')}. Those are model outputs under the authors' explosive growth, not forecasts, and we no longer quote check sizes at all.

> Withdrawn: the best plan I could build is Plan A with three things bolted on.

The comparison had made every rival live under Plan A's cap. Give each plan the world it would create, and the same three things without Plan A do as well or better on income.

> Withdrawn: its tax costs the economy nothing while the cap binds.

The cap itself costs {N('collectability/deadweight/G=8/cap_costs_share_of_2040_output','pct')} of 2040 output in the explosive world, on our assumption about uncapped growth.

The referee also found that our scoreboard mostly measured size. The rank correlation between a plan's size and its score was close to minus one; in today's model it is {N('comparison_referee/size_and_regret_rank_correlation','num')}. That is why every plan is now also run resized to one common size.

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

The second half was true and is now fixed. The first half was wrong. Once we could read the full paper, its recommended sequence turned out to be unemployment insurance, then a negative income tax, then universal basic capital. Universal basic services is the policy that scores highest for durability, from a simulated panel of AI agents given economists' personas; it is not the one the paper recommends. We had read only the summary essay.

We had also said the primary text of Bores's AI Dividend and of Garman's universal basic capital could not be found. Both were found. Bores's contains no numbers. Garman's is now in the comparison.

One choice of ours changed during this round. We first counted a "gap year" as any year a displaced worker lived on less than half of their old income. That line sat exactly on the bridge's replacement rate, so a one percent change in prices flipped every year in or out. We now report two lines, {P('GAP_HALF')} and {P('GAP_QUARTER')}, side by side.

## Round four: the site itself

A fourth referee went through the pages you are reading before anyone outside saw them. None of this was published; we list it anyway.

> Withdrawn: the Plan A authors say a cap lifts the odds of avoiding an AI takeover from about fifty percent to about seventy-two.

The lower figure is their estimate for their next best plan, not for a world with no plan. For an all-out race their figure is {R('authors_odds_avoid_takeover_planD')}. We had understated their claim. The figures are also for their whole plan, not the cap alone.

> Withdrawn: DeepMind's panel scores it the most durable policy across all three of its scenarios.

The panel is simulated: AI agents given the personas of real economists. And universal basic services has the highest overall score, not the highest in each scenario.

> Withdrawn: the low end is the levy cut to a third by a later Congress.

In the model the tax stays and what is cut is the payout, bridge included.

> Withdrawn: it stands on the firmest legal ground of any plan here.

Spending plans face no such question at all, and we are not lawyers. Every court judgment on this site is now marked as our reading.

> Withdrawn: every citizen holds one equal share that cannot be sold.

The text of Citizens' Equity that we read then, its executive summary, says citizens receive equal shares and does not say they cannot be sold. That withdrawal was itself a mistake. Garman's longer article says each citizen receives one share that is "non-transferable, non-alienable" and not subject to sale, and his monograph says a citizen's account "cannot be sold, pledged as collateral, or transferred to others." The statement stands, and the plan's page says so again.

> Withdrawn: a gesture; even every lab giving everything would not match the other plans.

It would fall short of what Plan A pays. It would beat several plans on the list. And the offer is known only from a press report.

> Withdrawn: too small a size to matter by its own arithmetic.

That was a judgment dressed as arithmetic. The proposer calls the same sums meaningful.

> Withdrawn: the pick is the plan that does acceptably in all of them.

It pays something in all of them. It does not leave every household acceptably off, and the home page now says who it fails.

The same round found that two households were mislabeled. The "entry worker" and the "displaced professional" are people who lose their jobs in the first wave, and in the model at the time they were never rehired. In the fast world they are a small minority, and the tables read as if they were typical. They are now labeled for what they are. It found that the wage bridge in %%CD%% had an upper limit we had not stated: it counts a lost wage only up to {P('BRIDGE_CAP','usd')}. It found that we had put Anthropic's capital accounts last in its ladder when its text puts them first, that we had described three Senate bills as closer to an open-ended wage bridge than they are, and that we had run the negative income tax and the job guarantee with fixed levels where their sources let them rise. Those two were flagged on their pages and, at that point, not re-run. They have been re-run since: see the next round but one.

## Round five: reading it cold

A reader who came to the draft with no background could not tell what the site was about, who had written the plans, or whose idea the winning design was. The draft opened on its verdict and called the winner "the pick," as though it were somebody's published plan. It is not.

> Withdrawn: our pick.

It is a composite that this review assembled from parts of published plans. The site now says so where the design first appears, credits each part to its source, and names the closest published plan beside it. Every plan is now introduced with its author before it is judged, and has one name used throughout.

## Round six: a review from outside

Every round above was Claude checking Claude. In December 2026 an AI model from another company, OpenAI, was given the full text of this site and asked whether it was fit to send to the plans' authors. Its answer was no, not as a ranking. We checked each of its objections against the model's code and the saved sources. Most were right. What changed:

> Withdrawn: tested best.

The label said the test had picked a winner. The text beside it said the choice was our judgment. Both could not stand. The labels now say "our choice," the rule behind the choice is written down, and %%CD%% and Altman's fund are shown run by run. Those paired runs changed what we say: most of the lead of %%CD%% over Altman's fund is its wage bridge, which could be added to either, and by 2040 in the very fast world Altman's fund was ahead in every paired run. Round eight, below, changed that last point.

> Withdrawn: if the odds are roughly right, a few percent of income either way is a small matter.

We have no estimate of what a cap adds to safety, and our own figure for what it costs in output in the explosive world is {CAP_COST}, not a few percent. We no longer rank anything on safety. The safety odds we quote are one author's estimates for Plan A as a whole, and we now say so.

> Withdrawn: this is the pace the Plan A authors expect.

The authors call their plan a recommendation, not a prediction, and their growth figure is for their plan with its cap in force.

Three errors in the model's examples, all fixed and re-run. The two people who lose their jobs kept them in the world where little happens, because job losses there never reached the level that triggers their dismissal; the table showed them gaining. They now lose their jobs in every world. Today's safety net was added on top of a plan's payment for one example and not for the other two; it now works one way for all. And free services aimed at the poorest fifth went to one example only; they now go to anyone with no job and no assets.

The negative income tax and the job guarantee were run at fixed levels although their sources let them rise. Both are now run both ways, the job guarantee is also run open to anyone in the workforce as its resolution says, and neither is ranked, because the choice between those versions is ours and not their authors'.

Wording about named plans was checked against the saved sources and corrected on the pages for Altman's fund, the Sanders bill, the Public Wealth Fund, OpenAI's reported proposal, Citizens' Equity, the triggered tiers, universal basic services, Bastani's program, the negative income tax and the job guarantee. Each plan page now separates what its author proposed from what we assumed to run it. We had described the work of Korinek and Lockwood as support for taxing capital income from the start; they recommend taxes on spending first. We had called Jacobs and Imas's paper DeepMind's; it is theirs.

The reviewer was wrong, or only partly right, on some points, and we say so in our written response, which goes to the authors with this site. The largest: the middle adult was always a true weighted median, not an average of the employed and the displaced. Our word for it, "blend," was what misled.

{R7_CORRECTIONS}{R8_CORRECTIONS}## Round nine: savings, houses, and when new firms take over

December 2026. Two faults of ours, both raised by the owner of this site, and both now fixed and re-run.

> Withdrawn: a professional who loses the job has nothing but the safety net.

We had given the professional who earned {N('site/baseline_2025/professional_wage','usd','ASSUMED')} a year no savings at all. Nobody on that salary in their forties looks like that. The Federal Reserve's 2025 survey of household finances puts the typical net worth for that age and pay at {N(AMX + '/scf_median_net_worth/displaced_professional','usd','READ')}, mostly retirement accounts and a house, and finds none of them with next to nothing. The professional, the 22-year-old and the retiree now hold what the survey finds for people like them, and the rent a home saves its owner counts as income that moves with the price of ordinary housing. With no plan, the professional who loses the job now keeps a real part of the old income instead of almost none of it. Our first version of this change let a home's rental value grow with what land earns, which in the very fast world rises far faster than the price of the housing the same family pays for, so homeowners showed income they would not have. Our own review caught it before it was published, and a home's value now moves with the housing price. With that fixed, the professional who loses the job ends 2040 below where they started in every world but the explosive one, and %%CD%% and Altman's fund come out about level for this household in the very fast world. Where %%CD%% costs this household is the bad end of the fast world, because its taxes on capital and land fall on their savings and their house. The home page says so under why it is our choice.

> Withdrawn: in a run where new firms take over, today's owners lose most of what they earn from the first year.

That shift was applied in full from 2025, before anything in the economy had changed, which put the retiree and, in some runs, the adult in the middle below their own 2025 incomes in the first year and inflated the richest group's gains in the world where little happens. It now starts at nothing and grows with the share of work machines can do, reaching full strength once half of all tasks can be automated. It now falls only on what companies earn: new firms do not take today's owners' houses or land. Every household now starts at its own 2025 income in every run.

## Round ten: when jobs go and no boom comes

December 2026. A fault of ours, found by our own referee while testing a plan that an AI model drew up, now fixed and re-run.

> Withdrawn: where jobs go and no boom comes, the people still working are paid the wages of those who lost their jobs.

We never wrote that sentence, but the model did it. In that case it kept the wages of the world where little happens and shared them out among the people still working, so as {N('comparison/stress_world_check/displaced_share/2030','pct')} and later {N('comparison/stress_world_check/displaced_share/2040','pct')} of the workforce lost their jobs, the pay of each worker left rose to cover the lost wages, and the share of income paid as wages never fell. Now the people who lose their jobs take their wages with them, and those still working earn what they would if little happened. That fix assumed output stays the same, so what the lost jobs earned went to the companies that replaced the workers with machines, and through them to whoever owns shares in those companies. The share of income paid as wages falls from {N('comparison/stress_world_check/wage_share/2025','pct')} today to {N('comparison/stress_world_check/wage_share/2040','pct')} by 2040. That first version also treated the whole saving as profit, and it is not: running the machines costs money. Now {N('comparison/stress_world_check/running_cost/share_of_saved_wages', 'pct', 'ASSUMED')} of what the lost jobs earned pays for computing, power and upkeep, and goes to the firms that sell them and to the owners of energy and land (we assume those firms hire no one new); only the rest is profit for the companies that automate. We tried a running cost as low as {N('comparison/stress_world_check/running_cost/range/low', 'pct', 'ASSUMED')} and as high as {N('comparison/stress_world_check/running_cost/range/high', 'pct', 'ASSUMED')}. Because output stays the same, owners as a group get the same; what changes is which owners. Plans that take a share of what AI companies earn, or tax what land and energy earn, collect more in this case, and a tax on all capital income collects the same. The leading plans keep their order, and the composite design stays ahead of Altman's fund for the adult in the middle, by a little less. If running the machines used up resources instead, so that national income fell by what they cost, every plan and no plan would be poorer still; the technical write-up has that run.

What moved, in this case only. The worst year of the 22-year-old who loses a first job and of the adult with no work or savings barely moves; plans that pay a check out of what capital earns now pay them more by 2040. The adult in the middle is worse off around 2035 under every plan, at least at the low end of the range: some are still working but no longer paid the lost wages, and the rest have already lost their jobs. By 2040 the adult in the middle is better off under every plan but the job guarantee, which is unchanged, because by then most adults have lost their jobs and what they own earns more; that rise comes from our assumption about where the lost wages go. The professional who loses the job gains from their savings, by about half with no plan in 2040, though from a low starting point; the retiree gains, most of all under plans that pay a check out of what capital earns; the richest gain a great deal. Public debt is higher under every plan, about a quarter higher with no plan, because wages are taxed more heavily than what capital earns. The composite design still leaves people who lose their jobs about twice as well off as Altman's fund in their worst year, and it is still ahead of his fund for the adult in the middle in every paired run, by less than before by 2040. No other world changed.

Who ends up with the saving matters. We split the profit between AI companies and other companies in the shares of income they already earn, which puts nearly all of the profit with ordinary firms; most of the running cost goes to AI companies. If instead it all went to AI companies, the plans that own stakes in them would pay more in this case, the fund in the Sanders bill and OpenAI's gift nearly three times as much and Altman's fund somewhat more, and by 2040 the composite design and Altman's fund would be mixed for the adult in the middle (we checked that last point before adding running costs, not since). A second assumption matters as much. As everywhere on this site, we assume half of what ordinary companies earn comes through company shares and half does not. Altman's fund holds shares, so it reaches only the first half of the saving, while the composite design's tax reaches all of it; that is a large part of why the composite design stays ahead in this case. With the same wage bridge added to Altman's fund, the composite design is now ahead for the adult in the middle through 2035 in this case, and the two are mixed by 2040, where before Altman's fund with the bridge was ahead by 2040. The technical write-up has the figures.

## What has never been checked

Nobody outside this project has reviewed any of it. The referees were separate runs of the same kind of AI system that built the model, told to attack it. That is better than nothing and worse than a hostile economist. If you are one: %%FEEDBACK_CHANNEL%%.
"""
emit("what-we-got-wrong.md", WRONG)

# The code link on the For-experts page: code_url in site.config.json, or its placeholder (with a note) until the repository is public
CODE_LINK = f"[the code]({CFG['code_url'] or CFG['code_url_placeholder']})" + ("" if CFG.get("code_url") else " (repository not public yet)")
CODE_FIRST = (f"Everything on this site is generated from one results file by code anyone can run: {CODE_LINK}." if CFG.get("code_url") else
              "Everything on this site is generated from one results file by code. The code will be public when the site launches; the repository is not public yet, and this page describes it as it will be.")
EXP = f"""# For experts

{CODE_FIRST} We would rather be corrected than believed.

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

A constant-elasticity growth block with machines, ordinary capital, labor and a fixed factor (land, energy, materials). A permit block that prices the right to build under a cap. A synthetic population of households built from the Federal Reserve's distributional accounts. A fiscal path. Plans are instruments: a levy on a pool, paid per adult, in cash, in kind or as a vested stake. The first four worlds are four settings of pace, and the fifth is a separate slow-adoption path run to 2060, with the "very fast" world calibrated to the growth the Plan A authors' own tool gives at the measured elasticity.

## Shortcuts taken for this site's figures

- Leakage is applied as a flat share of revenue, read off the curves from our study of how much tax escapes, at each plan's effective rate. Altman's fund, whose stake grows every year, uses the stake it holds in each year. That study models hidden machines dynamically; the figures for this site do not, except in one separate run, [what if hidden machines add output](how-we-tested.md#what-if-hidden-machines-add-output).
- Growth responds to the rate written in the law, not the rate actually paid. So leakage costs revenue in the model and does not soften the tax's effect on saving and on the building of machines. Within the tax on capital income, the part that falls on rents is not separated from the part that falls on new investment: the whole rate slows saving and the building of machines. A tax on land and natural resources alone is treated as not slowing growth, because in the model land and natural resources are not built or saved for.
- Universal basic services runs the services Prosperity 2030 adds, year by year as its models cost them, valued at cost where households use them (the energy programs, building, the housing fund and the democracy and hubs line are paid for but counted as no one's income). It is funded from capital income in two versions, our convention, and in one by a flat charge on all income that stands in for the authors' National Contributions, whose real schedule rises with income; in that version wage earners pay their part directly, the one exception to owners bearing the plan's tax. For the capital-income versions the rate is approximated as the share of national income divided by {N('site/parameters/UBS_TAX_BASE_SHARE','num','ASSUMED')}.
- The share of services aimed at the poorest fifth ({P('UBS_TARGETED_SHARE')}, from the 2017 British costing) goes to any of our examples while they are without work, in the runs that aim services at the poorest; the other runs spread them evenly. It is a share of the 2017 bundle, so for the current bundle it is an assumption: the report gives no comparable figure.
- Citizens' Equity is run without its ten-year phase-in.
- The job guarantee produces no output in our model. Its authors describe public-service work; we did not value it. Take-up is all or nothing: the displaced only, or everyone in the workforce, which we take to mean 2025 earnings of at least {P('JG_MIN_PRIOR','usd')}. There is no upper limit; the job's pay works as a floor, so only people whose income would otherwise be lower gain from it.
- The retiree and the top groups are computed for the site; the other households come from the comparison's archetypes.
- The two households who lose their jobs look for work for two years, then move into the work that remains at a quarter less than their old job would now pay, unless the plan pays more. They hold the typical savings of people of their age and pay in the Federal Reserve's 2025 Survey of Consumer Finances, as does the retiree, and a home they live in earns its rental value, which moves with the price of ordinary housing. Each household's 2025 income includes what its holdings earn, and every later year is measured against that total. Today's safety net fills income up to its level for every example while it is without work and is never paid on top of a plan's payment. The safety net, Social Security and every plan's fixed-dollar floor rise each year with the prices of goods, services and housing and are never cut, as Social Security is by law.
- The bridge in %%CD%% is {P('BRIDGE_RHO')} of the lost wage up to {P('BRIDGE_CAP','usd')}, less the check, with no end date. Other rules are under `site/bridge_rule_check`.
- When a program is cut, cash payouts, bridges and floors fall to a third and the tax stays. Vested shares are assumed untouched (`VEST_HOLDS`), except that Altman's fund is also run with new grants stopped and with the payout on vested shares cut like a check. Citizens' Equity is not given those harder cases, which flatters it.
- The negative income tax is run four ways and the job guarantee three: rising with prices only, and rising with average income per adult. MOSAIC's own rule ties the floor to earmarked revenue, which is not modeled, and the House resolution gives no rule for its wage. Both are paid from borrowing.
- Where displacement never passes two percent of the workforce, the two examples who lose their jobs lose them in {P('DISPLACED_FALLBACK_YEAR','int')} by assumption.
- Altman's fund is run on all companies, with no size threshold and without his phase-in. Recipients are assumed to keep their shares.
- What machines earn is counted before the cost of building and running them, in every world but the one where jobs go and no boom comes. That flatters the plans that draw on machine income, most of all in the explosive world. [A separate run](how-we-tested.md#what-does-it-cost-to-build-and-run-the-machines) subtracts it in the four worlds that end in 2040. In the explosive world in 2040 the land and resource tax already leads %%CD%% for two of the three households we rank by. If the cost is high enough, it leads for all three.
- The government's accounts assume the debt's interest rate equals the growth rate of national income. In our main runs borrowing feeds back into nothing else: it does not crowd out investment or raise interest rates ([a separate run](how-we-tested.md#what-does-borrowing-cost) charges for both). A plan paid from a tax on companies or capital income bears the growth that tax costs, and any tax bears what escapes it (a tax on land alone costs no growth here); whatever is paid from borrowing bears neither, which flatters it in the comparison. That covers the whole of the negative income tax, the job guarantee and a wage bridge alone, the purchase of shares for the Public Wealth Fund, the benefits in the triggered tiers, and the wage bridge in %%CD%%. That bridge is behind much of our design's lead in the worst years, so that lead rests on a payment our model counts as costing no growth. Nothing is modeled after the end of each world's run: 2040, or 2060 in the slow-adoption world. No tax rise or spending cut ever pays the debt down.

## What we most want attacked

- **The safety value of a cap.** We did not model it. The Plan A authors' own figures (the chance of avoiding a takeover {ODDS}) are the only numbers we found. An independent estimate of what a cap by itself adds would be the first evidence on whether %%CC%% is worth its cost.
- **How much of a tax on machine income escapes.** Where do AI firms book compute income today? Our curves come from corporate profit shifting and the tax gap. Our middle reading at a {P('PICK_RATE')} rate is {N('site/leakage_used/none/central/0.25','pct')}.
- **Whether hidden machines can replicate.** If they can, smuggling breaks a cap outright.
- **The growth response to taxing machines.** We assume an elasticity of {N('comparison/parameters/EPS','num','ASSUMED')}. Under the uncapped explosive world the tax in %%CD%% lowers 2040 output to {N('site/outcomes/pick/own_scale/explosive/plan/GDP_2040_over_no_plan_no_cap/low','pct')} of the no-plan level.
- **The speed of uncapped growth.** We assume machines grow {N('comparison/parameters/G_UNCAPPED','num','ASSUMED')}-fold a year without a cap. The cost of the cap follows from it.
- **The wage bridge.** Our rule is an assumption. At {P('BRIDGE_ALT_RHO')} and no upper limit on the wage, a professional who loses the job ends 2040 in the very fast world, where the work left pays almost nothing, on {brng('larger_bridge_no_cap','very_fast','displaced_professional')} of the old income, against {rng('pick','own_scale','very_fast','displaced_professional')} under our rule, the same as with no bridge at all ({brng('no_bridge','very_fast','displaced_professional')}), because by then our bridge, reduced by the check, pays nothing. In the fast world the bridge hardly matters by 2040, because the professional is back at work.
- **Whether vested shares survive a hostile Congress.** We run Altman's fund three ways. The paired comparison is under `site/paired_composite_vs_altman`.
- **The matching rule.** We match on the share of national income paid to households as a universal payment over 2032 to 2040, weighted by output, in one world. A year-by-year match, or a match on present-value cost to the budget, gives a different rate. The budget figures to build one are under `plan` in each cell of `site/outcomes`.
{R8_EXPERTS}- **Who bears the tax.** Owners bear all of it in the model, except in the one version of universal basic services that charges wages directly. Nothing is passed on to wages, prices or land values.
- **The substitution elasticity.** It decides whether the boom happens and who owns the bottleneck. It cannot be measured in advance.
- **Our rendering of plans whose authors give no numbers**: the triggered tiers, the Public Wealth Fund, the negative income tax, Bastani's program. If you wrote one of these and we sized it wrongly, tell us the size.

## How to tell us

%%FEEDBACK_CHANNEL%%. Name the page and the figure. If you have the results file, its key is better still. Corrections are logged in [the changelog](changelog.md), with credit if you want it.
"""
emit("for-experts.md", EXP)

# ------------------------------------------------------------------ the changelog page, from site/changelog.json
# The main read states the current finding; the history of the site lives here, dated, newest first. Later automation appends
# entries to changelog.json; nothing on this page is written by hand.
_MONTHS = "January February March April May June July August September October November December".split()
def long_date(iso):
    y, m, d = iso.split("-"); return f"{_MONTHS[int(m) - 1]} {int(d)}, {y}"
CHANGELOG = json.load(open(os.path.join(HERE, "changelog.json")))
_PAGE_NAME = {"index.html": "the home page", "how-we-tested.html": "how we tested", "what-we-got-wrong.html": "what we got wrong", "for-experts.html": "for experts",
              "feedback.html": "feedback", "technical.html": "the technical write-up", "changelog.html": "this page"}
def _page_link(rel):
    if rel in _PAGE_NAME: return _PAGE_NAME[rel] if rel == "changelog.html" else f"[{_PAGE_NAME[rel]}]({rel[:-5]}.md)"
    p = next((p for p in DATA["plans"] if p["page"][:-3] + ".html" == rel), None)
    return f"[{p.get('short_name') or p['name']}]({rel[:-5]}.md)" if p else rel
_cl_lines = ["# Changelog", "",
             "Every change to this site, dated, newest first. The pages themselves always give the current finding; this is where the history is kept. "
             "Corrections made before the site was first built, with what we said and what replaced it, are on the page called [what we got wrong](what-we-got-wrong.md).", ""]
for e in CHANGELOG["entries"]:
    who = "; ".join((f"[{x['name']}]({x['link']})" if x.get("link") else x["name"]) for x in e["prompted_by"])
    _cl_lines += [f"## {long_date(e['date'])}: {e['title']}", "", f"Version {e['version']}.", "", f"**What changed.** {e['what']}", "", f"**Why.** {e['why']}", "",
                  f"**Prompted by.** {who}.", "", "**Pages touched.** " + ", ".join(_page_link(p) for p in e["pages"]) + "."]
    if e.get("details"): _cl_lines += ["", f"The details, with the figures, are on [what we got wrong]({e['details'].replace('.html', '.md')})."]
    _cl_lines.append("")
emit("changelog.md", fill("\n".join(_cl_lines)))
for w in WARN: print("  first mention is a possessive, reword:", w)
print("content written to", os.path.normpath(OUT))
