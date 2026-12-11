"""Unit tests for scripts/vendor_fieldworks.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import shutil
import tempfile
import unittest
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


if __name__ == "__main__":
    unittest.main()
