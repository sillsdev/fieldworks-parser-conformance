"""Unit tests for scripts/exceptions.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import exceptions

HEAD = "a" * 40
CASES = {"edge-cases/x": {"w1": [], "w2": ["R1|x"]}}


def write(text):
    tmp = tempfile.TemporaryDirectory()
    path = Path(tmp.name) / "status.yaml"
    path.write_text(text, encoding="utf-8")
    return tmp, path


def doc(*rows):
    return "version: 1\nexceptions:\n" + "".join(rows)


CASE_ROW = ("  - case: edge-cases/x\n    kind: pending-upstream\n    ref: sillsdev/FieldWorks#1\n    ref_type: pr\n"
            f"    head: {HEAD}\n    affects: loader\n    reason: r\n")
WORD_ROW = ("  - case: edge-cases/x\n    word: w1\n    kind: reference-defect\n    ref: sillsdev/machine#2\n"
            "    ref_type: issue\n    affects: engine\n    reason: r\n    intended: R0|a\n")


class Problems(unittest.TestCase):
    def check(self, text):
        tmp, path = write(text)
        with tmp:
            return exceptions.problems(path, CASES)

    def test_valid_rows_have_no_problems(self):
        self.assertEqual(self.check(doc(CASE_ROW, WORD_ROW)), [])

    def ruled(self, reason, row=WORD_ROW):
        return self.check(doc(row.replace("reason: r\n", f"reason: \"{reason}\"\n")))

    def test_an_owner_ruling_citing_the_rows_own_issue_is_valid(self):
        url = "https://github.com/sillsdev/machine/issues/2#issuecomment-7413395603"
        self.assertEqual(self.ruled(f"Whole span. Owner ruling: {url}"), [])

    def test_an_owner_ruling_on_another_issue_is_refused(self):
        url = "https://github.com/sillsdev/machine/issues/3#issuecomment-7413395603"
        self.assertTrue(any("row's ref" in m for m in self.ruled(f"Owner ruling: {url}")))

    def test_an_owner_ruling_in_a_bad_form_is_refused(self):
        for bad in ("https://github.com/sillsdev/machine/issues/2", "https://github.com/sillsdev/machine/pull/2#issuecomment-1",
                    "https://github.com/sillsdev/machine/issues/2#issuecomment-x", "the owner agreed"):
            self.assertTrue(any("must be followed" in m for m in self.ruled(f"Owner ruling: {bad}")), bad)

    def test_an_owner_ruling_on_a_pending_upstream_row_is_refused(self):
        url = "https://github.com/sillsdev/FieldWorks/issues/1#issuecomment-5"
        found = self.check(doc(CASE_ROW.replace("reason: r\n", f"reason: \"Owner ruling: {url}\"\n")))
        self.assertTrue(any("reference-defect" in m for m in found))

    def test_a_stress_test_case_takes_no_exception(self):
        self.assertTrue(self.check(doc(CASE_ROW.replace("edge-cases/x", "stress/edge-cases/x"))))

    def test_a_word_row_may_sit_on_a_parsing_word(self):
        self.assertEqual(self.check(doc(WORD_ROW.replace("w1", "w2"))), [])

    def test_a_row_must_name_a_test_case_and_a_word_of_it(self):
        self.assertTrue(any("names no test case" in p for p in self.check(doc(CASE_ROW.replace("edge-cases/x", "edge-cases/y")))))
        self.assertTrue(any("no such word" in p for p in self.check(doc(WORD_ROW.replace("w1", "w9")))))

    def test_a_word_row_needs_intended_and_a_case_row_must_not_have_it(self):
        self.assertTrue(self.check(doc(WORD_ROW.replace("    intended: R0|a\n", ""))))
        self.assertTrue(self.check(doc(CASE_ROW + "    intended: R0|a\n")))

    def test_intended_is_no_parse_or_sorted_signatures_that_differ_from_the_expected_result(self):
        w2 = WORD_ROW.replace("w1", "w2")
        def row(base, value):
            return base.replace("intended: R0|a", f"intended: {value}")
        self.assertEqual(self.check(doc(row(WORD_ROW, "'R0|a; R1|a'"))), [])
        self.assertEqual(self.check(doc(row(WORD_ROW, "'R0|a; R0|a'"))), [])
        self.assertEqual(self.check(doc(row(w2, "no parse"))), [])
        self.assertTrue(any("no defect" in p for p in self.check(doc(row(WORD_ROW, "no parse")))))
        self.assertTrue(any("no defect" in p for p in self.check(doc(row(w2, "R1|x")))))
        self.assertTrue(any("sorted" in p for p in self.check(doc(row(WORD_ROW, "'R1|a; R0|a'")))))
        self.assertTrue(any("must be" in p for p in self.check(doc(row(WORD_ROW, "R0")))))
        self.assertTrue(any("must be" in p for p in self.check(doc(row(WORD_ROW, "'R0|a;R1|a'")))))

    def test_class_members_are_compared_as_a_set(self):
        cases = {"edge-cases/x": {"w2": ["R1|b[ae]t"]}}
        tmp, path = write(doc(WORD_ROW.replace("w1", "w2").replace("R0|a", "R1|b[ea]t")))
        with tmp:
            self.assertTrue(any("no defect" in p for p in exceptions.problems(path, cases)))

    def test_a_multicharacter_class_member_stays_whole_when_sorting(self):
        self.assertEqual(exceptions._set_classes("R|b[a(ch)e]t"), exceptions._set_classes("R|b[(ch)ea]t"))
        self.assertNotEqual(exceptions._set_classes("R|b[a(ch)]t"), exceptions._set_classes("R|b[a(hc)]t"))

    def test_a_pr_needs_a_head_and_an_issue_must_not_have_one(self):
        self.assertTrue(self.check(doc(CASE_ROW.replace(f"    head: {HEAD}\n", ""))))
        self.assertTrue(self.check(doc(WORD_ROW + f"    head: {HEAD}\n")))

    def test_unknown_keys_and_kinds_are_refused(self):
        self.assertTrue(self.check(doc(CASE_ROW + "    surprise: 1\n")))
        self.assertTrue(self.check(doc(CASE_ROW.replace("pending-upstream", "aspirational"))))

    def test_duplicate_rows_are_refused(self):
        self.assertTrue(any("duplicate" in p for p in self.check(doc(CASE_ROW, CASE_ROW))))


class Report(unittest.TestCase):
    def run_with(self, state, strict=True):
        rows = [{"case": "edge-cases/x", "kind": "pending-upstream", "ref": "jira:LT-1", "ref_type": "issue",
                 "affects": "loader", "reason": "r"}]
        with mock.patch("builtins.print"):
            return exceptions.report(strict=strict, rows=rows, resolver=lambda e, c: (state, "r"))

    def test_strict_fails_on_every_state_that_needs_a_human_decision(self):
        for state in ("merged", "closed-unmerged", "issue-closed", "rejected"):
            self.assertEqual(self.run_with(state), 1, state)
        for state in ("pending", "satisfied"):
            self.assertEqual(self.run_with(state), 0, state)
        self.assertEqual(self.run_with("rejected", strict=False), 0)

    def test_strict_fails_loudly_on_an_unreadable_github_ref(self):
        rows = [{"case": "edge-cases/x", "word": "w", "kind": "reference-defect", "ref": "sillsdev/machine#1",
                 "ref_type": "issue", "affects": "engine", "reason": "r"}]
        with mock.patch("builtins.print") as out:
            code = exceptions.report(strict=True, rows=rows, resolver=lambda e, c: ("unreadable", "gh unavailable"))
        text = "\n".join(str(c.args[0]) for c in out.call_args_list)
        self.assertEqual(code, 1)
        self.assertIn("edge-cases/x", text)
        self.assertIn("sillsdev/machine#1", text)
        self.assertIn("gh auth", text)

    def test_a_jira_row_without_credentials_warns_but_passes(self):
        rows = [{"case": "edge-cases/x", "kind": "pending-upstream", "ref": "jira:LT-1", "ref_type": "issue",
                 "affects": "loader", "reason": "r"}]
        with mock.patch("builtins.print") as out:
            code = exceptions.report(strict=True, rows=rows, resolver=lambda e, c: ("pending", "jira unchecked (x)"))
        self.assertEqual(code, 0)
        self.assertTrue(any(str(c.args[0]).startswith("WARNING") for c in out.call_args_list))


if __name__ == "__main__":
    unittest.main()
