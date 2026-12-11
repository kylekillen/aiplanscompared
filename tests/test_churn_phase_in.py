"""2025 is 1.0 for every household in every run once churn phases in (owner's fix, 2026-12-08).

Standard library only.  Run with `make test` (or: python -m unittest discover -s tests).
Reads paper/results.json, and also PLANS_RESULTS (a path) if set, e.g. a results file built with PLANS_CHURN_PHASE_IN=1.
While the phase-in is parked (compare.py CHURN_PHASE_IN off) the published results carry no check and the test says so.
"""
import json, os, unittest

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paper")


def _files():
    fs = [os.path.join(HERE, "results.json")]
    extra = os.environ.get("PLANS_RESULTS")
    if extra: fs.append(extra)
    return fs


class ChurnPhaseIn(unittest.TestCase):
    def _check(self, path):
        site = json.load(open(path))["site"]
        if "check_2025_is_one" not in site:
            self.skipTest(f"{os.path.basename(path)}: churn phase-in is parked (switch off); churn still applies in full from 2025")
        c = site["check_2025_is_one"]
        self.assertTrue(c["passed"], c)
        self.assertGreater(c["churn_runs_checked"], 0)
        self.assertLess(c["max_abs_deviation_from_one"], c["tolerance"])
        kept = site["churn_phase_in"]["share_kept_by_todays_holders"]
        for world, by_year in kept.items():
            self.assertEqual(by_year["2025"], 1.0, world)                       # no churn before anything has changed
            ys = sorted(by_year, key=int)
            self.assertTrue(all(by_year[a] >= by_year[b] for a, b in zip(ys, ys[1:])), world)   # churn only deepens
            self.assertGreaterEqual(by_year[ys[-1]], site["churn_phase_in"]["share_kept_by_todays_holders_at_full_strength"])

    def test_published_results(self):
        self._check(_files()[0])

    def test_extra_results(self):
        fs = _files()
        if len(fs) < 2: self.skipTest("PLANS_RESULTS not set")
        self._check(fs[1])


if __name__ == "__main__":
    unittest.main()
