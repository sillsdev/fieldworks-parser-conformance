import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from unittest import mock

import fix
import suite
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


class WordCounts(unittest.TestCase):
    def test_counts_are_rewritten_only_where_stated_and_idempotent(self):
        text = ("- `edge-cases/a`: pins x (1 words).\n- `edge-cases/b`: no count.\n"
                "- `languages/c`: pins (an aside) (2 words).\n- `edge-cases/d`: (5 words).\n"
                "- `edge-cases/e`: 2 cells in one grammar. `x`: one (1 words).\n- `edge-cases/f`: (1 words). Then (2 words).\n")
        counts = {"edge-cases/a": 7, "edge-cases/b": 8, "languages/c": 9, "edge-cases/e": 4, "edge-cases/f": 4}
        out = fix.apply_word_counts(text, counts)
        self.assertEqual(out, text.replace("pins x (1 words)", "pins x (7 words)").replace("(2 words).\n- `edge-cases/d", "(9 words).\n- `edge-cases/d"))
        self.assertEqual(fix.apply_word_counts(out, counts), out)

    def test_prose_counts_mid_sentence_are_not_the_fixture_count(self):
        text = "- `edge-cases/a`: pins (3 words) of prose, then ends (4 words).\n"
        self.assertEqual(fix.apply_word_counts(text, {"edge-cases/a": 9}), "- `edge-cases/a`: pins (3 words) of prose, then ends (9 words).\n")


class CommittedDocs(unittest.TestCase):
    """What can be said of the real documents by reading them. Whether their numbers are current is `suite.py check`."""

    def test_every_count_site_matches_its_document(self):
        for path in sorted({p for p, _, _ in fix.COUNT_SITES}):
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertEqual(fix.apply_sites(path, text, defaultdict(int))[1], [])

    def test_suite_check_runs_the_stale_check(self):
        self.assertIn("fix", [module for _, module in suite.CHECKS])


# A made-up suite: 5 test cases (2 languages, 3 edge cases), all witnessed, and 6 stress ones, 2 witnessed. The documents
# hold one sentence for every entry of fix.COUNT_SITES.
LANGUAGES = ("languages/la", "languages/lb")
EDGE_CASES = ("edge-cases/ea", "edge-cases/eb", "edge-cases/ec")
STRESS = tuple(f"stress/edge-cases/s{c}" for c in "abcdef")
WITNESSED = LANGUAGES + EDGE_CASES + STRESS[:2]
GENERATING = "edge-cases/ea"  # 2 listed words plus the 6 strings of a and b up to length 2
XAMPLE = ("edge-cases/eb", "stress/edge-cases/sf")  # the grammars with no phonological rule

PAGES = {
    "README.md": "**{conformance} conformance grammars** ({languages} languages, {edge_cases} edge cases) · "
                 "**{stress} stress grammars** · **{witnesses} FieldWorks witnesses**\n"
                 "| XAmple | legacy parser; the {xample_conformance} conformance and {xample_stress} stress grammars |\n",
    "docs/what-it-is.md": "Today the conformance manifest lists {conformance} test cases ({languages} in `languages/`, "
                          "{edge_cases} in `edge-cases/`) with {case_count} words\n"
                          "That exceeds the {word_lines} `- word:` lines\n",
    "docs/grammars.md": "The list has {conformance} test cases: {languages} languages and {edge_cases} edge cases.\n"
                        "All {conformance} conformance and {stress} stress grammars are Hermit Crab grammars\n\n"
                        "## Which engines run which grammars\n\n"
                        "**{xample_conformance} conformance grammars and {xample_stress} stress grammars**\n\n"
                        "#### Conformance subset\n\n- `edge-cases/eb`\n\n#### Stress subset\n\n- `stress/edge-cases/sf`\n\n"
                        "## The test cases\n\n"
                        "- `languages/la`: a ({words} words).\n- `languages/lb`: b.\n- `edge-cases/ea`: c ({generated} words).\n"
                        "- `edge-cases/eb`: [XAmple] d.\n- `edge-cases/ec`: e.\n\n"
                        "## Stress grammars\n\n"
                        "The {stress} grammars under `stress/`\n"
                        "grammars a FieldWorks project can produce. All {stress} are claims\n",
    "docs/README.md": "| [../stress/README.md](../stress/README.md) | Active | the {stress} stress grammars |\n"
                      "stress/     {stress} timing\n"
                      "The {stress} timing grammars in `stress/`\n"
                      "{stress_witnesses} of the {stress} stress grammars have a FieldWorks witness so far\n",
    "stress/README.md": "These {stress} grammars are for timing\n"
                        "All {stress} test cases are claims read from the loader, except {stress_witness_names}, which carry witnesses.\n"
                        "**{stress_witnesses} of {stress} stress test cases carry a FieldWorks witness**\n"
                        "so those {stress_witness_word} are certified, except that x; the other {stress_without_witness} are not.\n",
    "docs/witnesses.md": "only the {witnesses} test cases that carry one are certified ({stress_witness_word} of them, "
                         "{stress_witness_names}, are stress test cases; the other {stress_without_witness} stress test cases have none)\n",
}
VALUES = {"conformance": 5, "languages": 2, "edge_cases": 3, "stress": 6, "witnesses": 7, "case_count": 16, "word_lines": 10,
          "stress_witnesses": 2, "stress_without_witness": 4, "stress_witness_names": "`sa` and `sb`", "stress_witness_word": "two",
          "stress_witness_verb": "have a", "xample_conformance": 1, "xample_stress": 1}
CURRENT = {path: page.format(**VALUES, words=2, generated=8) for path, page in PAGES.items()}
OUTDATED = {path: page.format(**{**dict.fromkeys(VALUES, 99), "stress_witness_names": "`gone`", "stress_witness_word": "nine"},
                              words=99, generated=99) for path, page in PAGES.items()}
# The hand-written witness sentences (issue #179), each by a phrase of its document that a rewording would lose.
REWORDINGS = (("docs/witnesses.md", "test cases that carry one"), ("docs/README.md", "stress grammars have a FieldWorks witness so far"),
              ("stress/README.md", "are certified, except that"), ("stress/README.md", "are not."))


def stale_line(path):
    return f"{path} has stale generated content; {fix.HINT}"


class MadeUpTree(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.guard_the_real_tree()
        for case in LANGUAGES + EDGE_CASES + STRESS:
            words = "language: X\nwords:\n- word: xa\n- word: xb\n" if case not in STRESS else "language: X\nwords: []\n"
            if case == GENERATING:
                words += "generated_no_parse:\n- alphabet: [a, b]\n  max_length: 2\n  note: n\n"
            # A rule keeps a grammar out of the XAmple subset.
            self.put(f"{case}/grammar.xml", "<x/>" if case in XAMPLE else "<x><PhonologicalRule/></x>")
            self.put(f"{case}/words.yaml", words)
            if case in WITNESSED:
                (self.root / case / "fieldworks").mkdir()
        self.put_pages(CURRENT)

    def guard_the_real_tree(self):
        """These tests let `fix.write` write. Should it ever ignore its root, fail before a real document is overwritten."""
        write_text = Path.write_text

        def guarded(path, *args, **kwargs):
            if path.resolve().is_relative_to(ROOT):
                raise AssertionError(f"a test on the made-up tree would overwrite {path}")
            return write_text(path, *args, **kwargs)

        patch = mock.patch.object(Path, "write_text", guarded)
        patch.start()
        self.addCleanup(patch.stop)

    def put(self, path, text):
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)
        (self.root / path).write_text(text, encoding="utf-8", newline="\n")

    def put_pages(self, pages):
        for path, text in pages.items():
            self.put(path, text)

    def pages(self):
        return {path: (self.root / path).read_text(encoding="utf-8") for path in PAGES}

    def test_values_are_counted_from_the_tree(self):
        self.assertEqual(fix.values(self.root), VALUES)
        counts = fix.word_counts(self.root)
        self.assertEqual((counts["languages/la"], counts[GENERATING]), (2, 8))

    def test_a_current_tree_has_nothing_stale(self):
        self.assertEqual(fix.stale(self.root), [])

    def test_a_stale_count_is_reported_with_its_file_and_the_hint(self):
        for path, right, wrong in (("README.md", "**5 conformance", "**99 conformance"),
                                   ("docs/grammars.md", "c (8 words)", "c (99 words)")):
            self.assertIn(right, CURRENT[path])
            self.put(path, CURRENT[path].replace(right, wrong))
            self.assertEqual(fix.stale(self.root), [stale_line(path)])
            self.put(path, CURRENT[path])

    def test_every_count_and_witness_sentence_is_recomputed(self):
        self.put_pages(OUTDATED)
        self.assertEqual(fix.stale(self.root), [stale_line(path) for path in sorted(PAGES)])
        self.assertEqual(fix.write(self.root), sorted(PAGES))
        self.assertEqual(self.pages(), CURRENT)

    def test_a_reworded_sentence_fails_loudly(self):
        """If someone rewords a generated sentence, check reports the lost anchor and fix refuses to write; neither skips it."""
        for path, phrase in REWORDINGS:
            self.assertIn(phrase, CURRENT[path])
            pages = {**OUTDATED, path: OUTDATED[path].replace(phrase, "REWORDED")}
            self.put_pages(pages)
            self.assertTrue(any(p.startswith(path) and "no count site matches" in p for p in fix.stale(self.root)), (path, phrase))
            with mock.patch("builtins.print"), self.assertRaises(SystemExit):
                fix.write(self.root)
            self.assertEqual(self.pages(), pages)

    def test_fix_refuses_to_write_when_generation_has_problems(self):
        texts = {"__problems__": ["x: bad row"], "README.md": "changed"}
        with mock.patch.object(fix, "computed", return_value=texts), mock.patch("builtins.print"):
            with self.assertRaises(SystemExit):
                fix.write(self.root)
        self.assertEqual(self.pages(), CURRENT)


class FeaturePageProblems(unittest.TestCase):
    def test_a_broken_pick_is_reported_and_the_page_is_not_written(self):
        import features

        built = features.build
        with mock.patch.object(features, "build", lambda root=ROOT: (built(root)[0], ["docs/feature-picks.tsv: broken"])):
            self.assertIn("docs/feature-picks.tsv: broken", fix.stale())
            with mock.patch.object(Path, "write_text", side_effect=AssertionError("wrote")), mock.patch("builtins.print") as shown:
                with self.assertRaises(SystemExit) as refused:
                    fix.write()
        self.assertTrue(refused.exception.code)
        shown.assert_any_call("docs/feature-picks.tsv: broken")


class CommandLine(unittest.TestCase):
    def test_check_fails_with_the_hint_when_something_is_stale(self):
        with mock.patch.object(fix, "stale", return_value=["README.md has stale generated content; " + fix.HINT]):
            with mock.patch("builtins.print") as shown:
                self.assertEqual(fix.main(), 1)
        self.assertIn("python3 scripts/suite.py fix", "".join(str(c) for c in shown.call_args_list))


if __name__ == "__main__":
    unittest.main()
