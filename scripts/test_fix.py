import tempfile
import re
import unittest
from pathlib import Path
from unittest import mock

import fix
from suite import ROOT

SITES = (("a.md", r"^The list has (\d+) test cases: (\d+) languages", ("conformance", "languages")),)
VALS = {"conformance": 10, "languages": 2}


class CountSites(unittest.TestCase):
    def test_rewrites_every_group_and_is_idempotent(self):
        text = "x\nThe list has 3 test cases: 1 languages and more\n"
        once, problems = fix.apply_sites("a.md", text, VALS, SITES)
        self.assertEqual(once, "x\nThe list has 10 test cases: 2 languages and more\n")
        self.assertEqual(problems, [])
        self.assertEqual(fix.apply_sites("a.md", once, VALS, SITES)[0], once)

    def test_a_site_that_matches_nothing_is_a_problem(self):
        _, problems = fix.apply_sites("a.md", "nothing here", VALS, SITES)
        self.assertEqual(len(problems), 1)

    def test_other_files_are_untouched(self):
        text = "The list has 3 test cases: 1 languages"
        self.assertEqual(fix.apply_sites("b.md", text, VALS, SITES), (text, []))


class SubsetListsAndStubs(unittest.TestCase):
    SECTION = ("## Which engines run which grammars\n\n#### Conformance subset\n\nAll under x.\n\n"
               "- `edge-cases/b`\n- `edge-cases/gone`\n- `edge-cases/a` (needs `morpher-settings`)\n\n"
               "#### Stress subset\n\nAll under y.\n\n- `stress/edge-cases/s`\n")

    def test_subset_list_keeps_order_drops_and_appends(self):
        subsets = {"edge-cases/b": False, "edge-cases/a": False, "edge-cases/new": True, "stress/edge-cases/s": False}
        out = fix.apply_subset_lists(self.SECTION, subsets)
        self.assertIn("- `edge-cases/b`\n- `edge-cases/a`\n- `edge-cases/new` (needs `morpher-settings`)\n\n#### Stress", out)
        self.assertNotIn("gone", out)
        self.assertIn("- `stress/edge-cases/s`\n", out)
        self.assertEqual(fix.apply_subset_lists(out, subsets), out)

    def test_tags_follow_the_subset(self):
        text = "- `edge-cases/a`: [XAmple] one.\n- `edge-cases/b`: two.\n- `edge-cases/c`: [XAmple] three.\n"
        out = fix.apply_tags_and_stubs(text, {"edge-cases/a": True, "edge-cases/b": True, "edge-cases/c": False}, {}, ROOT)
        self.assertEqual(out, "- `edge-cases/a`: [XAmple] one.\n- `edge-cases/b`: [XAmple] two.\n- `edge-cases/c`: three.\n")

    def test_a_missing_case_gets_a_stub_from_its_header_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            case = root / "edge-cases" / "fresh"
            case.mkdir(parents=True)
            (case / "grammar.xml").write_text("<x/>", encoding="utf-8")
            (case / "words.yaml").write_text(
                "# What this pins: a thing happens. More detail follows.\nlanguage: Fresh\nwords:\n- word: ab\n  note: n\n- word: cd\n  note: n\n",
                encoding="utf-8")
            text = "- `edge-cases/old`: x.\n\n## Stress grammars\n\nrest\n"
            tagged = {"edge-cases/old": False, "edge-cases/fresh": True}
            out = fix.apply_tags_and_stubs(text, tagged, {"edge-cases/fresh": case}, root)
            self.assertIn(fix.STUB_HEADING + "\n\n- `edge-cases/fresh`: [XAmple] a thing happens (2 words).\n\n## Stress grammars", out)
            self.assertEqual(fix.apply_tags_and_stubs(out, tagged, {"edge-cases/fresh": case}, root), out)


class WholeTree(unittest.TestCase):
    def test_the_committed_tree_is_current(self):
        self.assertEqual(fix.stale(), [])

    def test_check_fails_with_the_hint_when_something_is_stale(self):
        with mock.patch.object(fix, "stale", return_value=["README.md has stale generated content; " + fix.HINT]):
            with mock.patch("builtins.print") as shown:
                self.assertEqual(fix.main(), 1)
        self.assertIn("python3 scripts/suite.py fix", "".join(str(c) for c in shown.call_args_list))

    def test_fix_refuses_to_write_when_generation_has_problems(self):
        texts = {"__problems__": ["x: bad row"], "README.md": "changed"}
        with mock.patch.object(fix, "computed", return_value=texts), mock.patch("builtins.print"):
            with self.assertRaises(SystemExit):
                fix.write()

    def test_a_stale_count_makes_fix_report_the_file(self):
        real = (ROOT / "README.md").read_text(encoding="utf-8")
        stale_text = re.sub(r"\*\*\d+ conformance", "**999 conformance", real, count=1)
        original = Path.read_text

        def fake(self, *a, **k):
            return stale_text if self == ROOT / "README.md" else original(self, *a, **k)

        with mock.patch.object(Path, "read_text", fake):
            self.assertTrue(any("README.md" in p and "suite.py fix" in p for p in fix.stale()))


class WordCounts(unittest.TestCase):
    def test_counts_are_rewritten_only_where_stated_and_idempotent(self):
        text = ("- `edge-cases/a`: pins x (1 words).\n- `edge-cases/b`: no count.\n"
                "- `languages/c`: pins (an aside) (2 words).\n- `edge-cases/d`: (5 words).\n"
                "- `edge-cases/e`: 2 cells in one grammar. `x`: one (1 words).\n- `edge-cases/f`: (1 words). Then (2 words).\n")
        counts = {"edge-cases/a": 7, "edge-cases/b": 8, "languages/c": 9, "edge-cases/e": 4, "edge-cases/f": 4}
        out = fix.apply_word_counts(text, counts)
        self.assertEqual(out, text.replace("pins x (1 words)", "pins x (7 words)").replace("(2 words).\n- `edge-cases/d", "(9 words).\n- `edge-cases/d"))
        self.assertEqual(fix.apply_word_counts(out, counts), out)

    def test_a_stale_count_in_the_committed_page_is_repaired(self):
        page = (ROOT / "docs" / "grammars.md").read_text(encoding="utf-8")
        wrong = page.replace("(42 words)", "(27 words)", 1)
        self.assertNotEqual(wrong, page)
        self.assertEqual(fix.apply_word_counts(wrong, fix.word_counts()), page)
        self.assertEqual(fix.word_counts()["languages/suffixing-vowel-harmony"], 42)

    def test_a_count_mismatch_makes_stale_name_the_page(self):
        page_path = ROOT / "docs" / "grammars.md"
        wrong = page_path.read_text(encoding="utf-8").replace("(42 words)", "(27 words)", 1)
        original = Path.read_text

        def fake(self, *a, **k):
            return wrong if self == page_path else original(self, *a, **k)

        with mock.patch.object(Path, "read_text", fake):
            self.assertTrue(any("docs/grammars.md" in p and "suite.py fix" in p for p in fix.stale()))

    def test_prose_counts_mid_sentence_are_not_the_fixture_count(self):
        text = "- `edge-cases/a`: pins (3 words) of prose, then ends (4 words).\n"
        self.assertEqual(fix.apply_word_counts(text, {"edge-cases/a": 9}), "- `edge-cases/a`: pins (3 words) of prose, then ends (9 words).\n")


class WitnessSentences(unittest.TestCase):
    """The hand-written witness-count sentences are generated (issue #179): editing one makes fix report its file."""
    CASES = (("AGENTS.md", r"only the \d+ test cases that carry one", "only the 7 test cases that carry one"),
             ("AGENTS.md", r"(have a witness) \(\d+ of (\d+)\)", "have a witness (0 of 18)"),
             ("docs/README.md", r"of the \d+ have a FieldWorks witness so far", "of the 99 have a FieldWorks witness so far"),
             ("stress/README.md", r"so those \w+ are certified", "so those three are certified"),
             ("stress/README.md", r"the other \d+ are not", "the other 99 are not"))

    def test_each_sentence_is_recomputed(self):
        for path, pattern, wrong in self.CASES:
            real = (ROOT / path).read_text(encoding="utf-8")
            stale_text = re.sub(pattern, wrong, real, count=1, flags=re.S)
            self.assertNotEqual(real, stale_text, (path, pattern))
            original = Path.read_text

            def fake(self, *a, _path=path, _text=stale_text, **k):
                return _text if self == ROOT / _path else original(self, *a, **k)

            with mock.patch.object(Path, "read_text", fake):
                self.assertTrue(any(p.startswith(path) and "suite.py fix" in p for p in fix.stale()), (path, pattern))

    def test_a_reworded_sentence_fails_loudly(self):
        """If someone rewords a generated sentence, check reports the lost anchor and fix refuses to write; neither skips it."""
        for path, pattern, _ in self.CASES:
            real = (ROOT / path).read_text(encoding="utf-8")
            match = re.search(pattern, real, flags=re.S)
            self.assertTrue(match, (path, pattern))
            reworded = real[:match.start()] + "REWORDED" + real[match.end():]
            original = Path.read_text

            def fake(self, *a, _path=path, _text=reworded, **k):
                return _text if self == ROOT / _path else original(self, *a, **k)

            with mock.patch.object(Path, "read_text", fake):
                self.assertTrue(any(p.startswith(path) and "no count site matches" in p for p in fix.stale()), (path, pattern))
                with mock.patch("builtins.print"), mock.patch.object(Path, "write_text") as wrote:
                    with self.assertRaises(SystemExit):
                        fix.write()
                    wrote.assert_not_called()

    def test_values_name_the_stress_witnesses(self):
        vals = fix.values()
        self.assertEqual(vals["stress_witnesses"], len(vals["stress_witness_names"].replace(" and ", ", ").split(", ")))
        self.assertIn("`affix-edge-environments`", vals["stress_witness_names"])


if __name__ == "__main__":
    unittest.main()
