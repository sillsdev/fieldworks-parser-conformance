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
import groups  # noqa: E402
import meet  # noqa: E402
import raw  # noqa: E402
import report  # noqa: E402
import run  # noqa: E402
import cooccur  # noqa: E402
import crosscheck  # noqa: E402
import feature  # noqa: E402
import spelling  # noqa: E402
import stem  # noqa: E402
import steps  # noqa: E402
import stratum  # noqa: E402
import template  # noqa: E402
import triples  # noqa: E402
import truncate  # noqa: E402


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
        for cfg, expected in [(wide("a", "d"), "one"), (wide("aa", ""), "one"),
                              (wide("a", "dd"), "one"), (wide("aa", "d"), "one"),
                              (wide("aa", "dd"), "c2"), (wide("aa", "ddd"), "c2"), (wide("", "aa"), "j")]:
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


class CooccurCells(unittest.TestCase):
    rule_unit = ("O", "-", "D", "L", "cooccur")
    unruled = {"surface": "b", "sig": "r.b", "steps": []}
    ruled = {"surface": "b", "sig": "r.b+M0", "steps": [{"rule": "P1", "in": ["b", "+", "a"], "out": ["b", "+", "~a"], "sub": 0}]}

    def run_cooccur(self, readings, machine, pangloss, errors=(), bare_readings=None):
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    is_bare = os.path.basename(path) == "bare.xml"
                    return {"gen": bare_readings if (is_bare and bare_readings is not None) else readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, cooccur.pangloss_parse = cooccur.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                cooccur.run_unit(self.rule_unit, Fake(), out, __file__)
                m_unit = report.load(out)["O-_DL_cooccur"]
                pg_unit = report.load(out, "pg")["O-_DL_cooccur"]
                # Verify replay produces identical counts without calling any engine
                os.remove(os.path.join(out, "units", "O-_DL_cooccur.json"))
                os.remove(os.path.join(out, "pg", "O-_DL_cooccur.json"))
                cooccur.run_unit(self.rule_unit, None, out, None, replay=True)
                self.assertEqual(report.load(out)["O-_DL_cooccur"], m_unit)
                self.assertEqual(report.load(out, "pg")["O-_DL_cooccur"], pg_unit)
                return m_unit, pg_unit
        finally:
            cooccur.pangloss_parse = real

    def test_formulas_and_states_keep_stage1_and_stem_intact(self):
        self.assertNotIn("O", [l for l, _ in formulas.states()])
        o_units = [u for u in formulas.units() if u[4] == "cooccur"]
        self.assertEqual(len(o_units), 21)
        self.assertNotIn("J", {u[2] for u in o_units})
        o_formulas = [f for f in formulas.formulas() if f["group"] == "cooccur"]
        self.assertEqual(len(o_formulas), 21 * 2 * 5)
        n_formulas = [f for f in formulas.formulas() if f["group"] == "stem"]
        self.assertEqual(len(n_formulas), 25)  # unchanged from Stage 1 + N

    def test_all_cooccur_xml_validates_dtd_order_and_idrefs(self):
        import xml.etree.ElementTree as ET

        o_units = [u for u in formulas.units() if u[4] == "cooccur"]
        for u in o_units:
            cfgs = formulas.configs(u)
            self.assertTrue(cfgs, u)
            for cfg in cfgs:
                self.assertEqual(formulas.grammar_kind(cfg), "one", (u, cfg))
                xml = steps.grammar_xml(cfg)
                root = ET.fromstring(xml)
                lang = root.find("Language")
                tags = [el.tag for el in lang]
                strata_idx = tags.index("Strata")
                self.assertIn(tags[strata_idx + 1], ("MorphemeCoOccurrenceRules", "AllomorphCoOccurrenceRules"))
                if "MorphemeCoOccurrenceRules" in tags and "AllomorphCoOccurrenceRules" in tags:
                    self.assertLess(tags.index("MorphemeCoOccurrenceRules"), tags.index("AllomorphCoOccurrenceRules"))

                morph_ids = {el.attrib["id"] for el in lang.iter() if el.tag in ("LexicalEntry", "MorphologicalRule")}
                allo_ids = {el.attrib["id"] for el in lang.iter() if el.tag in ("Allomorph", "MorphologicalSubrule")}
                for mc in lang.findall("MorphemeCoOccurrenceRules/MorphemeCoOccurrenceRule"):
                    self.assertEqual(mc.attrib["isActive"], "yes")
                    self.assertEqual(mc.attrib["type"], "exclude")
                    self.assertIn(mc.attrib["adjacency"], steps.COOCCUR_ADJS)
                    self.assertIn(mc.attrib["primaryMorpheme"], morph_ids)
                    for other in mc.attrib["otherMorphemes"].split():
                        self.assertIn(other, morph_ids)
                for ac in lang.findall("AllomorphCoOccurrenceRules/AllomorphCoOccurrenceRule"):
                    self.assertEqual(ac.attrib["isActive"], "yes")
                    self.assertEqual(ac.attrib["type"], "exclude")
                    self.assertIn(ac.attrib["adjacency"], steps.COOCCUR_ADJS)
                    self.assertIn(ac.attrib["primaryAllomorph"], allo_ids)
                    for other in ac.attrib["otherAllomorphs"].split():
                        self.assertIn(other, allo_ids)

                bare_xml = steps.grammar_xml(dict(cfg, bare=True))
                bare_lang = ET.fromstring(bare_xml).find("Language")
                self.assertIsNone(bare_lang.find("MorphemeCoOccurrenceRules"))
                self.assertIsNone(bare_lang.find("AllomorphCoOccurrenceRules"))

    def test_cooccur_key_edge_cases_present(self):
        d_cfgs = formulas.configs(("O", "-", "D", "L", "cooccur"))
        self.assertTrue(any(("M0", "suf:a") in c["morph"] and c["phon"][0]["lhs"] == ["a"] and c["phon"][0]["subs"][0][0] == [] for c in d_cfgs))
        self.assertTrue(any(("M1", "suf:a") in c["morph"] and ("M0", "suf:b") in c["morph"] for c in d_cfgs))
        x_cfgs = formulas.configs(("O", "-", "X", "-", "cooccur"))
        self.assertTrue(any(c["cooccur"][0]["primary"] == "M1" and c["cooccur"][0]["others"] == ["e_ab"] for c in x_cfgs))
        self.assertTrue(any(c["cooccur"][0]["primary"] == "e_ab" and c["cooccur"][0]["others"] == ["M1"] for c in x_cfgs))
        k_cfgs = formulas.configs(("O", "-", "K", "-", "cooccur"))
        self.assertTrue(any(c["cooccur"][0]["primary"] == "e_a" and c["cooccur"][0]["others"] == ["e_b"] for c in k_cfgs))
        self.assertTrue(any(c["cooccur"][0]["primary"] == "e_a" and c["cooccur"][0]["others"] == ["M0"] for c in k_cfgs))
        self.assertFalse(any("M1" in (c["cooccur"][0]["primary"], *c["cooccur"][0]["others"]) for c in k_cfgs))

    def test_places_requires_both_morphemes_and_second_step(self):
        cfg_d = dict(roots=["a", "b"], morph=[("M0", "suf:a")],
                     cooccur=[dict(level="morpheme", primary="e_b", others=["M0"], adj="adjacentToRight")])
        self.assertEqual(cooccur.places("r.b+M0", cfg_d, ("O", "-", "D", "L", "cooccur"), True), ["morpheme:adjacentToRight"])
        self.assertEqual(cooccur.places("r.b+M0", cfg_d, ("O", "-", "D", "L", "cooccur"), False), [])
        self.assertEqual(cooccur.places("r.b", cfg_d, ("O", "-", "D", "L", "cooccur"), True), [])

        cfg_k = dict(roots=["a", "b"], morph=[("M1", "cmp:head")],
                     cooccur=[dict(level="allomorph", primary="a_a", others=["a_b"], adj="anywhere")])
        self.assertEqual(cooccur.places("r.a+r.b", cfg_k, ("O", "-", "K", "-", "cooccur"), False), ["allomorph:anywhere"])
        self.assertEqual(cooccur.places("r.a", cfg_k, ("O", "-", "K", "-", "cooccur"), False), [])

        cfg_x = dict(roots=["ab"], morph=[("M0", "suf:b"), ("M1", "inf:c")],
                     cooccur=[dict(level="morpheme", primary="M1", others=["e_ab"], adj="adjacentToRight")])
        self.assertEqual(cooccur.places("r.ab+M1", cfg_x, ("O", "-", "X", "-", "cooccur"), False), ["morpheme:adjacentToRight"])
        self.assertEqual(cooccur.places("r.ab+M0", cfg_x, ("O", "-", "X", "-", "cooccur"), False), [])

    def test_run_unit_detects_both_divergence_directions_and_unfinished(self):
        # Machine misses a reading PanGloss accepts -> Machine failed
        m, pg = self.run_cooccur([], {"b": []}, {"b": {"r.b+M0"}}, bare_readings=[self.ruled])
        self.assertGreater(sum(m["failed"].values()), 0)
        self.assertEqual(pg["failed"], {})
        # PanGloss misses a reading Machine accepts -> PanGloss failed
        m, pg = self.run_cooccur([], {"b": ["r.b+M0"]}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertGreater(sum(pg["failed"].values()), 0)
        # Unfinished PanGloss word keeps cell from passing
        m, _ = self.run_cooccur([self.ruled], {"b": ["r.b+M0"]}, {"b": None})
        formula = next(f for f in formulas.formulas() if f["id"] == "O- DL @morpheme:adjacentToRight")
        self.assertEqual(report.cell(formula, {"O-_DL_cooccur": m}, {})["status"], "crashed or not run")
        # Parse error is an error, not a miss
        m, _ = self.run_cooccur([self.ruled], {}, {"b": {"r.b+M0"}}, ["parse b at 1: Exception"])
        self.assertEqual(m["failed"], {})
        self.assertEqual(report.cell(formula, {"O-_DL_cooccur": m}, {})["status"], "crashed or not run")
        # Both engines blocking a bare-only prohibited reading counts as exercised and passed
        m, pg = self.run_cooccur([], {"b": []}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertEqual(pg["failed"], {})
        self.assertGreater(m["realised"].get("O D morpheme:adjacentToRight", 0), 0)
        self.assertEqual(report.cell(formula, {"O-_DL_cooccur": m}, {})["status"], "passed")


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


class ExpandAndMerge(unittest.TestCase):
    def test_expand_then_insert_is_inside_and_beside(self):
        rules = [rewrite("P1", "a", "dd", "L"), rewrite("P2", "", "c", "L", left="d")]
        steps = [step("P1", "a", ["~a", "d", "d"]), step("P2", ["~a", "d", "d"], ["~a", "d", "c", "d", "c"])]
        got = realised(rules, steps, ("E", "L", "I", "L", "two"))
        self.assertIn(("E", "I", "inside"), got)
        self.assertIn(("E", "I", "beside"), got)

    def test_change_then_expand_is_inside_and_overlap(self):
        rules = [rewrite("P1", "aa", "bb", "L"), rewrite("P2", "b", "dd", "L")]
        steps = [step("P1", "aa", "bb"), step("P2", "bb", ["~b", "d", "d", "~b", "d", "d"])]
        got = realised(rules, steps, ("C", "L", "E", "L", "two"))
        self.assertIn(("C", "E", "inside"), got)
        self.assertIn(("C", "E", "overlap"), got)

    def test_swap_then_expand_is_inside_and_overlap(self):
        rules = [dict(kind="metathesis", name="P1", dir="L", pair=("a", "b")), rewrite("P2", "b", "dd", "L")]
        steps = [step("P1", "ab", "ba"), step("P2", "ba", ["~b", "d", "d", "a"])]
        got = realised(rules, steps, ("S", "L", "E", "L", "two"))
        self.assertIn(("S", "E", "inside"), got)
        self.assertIn(("S", "E", "overlap"), got)

    def test_delete_then_merge_is_inside(self):
        rules = [rewrite("P1", "c", "", "L"), rewrite("P2", "ab", "d", "L")]
        steps = [step("P1", "acb", ["a", "~c", "b"]), step("P2", ["a", "~c", "b"], ["~a", "~c", "~b", "d"])]
        got = realised(rules, steps, ("D", "L", "M", "L", "two"))
        self.assertEqual(got, {("D", "M", "inside")})

    def test_narrow_alignment_handles_breaking_and_overlapping_simultaneous_merge(self):
        e_rule = rewrite("P1", "a", "bb", "L")
        self.assertEqual(meet.align_narrow(e_rule, ["a", "b"], ["~a", "b", "b", "b"]),
                         ([0, 3], [1, 2], [0], []))
        m_rule = rewrite("P1", "aa", "d", "M")
        self.assertIn(("M", "M", "overlap"),
                      realised([m_rule], [step("P1", "aaa", ["~a", "~a", "~d", "~a", "d"])], ("M", "M", "M", "M", "self")))
        self.assertIn(("M", "M", "overlap"),
                      realised([m_rule], [step("P1", "aaaa", ["~a", "~a", "~d", "~a", "~d", "~a", "d"])], ("M", "M", "M", "M", "self")))

    def test_em_verdicts_and_clarified_reason_texts(self):
        self.assertEqual(formula_named("EL A- @beside")["verdict"][0], "impossible")
        self.assertIn("RTL", formula_named("A- SR @inside")["verdict"][1])
        self.assertIn("equal-length", formula_named("CL CL @inside")["verdict"][1])
        self.assertIsNone(formula_named("DM MM @inside")["verdict"])
        self.assertIsNone(formula_named("SL EL @inside")["verdict"])
        self.assertIsNone(formula_named("CL EL @inside")["verdict"])

    def test_groups_splits_740_from_649(self):
        swap_rule = dict(kind="metathesis", name="P1", dir="L", pair=("a", "b"))
        chg_cfg = dict(phon=[swap_rule, rewrite("P2", "a", "d", "L")], morph=[], rule_first=False)
        del_cfg = dict(phon=[swap_rule, rewrite("P2", "a", "", "L")], morph=[], rule_first=False)
        ins_cfg = dict(phon=[swap_rule, rewrite("P2", "", "d", "L")], morph=[], rule_first=False)
        self.assertEqual(groups.classify({"config": chg_cfg}), "META-CHG")
        self.assertEqual(groups.classify({"config": del_cfg}), "META-DEL")
        self.assertEqual(groups.classify({"config": ins_cfg}), "META")
        self.assertIn("META-CHG", report.SHAPE_ONLY)

    def test_writes_deleted_ignores_morphological_steps(self):
        self.assertFalse(run.writes_deleted([
            {"rule": "P1", "in": ["a", "a"], "out": ["~a", "~a", "d"]},
            {"rule": "M1", "in": ["~a", "~a", "d"], "out": ["d", "+", "a"]},
        ]))
        self.assertTrue(run.writes_deleted([
            {"rule": "P2", "in": ["b", "~a", "b"], "out": ["d", "~d", "b"]},
        ]))

    def test_narrow_blocks_do_not_span_live_segments(self):
        rules = [rewrite("P1", "", "a", "M"), rewrite("P2", "aa", "d", "M")]
        steps = [
            step("P1", "abba", "aaababaaa"),
            step("P2", "aaababaaa", ["~a", "~a", "~d", "~a", "d", "b", "a", "b", "~a", "~a", "~d", "~a", "d"]),
        ]
        got = realised(rules, steps, ("I", "M", "M", "M", "two"))
        self.assertNotIn(("I", "M", "inside"), got)
        self.assertIn(("I", "M", "overlap"), got)

    def test_zero_config_non_j_unit_reports_only_with_two_sound_change(self):
        f = formula_named("CL ML @beside [one rule]")
        u = dict(configs=0, has_c2=True, done=0, timeouts=0, crashed=0, never_run=0, error_configs=0, realised={}, failed={}, hard={})
        self.assertEqual(report.cell(f, {"CL_ML_one": u}, {})["status"], "only with a two-sound change")

    def test_groups_separates_iterative_merge_subrules_from_simultaneous_overlap(self):
        it_cfg = dict(phon=[dict(kind="rewrite", name="P1", dir="L", lhs=["a", "a"],
                                 subs=[(["d"], None, "a"), (["c"], None, "#")])], morph=[], rule_first=False)
        sim_cfg = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                  subs=[(["d"], "a", None), (["c"], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify({"config": it_cfg}), "SUBRULES")
        self.assertEqual(groups.classify({"config": sim_cfg}), "UNEXPLAINED")

    def test_p2_1_align_narrow_simultaneous_mc_and_cm_overlap(self):
        mm_cm = dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                     subs=[(["d"], "a", None), (["b", "b"], None, "a")])
        self.assertEqual(meet.align_narrow(mm_cm, list("aaa"), ["b", "~b", "~a", "d"]),
                         ([0, 1, 2], [3], [1, 2], [0]))
        got_mc = realised([mm_cm], [step("P1", list("aaa"), ["b", "~b", "~a", "d"])], ("M", "M", "C", "M", "one"))
        self.assertIn(("M", "C", "overlap"), got_mc)
        self.assertIn(("M", "C", "beside"), got_mc)

        cm_mm = dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                     subs=[(["b", "b"], "a", None), (["c"], None, "a")])
        self.assertEqual(meet.align_narrow(cm_mm, list("aaa"), ["~a", "~b", "b", "a"]),
                         ([0, 1, 3], [2], [0, 1], []))
        got_cm = realised([cm_mm], [step("P1", list("aaa"), ["~a", "~b", "b", "a"])], ("C", "M", "M", "M", "one"))
        self.assertIn(("C", "M", "overlap"), got_cm)
        self.assertIn(("C", "M", "beside"), got_cm)

    def test_p2_2_narrow_blocks_never_bridges_morpheme_boundary(self):
        m_rule = rewrite("P1", "aa", "d", "M")
        tin = ["a", "a", "a", "+", "a", "a", "a"]
        tout = ["~a", "~a", "~d", "~a", "d", "+", "~a", "~a", "~d", "~a", "d"]
        tr = meet.Trace({"steps": [step("P1", tin, tout)]}, dict(phon=[m_rule], morph=[], steps=["P1"]))
        blocks = tr.apps[0]["in_blocks"]
        self.assertEqual(blocks, [[0, 1], [1, 2], [4, 5], [5, 6]])
        for blk in blocks:
            self.assertNotIn("+", tin[min(blk):max(blk) + 1])
            self.assertIsNotNone(meet.subrule_of(m_rule, tr.apps[0], blk))

    def test_p2_2_even_length_overlapping_simultaneous_merge(self):
        m_rule = rewrite("P1", "aa", "d", "M")
        tin = list("aaaa")
        tout = ["~a", "~a", "~d", "~a", "~d", "~a", "d"]
        tr = meet.Trace({"steps": [step("P1", tin, tout)]}, dict(phon=[m_rule], morph=[], steps=["P1"]))
        self.assertEqual(tr.apps[0]["in_blocks"], [[0, 1], [1, 2], [2, 3]])
        rules = [rewrite("P1", "c", "", "L"), rewrite("P2", "aa", "d", "M")]
        steps = [
            step("P1", list("aacaa"), ["a", "a", "~c", "a", "a"]),
            step("P2", ["a", "a", "~c", "a", "a"], ["~a", "~a", "~d", "~c", "~a", "~d", "~a", "d"]),
        ]
        self.assertEqual(realised(rules, steps, ("D", "L", "M", "M", "two")), {("D", "M", "inside")})

    def test_p2_2_overlapping_change_run_in_mixed_mc_rule(self):
        mm_cm = dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                     subs=[(["d"], "b", None), (["b", "b"], "a", None)])
        tr = meet.Trace({"steps": [step("P1", list("aaaa"), list("abbb"))]},
                        dict(phon=[mm_cm], morph=[], steps=["P1"]))
        self.assertEqual(tr.apps[0]["in_blocks"], [[1, 2], [2, 3]])
        for blk in tr.apps[0]["in_blocks"]:
            self.assertEqual(meet.subrule_of(mm_cm, tr.apps[0], blk), 1)

    def test_p2_3_align_narrow_tie_break_prefers_expand_rhs(self):
        rule = dict(kind="rewrite", name="P1", dir="L", lhs=["a"],
                    subs=[(["d"], None, "#"), (["d", "b"], None, None)])
        tin = list("aaba")
        tout = ["~a", "d", "b", "~a", "d", "b", "b", "d"]
        self.assertEqual(meet.align_narrow(rule, tin, tout), ([0, 3, 6, 7], [1, 2, 4, 5], [0, 1], [3]))
        tr = meet.Trace({"steps": [step("P1", tin, tout)]}, dict(phon=[rule], morph=[], steps=["P1"]))
        app = tr.apps[0]
        self.assertEqual(app["in_blocks"], [[0], [1], [3]])
        self.assertEqual(app["narrow_rhs"], {0: ["d", "b"], 1: ["d", "b"]})
        self.assertEqual([meet.subrule_of(rule, app, b) for b in app["in_blocks"]], [1, 1, 0])
        self.assertTrue(all(len(m) == 2 for m in app["matches"]))

    def test_p3_group_and_verdict_texts_updated(self):
        meta = next(g for g in groups.GROUPS if g[0] == "META")
        self.assertIn("expansion", meta[1])
        self.assertIn("merge", meta[1])
        self.assertIn("E 1->2", formula_named("EL DL @inside [one rule]")["verdict"][1])
        self.assertIn("E", formula_named("CL CL @overlap [one rule]")["verdict"][1])


class Stage5(unittest.TestCase):
    def test_em_impossible_verdicts_and_c2_exclusions(self):
        impossible = [
            "DL EL @overlap [one rule]", "ER DR @overlap [one rule]", "EM EM @overlap [one rule]",
            "CM EM @overlap [one rule]", "EM CM @overlap [one rule]",
            "ML ML @overlap [one rule]", "MR MR @overlap [one rule]",
            "ML ML @overlap [self rule]", "MR MR @overlap [self rule]",
            "EL EL @overlap [self rule]", "ER ER @overlap [self rule]", "EM EM @overlap [self rule]",
            "DL EL @inside", "DL EL @overlap", "DL ML @overlap", "EL DL @inside",
            "ML DL @inside", "ML EL @inside", "IL EL @inside", "IL ML @inside", "ML IL @inside",
            "A- EL @inside", "EL A- @inside", "A- ML @inside", "ML A- @inside",
        ]
        for name in impossible:
            f = formula_named(name)
            self.assertIsNotNone(f["verdict"], name)
            self.assertEqual(f["verdict"][0], "impossible", name)
        # Simultaneous M overlap must stay live
        for name in ("MM MM @overlap [one rule]", "MM MM @overlap [self rule]"):
            self.assertIsNone(formula_named(name)["verdict"], name)
        # E/M + C @inside are hidden by machine#691 (like D + C @inside): c~add -> b~bdd, c~a~ad -> b~b~ad
        for name in ("EL CL @inside", "ML CL @inside", "EM CM @inside", "MM CM @inside"):
            self.assertEqual(formula_named(name)["verdict"][0], "hidden by machine#691", name)

    def test_stage5_group_classifications(self):
        mm_mm = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                subs=[(["d"], "a", None), (["c"], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=mm_mm, steps=[["P1", "aaa", "~a~a~c~ad"]])), "B742")

        cm_mm = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                subs=[(["b", "b"], "a", None), (["c"], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=cm_mm, steps=[["P1", "aaa", "~a~bba"]])), "B691")

        cm_dm = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                subs=[(["d", "d"], "a", None), ([], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=cm_dm, steps=[["P1", "aaa", "~a~dd"]])), "B691")

        mm_cm = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                subs=[(["d"], "a", None), (["b", "b"], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=mm_cm, steps=[["P1", "aaa", "b~b~ad"]])), "SUBRULES")
        self.assertEqual(groups.classify(dict(config=mm_cm, steps=[["P1", "aaaa", "b~b~a~d~ad"]])), "B742")

        dm_cm = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                subs=[([], "a", None), (["b", "b"], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=dm_cm, steps=[["P1", "aaa", "b~b~a"]])), "SUBRULES")

        cm_cm = dict(phon=[dict(kind="rewrite", name="P1", dir="M", lhs=["a", "a"],
                                subs=[(["d", "d"], "a", None), (["b", "b"], None, "a")])], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=cm_cm, steps=[["P1", "aaa", "bdd"]])), "WINDOW-SIM")

        im_el = dict(phon=[rewrite("P1", "", "a", "M"), rewrite("P2", "a", "dd", "L")], morph=[], rule_first=False)
        self.assertEqual(groups.classify(dict(config=im_el, steps=[["P1", "aaa", "aaaaaaa"], ["P2", "aaaaaaa", "~add~add~add~add~add~adda"]])), "K679")
        r_el = dict(phon=[rewrite("P1", "a", "dd", "L")], morph=[("M1", "red:full")], rule_first=False)
        self.assertEqual(groups.classify(dict(config=r_el, steps=[["M1", "aaaa", "aaaa+aaaa"], ["P1", "aaaa+aaaa", "~add~add~add~add+~add~add~adda"]])), "K679")
        # 4 or fewer expansion apps are not flagged as DelReapps cap exhaustion
        self.assertEqual(groups.classify(dict(config=r_el, steps=[["P1", "aaaa", "~add~add~add~add"]])), "UNEXPLAINED")

    def test_inherited_deleted_tokens_do_not_trigger_b691_or_b742(self):
        # P1 already deleted b before P2 ran; ~b before b in P2's output is inherited, not B691
        cm_mm_inherited = dict(phon=[
            rewrite("P1", "b", "", "L"),
            dict(kind="rewrite", name="P2", dir="M", lhs=["a", "a"],
                 subs=[(["b", "b"], "a", None), (["c"], None, "a")]),
        ], morph=[], rule_first=False)
        self.assertNotEqual(
            groups.classify(dict(config=cm_mm_inherited, steps=[["P1", "baa", "~baa"], ["P2", "~baa", "~bbb"]])),
            "B691",
        )
        # P1 already deleted d before P2 ran; ~d in P2's output is inherited, not B742
        mm_inherited = dict(phon=[
            rewrite("P1", "d", "", "L"),
            rewrite("P2", "aa", "d", "M"),
        ], morph=[], rule_first=False)
        self.assertNotEqual(
            groups.classify(dict(config=mm_inherited, steps=[["P1", "daa", "~daa"], ["P2", "~daa", "~d~a~ad"]])),
            "B742",
        )

    def test_stage5_probe_configs_present(self):
        self.assertTrue(any(c["roots"] == ["aaaaa"] for c in formulas.configs(("M", "L", "M", "L", "self"))))
        self.assertTrue(any(c["roots"] == ["aaaaa"] for c in formulas.configs(("M", "R", "M", "R", "self"))))
        self.assertTrue(any(c["phon"][1]["kind"] == "metathesis" and c["phon"][1]["pair"] == ("d", "b")
                            for c in formulas.configs(("M", "L", "S", "L", "two"))))
        self.assertTrue(any(c["phon"][1]["kind"] == "metathesis" and c["phon"][1]["pair"] == ("c", "d")
                            for c in formulas.configs(("M", "L", "S", "L", "two"))))
        self.assertTrue(any(c["phon"][1]["lhs"] == ["c", "d"] and c["phon"][1]["subs"][0][0] == ["b", "b"]
                            for c in formulas.configs(("E", "L", "C", "L", "two"))))
        self.assertTrue(any(c["phon"][1]["lhs"] == ["c", "d"] and c["phon"][1]["subs"][0][0] == ["b", "b"]
                            for c in formulas.configs(("M", "L", "C", "L", "two"))))
        self.assertTrue(any(c["phon"][1]["lhs"] == ["c", "d"] and c["phon"][1]["subs"][0][0] == ["b"]
                            for c in formulas.configs(("E", "L", "M", "L", "two"))))
        self.assertTrue(any(c["phon"][1]["lhs"] == ["c", "d"] and c["phon"][1]["subs"][0][0] == ["b"]
                            for c in formulas.configs(("M", "L", "M", "L", "two"))))
        self.assertTrue(any(c["phon"][0]["lhs"] == ["a"] and c["phon"][0]["subs"][0] == ([], None, "b")
                            and c["phon"][1]["lhs"] == ["b"] and c["phon"][1]["subs"][0][0] == ["d", "d"]
                            for c in formulas.configs(("D", "L", "E", "L", "two"))))
        for first in ("C", "E", "M"):
            self.assertTrue(any(c["phon"][1]["lhs"] == ["b"] and c["phon"][1]["subs"][0] == (["c", "c"], "d", None)
                                for c in formulas.configs((first, "L", "E", "L", "two"))), first)

    def test_grid_tsv_headers_are_distinct(self):
        with tempfile.TemporaryDirectory() as out:
            os.makedirs(os.path.join(out, "units"))
            os.makedirs(os.path.join(out, "pg"))
            # Run report.main via argv patch
            import csv
            argv = sys.argv
            sys.argv = ["report.py", "--out", out]
            try:
                report.main()
            finally:
                sys.argv = argv
            with open(os.path.join(out, "grid.tsv")) as f:
                header = next(csv.reader(f, delimiter="\t"))
            self.assertEqual(len(header), len(set(header)), header)
            self.assertIn("words (without J)", header)
            self.assertIn("words (one-sound only)", header)


class TemplateCells(unittest.TestCase):
    rule_unit = ("T", "-", "D", "L", "template")
    ruled = {"surface": "b", "sig": "r.b+M0", "steps": [{"rule": "P1", "in": ["a", "+", "b"], "out": ["~a", "+", "b"], "sub": 0}]}

    def run_template(self, readings, machine, pangloss, errors=(), bare_readings=None):
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    is_bare = os.path.basename(path) == "bare.xml"
                    return {"gen": bare_readings if (is_bare and bare_readings is not None) else readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, template.pangloss_parse = template.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                template.run_unit(self.rule_unit, Fake(), out, __file__)
                m_unit = report.load(out)["T-_DL_template"]
                pg_unit = report.load(out, "pg")["T-_DL_template"]
                os.remove(os.path.join(out, "units", "T-_DL_template.json"))
                os.remove(os.path.join(out, "pg", "T-_DL_template.json"))
                template.run_unit(self.rule_unit, None, out, None, replay=True)
                self.assertEqual(report.load(out)["T-_DL_template"], m_unit)
                self.assertEqual(report.load(out, "pg")["T-_DL_template"], pg_unit)
                return m_unit, pg_unit
        finally:
            template.pangloss_parse = real

    def test_counts_keep_stage1_stem_and_cooccur_intact(self):
        self.assertNotIn("T", [l for l, _ in formulas.states()])
        all_f = formulas.formulas()
        all_u = formulas.units()
        t_units = [u for u in all_u if u[4] == "template"]
        t_formulas = [f for f in all_f if f["group"] == "template"]
        self.assertEqual(len(t_units), 21)
        self.assertNotIn("J", {u[2] for u in t_units})
        self.assertEqual(len(t_formulas), 21 * 4)
        self.assertEqual(len([f for f in all_f if f["group"] == "stem"]), 25)
        self.assertEqual(len([f for f in all_f if f["group"] == "cooccur"]), 210)
        self.assertEqual(len([u for u in all_u if u[4] == "cooccur"]), 21)
        stage1_n_o = [f for f in all_f if f["group"] not in ("template", "feature", "truncate", "stratum", "spelling")]
        self.assertEqual(len(stage1_n_o), 2790)
        stage1_n_o_units = [u for u in all_u if u[4] not in ("template", "feature", "truncate", "stratum", "spelling")]
        self.assertEqual(len(stage1_n_o_units), 677)
        prior_all = [f for f in all_f if f["group"] not in ("truncate", "stratum", "spelling")]
        self.assertEqual(len(prior_all), 2976)
        prior_units = [u for u in all_u if u[4] not in ("truncate", "stratum", "spelling")]
        self.assertEqual(len(prior_units), 719)

    def test_all_template_xml_validates_against_dtd_and_bare_removes_template(self):
        from lxml import etree

        dtd_path = str(Path(__file__).resolve().parents[1] / "HermitCrabInput.dtd")
        dtd = etree.DTD(dtd_path)
        for u in formulas.units():
            if u[4] != "template":
                continue
            cfgs = formulas.configs(u)
            self.assertTrue(cfgs, u)
            for cfg in cfgs:
                self.assertEqual(formulas.grammar_kind(cfg), "one", (u, cfg))
                xml = steps.grammar_xml(cfg)
                doc = etree.fromstring(xml.encode("utf-8"))
                self.assertTrue(dtd.validate(doc), f"{u}: {dtd.error_log}")
                stratum = doc.find("Language/Strata/Stratum")
                tpl = stratum.find("AffixTemplates/AffixTemplate")
                self.assertIsNotNone(tpl, u)
                slot = tpl.find("Slot")
                self.assertEqual(slot.attrib["morphologicalRules"], "M0")
                mrules = stratum.attrib.get("morphologicalRules", "").split()
                self.assertNotIn("M0", mrules)
                # ADR 0004 (fieldworks-writable-shapes.tsv:259): slot rules never carry outputPartOfSpeech
                for mr in stratum.findall("MorphologicalRuleDefinitions/MorphologicalRule"):
                    if mr.attrib["id"] == "M0":
                        self.assertNotIn("outputPartOfSpeech", mr.attrib, u)
                if not cfg["template"]["final"]:
                    self.assertEqual(tpl.attrib["final"], "false")
                else:
                    self.assertEqual(tpl.attrib["final"], "true")
                self.assertEqual(slot.attrib["optional"], "true" if cfg["template"]["optional"] else "false")

                bare_xml = steps.grammar_xml(dict(cfg, bare=True))
                bare_doc = etree.fromstring(bare_xml.encode("utf-8"))
                self.assertTrue(dtd.validate(bare_doc), f"{u} bare: {dtd.error_log}")
                bare_stratum = bare_doc.find("Language/Strata/Stratum")
                self.assertIsNone(bare_stratum.find("AffixTemplates"))
                self.assertIn("M0", bare_stratum.attrib.get("morphologicalRules", "").split())

    def test_places_and_run_unit_divergences(self):
        cfg = dict(morph=[("M0", "suf:b"), ("M1", "suf:a")], template=dict(final=True, optional=False, slot_rules=["M0"]))
        self.assertEqual(template.places("r.a+M0+M1", cfg, ("T", "-", "A", "-", "template"), False), ["final:required"])
        self.assertEqual(template.places("r.a+M0", cfg, ("T", "-", "A", "-", "template"), False), [])
        cfg_d = dict(morph=[("M0", "suf:b")], template=dict(final=False, optional=True, slot_rules=["M0"]))
        self.assertEqual(template.places("r.a+M0", cfg_d, ("T", "-", "D", "L", "template"), True), ["nonfinal:optional"])
        self.assertEqual(template.places("r.a+M0", cfg_d, ("T", "-", "D", "L", "template"), False), [])

        # Machine misses PanGloss reading
        m, pg = self.run_template([], {"b": []}, {"b": {"r.b+M0"}}, bare_readings=[self.ruled])
        self.assertGreater(sum(m["failed"].values()), 0)
        self.assertEqual(pg["failed"], {})
        # PanGloss misses Machine reading
        m, pg = self.run_template([], {"b": ["r.b+M0"]}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertGreater(sum(pg["failed"].values()), 0)
        # Mutual block of bare-only reading passes
        m, pg = self.run_template([], {"b": []}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertEqual(pg["failed"], {})
        formula = next(f for f in formulas.formulas() if f["id"] == "T- DL @final:required")
        self.assertEqual(report.cell(formula, {"T-_DL_template": m}, {})["status"], "passed")
        # Unfinished PanGloss word blocks pass
        m, _ = self.run_template([self.ruled], {"b": ["r.b+M0"]}, {"b": None})
        self.assertEqual(report.cell(formula, {"T-_DL_template": m}, {})["status"], "crashed or not run")


class FeatureCells(unittest.TestCase):
    rule_unit = ("F", "-", "D", "L", "feature")
    ruled = {"surface": "b", "sig": "r.a+M0", "steps": [{"rule": "P1", "in": ["a", "+", "b"], "out": ["~a", "+", "b"], "sub": 0}]}

    def run_feature(self, readings, machine, pangloss, errors=(), bare_readings=None):
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    is_bare = os.path.basename(path) == "bare.xml"
                    return {"gen": bare_readings if (is_bare and bare_readings is not None) else readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, feature.pangloss_parse = feature.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                feature.run_unit(self.rule_unit, Fake(), out, __file__)
                m_unit = report.load(out)["F-_DL_feature"]
                pg_unit = report.load(out, "pg")["F-_DL_feature"]
                os.remove(os.path.join(out, "units", "F-_DL_feature.json"))
                os.remove(os.path.join(out, "pg", "F-_DL_feature.json"))
                feature.run_unit(self.rule_unit, None, out, None, replay=True)
                self.assertEqual(report.load(out)["F-_DL_feature"], m_unit)
                self.assertEqual(report.load(out, "pg")["F-_DL_feature"], pg_unit)
                return m_unit, pg_unit
        finally:
            feature.pangloss_parse = real

    def test_feature_counts_and_exclusions(self):
        self.assertNotIn("F", [l for l, _ in formulas.states()])
        f_units = [u for u in formulas.units() if u[4] == "feature"]
        f_formulas = [f for f in formulas.formulas() if f["group"] == "feature"]
        self.assertEqual(len(f_units), 21)
        self.assertNotIn("J", {u[2] for u in f_units})
        self.assertEqual(len(f_formulas), 15 * 6 + 6 * 2)  # 102

    def test_all_feature_xml_validates_dtd_and_adr0004(self):
        from lxml import etree

        dtd_path = str(Path(__file__).resolve().parents[1] / "HermitCrabInput.dtd")
        dtd = etree.DTD(dtd_path)
        for u in formulas.units():
            if u[4] != "feature":
                continue
            cfgs = formulas.configs(u)
            self.assertTrue(cfgs, u)
            for cfg in cfgs:
                self.assertEqual(formulas.grammar_kind(cfg), "one", (u, cfg))
                xml = steps.grammar_xml(cfg)
                doc = etree.fromstring(xml.encode("utf-8"))
                self.assertTrue(dtd.validate(doc), f"{u}: {dtd.error_log}")
                # ADR 0004: FieldWorks cannot write excludedMPRFeatures on MorphologicalRule / CompoundingRule inputs,
                # nor requiredMPRFeatures on CompoundingRule HeadMorphologicalInput / NonHeadMorphologicalInput.
                for tag in ("MorphologicalInput", "HeadMorphologicalInput", "NonHeadMorphologicalInput"):
                    for el in doc.iter(tag):
                        self.assertNotIn("excludedMPRFeatures", el.attrib, (u, tag))
                for tag in ("HeadMorphologicalInput", "NonHeadMorphologicalInput"):
                    for el in doc.iter(tag):
                        self.assertNotIn("requiredMPRFeatures", el.attrib, (u, tag))
                # ADR 0004 (fieldworks-writable-shapes.tsv:189): at most one inflClasses feature per LexicalEntry
                if cfg["feature"]["match_type"] == "any":
                    for entry in doc.iter("LexicalEntry"):
                        rf = entry.attrib.get("ruleFeatures", "").split()
                        self.assertLessEqual(len(rf), 1, (u, entry.attrib["id"], rf))
                    for cr in doc.iter("CompoundingRule"):
                        self.assertNotIn("headProdRestrictionsMprFeatures", cr.attrib, u)
                        self.assertNotIn("nonHeadProdRestrictionsMprFeatures", cr.attrib, u)
                # Ensure the real grammar actually carries at least one MPR gate
                gate_attrs = ("requiredMPRFeatures", "excludedMPRFeatures",
                              "headProdRestrictionsMprFeatures", "nonHeadProdRestrictionsMprFeatures")
                has_gate = any(attr in el.attrib for el in doc.iter() for attr in gate_attrs)
                self.assertTrue(has_gate, (u, cfg))
                # Bare grammar removes all gating attributes while validating DTD
                bare_xml = steps.grammar_xml(dict(cfg, bare=True))
                bare_doc = etree.fromstring(bare_xml.encode("utf-8"))
                self.assertTrue(dtd.validate(bare_doc), f"{u} bare: {dtd.error_log}")
                for el in bare_doc.iter():
                    for attr in gate_attrs:
                        self.assertNotIn(attr, el.attrib, (u, el.tag, attr))

    def test_places_and_run_unit_divergences(self):
        cfg_k = dict(morph=[("M1", "cmp:head")], feature=dict(match_type="any"), gate="morph_req")
        self.assertEqual(feature.places("r.a+r.b", cfg_k, ("F", "-", "K", "-", "feature"), False), ["any:morph_req"])
        self.assertEqual(feature.places("r.a", cfg_k, ("F", "-", "K", "-", "feature"), False), [])
        cfg_d = dict(morph=[("M0", "suf:b")], feature=dict(match_type="all"), gate="phon_excl")
        self.assertEqual(feature.places("r.a+M0", cfg_d, ("F", "-", "D", "L", "feature"), True), ["all:phon_excl"])
        self.assertEqual(feature.places("r.a+M0", cfg_d, ("F", "-", "D", "L", "feature"), False), [])

        m, pg = self.run_feature([], {"b": []}, {"b": {"r.a+M0"}}, bare_readings=[self.ruled])
        self.assertGreater(sum(m["failed"].values()), 0)
        self.assertEqual(pg["failed"], {})
        m, pg = self.run_feature([], {"b": ["r.a+M0"]}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertGreater(sum(pg["failed"].values()), 0)
        m, pg = self.run_feature([], {"b": []}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertEqual(pg["failed"], {})
        formula = next(f for f in formulas.formulas() if f["id"] == "F- DL @all:phon_req")
        self.assertEqual(report.cell(formula, {"F-_DL_feature": m}, {})["status"], "passed")
        m, _ = self.run_feature([self.ruled], {"b": ["r.a+M0"]}, {"b": None})
        self.assertEqual(report.cell(formula, {"F-_DL_feature": m}, {})["status"], "crashed or not run")


class TruncateCells(unittest.TestCase):
    rule_unit = ("U", "-", "D", "L", "truncate")
    ruled = {"surface": "b", "sig": "r.aab+M0", "steps": [{"rule": "P1", "in": ["a", "b"], "out": ["~a", "b"], "sub": 0}]}

    def run_truncate(self, readings, machine, pangloss, errors=(), bare_readings=None):
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    is_bare = os.path.basename(path) == "bare.xml"
                    return {"gen": bare_readings if (is_bare and bare_readings is not None) else readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, truncate.pangloss_parse = truncate.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                truncate.run_unit(self.rule_unit, Fake(), out, __file__)
                m_unit = report.load(out)["U-_DL_truncate"]
                pg_unit = report.load(out, "pg")["U-_DL_truncate"]
                os.remove(os.path.join(out, "units", "U-_DL_truncate.json"))
                os.remove(os.path.join(out, "pg", "U-_DL_truncate.json"))
                truncate.run_unit(self.rule_unit, None, out, None, replay=True)
                self.assertEqual(report.load(out)["U-_DL_truncate"], m_unit)
                self.assertEqual(report.load(out, "pg")["U-_DL_truncate"], pg_unit)
                return m_unit, pg_unit
        finally:
            truncate.pangloss_parse = real

    def test_truncate_counts_and_exclusions(self):
        self.assertNotIn("U", [l for l, _ in formulas.states()])
        u_units = [u for u in formulas.units() if u[4] == "truncate"]
        u_formulas = [f for f in formulas.formulas() if f["group"] == "truncate"]
        self.assertEqual(len(u_units), 21)
        self.assertNotIn("J", {u[2] for u in u_units})
        self.assertEqual(len(u_formulas), 21 * 2)  # 42

    def test_all_truncate_xml_validates_dtd_and_adr0004(self):
        import xml.etree.ElementTree as ET
        from lxml import etree

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check_editor_shapes

        dtd_path = str(Path(__file__).resolve().parents[1] / "HermitCrabInput.dtd")
        dtd = etree.DTD(dtd_path)
        for u in formulas.units():
            if u[4] != "truncate":
                continue
            cfgs = formulas.configs(u)
            self.assertTrue(cfgs, u)
            for cfg in cfgs:
                self.assertEqual(formulas.grammar_kind(cfg), "one", (u, cfg))
                xml = steps.grammar_xml(cfg)
                doc = etree.fromstring(xml.encode("utf-8"))
                self.assertTrue(dtd.validate(doc), f"{u}: {dtd.error_log}")
                self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(xml), str(u)), [])

                m0 = doc.find('.//MorphologicalRule[@id="M0"]')
                self.assertIsNotNone(m0, u)
                seqs = m0.findall("MorphologicalSubrules/MorphologicalSubrule/MorphologicalInput/PhoneticSequence")
                self.assertEqual(len(seqs), 2, u)
                out_children = list(m0.find("MorphologicalSubrules/MorphologicalSubrule/MorphologicalOutput"))
                self.assertEqual([c.tag for c in out_children], ["CopyFromInput"], u)
                self.assertEqual(out_children[0].attrib["index"], "M0k", u)
                if cfg["truncate"]["mode"] == "trunc:first":
                    self.assertEqual([s.attrib["id"] for s in seqs], ["M0d", "M0k"], u)
                else:
                    self.assertEqual([s.attrib["id"] for s in seqs], ["M0k", "M0d"], u)
                keep_seq = next(s for s in seqs if s.attrib["id"] == "M0k")
                opt = keep_seq.find("OptionalSegmentSequence")
                self.assertEqual((opt.attrib["min"], opt.attrib["max"]), ("0", "-1"), u)
                self.assertEqual(opt.find("SimpleContext").attrib["naturalClass"], "ncAny", u)

                bare_xml = steps.grammar_xml(dict(cfg, bare=True))
                bare_doc = etree.fromstring(bare_xml.encode("utf-8"))
                self.assertTrue(dtd.validate(bare_doc), f"{u} bare: {dtd.error_log}")
                self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(bare_xml), str(u) + ":bare"), [])
                self.assertIsNone(bare_doc.find('.//MorphologicalRule[@id="M0"]'), u)
                bare_stratum = bare_doc.find("Language/Strata/Stratum")
                self.assertNotIn("M0", bare_stratum.attrib.get("morphologicalRules", "").split(), u)

    def test_places_and_run_unit_divergences(self):
        cfg_k = dict(morph=[("M0", "trunc:first"), ("M1", "cmp:head")], truncate=dict(mode="trunc:first"))
        self.assertEqual(truncate.places("r.ab+r.ba+M0", cfg_k, ("U", "-", "K", "-", "truncate"), False), ["trunc:first"])
        self.assertEqual(truncate.places("r.ab+M0", cfg_k, ("U", "-", "K", "-", "truncate"), False), [])
        self.assertEqual(truncate.places("r.ab+r.ba", cfg_k, ("U", "-", "K", "-", "truncate"), False), [])
        cfg_d = dict(morph=[("M0", "trunc:last")], truncate=dict(mode="trunc:last"))
        self.assertEqual(truncate.places("r.aab+M0", cfg_d, ("U", "-", "D", "L", "truncate"), True), ["trunc:last"])
        self.assertEqual(truncate.places("r.aab+M0", cfg_d, ("U", "-", "D", "L", "truncate"), False), [])
        self.assertEqual(truncate.places("r.aab", cfg_d, ("U", "-", "D", "L", "truncate"), True), [])

        # Machine misses parse-back / PanGloss reading
        m, pg = self.run_truncate([self.ruled], {"b": []}, {"b": {"r.aab+M0"}})
        self.assertGreater(sum(m["failed"].values()), 0)
        self.assertEqual(pg["failed"], {})
        # PanGloss misses Machine reading
        m, pg = self.run_truncate([self.ruled], {"b": ["r.aab+M0"]}, {"b": set()})
        self.assertEqual(m["failed"], {})
        self.assertGreater(sum(pg["failed"].values()), 0)
        # Clean pass
        m, pg = self.run_truncate([self.ruled], {"b": ["r.aab+M0"]}, {"b": {"r.aab+M0"}})
        self.assertEqual(m["failed"], {})
        self.assertEqual(pg["failed"], {})
        formula = next(f for f in formulas.formulas() if f["id"] == "U- DL @trunc:first")
        self.assertEqual(report.cell(formula, {"U-_DL_truncate": m}, {})["status"], "passed")
        # Unfinished PanGloss word blocks pass
        m, _ = self.run_truncate([self.ruled], {"b": ["r.aab+M0"]}, {"b": None})
        self.assertEqual(report.cell(formula, {"U-_DL_truncate": m}, {})["status"], "crashed or not run")


class StratumCells(unittest.TestCase):
    rule_unit = ("L", "-", "D", "L", "stratum")
    ruled = {"surface": "b", "sig": "r.ab+M0", "steps": [{"rule": "P1", "in": ["a", "b"], "out": ["~a", "b"], "sub": 0}]}

    def run_stratum(self, readings, machine, pangloss, errors=(), bare_readings=None):
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    is_bare = os.path.basename(path) == "bare.xml"
                    return {"gen": bare_readings if (is_bare and bare_readings is not None) else readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, stratum.pangloss_parse = stratum.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                stratum.run_unit(self.rule_unit, Fake(), out, __file__)
                m_unit = report.load(out)["L-_DL_stratum"]
                pg_unit = report.load(out, "pg")["L-_DL_stratum"]
                os.remove(os.path.join(out, "units", "L-_DL_stratum.json"))
                os.remove(os.path.join(out, "pg", "L-_DL_stratum.json"))
                stratum.run_unit(self.rule_unit, None, out, None, replay=True)
                self.assertEqual(report.load(out)["L-_DL_stratum"], m_unit)
                self.assertEqual(report.load(out, "pg")["L-_DL_stratum"], pg_unit)
                return m_unit, pg_unit
        finally:
            stratum.pangloss_parse = real

    def test_stratum_counts_and_exclusions(self):
        self.assertNotIn("L", [l for l, _ in formulas.states()])
        l_units = [u for u in formulas.units() if u[4] == "stratum"]
        l_formulas = [f for f in formulas.formulas() if f["group"] == "stratum"]
        self.assertEqual(len(l_units), 21)
        self.assertNotIn("J", {u[2] for u in l_units})
        self.assertEqual(len(l_formulas), 21 * 2)  # 42

    def test_all_stratum_xml_validates_dtd_and_adr0004(self):
        import xml.etree.ElementTree as ET
        from lxml import etree

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check_editor_shapes

        dtd_path = str(Path(__file__).resolve().parents[1] / "HermitCrabInput.dtd")
        dtd = etree.DTD(dtd_path)
        for u in formulas.units():
            if u[4] != "stratum":
                continue
            cfgs = formulas.configs(u)
            self.assertTrue(cfgs, u)
            for cfg in cfgs:
                self.assertEqual(formulas.grammar_kind(cfg), "one", (u, cfg))
                xml = steps.grammar_xml(cfg)
                doc = etree.fromstring(xml.encode("utf-8"))
                self.assertTrue(dtd.validate(doc), f"{u}: {dtd.error_log}")
                self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(xml), str(u)), [])

                strata = doc.findall("Language/Strata/Stratum")
                names = [s.find("Name").text for s in strata]
                self.assertEqual(names, ["Morphology", "Clitics", "Surface"], u)
                morph_s, clitic_s, surface_s = strata
                for s in strata:
                    self.assertEqual(s.attrib["cyclicity"], "noncyclic", u)
                self.assertEqual(clitic_s.attrib["morphologicalRuleOrder"], "unordered", u)
                self.assertEqual(clitic_s.attrib.get("morphologicalRules"), "M0", u)
                self.assertNotIn("phonologicalRules", clitic_s.attrib, u)
                self.assertIsNone(clitic_s.find("AffixTemplates"), u)
                self.assertEqual(surface_s.attrib["morphologicalRuleOrder"], "linear", u)
                self.assertNotIn("morphologicalRules", surface_s.attrib, u)
                self.assertNotIn("phonologicalRules", surface_s.attrib, u)
                self.assertIsNone(surface_s.find("AffixTemplates"), u)

                m0 = clitic_s.find('.//MorphologicalRule[@id="M0"]')
                self.assertIsNotNone(m0, u)
                for forbidden in ("requiredPartsOfSpeech", "outputPartOfSpeech", "isCliticRule"):
                    self.assertNotIn(forbidden, m0.attrib, u)
                for el in m0.iter():
                    for forbidden in ("requiredMPRFeatures", "excludedMPRFeatures", "MPRFeatures"):
                        self.assertNotIn(forbidden, el.attrib, u)

                bare_xml = steps.grammar_xml(dict(cfg, bare=True))
                bare_doc = etree.fromstring(bare_xml.encode("utf-8"))
                self.assertTrue(dtd.validate(bare_doc), f"{u} bare: {dtd.error_log}")
                self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(bare_xml), str(u) + ":bare"), [])
                bare_strata = bare_doc.findall("Language/Strata/Stratum")
                self.assertEqual([s.find("Name").text for s in bare_strata], ["Morphology"], u)
                self.assertIn("M0", bare_strata[0].attrib.get("morphologicalRules", "").split(), u)

    def test_places_and_run_unit_divergences(self):
        cfg_k = dict(morph=[("M0", "suf:b"), ("M1", "cmp:head")], stratum=dict(mode="clitic:enclitic", clitic_rule="M0"))
        self.assertEqual(stratum.places("r.a+r.b+M0", cfg_k, ("L", "-", "K", "-", "stratum"), False), ["clitic:enclitic"])
        self.assertEqual(stratum.places("r.a+M0", cfg_k, ("L", "-", "K", "-", "stratum"), False), [])
        cfg_d = dict(morph=[("M0", "pre:a")], stratum=dict(mode="clitic:proclitic", clitic_rule="M0"))
        self.assertEqual(stratum.places("r.ab+M0", cfg_d, ("L", "-", "D", "L", "stratum"), True), ["clitic:proclitic"])
        self.assertEqual(stratum.places("r.ab+M0", cfg_d, ("L", "-", "D", "L", "stratum"), False), [])

        # Machine misses PanGloss reading
        m, pg = self.run_stratum([], {"b": []}, {"b": {"r.ab+M0"}}, bare_readings=[self.ruled])
        self.assertGreater(sum(m["failed"].values()), 0)
        self.assertEqual(pg["failed"], {})
        # PanGloss misses Machine reading
        m, pg = self.run_stratum([], {"b": ["r.ab+M0"]}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertGreater(sum(pg["failed"].values()), 0)
        # Mutual block of bare-only reading passes
        m, pg = self.run_stratum([], {"b": []}, {"b": set()}, bare_readings=[self.ruled])
        self.assertEqual(m["failed"], {})
        self.assertEqual(pg["failed"], {})
        formula = next(f for f in formulas.formulas() if f["id"] == "L- DL @clitic:enclitic")
        self.assertEqual(report.cell(formula, {"L-_DL_stratum": m}, {})["status"], "passed")
        # Unfinished PanGloss word blocks pass
        m, _ = self.run_stratum([self.ruled], {"b": ["r.ab+M0"]}, {"b": None})
        self.assertEqual(report.cell(formula, {"L-_DL_stratum": m}, {})["status"], "crashed or not run")


class SpellingCells(unittest.TestCase):
    rule_unit = ("W", "-", "D", "L", "spelling")
    ruled = {"surface": "ná", "sig": "r.ná", "steps": [{"rule": "P1", "in": ["n", "á"], "out": ["n", "~á"], "sub": 0}]}

    def run_spelling(self, readings, machine, pangloss, errors=()):
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    return {"gen": readings, "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": machine}, "errors": list(errors)}

        real, spelling.pangloss_parse = spelling.pangloss_parse, lambda *a: pangloss
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                spelling.run_unit(self.rule_unit, Fake(), out, __file__)
                m_unit = report.load(out)["W-_DL_spelling"]
                pg_unit = report.load(out, "pg")["W-_DL_spelling"]
                os.remove(os.path.join(out, "units", "W-_DL_spelling.json"))
                os.remove(os.path.join(out, "pg", "W-_DL_spelling.json"))
                spelling.run_unit(self.rule_unit, None, out, None, replay=True)
                self.assertEqual(report.load(out)["W-_DL_spelling"], m_unit)
                self.assertEqual(report.load(out, "pg")["W-_DL_spelling"], pg_unit)
                return m_unit, pg_unit
        finally:
            spelling.pangloss_parse = real

    def test_spelling_counts_and_prior_intact(self):
        self.assertNotIn("W", [l for l, _ in formulas.states()])
        all_f = formulas.formulas()
        all_u = formulas.units()
        w_units = [u for u in all_u if u[4] == "spelling"]
        w_formulas = [f for f in all_f if f["group"] == "spelling"]
        self.assertEqual(len(w_units), 21)
        self.assertNotIn("J", {u[2] for u in w_units})
        self.assertEqual(len(w_formulas), 21 * 3)  # 63
        prior_f = [f for f in all_f if f["group"] != "spelling"]
        prior_u = [u for u in all_u if u[4] != "spelling"]
        self.assertEqual(len(prior_f), 3060)
        self.assertEqual(len(prior_u), 761)
        self.assertEqual(len([f for f in all_f if f["group"] == "stem"]), 25)
        self.assertEqual(len([f for f in all_f if f["group"] == "cooccur"]), 210)
        self.assertEqual(len([f for f in all_f if f["group"] == "template"]), 84)
        self.assertEqual(len([f for f in all_f if f["group"] == "feature"]), 102)
        self.assertEqual(len([f for f in all_f if f["group"] == "truncate"]), 42)
        self.assertEqual(len([f for f in all_f if f["group"] == "stratum"]), 42)

    def test_all_spelling_xml_validates_dtd_and_adr0004(self):
        import xml.etree.ElementTree as ET
        from lxml import etree

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check_editor_shapes

        dtd_path = str(Path(__file__).resolve().parents[1] / "HermitCrabInput.dtd")
        dtd = etree.DTD(dtd_path)
        for u in formulas.units():
            if u[4] != "spelling":
                continue
            cfgs = formulas.configs(u)
            modes_seen = {c["spelling"]["mode"] for c in cfgs}
            self.assertEqual(modes_seen, {"accent", "digraph", "featureless"}, u)
            for cfg in cfgs:
                self.assertEqual(formulas.grammar_kind(cfg), "one", (u, cfg))
                xml = steps.grammar_xml(cfg)
                doc = etree.fromstring(xml.encode("utf-8"))
                self.assertTrue(dtd.validate(doc), f"{u}: {dtd.error_log}")
                self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(xml), str(u)), [])

                seg_defs = doc.findall("Language/CharacterDefinitionTable/SegmentDefinitions/SegmentDefinition")
                reps = [s.find("Representations/Representation").text for s in seg_defs]
                mode = cfg["spelling"]["mode"]
                if mode == "accent":
                    for ch in ("á", "é", "ú", "ñ", "a", "e", "u", "n"):
                        self.assertIn(ch, reps, u)
                elif mode == "digraph":
                    for dg in ("au", "ch"):
                        self.assertIn(dg, reps, u)
                    self.assertLess(reps.index("au"), reps.index("a"), u)
                    self.assertLess(reps.index("au"), reps.index("u"), u)
                    self.assertLess(reps.index("ch"), reps.index("c"), u)
                    self.assertLess(reps.index("ch"), reps.index("h"), u)
                    self.assertIn("ú", reps, u)
                elif mode == "featureless":
                    by_rep = {s.find("Representations/Representation").text: s for s in seg_defs}
                    for fl in ("q", "g"):
                        self.assertEqual(by_rep[fl].findall("FeatureValue"), [], (u, fl))
                    for ft in ("a", "b", "c", "d"):
                        self.assertTrue(by_rep[ft].findall("FeatureValue"), (u, ft))

                bare_xml = steps.grammar_xml(dict(cfg, bare=True))
                bare_doc = etree.fromstring(bare_xml.encode("utf-8"))
                self.assertTrue(dtd.validate(bare_doc), f"{u} bare: {dtd.error_log}")
                self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(bare_xml), str(u) + ":bare"), [])
                bare_segs = bare_doc.findall("Language/CharacterDefinitionTable/SegmentDefinitions/SegmentDefinition")
                for s in bare_segs:
                    rep = s.find("Representations/Representation").text
                    self.assertTrue(rep.isascii() and len(rep) == 1, (u, rep))
                    if mode == "featureless":
                        self.assertTrue(s.findall("FeatureValue"), (u, rep))

    def test_digraph_units_include_au_a_uu_shape(self):
        for u in formulas.units():
            if u[4] != "spelling":
                continue
            dg_cfgs = [c for c in formulas.configs(u) if c["spelling"]["mode"] == "digraph"]
            all_roots = {r for c in dg_cfgs for r in c["roots"]}
            self.assertTrue(any(r in all_roots for r in ("naú", "aú")), u)

    def test_nfd_variants_and_places(self):
        import unicodedata

        self.assertEqual(spelling.nfd_variants(["ná", "na", "é"]),
                         sorted([unicodedata.normalize("NFD", "ná"), unicodedata.normalize("NFD", "é")]))
        self.assertEqual(spelling.nfd_variants(["abc"]), [])

        cfg_k = dict(morph=[("M1", "cmp:head")], spelling=dict(mode="digraph"))
        self.assertEqual(spelling.places("r.naú+r.au", cfg_k, ("W", "-", "K", "-", "spelling"), False), ["digraph"])
        self.assertEqual(spelling.places("r.naú", cfg_k, ("W", "-", "K", "-", "spelling"), False), [])
        cfg_d = dict(morph=[], spelling=dict(mode="accent"))
        self.assertEqual(spelling.places("r.ná", cfg_d, ("W", "-", "D", "L", "spelling"), True), ["accent"])
        self.assertEqual(spelling.places("r.ná", cfg_d, ("W", "-", "D", "L", "spelling"), False), [])
        cfg_a = dict(morph=[("M1", "suf:q")], spelling=dict(mode="featureless"))
        self.assertEqual(spelling.places("r.a+M1", cfg_a, ("W", "-", "A", "-", "spelling"), False), ["featureless"])
        self.assertEqual(spelling.places("r.a", cfg_a, ("W", "-", "A", "-", "spelling"), False), [])
        # Featureless metathesis trace renders both nodes as "a" in Machine, so is_meta=True still counts it
        meta_reading = {"steps": [{"rule": "P1", "in": ["a", "a"], "out": ["a", "a"], "sub": -1}]}
        self.assertFalse(spelling.rule_applied(meta_reading, is_meta=False))
        self.assertTrue(spelling.rule_applied(meta_reading, is_meta=True))

    def test_run_unit_divergences_and_nfd_handling(self):
        import unicodedata

        nfd = unicodedata.normalize("NFD", "ná")
        formula = next(f for f in formulas.formulas() if f["id"] == "W- DL @accent")
        # Both engines parse NFC and both reject NFD -> clean pass (no NFD false failure)
        m, pg = self.run_spelling([self.ruled], {"ná": ["r.ná"], nfd: []}, {"ná": {"r.ná"}, nfd: set()})
        self.assertEqual(m["failed"], {})
        self.assertEqual(pg["failed"], {})
        self.assertEqual(report.cell(formula, {"W-_DL_spelling": m}, {})["status"], "passed")
        # NFD mismatch: Machine reads NFD, PanGloss rejects NFD -> PanGloss failure tagged nfd=True
        m, pg = self.run_spelling([self.ruled], {"ná": ["r.ná"], nfd: ["r.ná"]}, {"ná": {"r.ná"}, nfd: set()})
        self.assertEqual(m["failed"], {})
        self.assertGreater(pg["failed"].get("W D accent", 0), 0)
        self.assertTrue(any(i.get("nfd") for i in pg["examples"]["W D accent"]))
        # NFD mismatch: PanGloss reads NFD, Machine rejects NFD -> Machine failure tagged nfd=True
        m, pg = self.run_spelling([self.ruled], {"ná": ["r.ná"], nfd: []}, {"ná": {"r.ná"}, nfd: {"r.ná"}})
        self.assertGreater(m["failed"].get("W D accent", 0), 0)
        self.assertEqual(pg["failed"], {})
        self.assertTrue(any(i.get("nfd") for i in m["examples"]["W D accent"]))
        # Unfinished PanGloss word blocks pass
        m, _ = self.run_spelling([self.ruled], {"ná": ["r.ná"], nfd: []}, {"ná": None, nfd: set()})
        self.assertEqual(report.cell(formula, {"W-_DL_spelling": m}, {})["status"], "crashed or not run")
        # Parse-back miss on NFC word fails the engine that missed it
        m, pg = self.run_spelling([self.ruled], {"ná": [], nfd: []}, {"ná": {"r.ná"}, nfd: set()})
        self.assertGreater(m["failed"].get("W D accent", 0), 0)
        self.assertEqual(pg["failed"], {})


class Stage4P2FollowUps(unittest.TestCase):
    def test_featureless_change_rule_applied_homographic_segments(self):
        unit = ("W", "-", "C", "L", "spelling")
        cfgs = formulas.configs(unit)
        # Find the featureless a > q config where Tracer.Tokens renders both a and q as "a"
        a_to_q = next(
            c for c in cfgs
            if c["spelling"]["mode"] == "featureless"
            and c["phon"][0]["lhs"] == ["a"] and c["phon"][0]["subs"][0][0] == ["q"]
        )
        self.assertTrue(spelling.is_homographic_rule(a_to_q))
        reading = {"surface": "qb", "sig": "r.ab", "steps": [{"rule": "P1", "in": ["a", "b"], "out": ["a", "b"], "sub": 0}]}
        self.assertFalse(spelling.rule_applied(reading, is_meta=False))
        self.assertTrue(spelling.rule_applied(reading, is_meta=False, allow_same=True))

        # Non-homographic featureless rule (q > d) does not need allow_same
        q_to_d = next(
            c for c in cfgs
            if c["spelling"]["mode"] == "featureless"
            and c["phon"][0]["lhs"] == ["q"] and c["phon"][0]["subs"][0][0] == ["d"]
        )
        self.assertFalse(spelling.is_homographic_rule(q_to_d))

        # End-to-end spelling.run_unit credits the featureless a > q reading
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    return {"gen": [reading], "parse": {}, "errors": []}
                return {"gen": [], "parse": {"1": {"qb": ["r.ab"]}}, "errors": []}

        real_pg, real_cfgs = spelling.pangloss_parse, spelling.configs
        spelling.pangloss_parse = lambda *a: {"qb": {"r.ab"}}
        spelling.configs = lambda u: [a_to_q]
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                spelling.run_unit(unit, Fake(), out, __file__)
                m_unit = report.load(out)["W-_CL_spelling"]
                self.assertEqual(m_unit["realised"].get("W C featureless"), 1)
                self.assertFalse(any(n.endswith(".tmp") for n in os.listdir(os.path.join(out, "units"))))
                self.assertFalse(any(n.endswith(".tmp") for n in os.listdir(os.path.join(out, "pg"))))
        finally:
            spelling.pangloss_parse = real_pg
            spelling.configs = real_cfgs

    def test_spelling_error_configs_deduplicated_and_pg_errors_visible(self):
        unit = ("W", "-", "D", "L", "spelling")
        cfgs = formulas.configs(unit)[:6]
        reading = {"surface": "b", "sig": "r.ab", "steps": [{"rule": "P1", "in": ["a", "b"], "out": ["~a", "b"], "sub": 0}]}
        # Every config has a Machine error; config 0 ALSO has a PanGloss error (deduped, not hidden by [:5])
        class Fake:
            dll = __file__

            def ask(self, path, seconds, generate_only=False):
                if generate_only:
                    return {"gen": [reading], "parse": {}, "errors": ["gen boom"]}
                return {"gen": [], "parse": {"1": {}}, "errors": []}

        real_pg, real_cfgs = spelling.pangloss_parse, spelling.configs
        calls = {"n": 0}

        def fake_pg(*a):
            calls["n"] += 1
            return "pg boom" if calls["n"] == 1 else {"b": {"r.ab"}}

        spelling.pangloss_parse = fake_pg
        spelling.configs = lambda u: cfgs
        try:
            with tempfile.TemporaryDirectory() as out:
                os.makedirs(os.path.join(out, "units"))
                os.makedirs(os.path.join(out, "pg"))
                spelling.run_unit(unit, Fake(), out, __file__)
                m_unit = report.load(out)["W-_DL_spelling"]
                pg_unit = report.load(out, "pg")["W-_DL_spelling"]
                self.assertEqual(m_unit["error_configs"], 6)
                self.assertEqual(pg_unit["error_configs"], 6)
                self.assertTrue(any(e[1] == ["pg boom"] for e in m_unit["errors"]))
                self.assertTrue(any(e[1] == ["pg boom"] for e in pg_unit["errors"]))
        finally:
            spelling.pangloss_parse = real_pg
            spelling.configs = real_cfgs

    def test_report_fails_closed_on_empty_gen(self):
        formula = dict(id="W- DL @accent", first="W", second="D", place="accent",
                       unit=("W", "-", "D", "L", "spelling"), not_writable=None, verdict=None)
        base = dict(configs=1, done=1, timeouts=0, crashed=0, never_run=0, error_configs=0,
                    unanswered=0, unfinished=0, failed={}, realised={"W D accent": 1}, empty_gen=1)
        c = report.cell(formula, {"W-_DL_spelling": base}, {})
        self.assertEqual(c["status"], "crashed or not run")
        self.assertIn("generated no words", c["group"])
        # Also never "not exercised" when empty_gen > 0
        no_words = dict(base, realised={})
        self.assertEqual(report.cell(formula, {"W-_DL_spelling": no_words}, {})["status"], "crashed or not run")
        # PanGloss side also refuses to claim "reads" when empty_gen > 0
        self.assertEqual(report.pangloss(formula, {"W-_DL_spelling": base}, dict(status="passed", words=1)), "unfinished")

    def test_crosscheck_clears_stage2_wrapper_fields(self):
        import xml.etree.ElementTree as ET

        rule = dict(kind="rewrite", name="P1", dir="L", lhs=["a"], subs=[(["d"], None, None)], req_mpr=["f1"])
        cfg = dict(
            roots=["ab"],
            phon=[rule],
            morph=[("M0", "suf:b")],
            rule_first=True,
            stratum=dict(mode="clitic:enclitic", clitic_rule="M0"),
            slot_rules=["M0"],
            template=dict(final=True, optional=False, slot_rules=["M0"]),
            cooccur=[dict(level="morpheme", primary="e_ab", others=["M0"], adj="anywhere")],
            feature=dict(features=["f1"], match_type="all", group_name="exceptionFeatures", root_features={"ab": ["f1"]}),
            truncate=dict(mode="trunc:first"),
            stem=["ab"],
            bare=False,
        )
        alone = crosscheck.single_rule_cfg(cfg, [rule], "ab")
        self.assertEqual(set(alone.keys()), {"phon", "morph", "roots", "rule_first"})
        self.assertEqual(alone["morph"], [])
        self.assertFalse(alone["rule_first"])
        self.assertNotIn("req_mpr", alone["phon"][0])
        xml = steps.grammar_xml(alone)
        doc = ET.fromstring(xml)
        self.assertEqual(len(doc.findall("Language/Strata/Stratum")), 1)
        self.assertIsNone(doc.find(".//AffixTemplates"))
        self.assertIsNone(doc.find(".//MorphemeCoOccurrenceRules"))
        self.assertIsNone(doc.find(".//MorphologicalPhonologicalRuleFeatures"))
        self.assertIsNone(doc.find(".//StemNames"))

        # Preserves spelling segment table when present
        sp = formulas.SPELLING_DEFS["digraph"]
        sp_cfg = dict(cfg, spelling=sp)
        self.assertEqual(crosscheck.single_rule_cfg(sp_cfg, [rule], "nau")["spelling"], sp)


class Stage3Triples(unittest.TestCase):
    def test_existing_grid_byte_identical_to_stage4(self):
        import hashlib

        fs = formulas.formulas()
        us = list(formulas.units())
        self.assertEqual(len(us), 782)
        self.assertEqual(len(fs), 3123)
        self.assertEqual(
            hashlib.sha256(json.dumps(fs, sort_keys=True).encode()).hexdigest(),
            "951945a651d0ad954a4d4f6ad8b4773551452ec33809cc7f564d8d953e864f83",
        )
        h = hashlib.sha256()
        n_g = 0
        for u in us:
            cfgs = formulas.configs(u)
            n_g += len(cfgs)
            h.update(json.dumps([u, cfgs], sort_keys=True).encode())
        self.assertEqual(n_g, 27127)
        self.assertEqual(
            h.hexdigest(),
            "30067bf0615e71d93a136dfbddbdc6874c0ca6b0924785d9dde82c45a452364e",
        )

    def test_all_builtin_triples_cover_mechanisms_and_validate_dtd_and_adr0004(self):
        import xml.etree.ElementTree as ET
        from lxml import etree

        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import check_editor_shapes

        expected_mechs = {
            "B691", "B742", "STRATUM", "INSERT2", "N663", "META-DEL", "META-CHG",
            "META", "SUBRULES", "WINDOW-SIM", "WINDOW-IT", "B650", "K679",
        }
        self.assertEqual({s["mechanism"] for s in triples.FAILING_SEEDS}, expected_mechs)
        all_triples = triples.build_triples()
        self.assertGreaterEqual(len(all_triples), 100)
        self.assertLessEqual(len(all_triples), 250)
        self.assertEqual({t["third_letter"] for t in all_triples}, {"D", "I", "C", "S", "A", "K", "X", "R"})

        dtd_path = str(Path(__file__).resolve().parents[1] / "HermitCrabInput.dtd")
        dtd = etree.DTD(dtd_path)
        for t in all_triples:
            xml = steps.grammar_xml(t["cfg"])
            doc = etree.fromstring(xml.encode("utf-8"))
            self.assertTrue(dtd.validate(doc), f"{t['id']}: {dtd.error_log}")
            self.assertEqual(check_editor_shapes.grammar_problems(ET.fromstring(xml), t["id"]), [])

    def test_stage3_fail_closed_accounting_and_3step_exercised_check(self):
        t = dict(
            id="B691+D_before", mechanism="B691", seed_id="B691", third="D_before", third_letter="D",
            cfg={}, step_checks=[
                dict(kind="rule", name="P0"),
                dict(kind="rule", name="P1"),
                dict(kind="rule", name="P2"),
            ],
        )
        only_two = {"surface": "db", "sig": "r.bab", "steps": [step("P1", "bab", ["b", "~a", "b"]), step("P2", ["b", "~a", "b"], ["d", "~d", "b"])]}
        all_three = {"surface": "db", "sig": "r.cbab", "steps": [step("P0", "cbab", ["~c", "bab"]), step("P1", "bab", ["b", "~a", "b"]), step("P2", ["b", "~a", "b"], ["d", "~d", "b"])]}

        # Only 2 steps fired -> not_exercised even if both engines parse it
        rec = triples.score_triple(t, {"gen": [only_two], "parse": {"1": {"db": ["r.bab"]}}, "errors": []}, {"db": {"r.bab"}})
        self.assertEqual(rec["status"], "not_exercised")
        self.assertEqual(rec["exercised_readings"], 0)

        # All 3 steps fired, both pass
        rec = triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": ["r.cbab"]}}, "errors": []}, {"db": {"r.cbab"}})
        self.assertEqual(rec["status"], "both_pass")
        self.assertEqual(rec["exercised_readings"], 1)

        # Divergence statuses
        self.assertEqual(
            triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": []}}, "errors": []}, {"db": {"r.cbab"}})["status"],
            "hc_only_fail",
        )
        self.assertEqual(
            triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": ["r.cbab"]}}, "errors": []}, {"db": set()})["status"],
            "pg_only_fail",
        )
        self.assertEqual(
            triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": []}}, "errors": []}, {"db": set()})["status"],
            "both_fail",
        )

        # Fail-closed conditions: timeout, crash, engine error, empty_gen, pg_error, unfinished
        self.assertEqual(triples.score_triple(t, None, None)["status"], "error")
        self.assertEqual(triples.score_triple(t, {"gen": [], "parse": {}, "errors": ["worker died"]}, None)["status"], "error")
        self.assertTrue(triples.score_triple(t, {"gen": [], "parse": {}, "errors": ["worker died"]}, None)["crashed"])
        self.assertEqual(triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": ["r.cbab"]}}, "errors": ["parse boom"]}, {"db": {"r.cbab"}})["status"], "error")
        self.assertEqual(triples.score_triple(t, {"gen": [], "parse": {"1": {}}, "errors": []}, {})["status"], "error")
        self.assertTrue(triples.score_triple(t, {"gen": [], "parse": {"1": {}}, "errors": []}, {})["empty_gen"])
        self.assertEqual(triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": ["r.cbab"]}}, "errors": []}, "timeout")["status"], "error")
        self.assertEqual(triples.score_triple(t, {"gen": [all_three], "parse": {"1": {"db": ["r.cbab"]}}, "errors": []}, {"db": None})["status"], "error")

        # Atomic write leaves no .tmp files
        with tempfile.TemporaryDirectory() as out:
            triples.write_results(out, "both", 1, [rec])
            names = sorted(os.listdir(out))
            self.assertEqual(names, ["triples-summary.txt", "triples.json"])


if __name__ == "__main__":
    unittest.main()
