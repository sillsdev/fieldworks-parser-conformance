"""Unit tests for `suite.py new` (scripts/scaffold.py), run against a small throwaway tree so the real one is never touched.

The tree holds the real scripts, DTD, schemas and pages `fix` rewrites, and two made-up test cases."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import fix
import scaffold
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


RETIRED = "edge-cases/long-gone"
# A conformance case, and a witnessed stress case because `fix` names the witnessed stress grammars.
NEIGHBOURS = ("edge-cases/neighbour", "stress/edge-cases/heavy")


def make_tree(tree: Path):
    """What `new`, `fix` and the three checks read, and no more."""
    shutil.copytree(ROOT / "scripts", tree / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "schema", tree / "schema")
    for path in ["HermitCrabInput.dtd", *sorted({page for page, _, _ in fix.COUNT_SITES})]:
        (tree / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / path, tree / path)
    (tree / "docs" / "renames.tsv").write_text(f"old_id\tnew_id\tcovered_by\twave\n{RETIRED}\tretired\t\twave\n", encoding="utf-8")
    for case in NEIGHBOURS:
        (tree / case).mkdir(parents=True)
        (tree / case / "grammar.xml").write_text(scaffold.GRAMMAR % {"todo": "Made up", "language": "Neighbour"}, encoding="utf-8")
        (tree / case / "words.yaml").write_text(
            "# What this pins: a made-up neighbour.\nlanguage: Neighbour\nwords:\n- word: a\n  note: n\n  expect_fail: true\n",
            encoding="utf-8")
    (tree / NEIGHBOURS[1] / "fieldworks").mkdir()


def run(copy: Path, *args):
    return subprocess.run([sys.executable, str(copy / "scripts" / "suite.py"), *args], cwd=copy, capture_output=True, text=True)


def run_check(copy: Path, module: str):
    return subprocess.run([sys.executable, str(copy / "scripts" / f"{module}.py")], cwd=copy / "scripts", capture_output=True, text=True)


class New(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.copy = Path(cls.tmp.name) / "tree"
        make_tree(cls.copy)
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
        schema = run_check(self.copy, "check_words_schema")
        self.assertEqual(schema.returncode, 1)
        self.assertIn(f"{CASE}/words.yaml", schema.stdout)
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
        rows = (self.copy / "docs" / "renames.tsv").read_text(encoding="utf-8").splitlines()[1:]
        retired = next(row.split("\t")[0] for row in rows if row.split("\t")[1] == "retired")
        refused = run(self.copy, "new", retired)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("retired or remapped", refused.stderr + refused.stdout)
        self.assertFalse((self.copy / retired).exists())

    def test_it_refuses_a_bad_tier_or_name(self):
        for bad in ("stress/edge-cases/x", "edge-cases/Bad_Name", "nothing", "edge-cases/"):
            self.assertNotEqual(run(self.copy, "new", bad).returncode, 0, bad)


if __name__ == "__main__":
    unittest.main()
