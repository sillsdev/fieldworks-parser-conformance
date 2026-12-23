"""Unit tests for scripts/check_boundaries.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import unittest
import xml.etree.ElementTree as ET

import check_boundaries


def table(*boundaries):
    body = "".join(f'<BoundaryDefinition id="{i}"><Representations>' + "".join(f"<Representation>{r}</Representation>" for r in reps)
                   + "</Representations></BoundaryDefinition>" for i, reps in boundaries)
    return ET.fromstring(f'<L><CharacterDefinitionTable id="t"><Name>T</Name><BoundaryDefinitions>{body}</BoundaryDefinitions>'
                         "</CharacterDefinitionTable></L>")


class Duplicates(unittest.TestCase):
    def test_distinct_representations_pass(self):
        self.assertEqual(check_boundaries.duplicates(table(("b", ["+"]), ("c", ["~"]))), [])

    def test_repeated_representation_names_both_ids(self):
        self.assertEqual(check_boundaries.duplicates(table(("b", ["+"]), ("c", ["~", "+"]))), [("t", "+", ["b", "c"])])

    def test_representations_compare_after_nfd(self):
        self.assertEqual(len(check_boundaries.duplicates(table(("b", ["é"]), ("c", ["é"])))), 1)

    def test_one_boundary_listing_a_spelling_twice_is_not_a_repeat(self):
        self.assertEqual(check_boundaries.duplicates(table(("b", ["+", "+"]))), [])

    def test_the_suite_allows_only_the_pinning_case(self):
        self.assertEqual(sorted(check_boundaries.allowed()), ["edge-cases/duplicate-representation-first-wins"])


def compound(output, active="yes", segment="a"):
    parts = "".join(f'<{side}MorphologicalInput>' + "".join(f'<PhoneticSequence id="{i}"/>' for i in ids) + f"</{side}MorphologicalInput>"
                    for side, ids in (("Head", ("h", "h2")), ("NonHead", ("n",))))
    return ET.fromstring(f'<L><SegmentDefinition><Representations><Representation>{segment}</Representation></Representations></SegmentDefinition>'
                         f'<CompoundingRule id="cr" isActive="{active}">{parts}<MorphologicalOutput>{output}'
                         "</MorphologicalOutput></CompoundingRule></L>")


HEAD, NONHEAD = '<CopyFromInput index="h"/>', '<CopyFromInput index="n"/>'


def insert(text):
    return f"<InsertSegments><PhoneticShape>{text}</PhoneticShape></InsertSegments>"


class CompoundJoins(unittest.TestCase):
    def test_one_plus_between_the_parts_passes(self):
        self.assertEqual(check_boundaries.bad_joins(compound(HEAD + insert("+") + NONHEAD)), [])

    def test_a_hyphen_is_rejected(self):
        self.assertEqual(check_boundaries.bad_joins(compound(HEAD + insert("-") + NONHEAD)), [("cr", ["-"])])

    def test_a_plus_outside_or_repeated_is_rejected(self):
        for output in (insert("+") + HEAD + NONHEAD, HEAD + NONHEAD + insert("+"), HEAD + insert("+") + insert("+") + NONHEAD):
            self.assertEqual(len(check_boundaries.bad_joins(compound(output))), 1, output)

    def test_an_inserted_context_or_one_part_copied_twice_is_rejected(self):
        for output in (HEAD + '<InsertSimpleContext/>' + NONHEAD, HEAD + insert("+") + HEAD):
            self.assertEqual(len(check_boundaries.bad_joins(compound(output))), 1, output)

    def test_a_rule_that_inserts_nothing_is_rejected(self):
        self.assertEqual(check_boundaries.bad_joins(compound(HEAD + NONHEAD)), [("cr", [])])

    def test_two_copies_of_the_same_part_are_rejected(self):
        output = HEAD + insert("+") + '<CopyFromInput index="h2"/>'
        self.assertEqual(check_boundaries.bad_joins(compound(output)), [("cr", ["+"])])

    def test_a_plus_that_is_a_segment_is_rejected(self):
        self.assertEqual(check_boundaries.bad_joins(compound(HEAD + insert("+") + NONHEAD, segment="+")), [("cr", ["+"])])

    def test_inactive_rules_are_not_judged(self):
        self.assertEqual(check_boundaries.bad_joins(compound(HEAD + NONHEAD, active="no")), [])
        self.assertEqual(check_boundaries.bad_joins(compound(HEAD + insert("-") + NONHEAD, active="no")), [])


if __name__ == "__main__":
    unittest.main()
