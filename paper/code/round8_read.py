# Round 8 (2026-12-07): READ figures and phrases newly quoted in the copy about the land and resource part.  exec'd by
# site_arm.py just before the check loop, after round2_read.py; each is looked for in the saved source text on every build.
_READ += [
 ("iaao_level_low", 0.90, "land/round8/iaao-standard-on-ratio-studies.txt", r"between\s+0\.90\s+and\s+1\.10\s+is\s+considered\s+acceptable\s+for\s+any\s+class\s+of\s+property"),
 ("iaao_level_high", 1.10, "land/round8/iaao-standard-on-ratio-studies.txt", r"between\s+0\.90\s+and\s+1\.10\s+is\s+considered\s+acceptable\s+for\s+any\s+class\s+of\s+property"),
 ("iaao_cod_vacant_low", 10, "land/round8/iaao-standard-on-ratio-studies.txt", r"Vacant\s+Land\s+10\.0\s+to\s+20\.0"),
 ("iaao_cod_vacant_high", 20, "land/round8/iaao-standard-on-ratio-studies.txt", r"Vacant\s+Land\s+10\.0\s+to\s+20\.0"),
 ("gao_take_gulf_of_mexico", 43, "land/round8/gao-07-676r.txt", r"Gulf\s+of\s+Mexico\s+\(43\s+percent\)"),
 ("gao_take_norway", 76, "land/round8/gao-07-676r.txt", r"Norway\s+\(76\s+percent\)"),
 ("gao_take_among_lowest", None, "land/round8/gao-07-676r.txt", r"one\s+of\s+the\s+lowest\s+government\s+takes\s+in\s+the\s+world"),
 ("lincoln_land_values_not_always_accurate", None, "land/round8/lincoln-dye-england-2010.txt", r"this\s+information\s+is\s+not\s+always\s+accurate"),
 ("lincoln_pittsburgh_assessments", None, "land/round8/lincoln-dye-england-2010.txt", r"infrequent\s+and\s+inaccurate\s+assessments"),
 # Daily batch 2026-12-12: Clancy, "Growth with incomplete automation" (11 Dec 2026), on Jones and Tonetti.
 ("clancy_incomplete_never_share", 3, "clancy/substack-growth-with-incomplete-automation.txt", r"assume\s+that\s+3%\s+of\s+tasks\s+can\s+never\s+be\s+automated"),
 ("clancy_incomplete_peak_below", 20, "clancy/substack-growth-with-incomplete-automation.txt", r"peaks\s+a\s+bit\s+below\s+20%\s+in\s+the\s+early\s+2040s"),
 ("clancy_incomplete_peak_decade", 2040, "clancy/substack-growth-with-incomplete-automation.txt", r"peaks\s+a\s+bit\s+below\s+20%\s+in\s+the\s+early\s+2040s"),
 ("clancy_incomplete_upper_bound", None, "clancy/substack-growth-with-incomplete-automation.txt", r"illustrative\s+upper\s+bound"),
 ("clancy_incomplete_explodes_year", 2050, "clancy/substack-growth-with-incomplete-automation.txt", r"growth\s+rate\s+explodes\s+by\s+the\s+year\s+2050"),
 ("clancy_incomplete_not_realistic", None, "clancy/substack-growth-with-incomplete-automation.txt", r"illustrative\s+upper\s+bound\s+exercise,\s+not\s+a\s+realistic\s+one"),
 ("clancy_incomplete_upper_bound_on_growth", None, "clancy/substack-growth-with-incomplete-automation.txt", r"an\s+illustrative\s+upper\s+bound\s+on\s+growth"),
 ("clancy_incomplete_jt_substitution", None, "clancy/substack-growth-with-incomplete-automation.txt", r"Jones\s+and\s+Tonetti\s+assume\s+-4"),
 ("clancy_incomplete_typical_rate", None, "clancy/substack-growth-with-incomplete-automation.txt", r"growth\s+only\s+ever\s+gets\s+slightly\s+faster"),
 # Daily batch 2026-12-28: Lashkari, Li, Qiu and Thompson (2026), abstract only.
 ("lashkari_vision_firms_2035", 23, "papers-2026-12/lashkari-abstract.txt", r"reaching\s+23%\s+of\s+firms\s+\(60%\s+of\s+employment\)\s+by\s+2035"),
 ("lashkari_vision_employment_2035", 60, "papers-2026-12/lashkari-abstract.txt", r"reaching\s+23%\s+of\s+firms\s+\(60%\s+of\s+employment\)\s+by\s+2035"),
 ("lashkari_vision_year", 2035, "papers-2026-12/lashkari-abstract.txt", r"reaching\s+23%\s+of\s+firms\s+\(60%\s+of\s+employment\)\s+by\s+2035"),
 ("lashkari_vision_task_share", 3.5, "papers-2026-12/poidwp152.txt", r"constituting\s+3\.5%\s+of\s+total\s+tasks"),
 ("lashkari_compute_price_fall", 26.4, "papers-2026-12/poidwp152.txt", r"decline\s+of\s+26\.4%\s+in\s+the\s+dollar\s+cost\s+per\s+FLOP"),
 ("lashkari_compute_price_fall_fast", 74, "papers-2026-12/poidwp152.txt", r"price\s+of\s+machines\s+corresponding\s+to\s+74\.0%"),
 ("lashkari_vision_output_2075", 7, "papers-2026-12/poidwp152.txt", r"output\s+rises\s+by\s+about\s+7%\s+by\s+2075"),
 ("lashkari_vision_output_year", 2075, "papers-2026-12/poidwp152.txt", r"output\s+rises\s+by\s+about\s+7%\s+by\s+2075"),
 ("worldbank_us_resource_rents_2020", 0.33, "land/worldbank-us-natural-resource-rents.json", r'"date":"2020","value":0\.3295'),
]
