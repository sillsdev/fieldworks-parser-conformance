import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import compare_declined
import declined

def seg(name: str) -> str:
    return f'<Segment segment="{name}"/>'


def nc(name: str, *alphas) -> str:
    if not alphas:
        return f'<SimpleContext naturalClass="{name}"/>'
    items = "".join(f'<AlphaVariable variableFeature="{vf}" polarity="{pol}"/>' for vf, pol in alphas)
    return f'<SimpleContext naturalClass="{name}"><AlphaVariables>{items}</AlphaVariables></SimpleContext>'


SEG = seg("d")
NC = nc("nc")
BDRY = '<BoundaryMarker boundary="plus"/>'


def grammar(body: str, stratum_rules: str = "r m a", stratum_attrs: str = "",
            features: str = "", extra_segs: str = "", classes: str = "") -> ET.Element:
    default_segs = "".join(
        f"<SegmentDefinition id='{s}'><Representations><Representation>{s}</Representation></Representations></SegmentDefinition>"
        for s in ("d", "ch", "a", "b", "c", "e", "i", "p")
    )
    table = (f"<CharacterDefinitionTable id='t'><SegmentDefinitions>{default_segs}{extra_segs}</SegmentDefinitions>"
             "<BoundaryDefinitions><BoundaryDefinition id='plus'><Representations><Representation>+</Representation>"
             "</Representations></BoundaryDefinition></BoundaryDefinitions></CharacterDefinitionTable>")
    feat_xml = f"<PhonologicalFeatureSystem>{features}</PhonologicalFeatureSystem>" if features else ""
    nc_xml = f"<NaturalClasses>{classes}</NaturalClasses>" if classes else ""
    return ET.fromstring(f"<HermitCrabInput>{feat_xml}{table}{nc_xml}"
                         f"<Stratum {stratum_attrs} phonologicalRules='{stratum_rules}'/>{body}</HermitCrabInput>")


def rule(before: str, *after: str, tag="PhonologicalRule", attrs="", sub_attrs="", var_feats="") -> str:
    inside = f"<PhoneticSequence>{before}</PhoneticSequence>" if before else ""
    subrules = "".join(f"<PhonologicalSubrule {sub_attrs}><PhoneticOutput><PhoneticSequence>{a}</PhoneticSequence></PhoneticOutput>"
                       "</PhonologicalSubrule>" for a in after)
    vf_xml = f"<VariableFeatures>{var_feats}</VariableFeatures>" if var_feats else ""
    return f"<{tag} id='r' {attrs}>{vf_xml}<PhoneticInput>{inside}</PhoneticInput><PhonologicalSubrules>{subrules}</PhonologicalSubrules></{tag}>"


def found(*args, stratum_attrs="", features="", extra_segs="", classes="", **kwargs) -> list:
    return declined.rule_shapes(grammar(rule(*args, **kwargs), stratum_attrs=stratum_attrs,
                                        features=features, extra_segs=extra_segs, classes=classes))


class Detection(unittest.TestCase):
    DECLINED = [("r", "insert-many")]
    OVERLAP = [("r", "change-many-overlap")]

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
        cases = {"non-overlapping change of two sounds": (seg("a") + seg("b"), seg("c") + seg("d")),
                 "iterative input-only overlap LTR": (seg("a") + seg("a"), seg("d") + seg("b")),
                 "merge of two into one": (seg("a") + seg("i"), seg("e")),
                 "merge of three into two non-overlapping": (seg("a") + seg("b") + seg("c"), seg("d") + seg("e")),
                 "deleting two sounds": (SEG + SEG, ""),
                 "one sound into two": (seg("a"), seg("b") + seg("b")),
                 "insertion beside a boundary input": (BDRY, SEG + SEG)}
        for name, (before, after) in cases.items():
            with self.subTest(name):
                self.assertEqual(found(before, after), [])

    def test_change_many_overlap_segment_rules(self):
        cases = {
            "bb > pp (LTR)": (seg("b") + seg("b"), seg("p") + seg("p"), ""),
            "ab > dd (LTR)": (seg("a") + seg("b"), seg("d") + seg("d"), ""),
            "aa > db (simultaneous input overlap)": (seg("a") + seg("a"), seg("d") + seg("b"), "multipleApplicationOrder='simultaneous'"),
            "bb > pp (RTL)": (seg("b") + seg("b"), seg("p") + seg("p"), "multipleApplicationOrder='rightToLeftIterative'"),
            "abc > cbc (shift k=2 overlap)": (
                seg("a") + seg("b") + seg("c"), seg("c") + seg("b") + seg("c"), ""
            ),
            "Segments element overlap": (
                "<Segments><PhoneticShape>bb</PhoneticShape></Segments>",
                "<Segments><PhoneticShape>pp</PhoneticShape></Segments>",
                "",
            ),
        }
        for name, (before, after, attrs) in cases.items():
            with self.subTest(name):
                self.assertEqual(found(before, after, attrs=attrs), self.OVERLAP)
        # Simultaneous rule with non-overlapping input and non-overlapping output is NOT declined
        self.assertEqual(found(seg("a") + seg("b"), seg("c") + seg("d"), attrs="multipleApplicationOrder='simultaneous'"), [])
        # Iterative RTL input-only overlap is NOT declined
        self.assertEqual(found(seg("a") + seg("a"), seg("d") + seg("b"), attrs="multipleApplicationOrder='rightToLeftIterative'"), [])
        # Non-overlapping Segments element is NOT declined
        self.assertEqual(found("<Segments><PhoneticShape>ab</PhoneticShape></Segments>",
                               "<Segments><PhoneticShape>cd</PhoneticShape></Segments>"), [])
        # Multiple overlapping subrules list the rule once
        self.assertEqual(found(seg("a") + seg("b"), seg("d") + seg("d"), seg("p") + seg("p")), self.OVERLAP)

    def test_change_many_overlap_natural_classes(self):
        features = ("<SymbolicFeature id='fVoi'><Symbols><Symbol id='vP'>+</Symbol><Symbol id='vM'>-</Symbol></Symbols></SymbolicFeature>"
                    "<SymbolicFeature id='fNas'><Symbols><Symbol id='nP'>+</Symbol><Symbol id='nM'>-</Symbol></Symbols></SymbolicFeature>")
        extra = (
            "<SegmentDefinition id='sp'><Representations><Representation>P</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vM'/><FeatureValue feature='fNas' symbolValues='nM'/></SegmentDefinition>"
            "<SegmentDefinition id='sb'><Representations><Representation>B</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vP'/><FeatureValue feature='fNas' symbolValues='nM'/></SegmentDefinition>"
            "<SegmentDefinition id='sm'><Representations><Representation>M</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vP'/><FeatureValue feature='fNas' symbolValues='nP'/></SegmentDefinition>"
        )
        classes = (
            "<FeatureNaturalClass id='ncVoi'><Name>voi</Name><FeatureValue feature='fVoi' symbolValues='vP'/></FeatureNaturalClass>"
            "<FeatureNaturalClass id='ncNas'><Name>nas</Name><FeatureValue feature='fNas' symbolValues='nP'/></FeatureNaturalClass>"
            "<FeatureNaturalClass id='ncVl'><Name>vl</Name><FeatureValue feature='fVoi' symbolValues='vM'/></FeatureNaturalClass>"
            "<SegmentNaturalClass id='ncSB'><Name>sb</Name><Segment segment='sb'/></SegmentNaturalClass>"
            "<SegmentNaturalClass id='ncSM'><Name>sm</Name><Segment segment='sm'/></SegmentNaturalClass>"
        )
        # Feature classes overlapping on sm (+voi, +nas)
        self.assertEqual(found(nc("ncVl") + nc("ncVl"), nc("ncVoi") + nc("ncNas"),
                               features=features, extra_segs=extra, classes=classes), self.OVERLAP)
        # Disjoint feature classes (+voi vs -voi)
        self.assertEqual(found(nc("ncSB") + nc("ncSM"), nc("ncVoi") + nc("ncVl"),
                               features=features, extra_segs=extra, classes=classes), [])
        # Segment natural class overlap vs disjoint
        self.assertEqual(found(nc("ncVl") + nc("ncVl"), nc("ncSB") + nc("ncSB"),
                               features=features, extra_segs=extra, classes=classes), self.OVERLAP)
        self.assertEqual(found(nc("ncVl") + nc("ncVl"), nc("ncSB") + nc("ncSM"),
                               features=features, extra_segs=extra, classes=classes), [])

    def test_change_many_overlap_alpha_variables(self):
        features = (
            "<SymbolicFeature id='fVoi'><Symbols><Symbol id='vP'>+</Symbol><Symbol id='vM'>-</Symbol></Symbols></SymbolicFeature>"
            "<SymbolicFeature id='fLab'><Symbols><Symbol id='lP'>+</Symbol><Symbol id='lM'>-</Symbol></Symbols></SymbolicFeature>"
        )
        extra = (
            "<SegmentDefinition id='sp'><Representations><Representation>P</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vM'/><FeatureValue feature='fLab' symbolValues='lM'/></SegmentDefinition>"
            "<SegmentDefinition id='sb'><Representations><Representation>B</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vP'/><FeatureValue feature='fLab' symbolValues='lP'/></SegmentDefinition>"
        )
        classes = (
            "<SegmentNaturalClass id='ncPB'><Name>pb</Name><Segment segment='sp'/><Segment segment='sb'/></SegmentNaturalClass>"
            "<SegmentNaturalClass id='ncB'><Name>b</Name><Segment segment='sb'/></SegmentNaturalClass>"
        )
        vf = "<VariableFeature id='vVoi' name='α' phonologicalFeature='fVoi'/>"
        # {P,B}+α {P,B}-α: app1 with α=+ gives BP, app2 with α=- gives PB -> overlaps on P (and B)
        self.assertEqual(found(nc("ncPB") + nc("ncPB"), nc("ncPB", ("vVoi", "plus")) + nc("ncPB", ("vVoi", "minus")),
                               features=features, extra_segs=extra, classes=classes, var_feats=vf), self.OVERLAP)
        # {B}+α {P,B}-α: fLab=+ keeps slot0 restricted to B after α overrides fVoi, forcing α=+ and output BP (no overlap)
        self.assertEqual(found(nc("ncPB") + nc("ncPB"), nc("ncB", ("vVoi", "plus")) + nc("ncPB", ("vVoi", "minus")),
                               features=features, extra_segs=extra, classes=classes, var_feats=vf), [])

    def test_merge_overlap(self):
        sim, ltr = "multipleApplicationOrder='simultaneous'", "multipleApplicationOrder='leftToRightIterative'"
        features = "<SymbolicFeature id='fVoi'><Symbols><Symbol id='vP'>+</Symbol></Symbols></SymbolicFeature>"
        classes = ("<SegmentNaturalClass id='ncAE'><Name>ae</Name><Segment segment='a'/><Segment segment='e'/></SegmentNaturalClass>"
                   "<SegmentNaturalClass id='ncEI'><Name>ei</Name><Segment segment='e'/><Segment segment='i'/></SegmentNaturalClass>")
        aa = seg("a") + seg("a")
        declined_rule = [("r", "merge-overlap")]
        self.assertEqual(found(aa, SEG, attrs=sim), declined_rule)
        self.assertEqual(found(aa + seg("a"), SEG, attrs=sim), declined_rule)
        self.assertEqual(found(aa, BDRY + SEG, attrs=sim), declined_rule)
        self.assertEqual(found(nc("ncAE") + nc("ncEI"), SEG, attrs=sim, features=features, classes=classes), declined_rule)
        self.assertEqual(found(aa, SEG, attrs=ltr), [])
        self.assertEqual(found(aa, SEG), [])
        self.assertEqual(found(seg("a") + seg("i"), seg("e"), attrs=sim), [])
        self.assertEqual(found(aa, "", attrs=sim), [])
        self.assertEqual(found(aa, seg("d") + seg("b"), attrs=sim), self.OVERLAP)

    def test_optional_groups_are_not_counted(self):
        self.assertEqual(found("", f"<OptionalSegmentSequence>{SEG}{SEG}</OptionalSegmentSequence>"), [])

    def test_metathesis_and_affixes_are_not_listed(self):
        body = ("<MetathesisRule id='m'/><MorphologicalRule id='a'><MorphologicalOutput><InsertSegments><PhoneticShape>dddd"
                "</PhoneticShape></InsertSegments></MorphologicalOutput></MorphologicalRule>")
        self.assertEqual(declined.rule_shapes(grammar(body)), [])

    def test_a_rule_no_stratum_names_is_not_listed(self):
        self.assertEqual(declined.rule_shapes(grammar(rule("", SEG + SEG), stratum_rules="other")), [])

    def test_a_rule_only_on_an_inactive_stratum_is_not_listed(self):
        self.assertEqual(found("", SEG + SEG, stratum_attrs="isActive='no'"), [])
        self.assertEqual(found(seg("b") + seg("b"), seg("p") + seg("p"), stratum_attrs="isActive='no'"), [])

    def test_inactive_rules_and_subrules_are_not_listed(self):
        self.assertEqual(found("", SEG + SEG, attrs="isActive='no'"), [])
        self.assertEqual(found("", SEG + SEG, sub_attrs="isActive='no'"), [])
        self.assertEqual(found(seg("b") + seg("b"), seg("p") + seg("p"), attrs="isActive='no'"), [])
        self.assertEqual(found(seg("b") + seg("b"), seg("p") + seg("p"), sub_attrs="isActive='no'"), [])

    def test_segment_natural_class_uses_feature_struct_union(self):
        features = (
            "<SymbolicFeature id='fVoi'><Symbols><Symbol id='vP'>+</Symbol><Symbol id='vM'>-</Symbol></Symbols></SymbolicFeature>"
            "<SymbolicFeature id='fPlace'><Symbols><Symbol id='lab'>L</Symbol><Symbol id='cor'>C</Symbol></Symbols></SymbolicFeature>"
        )
        extra = (
            "<SegmentDefinition id='sp'><Representations><Representation>P</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vM'/><FeatureValue feature='fPlace' symbolValues='lab'/></SegmentDefinition>"
            "<SegmentDefinition id='sb'><Representations><Representation>B</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vP'/><FeatureValue feature='fPlace' symbolValues='lab'/></SegmentDefinition>"
            "<SegmentDefinition id='st'><Representations><Representation>T</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vM'/><FeatureValue feature='fPlace' symbolValues='cor'/></SegmentDefinition>"
            "<SegmentDefinition id='sd'><Representations><Representation>D</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vP'/><FeatureValue feature='fPlace' symbolValues='cor'/></SegmentDefinition>"
        )
        # Union of {sp (-voi, lab), sd (+voi, cor)} is empty (matches every segment including unlisted st, sb).
        classes = (
            "<SegmentNaturalClass id='ncPD'><Name>pd</Name><Segment segment='sp'/><Segment segment='sd'/></SegmentNaturalClass>"
            "<SegmentNaturalClass id='ncT'><Name>t</Name><Segment segment='st'/></SegmentNaturalClass>"
        )
        self.assertEqual(found(seg("a") + seg("b"), nc("ncPD") + nc("ncT"),
                               features=features, extra_segs=extra, classes=classes), self.OVERLAP)

    def test_segment_natural_class_without_features_matches_only_its_members(self):
        classes = ("<SegmentNaturalClass id='ncAE'><Name>ae</Name><Segment segment='a'/><Segment segment='e'/></SegmentNaturalClass>"
                   "<SegmentNaturalClass id='ncEI'><Name>ei</Name><Segment segment='e'/><Segment segment='i'/></SegmentNaturalClass>"
                   "<SegmentNaturalClass id='ncBP'><Name>bp</Name><Segment segment='b'/><Segment segment='p'/></SegmentNaturalClass>"
                   "<FeatureNaturalClass id='ncAny'><Name>any</Name></FeatureNaturalClass>")
        ab = seg("a") + seg("b")
        self.assertEqual(found(ab, nc("ncAE") + nc("ncBP"), classes=classes), [])
        self.assertEqual(found(ab, nc("ncAE") + nc("ncEI"), classes=classes), self.OVERLAP)
        self.assertEqual(found(ab, nc("ncAny") + nc("ncBP"), classes=classes), self.OVERLAP)
        # With a feature system, segments that have no values still match every class, listed or not.
        features = "<SymbolicFeature id='fVoi'><Symbols><Symbol id='vP'>+</Symbol></Symbols></SymbolicFeature>"
        self.assertEqual(found(ab, nc("ncAE") + nc("ncBP"), features=features, classes=classes), self.OVERLAP)
        # An inactive feature is not loaded, so it does not count.
        inactive = features.replace("id='fVoi'", "id='fVoi' isActive='no'")
        self.assertEqual(found(ab, nc("ncAE") + nc("ncBP"), features=inactive, classes=classes), [])

    def test_alpha_variable_overrides_class_feature_pc_pattern(self):
        features = (
            "<SymbolicFeature id='fBack'><Symbols><Symbol id='bkM'>-</Symbol><Symbol id='bkP'>+</Symbol></Symbols></SymbolicFeature>"
            "<SymbolicFeature id='fRound'><Symbols><Symbol id='rdM'>-</Symbol><Symbol id='rdP'>+</Symbol></Symbols></SymbolicFeature>"
        )
        extra = (
            "<SegmentDefinition id='cI'><Representations><Representation>I</Representation></Representations>"
            "<FeatureValue feature='fBack' symbolValues='bkM'/><FeatureValue feature='fRound' symbolValues='rdM'/></SegmentDefinition>"
            "<SegmentDefinition id='cY'><Representations><Representation>Y</Representation></Representations>"
            "<FeatureValue feature='fBack' symbolValues='bkM'/><FeatureValue feature='fRound' symbolValues='rdP'/></SegmentDefinition>"
            "<SegmentDefinition id='cA'><Representations><Representation>A</Representation></Representations>"
            "<FeatureValue feature='fBack' symbolValues='bkP'/><FeatureValue feature='fRound' symbolValues='rdM'/></SegmentDefinition>"
            "<SegmentDefinition id='cU'><Representations><Representation>U</Representation></Representations>"
            "<FeatureValue feature='fBack' symbolValues='bkP'/><FeatureValue feature='fRound' symbolValues='rdP'/></SegmentDefinition>"
        )
        # ncV lists only {cI, cA} (-round); alpha on fRound overrides that restriction so cY, cU match too.
        classes = "<SegmentNaturalClass id='ncV'><Name>v</Name><Segment segment='cI'/><Segment segment='cA'/></SegmentNaturalClass>"
        vf = ("<VariableFeature id='vB' name='α' phonologicalFeature='fBack'/>"
              "<VariableFeature id='vR' name='β' phonologicalFeature='fRound'/>")
        self.assertEqual(found(
            nc("ncV", ("vB", "plus")) + nc("ncV", ("vR", "plus")),
            nc("ncV", ("vB", "minus")) + nc("ncV", ("vR", "minus")),
            features=features, extra_segs=extra, classes=classes, var_feats=vf,
        ), self.OVERLAP)

    def test_joint_input_output_alpha_binding_rejects_impossible_overlap(self):
        features = (
            "<SymbolicFeature id='fVoi'><Symbols><Symbol id='vP'>+</Symbol><Symbol id='vM'>-</Symbol></Symbols></SymbolicFeature>"
            "<SymbolicFeature id='fLab'><Symbols><Symbol id='lP'>+</Symbol><Symbol id='lM'>-</Symbol></Symbols></SymbolicFeature>"
        )
        extra = (
            "<SegmentDefinition id='sp'><Representations><Representation>P</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vM'/><FeatureValue feature='fLab' symbolValues='lP'/></SegmentDefinition>"
            "<SegmentDefinition id='sb'><Representations><Representation>B</Representation></Representations>"
            "<FeatureValue feature='fVoi' symbolValues='vP'/><FeatureValue feature='fLab' symbolValues='lM'/></SegmentDefinition>"
        )
        # ncLabP keeps fLab=+ when α overrides fVoi, so input slot 0 still allows only sp (fVoi=-), pinning α=-.
        classes = (
            "<SegmentNaturalClass id='ncLabP'><Name>labP</Name><Segment segment='sp'/></SegmentNaturalClass>"
            "<SegmentNaturalClass id='ncPB'><Name>pb</Name><Segment segment='sp'/><Segment segment='sb'/></SegmentNaturalClass>"
        )
        vf = "<VariableFeature id='vV' name='α' phonologicalFeature='fVoi'/>"
        # With α=- pinned by input, output (+α, -α) is forced to (sp, sb) and cannot overlap itself.
        self.assertEqual(found(
            nc("ncLabP", ("vV", "plus")) + nc("ncPB"),
            nc("ncPB", ("vV", "plus")) + nc("ncPB", ("vV", "minus")),
            features=features, extra_segs=extra, classes=classes, var_feats=vf,
        ), [])

    def test_inactive_segment_definition_skipped_in_spellings(self):
        root = ET.fromstring(
            "<HermitCrabInput><CharacterDefinitionTable id='t'><SegmentDefinitions>"
            "<SegmentDefinition id='s1'><Representations><Representation>ab</Representation></Representations></SegmentDefinition>"
            "<SegmentDefinition id='s2' isActive='no'><Representations><Representation>cd</Representation></Representations></SegmentDefinition>"
            "</SegmentDefinitions></CharacterDefinitionTable></HermitCrabInput>"
        )
        self.assertEqual(declined._segment_spellings(root), {"t": ["ab"]})

    def test_segments_without_table_uses_stratum_table(self):
        root = ET.fromstring(
            "<HermitCrabInput>"
            "<CharacterDefinitionTable id='t1'><SegmentDefinitions>"
            "<SegmentDefinition id='sa'><Representations><Representation>a</Representation></Representations></SegmentDefinition>"
            "<SegmentDefinition id='sb'><Representations><Representation>b</Representation></Representations></SegmentDefinition>"
            "</SegmentDefinitions></CharacterDefinitionTable>"
            "<CharacterDefinitionTable id='t2'><SegmentDefinitions>"
            "<SegmentDefinition id='sab'><Representations><Representation>ab</Representation></Representations></SegmentDefinition>"
            "</SegmentDefinitions></CharacterDefinitionTable>"
            "<Stratum characterDefinitionTable='t1' phonologicalRules='r'/>"
            "<PhonologicalRule id='r'><PhoneticInput/><PhonologicalSubrules>"
            "<PhonologicalSubrule><PhoneticOutput><PhoneticSequence>"
            "<Segments><PhoneticShape>ab</PhoneticShape></Segments>"
            "</PhoneticSequence></PhoneticOutput></PhonologicalSubrule>"
            "</PhonologicalSubrules></PhonologicalRule>"
            "</HermitCrabInput>"
        )
        # Under t1, 'ab' is two sounds (a + b), not one sound ('ab' from t2).
        self.assertEqual(declined.rule_shapes(root), [("r", "insert-many")])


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

    def test_the_command_line_strips_a_leading_double_dash(self):
        with mock.patch.object(compare_declined, "run", return_value=([], [])) as run, mock.patch("builtins.print"):
            self.assertEqual(compare_declined.main(["--capabilities", "", "--", "engine", "--flag"]), 0)
        run.assert_called_once_with(["engine", "--flag"], capabilities=[], timeout=60)
        with mock.patch.object(compare_declined, "run") as run, mock.patch("builtins.print"):
            self.assertEqual(compare_declined.main(["--"]), 2)
        run.assert_not_called()

    def test_the_command_line_rejects_invalid_timeout(self):
        for bad in ("0", "-1", "nan", "inf"):
            with self.subTest(bad):
                with mock.patch.object(compare_declined, "run") as run, mock.patch("builtins.print"):
                    self.assertEqual(compare_declined.main(["--timeout", bad, "engine"]), 2)
                run.assert_not_called()
        with self.subTest("-inf"):
            with mock.patch.object(compare_declined, "run") as run, mock.patch("builtins.print"):
                self.assertEqual(compare_declined.main(["--timeout=-inf", "engine"]), 2)
            run.assert_not_called()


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
