#!/usr/bin/env python3
"""docs/grammars.md must match the generator output byte-for-byte, and stress/README.md, docs/README.md, and
README.md must agree with the directories on disk.

docs/grammars.md is generated 100% by scripts/gen_grammars_md.py (via `suite.py fix`). The table in
stress/README.md must have one "| `name` |" row per stress fixture, and its witness count sentence plus the
counts in docs/README.md and README.md must match the disk. Every stress fixture must start `# kind: stress`.

The XAmple subset is every grammar with no phonological features and no phonological rules, computed from
grammar.xml: no SymbolicFeature or ComplexFeature under PhonologicalFeatureSystem, no SegmentDefinition with a
FeatureValue, and no PhonologicalRule or MetathesisRule.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id

STRESS_ROW = re.compile(r"^\| `([^`]+)` \|", re.M)
WITNESS_SENTENCE = re.compile(r"\*\*(\d+) of (\d+) stress test cases carry a FieldWorks witness\*\*")


def compare(label: str, listed: list, on_disk: set, problems: list) -> None:
    for name in sorted(on_disk - set(listed)):
        problems.append(f"fixture not listed in {label}: {name}")
    for name in sorted(set(listed) - on_disk):
        problems.append(f"{label} lists a fixture that does not exist: {name}")
    for name in sorted({n for n in listed if listed.count(n) > 1}):
        problems.append(f"{label} lists {name} more than once")


def check_stress_docs(problems: list) -> int:
    directories = fixture_dirs(groups=(STRESS_GROUP,))
    on_disk = {fixture_id(d) for d in directories}
    readme = (ROOT / "stress" / "README.md").read_text(encoding="utf-8")
    rows = [f"stress/edge-cases/{name}" for name in STRESS_ROW.findall(readme)]
    compare("stress/README.md (table)", rows, on_disk, problems)
    docs_readme = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
    for pattern in (r"^stress/\s+(\d+) timing", r"^The (\d+) timing grammars in `stress/`"):
        said = re.search(pattern, docs_readme, re.M)
        if not said or int(said.group(1)) != len(on_disk):
            problems.append(f"docs/README.md must say {len(on_disk)} stress grammars (pattern {pattern!r})")
    witnesses = sum(1 for d in directories if (d / "fieldworks").is_dir())
    claim = WITNESS_SENTENCE.search(readme)
    if not claim:
        problems.append("stress/README.md must say '**N of M stress test cases carry a FieldWorks witness**'")
    elif (int(claim.group(1)), int(claim.group(2))) != (witnesses, len(on_disk)):
        problems.append(
            f"stress/README.md says {claim.group(1)} of {claim.group(2)} stress test cases carry a witness; "
            f"the disk has {witnesses} of {len(on_disk)}"
        )
    for d in directories:
        words = (d / "words.yaml").read_text(encoding="utf-8-sig")
        if not words.startswith("# kind: stress"):
            problems.append(f"{fixture_id(d)}/words.yaml must start with '# kind: stress'")
        if re.search(r"^fieldworks_producible:", words, re.M):
            problems.append(f"{fixture_id(d)}/words.yaml must not carry fieldworks_producible (ADR 0004)")
    return len(on_disk)


def xample_features_and_rules(grammar: Path) -> tuple:
    """(has phonological features, has phonological rules) for one grammar.xml."""
    root = ET.parse(grammar).getroot()
    features = any(
        feature.tag in ("SymbolicFeature", "ComplexFeature")
        for system in root.iter("PhonologicalFeatureSystem")
        for feature in system.iter()
    ) or any(segment.find(".//FeatureValue") is not None for segment in root.iter("SegmentDefinition"))
    rules = any(True for tag in ("PhonologicalRule", "MetathesisRule") for _ in root.iter(tag))
    return features, rules


def xample_subset(directories: list, root: Path = ROOT) -> dict:
    """fixture id -> needs morpher-settings, for every grammar in the XAmple subset."""
    subset = {}
    for d in directories:
        features, rules = xample_features_and_rules(d / "grammar.xml")
        if not features and not rules:
            words = (d / "words.yaml").read_text(encoding="utf-8-sig")
            subset[fixture_id(d, root)] = re.search(r"^morpher:", words, re.M) is not None
    return subset


NUMBERS_LINE = re.compile(
    r"\*\*(\d+) conformance grammars\*\* \((\d+) languages, (\d+) edge cases\)"
    r".*?\*\*(\d+) stress grammars\*\*.*?\*\*(\d+) FieldWorks witnesses\*\*"
)
XAMPLE_README_ROW = re.compile(r"^\|\s*XAmple\s*\|[^|\n]*?the (\d+) conformance and (\d+) stress grammars", re.M)


def check_readme_numbers(problems: list, xample_counts: tuple = None) -> None:
    """The numbers line and XAmple row of the root README must match the disk."""
    conformance = fixture_dirs()
    groups = [fixture_id(d).split("/")[0] for d in conformance]
    stress = fixture_dirs(groups=(STRESS_GROUP,))
    actual = (
        len(conformance),
        groups.count("languages"),
        groups.count("edge-cases"),
        len(stress),
        sum(1 for d in conformance + stress if (d / "fieldworks").is_dir()),
    )
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    line = NUMBERS_LINE.search(readme)
    if not line:
        problems.append(
            "README.md needs a numbers line: '**N conformance grammars** (N languages, N edge cases) "
            "· **N stress grammars** · **N FieldWorks witnesses**'"
        )
    else:
        said = tuple(int(n) for n in line.groups())
        if said != actual:
            labels = ("conformance grammars", "languages", "edge cases", "stress grammars", "FieldWorks witnesses")
            for label, s, a in zip(labels, said, actual):
                if s != a:
                    problems.append(f"README.md numbers line says {s} {label}; the disk has {a}")
    if xample_counts is not None:
        row = XAMPLE_README_ROW.search(readme)
        if not row:
            problems.append(
                f"README.md XAmple row must say 'the {xample_counts[0]} conformance and {xample_counts[1]} stress grammars'"
            )
        elif (int(row.group(1)), int(row.group(2))) != xample_counts:
            problems.append(
                f"README.md XAmple row says {row.group(1)} conformance and {row.group(2)} stress grammars; "
                f"the disk has {xample_counts[0]} and {xample_counts[1]}"
            )


def main() -> int:
    import gen_grammars_md

    grammars_path = ROOT / "docs" / "grammars.md"
    actual = grammars_path.read_text(encoding="utf-8") if grammars_path.is_file() else ""
    expected = gen_grammars_md.render(ROOT)
    problems = []
    if actual != expected:
        problems.append("docs/grammars.md does not match generator output; run: python3 scripts/suite.py fix")
    on_disk = fixture_dirs()
    stress = check_stress_docs(problems)
    xample_counts = (
        len(xample_subset(on_disk)),
        len(xample_subset(fixture_dirs(groups=(STRESS_GROUP,)))),
    )
    check_readme_numbers(problems, xample_counts)
    for problem in problems:
        print(problem)
    print(
        f"grammars.md: {len(on_disk)} fixtures; "
        f"{stress} stress fixtures; {len(problems)} problems"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
