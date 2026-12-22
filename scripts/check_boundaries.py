#!/usr/bin/env python3
"""No two boundary definitions of one character table may share a representation (fpc#177).

The loader keeps the first definition of a representation and skips the rest (Machine `CharacterDefinitionTable.Add`), and a
rule node that names a skipped boundary is dropped. FieldWorks fails to load such a project until LT-22937 is fixed (ADR 0010),
so no FieldWorks project can write one. Representations compare after NFD normalisation, as the loader compares them.

`duplicate-boundaries-allowed.tsv` lists the test cases that pin the skip on purpose (columns: test case id, reason). A listed
test case that holds no duplicate fails too.

A compound rule that inserts text must write it as FieldWorks does: one `+` between the two copies (fpc#244, `HCLoader.cs`
1956-1958). An inactive rule is not loaded, and a rule that inserts nothing is not judged. `compound-joins-allowed.tsv` lists
the rules that differ (columns: test case id, rule id, reason). A listed rule that no longer differs fails too.
Standard library only.
"""
import sys
import unicodedata
import xml.etree.ElementTree as ET

from suite import ROOT, fixture_dirs, fixture_id, STRESS_GROUP, _data_lines

ALLOWED = ROOT / "duplicate-boundaries-allowed.tsv"
JOINS_ALLOWED = ROOT / "compound-joins-allowed.tsv"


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


def bad_joins(root) -> list:
    """[(rule id, [inserted texts])] for each loaded compound rule that inserts anything but one `+` between two copies."""
    found = []
    for rule in root.iter("CompoundingRule"):
        if rule.get("isActive") == "no":
            continue
        for output in rule.iter("MorphologicalOutput"):
            texts = [(e.findtext("PhoneticShape") or "") for e in output if e.tag == "InsertSegments"]
            shape = [e.tag for e in output]
            if set(shape) == {"CopyFromInput"}:
                continue  # inserts nothing: fpc#246
            parts = {e.get("index") for e in output if e.tag == "CopyFromInput"}
            if texts != ["+"] or shape != ["CopyFromInput", "InsertSegments", "CopyFromInput"] or len(parts) != 2:
                found.append((rule.get("id"), texts))
                break
    return found


def allowed_joins(path=JOINS_ALLOWED) -> dict:
    rows = {}
    if path.is_file():
        for _, line in _data_lines(path):
            fid, rule, reason = (line.split("\t", 2) + ["", ""])[:3]
            rows[(fid.strip(), rule.strip())] = reason.strip()
    return rows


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
    joins, joins_seen = allowed_joins(), set()
    for directory in list(fixture_dirs(ROOT)) + list(fixture_dirs(ROOT, groups=(STRESS_GROUP,))):
        fid = fixture_id(directory)
        grammar = ET.parse(directory / "grammar.xml").getroot()
        for rule, texts in bad_joins(grammar):
            if joins.get((fid, rule)):
                joins_seen.add((fid, rule))
                continue
            problems.append(f"{fid}: compound rule {rule} inserts {', '.join(map(repr, texts)) or 'no text'}; FieldWorks writes one '+' between "
                            f"a copy of each part (fpc#244): use that, or list the rule with a reason in compound-joins-allowed.tsv")
        dups = duplicates(grammar)
        if dups and fid in allow:
            seen.add(fid)
            continue
        for table, text, ids in dups:
            problems.append(f"{fid}: boundaries {', '.join(ids)} of table {table} all spell {text!r}; keep one "
                            f"(FieldWorks cannot load a repeat, LT-22937) or list the test case in duplicate-boundaries-allowed.tsv")
    for fid in sorted(set(allow) - seen):
        problems.append(f"duplicate-boundaries-allowed.tsv lists {fid}, which holds no duplicate boundary representation (delete the row)")
    for fid, rule in sorted(set(joins) - joins_seen):
        problems.append(f"compound-joins-allowed.tsv lists {fid} {rule}, which needs no exception or has no reason (fix the row)")
    for problem in problems:
        print(problem)
    print(f"boundaries: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
