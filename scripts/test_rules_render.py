"""python3 -m unittest discover -s scripts -p test_*.py"""
import tempfile
import unittest
from pathlib import Path

from rules_render import UNKNOWN, Grammar

GRAMMAR = """<HermitCrabInput><Language>
 <PartsOfSpeech><PartOfSpeech id="v"><Name>Verb</Name></PartOfSpeech></PartsOfSpeech>
 <CharacterDefinitionTable id="t">
  <SegmentDefinitions>
   <SegmentDefinition id="sa"><Representations><Representation>a</Representation></Representations></SegmentDefinition>
   <SegmentDefinition id="si"><Representations><Representation>i</Representation></Representations></SegmentDefinition>
   <SegmentDefinition id="sh"><Representations><Representation>h</Representation></Representations></SegmentDefinition>
  </SegmentDefinitions>
  <BoundaryDefinitions>
   <BoundaryDefinition id="plus"><Representations><Representation>+</Representation></Representations></BoundaryDefinition>
  </BoundaryDefinitions>
 </CharacterDefinitionTable>
 <NaturalClasses>
  <FeatureNaturalClass id="any"><Name>Any</Name></FeatureNaturalClass>
  <SegmentNaturalClass id="V"><Name>V</Name><Segment segment="sa"/><Segment segment="si"/></SegmentNaturalClass>
 </NaturalClasses>
 <Strata><Stratum id="s" phonologicalRules="drop"><Name>Main</Name>
  <PhonologicalRuleDefinitions>
   <PhonologicalRule id="drop">
    <PhoneticInput><PhoneticSequence><Segment segment="sh"/></PhoneticSequence></PhoneticInput>
    <PhonologicalSubrules><PhonologicalSubrule requiredPartsOfSpeech="v">
     <PhoneticOutput><PhoneticSequence/></PhoneticOutput>
     <Environment>
      <LeftEnvironment><PhoneticTemplate><PhoneticSequence><SimpleContext naturalClass="V"/></PhoneticSequence></PhoneticTemplate></LeftEnvironment>
      <RightEnvironment><PhoneticTemplate finalBoundaryCondition="true"><PhoneticSequence><SimpleContext naturalClass="V"/></PhoneticSequence></PhoneticTemplate></RightEnvironment>
     </Environment>
    </PhonologicalSubrule></PhonologicalSubrules>
   </PhonologicalRule>
  </PhonologicalRuleDefinitions>
  <MorphologicalRuleDefinitions>
   <MorphologicalRule id="ed" requiredPartsOfSpeech="v">
    <Name>past</Name>
    <MorphologicalSubrules><MorphologicalSubrule id="edForm">
     <MorphologicalInput><PhoneticSequence id="x">
      <OptionalSegmentSequence min="1" max="-1"><SimpleContext naturalClass="any"/></OptionalSegmentSequence>
      <OptionalSegmentSequence min="0" max="-1"><BoundaryMarker boundary="plus"/></OptionalSegmentSequence>
     </PhoneticSequence></MorphologicalInput>
     <MorphologicalOutput><CopyFromInput index="x"/><InsertSegments><PhoneticShape>+a</PhoneticShape></InsertSegments></MorphologicalOutput>
    </MorphologicalSubrule></MorphologicalSubrules>
    <MorphemeId>PAST</MorphemeId>
   </MorphologicalRule>
  </MorphologicalRuleDefinitions>
  <LexicalEntries><LexicalEntry id="ha" partOfSpeech="v">
   <Allomorphs><Allomorph id="haForm"><PhoneticShape>ha</PhoneticShape></Allomorph></Allomorphs>
   <Gloss>go</Gloss><MorphemeId>GO</MorphemeId>
  </LexicalEntry></LexicalEntries>
 </Stratum></Strata>
 <AllomorphCoOccurrenceRules>
  <AllomorphCoOccurrenceRule type="exclude" primaryAllomorph="haForm" otherAllomorphs="edForm" adjacency="anywhere"/>
 </AllomorphCoOccurrenceRules>
</Language></HermitCrabInput>"""


class RenderTests(unittest.TestCase):
    def grammar(self, text=GRAMMAR):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "grammar.xml"
        path.write_text(text, encoding="utf-8")
        return Grammar(path)

    def test_rules_of_a_word_in_linguist_notation(self):
        lines, legend = self.grammar().explain(["GO", "PAST"], ["drop"])
        self.assertEqual([
            "Stem ‘go’ (Verb): `ha`",
            "Affix *past* (attaches to Verb): adds `+a` after the stem",
            "Sound rule (left to right): `h → ∅ / V _ V #` (only on Verb words)",
            "Co-occurrence limit: the allomorph `ha` may not occur with `+a` ‘past’ anywhere in the word",
        ], lines)
        self.assertEqual({"V": "a i"}, legend)

    def test_an_element_it_cannot_render_is_marked(self):
        changed = GRAMMAR.replace("<CopyFromInput index=\"x\"/>", "<CopyFromInput index=\"x\"/><Surprise/>")
        lines, _ = self.grammar(changed).explain(["PAST"])
        self.assertIn(f"[{UNKNOWN}: <Surprise>]", "\n".join(lines))

    def test_an_attribute_it_does_not_know_is_marked(self):
        changed = GRAMMAR.replace('<PhonologicalRule id="drop">', '<PhonologicalRule id="drop" surprise="1">')
        lines, _ = self.grammar(changed).explain([], ["drop"])
        self.assertIn(UNKNOWN, lines[0])

    def test_an_unknown_rule_id_raises(self):
        with self.assertRaises(KeyError):
            self.grammar().explain([], ["missing"])


if __name__ == "__main__":
    unittest.main()
