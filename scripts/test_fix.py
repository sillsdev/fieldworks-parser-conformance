import tempfile
import unittest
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


class CommittedDocs(unittest.TestCase):
    """What can be said of the real documents by reading them. Whether their content is current is `suite.py check`."""

    def test_no_obsolete_count_sites_remain(self):
        self.assertEqual(fix.COUNT_SITES, ())

    def test_suite_check_runs_the_stale_check(self):
        self.assertIn("fix", [module for _, module in suite.CHECKS])


LANGUAGES = ("languages/la", "languages/lb")
EDGE_CASES = ("edge-cases/ea", "edge-cases/eb", "edge-cases/ec")
STRESS = tuple(f"stress/edge-cases/s{c}" for c in "abcdef")
WITNESSED = LANGUAGES + EDGE_CASES + STRESS[:2]
GENERATING = "edge-cases/ea"
XAMPLE = ("edge-cases/eb", "stress/edge-cases/sf")


def stale_line(path):
    return f"{path} has stale generated content; {fix.HINT}"


class MadeUpTree(unittest.TestCase):
    def setUp(self):
        import gen_grammars_md

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.guard_the_real_tree()
        for case in LANGUAGES + EDGE_CASES + STRESS:
            words = "language: X\nwords:\n- word: xa\n- word: xb\n" if case not in STRESS else "language: X\nwords: []\n"
            if case == GENERATING:
                words += "generated_no_parse:\n- alphabet: [a, b]\n  max_length: 2\n  note: n\n"
            self.put(f"{case}/grammar.xml", "<x/>" if case in XAMPLE else "<x><PhonologicalRule/></x>")
            self.put(f"{case}/words.yaml", words)
            if case in WITNESSED:
                (self.root / case / "fieldworks").mkdir()
        self.put(gen_grammars_md.PAGE, gen_grammars_md.render(self.root))

    def guard_the_real_tree(self):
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

    def test_a_current_tree_has_nothing_stale(self):
        self.assertEqual(fix.stale(self.root), [])

    def test_stale_grammars_md_is_reported_and_regenerated(self):
        self.put("docs/grammars.md", "hand edited\n")
        self.assertEqual(fix.stale(self.root), [stale_line("docs/grammars.md")])
        self.assertEqual(fix.write(self.root), ["docs/grammars.md"])
        self.assertEqual(fix.stale(self.root), [])

    def test_fix_refuses_to_write_when_generation_has_problems(self):
        texts = {"__problems__": ["x: bad row"], "docs/grammars.md": "changed"}
        with mock.patch.object(fix, "computed", return_value=texts), mock.patch("builtins.print"):
            with self.assertRaises(SystemExit):
                fix.write(self.root)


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
        with mock.patch.object(fix, "stale", return_value=["docs/grammars.md has stale generated content; " + fix.HINT]):
            with mock.patch("builtins.print") as shown:
                self.assertEqual(fix.main(), 1)
        self.assertIn("python3 scripts/suite.py fix", "".join(str(c) for c in shown.call_args_list))


if __name__ == "__main__":
    unittest.main()
