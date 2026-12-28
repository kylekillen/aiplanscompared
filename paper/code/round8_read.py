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
 # Daily batch 2026-12-28: Lashkari, Li, Qiu and Thompson (2026), abstract only.
 ("lashkari_vision_firms_2035", 23, "papers-2026-12/lashkari-abstract.txt", r"reaching\s+23%\s+of\s+firms\s+\(60%\s+of\s+employment\)\s+by\s+2035"),
 ("lashkari_vision_employment_2035", 60, "papers-2026-12/lashkari-abstract.txt", r"reaching\s+23%\s+of\s+firms\s+\(60%\s+of\s+employment\)\s+by\s+2035"),
 ("lashkari_vision_year", 2035, "papers-2026-12/lashkari-abstract.txt", r"reaching\s+23%\s+of\s+firms\s+\(60%\s+of\s+employment\)\s+by\s+2035"),
 ("worldbank_us_resource_rents_2020", 0.33, "land/worldbank-us-natural-resource-rents.json", r'"date":"2020","value":0\.3295'),
]
