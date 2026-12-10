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


if __name__ == "__main__":
    unittest.main()
