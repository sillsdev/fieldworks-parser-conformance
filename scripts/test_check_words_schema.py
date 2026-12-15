"""Unit tests for the why-not sidecar checks in scripts/check_words_schema.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_words_schema
from suite import ROOT, load_words

SOURCE = ROOT / "edge-cases" / "adhoc-prohibition-whynot"
EXPECT = "    expect:\n      - { morpheme: TA, allomorph: subTa }\n      - { morpheme: DA, allomorph: aDa }\n"
TA = "{ kind: adhoc_prohibition, hc_reason: AllomorphCoOccurrenceRules, morphs: [ { morpheme: TA, allomorph: subTa }, { morpheme: DA, allomorph: %s } ] }"


def row(tail, status="asserted"):
    return f"rows:\n  - word: tada\n    status: {status}\n{EXPECT}{tail}"


class WhynotProblems(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            directory = root / "case"
            directory.mkdir()
            shutil.copy(SOURCE / "grammar.xml", directory / "grammar.xml")
            (directory / "whynot.yaml").write_text(text, encoding="utf-8")
            schema = json.loads((ROOT / "schema" / "whynot.schema.json").read_text(encoding="utf-8"))
            validator = check_words_schema.Draft202012Validator(schema)
            with mock.patch.object(check_words_schema, "ROOT", root):
                return check_words_schema.whynot_problems(directory, validator, load_words(SOURCE / "words.yaml"))

    def test_failure_passes(self):
        self.assertEqual(self.check(row("    result: rejected\n    failure: " + TA % "aDa" + "\n")), [])

    def test_any_of_passes(self):
        text = row("    result: rejected\n    failure_any_of:\n      - " + TA % "aDa" + "\n      - " + TA % "aDa" + "\n")
        self.assertEqual(self.check(text), [])

    def test_both_fail(self):
        text = row("    result: rejected\n    failure: " + TA % "aDa" + "\n    failure_any_of:\n      - " + TA % "aDa" + "\n")
        self.assertTrue(self.check(text))

    def test_rejected_without_either_fails(self):
        self.assertTrue(self.check(row("    result: rejected\n")))

    def test_accepted_with_any_of_fails(self):
        self.assertTrue(self.check(row("    result: accepted\n    failure_any_of:\n      - " + TA % "aDa" + "\n")))

    def test_empty_any_of_fails(self):
        self.assertTrue(self.check(row("    result: rejected\n    failure_any_of: []\n")))

    def test_any_of_entry_ids_are_resolved(self):
        text = row("    result: rejected\n    failure_any_of:\n      - " + TA % "aDa" + "\n      - " + TA % "aNope" + "\n")
        problems = self.check(text)
        self.assertEqual(len(problems), 1)
        self.assertIn("aNope", problems[0])

    def test_any_of_entry_keeps_the_kind_limit(self):
        text = row("    result: rejected\n    failure_any_of:\n      - { kind: slot_order, hc_reason: Environments }\n")
        self.assertTrue(self.check(text))


if __name__ == "__main__":
    unittest.main()
