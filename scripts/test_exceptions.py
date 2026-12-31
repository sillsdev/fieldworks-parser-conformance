"""Unit tests for scripts/exceptions.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import exceptions

HEAD = "a" * 40
CASES = {"edge-cases/x": {"w1": [], "w2": ["R1|x"]}}
VARIANTS = {"edge-cases/x": {"two": {"w1": ["R0|a"]}, "three": {"w2": []}}}
SHAPES = {"derivational-rule/subrule/RequiredEnvironments", "check/mpr-feature-groups"}


def write(text):
    tmp = tempfile.TemporaryDirectory()
    path = Path(tmp.name) / "status.yaml"
    path.write_text(text, encoding="utf-8")
    return tmp, path


def doc(*rows):
    return "version: 2\nexceptions:\n" + "".join(rows)


CASE_ROW = ("  - case: edge-cases/x\n    kind: pending-upstream\n    ref: sillsdev/FieldWorks#1\n    ref_type: pr\n"
            f"    head: {HEAD}\n    affects: loader\n    reason: r\n")
WORD_ROW = ("  - case: edge-cases/x\n    word: w1\n    kind: engine-deviation\n    engine: hermitcrab\n    ref: sillsdev/machine#2\n"
            "    ref_type: issue\n    affects: engine\n    reason: r\n    actual: R0|a\n")


class Problems(unittest.TestCase):
    def check(self, text):
        tmp, path = write(text)
        with tmp:
            return exceptions.problems(path, CASES, VARIANTS, SHAPES)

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
        self.assertTrue(any("engine-deviation" in m for m in found))

    def test_a_wont_fix_cites_a_comment_on_the_rows_own_issue_in_the_same_form(self):
        url = "https://github.com/sillsdev/machine/issues/2#issuecomment-7413395603"
        self.assertEqual(self.ruled(f"Declined rule. Won't fix: {url}"), [])
        self.assertTrue(any("row's ref" in m for m in self.ruled(f"Won't fix: {url.replace('issues/2#', 'issues/3#')}")))
        self.assertTrue(any("must be followed" in m for m in self.ruled("Won't fix: later")))

    def test_a_stress_test_case_takes_no_exception(self):
        self.assertTrue(self.check(doc(CASE_ROW.replace("edge-cases/x", "stress/edge-cases/x"))))

    def test_a_word_row_may_sit_on_a_parsing_word(self):
        self.assertEqual(self.check(doc(WORD_ROW.replace("w1", "w2"))), [])

    def test_a_row_must_name_a_test_case_and_a_word_of_it(self):
        self.assertTrue(any("names no test case" in p for p in self.check(doc(CASE_ROW.replace("edge-cases/x", "edge-cases/y")))))
        self.assertTrue(any("no such word" in p for p in self.check(doc(WORD_ROW.replace("w1", "w9")))))

    def test_a_word_row_needs_engine_and_actual_and_a_case_row_must_not_have_them(self):
        self.assertTrue(self.check(doc(WORD_ROW.replace("    actual: R0|a\n", ""))))
        self.assertTrue(self.check(doc(WORD_ROW.replace("    engine: hermitcrab\n", ""))))
        self.assertTrue(self.check(doc(WORD_ROW.replace("engine-deviation", "pending-upstream"))))
        self.assertTrue(self.check(doc(CASE_ROW + "    actual: R0|a\n")))
        self.assertTrue(self.check(doc(CASE_ROW + "    engine: hermitcrab\n")))

    def test_actual_is_no_parse_or_sorted_signatures_that_differ_from_the_contract_result(self):
        w2 = WORD_ROW.replace("w1", "w2")
        def row(base, value):
            return base.replace("actual: R0|a", f"actual: {value}")
        self.assertEqual(self.check(doc(row(WORD_ROW, "'R0|a; R1|a'"))), [])
        self.assertEqual(self.check(doc(row(WORD_ROW, "'R0|a; R0|a'"))), [])
        self.assertEqual(self.check(doc(row(w2, "no parse"))), [])
        self.assertTrue(any("no deviation" in p for p in self.check(doc(row(WORD_ROW, "no parse")))))
        self.assertTrue(any("no deviation" in p for p in self.check(doc(row(w2, "R1|x")))))
        self.assertTrue(any("sorted" in p for p in self.check(doc(row(WORD_ROW, "'R1|a; R0|a'")))))
        self.assertTrue(any("must be" in p for p in self.check(doc(row(WORD_ROW, "R0")))))
        self.assertTrue(any("must be" in p for p in self.check(doc(row(WORD_ROW, "'R0|a;R1|a'")))))

    def test_class_members_are_compared_as_a_set(self):
        cases = {"edge-cases/x": {"w2": ["R1|b[ae]t"]}}
        tmp, path = write(doc(WORD_ROW.replace("w1", "w2").replace("R0|a", "R1|b[ea]t")))
        with tmp:
            self.assertTrue(any("no deviation" in p for p in exceptions.problems(path, cases)))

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


class VariantAndShapes(unittest.TestCase):
    check = Problems.check

    def test_a_variant_row_is_graded_against_that_variants_run(self):
        row = WORD_ROW + "    variant: two\n"
        self.assertTrue(any("no deviation" in p for p in self.check(doc(row))), "actual equals variant two's w1")
        self.assertEqual(self.check(doc(row.replace("actual: R0|a", "actual: no parse"))), [])
        three = WORD_ROW.replace("w1", "w2") + "    variant: three\n"
        self.assertEqual(self.check(doc(three.replace("R0|a", "R1|x"))), [])

    def test_a_default_row_and_a_variant_row_for_one_word_are_not_duplicates(self):
        self.assertEqual(self.check(doc(WORD_ROW, WORD_ROW.replace("R0|a", "R9|a") + "    variant: two\n")), [])
        self.assertTrue(any("duplicate" in p for p in self.check(doc(WORD_ROW + "    variant: two\n", WORD_ROW + "    variant: two\n"))))

    def test_a_variant_must_exist_and_belongs_to_a_word_row(self):
        self.assertTrue(any("no such variant" in p for p in self.check(doc(WORD_ROW + "    variant: nine\n"))))
        self.assertTrue(self.check(doc(CASE_ROW + "    variant: two\n")), "a case row has no variant")
        self.assertTrue(self.check(doc(WORD_ROW + "    variant: default\n")), "default is the unkeyed run")
        self.assertTrue(self.check(doc(WORD_ROW + "    variant: Two\n")))

    def test_missing_variant_row_when_variant_matches_base_is_flagged(self):
        cases = {"edge-cases/x": {"w1": ["R1|b[ae]t"], "w2": []}}
        variants = {"edge-cases/x": {"v1": {"w1": ["R1|b[ea]t"], "w2": []}}}
        w1 = WORD_ROW.replace("R0|a", "R1|bat")
        w2 = WORD_ROW.replace("w1", "w2")
        tmp, path = write(doc(w1, w2))
        with tmp:
            found = exceptions.problems(path, cases, variants, SHAPES)
        self.assertEqual(len(found), 2)
        for word in ("'w1'", "'w2'"):
            self.assertTrue(
                any("edge-cases/x" in p and word in p and "'v1'" in p and "sillsdev/machine#2" in p for p in found),
                found,
            )

    def test_present_variant_row_when_variant_matches_base_passes(self):
        cases = {"edge-cases/x": {"w1": ["R1|x"]}}
        variants = {"edge-cases/x": {"v1": {"w1": ["R1|x"]}}}
        var_row = WORD_ROW + "    variant: v1\n"
        tmp, path = write(doc(WORD_ROW, var_row))
        with tmp:
            self.assertEqual(exceptions.problems(path, cases, variants, SHAPES), [])
        tmp, path = write(doc(var_row, WORD_ROW))
        with tmp:
            self.assertEqual(exceptions.problems(path, cases, variants, SHAPES), [])

    def test_variant_output_differing_from_base_needs_no_variant_row(self):
        cases = {"edge-cases/x": {"w1": []}}
        variants = {"edge-cases/x": {"v1": {"w1": ["R0|a"]}}}
        tmp, path = write(doc(WORD_ROW))
        with tmp:
            self.assertEqual(exceptions.problems(path, cases, variants, SHAPES), [])

    def test_machine_679_is_exempt_from_missing_variant_row(self):
        cases = {"edge-cases/x": {"w1": ["R1|x"]}}
        variants = {"edge-cases/x": {"v1": {"w1": ["R1|x"]}}}
        row = WORD_ROW.replace("sillsdev/machine#2", "sillsdev/machine#679")
        tmp, path = write(doc(row))
        with tmp:
            self.assertEqual(exceptions.problems(path, cases, variants, SHAPES), [])

    def test_shapes_name_census_rows_or_named_checks_on_a_whole_case_loader_row(self):
        listed = CASE_ROW + "    shapes:\n    - derivational-rule/subrule/RequiredEnvironments\n    - check/mpr-feature-groups\n"
        self.assertEqual(self.check(doc(listed)), [])
        self.assertTrue(any("no census row" in p for p in self.check(doc(CASE_ROW + "    shapes:\n    - nonsense/key\n"))))
        self.assertTrue(self.check(doc(CASE_ROW + "    shapes: []\n")))
        self.assertTrue(self.check(doc(CASE_ROW + "    shapes:\n    - check/mpr-feature-groups\n    - check/mpr-feature-groups\n")))
        self.assertTrue(self.check(doc(CASE_ROW.replace("affects: loader", "affects: engine") + "    shapes:\n    - check/mpr-feature-groups\n")))
        self.assertTrue(self.check(doc(WORD_ROW + "    shapes:\n    - check/mpr-feature-groups\n")))

    def test_the_real_census_lists_every_key_the_checked_in_rows_use(self):
        keys = exceptions.census_keys()
        self.assertIn("derivational-rule/subrule/RequiredEnvironments", keys)
        self.assertIn("check/language-foot-features", keys)
        self.assertTrue(all(k.count("/") >= 1 for k in keys))


class Report(unittest.TestCase):
    def run_with(self, state, strict=True):
        rows = [{"case": "edge-cases/x", "kind": "pending-upstream", "ref": "jira:LT-1", "ref_type": "issue",
                 "affects": "loader", "reason": "r"}]
        with mock.patch("builtins.print"):
            return exceptions.report(strict=strict, rows=rows, resolver=lambda e, c: (state, "r"), check=lambda: [])

    def test_strict_fails_on_every_state_that_needs_a_human_decision(self):
        for state in ("merged", "closed-unmerged", "issue-closed", "rejected"):
            self.assertEqual(self.run_with(state), 1, state)
        for state in ("pending", "satisfied"):
            self.assertEqual(self.run_with(state), 0, state)
        self.assertEqual(self.run_with("rejected", strict=False), 0)

    def test_strict_fails_on_a_row_the_file_check_refuses_and_plain_status_does_not(self):
        rows = [{"case": "edge-cases/x", "word": "w", "variant": "nine", "kind": "engine-deviation", "engine": "hermitcrab", "ref": "sillsdev/machine#1",
                 "ref_type": "issue", "affects": "engine", "reason": "r", "actual": "R|a"}]
        refused = lambda: ["status.yaml: edge-cases/x word 'w' variant 'nine': the test case has no such variant"]
        with mock.patch("builtins.print") as out:
            strict = exceptions.report(strict=True, rows=rows, resolver=lambda e, c: ("pending", "open"), check=refused)
            plain = exceptions.report(strict=False, rows=rows, resolver=lambda e, c: ("pending", "open"), check=refused)
        self.assertEqual((strict, plain), (1, 0))
        self.assertTrue(any("no such variant" in str(c.args[0]) for c in out.call_args_list))

    def test_each_upstream_ref_is_asked_once_and_every_row_gets_its_own_answer(self):
        def row(case, ref, **more):
            return {"case": case, "kind": "pending-upstream", "ref": ref, "ref_type": "issue", "affects": "engine", "reason": "r", **more}

        head = {"ref_type": "pr", "head": "a" * 40}
        rows = [row("edge-cases/a", "o/r#1"), row("edge-cases/b", "o/r#2"), row("edge-cases/c", "o/r#1"),
                row("edge-cases/d", "o/r#1", affects="loader"), row("edge-cases/e", "o/r#1", **head),
                row("edge-cases/f", "o/r#1", **{**head, "head": "b" * 40})]
        asked = []

        def resolver(e, _):
            asked.append((e["ref"], e["kind"], e["head"], e["affects"]))
            return ("issue-closed", "closed") if e["ref"] == "o/r#1" and e["kind"] == "issue" and e["affects"] == "engine" else ("pending", "open")

        with mock.patch("builtins.print") as out:
            code = exceptions.report(strict=True, rows=rows, resolver=resolver, check=lambda: [])
        text = "\n".join(str(c.args[0]) for c in out.call_args_list)
        self.assertEqual(code, 1)
        self.assertEqual(len(asked), 5)
        self.assertEqual(len(set(asked)), 5)
        closed, pending = text.split("PENDING", 1)
        for case, where in zip("abcdef", (closed, pending, closed, pending, pending, pending)):
            self.assertIn(f"edge-cases/{case}:", where)

    def test_report_cache_separates_owner_ruling_and_unruled_rows(self):
        url = "https://github.com/sillsdev/machine/issues/751#issuecomment-8205886578"
        ruled = {"case": "edge-cases/a", "word": "w1", "kind": "engine-deviation", "engine": "hermitcrab", "ref": "sillsdev/machine#751",
                 "ref_type": "issue", "affects": "engine", "reason": f"Owner ruling: {url}", "actual": "no parse"}
        unruled = {"case": "edge-cases/b", "word": "w2", "kind": "engine-deviation", "engine": "hermitcrab", "ref": "sillsdev/machine#751",
                   "ref_type": "issue", "affects": "engine", "reason": "no ruling", "actual": "no parse"}
        bad_ruling = {"case": "edge-cases/c", "word": "w3", "kind": "engine-deviation", "engine": "hermitcrab", "ref": "sillsdev/machine#751",
                      "ref_type": "issue", "affects": "engine",
                      "reason": "Owner ruling: https://github.com/sillsdev/machine/issues/999#issuecomment-1", "actual": "no parse"}
        pending_ruled = {"case": "edge-cases/d", "kind": "pending-upstream", "ref": "sillsdev/machine#751",
                         "ref_type": "issue", "affects": "engine", "reason": f"Owner ruling: {url}"}
        seen = []

        def resolver(e, _):
            seen.append(e["owner_ruling"])
            if e["owner_ruling"]:
                return ("pending", "closed (NOT_PLANNED); permanent owner ruling")
            return ("issue-closed", "closed (NOT_PLANNED)")

        with mock.patch("builtins.print") as out:
            code = exceptions.report(strict=True, rows=[ruled, unruled, bad_ruling, pending_ruled], resolver=resolver, check=lambda: [])
        text = "\n".join(str(c.args[0]) for c in out.call_args_list)
        self.assertEqual(code, 1)
        self.assertEqual(seen, [True, False])
        closed, pending = text.split("PENDING", 1)
        self.assertIn("edge-cases/a 'w1':", pending)
        for case in ("edge-cases/b 'w2':", "edge-cases/c 'w3':", "edge-cases/d:"):
            self.assertIn(case, closed)

    def test_strict_fails_loudly_on_an_unreadable_github_ref(self):
        rows = [{"case": "edge-cases/x", "word": "w", "kind": "engine-deviation", "engine": "hermitcrab", "ref": "sillsdev/machine#1",
                 "ref_type": "issue", "affects": "engine", "reason": "r", "actual": "no parse"}]
        with mock.patch("builtins.print") as out:
            code = exceptions.report(strict=True, rows=rows, resolver=lambda e, c: ("unreadable", "gh unavailable"), check=lambda: [])
        text = "\n".join(str(c.args[0]) for c in out.call_args_list)
        self.assertEqual(code, 1)
        self.assertIn("edge-cases/x", text)
        self.assertIn("sillsdev/machine#1", text)
        self.assertIn("gh auth", text)

    def test_a_jira_row_without_credentials_warns_but_passes(self):
        rows = [{"case": "edge-cases/x", "kind": "pending-upstream", "ref": "jira:LT-1", "ref_type": "issue",
                 "affects": "loader", "reason": "r"}]
        with mock.patch("builtins.print") as out:
            code = exceptions.report(strict=True, rows=rows, resolver=lambda e, c: ("pending", "jira unchecked (x)"), check=lambda: [])
        self.assertEqual(code, 0)
        self.assertTrue(any(str(c.args[0]).startswith("WARNING") for c in out.call_args_list))


if __name__ == "__main__":
    unittest.main()
