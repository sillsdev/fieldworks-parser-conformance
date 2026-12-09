"""Unit tests for `suite.py new` (scripts/scaffold.py), run against a throwaway copy of the tree so the real one is never touched."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from suite import ROOT

CASE = "edge-cases/scaffold-probe"
FINISHED_WORDS = """# What this pins: a finished probe.
language: ScaffoldProbe
words:
  - word: a
    note: n
    expect_fail: true
    exercises: ["Ordinary/realizational rule constraints (MaxApplicationCount/RequiredStemName/Blockable)"]
"""


def run(copy: Path, *args):
    return subprocess.run([sys.executable, str(copy / "scripts" / "suite.py"), *args], cwd=copy, capture_output=True, text=True)


def run_check(copy: Path, module: str):
    return subprocess.run([sys.executable, str(copy / "scripts" / f"{module}.py")], cwd=copy / "scripts", capture_output=True, text=True)


class New(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.copy = Path(cls.tmp.name) / "tree"
        shutil.copytree(ROOT, cls.copy, ignore=shutil.ignore_patterns(".git", "generated", "__pycache__", "obj", "bin"))
        cls.made = run(cls.copy, "new", CASE)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_scaffold_then_finish(self):
        """One ordered story, because each step builds on the last: the files, the bullet, fix idempotent, check red, check green."""
        self.assertEqual(self.made.returncode, 0, self.made.stderr)
        case = self.copy / CASE
        grammar = (case / "grammar.xml").read_text(encoding="utf-8")
        self.assertIn('<!DOCTYPE HermitCrabInput SYSTEM "HermitCrabInput.dtd">', grammar)
        words = (case / "words.yaml").read_text(encoding="utf-8")
        self.assertIn("# What this pins: TODO: say what this test case pins.", words)
        self.assertIn("exercises:", words)
        grammars = self.copy / "docs" / "grammars.md"
        self.assertIn(f"- `{CASE}`: [XAmple] TODO: say what this test case pins (0 words).", grammars.read_text(encoding="utf-8"))
        self.assertIn("nothing to change", run(self.copy, "fix").stdout)
        dtd = run_check(self.copy, "check_dtd")
        self.assertEqual(dtd.returncode, 0, dtd.stdout)
        # Red: the unfinished scaffold fails check_scaffold (and check_words_schema, as `words` needs one entry).
        unfinished = run_check(self.copy, "check_scaffold")
        self.assertEqual(unfinished.returncode, 1)
        self.assertIn(f"{CASE}: no word yet", unfinished.stdout)
        self.assertIn(f"the bullet of {CASE} still says", unfinished.stdout)
        self.assertEqual(run_check(self.copy, "check_words_schema").returncode, 1)
        # Green: a word, a real header, a real bullet.
        grammars.write_text(grammars.read_text(encoding="utf-8").replace("TODO: say what this test case pins", "a finished probe"), encoding="utf-8")
        (case / "words.yaml").write_text(FINISHED_WORDS, encoding="utf-8")
        (case / "grammar.xml").write_text(grammar.replace("TODO: say what this test case pins", "A finished probe"), encoding="utf-8")
        finished = run_check(self.copy, "check_scaffold")
        self.assertEqual(finished.returncode, 0, finished.stdout)

    def test_it_refuses_an_existing_id_and_a_retired_one(self):
        again = run(self.copy, "new", CASE)
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("already exists", again.stderr + again.stdout)
        retired = next(line.split("\t")[0] for line in (ROOT / "docs" / "renames.tsv").read_text(encoding="utf-8").split("\n")[1:] if line.split("\t")[:2] and len(line.split("\t")) > 1 and line.split("\t")[1] == "retired")
        refused = run(self.copy, "new", retired)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("retired or remapped", refused.stderr + refused.stdout)
        self.assertFalse((self.copy / retired).exists())

    def test_it_refuses_a_bad_tier_or_name(self):
        for bad in ("stress/edge-cases/x", "edge-cases/Bad_Name", "nothing", "edge-cases/"):
            self.assertNotEqual(run(self.copy, "new", bad).returncode, 0, bad)


if __name__ == "__main__":
    unittest.main()
