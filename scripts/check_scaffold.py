#!/usr/bin/env python3
"""An unfinished scaffold (suite.py new, fpc#146) must not land.

Fails when a test case has no listed word and no generated_no_parse rule, or still carries the scaffold's TODO marker in
its grammar.xml, its words.yaml header or its docs/grammars.md bullet. Needs PyYAML.
"""
import sys

from scaffold import TODO
from suite import ROOT, fixture_dirs, fixture_id, load_words, read_text


def main() -> int:
    problems = []
    grammars = read_text(ROOT / "docs" / "grammars.md")
    for directory in fixture_dirs(ROOT):
        fid = fixture_id(directory)
        data = load_words(directory / "words.yaml")
        if not data.get("words") and not data.get("generated_no_parse"):
            problems.append(f"{fid}: no word yet (an unfinished `suite.py new` scaffold)")
        for name in ("grammar.xml", "words.yaml"):
            if TODO in read_text(directory / name):
                problems.append(f"{fid}/{name} still says {TODO!r}")
        if any(TODO in line for line in grammars.split("\n") if line.startswith(f"- `{fid}`")):
            problems.append(f"docs/grammars.md: the bullet of {fid} still says {TODO!r}")
    for problem in problems:
        print(problem)
    print(f"scaffolds: {len(problems)} unfinished")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
