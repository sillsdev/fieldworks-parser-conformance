"""Unit tests for the rule rows of scripts/derive.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import tempfile
import unittest
from pathlib import Path

import yaml

import derive

GRAMMAR = """<?xml version="1.0" encoding="utf-8"?>
<HermitCrabInput><MorphologicalRule id="used"/><MorphologicalRule id="variantOnly"/><MorphologicalRule id="unused"/></HermitCrabInput>
"""


def rule_rows(data):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        fixture = root / "edge-cases" / "probe"
        fixture.mkdir(parents=True)
        (fixture / "grammar.xml").write_text(GRAMMAR, encoding="utf-8")
        (fixture / "words.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        return {rule: words for _, rule, words in derive.coverage(root)[1]}


def parsed(word, rule):
    return {"word": word, "parses": [{"signature": "S|" + word, "rules": [rule]}]}


class RuleRows(unittest.TestCase):
    def test_rule_used_only_by_a_variant_word_is_not_dead(self):
        data = {"language": "P", "words": [parsed("a", "used")],
                "variants": [{"name": "one", "morpher": {"DelReapps": 1}, "words": [parsed("a", "variantOnly")]}]}
        rows = rule_rows(data)
        self.assertEqual(rows["used"], "a")
        self.assertEqual(rows["variantOnly"], "a")
        self.assertEqual(rows["unused"], "")

    def test_variant_blocked_by_counts_and_variant_words_add_no_construct_rows(self):
        data = {"language": "P", "words": [parsed("a", "used")],
                "variants": [{"name": "one", "morpher": {"DelReapps": 1},
                              "words": [{"word": "b", "expect_fail": True, "blocked_by": ["variantOnly"]}]}]}
        self.assertEqual(rule_rows(data)["variantOnly"], "!b")

    def test_without_variants_a_rule_no_word_uses_is_dead(self):
        self.assertEqual(rule_rows({"language": "P", "words": [parsed("a", "used")]})["variantOnly"], "")


if __name__ == "__main__":
    unittest.main()
