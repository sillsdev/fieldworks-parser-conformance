import unittest

import tiers


class TierRules(unittest.TestCase):
    def setUp(self):
        self.all = tiers.compute(excepted={"edge-cases/zz-excepted"})

    def test_every_case_has_a_tier_and_languages_are_core(self):
        self.assertTrue(self.all)
        self.assertTrue(all(t in tiers.TIERS for t, _ in self.all.values()))
        for case, (tier, why) in self.all.items():
            if case.startswith("languages/"):
                self.assertEqual(tier, "core", case)
                self.assertIn("language profile", why)

    def test_an_exception_makes_a_non_core_case_regression(self):
        plain = next(c for c, (t, _) in self.all.items() if t == "extended")
        got = tiers.compute(excepted={plain})
        self.assertEqual(got[plain], ("regression", "exception in status.yaml"))

    def test_the_only_citer_of_a_bug_is_at_least_regression(self):
        import fixture_value

        found = tiers.facts()
        sole = [next(iter(c)) for c in fixture_value.cited_bugs().values() if len(c) == 1 and next(iter(c)) in found]
        self.assertTrue(sole)
        for case in sole:
            self.assertIn(self.all[case][0], ("core", "regression"), case)

    def test_each_label_has_at_most_two_carriers_by_size(self):
        found = tiers.facts()
        for label in {l for f in found.values() for l in f["labels"]}:
            holders = sorted((f["words"], c) for c, f in found.items() if label in f["labels"])
            cheap = [h for h in holders if not found[h[1]]["deep_reapps"]]
            for _, case in (cheap if len(cheap) >= 2 else holders)[:2]:
                self.assertEqual(self.all[case][0], "core", (label, case))

    def test_a_deep_del_reapps_case_does_not_carry_when_cheaper_holders_exist(self):
        found = tiers.facts()
        for case, f in found.items():
            if f["deep_reapps"] and f["labels"]:
                self.assertNotIn("carries", self.all[case][1], case)

    def test_the_committed_grammars_md_tiers_are_current(self):
        import gen_grammars_md
        from suite import ROOT

        text = (ROOT / gen_grammars_md.PAGE).read_text(encoding="utf-8")
        for case, (tier, _) in tiers.compute().items():
            self.assertIn(f"| [{case}](../{case}) | ", text)
            row = next(line for line in text.splitlines() if line.startswith(f"| [{case}](../{case}) | "))
            self.assertEqual(row.split(" | ")[2], tier, case)


if __name__ == "__main__":
    unittest.main()
