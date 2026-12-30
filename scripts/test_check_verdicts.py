"""Unit tests for scripts/check_verdicts.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import unittest

import check_verdicts

ISSUE = "[#1](https://github.com/sillsdev/fieldworks-parser-conformance/issues/1)"


def doc(*rows):
    return "\n".join([check_verdicts.HEADER, "|---|---|---|---|---|", *rows])


class Verdicts(unittest.TestCase):
    def found(self, *rows):
        return check_verdicts.problems(doc(*rows))

    def test_each_verdict_passes_and_a_struck_row_needs_none(self):
        self.assertEqual(
            self.found(
                "| 1 | a | loader | FieldWorks bug | why LT-12 |",
                "| 2 | b | loader | don't care | why |",
                f"| 3 | c | loader | uncertain | why {ISSUE} |",
                "| 4 | ~~struck~~ | loader | - | producible |",
            ),
            [],
        )

    def test_multi_part_row_passes(self):
        self.assertEqual(
            self.found(
                f"| 1 | a | loader | x: FieldWorks bug; y: don't care; z: uncertain | x: LT-12; y: no need; z: {ISSUE} |"
            ),
            [],
        )

    def test_multi_part_mismatch_fails(self):
        self.assertIn(
            "do not match",
            self.found("| 1 | a | loader | x: FieldWorks bug; y: don't care | x: LT-12; w: no need |")[0],
        )

    def test_multi_part_missing_ticket_fails(self):
        self.assertIn(
            "needs an LT key",
            self.found("| 1 | a | loader | x: FieldWorks bug; y: don't care | x: no ticket; y: no need |")[0],
        )

    def test_duplicate_row_number_fails(self):
        self.assertIn(
            "duplicate row number",
            self.found("| 1 | a | loader | don't care | why |", "| 1 | b | loader | don't care | why |")[0],
        )

    def test_unknown_verdict(self):
        self.assertIn("is not one of", self.found("| 1 | a | loader | maybe | LT-12 |")[0])

    def test_bug_and_uncertain_need_a_ticket_or_issue(self):
        for verdict in ("FieldWorks bug", "uncertain"):
            self.assertIn("needs an LT key", self.found(f"| 1 | a | loader | {verdict} | why |")[0])

    def test_dont_care_needs_a_reason(self):
        self.assertIn("needs a reason", self.found("| 1 | a | loader | don't care | - |")[0])

    def test_missing_cell(self):
        self.assertIn("needs 5 cells", self.found("| 1 | a | loader | don't care |")[0])

    def test_shape_row_after_a_blank_line(self):
        text = doc("| 1 | a | loader | don't care | why |", "", "| 2 | ~~struck~~ | loader | - | producible |")
        self.assertIn("outside its table", check_verdicts.problems(text)[0])

    def test_link_label_and_url_differ(self):
        wrong = ISSUE.replace("[#1]", "[#274]")
        self.assertIn("labelled #274", self.found(f"| 1 | a | loader | uncertain | why {wrong} |")[0])

    def test_the_committed_document_passes(self):
        self.assertEqual(check_verdicts.problems(check_verdicts.DOC.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
