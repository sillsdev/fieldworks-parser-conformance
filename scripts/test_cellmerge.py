"""Unit tests for scripts/cellmerge.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import yaml

import cellmerge as c

GRAMMAR = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE HermitCrabInput SYSTEM "HermitCrabInput.dtd">
<HermitCrabInput>
  <Language>
    <Name>L</Name>
    <PartsOfSpeech><PartOfSpeech id="posN"><Name>noun</Name></PartOfSpeech></PartsOfSpeech>
    <Strata><Stratum morphologicalRules="r1"/></Strata>
  </Language>
  <MorphologicalRuleDefinitions>
    <MorphologicalRule id="r1"><Name>r1</Name><MorphemeId>{mid}</MorphemeId></MorphologicalRule>
  </MorphologicalRuleDefinitions>
  <LexicalEntries>
    <LexicalEntry id="e1"><Allomorphs><Allomorph id="a1"><PhoneticShape>{ch}</PhoneticShape></Allomorph></Allomorphs>
      <MorphemeId>{ent}</MorphemeId></LexicalEntry>
  </LexicalEntries>
</HermitCrabInput>
"""


def write_member(suite, name, ch, mid, ent, words):
    d = os.path.join(suite, "edge-cases", name)
    os.makedirs(d)
    with open(os.path.join(d, "grammar.xml"), "w", encoding="utf-8") as f:
        f.write(GRAMMAR.format(ch=ch, mid=mid, ent=ent))
    with open(os.path.join(d, "words.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump({"language": "L", "words": words}, f)


def word(w, sig, rule="r1"):
    return {"word": w, "parses": [{"signature": sig, "rules": [rule]}]}


class CellMerge(unittest.TestCase):
    def merge(self, surv_words, surv_mid="m1", absorbed_mid="m1", absorbed_ent="s1"):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite, out = os.path.join(tmp, "suite"), os.path.join(tmp, "out")
        write_member(suite, "surv", "a", surv_mid, "s1", surv_words)
        write_member(suite, "abs", "a", absorbed_mid, absorbed_ent, [word("a", f"{absorbed_ent}+{absorbed_mid}|a")])
        c.main([suite, out, "L", "surv:one", "abs:two"])
        with open(os.path.join(out, "words.yaml"), encoding="utf-8") as f:
            words = yaml.safe_load(f)["words"]
        with open(os.path.join(out, "grammar.xml"), encoding="utf-8") as f:
            return words, f.read()

    def test_letter_pool_exhausted_says_so(self):
        old = c.LOWER_POOL
        c.LOWER_POOL = ""
        self.addCleanup(setattr, c, "LOWER_POOL", old)
        with self.assertRaises(SystemExit) as caught:
            self.merge([word("a", "s1+m1|a")])
        self.assertIn("out of lower-case letters at cell 2 of 2", str(caught.exception))
        self.assertNotIn("pop", str(caught.exception))

    def test_capacity_error_names_pool_size_and_ranges(self):
        old = c.UPPER_POOL
        c.UPPER_POOL = ""
        self.addCleanup(setattr, c, "UPPER_POOL", old)
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite, out = os.path.join(tmp, "suite"), os.path.join(tmp, "out")
        write_member(suite, "surv", "A", "m1", "s1", [word("A", "s1+m1|A")])
        write_member(suite, "abs", "A", "m1", "s1", [word("A", "s1+m1|A")])
        with self.assertRaises(SystemExit) as caught:
            c.main([suite, out, "L", "surv:one", "abs:two"])
        message = str(caught.exception)
        self.assertIn("out of upper-case letters at cell 2 of 2", message)
        self.assertIn(f"{len(c.LOWER_POOL)} lower-case and 0 upper-case", message)
        self.assertIn("Latin Extended-A", message)

    def test_pool_holds_distinct_letters_and_keeps_the_original_prefix(self):
        for pool in (c.LOWER_POOL, c.UPPER_POOL):
            self.assertEqual(len(pool), len(set(pool)))
            self.assertTrue(all(ch.isalpha() and len(ch) == 1 for ch in pool))
        self.assertFalse(set(c.LOWER_POOL) & set(c.UPPER_POOL))
        self.assertTrue(all(ch.islower() for ch in c.LOWER_POOL) and all(ch.isupper() for ch in c.UPPER_POOL))
        self.assertTrue(c.LOWER_POOL.startswith("bdfghjklmnopqrsvwxz" + "àáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿ" + "aceituy"))
        self.assertTrue(c.UPPER_POOL.startswith("HJKLMNPQRWXYZVUBDE"))
        self.assertGreaterEqual(len(c.LOWER_POOL), 200)
        self.assertGreaterEqual(len(c.UPPER_POOL), 200)
        self.assertIn("ā", c.LOWER_POOL)  # Latin Extended-A, beyond the old Latin-1/Greek/Cyrillic pool

    def test_survivor_signatures_unchanged(self):
        before = [word("a", "s1+m1|a")]
        words, xml = self.merge(before)
        self.assertEqual(words[0]["parses"], before[0]["parses"])
        self.assertIn("<MorphemeId>m1</MorphemeId>", xml)
        self.assertIn('id="r1"', xml)

    def test_absorbed_ids_suffixed(self):
        words, xml = self.merge([word("a", "s1+m1|a")])
        parse = words[1]["parses"][0]
        self.assertEqual(parse["signature"], "s1_two+m1_two|" + words[1]["word"])
        self.assertEqual(parse["rules"], ["r1_two"])
        self.assertIn('id="r1_two"', xml)

    def test_suffixed_id_avoids_survivor_id(self):
        words, _ = self.merge([word("a", "s1+m1_two|a")], surv_mid="m1_two")
        self.assertEqual(words[0]["parses"][0]["signature"], "s1+m1_two|a")
        absorbed_sig = words[1]["parses"][0]["signature"]
        self.assertNotIn("m1_two+", absorbed_sig)
        self.assertEqual(absorbed_sig.split("+")[1].split("|")[0], "m1_two_")

    def test_merging_an_already_merged_grammar_nests_ids_and_keeps_variants(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        variant = {"name": "reapps-one", "morpher": {"DelReapps": 1}}
        for name, ent in (("first", "s1"), ("second", "s2"), ("third", "s3")):
            write_member(suite, name, "a", "m1", ent, [word("a", f"{ent}+m1|a")])
            path = os.path.join(suite, "edge-cases", name, "words.yaml")
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            data["variants"] = [dict(variant, words=data["words"])]
            with open(path, "w", encoding="utf-8") as f:
                yaml.safe_dump(data, f)
        first = os.path.join(tmp, "first")
        c.main([suite, first, "L", "first:one", "second:two"])
        merged = os.path.join(suite, "edge-cases", "merged")
        shutil.copytree(first, merged)
        second = os.path.join(tmp, "second")
        c.main([suite, second, "L", "merged:outer", "third:three"])
        with open(os.path.join(second, "words.yaml"), encoding="utf-8") as f:
            data = yaml.safe_load(f)
        sigs = [w["parses"][0]["signature"].split("|")[0] for w in data["words"]]
        self.assertEqual(sigs[:2], ["s1+m1", "s2_two+m1_two"])  # the inner merge's words keep their parses
        self.assertEqual(sigs[2], "s3_three+m1_three")
        self.assertEqual(len(set(w["word"] for w in data["words"])), 3)
        # every variant holds every cell's words, in cell order, mapped like the default words
        self.assertEqual(len(data["variants"]), 1)
        self.assertEqual(data["variants"][0]["morpher"], {"DelReapps": 1})
        self.assertEqual([w["word"] for w in data["variants"][0]["words"]], [w["word"] for w in data["words"]])
        self.assertEqual([w["parses"] for w in data["variants"][0]["words"]], [w["parses"] for w in data["words"]])
        with open(os.path.join(second, "grammar.xml"), encoding="utf-8") as f:
            xml = f.read()
        ids = [i for i in re.findall(r'\bid="([^"]+)"', xml)]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn('id="r1_three"', xml)
        self.assertIn('id="r1_two"', xml)  # the inner merge's id, kept by the survivor

    def test_cells_with_different_variants_are_refused(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite, out = os.path.join(tmp, "suite"), os.path.join(tmp, "out")
        write_member(suite, "first", "a", "m1", "s1", [word("a", "s1+m1|a")])
        write_member(suite, "second", "a", "m1", "s2", [word("a", "s2+m1|a")])
        path = os.path.join(suite, "edge-cases", "second", "words.yaml")
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        data["variants"] = [{"name": "reapps-one", "morpher": {"DelReapps": 1}, "words": data["words"]}]
        with open(path, "w", encoding="utf-8") as f:
            yaml.safe_dump(data, f)
        with self.assertRaises(SystemExit) as caught:
            c.main([suite, out, "L", "first:one", "second:two"])
        self.assertIn("different variants", str(caught.exception))


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The parent of the wave-10 merge (PR #92): the members of wave 10 still exist as test cases there.
BEFORE_WAVE10 = "43a3324^1"
SURVIVOR = "spelling-coverage-compound-depth-prefix-zone"
ABSORBED = "spelling-coverage-compound-depth-asymmetric"
OTHER = "spelling-coverage-compound-depth-medial-suffix"


def history_suite(tmp):
    """The edge-cases tree at BEFORE_WAVE10, or None when git history lacks it (a shallow clone)."""
    try:
        tar = subprocess.run(["git", "-C", ROOT, "archive", BEFORE_WAVE10, "edge-cases"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", tmp], input=tar, check=True)
    except (subprocess.CalledProcessError, OSError):
        return None
    return tmp


def read_words(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)["words"]


class RealMembers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        if history_suite(self.tmp) is None:
            self.skipTest("git history before wave 10 is not available")
        self.suite = self.tmp

    def edge(self, name, *rest):
        return os.path.join(self.suite, "edge-cases", name, *rest)

    def test_dry_run_keeps_survivor_results_and_maps_absorbed(self):
        out = os.path.join(self.tmp, "out")
        c.main([self.suite, out, "X", f"{SURVIVOR}:prefix-zone", f"{ABSORBED}:asymmetric"])
        old, new = read_words(self.edge(SURVIVOR, "words.yaml")), read_words(os.path.join(out, "words.yaml"))
        self.assertGreater(len(new), len(old))
        self.assertEqual([w.get("parses") for w in old], [w.get("parses") for w in new[:len(old)]])
        self.assertTrue(all(w["note"].startswith("[cell asymmetric]") for w in new[len(old):]))

    def test_mpr_groups_merge_into_one(self):
        from lxml import etree
        out = os.path.join(self.tmp, "out")
        c.main([self.suite, out, "X", "spelling-coverage-compound-orders-pos:pos", "spelling-coverage-compound-orders:orders"])
        groups = list(etree.parse(os.path.join(out, "grammar.xml")).iter("MorphologicalPhonologicalRuleFeatureGroup"))
        self.assertEqual([g.find("Name").text for g in groups], ["exceptionFeatures"])

    def test_repeat_merge_into_same_survivor_has_no_collision(self):
        from lxml import etree
        first = os.path.join(self.tmp, "first")
        c.main([self.suite, first, "X", f"{SURVIVOR}:prefix-zone", f"{ABSORBED}:asymmetric"])
        os.makedirs(self.edge("merged"))
        for f in ("grammar.xml", "words.yaml"):
            shutil.copy(os.path.join(first, f), self.edge("merged", f))
        second = os.path.join(self.tmp, "second")
        c.main([self.suite, second, "X", "merged:one", f"{OTHER}:asymmetric"])
        ids = [e.get("id") for e in etree.parse(os.path.join(second, "grammar.xml")).iter() if e.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        old, new = read_words(self.edge("merged", "words.yaml")), read_words(os.path.join(second, "words.yaml"))
        self.assertEqual([w.get("parses") for w in old], [w.get("parses") for w in new[:len(old)]])


class Gaps(unittest.TestCase):
    """The cases the pruning review (fpc#74) found cellmerge unable to merge."""

    def merge_with(self, surv_lang, abs_lang, surv_words=None, abs_extra=None, surv_mor=None, abs_mor=None):
        """Merge two members whose <Language> carries the given extra children (placed after PartsOfSpeech)."""
        from lxml import etree
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite, out = os.path.join(tmp, "suite"), os.path.join(tmp, "out")
        write_member(suite, "surv", "a", "m1", "s1", [word("a", "s1+m1|a")])
        write_member(suite, "abs", "a", "m1", "s1", [word("a", "s1+m1|a")])
        for name, extra in (("surv", surv_lang), ("abs", abs_lang)):
            path = os.path.join(suite, "edge-cases", name, "grammar.xml")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if extra.startswith("<CharacterDefinitionTable"):  # DTD position: after the features, before Strata
                text = text.replace("<Strata>", extra + "<Strata>", 1)
            else:
                text = text.replace("</PartsOfSpeech>", "</PartsOfSpeech>" + extra, 1)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        c.main([suite, out, "L", "surv:one", "abs:two"])
        return etree.parse(os.path.join(out, "grammar.xml")).getroot()

    def test_head_features_of_the_absorbed_cell_join_the_survivors_with_suffixed_ids(self):
        hf = ('<HeadFeatures><SymbolicFeature id="fNum"><Name>num</Name><Symbols><Symbol id="sSg">sg</Symbol></Symbols>'
              '</SymbolicFeature></HeadFeatures>')
        root = self.merge_with(hf, hf)
        feats = root.findall("Language/HeadFeatures/SymbolicFeature")
        self.assertEqual([f.get("id") for f in feats], ["fNum", "fNum_two"])
        self.assertEqual([f.find("Name").text for f in feats], ["num", "num_two"])
        self.assertEqual([s.get("id") for s in root.iter("Symbol")], ["sSg", "sSg_two"])
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_head_features_only_in_the_absorbed_cell_create_the_container_in_schema_order(self):
        hf = '<HeadFeatures><SymbolicFeature id="fNum"><Name>num</Name><Symbols><Symbol id="sSg">sg</Symbol></Symbols></SymbolicFeature></HeadFeatures>'
        root = self.merge_with("", hf)
        tags = [x.tag for x in root.find("Language")]
        self.assertEqual(tags.index("HeadFeatures"), tags.index("PartsOfSpeech") + 1)
        self.assertEqual([f.get("id") for f in root.iter("SymbolicFeature")], ["fNum_two"])

    def test_foot_features_merge_like_head_features(self):
        ff = '<FootFeatures><SymbolicFeature id="fFoot"><Name>foot</Name><Symbols><Symbol id="sF">f</Symbol></Symbols></SymbolicFeature></FootFeatures>'
        root = self.merge_with(ff, ff)
        self.assertEqual([f.get("id") for f in root.findall("Language/FootFeatures/SymbolicFeature")], ["fFoot", "fFoot_two"])

    def test_survivor_without_phonological_rules_gets_the_container_before_strata(self):
        prd = '<PhonologicalRuleDefinitions><PhonologicalRule id="p1"><Name>p</Name></PhonologicalRule></PhonologicalRuleDefinitions>'
        root = self.merge_with("", prd)
        tags = [x.tag for x in root.find("Language")]
        self.assertEqual(tags.index("PhonologicalRuleDefinitions") + 1, tags.index("Strata"))
        self.assertEqual([r.get("id") for r in root.iter("PhonologicalRule")], ["p1_two"])

    def test_survivor_without_a_feature_system_gets_the_container_after_parts_of_speech(self):
        pfs = ('<PhonologicalFeatureSystem><SymbolicFeature id="fid"><Name>id</Name><Symbols><Symbol id="sZ">z</Symbol></Symbols>'
               '</SymbolicFeature></PhonologicalFeatureSystem>')
        root = self.merge_with("", pfs)
        tags = [x.tag for x in root.find("Language")]
        self.assertEqual(tags.index("PhonologicalFeatureSystem"), tags.index("PartsOfSpeech") + 1)
        self.assertEqual(len(root.findall("Language/PhonologicalFeatureSystem")), 1)
        self.assertEqual([f.get("id") for f in root.iter("SymbolicFeature")], ["fid_two", "cell"])

    def test_survivor_without_boundary_definitions_gets_the_container_after_segments(self):
        table = ('<CharacterDefinitionTable id="t1"><Name>Main</Name><SegmentDefinitions>'
                 '<SegmentDefinition id="cA"><Representations><Representation>a</Representation></Representations></SegmentDefinition>'
                 '</SegmentDefinitions>{b}</CharacterDefinitionTable>')
        bd = ('<BoundaryDefinitions><BoundaryDefinition id="bPlus"><Representations><Representation>+</Representation>'
              '</Representations></BoundaryDefinition></BoundaryDefinitions>')
        root = self.merge_with(table.format(b=""), table.format(b=bd))
        t = root.find("Language/CharacterDefinitionTable")
        self.assertEqual([x.tag for x in t], ["Name", "SegmentDefinitions", "BoundaryDefinitions"])
        self.assertEqual([b.get("id") for b in root.iter("BoundaryDefinition")], ["bPlus"])

    TABLE = ('<CharacterDefinitionTable id="t1"><Name>Main</Name><SegmentDefinitions>'
             '<SegmentDefinition id="{seg}"><Representations><Representation>a</Representation></Representations>'
             '</SegmentDefinition></SegmentDefinitions>{b}</CharacterDefinitionTable>')
    BOUND = ('<BoundaryDefinitions><BoundaryDefinition id="{bid}"><Representations><Representation>+</Representation>'
             '</Representations></BoundaryDefinition></BoundaryDefinitions>')
    PFS = ('<PhonologicalFeatureSystem><SymbolicFeature id="fid"><Name>id</Name><Symbols><Symbol id="sZ">z</Symbol></Symbols>'
           '</SymbolicFeature></PhonologicalFeatureSystem>')

    MARK = ('<PhonologicalRuleDefinitions><PhonologicalRule id="p1"><Name>p</Name><BoundaryMarker boundary="{bid}"/>'
            '</PhonologicalRule></PhonologicalRuleDefinitions>')

    def boundary_ids(self, root):
        return [b.get("id") for b in root.iter("BoundaryDefinition")]

    def test_member_boundary_with_the_hosts_representation_maps_to_the_host_boundary(self):
        # the investigation's probe shape: same spelling, different ids; a rule of the member names its own id
        surv = self.TABLE.format(seg="cA", b=self.BOUND.format(bid="b"))
        absd = self.TABLE.format(seg="cB", b=self.BOUND.format(bid="cBnd")) + self.MARK.format(bid="cBnd")
        root = self.merge_with(surv, absd)
        self.assertEqual(self.boundary_ids(root), ["b"])
        self.assertEqual([m.get("boundary") for m in root.iter("BoundaryMarker")], ["b"])

    def test_survivor_references_to_its_boundary_are_unchanged(self):
        surv = self.TABLE.format(seg="cA", b=self.BOUND.format(bid="b")) + self.MARK.format(bid="b")
        absd = self.TABLE.format(seg="cB", b=self.BOUND.format(bid="b")) + self.MARK.format(bid="b")
        root = self.merge_with(surv, absd)
        self.assertEqual(self.boundary_ids(root), ["b"])
        self.assertEqual([m.get("boundary") for m in root.iter("BoundaryMarker")], ["b", "b"])

    def test_member_boundary_with_a_new_representation_stays_its_own_boundary(self):
        surv = self.TABLE.format(seg="cA", b=self.BOUND.format(bid="b"))
        other = self.BOUND.format(bid="bNew").replace("<Representation>+<", "<Representation>~<")
        absd = self.TABLE.format(seg="cB", b=other) + self.MARK.format(bid="bNew")
        root = self.merge_with(surv, absd)
        self.assertEqual(self.boundary_ids(root), ["b", "bNew"])
        self.assertEqual([m.get("boundary") for m in root.iter("BoundaryMarker")], ["bNew"])

    def test_same_id_with_a_different_representation_is_renamed_not_merged(self):
        surv = self.TABLE.format(seg="cA", b=self.BOUND.format(bid="b"))
        other = self.BOUND.format(bid="b").replace("<Representation>+<", "<Representation>~<")
        absd = self.TABLE.format(seg="cB", b=other) + self.MARK.format(bid="b")
        root = self.merge_with(surv, absd)
        self.assertEqual(self.boundary_ids(root), ["b", "b_two"])
        self.assertEqual([m.get("boundary") for m in root.iter("BoundaryMarker")], ["b_two"])

    def test_boundary_id_equal_to_a_survivor_id_is_renamed(self):
        surv = self.TABLE.format(seg="cA", b="")
        absd = self.TABLE.format(seg="cB", b=self.BOUND.format(bid="cA"))
        root = self.merge_with(surv, absd)
        self.assertEqual(self.boundary_ids(root), ["cA_two"])
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_boundary_overlapping_a_host_boundary_in_part_is_refused(self):
        two = self.BOUND.format(bid="b").replace("</Representations>", "<Representation>-</Representation></Representations>")
        surv = self.TABLE.format(seg="cA", b=self.BOUND.format(bid="b"))
        absd = self.TABLE.format(seg="cB", b=two)
        with self.assertRaises(SystemExit) as caught:
            self.merge_with(surv, absd)
        self.assertIn("partly", str(caught.exception))
        self.assertIn("'+'", str(caught.exception))

    def test_merged_grammar_with_two_boundaries_of_one_representation_is_refused(self):
        # a member that already holds the repeat (it was merged before the fix) cannot be merged on
        twin = self.BOUND.format(bid="b").replace("</BoundaryDefinition>", "</BoundaryDefinition>"
               "<BoundaryDefinition id=\"b2\"><Representations><Representation>+</Representation></Representations></BoundaryDefinition>")
        surv = self.TABLE.format(seg="cA", b=twin)
        absd = self.TABLE.format(seg="cB", b="")
        with self.assertRaises(SystemExit) as caught:
            self.merge_with(surv, absd)
        self.assertIn("b, b2", str(caught.exception))

    def test_sepb_is_gone(self):
        self.assertNotIn("SEPB", open(c.__file__, encoding="utf-8").read())

    def test_survivor_segments_and_classes_get_the_cell_feature_when_the_feature_system_was_created(self):
        nc = '<NaturalClasses><FeatureNaturalClass id="ncA"><Name>A</Name></FeatureNaturalClass></NaturalClasses>'
        surv = self.TABLE.format(seg="cA", b="") + nc
        root = self.merge_with(surv, self.PFS)
        seg = root.find(".//SegmentDefinition[@id='cA']")
        self.assertEqual([(v.get("feature"), v.get("symbolValues")) for v in seg.findall("FeatureValue")], [("cell", "cell_one")])
        cls = root.find(".//FeatureNaturalClass[@id='ncA']")
        self.assertEqual([(v.get("feature"), v.get("symbolValues")) for v in cls.findall("FeatureValue")], [("cell", "cell_one")])

    def test_phonological_rules_in_both_cells_join_one_container(self):
        prd = '<PhonologicalRuleDefinitions><PhonologicalRule id="p1"><Name>p</Name></PhonologicalRule></PhonologicalRuleDefinitions>'
        root = self.merge_with(prd, prd)
        self.assertEqual([r.get("id") for r in root.iter("PhonologicalRule")], ["p1", "p1_two"])
        self.assertEqual(len(root.findall("Language/PhonologicalRuleDefinitions")), 1)

    MPR = ('<MorphologicalPhonologicalRuleFeatures><MorphologicalPhonologicalRuleFeature id="m1">m1</MorphologicalPhonologicalRuleFeature>'
           '<MorphologicalPhonologicalRuleFeatureGroup matchType="{match}" outputType="overwrite" features="m1">'
           '<Name>exceptionFeatures</Name></MorphologicalPhonologicalRuleFeatureGroup></MorphologicalPhonologicalRuleFeatures>')

    def test_mpr_group_attributes_are_not_renamed_when_an_id_equals_their_value(self):
        # `any` is the value of matchType and also the id of a part of speech in the absorbed cell
        clash = '<PartsOfSpeech><PartOfSpeech id="any"><Name>any</Name></PartOfSpeech></PartsOfSpeech>'
        root = self.merge_with(self.MPR.format(match="any"), clash + self.MPR.format(match="any"))
        groups = root.findall("Language/MorphologicalPhonologicalRuleFeatures/MorphologicalPhonologicalRuleFeatureGroup")
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0].get("matchType"), "any")
        self.assertEqual(groups[0].get("outputType"), "overwrite")
        self.assertEqual(groups[0].get("features"), "m1 m1_two")

    def test_mpr_groups_of_one_name_with_different_match_types_are_refused(self):
        with self.assertRaises(SystemExit) as caught:
            self.merge_with(self.MPR.format(match="any"), self.MPR.format(match="all"))
        self.assertIn("exceptionFeatures", str(caught.exception))
        self.assertIn("matchType", str(caught.exception))

    def test_differing_morpher_settings_are_refused_with_the_reason(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite, out = os.path.join(tmp, "suite"), os.path.join(tmp, "out")
        for name, ent, morpher in (("surv", "s1", {"MaxRoots": 2}), ("abs", "s2", {"MaxRoots": 3})):
            write_member(suite, name, "a", "m1", ent, [word("a", f"{ent}+m1|a")])
            path = os.path.join(suite, "edge-cases", name, "words.yaml")
            with open(path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            data["morpher"] = morpher
            with open(path, "w", encoding="utf-8") as f:
                yaml.safe_dump(data, f)
        with self.assertRaises(SystemExit) as caught:
            c.main([suite, out, "L", "surv:one", "abs:two"])
        message = str(caught.exception)
        self.assertIn("morpher settings", message)
        self.assertIn("cell two", message)
        self.assertIn("variants", message)


class CurrentMembers(unittest.TestCase):
    """The members the pruning review named (rows 15 and 20), read from git at PINNED, so the tests do not depend on which
    test cases are live (a merge removes its members from the tree)."""

    PINNED = "d8b4f87"

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def pinned_suite(self, names):
        """A suite directory holding the pinned grammar.xml and words.yaml of each named edge case."""
        suite = os.path.join(self.tmp, "suite")
        for n in names:
            os.makedirs(os.path.join(suite, "edge-cases", n), exist_ok=True)
            for f in ("grammar.xml", "words.yaml"):
                r = subprocess.run(["git", "-C", ROOT, "show", f"{self.PINNED}:edge-cases/{n}/{f}"], capture_output=True)
                if r.returncode:
                    self.skipTest(f"{self.PINNED} is not in this clone")
                with open(os.path.join(suite, "edge-cases", n, f), "wb") as fh:
                    fh.write(r.stdout)
        return suite

    def test_compound_member_stated_family_merges_with_one_head_feature_set_per_cell(self):
        from lxml import etree
        out = os.path.join(self.tmp, "out")
        names = ["compound-member-stated-plural", "compound-member-stated-singular", "compound-member-stated-gen-sg",
                 "compound-member-stated-gen-only"]
        c.main([self.pinned_suite(names), out, "X"] + [f"{n}:{n.rsplit('stated-', 1)[1]}" for n in names])
        root = etree.parse(os.path.join(out, "grammar.xml")).getroot()
        feats = [f.get("id") for f in root.findall("Language/HeadFeatures/SymbolicFeature")]
        self.assertEqual(len(feats), 8)
        self.assertEqual(len(feats), len(set(feats)))
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        self.assertEqual(len(ids), len(set(ids)))

    def test_depth_mpr_output_merges_into_valid_mpr_groups(self):
        from lxml import etree
        out = os.path.join(self.tmp, "out")
        suite = self.pinned_suite(["spelling-coverage-compound-depth-prefix-zone", "spelling-coverage-compound-depth-mpr-output"])
        c.main([suite, out, "X", "spelling-coverage-compound-depth-prefix-zone:prefix-zone",
                "spelling-coverage-compound-depth-mpr-output:mpr-output"])
        root = etree.parse(os.path.join(out, "grammar.xml")).getroot()
        groups = root.findall("Language/MorphologicalPhonologicalRuleFeatures/MorphologicalPhonologicalRuleFeatureGroup")
        self.assertEqual(sorted(g.find("Name").text for g in groups), ["exceptionFeatures", "inflClasses"])
        for g in groups:
            self.assertIn(g.get("matchType"), ("any", "all"))
            self.assertIn(g.get("outputType"), ("overwrite", "append"))


class Containers(unittest.TestCase):
    """A survivor that already holds cells (an earlier merge) and letters that compose with combining marks."""

    SEGS = ('<CharacterDefinitionTable id="t1"><Name>Main</Name><SegmentDefinitions>{segs}</SegmentDefinitions>'
            '</CharacterDefinitionTable>')
    SEG = '<SegmentDefinition id="{id}"><Representations><Representation>{ch}</Representation></Representations></SegmentDefinition>'
    PFS = ('<PhonologicalFeatureSystem><SymbolicFeature id="fid"><Name>id</Name><Symbols><Symbol id="sZ">z</Symbol></Symbols>'
           '</SymbolicFeature></PhonologicalFeatureSystem>')

    def member(self, suite, name, letters, words, ent):
        write_member(suite, name, "a", "m1", ent, words)
        path = os.path.join(suite, "edge-cases", name, "grammar.xml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        segs = self.SEGS.format(segs="".join(self.SEG.format(id=f"seg{i}", ch=ch) for i, ch in enumerate(letters)))
        text = text.replace("</PartsOfSpeech>", "</PartsOfSpeech>" + self.PFS, 1).replace("<Strata>", segs + "<Strata>", 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_an_indented_survivor_boundary_equals_the_same_unindented_member_boundary(self):
        bound = Gaps.BOUND.format(bid="b")
        surv = Gaps.TABLE.format(seg="cA", b=bound.replace("><", ">\n    <"))
        absd = Gaps.TABLE.format(seg="cB", b=bound)
        root = Gaps.merge_with(self, surv, absd)
        self.assertEqual([b.get("id") for b in root.iter("BoundaryDefinition")], ["b"])

    def test_a_featureless_cell_with_several_segments_is_refused_when_the_merge_has_a_feature_system(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        self.member(suite, "first", ["z"], [word("z", "s1+m1|z")], "s1")
        write_member(suite, "second", "a", "m1", "s2", [word("a", "s2+m1|a")])
        path = os.path.join(suite, "edge-cases", "second", "grammar.xml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        segs = self.SEGS.format(segs="".join(self.SEG.format(id=f"q{i}", ch=ch) for i, ch in enumerate("ab")))
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("<Strata>", segs + "<Strata>", 1))
        with self.assertRaises(SystemExit) as cm:
            c.main([suite, os.path.join(tmp, "out"), "L", "first:one", "second:two"])
        self.assertIn("second (cell two)", str(cm.exception))
        self.assertIn("no PhonologicalFeatureSystem", str(cm.exception))

    def test_a_survivor_with_two_cell_features_is_refused_naming_them(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        self.member(suite, "first", ["z"], [word("z", "s1+m1|z")], "s1")
        self.member(suite, "second", ["y"], [word("y", "s2+m1|y")], "s2")
        path = os.path.join(suite, "edge-cases", "first", "grammar.xml")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        extra = "".join(f'<SymbolicFeature id="{i}"><Name>{i}</Name><Symbols><Symbol id="{i}_x">x</Symbol></Symbols></SymbolicFeature>'
                        for i in ("cell", "outercell"))
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("</PhonologicalFeatureSystem>", extra + "</PhonologicalFeatureSystem>", 1))
        with self.assertRaises(SystemExit) as cm:
            c.main([suite, os.path.join(tmp, "out"), "L", "first:one", "second:two"])
        self.assertIn("cell, outercell", str(cm.exception))
        self.assertIn("single", str(cm.exception).replace("one level", "single"))

    def test_a_mark_without_its_precomposed_letter_in_the_cell_is_refused_naming_the_word(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        self.member(suite, "first", ["z"], [word("z", "s1+m1|z")], "s1")
        self.member(suite, "second", ["a"], [word("a\u0302", "s2+m1|a")], "s2")
        with self.assertRaises(SystemExit) as cm:
            c.main([suite, os.path.join(tmp, "out"), "L", "first:one", "second:two"])
        self.assertIn("a\u0302", str(cm.exception))
        self.assertIn("\u00e2", str(cm.exception))

    def test_a_survivor_that_holds_cells_keeps_its_notes_and_cell_feature(self):
        from lxml import etree
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        for name, letter, ent in (("first", "z", "s1"), ("second", "y", "s2"), ("third", "x", "s3")):
            self.member(suite, name, [letter], [word(letter, f"{ent}+m1|{letter}")], ent)
        inner = os.path.join(tmp, "inner")
        c.main([suite, inner, "L", "first:one", "second:two"])
        shutil.copytree(inner, os.path.join(suite, "edge-cases", "merged"))
        out = os.path.join(tmp, "out")
        c.main([suite, out, "L", "merged:outer", "third:three"])
        with open(os.path.join(inner, "words.yaml"), encoding="utf-8") as f:
            before = yaml.safe_load(f)["words"]
        with open(os.path.join(out, "words.yaml"), encoding="utf-8") as f:
            after = yaml.safe_load(f)["words"]
        self.assertEqual([w["note"] for w in after[:2]], [w["note"] for w in before])
        self.assertEqual(after[2]["note"].count("[cell "), 1)
        self.assertTrue(after[2]["note"].startswith("[cell three]"))
        root = etree.parse(os.path.join(out, "grammar.xml")).getroot()
        feats = [f.get("id") for f in root.findall("Language/PhonologicalFeatureSystem/SymbolicFeature")]
        self.assertEqual([f for f in feats if f.endswith("cell")], ["cell"])
        symbols = [s.get("id") for s in root.findall(".//SymbolicFeature[@id='cell']/Symbols/Symbol")]
        self.assertEqual(symbols, ["cell_one", "cell_two", "cell_three"])
        values = {sd.get("id"): sd.find("FeatureValue").get("symbolValues") for sd in root.iter("SegmentDefinition")}
        self.assertEqual(sorted(values.values()), ["cell_one", "cell_three", "cell_two"])

    def test_a_container_member_folds_into_a_container_host_with_distinct_feature_ids(self):
        from lxml import etree
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        for name, letter, ent in (("h1", "z", "s1"), ("h2", "y", "s2"), ("m1", "x", "s3"), ("m2", "w", "s4")):
            self.member(suite, name, [letter], [word(letter, f"{ent}+m1|{letter}")], ent)
        for out, pair in (("host", ("h1:one", "h2:two")), ("member", ("m1:one", "m2:two"))):
            c.main([suite, os.path.join(tmp, out), "L", *pair])
            shutil.copytree(os.path.join(tmp, out), os.path.join(suite, "edge-cases", out))
        out = os.path.join(tmp, "out")
        c.main([suite, out, "L", "host:outer", "member:feeding"])  # no id collision, no refusal
        root = etree.parse(os.path.join(out, "grammar.xml")).getroot()
        ids = [e.get("id") for e in root.iter() if e.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        feats = {f.get("id"): [s.get("id") for s in f.iterfind("Symbols/Symbol")]
                 for f in root.iterfind("Language/PhonologicalFeatureSystem/SymbolicFeature")}
        self.assertEqual(feats["cell"], ["cell_one", "cell_two", "cell_feeding"])
        inner = [f for f in feats if f.startswith("innercell")]
        self.assertEqual(len(inner), 1)  # the member's own cell feature, under an id no host symbol has
        self.assertEqual(feats[inner[0]], ["cell_one_feeding", "cell_two_feeding"])
        # every member segment carries both the host-level value and its inner value
        carried = {sd.get("id"): {fv.get("feature"): fv.get("symbolValues") for fv in sd.iterfind("FeatureValue")}
                   for sd in root.iter("SegmentDefinition")}
        both = [v for v in carried.values() if inner[0] in v]
        self.assertEqual(len(both), 2)
        for v in both:
            self.assertEqual(v["cell"], "cell_feeding")

    def test_a_cell_suffix_equal_to_a_renamed_member_symbol_is_refused(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        for name, letter, ent in (("h1", "z", "s1"), ("h2", "y", "s2"), ("m1", "x", "s3"), ("m2", "w", "s4"), ("p", "v", "s5")):
            self.member(suite, name, [letter], [word(letter, f"{ent}+m1|{letter}")], ent)
        for out, pair in (("host", ("h1:one", "h2:two")), ("member", ("m1:one", "m2:two"))):
            c.main([suite, os.path.join(tmp, out), "L", *pair])
            shutil.copytree(os.path.join(tmp, out), os.path.join(suite, "edge-cases", out))
        with self.assertRaises(SystemExit) as cm:
            c.main([suite, os.path.join(tmp, "out"), "L", "host:outer", "member:feeding", "p:one_feeding"])
        self.assertIn("cell_one_feeding", str(cm.exception))

    def test_decomposed_letter_composes_to_the_mapped_precomposed_letter(self):
        import json
        import unicodedata
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        suite = os.path.join(tmp, "suite")
        self.member(suite, "first", ["z"], [word("z", "s1+m1|z")], "s1")
        self.member(suite, "second", ["a", "\u00e1", "\u00e0"],
                    [word("a\u0301", "s2+m1|a"), word("a\u0300", "s2+m1|a"), word("\u00e1", "s2+m1|a")], "s2")
        out = os.path.join(tmp, "out")
        c.main([suite, out, "L", "first:one", "second:two"])
        with open(os.path.join(out, "cellmap.json"), encoding="utf-8") as f:
            cm = json.load(f)[1]["chars"]
        with open(os.path.join(out, "words.yaml"), encoding="utf-8") as f:
            words = [w["word"] for w in yaml.safe_load(f)["words"]]
        for mark, composed in (("\u0301", "\u00e1"), ("\u0300", "\u00e0")):
            self.assertEqual(unicodedata.normalize("NFC", cm["a"] + mark), cm[composed])
            self.assertEqual(len(cm[composed]), 1)
        self.assertEqual(words[1:], [cm["a"] + "\u0301", cm["a"] + "\u0300", cm["\u00e1"]])
        self.assertEqual(len({cm[k] for k in cm}), len(cm))


if __name__ == "__main__":
    unittest.main()
