# 2026-12-11: READ figures and phrases for indexed benefits, schooling's share of spending and the Anthropic
# acceleration paper.  exec'd by site_arm.py just before the check loop, after round8_read.py; each is looked for in the saved
# source text on every build.
_READ += [
 ("crs_cola_never_negative", None, "benefits/crs-94-803-cola.txt", r"COLA\s+can\s+never\s+be\s+negative,\s+and\s+benefit\s+levels\s+are\s+not\s+reduced"),
 ("crs_cola_follows_cpiw", None, "benefits/crs-94-803-cola.txt", r"Social\s+Security\s+COLAs\s+are\s+based\s+on\s+changes\s+in\s+the\s+Consumer\s+Price\s+Index"),
 ("bls_ce_2023_education_dollars", 1656, "prices/bls-CXUEDUCATNLB0101M-2023.json", r'"year":"2023","period":"A01","periodName":"Annual","value":"1656"'),
 ("bls_ce_2023_total_spending_dollars", 77280, "prices/bls-CXUTOTALEXPLB0101M-2023.json", r'"year":"2023","period":"A01","periodName":"Annual","value":"77280"'),
 ("anthropic_accel_better_than_even_2028", 2028, "anthropic/acceleration-2026-12-10.txt", r"there\s+is\s+a\s+better\s+than\s+even\s+chance\s+that\s+by\s+the\s+end\s+of\s+2028"),
 ("anthropic_accel_vastly_more_capable", None, "anthropic/acceleration-2026-12-10.txt", r"AI\s+will\s+be\s+vastly\s+more\s+capable\s+than\s+the\s+best\s+humans\s+at\s+most\s+cognitive\s+tasks"),
 ("anthropic_accel_not_gdp", None, "anthropic/acceleration-2026-12-10.txt", r"since\s+intelligence\s+is\s+not\s+GDP"),
 ("anthropic_accel_no_rapid_productivity", None, "anthropic/acceleration-2026-12-10.txt", r"possible\s+to\s+have\s+rapid\s+improvements\s+in\s+AI\s+without\s+correspondingly\s+rapid,\s+near-term\s+improvements\s+in\s+economy-wide\s+productivity"),
 ("anthropic_accel_subjective_guess", None, "anthropic/acceleration-2026-12-10.txt", r"the\s+authors.\s+subjective\s+guess"),
 ("bls_cpi_durables_2000_01", 125.3, "prices/fred_CUSR0000SAD_durables.md", r"\|\s*2000-01-01\s*\|\s*125\.300\s*\|"),
 ("bls_cpi_durables_2025_01", 122.907, "prices/fred_CUSR0000SAD_durables.md", r"\|\s*2025-01-01\s*\|\s*122\.907\s*\|"),
 ("bls_cpi_services_2000_01", 192.0, "prices/fred_CUSR0000SAS_services.md", r"\|\s*2000-01-01\s*\|\s*192\.000\s*\|"),
 ("bls_cpi_services_2025_01", 412.139, "prices/fred_CUSR0000SAS_services.md", r"\|\s*2025-01-01\s*\|\s*412\.139\s*\|"),
 # the running cost of automation in the jobs-go-no-boom case (AUTO_COST in compare.py)
 ("acemoglu_robot_cost_saving", 30, "autocost/acemoglu-simple-macro.txt", r"expert\s+reports\s+put\s+cost\s+savings\s+at\s+about\s+30%\s+of\s+labour\s+costs"),
 ("acemoglu_ai_labour_cost_saving", 27, "autocost/acemoglu-simple-macro.txt", r"average\s+labour\s+cost\s+savings\s+are\s+27%"),
 ("gdpval_naive_cost_ratio_gpt5", 474, "autocost/gdpval.txt", r"1\.39x\s+474x"),
 ("planA_build_cost_negligible", None, "economics-of-plan-a.txt", r"comparatively\s+negligible\s+costs\s+of\s+actually\s+producing\s+the\s+AI\s+and\s+robots"),
 # free entry into the remaining work (compare.py FREE_ENTRY, REENTRY_LOSS, GATED)
 ("jls_displaced_long_term_loss", 25, "freeentry/jls1993-upjohn.txt", r"long-term\s+losses\s+average\s+25\s+percent\s+per\s+year"),
 ("autor_expertise_premium_scarce", None, "freeentry/autor-2024-noema.txt", r"Expertise\s+commands\s+a\s+market\s+premium\s+if\s+it\s+is\s+both\s+necessary\s+for\s+accomplishing\s+an\s+objective\s+and\s+relatively\s+scarce"),
 ("acemoglu_restrepo_displacement_effect", None, "freeentry/acemoglu-restrepo-2019-jep.txt", r"shifts\s+the\s+task\s+content\s+of\s+production\s+against\s+labor\s+because\s+of\s+a\s+displacement\s+effect"),
 ("acemoglu_restrepo_reinstatement_effect", None, "freeentry/acemoglu-restrepo-2019-jep.txt", r"reinstatement\s+effect,\s+and\s+always\s+raises\s+the\s+labor\s+share"),
 # the rich's spending buys human services (compare.py SVC)
 ("hubmer_p90_p10_gap_low", 6, "hubmer-2023/Hubmer_RPT.txt", r"the\s+gap\s+between\s+the\s+90th\s+and\s+10th\s+percentile\s+amounts\s+to\s+6\S8\s+percentage\s+points"),
 ("hubmer_p90_p10_gap_high", 8, "hubmer-2023/Hubmer_RPT.txt", r"the\s+gap\s+between\s+the\s+90th\s+and\s+10th\s+percentile\s+amounts\s+to\s+6\S8\s+percentage\s+points"),
 ("hubmer_richer_spend_labor_intensive", None, "hubmer-2023/Hubmer_RPT.txt", r"richer\s+households\s+spend\s+relatively\s+more\s+on\s+labor-intensive\s+goods\s+and\s+services\s+as\s+a\s+fraction\s+of\s+their\s+total\s+expenditure"),
 ("hubmer_linear_except_top", None, "hubmer-2023/Hubmer_RPT.txt", r"The\s+shape\s+of\s+these\s+relations\s+is\s+close\s+to\s+linear,\s+except\s+for\s+the\s+top\s+percentiles"),
 ("hubmer_within_category_stronger", None, "hubmer-2023/Hubmer_RPT.txt", r"one\s+would\s+expect\s+the\s+effect\s+to\s+be\s+even\s+stronger"),
 ("dsz_saving_top_5_percent", 37, "hubmer-2023/dynan-skinner-zeldes-2004.txt", r"37\s+percent\s+for\s+those\s+in\s+the\s+top\s+5\s+percent\s+of\s+the\s+income\s+distribution"),
 ("dsz_saving_top_1_percent", 51, "hubmer-2023/dynan-skinner-zeldes-2004.txt", r"and\s+51\s+percent\s+for\s+those\s+in\s+the\s+top\s+25\s+We\s+are\s+able[\s\S]{0,2000}?\n1\s+percent\."),
 ("moll_richer_labor_intensive", None, "moll-2026/AIDP.txt", r"Richer\s+house-\s*holds\s+devote\s+larger\s+shares\s+of\s+their\s+budgets\s+to\s+labor-intensive\s+services"),
 ("moll_in_person_low_middle", None, "moll-2026/AIDP.txt", r"expands\s+in\s+labor-intensive,\s+in-person\s+services\s+such\s+as\s+education,\s+care,\s+hospitality,\s+and\s+food\s+service,\s+gains\s+are\s+more\s+likely\s+to\s+reach\s+low-\s+and\s+middle-income\s+workers"),
 ("moll_high_income_skill_tilt", None, "moll-2026/AIDP.txt", r"demand\s+may\s+tilt\s+toward\s+skill-intensive\s+services\s+and\s+highly\s+educated\s+work-\s*ers"),
 ("hubmer_under_some_assumptions", None, "hubmer-2023/Hubmer_RPT.txt", r"Under\s+some\s+assumptions\s+formalized\s+in\s+Section\s+5\.1,\s+the\s+relation\s+can\s+be\s+interpreted\s+as\s+an\s+income\s+effect"),
 ("hubmer_offset_until_early_1980s", None, "hubmer-2023/Hubmer_RPT.txt", r"until\s+the\s+early\s+1980s\s+K-L\s+substitution\s+in\s+production\s+was\s+offset\s+by\s+the\s+income\s+effect"),
 ("moll_saving_evidence_mixed", None, "moll-2026/AIDP.txt", r"Evidence\s+on\s+how\s+saving\s+rates\s+vary\s+with\s+income\s+and\s+wealth\s+is\s+mixed"),
 ("moll_skill_intensive", None, "moll-2026/AIDP.txt", r"their\s+spending\s+tilts\s+toward\s+skill-\s*intensive\s+services\s+such\s+as\s+medicine,\s+education,\s+finance,\s+and\s+business\s+services"),
]
