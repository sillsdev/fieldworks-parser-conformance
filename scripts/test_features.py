"""python3 -m unittest discover -s scripts -p test_*.py"""
import io
import json
import re
import unittest
from contextlib import redirect_stdout

import features
from suite import LABEL_SEP, child_labels, constructs


def table_cells(text: str) -> list:
    """List of (column_count, cells) for every Markdown table row (excluding separator rows)."""
    rows = []
    for line in text.splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", stripped[1:-1])]
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        rows.append((len(cells), cells))
    return rows


def max_unbreakable_token(cell_text: str) -> int:
    """Longest non-URL, non-link-target token after stripping inline Markdown syntax."""
    visible = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cell_text)
    visible = re.sub(r"https?://\S+", "", visible)
    visible = re.sub(r"[`*_]", "", visible)
    return max((len(tok.strip(".,;:()")) for tok in visible.split()), default=0)


class FeaturePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.problems = features.build()
        cls.page = features.markdown(cls.data)
        cls.behaviours = features.behaviours_markdown(cls.data)

    def test_every_pick_is_sound(self):
        self.assertEqual([], self.problems)

    def test_every_label_is_on_behaviours_page_and_every_question_on_features_page(self):
        self.assertEqual(constructs() + list(child_labels()), [row["label"] for row in self.data["labels"]])
        for row in self.data["labels"]:
            leaf = features.space_slash(row["label"].split(LABEL_SEP)[-1])
            self.assertIn(leaf, self.behaviours)
        for e in self.data["entries"]:
            self.assertIn(e["question"], self.page)
            if e["word"]:
                self.assertIn(f"### {e['question']}\n", self.page)

    def test_the_counts_match_the_entries(self):
        counts = self.data["counts"]
        examples = [e for e in self.data["entries"] if e["word"]]
        self.assertEqual(counts["with_example"], len(examples))
        self.assertEqual(counts["with_refused_word"], sum(1 for e in examples if e["refused"]))

    def test_features_page_uses_gfm_safe_details_blocks(self):
        self.assertNotIn('markdown="1"', self.page)
        self.assertNotIn("<code>", self.page)
        for m in re.finditer(r"<summary>.*?</summary>\n(.)", self.page, re.S):
            self.assertEqual("\n", m.group(1), "blank line required after </summary>")

    def test_the_site_page_has_no_relative_links_or_html_tags(self):
        site = features.site_page(
            "[a](../languages/x/grammar.xml) [b](adr/0014.md) [c](behaviours.md) "
            "[d](fieldworks-cannot-say.md) [e](#top) [f](https://e.org)",
            "https://h/blob/1/",
        )
        self.assertIn("[a](https://h/blob/1/languages/x/grammar.xml)", site)
        self.assertIn("[b](https://h/blob/1/docs/adr/0014.md)", site)
        self.assertIn("[c](https://h/blob/1/docs/behaviours.md)", site)
        self.assertIn("[d](https://h/blob/1/docs/fieldworks-cannot-say.md)", site)
        self.assertIn("[e](#top) [f](https://e.org)", site)

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = features.main(["--site", "https://h/blob/1"])
        self.assertEqual(0, rc)
        rendered = buf.getvalue()
        self.assertNotIn("<details", rendered)
        self.assertNotIn("<summary", rendered)
        self.assertNotIn("<code>", rendered)
        self.assertNotIn("<!--", rendered)
        self.assertIsNone(re.search(r"<[a-zA-Z/!][^>]*>", rendered), "unexpected HTML tag in --site output")
        self.assertNotIn("# What the parser can do, by example", rendered)
        body = rendered.split("---\n\n", 1)[1]
        self.assertIn("FieldWorks", "\n".join(body.splitlines()[:3]))
        self.assertNotIn("ADR 0002", "\n".join(body.splitlines()[:10]))
        self.assertLessEqual(len(rendered.split()), 3200, f"--site too long: {len(rendered.split())} words")
        rel_links = re.findall(r"\]\((?!#|https?:)([^)\s]+)\)", rendered)
        self.assertEqual([], rel_links, f"relative links left in --site: {rel_links}")
        for leak in ("vNasalDemo", "AffixDelExcl", "Any_feed", "Moved_feed", "Onset_feed", "perfNonContig", "alphaSuf", "root.pa", "_tone", "_feed"):
            self.assertNotIn(leak, rendered, f"internal fixture ID leaked in --site: {leak}")
        self.assertIn("∅ → dd / # _", rendered)
        self.assertNotIn("0 > ", rendered)
        for issue in ("739", "727", "691", "742"):
            self.assertIn(f"https://github.com/sillsdev/machine/issues/{issue}", rendered)
        self.assertNotIn("## Not yet illustrated", rendered)
        self.assertNotIn("Not yet illustrated", rendered)
        glance = rendered.split("## At a glance", 1)[1].split("\n## ", 1)[0]
        self.assertIsNone(re.search(r"\b\d+ of \d+\b", glance), f"--site At a glance should use plain counts:\n{glance}")
        limits_section = rendered.split("## Limits", 1)[1].split("## For parser developers", 1)[0]
        self.assertIn("LT-22824", limits_section)
        self.assertIn("`∅` = nothing", limits_section)
        self.assertIn("`#` = word edge", limits_section)
        self.assertIn("`_` = position", limits_section)
        self.assertNotIn("C# HermitCrab", limits_section)
        self.assertNotIn("sillsdev/machine#", limits_section)
        self.assertNotIn("PROH ‘PROH (dominant prestressing)’", rendered)
        self.assertNotIn("PROH ‘PROH (dominant prestressing)’", self.page)
        self.assertNotIn("dominant prestressing", rendered)
        self.assertNotIn("antepenultimate", rendered)
        self.assertIn("k to s between vowels", rendered)
        self.assertIn("For another root bagd", rendered)
        self.assertIn("patoluka", rendered)
        self.assertNotIn("here both spelled -ra", rendered)
        dev_section = rendered.split("## For parser developers", 1)[1]
        self.assertIn("C# HermitCrab", dev_section)
        self.assertIn("HermitCrabInput.dtd", dev_section)
        self.assertIn("HCLoader.cs", dev_section)
        self.assertIn("https://h/blob/1/docs/behaviours.md", rendered)
        self.assertIn("https://h/blob/1/docs/fieldworks-cannot-say.md", rendered)
        self.assertNotIn("—", rendered)

    def test_readme_uses_new_issue_form_url(self):
        readme = (features.ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("(.github/ISSUE_TEMPLATE/declined-rule.yml)", readme)
        self.assertGreaterEqual(
            readme.count("https://github.com/sillsdev/fieldworks-parser-conformance/issues/new?template=declined-rule.yml"),
            2,
        )

    def test_no_em_dashes_in_generated_docs(self):
        self.assertNotIn("—", self.page)
        self.assertNotIn("—", self.behaviours)
        site = features.site_page(features.markdown(self.data, details=False, site=True), "https://h/blob/1")
        self.assertNotIn("—", site)

    def test_behaviours_meanings_start_lowercase_and_not_yet_illustrated_is_accurate(self):
        self.assertIsNone(re.search(r"\*\*: A [a-z]", self.behaviours))
        self.assertEqual("a rewrite rule", features.lower_sentence_start("A rewrite rule"))
        self.assertEqual("MPR feature", features.lower_sentence_start("MPR feature"))
        self.assertNotIn("FieldWorks supports these features", self.page)
        self.assertIn("not yet exported by FieldWorks's loader", self.page)
        site = features.site_page(features.markdown(self.data, details=False, site=True), "https://h/blob/1")
        self.assertIn("invented words", "\n".join(site.split("---\n\n", 1)[1].splitlines()[:3]))

    def test_json_output_preserves_schema_and_limits(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = features.main(["--json"])
        self.assertEqual(0, rc)
        payload = json.loads(buf.getvalue())
        self.assertEqual({"counts", "entries", "labels", "limits"}, set(payload.keys()))
        examples = [e for e in payload["entries"] if e["word"]]
        self.assertTrue(all(isinstance(e["number"], int) for e in examples))
        self.assertTrue(payload["limits"]["fieldworks_cannot_write"])

    def test_tables_are_narrow_and_tokens_wrap(self):
        site = features.site_page(features.markdown(self.data, details=False, site=True), "https://h/blob/1")
        for name, text in ((features.PAGE, self.page), (features.BEHAVIOURS_PAGE, self.behaviours), ("--site", site)):
            rows = table_cells(text)
            self.assertTrue(rows, f"{name} should contain at least one table")
            for ncols, cells in rows:
                self.assertLessEqual(ncols, 3, f"{name}: row has {ncols} columns: {cells}")
                for c in cells:
                    tok_len = max_unbreakable_token(c)
                    self.assertLessEqual(tok_len, 35, f"{name}: token of length {tok_len} in {c!r}")

    def test_the_page_shows_the_first_paragraph_without_tags(self):
        self.assertEqual("A x.", features.plain_note("[cell a] Control: a x.\nEngine detail."))
        self.assertNotIn("[cell", self.page)


if __name__ == "__main__":
    unittest.main()
