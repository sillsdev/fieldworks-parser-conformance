"""Unit tests for `suite.py check`'s runner: fake check modules, no real check is run."""
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import yaml

import suite


class RunChecks(unittest.TestCase):
    def test_every_check_runs_and_any_one_failing_fails_the_run(self):
        names = [module for _, module in suite.CHECKS]
        for failing in [None, *names]:
            called = []
            fakes = {n: types.SimpleNamespace(main=lambda n=n: called.append(n) or int(n == failing)) for n in names}
            with mock.patch.dict(sys.modules, fakes), mock.patch("builtins.print"):
                self.assertEqual(suite.run_checks(), 0 if failing is None else 1, failing)
            self.assertEqual(called, names)

    def test_the_check_command_returns_what_the_checks_return(self):
        for code in (0, 1):
            with mock.patch.object(suite, "run_checks", return_value=code):
                self.assertEqual(suite.main(["check"]), code)


class LoadWords(unittest.TestCase):
    """load_words uses the C parser when PyYAML has it: it must read what the Python one reads, and stay a safe loader."""

    def load(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "words.yaml"
            path.write_text(text, encoding="utf-8")
            return suite.load_words(path)

    def test_it_reads_what_the_python_parser_reads(self):
        text = ("language: ፀa  # comment\nwords:\n  - word: 'no'\n    note: no\n  - {word: \"\\u0301e\\U00010330\", n: 012, f: 1e3, d: 2026-12-22}\n"
                "  - word: \"\"\n    note: >-\n      folded\n      text: here\n    sig: |\n      A|b\n  - &x {word: ~}\n  - *x\n")
        self.assertEqual(repr(self.load(text)), repr(yaml.load(text, yaml.SafeLoader)))

    def test_it_refuses_python_objects_and_broken_yaml(self):
        for text in ("words: !!python/object/apply:os.getcwd []\n", "words: [a\n"):
            with self.assertRaises(yaml.YAMLError):
                self.load(text)


if __name__ == "__main__":
    unittest.main()
