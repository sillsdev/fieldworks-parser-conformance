"""Unit tests for scripts/check_verdicts.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import unittest

import check_verdicts

ISSUE = "[#1](https://github.com/sillsdev/fieldworks-parser-conformance/issues/1)"


def doc(*verdicts):
    return "\n".join(["| # | Construct | Why | Deleted |", "|---|---|---|---|", "| 1 | a | b | none |",
                      "| 2 | ~~struck~~ | b | none |", "", "| Row | Part | Verdict | Why | Ticket |", "|---|---|---|---|---|",
                      *verdicts])


class Verdicts(unittest.TestCase):
    def found(self, *verdicts):
        return check_verdicts.problems(doc(*verdicts))

    def test_each_verdict_passes_and_a_struck_row_needs_none(self):
        self.assertEqual(self.found("| 1 | x | FieldWorks bug | why | LT-12 |", "| 1 | y | don't care | why | - |",
                                    f"| 1 | z | uncertain | why | {ISSUE} |"), [])

    def test_row_without_verdict(self):
        self.assertEqual(self.found(), ["row 1 has no verdict"])

    def test_unknown_verdict(self):
        self.assertIn("is not one of", self.found("| 1 | all | maybe | why | LT-12 |")[0])

    def test_bug_and_uncertain_need_a_ticket_or_issue(self):
        for verdict in ("FieldWorks bug", "uncertain"):
            self.assertIn("needs an LT key", self.found(f"| 1 | all | {verdict} | why | - |")[0])

    def test_dont_care_needs_a_reason(self):
        self.assertIn("needs a reason", self.found("| 1 | all | don't care | - | - |")[0])

    def test_verdict_for_an_unknown_row(self):
        self.assertIn("no such row", self.found("| 1 | all | don't care | why | - |", "| 9 | all | don't care | why | - |")[0])

    def test_missing_cell(self):
        self.assertIn("needs 5 cells", self.found("| 1 | all | don't care |")[0])

    def test_malformed_verdict_row(self):
        self.assertIn("outside its table", self.found("| 1 | all | don't care | why | - |", "junk | row")[0])

    def test_shape_row_after_a_blank_line(self):
        text = doc("| 1 | all | don't care | why | - |").replace("| 2 | ~~struck~~", "\n| 2 | ~~struck~~")
        self.assertIn("outside its table", check_verdicts.problems(text)[0])

    def test_link_label_and_url_differ(self):
        wrong = ISSUE.replace("[#1]", "[#274]")
        self.assertIn("labelled #274", self.found(f"| 1 | all | uncertain | why | {wrong} |")[0])

    def test_the_committed_document_passes(self):
        self.assertEqual(check_verdicts.problems(check_verdicts.DOC.read_text(encoding="utf-8")), [])


if __name__ == "__main__":
    unittest.main()
