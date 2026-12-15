"""Unit tests for scripts/check_double_listed.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import unittest
import xml.etree.ElementTree as ET

import check_double_listed


def grammar(stratum_rules, slot_rules):
    return ET.fromstring(
        f'<L><Stratum morphologicalRules="{stratum_rules}"><AffixTemplates><AffixTemplate>'
        f'<Slot morphologicalRules="{slot_rules}"><Name>s</Name></Slot></AffixTemplate></AffixTemplates></Stratum></L>')


class DoubleListed(unittest.TestCase):
    def test_disjoint_passes(self):
        self.assertEqual(check_double_listed.double_listed(grammar("a b", "c")), [])

    def test_shared_rule_is_named(self):
        self.assertEqual(check_double_listed.double_listed(grammar("a b", "c b")), ["b"])

    def test_slot_in_another_stratum_counts(self):
        root = ET.fromstring('<L><Stratum morphologicalRules="a"/><Stratum><AffixTemplates><AffixTemplate>'
                             '<Slot morphologicalRules="a"><Name>s</Name></Slot></AffixTemplate></AffixTemplates></Stratum></L>')
        self.assertEqual(check_double_listed.double_listed(root), ["a"])

    def test_no_attribute_is_empty(self):
        self.assertEqual(check_double_listed.double_listed(ET.fromstring("<L><Stratum/></L>")), [])

    def test_every_allowed_row_names_a_test_case_with_a_reason(self):
        from suite import ROOT
        for fid, reason in check_double_listed.allowed().items():
            self.assertTrue((ROOT / fid / "grammar.xml").is_file(), fid)
            self.assertTrue(reason, fid)


if __name__ == "__main__":
    unittest.main()
