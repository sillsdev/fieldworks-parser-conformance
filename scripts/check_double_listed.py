#!/usr/bin/env python3
"""No rule may be listed both on a stratum and in a template slot (fpc#205).

FieldWorks never writes that grammar. HCLoader sets the stratum to null for a slotted inflectional affix (FieldWorks
origin/main HCLoader.cs:936-939) and AddMorphologicalRule then skips the stratum (965-972), and a clitic stem affix cannot sit
in a slot. A slotted rule is therefore slot-only; a stratum rule is not in any slot.

`double-listed-allowed.tsv` lists the test cases whose fix moves a row and waits on a ruling (columns: test case id, reason). A listed
test case with no double listing fails too. Standard library only.
"""
import sys
import xml.etree.ElementTree as ET

from suite import ROOT, fixture_dirs, fixture_id, STRESS_GROUP, _data_lines

ALLOWED = ROOT / "double-listed-allowed.tsv"


def allowed(path=ALLOWED) -> dict:
    rows = {}
    if path.is_file():
        for _, line in _data_lines(path):
            fid, _, reason = line.partition("\t")
            rows[fid.strip()] = reason.strip()
    return rows


def double_listed(root) -> list:
    """Sorted ids of the rules that a Stratum's morphologicalRules and some Slot's morphologicalRules both name."""
    stratum_ids, slot_ids = set(), set()
    for stratum in root.iter("Stratum"):
        stratum_ids.update((stratum.get("morphologicalRules") or "").split())
    for slot in root.iter("Slot"):
        slot_ids.update((slot.get("morphologicalRules") or "").split())
    return sorted(stratum_ids & slot_ids)


def main() -> int:
    allow = allowed()
    problems, seen = [], set()
    for directory in list(fixture_dirs(ROOT)) + list(fixture_dirs(ROOT, groups=(STRESS_GROUP,))):
        both = double_listed(ET.parse(directory / "grammar.xml").getroot())
        if both and fixture_id(directory) in allow:
            seen.add(fixture_id(directory))
        elif both:
            problems.append(f"{fixture_id(directory)}: rule(s) {', '.join(both)} are on a stratum and in a template slot; "
                            "FieldWorks writes slot-only for a slotted inflectional affix, and a clitic cannot sit in a slot "
                            "(keep the clitic on its stratum and give the slot its own rule)")
    for fid in sorted(set(allow) - seen):
        problems.append(f"double-listed-allowed.tsv lists {fid}, which lists no rule on a stratum and in a slot (delete the row)")
    for problem in problems:
        print(problem)
    print(f"double-listed: {len(problems)} test case(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
