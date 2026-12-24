import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import compare_declined
import declined

SEG = '<Segment segment="d"/>'
NC = '<SimpleContext naturalClass="nc"/>'
BDRY = '<BoundaryMarker boundary="plus"/>'


def grammar(body: str, stratum_rules: str = "r m a") -> ET.Element:
    table = ("<CharacterDefinitionTable id='t'><SegmentDefinitions>"
             + "".join(f"<SegmentDefinition id='{s}'><Representations><Representation>{s}</Representation></Representations></SegmentDefinition>"
                       for s in ("d", "ch"))
             + "</SegmentDefinitions><BoundaryDefinitions><BoundaryDefinition id='plus'><Representations><Representation>+</Representation>"
             "</Representations></BoundaryDefinition></BoundaryDefinitions></CharacterDefinitionTable>")
    return ET.fromstring(f"<HermitCrabInput>{table}<Stratum phonologicalRules='{stratum_rules}'/>{body}</HermitCrabInput>")


def rule(before: str, *after: str, tag="PhonologicalRule", attrs="", sub_attrs="") -> str:
    inside = f"<PhoneticSequence>{before}</PhoneticSequence>" if before else ""
    subrules = "".join(f"<PhonologicalSubrule {sub_attrs}><PhoneticOutput><PhoneticSequence>{a}</PhoneticSequence></PhoneticOutput>"
                       "</PhonologicalSubrule>" for a in after)
    return f"<{tag} id='r' {attrs}><PhoneticInput>{inside}</PhoneticInput><PhonologicalSubrules>{subrules}</PhonologicalSubrules></{tag}>"


def found(*args, **kwargs) -> list:
    return declined.rule_shapes(grammar(rule(*args, **kwargs)))


class Detection(unittest.TestCase):
    DECLINED = [("r", "insert-many")]

    def test_insert_many(self):
        for output in (SEG + SEG, NC + NC, SEG + BDRY + SEG, "<Segments><PhoneticShape>dch</PhoneticShape></Segments>"):
            with self.subTest(output):
                self.assertEqual(found("", output), self.DECLINED)

    def test_any_active_subrule_counts_and_the_rule_is_listed_once(self):
        self.assertEqual(found("", SEG, SEG + SEG, NC + NC), self.DECLINED)

    def test_one_sound_rules_are_not_listed(self):
        for before, after in (("", SEG), (SEG, NC), ("", SEG + BDRY), ("", "<Segments><PhoneticShape>ch+</PhoneticShape></Segments>")):
            with self.subTest((before, after)):
                self.assertEqual(found(before, after), [])

    def test_shapes_that_are_not_declined(self):
        cases = {"one-rule change of two sounds": (SEG + SEG, SEG + SEG), "change of three sounds": (NC + NC + NC, NC + NC + NC),
                 "merge of two into one": (SEG + SEG, SEG), "merge of three into two": (SEG + SEG + SEG, SEG + SEG),
                 "deleting two sounds": (SEG + SEG, ""), "one sound into two": (SEG, SEG + SEG),
                 "insertion beside a boundary input": (BDRY, SEG + SEG)}
        for name, (before, after) in cases.items():
            with self.subTest(name):
                self.assertEqual(found(before, after), [])

    def test_optional_groups_are_not_counted(self):
        self.assertEqual(found("", f"<OptionalSegmentSequence>{SEG}{SEG}</OptionalSegmentSequence>"), [])

    def test_metathesis_and_affixes_are_not_listed(self):
        body = ("<MetathesisRule id='m'/><MorphologicalRule id='a'><MorphologicalOutput><InsertSegments><PhoneticShape>dddd"
                "</PhoneticShape></InsertSegments></MorphologicalOutput></MorphologicalRule>")
        self.assertEqual(declined.rule_shapes(grammar(body)), [])

    def test_a_rule_no_stratum_names_is_not_listed(self):
        self.assertEqual(declined.rule_shapes(grammar(rule("", SEG + SEG), stratum_rules="other")), [])

    def test_inactive_rules_and_subrules_are_not_listed(self):
        self.assertEqual(found("", SEG + SEG, attrs="isActive='no'"), [])
        self.assertEqual(found("", SEG + SEG, sub_attrs="isActive='no'"), [])


class Run(unittest.TestCase):
    """compare_declined.run on a one-case tree, with a Python script as the engine."""

    def run_engine(self, script: str, grammar_body="<PhonologicalRule id='r'/>", **options):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "edge-cases" / "x"
            case.mkdir(parents=True)
            (case / "grammar.xml").write_text(f"<HermitCrabInput>{grammar_body}</HermitCrabInput>", encoding="utf-8")
            (case / "words.yaml").write_text("words: []\n", encoding="utf-8")
            (root / declined.TSV).write_text(declined.render([]), encoding="utf-8")
            engine = root / "engine.py"
            engine.write_text(f"import sys, time\nout = sys.argv[-1]\n{script}\n", encoding="utf-8")
            return compare_declined.run([sys.executable, str(engine)], root, **options)

    SILENT = "open(out, 'w').close()"

    def test_a_silent_engine_passes_a_case_with_no_declined_rule(self):
        self.assertEqual(self.run_engine(self.SILENT), ([], []))

    def test_a_hung_engine_is_a_problem(self):
        problems, _ = self.run_engine("time.sleep(30)", timeout=0.5)
        self.assertEqual(problems, ["edge-cases/x: the engine did not finish in 0.5 seconds"])

    def test_output_that_is_not_utf8_is_a_problem(self):
        problems, _ = self.run_engine("open(out, 'wb').write(bytes([255]))")
        self.assertEqual(problems, ["edge-cases/x: the output is not UTF-8"])

    def test_without_phonology_a_phonological_case_is_skipped(self):
        self.assertEqual(self.run_engine("sys.exit(1)", capabilities=()), ([], ["edge-cases/x"]))

    def test_without_phonology_a_morphotactic_case_is_still_asked(self):
        self.assertEqual(self.run_engine(self.SILENT, grammar_body="", capabilities=()), ([], []))

    def test_the_command_line_takes_the_capabilities_in_the_section_5_form(self):
        with mock.patch.object(compare_declined, "run", return_value=([], [])) as run, mock.patch("builtins.print"):
            self.assertEqual(compare_declined.main(["--capabilities", "", "--timeout", "5", "engine", "--flag"]), 0)
        run.assert_called_once_with(["engine", "--flag"], capabilities=[], timeout=5.0)


class SuiteList(unittest.TestCase):
    def test_every_listed_shape_is_described(self):
        self.assertLessEqual({shape for _, _, shape in declined.rows()}, {shape.name for shape in declined.SHAPES})

    def test_the_committed_shapes_are_current(self):
        self.assertEqual((declined.ROOT / declined.SHAPES_TSV).read_text(encoding="utf-8"), declined.render_shapes())

    def test_the_request_url_names_the_issue_form_in_the_tree(self):
        form = declined.REQUEST_URL.split("template=")[1]
        self.assertTrue((declined.ROOT / ".github" / "ISSUE_TEMPLATE" / form).is_file())

    def test_the_committed_list_is_current(self):
        self.assertEqual((declined.ROOT / declined.TSV).read_text(encoding="utf-8"), declined.render(declined.rows()))


class Compare(unittest.TestCase):
    EXPECTED = {"r": "insert-many"}

    def problems(self, output):
        return compare_declined.compare("c", self.EXPECTED, output)

    def test_a_warning_or_an_error_passes(self):
        for severity in ("warning", "error"):
            self.assertEqual(self.problems(f"r\t{severity}\tinsert-many\tsplit it; {declined.REQUEST_URL}\n"), [])

    def test_a_rule_reported_twice_is_a_problem(self):
        line = f"r\twarning\tinsert-many\tsplit it; {declined.REQUEST_URL}\n"
        self.assertEqual(self.problems(line + line), ["c: r is reported on more than one line"])

    def test_each_difference_is_reported(self):
        url = declined.REQUEST_URL
        good = f"r\twarning\tinsert-many\tsplit it; {url}\n"
        for output, words in (("", "is not reported"), (good + "q\twarning\tinsert-many\tx\n", "not a declined rule"),
                              (good.replace("warning", "info"), "severity"), (good.replace("insert-many", "other"), "shape"),
                              (good.replace("split it; ", ""), "no alternative"), (good.replace(url, ""), "request URL"),
                              (good + "junk\n", "columns")):
            with self.subTest(words):
                self.assertTrue(any(words in p for p in self.problems(output)), self.problems(output))


if __name__ == "__main__":
    unittest.main()
