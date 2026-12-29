"""python3 -m unittest discover -s scripts -p test_*.py"""
import unittest

import features
from suite import LABEL_SEP, child_labels, constructs


class FeaturePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.problems = features.build()
        cls.page = features.markdown(cls.data)

    def test_every_pick_is_sound(self):
        self.assertEqual([], self.problems)

    def test_every_label_is_on_the_page(self):
        labels = constructs() + list(child_labels())
        self.assertEqual(labels, [f["label"] for f in self.data["features"]])
        for f in self.data["features"]:
            shown = f["heading"] if f["example"] else f["label"]
            self.assertIn(shown, self.page)

    def test_every_top_level_label_has_a_question_and_a_group(self):
        self.assertEqual(sorted(constructs()), sorted(features.TITLES))
        for label in constructs():
            self.assertNotIn(LABEL_SEP, label)
            self.assertIn(features.TITLES[label][1], features.GROUPS)

    def test_the_counts_match_the_entries(self):
        counts = self.data["counts"]
        examples = [f["example"] for f in self.data["features"] if f["example"]]
        self.assertEqual(counts["with_example"], len(examples))
        self.assertEqual(counts["with_refused_word"], sum(1 for e in examples if e["refused"]))

    def test_the_site_page_has_no_relative_links(self):
        site = features.site_page("[a](../languages/x/grammar.xml) [b](adr/0014.md) [c](#top) [d](https://e.org)", "https://h/blob/1/")
        self.assertIn("[a](https://h/blob/1/languages/x/grammar.xml) [b](https://h/blob/1/docs/adr/0014.md)", site)
        self.assertIn("[c](#top) [d](https://e.org)", site)

    def test_cell_tags_are_not_shown(self):
        self.assertEqual("Control: x.", features.plain_note("[cell a] Control: x."))
        self.assertNotIn("[cell", self.page)


if __name__ == "__main__":
    unittest.main()
