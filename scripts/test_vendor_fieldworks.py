"""Unit tests for scripts/vendor_fieldworks.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import vendor_fieldworks as vf


class VendorCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.dir = self.tmp / "fieldworks"
        shutil.copytree(vf.VENDOR, self.dir)

    def test_committed_vendor_folder_matches_provenance(self):
        self.assertEqual([], vf.problems())

    def test_edited_file_fails_and_names_the_fix(self):
        with open(self.dir / "HCLoader.cs", "ab") as f:
            f.write(b"// local edit\n")
        found = vf.problems(self.dir)
        self.assertEqual(1, len(found))
        self.assertIn("HCLoader.cs differs", found[0])
        self.assertIn("refresh", found[0])

    def test_missing_vendor_folder_is_reported_not_raised(self):
        shutil.rmtree(self.dir)
        found = vf.problems(self.dir)
        self.assertEqual(1, len(found))
        self.assertIn("is missing", found[0])

    def test_missing_file_fails(self):
        (self.dir / "IHCLoadErrorLogger.cs").unlink()
        self.assertEqual(["IHCLoadErrorLogger.cs is missing from vendor/fieldworks/"], vf.problems(self.dir))

    def test_unlisted_extra_file_fails(self):
        (self.dir / "Extra.cs").write_text("class X {}", encoding="utf-8")
        self.assertIn("Extra.cs is not a vendored file", vf.problems(self.dir)[0])

    def test_missing_provenance_fails(self):
        (self.dir / "PROVENANCE").unlink()
        self.assertIn("PROVENANCE is missing", vf.problems(self.dir)[0])

    def test_provenance_round_trips(self):
        text = (self.dir / "PROVENANCE").read_text(encoding="utf-8")
        commit, hashes, sources = vf.parse_provenance(text)
        self.assertEqual(text, vf.render_provenance(commit, hashes, "tip of origin/release/9.3.10 (the branch FieldWorks 9.3.10 was built from); the four ParserCore files are byte-identical to tag FieldWorks9.3.11"))
        self.assertEqual("Src/LexText/ParserCore/HCLoader.cs", sources["HCLoader.cs"])


class RefreshAllOrNothing(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / "fw"
        self.vendor = self.tmp / "vendor"
        self.vendor.mkdir()
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "noreply")
        self.git("config", "user.name", "t")
        self.add_sources(skip=None)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)

    def add_sources(self, skip):
        for src, name in vf.FILES:
            if name == skip:
                continue
            path = self.repo / src
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("content of " + name + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x", "--allow-empty")

    def patched(self):
        return mock.patch.multiple(vf, VENDOR=self.vendor, PROVENANCE=self.vendor / "PROVENANCE")

    def test_refresh_writes_every_file_and_provenance(self):
        with self.patched():
            self.assertEqual(0, vf.refresh(str(self.repo), "HEAD", ""))
            self.assertEqual([], vf.problems(self.vendor))
        self.assertEqual(len(vf.FILES) + 1, len(list(self.vendor.iterdir())))

    def test_one_missing_source_writes_nothing(self):
        shutil.rmtree(self.repo)
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "noreply")
        self.git("config", "user.name", "t")
        self.add_sources(skip="IHCLoadErrorLogger.cs")
        with self.patched(), self.assertRaises(subprocess.CalledProcessError):
            vf.refresh(str(self.repo), "HEAD", "")
        self.assertEqual([], list(self.vendor.iterdir()))


if __name__ == "__main__":
    unittest.main()
