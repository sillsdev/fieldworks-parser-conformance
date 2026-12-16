"""`suite.py new <tier>/<name>`: scaffold a test case, so a new one never lacks a header, a bullet or a label (fpc#146).

    python3 scripts/suite.py new edge-cases/some-name      (tier is `edge-cases` or `languages`; name is lowercase-hyphenated)

It writes `<tier>/<name>/grammar.xml` (a DTD-valid skeleton with the DOCTYPE), `<tier>/<name>/words.yaml` (the `#` header
the bullet is taken from, `language:`, `words: []` and a commented word showing the `exercises` label line), then runs
`suite.py fix`, which adds the `docs/grammars.md` bullet stub and refreshes every count and table. It refuses an id that
exists or that docs/renames.tsv retired or remapped (a consumer would resolve the old meaning).

The scaffold cannot land: `suite.py check` fails on it (check_scaffold.py) until the test case has a word and no TODO marker
is left in its header or its bullet. Standard library plus PyYAML.
"""
import re
import sys
from pathlib import Path

from suite import FIXTURE_GROUPS, ROOT, read_text

TODO = "TODO: say what this test case pins"
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

GRAMMAR = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE HermitCrabInput SYSTEM "HermitCrabInput.dtd">
<!-- %(todo)s. Replace this skeleton with the grammar; AGENTS.md, "Adding a test case", says how. -->
<HermitCrabInput>
  <Language>
    <Name>%(language)s</Name>
    <PartsOfSpeech><PartOfSpeech id="posN"><Name>n</Name></PartOfSpeech></PartsOfSpeech>
    <CharacterDefinitionTable id="tbl">
      <Name>Main</Name>
      <SegmentDefinitions>
        <SegmentDefinition id="sA"><Representations><Representation>a</Representation></Representations></SegmentDefinition>
      </SegmentDefinitions>
    </CharacterDefinitionTable>
    <Strata>
      <Stratum characterDefinitionTable="tbl" morphologicalRuleOrder="unordered">
        <Name>Main</Name>
      </Stratum>
    </Strata>
  </Language>
</HermitCrabInput>
"""

WORDS = """# What this pins: %(todo)s.
#
# Take every expected row from an engine run (AGENTS.md, "Adding a test case"), never from memory. Give each word a `note`
# and exactly one behaviour label in `exercises` (`python3 scripts/suite.py labels` lists them). Delete this comment block
# and the commented word once there is a real word.
language: %(language)s
words: []
# - word: example
#   note: What this word pins.
#   parses:
#     - signature: "ROOT|example"
#       rules: []
#       exercises: ["<a label from constructs.txt or labels.tsv>"]
"""


def language_name(name: str) -> str:
    return "".join(part.capitalize() for part in name.split("-"))


def retired(case_id: str, root: Path = ROOT) -> bool:
    """True when docs/renames.tsv's last entry for the id maps it anywhere but to itself."""
    last = {}
    for line in read_text(root / "docs" / "renames.tsv").split("\n")[1:]:
        columns = line.split("\t")
        if len(columns) >= 2 and columns[0]:
            last[columns[0]] = columns[1]
    return case_id in last and last[case_id] != case_id


def problem(case_id: str, root: Path = ROOT):
    """Why the id cannot be scaffolded, or None."""
    tier, _, name = case_id.partition("/")
    if tier not in FIXTURE_GROUPS or not NAME.match(name):
        return f"{case_id!r} is not <tier>/<name> with a tier of {' or '.join(FIXTURE_GROUPS)} and a lowercase-hyphenated name"
    if (root / tier / name).exists():
        return f"{case_id} already exists"
    if retired(case_id, root):
        return f"{case_id} is retired or remapped in docs/renames.tsv; choose another id"
    return None


def create(case_id: str, root: Path = ROOT) -> Path:
    """Write the two files and return the directory (no fix run; `new` runs it)."""
    why = problem(case_id, root)
    if why:
        raise SystemExit(f"new: {why}")
    directory = root / case_id
    directory.mkdir(parents=True)
    fields = {"todo": TODO, "language": language_name(case_id.split("/")[1])}
    (directory / "grammar.xml").write_text(GRAMMAR % fields, encoding="utf-8", newline="\n")
    (directory / "words.yaml").write_text(WORDS % fields, encoding="utf-8", newline="\n")
    return directory


def new(case_id: str) -> int:
    import fix

    create(case_id)
    changed = fix.write()
    print(f"created {case_id}/grammar.xml and words.yaml; fix rewrote: {', '.join(changed) or 'nothing'}")
    print(f"next: write the grammar and words, then run: python3 scripts/suite.py check (it fails until the {TODO!r} markers are gone)")
    return 0


if __name__ == "__main__":
    sys.exit(new(sys.argv[1]))
