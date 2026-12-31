"""Tests for generated docs/grammars.md and check_grammars_md."""
import unittest

import check_grammars_md as cg
import gen_grammars_md
from check_links import anchors
from suite import ROOT, STRESS_GROUP, fixture_dirs


class GeneratedGrammarsMd(unittest.TestCase):
    def test_committed_file_matches_generator_byte_for_byte(self):
        path = ROOT / gen_grammars_md.PAGE
        self.assertEqual(path.read_text(encoding="utf-8"), gen_grammars_md.render(ROOT))

    def test_banner_and_required_anchors_present(self):
        path = ROOT / gen_grammars_md.PAGE
        text = path.read_text(encoding="utf-8")
        self.assertTrue(text.startswith(gen_grammars_md.BANNER + "\n"))
        headings = anchors(path)
        self.assertIn("which-engines-run-which-grammars", headings)
        self.assertIn("stress-grammars", headings)

    def test_stress_witness_count_matches_disk(self):
        stress_dirs = fixture_dirs(ROOT, groups=(STRESS_GROUP,))
        witnessed = sum(1 for d in stress_dirs if (d / "fieldworks").is_dir())
        without = len(stress_dirs) - witnessed
        text = gen_grammars_md.render(ROOT)
        self.assertIn(f"**{witnessed} of {len(stress_dirs)}** carry a FieldWorks witness ({without} without).", text)
        self.assertNotIn("none has a FieldWorks witness yet", text)

    def test_morpher_settings_count_matches_disk(self):
        conf_subset = cg.xample_subset(fixture_dirs(ROOT), ROOT)
        stress_subset = cg.xample_subset(fixture_dirs(ROOT, groups=(STRESS_GROUP,)), ROOT)
        conf_morpher = sum(1 for v in conf_subset.values() if v)
        stress_morpher = sum(1 for v in stress_subset.values() if v)
        text = gen_grammars_md.render(ROOT)
        self.assertIn(
            f"{len(conf_subset)} conformance ({conf_morpher} need `morpher-settings`), "
            f"{len(stress_subset)} stress ({stress_morpher} need `morpher-settings`)",
            text,
        )
        self.assertNotIn("Five grammars in the subset", text)

    def test_variants_only_morpher_settings_are_detected(self):
        # edge-cases/fieldworks-compound-rules is in XAmple and sets morpher: only under variants:.
        # edge-cases/deletion-cells-affix is outside XAmple and sets morpher: only under variants:.
        conf_subset = cg.xample_subset(fixture_dirs(ROOT), ROOT)
        self.assertTrue(conf_subset["edge-cases/fieldworks-compound-rules"])
        text = gen_grammars_md.render(ROOT)
        for fid in ("edge-cases/fieldworks-compound-rules", "edge-cases/deletion-cells-affix"):
            row = next(line for line in text.splitlines() if line.startswith(f"| [{fid}](../{fid}) | "))
            self.assertIn("`morpher-settings`", row, fid)
        self.assertIn(
            "- [edge-cases/fieldworks-compound-rules](../edge-cases/fieldworks-compound-rules) (needs `morpher-settings`)",
            text,
        )

    def test_word_count_is_compact(self):
        words = len(gen_grammars_md.render(ROOT).split())
        self.assertLessEqual(words, 2500)


if __name__ == "__main__":
    unittest.main()
