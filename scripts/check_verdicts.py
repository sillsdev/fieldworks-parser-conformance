#!/usr/bin/env python3
"""Every shape FieldWorks cannot write has a verdict (ADR 0013, fpc#266).

docs/fieldworks-cannot-say.md holds the table of shapes and a "Verdicts" table keyed by its row numbers. A struck row
needs none. A bug or uncertain verdict links a Jira key or an fpc issue; a don't care gives a reason. A row outside its
table, and an fpc link whose label and URL numbers differ, fail too.
Standard library only.
"""
import re
import sys

from suite import ROOT

DOC = ROOT / "docs" / "fieldworks-cannot-say.md"
VERDICTS = ("FieldWorks bug", "don't care", "uncertain")
TICKET = re.compile(r"\bLT-\d+\b|https://github\.com/sillsdev/fieldworks-parser-conformance/issues/\d+")


def cells(line: str) -> list:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


ROW = re.compile(r"\s*\|?\s*\d+\s*\|")
FPC_LINK = re.compile(r"\[(?:fpc)?#(\d+)\]\(https://github\.com/sillsdev/fieldworks-parser-conformance/issues/(\d+)")


def stray(text: str) -> list:
    """Lines that read as a table row but belong to no table, so no other check sees them."""
    found, inside, verdicts = [], False, False
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith(("| # | Construct |", "| Row |")):
            inside, verdicts = True, verdicts or line.startswith("| Row |")
            continue
        inside = inside and line.startswith("|")
        if line.startswith("#"):
            verdicts = False
        elif not inside and (ROW.match(line) or (verdicts and "|" in line)):
            found.append(f"line {number}: a row outside its table (after a blank line, or no leading '|')")
    return found


def table(text: str, header: str) -> list:
    """The body rows of the first table whose header line starts with `header`."""
    rows, inside = [], False
    for line in text.splitlines():
        if line.startswith(header):
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not line.startswith("|---"):
            rows.append(cells(line))
    return rows


def problems(text: str) -> list:
    found = stray(text)
    found += [f"link labelled #{label} points at issue {url}" for label, url in FPC_LINK.findall(text) if label != url]
    shapes = table(text, "| # | Construct |")
    verdicts = table(text, "| Row |")
    if not shapes:
        return ["no table of shapes (header '| # | Construct |')"]
    numbered = [row[0] for row in shapes if not row[1].startswith("~~")]
    for number in numbered:
        if not any(v[0] == number for v in verdicts):
            found.append(f"row {number} has no verdict")
    for row in verdicts:
        if len(row) != 5:
            found.append(f"verdict row {row[0]}: needs 5 cells, has {len(row)}")
            continue
        number, part, verdict, reason, link = row
        where = f"row {number} ({part})"
        if number not in numbered:
            found.append(f"{where}: no such row in the table of shapes")
        if verdict not in VERDICTS:
            found.append(f"{where}: verdict '{verdict}' is not one of {', '.join(VERDICTS)}")
        elif verdict == "don't care":
            if reason in ("", "-"):
                found.append(f"{where}: don't care needs a reason")
        elif not TICKET.search(link):
            found.append(f"{where}: {verdict} needs an LT key or an fpc issue link")
    return found


def main() -> int:
    found = problems(DOC.read_text(encoding="utf-8"))
    for item in found:
        print(item)
    print(f"verdicts: {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
