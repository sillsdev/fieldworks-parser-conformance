"""Grade an engine's declined-rule reports against declined-rules.tsv (PROTOCOL.md section 15).

    python3 scripts/compare_declined.py [--capabilities LIST] [--timeout SECONDS] <engine command ...>

Runs `<engine command ...> rule-diagnostics <grammar.xml> <output.tsv>` on every test case, those with no listed rule
included, and exits 1 on any difference. `--capabilities` is the engine's set (PROTOCOL.md section 5, default
`phonology`; `""` for a purely morphotactic engine): a test case that needs `phonology` is then skipped. A test case
whose command runs longer than `--timeout` seconds (default 60) is a problem. Standard library only.
"""
import argparse
import math
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from declined import HEADER, SHAPES, TSV
from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id, read_text

SEVERITIES = ("warning", "error")
TIMEOUT = 60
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
    problems, seen, reported = [], set(), set()
    for line in output.splitlines():
        if not line.strip():
            continue
        columns = line.split("\t")
        if len(columns) != 4:
            problems.append(f"{case}: a line has {len(columns)} columns, not 4: {line!r}")
            continue
        rule, severity, shape, message = columns
        if rule in reported:
            problems.append(f"{case}: {rule} is reported on more than one line")
        reported.add(rule)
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


def needs_phonology(grammar: Path) -> bool:
    """PROTOCOL.md section 5: the grammar holds a phonological or metathesis rule."""
    root = ET.parse(grammar).getroot()
    return any(next(root.iter(tag), None) is not None for tag in ("PhonologicalRule", "MetathesisRule"))


def run(command: list, root=ROOT, capabilities=("phonology",), timeout: float = TIMEOUT) -> tuple:
    """(problem lines, skipped test case ids)."""
    expected = listed(root / TSV)
    problems, skipped = [], []
    with tempfile.TemporaryDirectory() as scratch:
        output = Path(scratch) / "diagnostics.tsv"
        for directory in fixture_dirs(root) + fixture_dirs(root, groups=(STRESS_GROUP,)):
            case = fixture_id(directory, root)
            grammar = directory / "grammar.xml"
            if "phonology" not in capabilities and needs_phonology(grammar):
                skipped.append(case)
                continue
            output.unlink(missing_ok=True)
            try:
                done = subprocess.run([*command, "rule-diagnostics", str(grammar), str(output)], timeout=timeout)
            except subprocess.TimeoutExpired:
                problems.append(f"{case}: the engine did not finish in {timeout:g} seconds")
                continue
            if done.returncode or not output.is_file():
                problems.append(f"{case}: the engine exited {done.returncode} or wrote no output")
                continue
            try:
                text = read_text(output)
            except UnicodeDecodeError:
                problems.append(f"{case}: the output is not UTF-8")
                continue
            problems += compare(case, expected.get(case, {}), text)
    return problems, skipped


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--capabilities", default="phonology", help="comma-separated, as in PROTOCOL.md section 5")
    parser.add_argument("--timeout", type=float, default=TIMEOUT, help="seconds per test case")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="the engine command")
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        print(f"error: --timeout must be a positive finite number, got {args.timeout!r}", file=sys.stderr)
        return 2
    command = args.command[1:] if args.command and args.command[0] == "--" else args.command
    if not command:
        print(__doc__)
        return 2
    problems, skipped = run(command, capabilities=[c.strip() for c in args.capabilities.split(",") if c.strip()],
                            timeout=args.timeout)
    for case in skipped:
        print(f"SKIPPED {case} (needs phonology)")
    for problem in problems:
        print(problem)
    print(f"declined rules: {len(problems)} problem(s), {len(skipped)} test case(s) skipped")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
