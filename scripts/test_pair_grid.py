"""The counting of tools/pair-grid: which meetings are credited, which exclusions hold, and when a cell may pass."""
import gzip
import itertools
import json
import os
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "pair-grid"))

import formulas  # noqa: E402
import meet  # noqa: E402
import raw  # noqa: E402
import report  # noqa: E402
import run  # noqa: E402
import stem  # noqa: E402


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


def searched_positions(rule, tin, tout):
    """meet.inserted_positions as it was: every set of positions tried in turn. The oracle, too slow for long words."""
    extra = len(tout) - len(tin)
    if rule["kind"] == "metathesis" or rule["lhs"] or extra <= 0:
        return None
    sounds = {x for rhs, _, _ in rule["subs"] for x in rhs}
    best, score = None, -1
    for added in itertools.combinations([j for j, t in enumerate(tout) if t in sounds], extra):
        if [t for j, t in enumerate(tout) if j not in added] != tin:
            continue
        here = sum(meet.insert_subrule(rule, tin, tout, j, j - sum(1 for k in added if k < j))[1] for j in added)
        if here > score:
            best, score = set(added), here
    return best


class Insertions(unittest.TestCase):
    def test_the_same_positions_as_trying_every_set(self):
        pick = random.Random(295).choice
        found = 0
        for _ in range(4000):
            tin = [pick(["a", "a", "b", "c", "+", "~a"]) for _ in range(pick(range(7)))]
            tout = list(tin)
            for _ in range(pick(range(1, 6))):
                tout.insert(pick(range(len(tout) + 1)), pick(["a", "a", "b"]))
            if pick(range(5)) == 0:  # not tin plus the rule's sounds
                tout[pick(range(len(tout)))] = "c"
            subs = [(["a"] * pick([1, 2]), pick([None, "a", "b", "#"]), pick([None, "a", "b", "#"]))]
            if pick([True, False]):
                subs.append((["b"], pick([None, "a", "#"]), pick([None, "a", "#"])))
            rule = dict(kind="rewrite", name="P1", dir="M", lhs=[], subs=subs)
            want = searched_positions(rule, tin, tout)
            self.assertEqual(meet.inserted_positions(rule, tin, tout), want, (tin, tout, subs))
            found += want is not None
        self.assertGreater(found, 1000)

    def test_a_long_word_ends_at_once(self):
        rule = dict(kind="rewrite", name="P1", dir="M", lhs=[], subs=[(["a"], None, None)])
        # C(26, 13) sets for the search
        self.assertEqual(meet.inserted_positions(rule, ["a"] * 13, ["a"] * 26), set(range(13)))


def formula_named(name):
    return next(f for f in formulas.formulas() if f["id"] == name)


class Verdicts(unittest.TestCase):
    def test_a_formula_no_word_can_show_says_why(self):
        for name, status in [("DL CL @inside", "hidden by machine#691"), ("SL SR @beside", "impossible"),
                             ("IL CL @inside", "impossible"), ("CL CL @overlap [one rule]", "impossible")]:
            cell = report.cell(formula_named(name), {}, {})
            self.assertEqual(cell["status"], status, name)
            self.assertTrue(cell["group"], name)

    def test_formulas_that_words_can_show_keep_no_verdict(self):
        for name in ("CM CM @overlap [one rule]", "DM CM @overlap [one rule]", "CL A- @same", "A- CL @beside",
                     "IL IL @beside [one rule]", "DL CL @overlap", "DL R- @beside", "SL A- @same"):
            self.assertIsNone(formula_named(name)["verdict"], name)

    def test_a_word_that_realises_an_impossible_formula_is_an_error(self):
        f = formula_named("SL SR @beside")
        units = {run.unit_name(f["unit"]): dict(realised={"S S beside": 1}, failed={})}
        self.assertEqual(report.excluded_but_realised([f], units), [("SL_SR_two", "S S beside")])


def wide(lhs, rhs):
    return dict(phon=[rewrite("P1", lhs, rhs)])


class GrammarKinds(unittest.TestCase):
    formula = dict(id="x", first="C", second="C", place="beside", unit=("C", "L", "C", "L", "two"),
                   not_writable=None, verdict=None, group="two")

    def test_a_grammar_is_counted_by_its_widest_rule(self):
        for cfg, expected in [(wide("a", "d"), "one"), (wide("aa", ""), "one"), (wide("aa", "dd"), "c2"),
                              (wide("aa", "ddd"), "c2"), (wide("", "aa"), "j")]:
            self.assertEqual(formulas.grammar_kind(cfg), expected, cfg)

    def unit(self, **buckets):
        empty = dict(configs=0, done=0, timeouts=0, crashed=0, never_run=0, error_configs=0, errors=[], realised={},
                     failed={}, hard={}, extras={}, examples={})
        u = dict(unit=list(self.formula["unit"]), seconds=1.0)
        for name in formulas.KINDS:
            u[name] = dict(empty, **buckets.get(name, {}))
        return u

    def cell(self, u, kinds):
        name = "CL_CL_two"
        return report.cell(self.formula, {name: report.merge(u, kinds)}, {}, {name: report.merge(u, formulas.KINDS)})["status"]

    def test_a_meeting_only_a_width_two_change_makes_is_not_a_one_sound_result(self):
        u = self.unit(one=dict(configs=2, done=2), c2=dict(configs=1, done=1, realised={"C C beside": 4}))
        self.assertEqual(self.cell(u, ("one", "c2")), "passed")
        self.assertEqual(self.cell(u, ("one",)), "only with a two-sound change")

    def test_a_step_only_two_sound_insertion_has_is_wont_fix(self):
        u = self.unit(j=dict(configs=3, done=3, realised={"C C beside": 4}))
        self.assertEqual(self.cell(u, ("one", "c2")), "won't fix")


class InsertionEnvironment(unittest.TestCase):
    def test_the_environment_is_read_beside_the_gap(self):
        rule = dict(kind="rewrite", name="P1", dir="L", lhs=[], subs=[(["a", "a"], "b", None)])
        self.assertEqual(meet.inserted_positions(rule, list("ba"), list("baaa")), {1, 2})


class SubrulesOfOneRule(unittest.TestCase):
    def overlaps(self, before, after, direction):
        rule = dict(kind="rewrite", name="P1", dir=direction, lhs=["a", "a"],
                    subs=[(["d", "d"], "b", None), (["b", "b"], "a", None)])
        config = dict(phon=[rule], morph=[], steps=["P1", "P1"])
        found = meet.meetings({"steps": [step("P1", before, after)]}, config, ("C", direction, "C", direction, "one"))[0]
        return ("C", "C", "overlap") in found

    def test_two_simultaneous_subrules_that_take_one_sound_overlap(self):
        self.assertTrue(self.overlaps("baaa", "bdbb", "M"))

    def test_two_simultaneous_subrules_on_separate_sounds_do_not(self):
        self.assertFalse(self.overlaps("baacaa", "bddcbb", "M"))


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
            dll = __file__  # stands for the engine binary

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
        reading = {"surface": "b", "sig": "r.ab", "steps": [step("P1", "ab", ["~a", "b"])]}
        u = self.run_with({"gen": [reading], "parse": {"1": {}}, "errors": ["parse b at 1: Exception"]})
        self.assertEqual(u["error_configs"], u["configs"])
        formula = dict(self.formula, first="D", second="D", place="never met")
        u = dict(u, realised={"D D never met": 1})
        self.assertEqual(report.cell(formula, {"DL_DL_two": u}, {})["status"], "crashed or not run")


class StemCells(unittest.TestCase):
    rule_unit = ("N", "-", "D", "L", "stem")
    unruled = {"surface": "a", "sig": "r.a", "steps": []}
    ruled = {"surface": "b", "sig": "r.ab", "steps": [{"rule": "P1", "in": ["a", "b"], "out": ["~a", "b"], "sub": 0}]}

    def run_stem(self, readings, machine, pangloss, errors=()):
        """The stem unit on engines that give these answers for every grammar."""
        class Fake:
            dll = __file__  # stands for the engine binary

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    return {"gen": readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, stem.pangloss_parse = stem.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                stem.run_unit(self.rule_unit, Fake(), out, __file__)
                return report.load(out)["N-_DL_stem"]
        finally:
            stem.pangloss_parse = real

    def cell(self, unit):
        formula = next(f for f in formulas.formulas() if f["id"] == "N- DL @on")
        return report.cell(formula, {"N-_DL_stem": unit}, {})

    def test_a_word_pangloss_does_not_finish_keeps_the_cell_from_passing(self):
        answered = self.run_stem([self.ruled], {"b": ["r.ab"]}, {"b": {"r.ab"}})
        self.assertEqual(self.cell(answered)["status"], "passed")
        for pangloss in ({"b": None}, {}):
            unit = self.run_stem([self.ruled], {"b": ["r.ab"]}, pangloss)
            self.assertEqual(self.cell(unit)["status"], "crashed or not run", pangloss)

    def test_a_rule_step_is_credited_only_to_words_the_rule_applied_to(self):
        unit = self.run_stem([self.unruled, self.ruled], {"a": ["r.a"], "b": ["r.ab"]}, {"a": {"r.a"}, "b": {"r.ab"}})
        self.assertEqual(unit["realised"], {"N D on": unit["configs"]})
        never = self.run_stem([self.unruled], {"a": ["r.a"]}, {"a": {"r.a"}})
        self.assertEqual(self.cell(never)["status"], "not exercised")

    def test_a_word_whose_parse_throws_is_an_error_and_not_a_miss(self):
        unit = self.run_stem([self.ruled], {}, {"b": {"r.ab"}}, ["parse b at 1: Exception"])
        self.assertEqual(unit["failed"], {})
        self.assertEqual(self.cell(unit)["status"], "crashed or not run")

    def test_the_head_is_credited_only_beside_a_plain_nonhead(self):
        unit = ("N", "-", "K", "-", "stem")
        for shape, head_first in (("cmp:head", True), ("cmp:nonhead", False)):
            cfg = dict(morph=[("M1", shape)])
            sig = lambda head, nonhead: "+".join(["r." + head, "r." + nonhead][:: 1 if head_first else -1])
            self.assertEqual(stem.places(sig("a", "b"), cfg, unit, False), ["head"], shape)
            self.assertEqual(stem.places(sig("b", "a"), cfg, unit, False), ["nonhead"], shape)
            self.assertEqual(stem.places(sig("a", "a"), cfg, unit, False), ["nonhead"], shape)


class Shapes(unittest.TestCase):
    def test_a_later_stratum_compound_is_filed_by_shape(self):
        formula = dict(id="x", first="K", second="K", place="same", unit=("K", "-", "K", "-", "two"), not_writable=None)
        unit = dict(realised={"K K same": 2}, failed={"K K same": 1}, hard={"K K same": 1})
        cell = report.cell(formula, {"K-_K-_two": unit}, {"x": "STRATUM"})
        self.assertEqual(cell["status"], "failed like a known issue (by shape)")


class Records(unittest.TestCase):
    def test_an_answer_is_reused_only_from_the_same_engine_binaries(self):
        with tempfile.TemporaryDirectory() as out:
            binary = os.path.join(out, "pangloss")
            Path(binary).write_text("build 1")
            first = raw.engine_id(binary)
            self.assertEqual(raw.Raw(out, "u", first).ask("<x/>", lambda: 1)["value"], 1)
            self.assertEqual(raw.Raw(out, "u", first).ask("<x/>", lambda: 2)["value"], 1)
            Path(binary).write_text("build 2")
            with self.assertRaisesRegex(SystemExit, "other engine binaries"):
                raw.Raw(out, "u", raw.engine_id(binary))
            self.assertEqual(raw.Raw(out, "u", None, replay=True).ask("<x/>", None)["value"], 1)

    def test_a_record_that_names_no_binaries_is_refused(self):
        with tempfile.TemporaryDirectory() as out:
            with gzip.open(os.path.join(out, "u.jsonl.gz"), "wt") as f:
                f.write(json.dumps(dict(key="k", s=0, value=1)) + "\n")
            for engine, replay in (("abc", False), (None, True)):
                with self.assertRaisesRegex(SystemExit, "does not say which engine binaries"):
                    raw.Raw(out, "u", engine, replay)

    def test_every_dll_beside_the_worker_is_part_of_its_identity(self):
        with tempfile.TemporaryDirectory() as out:
            for name in ("PairGrid.dll", "SIL.Machine.dll"):
                Path(out, name).write_text("1")
            first = raw.engine_id(os.path.join(out, "PairGrid.dll"))
            Path(out, "SIL.Machine.dll").write_text("2")
            self.assertNotEqual(raw.engine_id(os.path.join(out, "PairGrid.dll")), first)


if __name__ == "__main__":
    unittest.main()
