"""Unit tests for scripts/privacy_lint.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import privacy_lint


class LintFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def write(self, name, text="x\n"):
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def test_git_checkout_lints_tracked_files_only(self):
        subprocess.run(["git", "init", "-q", str(self.tmp)], check=True)
        self.write("kept.md")
        self.write("tools/x/obj/build.json", "absolute path in a build product\n")
        subprocess.run(["git", "-C", str(self.tmp), "add", "kept.md"], check=True)
        self.assertEqual(["kept.md"], privacy_lint.lint_files(self.tmp))

    def test_outside_git_walks_the_filesystem(self):
        self.write("a.md")
        self.write("sub/b.md")
        self.write("__pycache__/c.pyc")
        self.assertEqual(["a.md", "sub/b.md"], privacy_lint.lint_files(self.tmp))


if __name__ == "__main__":
    unittest.main()
