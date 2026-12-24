"""Grade an engine's declined-rule reports against declined-rules.tsv (PROTOCOL.md section 15).

    python3 scripts/compare_declined.py <engine command ...>

Runs `<engine command ...> rule-diagnostics <grammar.xml> <output.tsv>` on every test case, those with no listed rule
included, and exits 1 on any difference. Standard library only.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from declined import HEADER, SHAPES, TSV
from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id, read_text

SEVERITIES = ("warning", "error")
REQUEST_URLS = {shape.name: shape.request_url for shape in SHAPES}


def listed(path=ROOT / TSV) -> dict:
    """{case: {rule: shape}} from declined-rules.tsv."""
    found = {}
    for line in read_text(path).splitlines()[1:]:
        case, rule, shape = line.split("\t", len(HEADER) - 1)
        found.setdefault(case, {})[rule] = shape
    return found


def compare(case: str, expected: dict, output: str) -> list:
    """Problem lines for one test case. `expected` is {rule: shape}; `output` is the engine's TSV."""
    problems, seen = [], set()
    for line in output.splitlines():
        if not line.strip():
            continue
        columns = line.split("\t")
        if len(columns) != 4:
            problems.append(f"{case}: a line has {len(columns)} columns, not 4: {line!r}")
            continue
        rule, severity, shape, message = columns
        if rule not in expected:
            problems.append(f"{case}: {rule} is reported and is not a declined rule")
            continue
        seen.add(rule)
        if severity not in SEVERITIES:
            problems.append(f"{case}: {rule} has severity {severity!r}, not {' or '.join(SEVERITIES)}")
        if shape != expected[rule]:
            problems.append(f"{case}: {rule} has shape {shape!r}, not {expected[rule]!r}")
        url = REQUEST_URLS[expected[rule]]
        if url not in message:
            problems.append(f"{case}: {rule}'s message does not contain the request URL {url}")
        if not message.replace(url, "").strip():
            problems.append(f"{case}: {rule} names no alternative (the message is empty but for the URL)")
    problems += [f"{case}: {rule} ({expected[rule]}) is not reported" for rule in sorted(set(expected) - seen)]
    return problems


def run(command: list, root=ROOT) -> list:
    expected = listed(root / TSV)
    problems = []
    with tempfile.TemporaryDirectory() as scratch:
        output = Path(scratch) / "diagnostics.tsv"
        for directory in fixture_dirs(root) + fixture_dirs(root, groups=(STRESS_GROUP,)):
            case = fixture_id(directory, root)
            output.unlink(missing_ok=True)
            done = subprocess.run([*command, "rule-diagnostics", str(directory / "grammar.xml"), str(output)])
            if done.returncode or not output.is_file():
                problems.append(f"{case}: the engine exited {done.returncode} or wrote no output")
                continue
            problems += compare(case, expected.get(case, {}), read_text(output))
    return problems


def main(argv=None) -> int:
    command = sys.argv[1:] if argv is None else argv
    if not command:
        print(__doc__)
        return 2
    problems = run(command)
    for problem in problems:
        print(problem)
    print(f"declined rules: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
