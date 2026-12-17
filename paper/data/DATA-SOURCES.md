# Data sources

Every file under `paper/data/`, where it came from, its terms, and whether the repository ships it.
Licenses were checked on 8 December 2026 against the publishers' own pages, cited below.

Summary:

| Group | Files the code reads | Terms | Verdict |
|---|---|---|---|
| Plan A explorer output (`explorer_*.json`) | 3 | No license published. The explorer page carries a banner: "Work-in-progress draft — do not share without permission from romeo@ai-futures.org". | **Not shipped** until the authors give permission (they have been asked). The model cannot run without these three files: get them with `tools/fetch_explorer.py` (see below). |
| World Inequality Database via Our World in Data (`raw/owid_*.csv`) | 4 | Our World in Data: CC BY 4.0 for its own processing; its metadata records WID's license as CC BY 4.0. | **Ship** the 4 files, with attribution. `fetch_data.py` re-downloads them. |
| Federal Reserve Distributional Financial Accounts (`raw/dfa*`) | 1 | Public domain ("Unless otherwise indicated, information on Board's website is in the public domain and may be copied and distributed without permission. Please cite to the Board as the source"). | **Ship** `dfa-networth-levels.csv`. Leave out the 3 unused DFA files. |
| Federal Reserve Survey of Consumer Finances 2025 (not shipped) | 0 | Public domain (the Board's disclaimer, as for the Distributional Financial Accounts). | **Not shipped.** The example households' holdings are typed into `paper/code/site_arm.py` (`AM["HOLD"]`) with the survey figures they come from; `tools/scf_groups.py` re-derives them from the public extract. The personal finder's savings and balance-sheet mix by age and income ships as `scf_mix_2025.json` (a summary the repository derives, not the survey file); `tools/scf_mix.py` re-derives it. See section 3a. |
| Everything else in `raw/` | 0 | — | **Not needed; leave out** (44 files: 38 failed downloads holding a 404 message, 2 duplicates, 4 unused series). |

## 1. The Plan A authors' explorer output

The Plan A authors (AI Futures Project) publish an interactive Economic Growth Explorer at
<https://ai-2040.com/econ-explorer/index.html>, linked from the supplement
<https://ai-2040.com/supplements/econ-explorer> (by Romeo Dean). It is a client-side JavaScript application:
the model runs in the browser. The three files below are that application's computed output, saved from a
browser session on 1 December 2026. They are not downloadable from anywhere.

**This repository does not redistribute them** (they are listed in `.gitignore`), because the explorer page asks
that it not be shared without the authors' permission and no permission is on record. The authors have been
asked; if they agree, a later commit will add the files with a credit line. Until then, get them in one of two ways:

- `python3 tools/fetch_explorer.py --from DIR` copies the three files from a folder you have (for example a copy
  the maintainers sent you) and checks each sha256 against the table below; this reproduces the published results
  exactly.
- `python3 tools/fetch_explorer.py` regenerates them from the live explorer in a headless browser (needs the
  `playwright` package and its Chromium), or follow the browser-console recipe below by hand. The live explorer has
  been revised since 1 December 2026: a capture on 11 December 2026 matched every check value and every number in
  the two sweep files to rounding, but the dump carried four new land fields per year and one changed value
  (`profit` in 2035), so its sha256 differs and `results.json` can differ from the committed one.

`make` stops at once, with these instructions, when any of the three files is missing.

| File | Size | sha256 | What it is | Read by |
|---|---|---|---|---|
| `explorer_planA_dump.json` | 692,628 B | `c755dca2d3145414b3d074ed49f5ff1b5df0f1cc7751b0d094ca742d6cba92c1` | The "AI 2040 Plan A Scenario" preset, US region, default inputs. Keys: `us` (16 yearly rows, 2025 to 2040, 102 fields each: output, capital, labor, factor shares, prices, permit revenue, dividend per person), `cost` (16 rows of the world cost-side and permit model), `inputs` (all 481 input fields on the page), `params` and `costSideParams` (the parameter objects), `dist` and `distShape` (the income-distribution block: 109 households a year, percentiles 1 to 99 and the top percentile in tenths), `gwp` (output by region), `region`. | `planA.py` (`load_explorer`), `run_all.py`, `run_part2.py`, `referee_checks.py`, `round2_arm.py`, `site_arm.py`, `planA_timing_example.py` |
| `explorer_sigma_sweep.json` | 17,320 B | `1c2c14ed7e098bd65326101c983f5c0eaf6a86ed6a23e40a994ace9259dee56d` | The same preset and region re-run with the capital-labor elasticity (input `sigma_K`, shown as σ_Y) at 1.1, 1.0, 0.8, 0.6, 0.5 and 0.3. For each: 16 rows of year, output `Y`, interest rate `r`, permit revenue `tax`, dividend `ubi`, human share `hs`, capital share `ks`, capital `K`. | `referee_checks.py` |
| `explorer_sigma_detail.json` | 31,174 B | `a2a25d863c155e87c9400ccb82219d486aef3a257acee7151fa911f9564f24d9` | More detail for elasticities 1.1, 0.5 and 0.3: US rows (output, AI and robot shares, permit revenue, quantities) and the cost-side rows. | `referee_checks.py` |

Check values: in `explorer_planA_dump.json` the US dividend per person is 44,600 dollars in 2032 and
977,989 in 2035; in the sweep, 2035 US output is 343.6 trillion dollars at elasticity 1.1 and 92.4 trillion at 0.5.

**Terms.** No license, terms of use or code repository was found for the explorer: none in the page source,
none on ai-2040.com, none in a web search. The live page (fetched 8 December 2026) still shows the banner
"Work-in-progress draft — do not share without permission from romeo@ai-futures.org", although the page is
linked from the published Plan A supplements and open to anyone.

**Assessment.** The files are numbers: model outputs for the authors' default inputs, plus the input values
themselves. Under U.S. law, numerical results and facts are generally not copyrightable expression (*Feist v.
Rural*, 1991), and the site and paper already publish many of these figures. But the banner is an explicit
request not to share, and the authors are identifiable and reachable. Decision: the repository does not ship the three JSON
files until the authors agree; it ships the fetch and regeneration path instead, and the authors have been asked
whether they object to publishing them (their output, credited to them, used to check their figures). In either case **do not ship the explorer's JavaScript source** (not kept in this repository):
code is copyrightable expression and carries no license.

**The model cannot run without these files.** `planA.py` loads `explorer_planA_dump.json` at import and the
growth calibration, the permit timing example and the land share all read it.

### Regenerating the explorer files

`tools/fetch_explorer.py` (no `--from`) automates the steps below. The exact capture script was not kept. The steps below reproduce the structure of the files; check the result
against the check values above. The live explorer has been revised since 1 December 2026 (its changelog is at
<https://ai-2040.com/about>), so a fresh capture can differ in the numbers, and `results.json` would change with it.

1. Open <https://ai-2040.com/econ-explorer/index.html> in a desktop browser.
2. Click **AI 2040 Plan A Scenario**, select region **US**, click **Run Explorer**, and wait for the charts.
3. Open the browser's developer console and run:

```js
// explorer_planA_dump.json
(() => {
  const s = window._lastRunState;                       // set by the explorer after each run
  const inputs = {};
  document.querySelectorAll("input[id], select[id]").forEach(el => {
    inputs[el.id] = (el.type === "checkbox" || el.type === "radio") ? el.checked : el.value;
  });
  const out = { us: s.results, cost: s.costResults, inputs, gwp: s.gwpBreakdown,
                params: s.params, costSideParams: s.costSideParams, region: s.region };
  copy(JSON.stringify(out));                            // paste into paper/data/explorer_planA_dump.json
})();
```

4. Elasticity sweep: for each value in 1.1, 1.0, 0.8, 0.6, 0.5, 0.3, set the **σ_Y (K-L elasticity)** field
   (`sigma_K`) to the value, click **Run Explorer**, and record for each year of `window._lastRunState.results`
   the fields `year, Y_predicted (as Y), r, _cap_trade_tax (as tax), ubi_per_person (as ubi), human share (hs),
   capital_share (ks), K_predicted (as K)`, under the key of the elasticity, with `region: "us"` and `sigma`.
   For `explorer_sigma_detail.json`, keep the `us` rows and `cost` (`window._lastRunState.costResults`) for
   1.1, 0.5 and 0.3.

Note: the snippet does not capture the dump's `dist` block, which the model also reads (`run_all.py` uses its
households and reported Gini). It holds 16 yearly entries with the fields listed in `distShape`:
`year, households, participation_rate, ubi_per_person, gini_income, gini_wealth, cum_savings`; each
`households` list has 109 entries (`percentile, wage, capital, ai, robot, land, trust, ubi, total, networth`).
It comes from the explorer's income-distribution module (`computeIncomeDistribution` in its code, run with the
distribution option switched on); where the running page keeps it depends on the explorer version, so locate it
in the console and add it as `dist` and `distShape`. The model reads the `us`, `cost`, `inputs` and `dist`
blocks. Check the regenerated files by running the model and comparing `results.json`.

## 2. World Inequality Database via Our World in Data

Pre-tax and post-tax US income shares, 1913 to 2024, from the World Inequality Database (WID.world) as
processed and republished by Our World in Data (OWID). Downloaded 1 December 2026; on 8 December 2026 the
publisher's files were byte-identical to these.

| File | Source URL | Used |
|---|---|---|
| `raw/owid_income-share-distribution-before-tax-wid.csv` | <https://ourworldindata.org/grapher/income-share-distribution-before-tax-wid.csv?v=1&csvType=full&useColumnShortNames=true> | yes: top 1%, next 9%, middle 40%, bottom 50% (`load_wid`) |
| `raw/owid_income-share-distribution-after-tax-wid.csv` | <https://ourworldindata.org/grapher/income-share-distribution-after-tax-wid.csv?v=1&csvType=full&useColumnShortNames=true> | yes: post-tax shares |
| `raw/owid_gini-coefficient-before-tax-wid.csv` | <https://ourworldindata.org/grapher/gini-coefficient-before-tax-wid.csv?v=1&csvType=full&useColumnShortNames=true> | yes: Gini |
| `raw/owid_rich_richest_0_1pct_share.csv` | <https://ourworldindata.org/grapher/incomes-of-the-richest.csv?v=1&csvType=full&useColumnShortNames=true&indicator=share&quantile=richest_0_1pct&welfare_type=before_tax> | yes: top 0.1% share |

**Terms.** OWID's FAQ (<https://ourworldindata.org/faqs>): data "produced by us falls under our permissive CC
BY license"; data from third parties "is subject to the license terms of those providers". These series are
labeled "World Inequality Database (WID.world) (2026) – with major processing by Our World in Data", and the
indicator metadata (`https://api.ourworldindata.org/v1/indicators/1290262.metadata.json`) records the origin's
license as `{"name": "CC BY 4.0", "url": "https://wid.world/"}`. WID.world itself publishes no terms page that
could be found (`https://wid.world/terms-of-use/` returns 404). One third-party data host describes WID data as
CC BY-NC-SA 4.0; that is the only contrary indication found.

**Verdict: ship** the four files, with this credit: "World Inequality Database (WID.world) (2026) – with major
processing by Our World in Data. CC BY 4.0." `fetch_data.py` re-downloads them and reports whether they still
match. (If the maintainers prefer zero risk on the WID point, the four files can be left out and fetched with
`fetch_data.py`; every one has a direct URL.)

## 3. Federal Reserve Distributional Financial Accounts

Quarterly U.S. household wealth by wealth group, 1989:Q3 to 2026:Q2. Overview page:
<https://www.federalreserve.gov/releases/z1/dataviz/dfa/index.html> (last updated 18 September 2026).
Byte-identical to the publisher's files on 8 December 2026.

| File | Source URL | Used |
|---|---|---|
| `raw/dfa-networth-levels.csv` | <https://www.federalreserve.gov/releases/z1/dataviz/download/dfa-networth-levels.csv> | yes: net worth and home mortgages by wealth group, latest quarter (`load_dfa`) |
| `raw/dfa-networth-shares.csv` | <https://www.federalreserve.gov/releases/z1/dataviz/download/dfa-networth-shares.csv> | no |
| `raw/dfa-income-levels.csv` | <https://www.federalreserve.gov/releases/z1/dataviz/download/dfa-income-levels.csv> | no |
| `raw/dfa.zip` | <https://www.federalreserve.gov/releases/z1/dataviz/download/zips/dfa.zip> (the full data set) | no |

**Terms.** Federal Reserve Board disclaimer (<https://www.federalreserve.gov/disclaimer.htm>): "Unless otherwise
indicated, information on Board's website is in the public domain and may be copied and distributed without
permission. Please cite to the Board as the source of the information."

**Verdict: ship** `dfa-networth-levels.csv` with the credit "Board of Governors of the Federal Reserve System,
Distributional Financial Accounts". The other three are not needed; leave them out.

## 3a. Federal Reserve Survey of Consumer Finances, 2025

What the example households own: the professional who loses the job, the 22-year-old who loses a first job, the mid-wage
worker used for gap years, and the retiree. Summary extract `SCFP2025.csv` from
<https://www.federalreserve.gov/econres/files/scfp2025excel.zip> (survey released 9 October 2026; overview
<https://www.federalreserve.gov/econres/scfindex.htm>). The file is not shipped. The figures it gives are typed into
`AM["HOLD"]` in `paper/code/site_arm.py`, each with its group, median and mix in a comment, and reported under
`site/asset_mix` in `paper/results.json`.

To re-derive them: download the zip, unpack `SCFP2025.csv` into `sources/scf2025/extract/`, and run
`python tools/scf_groups.py` (needs pandas). For each group it prints the weighted median net worth and the mix of a typical
member's balance sheet (members between the 25th and 75th percentile of net worth in the group). Groups: professional, wage
200 to 300 thousand dollars and head aged 40 to 54 (also 30 to 39, a stated variant); 22-year-old, head aged 20 to 25 with a
wage of 20 to 50 thousand dollars; mid-wage worker, families between the 40th and 60th income percentile with wages; retiree,
retired head aged 65 to 79 with Social Security and pension income of 15 to 45 thousand dollars.

The home page's personal finder reads `paper/data/scf_mix_2025.json` (shipped): for six age bands and six family-income
bands, the cell's median income, median net worth and the balance-sheet mix of a typical member, by the same rule. The
finder uses it to guess what a reader's savings are made of (and, when the reader leaves savings blank, how much they are).
`paper/code/personal_arm.py` reads only this file, never the survey extract. To re-derive it:
`python tools/scf_mix.py sources/scf2025/extract/SCFP2025.csv paper/data/scf_mix_2025.json` (needs pandas).

The split of every wealth group's net worth into housing and everything else is read from `raw/dfa-networth-levels.csv`
(real estate less home mortgages over net worth, latest quarter), the file in section 3.

## 4. Files in `raw/` that the code does not read

Not needed; leave out.

- **38 failed downloads**, each 34 bytes containing `{"status":404,"error":"Not found"}`:
  `owid_average-income-of-the-richest-01-before-tax-wid.csv`, `owid_income-share-bottom-50-after-tax-wid.csv`,
  `owid_income-share-bottom-50-before-tax-wid-extrapolations.csv`, `owid_income-share-bottom-50-before-tax-wid.csv`,
  `owid_income-share-distribution-before-tax-wid-extrapolations.csv`, `owid_income-share-of-poorest-50-before-tax-wid.csv`,
  `owid_income-share-of-the-bottom-50-before-tax-wid.csv`, `owid_income-share-of-the-richest-01-before-tax-wid.csv`,
  `owid_income-share-of-the-top-0-1-before-tax-wid.csv`, `owid_income-share-of-the-top-01-before-tax-wid.csv`,
  `owid_income-share-poorest-50-before-tax-wid.csv`, `owid_income-share-richest-0-1-before-tax-wid.csv`,
  `owid_income-share-richest-01-before-tax-wid.csv`, `owid_income-share-top-0-1-before-tax-wid-extrapolations.csv`,
  `owid_income-share-top-0-1-before-tax-wid.csv`, `owid_income-share-top-0.1-before-tax-wid.csv`,
  `owid_income-share-top-01-before-tax-wid.csv`, `owid_income-share-top-01-wid.csv`,
  `owid_income-share-top-1-after-tax-wid-extrapolations.csv`, `owid_income-share-top-1-after-tax-wid.csv`,
  `owid_mean-income-before-tax-wid.csv`, `owid_median-income-before-tax-wid-extrapolations.csv`,
  `owid_median-income-before-tax-wid.csv`, `owid_p90-p50-ratio-before-tax-wid.csv`, `owid_p99-9-p50-ratio-before-tax-wid.csv`,
  `owid_palma-ratio-s90-s40-ratio-before-tax-wid.csv`, `owid_rich_richest_0.1pct_avg.csv`, `owid_rich_richest_0.1pct_share.csv`,
  `owid_rich_richest_0.1pct_thr.csv`, `owid_rich_richest_01pct_avg.csv`, `owid_rich_richest_01pct_share.csv`,
  `owid_rich_richest_01pct_thr.csv`, `owid_rich_richest_0_01pct_avg.csv`, `owid_rich_richest_0_01pct_share.csv`,
  `owid_rich_richest_0_01pct_thr.csv`, `owid_share-of-income-top-0-1-before-tax-wid.csv`,
  `owid_threshold-income-marking-the-richest-1-before-tax-wid.csv`, `owid_top-1-share-of-income-before-and-after-tax.csv`.
- **2 duplicates**: `owid_rich_richest_0_1pct_avg.csv` and `owid_rich_richest_0_1pct_thr.csv` are byte-identical
  copies of `owid_rich_richest_0_1pct_share.csv` (top 0.1% share, not averages or thresholds).
- **4 unused series**: `owid_income-share-top-1-before-tax-wid.csv`, `owid_income-share-top-1-before-tax-wid-extrapolations.csv`,
  `owid_income-share-top-10-before-tax-wid.csv`, `owid_wealth-share-richest-1-percent.csv`. (The three unused DFA files
  are listed in section 3.)

## Re-downloading

```
python3 data/fetch_data.py --dry-run     # list URLs and targets
python3 data/fetch_data.py               # download the 5 files into paper/data/raw/ and compare hashes
```
