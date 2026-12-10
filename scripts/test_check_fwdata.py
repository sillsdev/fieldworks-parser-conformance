"""Unit tests for the entity-count check in scripts/check_fwdata.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import re
import tempfile
import unittest
from pathlib import Path

import check_fwdata
from suite import ROOT

CASES = ["edge-cases/adhoc-prohibition-variant-msa-copies", "edge-cases/adhoc-prohibition-variant-enclitic-first",
         "edge-cases/adhoc-prohibition-affix-environment-copies"]


def project(case):
    return ROOT / case / "fieldworks" / "project.fwdata"


class EntityCounts(unittest.TestCase):
    def test_table_covers_the_flag_cases(self):
        self.assertTrue(set(CASES) <= set(check_fwdata.entity_minimums()))

    def test_committed_witnesses_hold_their_entities(self):
        minimums = check_fwdata.entity_minimums()
        for case in CASES:
            self.assertEqual([], check_fwdata.entity_problems(case, project(case), minimums[case]))

    def test_witness_that_lost_its_variants_fails(self):
        """The c597f5b5 situation: a plain author run, so no LexEntryRef."""
        case = CASES[0]
        text = project(case).read_text(encoding="utf-8")
        stripped = re.sub(r'<rt class="LexEntryRef"', '<rt class="Stripped"', text)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project.fwdata"
            path.write_text(stripped, encoding="utf-8")
            problems = check_fwdata.entity_problems(case, path, check_fwdata.entity_minimums()[case])
        self.assertEqual(1, len(problems))
        self.assertIn(case, problems[0])
        self.assertIn("has 0 LexEntryRef, expected at least 4", problems[0])
        self.assertIn("re-author with the README flags", problems[0])

    def test_lost_environments_fail(self):
        case = CASES[2]
        text = project(case).read_text(encoding="utf-8").replace('<rt class="PhEnvironment"', '<rt class="Gone"')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "project.fwdata"
            path.write_text(text, encoding="utf-8")
            problems = check_fwdata.entity_problems(case, path, check_fwdata.entity_minimums()[case])
        self.assertTrue(any("PhEnvironment" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
