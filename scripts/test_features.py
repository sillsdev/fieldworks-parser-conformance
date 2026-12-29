"""python3 -m unittest discover -s scripts -p test_*.py"""
import unittest

import features
from suite import child_labels, constructs


class FeaturePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.problems = features.build()
        cls.page = features.markdown(cls.data)

    def test_every_pick_is_sound(self):
        self.assertEqual([], self.problems)

    def test_every_label_is_in_the_table_and_every_question_on_the_page(self):
        self.assertEqual(constructs() + list(child_labels()), [row["label"] for row in self.data["labels"]])
        for e in self.data["entries"]:
            self.assertIn(e["question"], self.page)

    def test_the_counts_match_the_entries(self):
        counts = self.data["counts"]
        examples = [e for e in self.data["entries"] if e["word"]]
        self.assertEqual(counts["with_example"], len(examples))
        self.assertEqual(counts["with_refused_word"], sum(1 for e in examples if e["refused"]))

    def test_the_site_page_has_no_relative_links(self):
        site = features.site_page("[a](../languages/x/grammar.xml) [b](adr/0014.md) [c](#top) [d](https://e.org)", "https://h/blob/1/")
        self.assertIn("[a](https://h/blob/1/languages/x/grammar.xml) [b](https://h/blob/1/docs/adr/0014.md)", site)
        self.assertIn("[c](#top) [d](https://e.org)", site)

    def test_the_page_shows_the_first_paragraph_without_tags(self):
        self.assertEqual("A x.", features.plain_note("[cell a] Control: a x.\nEngine detail."))
        self.assertNotIn("[cell", self.page)


if __name__ == "__main__":
    unittest.main()
