"""Unit tests for the entity-count check in scripts/check_fwdata.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import re
import tempfile
import unittest
from pathlib import Path

import check_fwdata
from suite import ROOT

CASES = ["edge-cases/adhoc-prohibition-variant-msa-copies", "edge-cases/adhoc-prohibition-variant-enclitic-first",
         "edge-cases/adhoc-prohibition-affix-environment-copies"]


def project(case):
    return ROOT / case / "fieldworks" / "project.fwdata"


class EntityCounts(unittest.TestCase):
    def test_table_covers_the_flag_cases(self):
        self.assertTrue(set(CASES) <= set(check_fwdata.entity_minimums()))

    def test_committed_witnesses_hold_their_entities(self):
        minimums = check_fwdata.entity_minimums()
        for case in CASES:
            self.assertEqual([], check_fwdata.entity_problems(case, project(case), minimums[case]))

    def test_witness_that_lost_its_variants_fails(self):
        """The c597f5b5 situation: a plain author run, so no LexEntryRef."""
        case = CASES[0]
        text = project(case).read_text(encoding="utf-8")
        stripped = re.sub(r'<rt class="LexEntryRef"', '<rt class="Stripped"', text)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project.fwdata"
            path.write_text(stripped, encoding="utf-8")
            problems = check_fwdata.entity_problems(case, path, check_fwdata.entity_minimums()[case])
        self.assertEqual(1, len(problems))
        self.assertIn(case, problems[0])
        self.assertIn("has 0 LexEntryRef, expected at least 4", problems[0])
        self.assertIn("re-author with the README flags", problems[0])

    def test_lost_environments_fail(self):
        case = CASES[2]
        text = project(case).read_text(encoding="utf-8").replace('<rt class="PhEnvironment"', '<rt class="Gone"')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project.fwdata"
            path.write_text(text, encoding="utf-8")
            problems = check_fwdata.entity_problems(case, path, check_fwdata.entity_minimums()[case])
        self.assertTrue(any("PhEnvironment" in p for p in problems))


if __name__ == "__main__":
    unittest.main()


GOOD = {"tool_sha": "342006d1f", "expect": "every-row", "word_timeout_seconds": "120", "max_memory_mb": "8000",
        "outcomes": "-", "source": "commit abc1234; yaml-comment"}
WORDS = {"alpha", "beta"}


def row(**changes):
    return {**GOOD, **changes}


class WitnessMeta(unittest.TestCase):
    def problems(self, **changes):
        return check_fwdata.meta_problems("edge-cases/x", row(**changes), WORDS)

    def test_good_row_passes(self):
        self.assertEqual([], self.problems())

    def test_unrecorded_fields_pass_when_the_source_says_so(self):
        self.assertEqual([], self.problems(tool_sha="unrecorded", expect="unrecorded", word_timeout_seconds="unrecorded",
                                           max_memory_mb="unrecorded", outcomes="unrecorded",
                                           source="commit 1; unrecoverable: tool_sha,flags,outcomes (named nowhere)"))

    def test_unrecorded_without_an_unrecoverable_note_fails(self):
        self.assertTrue(any("unrecoverable" in p for p in self.problems(tool_sha="unrecorded")))

    def test_each_unrecorded_field_needs_its_own_note(self):
        both = dict(tool_sha="unrecorded", expect="unrecorded", word_timeout_seconds="unrecorded", max_memory_mb="unrecorded")
        problems = self.problems(**both, source="commit 1; unrecoverable: tool_sha (named nowhere)")
        self.assertTrue(any("flags" in p and "unrecoverable" in p for p in problems), problems)
        self.assertEqual([], self.problems(**both, source="commit 1; unrecoverable: tool_sha,flags (named nowhere)"))

    def test_a_note_that_names_no_field_fails(self):
        self.assertTrue(self.problems(tool_sha="unrecorded", source="commit 1; unrecoverable"))
        self.assertTrue(self.problems(tool_sha="unrecorded", source="commit 1; unrecoverable: flags"))

    def test_malformed_sha_fails(self):
        self.assertTrue(any("tool_sha" in p for p in self.problems(tool_sha="main")))
        self.assertTrue(any("tool_sha" in p for p in self.problems(tool_sha="12345")))

    def test_bad_flags_fail(self):
        self.assertTrue(any("word_timeout_seconds" in p for p in self.problems(word_timeout_seconds="0")))
        self.assertTrue(any("max_memory_mb" in p for p in self.problems(max_memory_mb="8GB")))

    def test_bad_outcome_fails(self):
        self.assertTrue(any("outcome" in p for p in self.problems(outcomes="alpha=timeout")))

    def test_outcome_word_must_be_in_words_yaml(self):
        self.assertTrue(any("gamma" in p for p in self.problems(outcomes="gamma=skip")))

    def test_expect_override_must_be_listed_in_outcomes(self):
        self.assertTrue(any("alpha" in p for p in self.problems(expect="every-row;alpha=resource-limit", outcomes="-")))
        self.assertEqual([], self.problems(expect="every-row;alpha=resource-limit", outcomes="alpha=resource-limit"))

    def test_missing_source_fails(self):
        self.assertTrue(any("source" in p for p in self.problems(source="")))

    def test_read_meta_rejects_a_short_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "meta.tsv"
            path.write_text("# c\nedge-cases/x\t342006d1f\tevery-row\n", encoding="utf-8")
            rows, problems = check_fwdata.read_meta(path)
        self.assertEqual({}, rows)
        self.assertTrue(any("7 tab-separated columns" in p for p in problems))

    def test_committed_table_is_valid_and_covers_every_witness(self):
        rows, problems = check_fwdata.read_meta()
        self.assertEqual([], problems)
        self.assertEqual({p.rsplit('/fieldworks', 1)[0] for p in (str(x.relative_to(ROOT)) for x in ROOT.glob('**/fieldworks/project.fwdata') if 'vendor' not in x.parts)}, set(rows))


class Refusals(unittest.TestCase):
    def table(self, text):
        handle = tempfile.NamedTemporaryFile("w", suffix=".tsv", delete=False, encoding="utf-8")
        handle.write(text)
        handle.close()
        self.addCleanup(Path(handle.name).unlink)
        return Path(handle.name)

    def test_case_with_neither_witness_nor_row_fails_and_says_run_author(self):
        problems = check_fwdata.refusal_problems(self.table(""), {"edge-cases/new"}, set())
        self.assertEqual(1, len(problems))
        self.assertIn("run `author`", problems[0])

    def test_listed_case_passes(self):
        row = "edge-cases/new\te07629cb4\tauthor\tcompounding is unsupported\n"
        self.assertEqual([], check_fwdata.refusal_problems(self.table(row), {"edge-cases/new"}, set()))

    def test_row_for_a_witnessed_or_unknown_case_fails(self):
        row = "edge-cases/a\te07629cb4\tauthor\tx\nedge-cases/b\te07629cb4\tauthor\tx\n"
        problems = check_fwdata.refusal_problems(self.table(row), set(), {"edge-cases/a"})
        self.assertEqual(2, len(problems))

    def test_short_row_and_bad_sha_fail(self):
        row = "edge-cases/a\tauthor\tx\nedge-cases/b\tZZ\tauthor\tx\n"
        problems = check_fwdata.refusal_problems(self.table(row), {"edge-cases/a", "edge-cases/b"}, set())
        self.assertTrue(any("4 non-empty" in p for p in problems) and any("sha" in p for p in problems))


def _grammar_xml(output_xml, *, boundary_plus=True, segment_plus=False, active=True):
    bd = '<BoundaryDefinitions><BoundaryDefinition id="bPlus"><Representations><Representation>+</Representation></Representations></BoundaryDefinition></BoundaryDefinitions>' if boundary_plus else ""
    seg = '<SegmentDefinition id="cPlus"><Representations><Representation>+</Representation></Representations></SegmentDefinition>' if segment_plus else ""
    is_active = "" if active else ' isActive="no"'
    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<HermitCrabInput><Language><Name>T</Name>'
        f'<CharacterDefinitionTable id="t1"><Name>Main</Name><SegmentDefinitions>{seg}</SegmentDefinitions>{bd}</CharacterDefinitionTable>'
        '<Strata><Stratum characterDefinitionTable="t1" morphologicalRuleOrder="unordered"><Name>Main</Name>'
        f'<MorphologicalRuleDefinitions><MorphologicalRule id="r1"{is_active}><Name>r1</Name>'
        f'<MorphologicalSubrules><MorphologicalSubrule id="s1"><MorphologicalInput/><MorphologicalOutput>{output_xml}</MorphologicalOutput></MorphologicalSubrule></MorphologicalSubrules>'
        '</MorphologicalRule></MorphologicalRuleDefinitions></Stratum></Strata></Language></HermitCrabInput>'
    )


class AffixBoundary(unittest.TestCase):
    def check(self, output_xml, project_xml=None, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "grammar.xml"
            path.write_text(_grammar_xml(output_xml, **kwargs), encoding="utf-8")
            project_path = None
            if project_xml is not None:
                project_path = Path(tmp) / "project.fwdata"
                project_path.write_text(project_xml, encoding="utf-8")
            return check_fwdata.affix_boundary_problems("edge-cases/t", path, project_path)

    def test_valid_affix_shapes_pass(self):
        self.assertEqual([], self.check('<InsertSegments><PhoneticShape>ta+</PhoneticShape></InsertSegments><CopyFromInput index="st"/>'))
        self.assertEqual([], self.check('<InsertSegments><PhoneticShape>^0+</PhoneticShape></InsertSegments><CopyFromInput index="st"/>'))
        self.assertEqual([], self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>+ta</PhoneticShape></InsertSegments>'))
        self.assertEqual([], self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>+^0</PhoneticShape></InsertSegments>'))
        self.assertEqual([], self.check('<CopyFromInput index="l"/><InsertSegments><PhoneticShape>+ta+</PhoneticShape></InsertSegments><CopyFromInput index="r"/>'))
        self.assertEqual([], self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>+ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/>'))
        self.assertEqual([], self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>+ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/><InsertSegments><PhoneticShape>na</PhoneticShape></InsertSegments>'))
        self.assertEqual([], self.check('<InsertSegments><PhoneticShape>ta+</PhoneticShape></InsertSegments><CopyFromInput index="st"/><InsertSegments><PhoneticShape>+na</PhoneticShape></InsertSegments>'))

    def test_missing_plus_fails_for_every_shape(self):
        self.assertTrue(any("trailing '+'" in p for p in self.check('<InsertSegments><PhoneticShape>ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/>')))
        self.assertTrue(any("leading '+'" in p for p in self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>ta</PhoneticShape></InsertSegments>')))
        self.assertTrue(any("both sides" in p for p in self.check('<CopyFromInput index="l"/><InsertSegments><PhoneticShape>+ta</PhoneticShape></InsertSegments><CopyFromInput index="r"/>')))
        self.assertTrue(any("leading '+'" in p for p in self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/>')))
        self.assertTrue(any("leading '+'" in p for p in self.check('<CopyFromInput index="st"/><InsertSegments><PhoneticShape>ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/><InsertSegments><PhoneticShape>na</PhoneticShape></InsertSegments>')))
        self.assertTrue(any("stem boundaries" in p for p in self.check('<CopyFromInput index="l"/><InsertSegments><PhoneticShape>+x</PhoneticShape></InsertSegments><CopyFromInput index="r"/><InsertSegments><PhoneticShape>y</PhoneticShape></InsertSegments>')))
        self.assertTrue(any("circumfix" in p for p in self.check('<InsertSegments><PhoneticShape>ta+</PhoneticShape></InsertSegments><CopyFromInput index="st"/><InsertSegments><PhoneticShape>na</PhoneticShape></InsertSegments>')))
        self.assertTrue(any("copy-only" in p for p in self.check('<CopyFromInput index="st"/>')))

    def test_affix_process_exempts_only_its_rule_and_actions(self):
        fwdata = (
            '<?xml version="1.0" encoding="utf-8"?><languageproject>'
            '<rt class="LexEntry" guid="e1"><SensesOS><objsur guid="s1" t="o"/></SensesOS></rt>'
            '<rt class="LexSense" guid="s1" ownerguid="e1"><Gloss><AUni ws="en">r1</AUni></Gloss></rt>'
            '<rt class="MoAffixProcess" guid="p1" ownerguid="e1"/>'
            '</languageproject>'
        )
        # Matching sense gloss exempts the rule from requiring '+'.
        self.assertEqual([], self.check('<CopyFromInput index="st"/>', project_xml=fwdata))
        # Without the MoAffixProcess in project.fwdata, the same copy-only rule fails.
        self.assertTrue(any("copy-only" in p for p in self.check('<CopyFromInput index="st"/>')))
        # A ModifyFromInput action is also exempt when project.fwdata has a MoAffixProcess (even under a different rule name).
        fwdata_other_gloss = fwdata.replace(">r1<", ">OTHER<")
        self.assertEqual([], self.check('<ModifyFromInput index="st"/>', project_xml=fwdata_other_gloss))
        # A plain MoAffixAllomorph-shaped rule with a different gloss is still checked.
        self.assertTrue(any("trailing '+'" in p for p in self.check(
            '<InsertSegments><PhoneticShape>ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/>',
            project_xml=fwdata_other_gloss,
        )))

    def test_plus_declaration_checked(self):
        prefix = '<InsertSegments><PhoneticShape>ta+</PhoneticShape></InsertSegments><CopyFromInput index="st"/>'
        self.assertTrue(any("lacks a BoundaryDefinition" in p for p in self.check(prefix, boundary_plus=False)))
        self.assertTrue(any("SegmentDefinition" in p for p in self.check(prefix, segment_plus=True)))

    def test_inactive_rule_is_skipped(self):
        self.assertEqual([], self.check('<InsertSegments><PhoneticShape>ta</PhoneticShape></InsertSegments><CopyFromInput index="st"/>', active=False))

    def test_all_committed_witnesses_pass(self):
        from suite import STRESS_GROUP, fixture_dirs, fixture_id
        witnessed = [d for d in fixture_dirs(ROOT) + fixture_dirs(ROOT, groups=(STRESS_GROUP,)) if (d / "fieldworks").is_dir()]
        self.assertEqual(52, len(witnessed))
        for d in witnessed:
            self.assertEqual([], check_fwdata.affix_boundary_problems(fixture_id(d), d / "grammar.xml", d / "fieldworks" / "project.fwdata"))
