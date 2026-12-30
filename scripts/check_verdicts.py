#!/usr/bin/env python3
"""Every shape FieldWorks cannot write has a verdict (ADR 0013, fpc#266).

docs/fieldworks-cannot-say.md holds one merged table of unwritable shapes and verdicts keyed by row number:
`| # | Construct | HCLoader / Editor | Verdict | Why / Ticket |`. A struck row needs no verdict. A single-verdict row
uses `FieldWorks bug`, `don't care`, or `uncertain`; a multi-part row lists `<part>: <verdict>` items separated by `;`
with matching `<part>: <reason/ticket>` items in `Why / Ticket`. A bug or uncertain verdict links a Jira key or an fpc
issue; a don't care gives a reason. A duplicate row number, a row outside the table, and an fpc link whose label and
URL numbers differ fail too. Standard library only.
"""
import re
import sys

from suite import ROOT

DOC = ROOT / "docs" / "fieldworks-cannot-say.md"
HEADER = "| # | Construct | HCLoader / Editor | Verdict | Why / Ticket |"
VERDICTS = ("FieldWorks bug", "don't care", "uncertain")
TICKET = re.compile(r"\bLT-\d+\b|https://github\.com/sillsdev/fieldworks-parser-conformance/issues/\d+")


def cells(line: str) -> list:
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


ROW = re.compile(r"\s*\|?\s*\d+\s*\|")
FPC_LINK = re.compile(r"\[(?:fpc)?#(\d+)\]\(https://github\.com/sillsdev/fieldworks-parser-conformance/issues/(\d+)")


def stray(text: str) -> list:
    """Lines that read as a table row but belong to no table, so no other check sees them."""
    found, inside = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith(HEADER):
            inside = True
            continue
        inside = inside and line.startswith("|")
        if not inside and ROW.match(line):
            found.append(f"line {number}: a row outside its table (after a blank line, or no leading '|')")
    return found


def table(text: str, header: str = HEADER) -> list:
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


def check_verdict(where: str, verdict: str, detail: str, found: list) -> None:
    if verdict not in VERDICTS:
        found.append(f"{where}: verdict '{verdict}' is not one of {', '.join(VERDICTS)}")
    elif verdict == "don't care":
        if detail in ("", "-"):
            found.append(f"{where}: don't care needs a reason")
    elif not TICKET.search(detail):
        found.append(f"{where}: {verdict} needs an LT key or an fpc issue link")


def parse_parts(text: str) -> list:
    """Parse `part: value; part: value` items into a list of (part, value)."""
    parts = []
    for item in text.split(";"):
        label, sep, value = item.partition(":")
        if not sep or not label.strip():
            return []
        parts.append((label.strip(), value.strip()))
    return parts


def problems(text: str) -> list:
    found = stray(text)
    found += [f"link labelled #{label} points at issue {url}" for label, url in FPC_LINK.findall(text) if label != url]
    rows = table(text, HEADER)
    if not rows:
        return [f"no table of shapes (header '{HEADER}')"]
    seen = set()
    for row in rows:
        if len(row) != 5:
            found.append(f"row {row[0]}: needs 5 cells, has {len(row)}")
            continue
        number, construct, _loader, verdict_cell, why_cell = row
        if not number.isdigit():
            found.append(f"row '{number}': row number must be digits")
            continue
        if number in seen:
            found.append(f"row {number}: duplicate row number")
            continue
        seen.add(number)
        if construct.startswith("~~"):
            continue
        if ";" in verdict_cell or ":" in verdict_cell:
            v_parts = parse_parts(verdict_cell)
            w_parts = parse_parts(why_cell)
            if not v_parts:
                found.append(f"row {number}: multi-part Verdict must use 'part: verdict; ...'")
                continue
            if not w_parts:
                found.append(f"row {number}: multi-part Why / Ticket must use 'part: reason; ...'")
                continue
            v_labels = [p for p, _ in v_parts]
            w_labels = [p for p, _ in w_parts]
            if v_labels != w_labels:
                found.append(f"row {number}: Verdict parts {v_labels} do not match Why / Ticket parts {w_labels}")
                continue
            for (part, verdict), (_, detail) in zip(v_parts, w_parts):
                check_verdict(f"row {number} ({part})", verdict, detail, found)
        else:
            check_verdict(f"row {number} (all)", verdict_cell, why_cell, found)
    return found


def main() -> int:
    found = problems(DOC.read_text(encoding="utf-8"))
    for item in found:
        print(item)
    print(f"verdicts: {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
