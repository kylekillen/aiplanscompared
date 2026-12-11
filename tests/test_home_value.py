"""A home's rental value moves with the model's own housing price (8 Dec 2026).

The referee found the home's imputed rent growing with land rent (28 times by 2040 in the very fast world) while the same
household's housing price was capped at seven times: the gap was booked as income no one receives.  This test keeps the two on
one path for every pace and year.  Standard library only.  Run with `make test` (or: python -m unittest discover -s tests).
"""
import json, math, os, unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper")


def housing_price(mr):
    return 7.0 ** min(1.0, math.log(max(mr, 1.0001)) / math.log(15.6))


class HomeValue(unittest.TestCase):
    def test_rental_value_follows_housing_price(self):
        site = json.load(open(os.path.join(HERE, "results.json")))["site"]
        if "asset_mix" not in site:
            self.skipTest("asset mix is off; no home is counted")
        paths = site["asset_mix"]["class_paths_no_plan_owners_keep"]
        self.assertGreaterEqual(len(paths), 4)
        for pace, years in paths.items():
            for y, v in years.items():
                hp = v["housing_price_per_2025"]
                # no plan, so no land tax: rental value per 2025 dollar of home equals the housing price index
                self.assertAlmostEqual(v["land_income_per_2025_dollar"], hp, delta=0.002 * max(hp, 1.0), msg=f"{pace} {y}")
                self.assertLessEqual(hp, 7.0 + 1e-9)
                # the basket price the household pays includes that same housing, so the home cannot outrun the basket by more
                # than housing's own rise
                self.assertLessEqual(v["land_income_per_2025_dollar"], 7.0 + 1e-3)

    def test_code_uses_one_path(self):
        src = open(os.path.join(HERE, "code", "compare.py")).read()
        self.assertIn('housing_price(float(wd["Yw"][t] / wd["Yw"][0]))', src)   # rental value
        self.assertGreaterEqual(src.count("housing_price(m)"), 1)                # every consumer basket (compare.price_block)
        self.assertNotIn('float(wd["Zi"][t] / wd["Zi"][0])', src)                # the old land-rent path is gone


if __name__ == "__main__":
    unittest.main()
