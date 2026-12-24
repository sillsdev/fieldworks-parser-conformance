"""The counting of tools/pair-grid: which meetings are credited, which exclusions hold, and when a cell may pass."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "pair-grid"))

import formulas  # noqa: E402
import meet  # noqa: E402
import report  # noqa: E402
import run  # noqa: E402


def step(rule, before, after):
    return {"rule": rule, "in": list(before), "out": list(after), "sub": 0}


def rewrite(name, lhs, rhs, direction="M", left=None, right=None):
    return dict(kind="rewrite", name=name, dir=direction, lhs=list(lhs), subs=[(list(rhs), left, right)])


def realised(rules, steps, unit):
    config = dict(phon=rules, morph=[], steps=[r["name"] for r in rules])
    return meet.meetings({"steps": steps}, config, unit)[0]


def places(rule, before, after, letter):
    return {p for _, _, p in realised([rule], [step("P1", before, after)], (letter, "M", letter, "M", "self"))}


class Meetings(unittest.TestCase):
    swap = dict(kind="metathesis", name="P1", dir="L", pair=("a", "b"))

    def test_two_separate_swaps_do_not_overlap(self):
        self.assertNotIn("overlap", places(self.swap, "abab", "baba", "S"))

    def test_a_sound_swapped_twice_overlaps(self):
        self.assertIn("overlap", places(self.swap, "abb", "bba", "S"))

    def test_two_separate_two_sound_changes_do_not_overlap(self):
        self.assertNotIn("overlap", places(rewrite("P1", "aa", "dd"), "aaaa", "dddd", "C"))

    def test_two_changes_that_share_a_sound_overlap(self):
        self.assertIn("overlap", places(rewrite("P1", "aa", "dd"), "aaa", "ddd", "C"))

    def test_a_later_change_of_a_deleted_sound_is_a_formula_and_is_credited(self):
        rules = [rewrite("P1", "a", "", "L"), rewrite("P2", "bb", "dd", "L")]
        steps = [step("P1", "bab", ["b", "~a", "b"]), step("P2", ["b", "~a", "b"], ["d", "~d", "b"])]
        self.assertIn(("D", "C", "overlap"), realised(rules, steps, ("D", "L", "C", "L", "two")))
        self.assertIsNone(formulas.why_not("D", "C", "two", "overlap"))


class Accounting(unittest.TestCase):
    formula = dict(id="x", first="D", second="D", place="beside", unit=("D", "L", "D", "L", "two"), not_writable=None)

    def cell(self, **unit):
        u = dict(realised={"D D beside": 3}, failed={}, configs=5, done=5, timeouts=0, crashed=0, never_run=0, error_configs=0)
        u.update(unit)
        return report.cell(self.formula, {"DL_DL_two": u}, {})["status"]

    def test_a_clean_unit_passes(self):
        self.assertEqual(self.cell(), "passed")

    def test_a_crash_timeout_or_unrun_grammar_is_never_a_pass(self):
        for unit in (dict(error_configs=1), dict(done=4, timeouts=1), dict(done=4, never_run=1),
                     dict(done=4, crashed=1, error_configs=1)):
            self.assertEqual(self.cell(**unit), "crashed or not run", unit)

    def test_an_excluded_formula_that_words_realise_is_an_error(self):
        units = {"DL_DL_two": dict(realised={"D D beside": 1}, failed={})}
        excluded = dict(self.formula, not_writable="impossible")
        self.assertEqual(report.excluded_but_realised([excluded], units), [("DL_DL_two", "D D beside")])

    def run_with(self, answer):
        class Fake:
            def ask(self, path, seconds, generate_only=False):
                return answer

        unit = ("D", "L", "D", "L", "two")
        with tempfile.TemporaryDirectory() as out:
            os.makedirs(os.path.join(out, "units"))
            run.run_unit(unit, Fake(), out)
            first = report.load(out)["DL_DL_two"]
            os.remove(os.path.join(out, "units", "DL_DL_two.json"))
            run.run_unit(unit, None, out, replay=True)
            self.assertEqual(report.load(out)["DL_DL_two"], first, "a replay needs no engine and counts the same")
        return first

    def test_a_dead_worker_is_a_crash_and_not_a_run_grammar(self):
        u = self.run_with({"gen": [], "parse": {}, "errors": ["worker died"]})
        self.assertEqual((u["done"], u["crashed"]), (0, u["configs"]))

    def test_a_word_missed_by_both_passes_is_one_failure(self):
        reading = {"surface": "b", "sig": "r.ab", "steps": [step("P1", "ab", ["~a", "b"])]}
        u = self.run_with({"gen": [reading], "parse": {"0": {"b": []}, "1": {"b": []}, "4": {"b": []}}, "errors": []})
        self.assertEqual(sum(u["failed"].values()), u["configs"])

    def test_an_engine_error_is_recorded(self):
        u = self.run_with({"gen": [], "parse": {}, "errors": ["parse b at 1: Exception"]})
        self.assertEqual(u["error_configs"], u["configs"])


if __name__ == "__main__":
    unittest.main()
