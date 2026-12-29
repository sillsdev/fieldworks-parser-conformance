"""python3 -m unittest discover -s scripts -p test_*.py"""
import re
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
        lines, legend = self.grammar().explain(["GO", "PAST"], ["drop"], limits=True)
        self.assertEqual([
            "Stem (Verb): `ha`",
            "Affix (only on Verb words): adds `+a` after the stem",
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

    def changed(self, old, new):
        self.assertIn(old, GRAMMAR)
        lines, _ = self.grammar(GRAMMAR.replace(old, new, 1)).explain(["GO", "PAST"], ["drop"])
        return "\n".join(lines)

    def test_an_attribute_on_any_element_read_is_marked(self):
        for tag in ("MorphologicalInput", "MorphologicalOutput", "MorphologicalSubrules", "CopyFromInput", "InsertSegments",
                    "PhoneticInput", "PhonologicalSubrules", "PhoneticOutput", "LeftEnvironment", "PhoneticTemplate",
                    "Allomorphs", "Allomorph", "PhoneticSequence", "OptionalSegmentSequence", "SimpleContext"):
            with self.subTest(tag):
                start = re.search(rf"<{tag}(?=[\s/>])", GRAMMAR).start()
                marked = GRAMMAR[start:start + len(tag) + 2]
                self.assertIn(UNKNOWN, self.changed(marked, f'<{tag} surprise="1"{marked[-1]}'))

    def test_an_inactive_element_is_marked(self):
        self.assertIn(UNKNOWN, self.changed('<PhonologicalRule id="drop"', '<PhonologicalRule isActive="no" id="drop"'))

    def test_the_category_an_affix_needs_is_shown(self):
        self.assertIn("Affix (only on Verb words):", self.changed("<Name>past</Name>", "<Name>past</Name>"))

    def test_a_reduplication_type_is_shown(self):
        self.assertIn("the copy counts as a prefix", self.changed("<MorphologicalOutput>", '<MorphologicalOutput redupMorphType="prefix">'))

    def test_a_stretch_with_a_higher_minimum_is_spelled_out(self):
        self.assertIn("splits the stem", self.changed('min="1" max="-1"', 'min="2" max="-1"'))

    def compound_lines(self, *changes, last=None):
        sequence = '<PhoneticSequence id="{}"><OptionalSegmentSequence min="1" max="-1"><SimpleContext naturalClass="any"/></OptionalSegmentSequence></PhoneticSequence>'
        rule = ('''<CompoundingRule id="cr"><Name>c</Name><CompoundingSubrules><CompoundingSubrule>
          <HeadMorphologicalInput>''' + sequence.format("h") + '''</HeadMorphologicalInput>
          <NonHeadMorphologicalInput>''' + sequence.format("n") + '''</NonHeadMorphologicalInput>
          <MorphologicalOutput MPRFeatures="ic"><CopyFromInput index="h"/><CopyFromInput index="n"/></MorphologicalOutput>
        </CompoundingSubrule></CompoundingSubrules></CompoundingRule></MorphologicalRuleDefinitions>''')
        text = GRAMMAR.replace("</MorphologicalRuleDefinitions>", rule).replace(
            "<CharacterDefinitionTable", '<MorphologicalPhonologicalRuleFeature id="ic">classA</MorphologicalPhonologicalRuleFeature><CharacterDefinitionTable')
        for old, new in changes:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        if last:
            text = f'<{last} surprise="1"'.join(text.rsplit(f"<{last}", 1))
        return "\n".join(self.grammar(text).explain([], ["cr"])[0])

    def test_a_compound_says_what_it_marks_the_word(self):
        self.assertEqual("Compound rule: `head other` (marks the word classA)", self.compound_lines())

    def test_a_compound_shows_or_reports_what_its_inputs_and_output_hold(self):
        self.assertIn("the head must be marked classA", self.compound_lines(
            ("<HeadMorphologicalInput>", '<HeadMorphologicalInput requiredMPRFeatures="ic">')))
        for tag in ("HeadMorphologicalInput", "NonHeadMorphologicalInput", "MorphologicalOutput", "CompoundingSubrules"):
            with self.subTest(tag):
                self.assertIn(UNKNOWN, self.compound_lines(last=tag))
        self.assertIn("the other is read as", self.compound_lines(
            ('<PhoneticSequence id="n">', '<PhoneticSequence id="n"><Segment segment="sh"/>')))
        self.assertIn("the other is removed", self.compound_lines(('<CopyFromInput index="n"/>', "")))

    def test_a_stem_name_shows_the_categories_it_is_for(self):
        stem_name = ('<StemNames><StemName id="sn" partsOfSpeech="v"><Name>Perf</Name><Regions><Region/></Regions>'
                     '</StemName></StemNames><CharacterDefinitionTable')
        grammar = self.grammar(GRAMMAR.replace("<CharacterDefinitionTable", stem_name, 1))
        self.assertIn("on Verb words", grammar.stem_name("sn"))

    def test_alpha_variables_keep_their_own_letters(self):
        text = GRAMMAR.replace("<Strata>", '<VariableFeature id="b" name="β" phonologicalFeature="f"/><Strata>').replace(
            '<SimpleContext naturalClass="V"/>',
            '<SimpleContext naturalClass="V"><AlphaVariables><AlphaVariable variableFeature="b"/></AlphaVariables></SimpleContext>', 1)
        self.assertIn("V[β f]", "\n".join(self.grammar(text).explain([], ["drop"])[0]))

    def test_an_unknown_rule_id_raises(self):
        with self.assertRaises(KeyError):
            self.grammar().explain([], ["missing"])


if __name__ == "__main__":
    unittest.main()
