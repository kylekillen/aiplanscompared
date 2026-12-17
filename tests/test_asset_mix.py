"""Asset mix (2026-12-08): the example households own what the 2025 Survey of Consumer Finances says.

Standard library only.  Run with `make test` (or: python -m unittest discover -s tests).
Reads paper/results.json and, if set, PLANS_ASSET_RESULTS (a path), e.g. a results file built with the switch on.
While the switch is parked (compare.py ASSET_MIX off) the published results carry no asset_mix block and the test says so.
"""
import json, os, unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper")


class AssetMix(unittest.TestCase):
    def _check(self, path):
        site = json.load(open(path))["site"]
        if "asset_mix" not in site:
            self.skipTest(f"{os.path.basename(path)}: asset mix is parked (switch off); examples hold no assets")
        am = site["asset_mix"]
        pro = am["holdings"]["displaced_professional"]
        nw = sum(v for k, v in pro.items() if k != "income_from_assets_2025")
        self.assertGreater(nw, 1.0e6)                                  # SCF 2025: median net worth $1.09M at the typical mix (gross of other debts)
        self.assertTrue(30e3 < pro["income_from_assets_2025"] < 40e3)
        hs = list(am["wealth_group_housing_share_dfa"].values())
        self.assertTrue(all(a > b for a, b in zip(hs, hs[1:])))       # the richer the group, the smaller the share in housing (DFA)
        out = site["outcomes"]
        for w in ("little_happens", "fast", "very_fast", "explosive"):
            for p in ("none", "pick", "altman"):
                v = am["professional_variants"][p][w]
                # the variant with no savings ends no better off in dollars (each figure is a multiple of its own 2025 income;
                # the professional with savings also had what the savings earned)
                wage = site["baseline_2025"]["professional_wage"]
                self.assertLessEqual(v["professional_no_savings"]["in_2040"]["low"] * wage,
                                     v["displaced_professional"]["in_2040"]["low"] * (wage + pro["income_from_assets_2025"]) * 1.000001)
            self.assertGreater(out["none"]["own_scale"][w]["classes"]["displaced_professional"]["in_2040"]["low"], 0.1)

    def test_published_results(self):
        self._check(os.path.join(HERE, "results.json"))

    def test_asset_mix_run(self):
        p = os.environ.get("PLANS_ASSET_RESULTS")
        if not p: self.skipTest("PLANS_ASSET_RESULTS not set")
        self._check(p)


if __name__ == "__main__":
    unittest.main()
