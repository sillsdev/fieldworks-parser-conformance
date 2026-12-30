"""Unit tests for scripts/check_editor_shapes.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import unittest
import xml.etree.ElementTree as ET

import check_editor_shapes


def parse(body: str) -> ET.Element:
    return ET.fromstring(f"<HermitCrabInput>{body}</HermitCrabInput>")


class EditorShapesTests(unittest.TestCase):
    def test_single_column_suffix_with_quantifier_passes(self):
        # Plain suffix folded from Lexicon Edit PhEnvironment (allomorph-list-density shape).
        root = parse(
            """
            <FeatureNaturalClass id="ncV"><Name>V</Name><FeatureValue feature="voc" symbolValues="plus"/></FeatureNaturalClass>
            <MorphologicalRule id="rPl">
              <MorphologicalSubrules>
                <MorphologicalSubrule id="rPl_0">
                  <MorphologicalInput>
                    <PhoneticSequence id="stem">
                      <OptionalSegmentSequence min="0" max="1"><Segment segment="cA"/></OptionalSegmentSequence>
                      <SimpleContext naturalClass="ncV"/>
                    </PhoneticSequence>
                  </MorphologicalInput>
                  <MorphologicalOutput>
                    <CopyFromInput index="stem"/>
                    <InsertSegments><PhoneticShape>s</PhoneticShape></InsertSegments>
                  </MorphologicalOutput>
                </MorphologicalSubrule>
              </MorphologicalSubrules>
            </MorphologicalRule>
            """
        )
        self.assertEqual(check_editor_shapes.grammar_problems(root, "case/sfx"), [])

    def test_plain_two_column_infix_passes(self):
        # Plain 2-column infix folded from PhEnvironment (HCLoader.cs:1574-1598).
        root = parse(
            """
            <SegmentNaturalClass id="ncAll"><Name>All</Name><Segment segment="cA"/><Segment segment="cB"/></SegmentNaturalClass>
            <MorphologicalRule id="mrInf">
              <MorphologicalSubrules>
                <MorphologicalSubrule id="subInf">
                  <MorphologicalInput>
                    <PhoneticSequence id="left">
                      <OptionalSegmentSequence min="0" max="-1"><SimpleContext naturalClass="ncAll"/></OptionalSegmentSequence>
                      <Segment segment="cA"/>
                    </PhoneticSequence>
                    <PhoneticSequence id="right">
                      <OptionalSegmentSequence min="0" max="-1"><SimpleContext naturalClass="ncAll"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                  </MorphologicalInput>
                  <MorphologicalOutput>
                    <CopyFromInput index="left"/>
                    <InsertSegments><PhoneticShape>um</PhoneticShape></InsertSegments>
                    <CopyFromInput index="right"/>
                  </MorphologicalOutput>
                </MorphologicalSubrule>
              </MorphologicalSubrules>
            </MorphologicalRule>
            """
        )
        self.assertEqual(check_editor_shapes.grammar_problems(root, "case/inf"), [])

    def test_multi_column_featureless_any_wildcard_passes(self):
        root = parse(
            """
            <FeatureNaturalClass id="ncAny"><Name>Any</Name></FeatureNaturalClass>
            <FeatureNaturalClass id="ncAnyCell">
              <Name>AnyCell</Name>
              <FeatureValue feature="cell" symbolValues="cell_a"/>
              <FeatureValue feature="outercell" symbolValues="outer_b"/>
            </FeatureNaturalClass>
            <MorphologicalRule id="mrRed">
              <MorphologicalSubrules>
                <MorphologicalSubrule id="subRed">
                  <MorphologicalInput>
                    <PhoneticSequence id="head"><Segment segment="cA"/></PhoneticSequence>
                    <PhoneticSequence id="mid">
                      <OptionalSegmentSequence min="0" max="-1"><SimpleContext naturalClass="ncAny"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                    <PhoneticSequence id="tail">
                      <OptionalSegmentSequence min="1" max="-1"><SimpleContext naturalClass="ncAnyCell"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                  </MorphologicalInput>
                  <MorphologicalOutput>
                    <CopyFromInput index="head"/>
                    <CopyFromInput index="head"/>
                    <CopyFromInput index="mid"/>
                    <CopyFromInput index="tail"/>
                  </MorphologicalOutput>
                </MorphologicalSubrule>
              </MorphologicalSubrules>
            </MorphologicalRule>
            """
        )
        self.assertEqual(check_editor_shapes.grammar_problems(root, "case/red"), [])

    def test_multi_column_optional_segment_fails(self):
        # affix-optional-parts-late-mismatch / truncate-morphotactic-copy-u shape.
        root = parse(
            """
            <MorphologicalRule id="ruleSfx">
              <MorphologicalSubrules>
                <MorphologicalSubrule id="subTi">
                  <MorphologicalInput>
                    <PhoneticSequence id="pA">
                      <OptionalSegmentSequence min="0" max="1"><Segment segment="ca"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                    <PhoneticSequence id="pStem">
                      <Segment segment="cb"/>
                    </PhoneticSequence>
                  </MorphologicalInput>
                  <MorphologicalOutput>
                    <CopyFromInput index="pA"/>
                    <CopyFromInput index="pStem"/>
                  </MorphologicalOutput>
                </MorphologicalSubrule>
              </MorphologicalSubrules>
            </MorphologicalRule>
            """
        )
        problems = check_editor_shapes.grammar_problems(root, "edge-cases/bad-opt")
        self.assertEqual(len(problems), 1)
        for needle in ("edge-cases/bad-opt", "ruleSfx", "subTi", "pA", "AffixRuleFormulaControl.cs:115-124"):
            self.assertIn(needle, problems[0])

    def test_multi_column_bounded_any_quantifier_fails(self):
        # nullable-copy-partition-ltr / -rtl shape: (0, 2) on featureless any.
        root = parse(
            """
            <FeatureNaturalClass id="ncAny"><Name>Any</Name></FeatureNaturalClass>
            <MorphologicalRule id="suffix_accept">
              <MorphologicalSubrules>
                <MorphologicalSubrule id="s1_accept">
                  <MorphologicalInput>
                    <PhoneticSequence id="part0">
                      <OptionalSegmentSequence min="0" max="2"><SimpleContext naturalClass="ncAny"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                    <PhoneticSequence id="part1">
                      <OptionalSegmentSequence min="0" max="2"><SimpleContext naturalClass="ncAny"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                  </MorphologicalInput>
                  <MorphologicalOutput>
                    <CopyFromInput index="part0"/>
                    <CopyFromInput index="part0"/>
                    <CopyFromInput index="part1"/>
                  </MorphologicalOutput>
                </MorphologicalSubrule>
              </MorphologicalSubrules>
            </MorphologicalRule>
            """
        )
        problems = check_editor_shapes.grammar_problems(root, "edge-cases/bad-bound")
        self.assertEqual(len(problems), 2)
        self.assertIn("part0", problems[0])
        self.assertIn("part1", problems[1])

    def test_multi_column_segment_class_or_featured_class_fails(self):
        # convergent-deletion-optional-reduplication cell copy / pair shape.
        root = parse(
            """
            <SegmentNaturalClass id="ncT"><Name>T</Name><Segment segment="t"/></SegmentNaturalClass>
            <FeatureNaturalClass id="ncV"><Name>V</Name><FeatureValue feature="fCons" symbolValues="minus"/></FeatureNaturalClass>
            <MorphologicalRule id="aff_copy">
              <MorphologicalSubrules>
                <MorphologicalSubrule id="aff_s">
                  <MorphologicalInput>
                    <PhoneticSequence id="x"><Segment segment="a"/></PhoneticSequence>
                    <PhoneticSequence id="y">
                      <OptionalSegmentSequence min="1" max="-1"><SimpleContext naturalClass="ncT"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                    <PhoneticSequence id="z">
                      <OptionalSegmentSequence min="1" max="-1"><SimpleContext naturalClass="ncV"/></OptionalSegmentSequence>
                    </PhoneticSequence>
                  </MorphologicalInput>
                  <MorphologicalOutput>
                    <CopyFromInput index="x"/>
                    <CopyFromInput index="x"/>
                    <CopyFromInput index="y"/>
                    <CopyFromInput index="z"/>
                  </MorphologicalOutput>
                </MorphologicalSubrule>
              </MorphologicalSubrules>
            </MorphologicalRule>
            """
        )
        problems = check_editor_shapes.grammar_problems(root, "edge-cases/bad-cls")
        self.assertEqual(len(problems), 2)
        self.assertIn("y", problems[0])
        self.assertIn("z", problems[1])

    def test_metathesis_normal_order_passes(self):
        root = parse(
            """
            <MetathesisRule id="prule1" leftSwitch="prule1_r" rightSwitch="prule1_l">
              <Name>normal</Name>
              <StructuralDescription>
                <PhoneticTemplate>
                  <PhoneticSequence>
                    <Segment id="prule1_leftEnv" segment="char4"/>
                    <Segment id="prule1_l" segment="char3"/>
                    <Segment id="prule1_r" segment="char2"/>
                  </PhoneticSequence>
                </PhoneticTemplate>
              </StructuralDescription>
            </MetathesisRule>
            """
        )
        self.assertEqual(check_editor_shapes.grammar_problems(root, "case/meta-ok"), [])

    def test_metathesis_inverted_order_fails(self):
        root = parse(
            """
            <MetathesisRule id="prule1" leftSwitch="prule1_l" rightSwitch="prule1_r">
              <Name>inverted</Name>
              <StructuralDescription>
                <PhoneticTemplate>
                  <PhoneticSequence>
                    <Segment id="prule1_leftEnv" segment="char4"/>
                    <Segment id="prule1_l" segment="char3"/>
                    <Segment id="prule1_r" segment="char2"/>
                  </PhoneticSequence>
                </PhoneticTemplate>
              </StructuralDescription>
            </MetathesisRule>
            """
        )
        problems = check_editor_shapes.grammar_problems(root, "edge-cases/meta-inv")
        self.assertEqual(len(problems), 1)
        for needle in ("edge-cases/meta-inv", "prule1", "prule1_l", "prule1_r", "MetaRuleFormulaControl.cs:212-222"):
            self.assertIn(needle, problems[0])

    def test_real_suite_passes(self):
        self.assertEqual(check_editor_shapes.main(), 0)


if __name__ == "__main__":
    unittest.main()
