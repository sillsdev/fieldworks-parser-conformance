"""Unit tests for scripts/privacy_lint.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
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

    def test_staged_new_file_is_linted_untracked_is_not(self):
        subprocess.run(["git", "init", "-q", str(self.tmp)], check=True)
        self.write("new.md")
        self.assertEqual([], privacy_lint.lint_files(self.tmp))
        subprocess.run(["git", "-C", str(self.tmp), "add", "new.md"], check=True)
        self.assertEqual(["new.md"], privacy_lint.lint_files(self.tmp))

    def test_git_failure_in_a_checkout_raises_with_fix_hint(self):
        subprocess.run(["git", "init", "-q", str(self.tmp)], check=True)
        self.write("a.md")
        failure = subprocess.CalledProcessError(128, "git", stderr=b"fatal: broken")
        with mock.patch.object(privacy_lint.subprocess, "run", side_effect=failure):
            with self.assertRaises(privacy_lint.LintError) as ctx:
                privacy_lint.lint_files(self.tmp)
        self.assertIn("Fix:", str(ctx.exception))
        self.assertIn("broken", str(ctx.exception))

    def test_missing_git_binary_in_a_checkout_raises(self):
        (self.tmp / ".git").write_text("gitdir: elsewhere\n")  # a linked worktree's pointer file
        with mock.patch.object(privacy_lint.subprocess, "run", side_effect=FileNotFoundError("git")):
            with self.assertRaises(privacy_lint.LintError):
                privacy_lint.lint_files(self.tmp)

    def test_corrupt_checkout_fails_for_real(self):
        (self.tmp / ".git").mkdir()  # not a repository
        self.write("a.md")
        with self.assertRaises(privacy_lint.LintError):
            privacy_lint.lint_files(self.tmp)


class Main(unittest.TestCase):
    def run_main(self, files):
        out = io.StringIO()
        with mock.patch.object(privacy_lint, "lint_files", return_value=files), redirect_stdout(out):
            code = privacy_lint.main()
        return code, out.getvalue()

    def test_zero_files_is_an_error(self):
        code, text = self.run_main([])
        self.assertEqual(2, code)
        self.assertIn("scanned 0 files", text)

    def test_lint_error_is_reported_and_fails(self):
        out = io.StringIO()
        with mock.patch.object(privacy_lint, "lint_files", side_effect=privacy_lint.LintError("boom Fix: x")), redirect_stdout(out):
            self.assertEqual(2, privacy_lint.main())
        self.assertIn("boom", out.getvalue())


if __name__ == "__main__":
    unittest.main()
