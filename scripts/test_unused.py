"""Unit tests for scripts/check_unused.py: python3 -m unittest discover -s scripts -p 'test_*.py'

Whether the committed tree matches its allow-list is `suite.py check`."""
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

import check_unused
import suite
from suite import ROOT

GRAMMAR = """<?xml version="1.0" encoding="utf-8"?>
<HermitCrabInput><Language><Name>T</Name>
<PartsOfSpeech><PartOfSpeech id="posN"><Name>n</Name></PartOfSpeech>%(extra_pos)s</PartsOfSpeech>
<CharacterDefinitionTable id="tbl"><Name>T</Name><SegmentDefinitions>
<SegmentDefinition id="sA"><Representations><Representation>a</Representation></Representations></SegmentDefinition>
<SegmentDefinition id="sK"><Representations><Representation>k</Representation></Representations></SegmentDefinition>
%(extra_seg)s</SegmentDefinitions></CharacterDefinitionTable>
<NaturalClasses><SegmentNaturalClass id="ncA"><Name>A</Name><Segment segment="sA"/></SegmentNaturalClass>%(extra_nc)s</NaturalClasses>
<Strata><Stratum characterDefinitionTable="tbl"><LexicalEntries>
<LexicalEntry id="eKa" partOfSpeech="posN"><Allomorphs><Allomorph id="aKa"><PhoneticShape>ka</PhoneticShape><RequiredEnvironments><Environment><LeftEnvironment><PhoneticTemplate><PhoneticSequence><SimpleContext naturalClass="ncA"/></PhoneticSequence></PhoneticTemplate></LeftEnvironment></Environment></RequiredEnvironments></Allomorph></Allomorphs><MorphemeId>KA</MorphemeId></LexicalEntry>
%(extra_entry)s</LexicalEntries></Stratum></Strata>
</Language></HermitCrabInput>
"""
WORDS = {"language": "T", "words": [{"word": "ka", "parses": [{"signature": "KA|ka", "rules": []}]},
                                    {"word": "kaka", "expect_fail": True}]}
EMPTY = {"extra_pos": "", "extra_seg": "", "extra_nc": "", "extra_entry": ""}


def found(**plant):
    """The hits of a one-case tree whose grammar holds the base material plus whatever is planted."""
    with tempfile.TemporaryDirectory() as tmp:
        extra_morphemes = plant.pop("extra_morphemes", frozenset())
        case = Path(tmp) / "edge-cases" / "probe"
        case.mkdir(parents=True)
        (case / "grammar.xml").write_text(GRAMMAR % {**EMPTY, **plant.pop("grammar", {})}, encoding="utf-8")
        (case / "words.yaml").write_text(yaml.safe_dump({**WORDS, **plant}), encoding="utf-8")
        return check_unused.unused(case, check_unused.idref_attributes(ROOT), extra_morphemes)


class Planted(unittest.TestCase):
    def test_the_base_grammar_has_no_hit(self):
        self.assertEqual(found(), [])

    def test_a_planted_unreferenced_part_of_speech_is_the_one_hit(self):
        hits = found(grammar={"extra_pos": '<PartOfSpeech id="posZ"><Name>z</Name></PartOfSpeech>'})
        self.assertEqual(hits, [("PartOfSpeech", "posZ")])

    def test_a_planted_unreferenced_natural_class_is_a_hit_but_one_named_by_a_shape_is_not(self):
        nc = '<SegmentNaturalClass id="ncZ"><Name>Zed</Name><Segment segment="sK"/></SegmentNaturalClass>'
        self.assertEqual(found(grammar={"extra_nc": nc}), [("SegmentNaturalClass", "ncZ")])
        shape = '<LexicalEntry id="ePat" partOfSpeech="posN"><Allomorphs><Allomorph id="aPat"><PhoneticShape>[Zed]*</PhoneticShape></Allomorph></Allomorphs></LexicalEntry>'
        self.assertEqual(found(grammar={"extra_nc": nc, "extra_entry": shape}), [])

    def test_the_empty_any_class_hcloader_writes_into_every_language_is_never_a_hit(self):
        any_nc = '<FeatureNaturalClass id="ncAny"><Name>Any</Name></FeatureNaturalClass>'
        self.assertEqual(found(grammar={"extra_nc": any_nc}), [])
        lower = '<FeatureNaturalClass id="ncAny"><Name>any</Name></FeatureNaturalClass>'
        self.assertEqual(found(grammar={"extra_nc": lower}), [("FeatureNaturalClass", "ncAny")])

    def test_a_segment_is_a_hit_only_when_its_text_appears_nowhere(self):
        seg = '<SegmentDefinition id="sZ"><Representations><Representation>z</Representation></Representations></SegmentDefinition>'
        self.assertEqual(found(grammar={"extra_seg": seg}), [("SegmentDefinition", "sZ")])
        self.assertEqual(found(grammar={"extra_seg": seg}, generated_no_parse=[{"alphabet": ["z"], "max_length": 1, "note": "n", "exercises": ["x"]}]), [])

    def test_an_entry_no_signature_names_is_a_hit_unless_a_refused_word_contains_its_shape(self):
        entry = '<LexicalEntry id="eZa" partOfSpeech="posN"><Allomorphs><Allomorph id="aZa"><PhoneticShape>%s</PhoneticShape></Allomorph></Allomorphs><MorphemeId>ZA</MorphemeId></LexicalEntry>'
        self.assertEqual(found(grammar={"extra_entry": entry % "zu"}), [("LexicalEntry", "eZa")])
        refused = WORDS["words"] + [{"word": "zuka", "expect_fail": True}]
        self.assertEqual(found(grammar={"extra_entry": entry % "zu"}, words=refused), [])

    def test_a_variant_signature_reaches_an_entry(self):
        entry = '<LexicalEntry id="eZa" partOfSpeech="posN"><Allomorphs><Allomorph id="aZa"><PhoneticShape>zu</PhoneticShape></Allomorph></Allomorphs><MorphemeId>ZA</MorphemeId></LexicalEntry>'
        variant = [{"name": "v", "morpher": {"x": 1}, "words": [{"word": "ka", "parses": [{"signature": "KA+ZA|kazu", "rules": []}]}]}]
        self.assertEqual(found(grammar={"extra_entry": entry}, variants=variant), [])

    def test_an_inactive_entry_and_an_entry_without_a_morpheme_id_are_never_reported(self):
        inactive = '<LexicalEntry id="eOff" isActive="no" partOfSpeech="posN"><Allomorphs><Allomorph id="aOff"><PhoneticShape>zu</PhoneticShape></Allomorph></Allomorphs><MorphemeId>OFF</MorphemeId></LexicalEntry>'
        bare = '<LexicalEntry id="eBare" partOfSpeech="posN"><Allomorphs><Allomorph id="aBare"><PhoneticShape>zu</PhoneticShape></Allomorph></Allomorphs></LexicalEntry>'
        self.assertEqual(found(grammar={"extra_entry": inactive + bare}), [])

    def test_a_morpheme_named_by_a_status_row_actual_answer_is_reached(self):
        entry = '<LexicalEntry id="eZa" partOfSpeech="posN"><Allomorphs><Allomorph id="aZa"><PhoneticShape>zu</PhoneticShape></Allomorph></Allomorphs><MorphemeId>ZA</MorphemeId></LexicalEntry>'
        status = {"version": 2, "exceptions": [
            {"case": "edge-cases/probe", "word": "kazu", "actual": "KA+ZA|kazu; KA|ka"},
            {"case": "edge-cases/probe", "word": "x", "actual": "no parse"},
            {"case": "edge-cases/other", "word": "y", "actual": "OTHER|y"}]}
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "status.yaml").write_text(yaml.safe_dump(status), encoding="utf-8")
            named = check_unused.deviation_morphemes(Path(tmp))
        self.assertEqual(named, {"edge-cases/probe": {"KA", "ZA"}, "edge-cases/other": {"OTHER"}})
        self.assertEqual(found(grammar={"extra_entry": entry}), [("LexicalEntry", "eZa")])
        self.assertEqual(found(grammar={"extra_entry": entry}, extra_morphemes=frozenset(named["edge-cases/probe"])), [])


class AllowList(unittest.TestCase):
    def test_a_hit_must_be_listed_and_a_listed_row_must_still_be_a_hit(self):
        hit = ("edge-cases/x", "PartOfSpeech", "posZ")
        self.assertEqual(check_unused.problems_for({hit}, {}), [f"edge-cases/x: PartOfSpeech posZ is reached by no word and is not in {check_unused.ALLOWED}"])
        self.assertEqual(check_unused.problems_for({hit}, {hit: "why"}), [])
        self.assertEqual(len(check_unused.problems_for(set(), {hit: "why"})), 1)

    def test_suite_check_runs_the_check_and_a_difference_fails_it(self):
        self.assertIn("check_unused", [module for _, module in suite.CHECKS])
        with mock.patch.object(check_unused, "hits", return_value={("edge-cases/x", "PartOfSpeech", "posZ")}), \
             mock.patch.object(check_unused, "allowed", return_value={}), \
             mock.patch.dict(os.environ, {"HC_WHYNOT": ""}), mock.patch("builtins.print"):
            self.assertEqual(check_unused.main(), 1)


if __name__ == "__main__":
    unittest.main()
