# CHANGELOG

Entries are newest first. Earlier versions of every file are not shipped; they are in the project history. Internal notes, verdict memos, plain-language summaries and the patch scripts used during each pass are not shipped either; where an entry below refers to them, it says so. A short section at the end, "Standing rules and withdrawn claims", quotes the withdrawn wording that lived only in those internal memos, so that every withdrawn claim the site's verifier checks is anchored in this file.

---

## 2026-12-08: Public repository prepared

The review covers only plans publicly offered by professionals and organizations.

**Keys renamed** (values unchanged; the old names carried a personal attribution, shown here as `…`):

- `site/bridge_rule_check/rules/…_rate_no_cap` → `site/bridge_rule_check/rules/larger_bridge_no_cap`
- `site/bridge_rule_check/rules/…_rate_same_cap` → `site/bridge_rule_check/rules/larger_bridge_same_cap`

**Keys removed** (figures taken from a document that is not a published proposal):

- `site/sources_read/…_bridge_rate` (the whole entry: value, pattern, file, context, found_in_saved_text)
- `comparison_referee/bridge_arithmetic/READ` and `comparison_referee/bridge_arithmetic/DERIVED` (eleven leaves; the model's own cost figures under `comparison_referee/bridge_arithmetic` stay)

**Re-sourced:** the 75 percent rate of the larger wage bridge (`BRIDGE_ALT_RHO` in `code/site_arm.py`) is now sourced to the Kelly (S. 5518) and Wyden 2026 Senate bills, both of which pay 75 percent of weekly earnings in unemployment insurance for at least 26 weeks. The open-ended 75 percent bridge the model runs (no cap, no end date) is a modeling variant, not a published proposal; the stand-alone page that presented it has been removed from the site.

**Labels:** two descriptive strings lost a personal attribution: `comparison/plans/bridge` now reads "75% wage-linked bridge", and `site/plan_labels/bridge` now describes an open-ended wage-replacement bridge at 75 percent that is not a published proposal.

**No other number changed.** A before/after diff of every `results.json` value (142,674 leaves before, 142,658 after; the 16 removed leaves are the two groups above) shows zero numeric changes among surviving keys, after mapping the two renamed keys.

**This changelog** was rewritten for publication: passages that introduced or compared a document that is not a published proposal were reworded neutrally or dropped, references to internal files were made generic, and spelling was made American. The substance of every model change, correction and withdrawn claim below is kept.

---

## 2026-12-07: round eight, the land figure and the land part

Statement withdrawn from the composite page: "No shares are taken and no land is taxed directly, so the two questions we raise about the Sanders bill and Altman's fund do not arise." With its land part the composite taxes land; short form in withdrawn_claims.json: no land is taxed directly.

Three decisions taken for the review on 7 December 2026: (1) correct the land figure in the main runs; (2) the composite design adds a tax on land and resource rents; (3) the fifth world keeps the name "Slow adoption". `make` is still the single rebuild and passes (verifier PASS; 143 READ figures found in the saved sources).

### What was wrong, and since when

The growth block calibrates the fixed factor (land, energy, materials) to earn 21.0 percent of income in 2025 (`phi` is set so that the explosive world grows at the authors' pace). Published accounts measure 12.5 percent: land rent 6.8 (READ, the Plan A authors' explorer, 2025) plus energy spending 5.7 (READ, EIA 2023). Since section 13 (the comparative arm, 1 December) every tax that falls on fixed-factor income has been computed on the calibrated figure: Altman's land levy (6.8/12.5 of it, so 11.4 percent of income against a sourced 6.8), his share levy and every other equity stake (40 percent of it), and the composite's tax on capital income (all of it). Found in round 2 (7 December, `land_base_note`); neither main run was changed then.

### The correction (decision 1)

- `compare.py`: `CP["Z_MEASURED_BASE"] == "all"` makes `wd["Zt"]`, the fixed-factor income a tax can reach, equal to the measured 12.5 percent of 2025 income in EVERY world, growing in step with the model's fixed-factor income (ASSUMED). The default (False) is unchanged, so sections 13 to 15 of the paper reproduce exactly: every key of results.json outside `site` is identical to the version before this round (checked key by key).
- `site_arm.py` switches it on for the whole site arm and restores it at the end. The 8.5 points of income the model has above the measured figure stay with their owners untaxed (ASSUMED; no published account says who earns them). The runs on the old base are kept under `site/land_correction/before` and `site/slow_adoption/land_correction_before`.
- One land and resource rent base for every land tax on the site (`_land_base` in site_arm.py): land rent 6.8 percent of income in 2025 (READ, the Plan A authors' explorer; cross-checked against Larson's $23 trillion of land in 2009 at the explorer's 4.5 percent yield), natural-resource rents 1.28 percent (READ, World Bank, United States, 2021, the top of 0.33 to 1.28 over 2018 to 2021). Both grow with the model's fixed-factor income (ASSUMED: land and resources keep their share of it).
- Touched by the correction: Altman's fund (land levy and the fixed-factor part of his share levy), the composite and the composite with a cap, Citizens' Equity, the bought wealth fund, the matched-scale versions of each. Plan G and the stand-alone land tax were already on the sourced base; what changed for them is that they now leak (below). Unchanged in every figure: no plan, Plan A, Sanders, OpenAI's gift, the tiers, the open-ended wage bridge run (`bridge`), UBS, FALC, the negative income tax, the job guarantee.
- NOT re-run on the corrected base: the paper's sections 13 to 15 (comparison, referee, collectability). The site takes only its levy-leakage curves from them; those curves weight land, machines and other capital by the old base mix and were left as they were.

### The land part of the composite (decision 2)

- `SP_OWN["pick"]` and `["safety_pick"]` carry a hook, `_mk_land_part`: a tax of 50 percent of land and resource rents from 2029, paid into the same check. Reason for 50: a parcel must be assessed at twice its true value before the tax exceeds what the land earns (ASSUMED; the IAAO standard accepts a dispersion of 10 to 20 percent for vacant land, READ). Low alternative: Altman's 2.5 percent of value a year, which is 2.5/(yield + 2.5) of the rent, 38 percent at a 4 percent yield. High alternative: 85 percent (round 2's figure, ours).
- No double taxing: the land tax paid is deducted before the 25 percent tax on capital income is worked out.
- Leakage on every land tax (composite, Plan G, the stand-alone tax, the full land tax tried on Altman's fund): 5 / 19 / 47.5 percent uncollected in the low / central / high case = 1 - (1 - exemptions)(1 - assessment shortfall), with exemptions 0 / 10 / 30 percent (the same as the capital tax and the permits) and assessment shortfall 5 / 10 / 25 percent (central READ from the IAAO's acceptable valuation level of 0.90 to 1.10; low and high ASSUMED). Before this round every land tax assumed nothing escaped. The capital tax's figures at 25 percent are 6.9 / 30.3 / 59.6.
- Matched scale: the composite's two rates are scaled together (land rate kept at twice the capital rate).
- New keys: `site/composite_land_part` (rates, leakage, outcomes without the land part and at the low and high rates, paired with-over-without, central-case shares), `site/land_correction`, `site/land_tax/paired_composite_without_land_part_vs_altman` and three more paired tables, the same under `site/slow_adoption`. Removed: `site/land_tax/outcomes/composite_with_land_tax`, `altman_land_levy_on_sourced_base` and the two paired tables built on them (the first is now the main composite; the second is now Altman's main run).
- New sources saved under `sources/land/round8/` and checked on every build: IAAO Standard on Ratio Studies; Dye and England, Assessing the Theory and Practice of Land Value Taxation (Lincoln Institute, 2010); GAO-07-676R on government take from oil and gas.

### What the corrected runs show

1. The correction alone lowers both front-runners, most in the very fast world, and does not change their order. With only the correction made, Altman's fund is still ahead of the composite's tax and check in the very fast world in every paired run in 2035 and 2040. Round 2's note that his lead "does not survive" came from correcting his land levy alone.
2. On the corrected figure the land part still raises the composite's check in every world (by about 45 percent in the central case in 2030). For the middle adult that is worth 3 to 6 percent in the little-happens, fast and slow-adoption worlds, 49 to 90 percent in the very fast world in 2035, 13 to 21 percent in the explosive world in 2035, and nothing (0 to -4 percent by 2040) where jobs go and no boom comes. For someone on the bridge in the slower worlds it adds nothing in the first years, because the bridge is netted against the check.
3. With its land part the composite is ahead of Altman's fund for the middle adult in every paired run in 2030 and 2035 in all four 2040 worlds; by 2040 the order is mixed in all four. At matched scale Altman's fund is ahead in the very fast world in every paired run in 2035 and 2040. In the slow-adoption world the two are level through 2040 and Altman's fund is ahead in every paired run in 2050 and 2060. "Tax or shares is not settled" still describes it.
4. The stand-alone land tax (85 percent) is ahead of Altman's fund for the middle adult in every paired run in 2030 and 2035 and mixed by 2040; against the composite with its land part it is behind early and ahead in the very fast world in 2035 and 2040; behind both by 2060 in the slow-adoption world.
5. The wage bridge still pays nothing to someone never hired (`bridge_reach_check/bridge_reaches_never_hired` is false).

### Before and after

**the middle adult, 2035, multiple of 2025 income (own scale, full range)**

| World | Composite before | Composite, corrected, no land part | Composite now (with land part) | Altman before | Altman now | Land tax alone before | now | Plan G before | now |
|---|---|---|---|---|---|---|---|---|---|
| Little happens | 1.07 to 1.32 | 1.05 to 1.28 | 1.09 to 1.34 | 1.06 to 1.28 | 1.04 to 1.24 | 1.08 to 1.28 | 1.04 to 1.28 | 1.01 to 1.28 | 1.0 to 1.28 |
| Fast | 1.32 to 1.64 | 1.29 to 1.59 | 1.34 to 1.65 | 1.3 to 1.57 | 1.28 to 1.53 | 1.34 to 1.59 | 1.29 to 1.59 | 1.21 to 1.57 | 1.2 to 1.57 |
| Very fast | 0.822 to 2.08 | 0.584 to 1.53 | 1.11 to 2.31 | 0.98 to 2.23 | 0.672 to 1.61 | 1.33 to 2.44 | 0.793 to 2.44 | 0.533 to 2.35 | 0.377 to 2.35 |
| Explosive | 5.19 to 10.6 | 4.78 to 9.65 | 5.7 to 11.1 | 4.41 to 8.29 | 4.22 to 7.91 | 5.65 to 9.81 | 4.6 to 9.81 | 1.91 to 6.98 | 1.75 to 6.98 |
| Slow adoption | 1.02 to 1.36 | 1.0 to 1.31 | 1.05 to 1.38 | 0.996 to 1.27 | 0.973 to 1.22 | 1.02 to 1.26 | 0.968 to 1.26 | 0.894 to 1.33 | 0.88 to 1.33 |

**the middle adult, 2040, multiple of 2025 income (own scale, full range)**

| World | Composite before | Composite, corrected, no land part | Composite now (with land part) | Altman before | Altman now | Land tax alone before | now | Plan G before | now |
|---|---|---|---|---|---|---|---|---|---|
| Little happens | 1.13 to 1.5 | 1.12 to 1.46 | 1.13 to 1.51 | 1.14 to 1.48 | 1.13 to 1.44 | 1.15 to 1.46 | 1.14 to 1.46 | 1.11 to 1.44 | 1.11 to 1.44 |
| Fast | 2.0 to 2.68 | 1.99 to 2.59 | 2.02 to 2.72 | 2.03 to 2.59 | 2.02 to 2.51 | 2.07 to 2.62 | 2.04 to 2.62 | 1.87 to 2.43 | 1.84 to 2.43 |
| Very fast | 0.397 to 2.23 | 0.309 to 1.6 | 0.505 to 2.5 | 0.498 to 2.68 | 0.369 to 1.87 | 0.594 to 2.71 | 0.397 to 2.71 | 0.29 to 2.7 | 0.237 to 2.7 |
| Explosive | 13.8 to 64.5 | 13.1 to 60.1 | 14.7 to 66.4 | 13.5 to 60.5 | 13.0 to 57.7 | 15.3 to 66.1 | 13.6 to 66.1 | 9.39 to 43.0 | 8.58 to 43.0 |
| Slow adoption | 0.886 to 1.49 | 0.876 to 1.42 | 0.898 to 1.53 | 0.915 to 1.47 | 0.904 to 1.4 | 0.937 to 1.37 | 0.914 to 1.37 | 0.796 to 1.33 | 0.793 to 1.33 |

**the 22-year-old who loses a first job, 2035, multiple of 2025 income (own scale, full range)**

| World | Composite before | Composite, corrected, no land part | Composite now (with land part) | Altman before | Altman now | Land tax alone before | now | Plan G before | now |
|---|---|---|---|---|---|---|---|---|---|
| Little happens | 0.484 to 0.484 | 0.484 to 0.484 | 0.484 to 0.484 | 0.221 to 0.343 | 0.221 to 0.271 | 0.234 to 0.33 | 0.22 to 0.33 | 0.22 to 0.353 | 0.22 to 0.353 |
| Fast | 0.456 to 0.54 | 0.456 to 0.456 | 0.456 to 0.579 | 0.221 to 0.375 | 0.208 to 0.295 | 0.267 to 0.39 | 0.207 to 0.39 | 0.209 to 0.466 | 0.209 to 0.466 |
| Very fast | 1.03 to 2.55 | 0.637 to 1.58 | 1.51 to 2.97 | 1.3 to 2.82 | 0.785 to 1.71 | 1.88 to 3.2 | 0.989 to 3.2 | 0.589 to 3.06 | 0.311 to 3.06 |
| Explosive | 4.69 to 11.6 | 3.82 to 9.46 | 5.75 to 12.5 | 2.64 to 5.74 | 2.26 to 4.91 | 4.75 to 8.08 | 2.5 to 8.08 | 0.888 to 8.45 | 0.512 to 8.45 |
| Slow adoption | 0.469 to 0.519 | 0.469 to 0.478 | 0.469 to 0.558 | 0.214 to 0.346 | 0.214 to 0.26 | 0.213 to 0.305 | 0.213 to 0.305 | 0.215 to 0.543 | 0.215 to 0.543 |

**the 22-year-old who loses a first job, 2040, multiple of 2025 income (own scale, full range)**

| World | Composite before | Composite, corrected, no land part | Composite now (with land part) | Altman before | Altman now | Land tax alone before | now | Plan G before | now |
|---|---|---|---|---|---|---|---|---|---|
| Little happens | 0.214 to 0.467 | 0.214 to 0.467 | 0.214 to 0.467 | 0.213 to 0.354 | 0.213 to 0.262 | 0.212 to 0.276 | 0.212 to 0.276 | 0.212 to 0.309 | 0.212 to 0.309 |
| Fast | 0.176 to 0.788 | 0.176 to 0.62 | 0.176 to 0.86 | 0.175 to 0.561 | 0.175 to 0.423 | 0.174 to 0.561 | 0.174 to 0.561 | 0.176 to 0.605 | 0.176 to 0.605 |
| Very fast | 0.377 to 2.8 | 0.225 to 1.67 | 0.564 to 3.28 | 0.552 to 3.6 | 0.329 to 2.15 | 0.719 to 3.66 | 0.377 to 3.66 | 0.247 to 3.64 | 0.145 to 3.64 |
| Explosive | 14.3 to 106.0 | 10.4 to 77.6 | 19.0 to 118.0 | 11.3 to 73.5 | 8.5 to 55.5 | 20.2 to 103.0 | 10.6 to 103.0 | 5.08 to 67.2 | 2.67 to 67.2 |
| Slow adoption | 0.201 to 0.805 | 0.201 to 0.676 | 0.201 to 0.86 | 0.199 to 0.702 | 0.199 to 0.573 | 0.198 to 0.443 | 0.198 to 0.443 | 0.202 to 0.683 | 0.202 to 0.683 |

**the 22-year-old who never gets a first job, 2035, multiple of 2025 income (own scale, full range)**

| World | Composite before | Composite, corrected, no land part | Composite now (with land part) | Altman before | Altman now | Land tax alone before | now | Plan G before | now |
|---|---|---|---|---|---|---|---|---|---|
| Little happens | 0.221 to 0.354 | 0.221 to 0.283 | 0.221 to 0.384 | 0.221 to 0.247 | 0.221 to 0.221 | 0.22 to 0.233 | 0.22 to 0.233 | 0.22 to 0.257 | 0.22 to 0.257 |
| Fast | 0.208 to 0.449 | 0.208 to 0.358 | 0.226 to 0.488 | 0.208 to 0.284 | 0.208 to 0.208 | 0.207 to 0.3 | 0.207 to 0.3 | 0.209 to 0.375 | 0.209 to 0.375 |
| Very fast | 1.03 to 2.55 | 0.637 to 1.58 | 1.51 to 2.97 | 1.3 to 2.82 | 0.785 to 1.71 | 1.88 to 3.2 | 0.989 to 3.2 | 0.589 to 3.06 | 0.311 to 3.06 |
| Explosive | 4.69 to 11.6 | 3.82 to 9.46 | 5.75 to 12.5 | 2.64 to 5.74 | 2.26 to 4.91 | 4.75 to 8.08 | 2.5 to 8.08 | 0.888 to 8.45 | 0.512 to 8.45 |
| Slow adoption | 0.215 to 0.519 | 0.215 to 0.427 | 0.219 to 0.558 | 0.214 to 0.346 | 0.214 to 0.26 | 0.213 to 0.305 | 0.213 to 0.305 | 0.215 to 0.543 | 0.215 to 0.543 |

**the 22-year-old who never gets a first job, 2040, multiple of 2025 income (own scale, full range)**

| World | Composite before | Composite, corrected, no land part | Composite now (with land part) | Altman before | Altman now | Land tax alone before | now | Plan G before | now |
|---|---|---|---|---|---|---|---|---|---|
| Little happens | 0.214 to 0.417 | 0.214 to 0.334 | 0.214 to 0.453 | 0.213 to 0.354 | 0.213 to 0.262 | 0.212 to 0.276 | 0.212 to 0.276 | 0.212 to 0.309 | 0.212 to 0.309 |
| Fast | 0.176 to 0.788 | 0.176 to 0.62 | 0.176 to 0.86 | 0.175 to 0.561 | 0.175 to 0.423 | 0.174 to 0.561 | 0.174 to 0.561 | 0.176 to 0.605 | 0.176 to 0.605 |
| Very fast | 0.377 to 2.8 | 0.225 to 1.67 | 0.564 to 3.28 | 0.552 to 3.6 | 0.329 to 2.15 | 0.719 to 3.66 | 0.377 to 3.66 | 0.247 to 3.64 | 0.145 to 3.64 |
| Explosive | 14.3 to 106.0 | 10.4 to 77.6 | 19.0 to 118.0 | 11.3 to 73.5 | 8.5 to 55.5 | 20.2 to 103.0 | 10.6 to 103.0 | 5.08 to 67.2 | 2.67 to 67.2 |
| Slow adoption | 0.201 to 0.805 | 0.201 to 0.676 | 0.201 to 0.86 | 0.199 to 0.702 | 0.199 to 0.573 | 0.198 to 0.443 | 0.198 to 0.443 | 0.202 to 0.683 | 0.202 to 0.683 |

**Slow adoption, the middle adult, 2050 and 2060**

| Year | Composite before | Corrected, no land part | Composite now | Altman before | Altman now |
|---|---|---|---|---|---|
| 2050 | 0.589 to 1.97 | 0.567 to 1.81 | 0.615 to 2.04 | 0.663 to 2.4 | 0.634 to 2.21 |
| 2060 | 0.673 to 2.73 | 0.64 to 2.47 | 0.703 to 2.84 | 0.831 to 4.11 | 0.789 to 3.73 |

**Paired composite over Altman's fund, the middle adult (own scale)**

| World | Year | Before | Corrected, composite without land part | Now (composite with land part) | Now, with the same bridge on both | Now, both resized |
|---|---|---|---|---|---|---|
| Little happens | 2030 | 1.02 to 1.09 (mixed or within 2 percent) | 1.02 to 1.09 (composite ahead in every paired run) | 1.05 to 1.15 (composite ahead in every paired run) | 1.05 to 1.15 (composite ahead in every paired run) | 0.998 to 0.998 (mixed or within 2 percent) (before: 0.997 to 0.998) |
| Little happens | 2035 | 1.0 to 1.05 (mixed or within 2 percent) | 1.0 to 1.05 (mixed or within 2 percent) | 1.03 to 1.11 (composite ahead in every paired run) | 1.03 to 1.11 (composite ahead in every paired run) | 1.0 to 1.0 (mixed or within 2 percent) (before: 0.982 to 0.991) |
| Little happens | 2040 | 0.921 to 1.02 (mixed or within 2 percent) | 0.933 to 1.02 (mixed or within 2 percent) | 0.94 to 1.08 (mixed or within 2 percent) | 0.94 to 1.08 (mixed or within 2 percent) | 0.935 to 0.992 (mixed or within 2 percent) (before: 0.928 to 0.98) |
| Fast | 2030 | 1.02 to 1.09 (composite ahead in every paired run) | 1.02 to 1.09 (composite ahead in every paired run) | 1.05 to 1.15 (composite ahead in every paired run) | 1.05 to 1.15 (composite ahead in every paired run) | 0.998 to 0.998 (mixed or within 2 percent) (before: 0.998 to 0.998) |
| Fast | 2035 | 1.01 to 1.06 (mixed or within 2 percent) | 1.01 to 1.06 (mixed or within 2 percent) | 1.04 to 1.12 (composite ahead in every paired run) | 1.03 to 1.12 (composite ahead in every paired run) | 1.01 to 1.01 (mixed or within 2 percent) (before: 0.996 to 1.0) |
| Fast | 2040 | 0.925 to 1.04 (mixed or within 2 percent) | 0.936 to 1.04 (mixed or within 2 percent) | 0.954 to 1.1 (mixed or within 2 percent) | 0.954 to 1.1 (mixed or within 2 percent) | 0.942 to 1.01 (mixed or within 2 percent) (before: 0.935 to 0.999) |
| Very fast | 2030 | 1.04 to 1.12 (composite ahead in every paired run) | 1.04 to 1.11 (composite ahead in every paired run) | 1.08 to 1.18 (composite ahead in every paired run) | 1.07 to 1.18 (composite ahead in every paired run) | 1.0 to 1.01 (mixed or within 2 percent) (before: 1.0 to 1.01) |
| Very fast | 2035 | 0.839 to 0.934 (Altman's fund ahead in every paired run) | 0.87 to 0.955 (Altman's fund ahead in every paired run) | 1.37 to 1.67 (composite ahead in every paired run) | 1.37 to 1.67 (composite ahead in every paired run) | 0.798 to 0.92 (Altman's fund ahead in every paired run) (before: 0.542 to 0.738) |
| Very fast | 2040 | 0.516 to 0.915 (Altman's fund ahead in every paired run) | 0.557 to 0.943 (Altman's fund ahead in every paired run) | 0.895 to 1.55 (mixed or within 2 percent) | 0.895 to 1.55 (mixed or within 2 percent) | 0.521 to 0.848 (Altman's fund ahead in every paired run) (before: 0.368 to 0.71) |
| Explosive | 2030 | 1.04 to 1.11 (composite ahead in every paired run) | 1.04 to 1.11 (composite ahead in every paired run) | 1.07 to 1.17 (composite ahead in every paired run) | 1.06 to 1.17 (composite ahead in every paired run) | 1.0 to 1.01 (mixed or within 2 percent) (before: 1.0 to 1.01) |
| Explosive | 2035 | 1.08 to 1.45 (composite ahead in every paired run) | 1.05 to 1.36 (composite ahead in every paired run) | 1.18 to 1.63 (composite ahead in every paired run) | 1.18 to 1.63 (composite ahead in every paired run) | 1.08 to 1.21 (composite ahead in every paired run) (before: 1.06 to 1.22) |
| Explosive | 2040 | 0.671 to 1.27 (mixed or within 2 percent) | 0.693 to 1.21 (mixed or within 2 percent) | 0.799 to 1.6 (mixed or within 2 percent) | 0.799 to 1.6 (mixed or within 2 percent) | 0.684 to 1.03 (mixed or within 2 percent) (before: 0.658 to 0.984) |
| Slow adoption, middle path | 2040 | 0.855 to 1.02 (mixed or within 2 percent) | 0.869 to 1.03 (mixed or within 2 percent) | 0.893 to 1.11 (mixed or within 2 percent) | 0.893 to 1.1 (mixed or within 2 percent) | not run |
| Slow adoption, middle path | 2050 | 0.602 to 0.927 (second ahead in every paired run) | 0.618 to 0.93 (second ahead in every paired run) | 0.651 to 0.965 (second ahead in every paired run) | 0.651 to 0.955 (second ahead in every paired run) | not run |
| Slow adoption, middle path | 2060 | 0.338 to 0.885 (second ahead in every paired run) | 0.344 to 0.893 (second ahead in every paired run) | 0.378 to 0.931 (second ahead in every paired run) | 0.378 to 0.931 (second ahead in every paired run) | not run |

**What the land part does: composite with over composite without, paired, the middle adult**

| World | 2030 | 2035 | 2040 |
|---|---|---|---|
| Little happens | 1.03 to 1.05 (first ahead in every paired run) | 1.03 to 1.05 (first ahead in every paired run) | 1.0 to 1.06 (mixed or within 2 percent) |
| Fast | 1.03 to 1.05 (first ahead in every paired run) | 1.03 to 1.06 (first ahead in every paired run) | 1.01 to 1.06 (mixed or within 2 percent) |
| Very fast | 1.04 to 1.07 (first ahead in every paired run) | 1.49 to 1.9 (first ahead in every paired run) | 1.2 to 2.05 (first ahead in every paired run) |
| Explosive | 1.03 to 1.06 (first ahead in every paired run) | 1.13 to 1.21 (first ahead in every paired run) | 0.986 to 1.35 (mixed or within 2 percent) |
| Jobs go, no boom | 0.998 to 1.02 (mixed or within 2 percent) | 0.999 to 1.01 (mixed or within 2 percent) | 0.963 to 0.992 (mixed or within 2 percent) |
| Slow adoption, middle path (2035, 2040, 2060) | 1.04 to 1.06 (first ahead in every paired run) | 1.01 to 1.08 (mixed or within 2 percent) | 1.04 to 1.19 (first ahead in every paired run) |

**Other headline figures**

| Figure | Before | Now |
|---|---|---|
| Composite, matched rate on capital income (now with a land rate of twice it) | 0.1083 | 0.0939 |
| Altman's fund, matched yearly rate | 0.0231 | 0.029 |
| Land tax alone, matched share of rents | 0.5361 | 0.5361 |
| pick: debt over national income in 2040, jobs go and no boom | 2.24 to 2.51 | 2.21 to 2.47 |
| pick: paid to households, share of national income 2032-40, Little happens | 0.0262 to 0.107 | 0.0326 to 0.116 |
| pick: paid to households, share of national income 2032-40, Fast | 0.0233 to 0.112 | 0.0292 to 0.122 |
| pick: paid to households, share of national income 2032-40, Very fast | 0.0547 to 0.241 | 0.079 to 0.28 |
| pick: paid to households, share of national income 2032-40, Explosive | 0.0323 to 0.225 | 0.0418 to 0.248 |
| altman: debt over national income in 2040, jobs go and no boom | 1.58 to 1.61 | 1.57 to 1.62 |
| altman: paid to households, share of national income 2032-40, Little happens | 0.0204 to 0.0775 | 0.0144 to 0.0556 |
| altman: paid to households, share of national income 2032-40, Fast | 0.0166 to 0.0712 | 0.0121 to 0.0526 |
| altman: paid to households, share of national income 2032-40, Very fast | 0.0647 to 0.27 | 0.0396 to 0.163 |
| altman: paid to households, share of national income 2032-40, Explosive | 0.0221 to 0.138 | 0.0174 to 0.108 |
| citizens_equity: the middle adult in 2040, Little happens | 1.13 to 1.34 | 1.13 to 1.34 |
| citizens_equity: the middle adult in 2040, Fast | 2.03 to 2.37 | 2.02 to 2.35 |
| citizens_equity: the middle adult in 2040, Very fast | 0.259 to 0.921 | 0.226 to 0.82 |
| citizens_equity: the middle adult in 2040, Explosive | 13.2 to 53.2 | 12.8 to 52.5 |
| wealth_fund: the middle adult in 2040, Little happens | 1.12 to 1.33 | 1.12 to 1.33 |
| wealth_fund: the middle adult in 2040, Fast | 2.01 to 2.39 | 2.01 to 2.37 |
| wealth_fund: the middle adult in 2040, Very fast | 0.179 to 1.13 | 0.179 to 0.933 |
| wealth_fund: the middle adult in 2040, Explosive | 11.8 to 57.4 | 11.8 to 55.9 |
| safety_pick: the middle adult in 2040, Little happens | 1.12 to 1.48 | 1.12 to 1.5 |
| safety_pick: the middle adult in 2040, Fast | 1.94 to 2.51 | 1.96 to 2.55 |
| safety_pick: the middle adult in 2040, Very fast | 0.413 to 2.23 | 0.512 to 2.49 |
| safety_pick: the middle adult in 2040, Explosive | 12.3 to 43.8 | 13.0 to 45.1 |
| Altman's land base, share of income in 2025 | 0.1143 | 0.068 |
| Fixed-factor income a tax can reach, share of income in 2025 | 0.2101 | 0.125 |

Plans whose every figure under `site/outcomes` is unchanged: bridge, falc, job_guarantee, nit, none, openai_gift, planA, sanders, tiers, ubs.

### Site

Copy and tables: `site/round8_content.py` (new), with one-shot patches to build_content.py, round7_content.py, site.config.json and withdrawn_claims.json. Pages changed: home, the composite, the composite with a cap, Altman, Plan G, how we tested, what we got wrong (round eight), for experts. Every page opened in headless Chrome at 390 and 1280 wide, light and dark: 80 views, none with a problem; no table wider than its box.

### Not done

PAPER.md, the internal summaries and sections 13 to 15 are not rewritten. No lawyer or economist has seen any of it. Nothing was published and nobody was contacted.

---

## 2026-12-07: outside feedback, round two

Two pieces published 7 December 2026, treated as reviews: Matt Clancy, "How fast can a rich country grow?", and Jeremy L. Amadé Hill Edwards and Lars Doucet, "Plan G". `make` is still the single rebuild. Each claim was answered in a response note, under a standing intake rule for outside feedback.

**No earlier number changed.** results.json was compared with the version before this round key by key: every section other than `site` is identical; inside `site`, two descriptive strings changed (`conventions/capped_plans` gains planG; `conventions/window` notes the 2060 horizon) and 228 keys were added. Before and after for every existing figure: equal.

### Model changes

1. **compare.py, four switches whose defaults reproduce every earlier number.** A world may state its own adoption, machine and job-loss paths (`PACE_C[...]["paths"]`, `["d"]`). `RP["NO_HISTORY"]`: the jobless have no wage history, so unemployment insurance and wage bridges pay them nothing. `no_land` and `land_scale` on Altman's fund: run it without its land charge, or with that charge on the sourced land base.
2. **site_arm.py.** An eighth class, `never_hired`, in every cell: a 22-year-old with no wage history and no assets, measured against the $35,000 first job (ASSUMED). Under a hiring freeze the two "loses the job" examples keep their jobs. Four places that meant "2040" by "the last year" now say 2040 by index (identical on the 2040 horizon). The READ list is extended from `code/round2_read.py` (51 entries: Clancy, his appendices, the FRI survey, Plan G, the Plan A supplement's land figures, the World Bank, Larson).
3. **New arm `code/round2_arm.py`**, exec'd at the end of site_arm.py. Adds under `site`:
   - `slow_adoption`: Clancy's world on a horizon to 2060. Three paths: 4, 6 and 8 percent growth a year with adoption over 40, 30 and 20 years (READ his range; the pairing and the straight-line adoption path are ASSUMED); the machine-stock growth rate is solved so that average growth over the adoption period hits the target (DERIVED: 1.095, 1.147, 1.228 a year). A fourth path, his end state (40 years, elasticity 0.2, a quarter of freed labor left without work, machines abundant): not calibrated to a growth rate; the model gives 4.1 percent a year 2030-60 and a wage share near 55 percent throughout. His 32-times figure is reproduced from his formula (32.25). Outcomes for every plan (three paths folded into one range, and each path separately), matched scale on the middle path, the end-state variant, the hiring freeze, paired composite against Altman's fund, debt, cap cost.
   - The same cells are filed as `outcomes/<plan>/<scale>/slow_adoption`, with `world_facts/slow_adoption` and `output_cost_of_cap/slow_adoption` (middle path), so the site treats it as a fifth world.
   - `hiring_freeze`: the fast world with the freeze (every plan).
   - `outcomes/planG`, `outcomes/land_tax` (own and matched scale, all five worlds), their fizzle cells and sizing. Plan G = Plan A plus taxes taking 85 percent (ASSUMED; low case 50) of land and resource rents from 2029, no leakage (ASSUMED); a third design pays an equal dividend to every adult in the world. The base: land rent 6.8 percent of income in 2025 (READ, the Plan A authors' explorer), resource rents 1.28 percent (READ World Bank 2021), both growing with the model's fixed-factor income.
   - `land_tax`: the tax alone and added to each front-runner; Altman's fund with and without its land charge and on the sourced base; five sets of paired runs.
   - `planG_claim_check` (the authors' own explorer series), `planG_mechanism`, `planG_revenue_steadiness`, `bridge_reach_check`, `land_base_note`, `round2_parameters`.
4. **Not rerun on the long horizon:** the four earlier worlds. Their machine paths were calibrated on 2032-37 and compound at a fixed rate; twenty more years of that is not sound.

### What the changes did to the finding

- Altman's lead over the composite in the very fast world is his land charge: without it the composite is ahead in every paired run in 2035 (middle adult, 1.44 to 2.59) and the order is mixed in 2040 (0.75 to 1.99); as published the ratios are 0.84 to 0.93 and 0.52 to 0.92.
- Found: since section 13 his land base has started at 11.4 percent of income (6.8/12.5 of the model's calibrated 21 percent fixed-factor share) against a sourced 6.8. On the sourced base the very fast ratios are 1.06 to 1.24 (2035) and 0.59 to 1.05 (2040). The composite's tax falls on the same enlarged income. Main runs unchanged; flagged for a decision (taken in round eight, above).
- A land and resource tax alone keeps pace with the composite for the middle adult in four worlds and is ahead of it in every paired run in the very fast world (1.12 to 2.77 in 2040), at own and at matched scale.
- In the slow-adoption world the composite and Altman's fund are level through 2040; Altman's fund is ahead in every paired run in 2050 and 2060 (0.34 to 0.89 in 2060).
- No wage bridge reaches a person with no prior wage (`bridge_reach_check/bridge_reaches_never_hired` = false).
- Plan G's 30-to-50-cents claim: both figures are in the Plan A authors' materials (an input and a rough sketch); the simulation's own land share of spending is 6.8 percent rising to 11.3.

### Site

`../site/round7_content.py` holds the new copy and tables, applied as exact replacements in build_content.py and build_site.py. Fifth world in the switcher, charts and tables; eighth household; Plan G page and cast entry; "What two outside pieces changed" on the home page; the slow-adoption world in detail, the evidence on odds and "A second way jobs go" on the methods page; "Round seven: two outside pieces" on the corrections page; notes on the composite, Altman and Plan A pages. One CSS rule so six-column tables fit their box on a wide screen. Verifier passes; 20 pages opened in headless Chrome at 390 and 1280 wide, light and dark: no overflow, no table wider than its box, no console errors.

### Nothing withdrawn in this round

The sentence that Altman's fund is ahead by 2040 in the very fast world in every paired run stays, with its cause and the sourced-base figures beside it. Whether to withdraw it was left open as a decision.

### Not done

PAPER.md and the internal standing verdict unchanged. The Jones and Tonetti paper and the full FRI working paper were not read. No lawyer or economist has reviewed the land questions. Nothing was published and nobody was contacted.

---

## 2026-12-06: fix round after an outside-model review

Every section of results.json other than `site` is unchanged (checked key by key against the version before this round). `make` is still the single rebuild. Each objection was answered in a written response.

### Model changes (code/compare.py, code/site_arm.py)

1. **compare.py, two switches whose defaults reproduce every earlier number.** `_nit(x, tg)`: a floor for everyone with a withdrawal rate (`taper`, default 1 = the old plain top-up). `floor_work` / `floor_work_min` in `cmp_household`: a wage floor for people in work (the job guarantee open to all).
2. **The two "loses the job" examples now lose it in every world.** `cmp_archetypes` displaced them the year displacement passed 2 percent of the workforce; in the "little happens" world it never does (1.9 percent in 2040), so they silently kept their jobs. New `_site_arch` in site_arm.py: same trigger, and 2035 (`DISPLACED_FALLBACK_YEAR`, ASSUMED) where it is never reached. Before, no plan, little happens, 2040: 22-year-old 1.34, professional 1.34 times 2025 income. After: 0.212 and 0.0297. The year used is published per run as `example_job_loss_year`.
3. **One safety-net rule for all asset-less examples.** Before: the adult with no work got today's $8,000 safety net plus the plan's payment; the two displaced examples got the larger of the two. After: the larger of the two for all (the rule the population code always used, so the median is unaffected). Composite, own scale, adult with no assets, 2040: little happens 1.18 to 2.76 before, 0.934 to 1.83 after; fast 1.23 to 4.22 before, 0.77 to 3.45 after. Every plan that pays a check moves the same way.
4. **Services aimed at the poorest fifth** reach any example with no job and no assets from the year they are out of work (before: only the adult with no assets). Universal basic services, fast world, 22-year-old, 2040: 0.175 to 0.355 before, 0.175 to 0.927 after.
5. **Negative income tax: four designs instead of two.** Added a floor rising with income per adult, withdrawn at 50 percent (READ MOSAIC), at the same two starting levels. Fast world, median, 2040: 2.01 to 2.31 before, 2.01 to 2.57 after; very fast: 0.179 to 0.671 before, 0.179 to 2.49 after. It now has a matched run, matched on cost (floor = 23.5 percent of average income per adult costs what Plan A pays out).
6. **Job guarantee: three designs instead of one.** Added "open to anyone in the workforce" (floor_work) and the same with the wage rising with income per adult. Very fast world, median, 2040: 0.192 to 0.671 before, 0.192 to 3.44 after. Cost reported; not matched; not ranked.
7. **Altman's fund: three designs when a later Congress turns hostile** (before: handed-out shares always untouched). Added: new share grants stop in 2036 (`DECAY_STOPS_LEVY`), and two thirds of what handed-out shares pay is taxed back (`VEST_HOLDS` off). Very fast, median, 2040: 0.734 to 2.68 before, 0.498 to 2.68 after. Explosive: 18.3 to 60.5 before, 13.5 to 60.5 after.
8. **New plan-level outputs in every cell:** all payments to households (2028-40 and 2032-40), net cost to the budget in present value and in the worst year, the example's job-loss year.
9. **New blocks:** `site/paired_composite_vs_altman` (own scale, matched scale, and Altman's fund given the same wage bridge; ratios in paired runs, plus yearly paths in the central case), `site/government_accounts` (composite and no plan, yearly), `site/world_paths` and `site/world_growth_windows` (yearly growth, displacement and wage share; both growth windows), `site/planA_timing_example` (one chip and one robot permit bought in 2032, from the authors' explorer output only; the same arithmetic is `code/planA_timing_example.py`), and 25 new READ entries checked against the saved sources on every build.
10. Labels in results.json: Garman's stake is "% of company shares" (was "% of all corporate securities": the model's base is equity income); the Sanders high end is "our variant: all the stake's income paid out".

### What the changes did to the finding

The composite no longer "tested best". In paired runs against Altman's American Equity Fund (same world, year, household and assumptions): the composite is ahead for people who lose jobs in their worst year and slightly ahead in 2030; the order is mixed by 2040; in the very fast world Altman's fund is ahead in every paired run in 2035 and 2040 (middle adult, own scale, 2040: 0.52 to 0.92). With the composite's wage bridge added to Altman's fund the gap for displaced people closes to about 1.0 in every world, including jobs-go-no-boom. The supported finding is narrower: a universal payment tied to what capital earns, plus a wage bridge. The composite stays as "our choice", labeled as a judgment with its rule stated.

The outside-model review's specific figures (matched scale, very fast, median: composite 0.29 to 1.4, Altman 0.64 to 2.4) are confirmed as model output (0.293 to 1.35 and 0.644 to 2.39) and are now explained on the home page: the match is made in the explosive world only.

### Wording withdrawn in this round (the verifier now fails if any returns)

- Withdrawn label: Tested best (and "Tested best if safety counts"). The labels are "Our choice", "Our choice with a cap added", "Close alternative", in site.config.json, flagged as working labels.
- "If it is roughly right, a few percent of income either way is a small matter, and this is the design to want." Our own figure for the cap's output cost in the explosive world is 68 percent.
- "Only a plan with a cap does anything about that."
- "This is the pace the Plan A authors expect." Their 90 percent is for 2032-37 under their cap; they call the plan "a recommendation, not a prediction".
- "The authors' own model has a milder version of the same error." Replaced by a worked example from their own explorer output (chip permit bought in 2032: price $7,081; discounted surplus while in the fleet $2,536; robot permit: $179,676 against $204,378).
- "A floor indexed to capital income, which would make it the composite by another name."
- "Bought late, it pays for itself and nothing more."
- "Anyone whose income falls below a line gets topped up to it."
- "At the size its proposer gave it" as a chart heading (several sizes are ours). Now "As we ran it".
- Reinstated: Garman's share cannot be sold. The earlier withdrawal was wrong; his article and monograph say so in terms.

---

## 2026-12-01: site referee pass (hostile referee on the site content)

**Rule followed:** no earlier number changed. All 53,638 leaf values that existed before this pass were compared with the rebuilt `results.json`: zero differences. Four keys were added under `site`: `parameters/BRIDGE_CAP`, `parameters/BRIDGE_ALT_RHO`, `sources_read/authors_odds_avoid_takeover_planD`, `bridge_rule_check`. Two class definitions (text, not numbers) were reworded. `make` before any edit reproduced every content file byte for byte.

### What was checked, and the grade

| Claim on the site | Grade | Why |
|---|---|---|
| The build reproduces; the verifier passes | holds | `make` gave byte-identical `results.json`, `PAPER.md` and all 19 content files before any edit. |
| The pick's table: a professional at 0.051 to 0.15 and an entry worker at 0.18 to 0.79 of today's income in the fast world | holds, and was mislabeled | Not a bug. Reproduced independently. Both classes are people displaced in the first wave, never rehired, with no assets; in the fast world 8.1 percent of the workforce is displaced by 2040 and the median worker roughly doubles. The bridge in the pick is 50 percent of the lost wage counted only up to $100,000, less the check, so a $250,000 earner gets at most a fifth (15 percent after prices). The low end is the check and bridge cut to a third in 2036, the year after jobs start to go in that world. The copy stated neither the cap nor that these two households are a minority there. |
| "a wage bridge that shrinks as the check grows", "temporary" | holds with caveat | It shrinks dollar for dollar with the check. It is not temporary in the model: it has no end date. "Temporary" removed from the site copy (an internal verdict memo still says it). |
| A different bridge rule changes the pick | does not follow | New block `site/bridge_rule_check`. A larger bridge, at 75 percent (the rate in the Kelly (S. 5518) and Wyden 2026 Senate bills) with no cap and no end date, lifts the fast-world professional to 0.19 to 0.58 and removes most gap years, at a cost: debt in the jobs-go-no-boom world of 3.0 to 3.3 times GDP against 2.2 to 2.5 (no plan: 1.6). The same bridge can be bolted to any plan, so it does not separate the levy from its rivals. It does decide what the pick does for people who lose their jobs. |
| The pick beats Altman's plan | does not follow from the site's own ranges | Altman's low ends are above the pick's for the median worker, the adult with no assets and the retiree in every world. That comes from one assumption (`VEST_HOLDS`: vested shares are not cut when a program is cut) and a lower effective rate for leakage. With the same bridge the two are close; the pick pays more in the first years. The site now says so. |
| "The low end is the levy cut to a third by a later Congress" | wrong | In the model the tax stays and the payout (check, bridge, floors) is cut. Reworded. |
| "The pick is the plan that does acceptably in all of them" | does not follow | It pays in all of them. It leaves displaced households far below their old income in three of four worlds at the low end. Reworded. |
| "If growth fizzles ... costs little" | holds with caveat | Little-happens debt in 2040 is 1.3 to 1.6 times GDP against 1.4. In the jobs-go-no-boom world a displaced median-wage worker is at 0.47 of old income in every year and debt reaches 2.2 to 2.5 against 1.6. Now quantified on the home page. |
| "a cap lifts the odds of avoiding an AI takeover from about 50% to about 72%" | wrong framing | 50 percent is the authors' figure for their Plan B (sabotage and burn the lead), not for no plan. Their figure for a race (Plan D) is 25 percent. The site understated their claim. Both figures are for the whole plan, not the cap. Fixed; a READ entry for 25 percent added. An internal verdict memo has the same framing and was left as written. |
| "DeepMind's panel scores it the most durable policy across all three of its scenarios" | wrong | The panel is 51 simulated economist personas (AI agents), stated in the paper. Universal basic services has the highest composite; the negative income tax beats it under mild disruption and universal basic capital under transformation. Fixed everywhere "panel" appears. |
| "The same panel ranks it near the bottom on feasibility" | could not be confirmed | Removed. |
| "it stands on the firmest legal ground of any plan here"; court risk "High" for Altman, Sanders, Garman | does not follow | No source; spending plans face no such question. Every court judgment is now marked as our reading, with "we are not lawyers". |
| "Every citizen holds one equal share that cannot be sold" (Garman) | not in the source | The executive summary says citizens receive equal shares. Removed (reinstated on 2026-12-06, above). Also noted: his base includes corporate bonds, ours does not. |
| "at too small a size to matter by its own arithmetic" (Garman) | advocacy | Now "small by its own arithmetic". |
| "A gesture. Even every lab giving everything would not match the other plans" (OpenAI) | wrong | At 100 percent it pays 8.5 percent of GDP against Plan A's 10.3; that beats several plans. The offer is known only from an FT report carried by CNBC. Reworded. |
| Altman: "Firms can stay private, split up or list abroad" | unfair as written | His essay anticipates both and sketches answers. Now says so. |
| Tiers: "better unemployment insurance first ... then a common floor and capital accounts" | wrong order | Anthropic puts capital accounts in Tier 1, before disruption. Fixed. |
| The wage-bridge page (since removed): three Senate bills "each carry a 75% wage or benefit replacement" | holds with caveat | Kelly and Wyden: 75 percent of weekly earnings in unemployment insurance for at least 26 weeks. Schatz and Booker: 75 percent of the difference between old and new wage for three years. None is open-ended. Now described. |
| Negative income tax "leaves the gains where they fall"; job guarantee at a fixed $25 | holds only for our rendering | MOSAIC's floor rises with AI revenue; H.Res.1554 says the wage is adjusted upward. Both flagged on their pages as unfair in fast worlds. Not re-run (re-run on 2026-12-06, above). |
| Unfunded plans' cost shows up as debt, as for the bridge | holds | Floors and bridges all pass through `tcost` into `plan_net` and the debt path. |
| Five new plans run at own scale, matched scale and the stress world | holds with caveat | Services plans are matched; the two floors are not resized (stated, with the reason). |
| 57 READ figures say what the copy says | 52 hold, 5 hold with caveat | Read each in a 700-character window of its source. Caveats: the DeepMind durability scores (simulated panel), the authors' 50 percent (Plan B), the Windfall Clause bracket (illustrative schedule), Litan's $60 billion (at 6 percent unemployment, not "high"), New Jersey's 10 percent (on value generated, not "token value"). All reworded. |
| Ranges are the same construction for every plan | holds with caveat | Same variants (holds or cut; owners keep or lose; four leakage cases where there is a tax), plus each proposer's design options. So multi-version plans show wider ranges, and plans with no tax have no leakage variants. Now stated. One inherited inconsistency: for displaced households the check replaces the existing safety net, for the adult with no assets it is added on top. Stated on the experts page, not changed (made one rule on 2026-12-06, above). |

### Links

Every external link then on the site was opened (31; one has since been removed with the page that carried it). Fixed: the Wyden section-by-section (the old address returned 404). Filled: Plan A (`ai-2040.com`), its economics and comparing-plans supplements, OpenAI's Industrial Policy paper, Anthropic's Economic Policy Framework, Tcherneva's Levy Institute paper. One does not open for an anonymous reader: the SSRN abstract page (blocks automated readers; fine in a person's browser).

### DeepMind paper

SSRN blocked an eighth route (a real browser session: "Content Blocked"). The provenance note stands, and the site now says the copy could not be compared with the publisher's current file.

### Code and content changes

| File | Change |
|---|---|
| `code/site_arm.py` | `BRIDGE_CAP` and `BRIDGE_ALT_RHO` added to the site parameters (values the model already used or had READ); block `bridge_rule_check`; one READ entry; two class definitions reworded. |
| `../site/build_content.py` | Every copy change, as exact old-to-new replacements. |
| `../site/withdrawn_claims.json` | Ten patterns added. |
| `../site/build/` | Regenerated with `site/build_site.py`, unchanged. |

### Statements withdrawn in this pass (none had been published)

- "a cap lifts the odds of avoiding an AI takeover from about 50% to about 72%"
- "DeepMind's panel scores it the most durable policy across all three of its scenarios"
- "The same panel ranks it near the bottom on feasibility"
- "The low end is the levy cut to a third by a later Congress"
- "it stands on the firmest legal ground of any plan here"
- "Every citizen holds one equal share that cannot be sold"
- "A gesture. Even every lab giving everything would not match the other plans"
- "at too small a size to matter by its own arithmetic"
- "The pick is the plan that does acceptably in all of them"

### Not done

The negative income tax and the job guarantee were not re-run with rising levels. No section was added to PAPER.md. Safety is still not modeled. `paper.html` and the experts-page figures still carry dollar figures. The unpublished draft build of the site is the version from before this pass. Nothing was published and nobody was contacted.

---

## 2026-12-01: site dossier and gap-closing runs

**Rule followed:** no earlier number changed. After this pass `make` regenerates all 36,803 values that existed before it with zero differences; `PAPER.md`, `COMPARE-TABLES.md`, `COMPARE-REFEREE-TABLES.md`, `COLLECT-TABLES.md` and `COLLECT-REFEREE-TABLES.md` are byte-identical to the version before; two consecutive builds give byte-identical `results.json`. One top-level block is added, `site` (16,835 values). PAPER.md was not edited.

### Code

| File | Change | Why |
|---|---|---|
| `code/site_arm.py` | New. Fifteen plans, seven household classes, four growth worlds, own scale and matched scale, ranges across named variants; the READ figures used in the site copy, each searched for in its saved source text on every build. | The site's numbers. Reuses `run_plan`, `cmp_world`, `cmp_household`, the collectability arm's leakage curves and the referee's matching convention. Sets the one-year permit lag for its own runs and restores every global it touches. |
| `code/compare.py` | Three default-off edits: `plan_taxes` returns `sp["taxes"]` if a plan states its own; `run_plan` calls `sp["hook"]` if present; `run_plan` also returns `tgs`. | So plans defined in `site_arm.py` run through the comparison's own function and not a copy. With no `taxes` and no `hook` nothing changes (checked: zero differences). |
| `code/collect_referee.py` | Two lines appended: a comment and the `exec` of `site_arm.py`. | To run the new block. |
| `Makefile` | New target `site` (builds `../site/content/` and runs `../site/verify_site_data.py`); `all` ends by calling it. | One command rebuilds and verifies everything. |
| `../site/build_content.py`, `../site/verify_site_data.py`, `../site/withdrawn_claims.json` | New. The content generator (no number typed by hand), the verifier, and the list of withdrawn claims with the sentence in this record that withdraws each. | The dossier. |

### New plans in the model (all ASSUMED renderings are tagged in the code)

1. **Universal basic services**: services worth 2.3, 4.3 or 5 percent of GDP (READ: IGP 2017; Coote and Percy via Gough; Coote 2020), or a fixed bundle costing 4.3 percent of 2025 GDP; valued at cost; funded from capital income (the authors fund it from an income-tax allowance cut).
2. **FALC (Bastani)**: the same instrument at 6.5 percent of GDP. ASSUMED: he gives no cost.
3. **Negative income tax**: a floor at $16,000 and at 2.03 times that (the MOSAIC ratio), from general revenue.
4. **Federal job guarantee**: $25 an hour (READ H.Res.1554), full time, for the displaced; no output counted.
5. **Citizens' Equity (Garman)**: from the primary text, 6, 8 and 10 percent of all corporate securities; run without the ten-year phase-in.
6. **The pick and the safety-inclusive pick** as packages: the 25 percent levy from 2029 with the referee's bridge; the same with the cap and Plan A's household share of permit money.

### Changes between the first run and the reported run

1. The "gap year" threshold. First a single line at half of 2025 income, which sat exactly on the 50 percent bridge. Replaced by two lines, a half and a quarter, reported side by side. No other parameter was changed after the first run.
2. Four READ entries added for the Plan A authors' own odds.

### Statements in earlier documents that this pass corrects (the documents themselves are not edited)

| Statement | Now |
|---|---|
| An internal verdict memo: "DeepMind's favourite policy, free basic services, is not in the comparison." | Universal basic services is now in the comparison. It is not DeepMind's favorite policy: the full paper (read this pass) recommends UI and EITC, then a negative income tax, then universal basic capital; UBS is the policy its panel scores most durable. |
| The rivals notes: the DeepMind SSRN paper, Garman's text and Bores's primary text "not read". | All three read. The paper came from a public replication repository's git history, not SSRN (provenance note saved with the sources). Bores's text has no numbers. Garman's is modeled. |
| The brief for this pass: DeepMind's "preferred policy, universal basic services". | Wrong, as above. Recorded in an internal gaps note and on the site's corrections page. |

### Not done

No referee pass on the site block (done next, above). No section added to PAPER.md. Safety still not modeled. Yang's VAT-funded dividend not run. Links not clicked. Full list kept in an internal gaps note (not shipped). Nothing was published and nobody was contacted.

---

## 2026-12-01: referee pass on the collectability arm

**Rule followed:** no earlier number was changed. After this pass `make` regenerates all 35,611 delivered values (23,101 pre-collectability and 12,510 collectability) with zero differences; `COLLECT-TABLES.md`, `COMPARE-TABLES.md` and `COMPARE-REFEREE-TABLES.md` are byte-identical to the version before; the only change to `results.json` is one new top-level block, `collectability_referee` (1,192 values). Two consecutive builds are byte-identical. Where the referee found a statement that does not stand, the original text and numbers are left in place and a bracketed note is added.

### Code

| File | Change | Why |
|---|---|---|
| `code/collect_referee.py` | New. Break-even recomputed by grid search on direct model calls; year-by-year payout profiles and an equal-year matching; win counts with a 5 percent margin; 17 sensitivity rows. | Holds every referee recomputation so it rebuilds with `make`. Each sensitivity replaces a parameter entry, clears the two run caches, computes, restores the entry and clears the caches again. |
| `code/collect.py` | Two lines appended at the end: a comment and the `exec` of `collect_referee.py`. Nothing else touched. | To run the new block. |
| `Makefile` | `all` also inserts section 14.10 of PAPER.md (with tables KR2 and KR4) and the bracketed notes. | One command rebuilds section 14.10. Idempotent. |

One edit was made to `collect_referee.py` after its first run: the UK tax share of 83.72 percent read from the WHO country profile, replacing 4.5x from memory with 5.1x; and a margin row for section 13's levy.

### Graded claims (full text in section 14.10 of PAPER.md)

| Claim in section 14 or its summary | Grade |
|---|---|
| `make` reproduces; no earlier number changed | Holds |
| 38 READ figures say what the section says | Holds, with four stretches (IRS population; cigarette anchor at 2x instead of 5.1x; seizure flow used as a stock hazard; permit-to-cost ratio fixed) |
| The levy beats Plan A in 17 to 32 of 32 worlds | Holds with caveat: counts wins under 1 percent. With a 5 percent margin, equal size, central leakage: levy clearly ahead 11 or 12, ties 20 or 21, Plan A 0 |
| Both instruments lose a quarter to a third | Does not follow: equal by construction |
| A levy loses a share, a permit past a threshold loses the cap | Holds with caveat: only if hidden machines replicate |
| Same enforcement and coordination for both | Holds with caveat: the near-global treaty was airtight for the permit and half-effective for the levy |
| Shifting formula | Wrong, immaterial: subtracts a 5 percent haven rate from a levy that stacks on the existing tax (1 to 2 points) |
| Matched size | Holds with caveat: matched on a GDP-weighted sum, not year by year; ran against the levy |
| Break-even 0 to 50 percent, inside the evidence | Holds with caveat: recomputed to 0.2 points; across all permit cases it is 0 to 84 (0 to 89 under US-plus-China); rests on relative leakage, on whether the deal lasts, and on the matching convention |
| The destination-based levy leaked least and won all 32 | Does not follow: assumed, not tested |
| Deadweight figures | Holds with caveat: both sides are assumptions about growth |

### Documents

- `PAPER.md`: new section 14.10; a bracketed referee note after the answer paragraph of 14.1 and after the abstract's collectability paragraph; header note. No table or number in sections 1 to 14.9 changed.
- New: `COLLECT-REFEREE-TABLES.md` (generated), a referee report, and an internal standing verdict giving the project's bottom line across all passes (not shipped; its rules are quoted at the end of this file).
- The internal collectability summary and comparison verdict each gained a "superseded" note at the top. Nothing else edited.

### Not fixed (open limitations)

Every leakage shape is assumed and none is measured for an AI economy. The cap's safety value is not modeled anywhere in the project. The 5 percent margin is the referee's choice. The corrected shifting formula is reported beside the original (KR4), not substituted into K1 to K9. Real against nominal was not re-derived in this pass. "About 2 percent smuggled in 2028" was not found in the saved text. No bridge in any section 14 run.

### Not done

Nothing was published and nobody was contacted.

---

## 2026-12-01: collectability arm

**Rule followed:** no earlier number changed. After this pass `make` regenerates all 23,101 values that existed before it with zero differences, `COMPARE-TABLES.md` and `COMPARE-REFEREE-TABLES.md` are byte-identical, and two consecutive builds give byte-identical `results.json`, `PAPER.md` and `COLLECT-TABLES.md`. One top-level block is added, `collectability` (12,510 values). Sections 1 to 13 of PAPER.md are untouched apart from three marked additions (header sentence, one abstract paragraph, a note on limitation (e) in section 10) and one reference entry.

### Code

| File | Change | Why |
|---|---|---|
| `code/collect.py` | New. Leakage functions for the levy and the permit, an off-book machine fleet, explicit growth-response and uncapped-speed parameters, matched sizes at both permit timings, the 32-world rerun, break-even search, deadweight sweep, no-treaty runs, single-assumption flips. | The collectability arm. It defines its own world and plan functions (`col_world`, `col_run`, `col_finish`) and never mutates `CP`, `RP` or an earlier table. An assertion checks that with no leakage it reproduces section 13's Plan A and levy numbers exactly. |
| `code/collect_tables.py` | New. Writes `COLLECT-TABLES.md` (K1 to K9) and figures 10 to 12. | No table in section 14 is typed by hand. |
| `code/compare.py` | Two lines appended at the end: a comment and the `exec` of `collect.py`. Nothing else touched. | To run the new block. |
| `Makefile` | `all` also fills and inserts section 14 of PAPER.md and marks the header, abstract, limitation (e) and references. | One command rebuilds section 14. Idempotent. Prose and tables cannot drift. |

The source fetcher also checks each quoted figure in the saved text.

### Changes between the first run and the reported run

Reported so a reader can see nothing was tuned toward an answer. The qualitative result (the 32-world ranking does not flip; Plan A's own four worlds are a near tie decided by which side is assumed to leak more) was the same in every run. No leakage parameter was changed after the first run.

1. Cache keys normalized so that plans with no levy ignore the levy case and worlds with no cap ignore the permit case. No number changed.
2. Break-even for the half-year lag computed for the four authors'-pace cap worlds only.
3. Added: two option switches (mobility of the fixed-factor base; growth responding to the rate actually paid), then a third (a net-income base); welfare ratios beside the win counts; the deadweight table at the half-year sizes (41 and 26 percent) as well as the one-year sizes; the no-treaty table at both sizes; the revenue-maximizing rate on machine income alone; section 13's levy at its own scale (25 percent from 2029).

### New results (all under `collectability`)

1. `levy_leakage_curve`, `levy_static_revenue_peak`: share uncollected by rate, base, case and coordination regime. Central 22 to 38 percent at rates of 10 to 41 percent; low 4 to 9; high 50 to 68.
2. `permit_leakage_curve`, `permit_leakage_dynamics_authors_pace`: off-book share of new units 2 / 13 / 39 percent at a permit of 2.5 times build cost; permit money collected 98 / 74 / 13 percent of the no-leak figure (near-global, free growth 8x); the seizure-rate threshold.
3. `matched_sizes`: at the one-year permit lag Plan A collects 16.2 percent of GDP and the matching levy is 17.0 percent (full match) or 10.8 (payout match); at the half-year lag 38.8, 40.8 and 26.0, the last three reproducing section 13.11.
4. `rerun`, `levels_planA_own_world`, `section13_levy_at_its_own_scale`: the 32-world comparison under a 3 x 3 leakage grid, two regimes, two timings, five rival designs.
5. `break_even_levy_leakage`: 0 to 50 percent in Plan A's own four worlds against an evidence band of 4 to 53.
6. `deadweight`: the levy costs 0.3 to 79 percent of 2040 output depending on rate and growth response; the cap 53 to 84 percent depending on the free speed.
7. `no_treaty`, `single_assumption_flips`.

### Statements in earlier documents that this section qualifies (the documents themselves are not edited)

| Statement | Now |
|---|---|
| An internal verdict memo: the levy "beat Plan A on household income in twenty-eight to thirty-two of thirty-two worlds at every size I tried". | Holds at zero leakage (reproduced: 28 and 30). With leakage on both sides the range is 17 to 32 for the full-match levy and 28 to 32 for the payout-match levy. Sixteen of the 32 are worlds where Plan A pays nothing by construction. |
| The same memo: in the explosive world with the cap holding, Plan A "ties or wins by seven percent on the generous timing, and loses on the feasible one". | The loss on the feasible timing was to the unmatched 25 percent levy. Matched at the feasible timing, Plan A is 5 percent ahead to 7 percent behind before leakage, and which side wins after leakage is not determined by the evidence. |
| The comparison referee: "my model makes taxing capital cheap". | True under the cap (1 to 5 percent of 2040 output). Without a cap the central cost is 7 to 29 percent of 2040 output at rates of 11 to 41 percent. |
| Section 6.2: an illegal fleet "is half of it in 4 years". | Now conditional on enforcement: it holds if fewer than 50 percent (at 8x) or 75 percent (at 16x) of freely replicating hidden machines are seized each year; with a concealment penalty the thresholds are 0 to 36 and 16 to 67 percent. |

### Not done

No bridge in any plan of section 14. Whether the cap buys safety is out of scope for this pass. A US-only cap with a border is not modeled. Not opened in full: Beer, de Mooij and Liu (abstract only), the National Research Council chapter, the CFC sources, Auerbach et al., Garman (2025). No fuel-excise source was read. Earlier figures and summaries were not edited. Nothing was published and nobody was contacted.

---

## 2026-12-01: referee pass on the comparative arm

**Rule followed:** no earlier number changed. After this pass `make` regenerates all 19,611 values that existed before it with zero differences, `COMPARE-TABLES.md` is byte-identical, and two consecutive builds give byte-identical `results.json`. One top-level block is added, `comparison_referee`. In PAPER.md the original text of section 13 stands; additions are marked **[Referee revision]**, **[Added by the referee]** or sit in the new section 13.11.

### Code

| File | Change | Why |
|---|---|---|
| `code/compare.py` | Fifteen exact-match edits. A new dict `RP` of referee switches and optional plan keys (`div_share`, `payrule`, `t0`, `payout`, `addbridge`, `tier1_stake`), all defaulting to the old behavior; one `exec` line at the end. | So the missing runs use the comparison's own functions and not a copy. |
| `code/compare_referee.py` | New. Writes `results.json -> comparison_referee` and `COMPARE-REFEREE-TABLES.md` (R1 to R8). | Every referee number rebuilds with `make`. |
| Section 13 prose | Three marked paragraphs and section 13.11 added; one marked abstract paragraph added. | The revision. |

### New results (all under `comparison_referee`)

1. `conversion_as_enacted_deal_holds`: every plan as a share of GDP, a share of machine income and dollars per adult, 2028 to 2040, four paces.
2. `as_enacted`: each plan in the world it creates (Plan A and the hybrid with the cap, rivals without). Plan A best in 0 of 16; no plan beats it in 9; hybrid without Plan A best in 11, hybrid in 5.
3. `fixes_granted_to_all`: Plan A's fixes given to every rival. Plan A's worst-case regret 0.78 to 0.67; the levy with the same bridge beats it in 32 of 32.
4. `scale`: full match (same collected, same paid, 2032 start) and payout match. Capital levy 40.8% and 26.0%; beats Plan A 28-4 and 30-2. One ranking flip: Sanders against Plan A on bottom-half welfare, 17-15 to 10-22.
5. `permit_timing`: at the one-year lag Plan A's 2035 check is $363,100 (was $793,063) and it is the best single plan in no world on either window.
6. `stress_tests_applied_to_rivals`: ten variants. The capital levy keeps the smallest worst case in nine.
7. `sanders_arithmetic`, `altman_arithmetic`, `openai_arithmetic`, `bridge_arithmetic`, `tiers_arithmetic`: the rivals' own figures recomputed. (`bridge_arithmetic` keeps only the model's own cost figures; its READ and DERIVED parts were removed on 2026-12-08, see the top entry.)
8. `size_and_regret`, `hybrid_parts`: rank correlation of size and mean regret, -0.99; what the permit auction and the cap each add to the hybrid.

### Statements in the comparison summary and section 13 withdrawn or qualified

| Statement | Now |
|---|---|
| "From 2032 on, at the authors' speed, with the cap working and the deal holding, it beats every single rival." | Withdrawn. True only at the half-year permit lag that section 12 found infeasible, by 1.5%, with rivals placed under Plan A's cap. |
| "The best plan I could build is Plan A with three things bolted on." / "It lands within a point of the best plan in every world." | Withdrawn as a statement about Plan A. A size effect; as enacted, the package without Plan A does as well or better on income. |
| "Its tax costs the economy nothing while the cap binds." | Qualified: the cap itself costs 64 to 68% of 2040 output at the authors' pace under the assumed uncapped growth. |
| "All of those companies would raise half what Plan A does." | Qualified: reverses at the feasible permit timing. |
| "To raise the same money an ordinary tax on capital would have to be forty-one percent." | Qualified: 41% to collect as much, 26% to pay households as much. |
| Table 13.9, "constitutional status not researched". | Researched from two opinions (*Moore*, *Horne*); paragraph added. |

### Not changed

The internal comparison summary keeps its original text with a marked correction note at the end; an internal verdict memo supersedes it. Other internal summaries are untouched. Figures 6 to 9 were not redrawn. Nothing was published and nobody was contacted.

---

## 2026-12-01: comparative arm

**Rule followed:** no earlier number changed. `code/planA.py` and `code/run_all.py` are still byte-identical to version 1. `make` regenerates all 3,184 values that existed after the referee revision with zero differences and adds one top-level block, `comparison` (16,427 values). Two consecutive builds give byte-identical `results.json`. Sections 1 to 12 of PAPER.md are untouched apart from two marked additions (header line, abstract paragraph).

### Code

| File | Change | Why |
|---|---|---|
| `code/compare.py` | New. Worlds, plans as instruments, household split into employed and displaced, fiscal path, regret tables, take-matched rivals, stress world, sensitivities, figures 6 to 9. | The comparison. Reuses `M.run_growth`, `M.paths`, `M.permit_block`, the synthetic population and the price index unchanged. |
| `code/compare_tables.py` | New. Writes `COMPARE-TABLES.md` from `results.json -> comparison`. | So no table in section 13 is typed by hand. |
| `code/run_part2.py` | One `exec` line added after the referee block. | To run the comparison. |
| `Makefile` | `all` now also fills and inserts section 13 of PAPER.md. | One command rebuilds numbers, figures, tables and section 13. Idempotent; prose and tables cannot drift. |

Six edits were made to `compare.py` after its first run; they are listed below.

### Changes between the first run and the reported run, and their effect

Reported so a reader can see nothing was tuned toward an answer. The headline (broad levies beat Plan A in nearly every world; Plan A equals no plan without a cap) was the same in every run.

1. Displacement: a lagged linear fit to the authors' labor-force path fitted badly early (2.6% against 10.4% in 2032). Replaced by exact interpolation of the authors' own pairs.
2. Worst-off group: first measured relative to each person's own 2025 income, which made it a measure of the professional's fall. Now the lowest real income in dollars; the relative figure is kept as a separate field.
3. Bought stakes: first financed at a floating rate, which produced payments larger than output in the explosive world. Now the public keeps the share of the stake's income left after debt service.
4. Altman's land levy: first 50% of all fixed-factor rent. Now capitalized (rate over yield plus rate) and applied to the land part only (6.8 of 12.5 points). This moved Altman from best in 24 worlds (hybrid excluded) to best in 15.
5. Early price of AI firms: the model's Cowen-world value ($3.7T) replaced by the value implied by the Sanders summary ($14T, READ) in the price table.
6. Hybrid choice: the regret-minimizing design was the grid's largest corner. Replaced by a declared parsimony rule (smallest design within one point of the best).
7. Unemployment-insurance cap: first applied to the insured wage, giving a top benefit of $13,500. Now a top benefit of $30,000.
8. Added under a fairness rule set for the review (rivals judged at the same size): rivals resized to Plan A's take (table C11).
9. Altman's average stake for the behavioral response: a hand-entered 0.12 replaced by the computed 0.158.

The comparison's plan list includes a 75 percent wage-linked bridge (open-ended; the rate is the one in the Kelly (S. 5518) and Wyden 2026 Senate bills, but the open-ended rule is a modeling variant, not a published proposal) and Plan A-prime, a hybrid built in this pass.

### New in PAPER.md

Section 13 (ten subsections, eleven generated tables, one hand-written table of political requirements), a marked sentence in the header, a marked paragraph in the abstract, one reference entry.

### New files

`COMPARE-TABLES.md` (generated), `figures/fig6_regret.png` to `fig9_price_paid.png`, `../sources/rivals/` (primary texts and notes on the rivals), and an internal plain-language summary (not shipped).

### Not done

The DeepMind SSRN paper, the Financial Times article and Garman (2025) were not read (read later, in the site dossier pass). No legal research on the levies. No probabilities over worlds. Earlier summaries were not edited. Nothing was published and nobody was contacted.

---

## 2026-12-01: referee revision

**Rule followed:** no number from version 1 was changed. `code/planA.py` and `code/run_all.py` are byte-identical to version 1. After the revision, `make` regenerates all 2,731 original values with zero differences; the only change to `results.json` is one new top-level block, `referee_revision`. In PAPER.md the original text stands; every change is marked in place with **[Revised]**, **[Added]**, **[Corrected]** or similar, and new results are in a new section 12.

### Code

| File | Change | Why |
|---|---|---|
| `code/referee_checks.py` | New. Adds `results.json → referee_revision`. | Holds every referee recomputation so it rebuilds with `make`. |
| `code/run_part2.py` | One line added before the final write: `exec` of `referee_checks.py`. | To run the new block. Nothing else touched. |
| `data/explorer_sigma_sweep.json`, `data/explorer_sigma_detail.json` | New. Output of the authors' live explorer (US view) at capital-labor elasticity 1.1, 1.0, 0.8, 0.6, 0.5, 0.3, saved 1 December 2026. | Section 6.1 tested the elasticity only in the paper's own model. |

The text edits to PAPER.md were 37 exact-match replacements.

### New results (all under `referee_revision`)

1. `authors_permit_timing`: the authors' permit revenue recomputed from their own series under their formula (reproduces to 0.1%), with the post-2040 tail, with a one-year lag, and with within-year consistent timing. 2035 dividend $978K → $734K (consistent) or $535K (lag); 2032 $44.6K → $27.2K or $20.8K.
2. `household_2035_timing_consistent_permits`, `household_2032_…`: bottom-half share 25.8% and 16.9% (was 33.1% and 20.7%).
3. `authors_explorer_sigma_Y_sweep`: growth 2032-37 of 89.5%, 83%, 63%, 34%, 21.5%, 7.5% at elasticity 1.1 … 0.3; machine income at 0.5 is 4% of US output.
4. `own_model_lag_feasibility`: permit revenue ÷ machine income over 2032-39 is 2.41 (lag 0), 1.53 (lag 0.5), 0.65 (lag 1).
5. `cap_sweep_with_free_entry_cost`: with a build cost, revenue peaks at a 4x, 5x, 8x, 24x cap for uncapped growth of 6x, 8x, 16x, 64x.
6. `monte_carlo_variants`, `monte_carlo_range_asymmetry`: median 2035 dividend $22K (all free), $131K (pace = 1), $63K (pace = 1, lag = 1).
7. `history_post_tax`: post-tax bottom-half share peaked at 25.86% in 1976; 20.65% in 2024.
8. `debt_2032_at_2pct_real_T`: $42.3T against $67.5T at the model's rates.

### PAPER.md: what changed and why

| Where | Change | Why |
|---|---|---|
| Header | Marked revision 2. | |
| Abstract | "independent model reproduces their permit revenue" withdrawn; consistent-timing figures added. | Referee A4, A5: the match relied on an infeasible booking convention. |
| Abstract, §6.3 | "Most equal in the 112-year record" qualified; post-tax comparator added. | A7: a transfer was compared with a pre-tax series. |
| Abstract, §6.2, break item 10 | "Every loosening raises the dividend" qualified. | A6: artifact of near-zero build cost. B3: holders are also an enforcement lobby. |
| §2 | Seven citation corrections: Jones-Tonetti dates, Aghion-Jones-Jones modal verb, Korinek-Suh growth rate, Nordhaus draft, Acemoglu bound, Gechert 0.5 vs 0.3, Hassler quotation (the words "very near zero" are not in the paper). Authors' 1.1 described correctly as capital against the whole labor aggregate. | A11; papers opened. |
| §5 | "96% automatable in 2035" retagged ASSUMED; cap described as a production cap that tightens for chips after 2035; note that η = 0.8 is unsupported. | A12; source audit. |
| §6.1 | "Knife-edge" inference flagged as a statement about the paper's substitute model; 0.6 attributed to the explorer interface; "default preset" corrected to the no-deal Default World preset. | A2, A12. |
| §6.2 | Lag paragraph: feasibility result and the smaller effect in the authors' model. | A4, A5. |
| §3, break items 4, 5 | Flow-of-funds "cash-negative" and "fees exceed the base" marked as dependent on the authors' permit timing. | A5. |
| §6.4 | Debt at a 2% real rate; caveat on the gap-year figures. | A9, B10. |
| §7 | Time-consistency thresholds demoted to intuition; "zero from 2034" identified as a model switch; caveats on the deal hazards. | B1, B4, B6. |
| §8 | Monte Carlo shares no longer called probabilities; variants added; tornado center noted. | A8. |
| Break items 3, 9 | Reworded; entrenchment fix replaced by vested individual shares. | A5, B8. |
| §10 | Nine open limitations added (a to i). | Unfixable items. |
| §12 | New section with all referee results. | |

### Plain-language summary (internal, not shipped)

Rewritten as version 2. Statements withdrawn or changed: "fifty to ninety percent of GDP across my model and theirs" (now the authors' model only, with the consistent-timing figure); the one-year delay "about seventy percent" (now 25 to 45 percent on the authors' model); "the record is twenty-one percent, in 1969" (now the post-tax record, 26 percent in 1976); "a million showed up one time in a hundred" (removed as a probability); "loosening the safety cap always raises the check" (qualified); "protect the share with a supermajority" (replaced by vested shares); "I corrected six claims" (the list has seven).

### Not fixed (open limitations)

See PAPER.md section 10, items (a) to (i). The two that matter most: the growth block cannot test whether explosive growth is possible, and the authors' explorer is internally inconsistent at capital-labor elasticities below 1, so no low-elasticity dividend can be read off their tool.

### Not done

Figures were not redrawn; the five figures show version 1 results, which are unchanged. The authors were not contacted. Nothing was published.

---

## Standing rules and withdrawn claims

Wording withdrawn or forbidden in internal memos that are not shipped. Each is quoted verbatim, with one line of context, so that the site's verifier can find it in this record.

- "seventeen to thirty-two": the collectability pass turned the earlier win count, "twenty-eight to thirty-two of thirty-two" worlds, into "seventeen to thirty-two". Both counts are withdrawn: they scored a win of half a percent as a win (see the collectability referee entry above).
- "both leak about equally": withdrawn by the collectability referee; built in, not found.
- "leaked least in every test": withdrawn by the collectability referee (said of the customer-based, or destination-based, version of the levy); assumed, not tested.
- "call either tax easy to collect": standing rule from the bottom line after all passes: "Do not quote dollar figures, or call either tax easy to collect."
- "Do not say Plan A is the best income plan": standing rule from the comparison verdict. Plan A is a safety plan; its check is no better than a levy's and no easier to collect.
- "DeepMind's favourite policy, free basic services, is not in the comparison": withdrawn in the site dossier pass (above); the phrase is quoted verbatim, including its original spelling.
