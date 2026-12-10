#!/usr/bin/env python3
"""No two boundary definitions of one character table may share a representation (fpc#177).

The loader keeps the first definition of a representation and skips the rest (Machine `CharacterDefinitionTable.Add`), and a
rule node that names a skipped boundary is dropped. FieldWorks fails to load such a project until LT-22937 is fixed (ADR 0010),
so no FieldWorks project can write one. Representations compare after NFD normalisation, as the loader compares them.

`duplicate-boundaries-allowed.tsv` lists the test cases that pin the skip on purpose (columns: test case id, reason). A listed
test case that holds no duplicate fails too. Standard library only.
"""
import sys
import unicodedata
import xml.etree.ElementTree as ET

from suite import ROOT, fixture_dirs, fixture_id, STRESS_GROUP, _data_lines

ALLOWED = ROOT / "duplicate-boundaries-allowed.tsv"


def duplicates(root) -> list:
    """[(table id, representation, [boundary ids])] for each representation that two or more boundaries of one table spell."""
    found = []
    for table in root.iter("CharacterDefinitionTable"):
        owners = {}
        for boundary in table.iter("BoundaryDefinition"):
            for rep in boundary.iter("Representation"):
                text = unicodedata.normalize("NFD", rep.text or "")
                ids = owners.setdefault(text, [])
                if boundary.get("id") not in ids:
                    ids.append(boundary.get("id"))
        found += [(table.get("id"), text, ids) for text, ids in owners.items() if len(ids) > 1]
    return found


def allowed(path=ALLOWED) -> dict:
    rows = {}
    if path.is_file():
        for _, line in _data_lines(path):
            fid, _, reason = line.partition("\t")
            rows[fid.strip()] = reason.strip()
    return rows


def main() -> int:
    allow = allowed()
    problems, seen = [], set()
    for directory in list(fixture_dirs(ROOT)) + list(fixture_dirs(ROOT, groups=(STRESS_GROUP,))):
        fid = fixture_id(directory)
        dups = duplicates(ET.parse(directory / "grammar.xml").getroot())
        if dups and fid in allow:
            seen.add(fid)
            continue
        for table, text, ids in dups:
            problems.append(f"{fid}: boundaries {', '.join(ids)} of table {table} all spell {text!r}; keep one "
                            f"(FieldWorks cannot load a repeat, LT-22937) or list the test case in duplicate-boundaries-allowed.tsv")
    for fid in sorted(set(allow) - seen):
        problems.append(f"duplicate-boundaries-allowed.tsv lists {fid}, which holds no duplicate boundary representation (delete the row)")
    for problem in problems:
        print(problem)
    print(f"boundaries: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
