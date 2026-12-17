# The home page's household finder: the band edges its questions use.  exec'd at the end of
# site_arm.py with paired_arm.py.  Adds site/find_yourself only; nothing else in results.json changes.
# Edges sit near the halfway point, in ratio, between neighboring example households (late-2026 dollars a year;
# site/feels_like_2026/base_2025_income_in_2026_dollars and the SCF holdings in site/asset_mix), rounded.
_FY_BASE = ST["feels_like_2026"]["base_2025_income_in_2026_dollars"]
_FY_NW = ST["asset_mix"]["scf_median_net_worth"]
ST["find_yourself"] = {
    "note": ("ASSUMED. Band edges for the home page's household finder. Income edges sit near the halfway point in ratio between neighboring "
             "example households' incomes in late-2026 dollars (the geometric means are in halfway_in_ratio); savings edges near the halfway point "
             "between the entry worker's, the retiree's and the professional's survey net worth; age edges are ours. The finder only points a reader "
             "to the nearest of the eight example households; it computes nothing new."),
    "income_edges": {"low_to_middle": 45000, "middle_to_high": 130000, "high_to_top_1_percent": 800000, "top_1_to_top_0_1_percent": 5000000},
    "halfway_in_ratio": {
        "entry_worker_and_median_worker": _sig((_FY_BASE["entry_worker"] * _FY_BASE["median_worker"]) ** 0.5, 2),
        "median_worker_and_displaced_professional": _sig((_FY_BASE["median_worker"] * _FY_BASE["displaced_professional"]) ** 0.5, 2),
        "displaced_professional_and_top_1_percent": _sig((_FY_BASE["displaced_professional"] * _FY_BASE["top_1_percent"]) ** 0.5, 2),
        "top_1_percent_and_top_0_1_percent": _sig((_FY_BASE["top_1_percent"] * _FY_BASE["top_0_1_percent"]) ** 0.5, 2),
        "savings_entry_worker_and_retiree": _sig((_FY_NW["entry_worker"] * _FY_NW["retiree"]) ** 0.5, 2),
        "savings_retiree_and_displaced_professional": _sig((_FY_NW["retiree"] * _FY_NW["displaced_professional"]) ** 0.5, 2)},
    "savings_edges": {"little_to_some": 50000, "some_to_a_lot": 500000},
    "age_edges": {"young_below": 30, "middle_up_to": 64, "older_from": 65},
}
