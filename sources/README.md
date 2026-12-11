# Sources

Every figure or phrase the site and paper quote from a published document is tagged READ, and the build
checks it: for each one, the model searches a saved copy of the document for a regular expression and
records the result in `paper/results.json` under `site/sources_read/<id>` (the value, the file, the
pattern, whether it was found, and about 160 characters of surrounding text). There are **142 such
checks**, drawn from **49 documents**. Six more Plan A supplements were read for the paper without an
automated check; they are listed too, for **55 documents** in all.

## What is in this folder

| File | What it is |
|---|---|
| `MANIFEST.json` | One entry per document: title, author or publisher, original URL (and a separate `fetch_url` where the copy was taken from an archive or an API), the path the model reads (`saved_file`, relative to `sources/`), the sha256 and size of that file as it was checked, the sha256 of the downloaded original where one was kept (`original_file`, `original_sha256`), the retrieval date, the kind of document, its redistribution status, and the list of check ids (with values) it supports. |
| `read_checks.json` | The last verified result of all 142 checks, copied from `paper/results.json`, plus `saved_sha256`, the hash of the file each pattern was found in. |
| `fetch_sources.py` | Downloads the documents from their URLs and re-runs every check (standard library only). |

## Why the documents are not here

Most of these documents are copyrighted: news articles, think-tank reports, working papers, books, blog
posts and company documents. Republishing them in a public repository is not ours to do, so the
repository ships links and hashes instead. Eleven are U.S. government works (federal bills, Senate
summaries, GAO and BEA), which are in the public domain, and six carry open licenses (CC BY 4.0 or CC
BY-NC-SA); those could be redistributed, but for one simple rule nothing is shipped. Each entry's
`redistribution` field says which case it is: `public-domain-us-gov`, `open-license` (with the license in
`license`), `copyrighted-link-only`, or `unclear-link-only`.

## How the build works without the documents

When a saved document is missing, the build reuses that check's last verified record from
`read_checks.json`, so `results.json` comes out byte-identical on a machine without the documents. The
record says what was found and where, and the hash says exactly which text it was found in. To test the
claims yourself, fetch the documents and re-run the checks.

## Fetching and re-checking

```
make sources                                   # or, directly:
python3 sources/fetch_sources.py --dry-run     # list every URL and target path; no network
python3 sources/fetch_sources.py               # download into sources/, convert, re-check all 142
python3 sources/fetch_sources.py --check-only  # re-check whatever files are present; no network
python3 sources/fetch_sources.py --only gao-07-676r,s-5384-32-hour-workweek --out /tmp/src
python3 sources/fetch_sources.py --strict      # exit 1 if any pattern is not found or its file is missing
```

HTML pages are converted to text by dropping script and style blocks and tags (the same simple method
used for the saved copies). PDFs are converted with `pdftotext -layout` from poppler
(`brew install poppler`, `apt install poppler-utils`); without it the PDF is kept and the text step is
skipped with a message. The script sends a descriptive User-Agent, makes one request at a time with a
pause between them, times out after 60 seconds, carries on past errors, and lists every failure at the end.

The output is a table with one row per check: whether the pattern was found, whether the text file's hash
matches the checked copy, and whether the downloaded original (PDF, HTML or JSON) matches. **A text hash
mismatch is expected and is not a failure**: web pages change their navigation, and different
`pdftotext` versions lay text out differently. The `found` column is the test. A matching original hash
means you have the very file that was checked.

What will not download by script:

- **SSRN** (`jacobs-imas-2026-ssrn`) refuses scripted downloads with HTTP 403. Download the PDF in a
  browser, save it at the path the dry run prints, convert it with `pdftotext -layout`, and run
  `--check-only`. The abstract page is fetched from the Wayback Machine instead.
- **Anthropic's Economic Policy Framework** and the **Lincoln Institute report** are PDFs reached from a
  landing page whose direct file link was not recorded; they are marked `manual`.
- **X** (the Musk post) and **New Things Under the Sun** serve little or no text to scripts; the
  **ai-2040.com** pages are client-rendered and may also come back thin. If a check on one of these
  fails, save the page text from a browser at the same path and re-run `--check-only`.
- Pages that have changed since they were read may no longer contain the quoted wording. The New
  Statesman article is fetched from the archived snapshot that was checked; for the others, the
  Wayback Machine (`https://web.archive.org/web/2026/<url>`) usually has a copy from the retrieval date.

The model's main Plan A text is read from `planA.txt` one level above this folder (`sources/../planA.txt`);
the fetch script writes it there.

## Which claims each source supports

Values are as the model records them; "(wording)" marks a check on a phrase rather than a number.

### Plan A (AI Futures Project)

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [AI 2040: Plan A (main text)](https://ai-2040.com/), AI Futures Project (T. Larsen, R. Dean, B. Halstead, E. Lifland, R. Greenblatt, D. Kokotajlo). `../planA.txt` | link only | `planA_not_a_prediction` (wording) |
| [Economics of Plan A (supplement)](https://ai-2040.com/supplements/economics-of-plan-a), R. Dean and T. Larsen, AI Futures Project. `economics-of-plan-a.txt` | link only | `planA_basket_rural_land` = 15; `planA_basket_urban_land` = 15; `planA_growth_2032_37` = 90; `planA_rough_land_share_from` = 10; `planA_rough_land_share_to` = 50; `planA_rough_model_not_endorsed` (wording) |
| [Comparing Possible Plans (supplement)](https://ai-2040.com/supplements/comparing-possible-plans), AI Futures Project. `comparing-possible-plans.txt` | link only | `authors_odds_avoid_takeover_planA` = 72; `authors_odds_avoid_takeover_planB` = 50; `authors_odds_avoid_takeover_planD` = 25; `authors_odds_conditional` (wording); `authors_odds_one_author` (wording); `authors_odds_planA_happens_high` = 15; `authors_odds_planA_happens_low` = 3 |
| [Verification Plan (supplement)](https://ai-2040.com/supplements/verification-plan), AI Futures Project. `verification-plan.txt` | link only | none (read for the paper; no automated check) |
| [Deal Decline (supplement)](https://ai-2040.com/supplements/deal-decline), AI Futures Project. `deal-decline.txt` | link only | none (read for the paper; no automated check) |
| [Plan A Assumptions (supplement)](https://ai-2040.com/supplements/plan-a-assumptions), AI Futures Project. `plan-a-assumptions.txt` | link only | none (read for the paper; no automated check) |
| [Compute in Plan A (supplement)](https://ai-2040.com/supplements/compute-supplement), AI Futures Project. `compute-supplement.txt` | link only | none (read for the paper; no automated check) |
| [Covert AI Projects (supplement)](https://ai-2040.com/supplements/covert-ai-projects), AI Futures Project. `covert-ai-projects.txt` | link only | none (read for the paper; no automated check) |
| [Economic Growth Explorer (supplement page)](https://ai-2040.com/supplements/econ-explorer), AI Futures Project. `econ-explorer.txt` | link only | none (read for the paper; no automated check) |

### Universal basic services and FALC

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [Social prosperity for the future: A proposal for Universal Basic Services](https://discovery.ucl.ac.uk/id/eprint/10080175/1/universal_basic_services_-_the_institute_for_global_prosperity_.pdf), UCL Institute for Global Prosperity (2017). `gaps/igp2017_social_prosperity_ubs.txt` | open license (Creative Commons BY-NC-SA (stated on the report; version not given)) | `igp_allowance_from_pounds` = 11500; `igp_allowance_to_pounds` = 4300; `ubs_igp_share_of_gdp` = 2.3; `ubs_igp_total_bn_pounds` = 42.16 |
| [CASEreport 129: Annual Report 2019](https://sticerd.lse.ac.uk/dps/case/cr/casereport129.pdf), LSE Centre for Analysis of Social Exclusion (I. Gough et al.). `gaps/gough2020_case_report129.txt` | link only | `ubs_coote_percy_share_of_gdp` = 4.3 |
| [Universal Basic Services: building our social infrastructure (background paper)](https://www.primeeconomics.org/wp-content/uploads/2020/12/Background-Paper-Nov-20.pdf), A. Coote, PRIME Economics UBS Task Force (Nov 2020). `gaps/coote2020_prime_background_paper.txt` | link only | `ubs_coote_share_of_gdp_round` = 5 |
| [Fully Automated Luxury Communism: A Manifesto](https://thetedkarchive.com/library/aaron-bastani-fully-automated-luxury-communism.pdf), A. Bastani (Verso, 2019). `gaps/bastani2019_falc_book.txt` | link only | `falc_services_count` = 5; `falc_ubi_budget_share_of_gdp` = 6.5 |
| [A Socialist Perspective on the Pursuit of Happiness (TED talk transcript)](https://rosetta.to/u/ted/a-socialist-perspective-on-the-pursuit-of-happiness-aaron-bastani-ted), A. Bastani; transcript page on Rosetta. `gaps/bastani_ted_transcript_rosetta.txt` | link only (unclear) | `falc_not_costed` (wording) |
| [The left should champion universal basic services, not UBI](https://www.newstatesman.com/business/2023/06/left-should-champion-universal-basic-services-income), A. Bastani, New Statesman (June 2023). `gaps/bastani2023_newstatesman_ubs.txt` | link only | `bastani_2023_services_bn_pounds` = 170 |

### Policy surveys and scoring (DeepMind / Jacobs and Imas)

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [Economic Policy for AGI (SSRN working paper, 45 pp.)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7470000), J. Jacobs and A. Imas (Sept 2026). `gaps/economic-policy-for-agi-ssrn.txt` | link only; manual download | `deepmind_sequence_nit` (wording); `deepmind_token_taxes_dominated` (wording); `deepmind_ubi_net_approval_points` = 7.4; `deepmind_ubs_durability_mild` = 73.0; `deepmind_ubs_durability_moderate` = 74.0; `deepmind_ubs_durability_transformation` = 78.0; `deepmind_ubs_net_approval_points` = 55.1 |
| [Economic Policy for AGI: SSRN abstract page (Wayback snapshot 2026-09-16)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7470000), SSRN / J. Jacobs and A. Imas. `gaps/wb-ssrn-abstract-20260916175233.txt` | link only | `deepmind_pages` = 45 |
| [Economic Policy for AGI (essay)](https://institute.deepmind.com/essays/economic-policy-for-agi), J. Jacobs and A. Imas, DeepMind Institute (16 Sept 2026). `rivals/deepmind-essay.txt` | link only | `deepmind_ubc_durability_transformation` = 93.5 |

### Triggered insurance, wage support and job plans

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [H.Res. 1554 (119th Congress): Recognizing the duty of the Federal Government to create a Federal job guarantee](https://www.congress.gov/119/bills/hres1554/BILLS-119hres1554ih.htm), Rep. A. Pressley; U.S. House of Representatives. `gaps/f01-hres1554-pressley-job-guarantee.txt` | public domain | `job_guarantee_anyone` (wording); `job_guarantee_wage_adjusted` (wording); `job_guarantee_wage_per_hour` = 25 |
| [The Job Guarantee: Design, Jobs, and Implementation (Working Paper No. 902)](https://www.levyinstitute.org/pubs/wp_902.pdf), P. Tcherneva, Levy Economics Institute (2018). `gaps/f01-tcherneva-levy-wp902-2018.txt` | link only | `tcherneva_cost_high` = 2.4; `tcherneva_cost_low` = 1.3; `tcherneva_wage_per_hour` = 15; `tcherneva_workers_high_m` = 16; `tcherneva_workers_low_m` = 11 |
| [S. 5664 (119th Congress): bill to provide for the retraining and support of workers displaced by AI](https://www.congress.gov/119/bills/s5664/BILLS-119s5664is.htm), Sens. B. Schatz and C. Booker; U.S. Senate. `gaps/f01-s5664-future-of-workers-act.txt` | public domain | `schatz_booker_top_rate` = 8; `schatz_booker_wage_topup` = 75 |
| [Stability and Opportunity for Workers Act: section-by-section](https://www.finance.senate.gov/wp-content/uploads/2026/10/102326_stability_and_opportunity_for_workers_act_section-by-section.pdf), U.S. Senate Committee on Finance (Sen. R. Wyden). `gaps/f14-wyden-sowa-section-by-section.txt` | public domain | `wyden_ui_replacement` = 75 |
| [A detailed, affordable plan for transition insurance in the AI era](https://www.brookings.edu/articles/a-detailed-affordable-plan-for-transition-insurance-in-the-ai-era/), R. Litan, Brookings Institution. `gaps/f06-brookings-transition-insurance.txt` | link only | `litan_cost_bn` = 60 |
| [S. 5384 (119th Congress): Thirty-Two Hour Workweek Act](https://www.congress.gov/119/bills/s5384/BILLS-119s5384is.htm), Sen. B. Sanders; U.S. Senate. `gaps/f11-s5384-thirty-two-hour-workweek-act.txt` | public domain | `sanders_32_hours` = 32 |
| [Anthropic's Economic Policy Framework (June 2026)](https://www.anthropic.com/policy-on-the-ai-exponential/epf), Anthropic. `rivals/anthropic-epf.txt` | link only; manual download | `anthropic_not_ready` (wording); `anthropic_tier1_unemployment` = 5; `anthropic_tier2_unemployment` = 10 |

### Taxes on AI, compute and robots

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [H.R. 10044 (119th Congress): AI Tax and Work Protection Act](https://www.govinfo.gov/content/pkg/BILLS-119hr10044ih/html/BILLS-119hr10044ih.htm), Rep. G. Casar; U.S. House of Representatives (via govinfo). `rivals/casar-hr10044-bill.txt` | public domain | `casar_token_rate` = 2 |
| [Make AI Work for Americans Act (S. 5518): section-by-section](https://www.kelly.senate.gov/wp-content/uploads/2026/09/Make-AI-Work-For-Americans-Act-Section-by-Section.pdf), Office of Sen. M. Kelly. `gaps/f03-kelly-s5518-section-by-section.txt` | public domain | `kelly_data_tax_dollars` = 1.1; `kelly_ui_replacement` = 75 |
| [New Jersey Senate Bill No. 4712 (222nd Legislature): tax on AI computer processing](https://pub.njleg.gov/bills/2026/S5000/4712_I1.HTM), New Jersey Legislature. `gaps/f03-nj-s4712-ai-compute-tax.txt` | public domain | `nj_compute_tax_rate` = 10 |
| [Should Robots Be Taxed? (NBER Working Paper 23806)](https://www.nber.org/system/files/working_papers/w23806/w23806.pdf), J. Guerreiro, S. Rebelo and P. Teles. `gaps/f03-guerreiro-rebelo-teles-w23806.txt` | link only | `grt_robot_tax_2018` = 5.1 |

### Ownership stakes and public wealth funds

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [Citizens' Equity: A Democratic Response to AI-Driven Wealth Concentration (executive summary)](https://citizensequity.org/docs/CE-exec-summary.pdf), Garman, citizensequity.org. `gaps/f09-garman-ce-exec-summary.txt` | open license (CC BY-NC-SA 4.0 (stated in the document)) | `citizens_equity_high_rate` = 10; `citizens_equity_low_rate` = 6; `citizens_equity_mid_rate` = 8; `citizens_equity_own_payout_high` = 1556; `citizens_equity_own_payout_low` = 700 |
| [Citizens' Equity: Capital Democratization as a Policy Response to AI-Driven Labor Displacement (article, v3)](https://citizensequity.org/docs/CE-article-V3.pdf), Garman, citizensequity.org. `gaps/f09-garman-ce-article-v3.txt` | link only | `garman_non_transferable` (wording) |
| [Citizens' Equity: A Plan to Manage the AI Revolution Better Than We Managed the Industrial Revolution (monograph)](https://citizensequity.org/docs/CE-monograph.pdf), Garman, citizensequity.org. `gaps/f09-garman-ce-monograph.txt` | open license (CC BY-NC-SA 4.0 (stated in the document)) | `garman_account_cannot_be_sold` (wording) |
| [The Windfall Clause: Distributing the Benefits of AI for the Common Good](https://cdn.governance.ai/Windfall-Clause-Report.pdf), C. O'Keefe, P. Cihon, B. Garfinkel, C. Flynn, J. Leung, A. Dafoe; Centre for the Governance of AI (2020). `gaps/f05-windfall-clause-report-2020.txt` | link only | `windfall_clause_top_bracket` = 50 |
| [Investing in the public benefit](https://www.anthropic.com/news/public-benefit-fund), Anthropic (18 Oct 2026). `gaps/f05-anthropic-public-benefit-fund-2026.txt` | link only | `anthropic_fund_initial_share` = 5 |
| [S. 4825 (119th Congress): American A.I. Sovereign Wealth Fund Act](https://www.govinfo.gov/content/pkg/BILLS-119s4825is/html/BILLS-119s4825is.htm), Sen. B. Sanders; U.S. Senate (via govinfo). `rivals/sanders-s4825-bill.txt` | public domain | `sanders_authorized_not_ordered` (wording); `sanders_equity_share` = 50; `sanders_payout_rule` = 5; `sanders_revenue_threshold_musd` = 200 |
| [American A.I. Sovereign Wealth Fund Act: summary](https://www.sanders.senate.gov/wp-content/uploads/AmericanAISovereignWealthFundActSummary.pdf), Office of Sen. B. Sanders. `rivals/sanders-summary.txt` | public domain | `sanders_own_fund_trillion` = 7; `sanders_own_payment` = 1000 |
| [Moore's Law for Everything](https://moores.samaltman.com/), S. Altman (16 March 2021). `rivals/altman-moores-law.txt` | link only | `altman_above_a_valuation` (wording); `altman_citizens_over_18` = 18; `altman_own_payment` = 13500; `altman_phase_in_gdp` = 50; `altman_rate` = 2.5 |
| [OpenAI proposes U.S. government own 5% stake to address political blowback](https://www.cnbc.com/2026/07/02/openai-proposes-us-government-own-5percent-stake-to-address-political-blowback.html), CNBC (2 July 2026). `rivals/cnbc-openai-5pct.txt` | link only | `openai_offer_not_agreed` (wording); `openai_offer_share` = 5; `openai_offer_value_bn` = 42.6 |
| [Redistributive Policies for the Times of Transformative AI (arXiv 2609.14750)](https://arxiv.org/abs/2609.14750), J. Growiec, K. Prettner and M. Szkróbka. `rivals/growiec-2609.14750.txt` | open license (CC BY 4.0 (arXiv record)) | `growiec_instrument` (wording) |
| [Public Finance in the Age of AI: A Primer (NBER Working Paper 34873)](https://www.nber.org/papers/w34873), A. Korinek and L. Lockwood (Feb 2026). `rivals/korinek-lockwood-w34873.txt` | link only | `korinek_lockwood_second_best` (wording) |

### Cash dividends and basic income

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [When AI Takes Our Jobs, It Should Also Pay Our Wages. The MOSAIC Model: A Rule-Based Negative Income Tax Funded by the AI Dividend](https://shapiraniv.com/publications/mosaic-model.pdf), D. Schreiber and N. Shapira, MOSAIC AI Policy Institute (Jan 2026). `gaps/f02-mosaic-schreiber-shapira-model.txt` | link only | `mosaic_floor_shekels_month` = 6750; `mosaic_poverty_line_shekels_month` = 3324; `mosaic_taper` = 50 |
| [The Freedom Dividend, Defined (FAQ)](https://2020.yang2020.com/what-is-freedom-dividend-faq/), Yang2020 campaign. `gaps/f16-yang-freedom-dividend-faq.txt` | link only | `yang_dividend_per_month` = 1000; `yang_vat_rate` = 10 |
| [Post on X: "Universal HIGH INCOME via checks issued by the Federal government ..."](https://x.com/elonmusk/status/2044990537145753894), E. Musk. `gaps/f07-musk-x-post-uhi.txt` | link only | `musk_universal_high_income` (wording) |
| [A Piece of the Machine](https://liambyrne.substack.com/p/a-piece-of-the-machine), L. Byrne MP, The Radical Centre (Substack). `gaps/f10-byrne-national-ai-dividend-fund.txt` | link only | `byrne_fund_bn_pounds` = 100 |
| [The AI Dividend: Preparing America for the AI Economy (policy summary)](https://www.alexbores.nyc/files/Bores-Dividend_Policy.pdf), A. Bores. `gaps/f08-bores-ai-dividend-policy.txt` | link only | `bores_no_numbers_modest_tax` (wording) |

### Growth pace (Clancy, Forecasting Research Institute)

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [How fast can a rich country grow?](https://mattsclancy.substack.com/p/how-fast-can-a-rich-country-grow), M. Clancy, What's New Under the Sun (Substack). `clancy/clancy.txt` | link only | `clancy_best_guess_slowdown` (wording); `clancy_career_years` = 40; `clancy_catchup_10yr` = 7.4; `clancy_catchup_20yr` = 6.5; `clancy_end_state_multiple` = 32; `clancy_freed_labor_reabsorbed` = 75; `clancy_fri_median_2050` = 3.5; `clancy_fri_tail` = 10; `clancy_growth_high` = 8; `clancy_growth_low` = 4; `clancy_hiring_freeze` (wording); `clancy_jones_tonetti_from` = 5; `clancy_jones_tonetti_to` = 15; `clancy_tasks_automated` = 95; `clancy_washout_growth` = 9; `clancy_years_high` = 40; `clancy_years_low` = 20 |
| [How fast can a rich country grow? (New Things Under the Sun, with appendices)](https://www.newthingsunderthesun.com/pub/7er9kgur), M. Clancy, New Things Under the Sun. `clancy/nts-7er9kgur.txt` | open license (CC BY 4.0 (stated on the page)) | `clancy_appendix1_ai_only_high` = 4; `clancy_appendix1_ai_only_low` = 3; `clancy_appendix3_elasticity` = 0.2; `clancy_appendix4_cap_cost` (wording); `clancy_appendix4_wages` (wording) |
| [Forecasting the Economic Effects of AI (working paper page)](https://forecastingresearch.org/research/economic-effects-of-ai), Forecasting Research Institute (rev. 20 May 2026). `fri/fri-page.txt` | link only | `fri_adoption_may_lag` (wording); `fri_economists` = 69; `fri_prob_moderate` = 47.4; `fri_prob_rapid` = 14.0; `fri_prob_slow` = 38.6; `fri_rapid_growth_2050_high` = 7.0; `fri_rapid_growth_2050_low` = 1.0; `fri_rapid_growth_2050_median` = 3.5; `fri_rapid_growth_2050_pooled_90th` = 8.43; `fri_unconditional_growth` = 2.5 |

### Plan G, land and resource rents

| Source | Status | Claims checked (id = value) |
|---|---|---|
| [Plan G: Avoiding Permanent Techno Feudalism (article text)](https://blog.landeconomics.org/p/plan-g-avoiding-permanent-techno), J. L. Amadé Hill Edwards and L. Doucet, Progress and Poverty (Center for Land Economics). `plan-g/plan-g.txt` | link only | `planG_equal_global_dividend` (wording); `planG_fifty_cents` = 50; `planG_land_value_tax` (wording); `planG_permit_revenue_trillion` = 180; `planG_replaces_taxes` (wording); `planG_severance` (wording); `planG_space_leases` (wording); `planG_thirty_cents` = 30; `planG_treaty_year` = 2029 |
| [Plan G: Avoiding Permanent Techno Feudalism (page HTML, for the byline)](https://blog.landeconomics.org/p/plan-g-avoiding-permanent-techno), J. L. Amadé Hill Edwards and L. Doucet, Progress and Poverty (Center for Land Economics). `plan-g/page.html` | link only | `planG_author_meta` (wording); `planG_author_second` (wording) |
| [Total natural resources rents (% of GDP), United States (indicator NY.GDP.TOTL.RT.ZS)](https://data.worldbank.org/indicator/NY.GDP.TOTL.RT.ZS?locations=US), World Bank, World Development Indicators. `land/worldbank-us-natural-resource-rents.json` | open license (CC BY 4.0 (World Bank open data terms)) | `worldbank_us_resource_rents_2020` = 0.33; `worldbank_us_resource_rents_2021` = 1.28 |
| [New Estimates of Value of Land of the United States](https://www.bea.gov/research/papers/2015/new-estimates-value-land-united-states), W. Larson, U.S. Bureau of Economic Analysis (2015). `land/bea-larson-2015.txt` | public domain | `larson_land_value_2009_trillion` = 23 |
| [Standard on Ratio Studies (approved Sept 2026)](https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf), International Association of Assessing Officers. `land/round8/iaao-standard-on-ratio-studies.txt` | link only | `iaao_cod_vacant_high` = 20; `iaao_cod_vacant_low` = 10; `iaao_level_high` = 1.1; `iaao_level_low` = 0.9 |
| [Oil and Gas Royalties: A Comparison of the Share of Revenue Received from Oil and Gas Production by the Federal Government and Other Resource Owners (GAO-07-676R)](https://www.gao.gov/assets/gao-07-676r.pdf), U.S. Government Accountability Office (1 May 2007). `land/round8/gao-07-676r.txt` | public domain | `gao_take_among_lowest` (wording); `gao_take_gulf_of_mexico` = 43; `gao_take_norway` = 76 |
| [Assessing the Theory and Practice of Land Value Taxation (Policy Focus Report)](https://lincolninst.edu/publications/policy-focus-reports/assessing-theory-practice-land-value-taxation), R. F. Dye and R. W. England, Lincoln Institute of Land Policy (2010). `land/round8/lincoln-dye-england-2010.txt` | link only; manual download | `lincoln_land_values_not_always_accurate` (wording); `lincoln_pittsburgh_assessments` (wording) |
