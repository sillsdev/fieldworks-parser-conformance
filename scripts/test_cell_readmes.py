import tempfile
import unittest
from pathlib import Path

import cell_readmes


README = """# x

## Cells

| Cell | Source | What it pins | Letters |
|---|---|---|---|
| `c1` | first-source | pins | unchanged |
| `c2` | second-source | pins | unchanged |

<!-- cells-controls:begin (old) -->
old sentence
<!-- cells-controls:end -->

## Cases by setting

<!-- cells-by-setting:begin (old) -->
stale
<!-- cells-by-setting:end -->

## Oracle
"""
WORDS = [
    {"word": "aa", "note": "[cell c1] Detecting. x", "parses": [{"signature": "A|aa"}, {"signature": "A2|aa"}, {"signature": "A3|aa"}]},
    {"word": "ab", "note": "[cell c1] Control. x", "parses": [{"signature": "B|ab"}]},
    {"word": "ba", "note": "[cell c2] Never surfaces.", "parses": []},
]
ROWS = [{"case": "edge-cases/z", "word": "aa", "actual": "A|aa",
         "reason": "missing at DelReapps 0: 2, 1: 1, 2: 0, 3: 0 (x)"}]


class CellReadmes(unittest.TestCase):
    def test_tables_come_from_words_and_status_rows(self):
        text, problems = cell_readmes.generate(README, WORDS, "edge-cases/z", ROWS)
        self.assertEqual(problems, [])
        self.assertIn("| `aa` | first-source | 3 | 1 | 2 / 1 / 0 / 0 |", text)
        self.assertIn("| `ab` | first-source | 1 | 1 | 0 / 0 / 0 / 0 |", text)
        self.assertIn("| `ba` | second-source | 0 | 0 | 0 / 0 / 0 / 0 |", text)
        self.assertIn("No control word: `c2`.", text)
        self.assertNotIn("stale", text)
        self.assertEqual(cell_readmes.generate(text, WORDS, "edge-cases/z", ROWS)[0], text)

    def test_what_the_data_contradicts_is_reported(self):
        bad_rows = [dict(ROWS[0], actual="A|aa; A2|aa")]
        _, problems = cell_readmes.generate(README, WORDS + [{"word": "zz", "note": "no tag"}], "edge-cases/z", bad_rows)
        joined = "\n".join(problems)
        self.assertIn("'zz' has no '[cell ID]' tag", joined)
        self.assertIn("words.yaml lists 3 contract readings, status.yaml actual has 2", joined)

    def test_a_cell_without_words_and_a_missing_block_are_reported(self):
        _, problems = cell_readmes.generate(README.replace("<!-- cells-by-setting:begin (old) -->", ""), WORDS[:2], "edge-cases/z", ROWS)
        joined = "\n".join(problems)
        self.assertIn("cell 'c2' has no words", joined)
        self.assertIn("no 'cells-by-setting' generated block", joined)

    def test_a_word_row_without_the_missing_wording_is_a_problem_not_a_zero(self):
        rows = [dict(ROWS[0], reason="The reference misses readings (no counts).")]
        _, problems = cell_readmes.generate(README, WORDS, "edge-cases/z", rows)
        joined = "\n".join(problems)
        self.assertIn("edge-cases/z word 'aa'", joined)
        self.assertIn("missing at DelReapps 0: a, 1: b, 2: c, 3: d", joined)

    def test_cell_readmes_are_found_by_marker_not_by_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, readme in (("zzz-anything", README), ("deletion-cells-lookalike", "# plain\n")):
                case = root / "edge-cases" / name
                case.mkdir(parents=True)
                (case / "grammar.xml").write_text("<x/>", encoding="utf-8")
                (case / "words.yaml").write_text("language: L\nwords: []\n", encoding="utf-8")
                (case / "README.md").write_text(readme, encoding="utf-8")
            found = [d.name for d, _ in cell_readmes.cell_fixtures(root)]
            self.assertEqual(found, ["zzz-anything"])


if __name__ == "__main__":
    unittest.main()
