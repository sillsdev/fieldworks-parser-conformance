#!/usr/bin/env python3
"""docs/grammars.md must match the generator output byte-for-byte, and stress/README.md must list every stress
fixture on disk.

docs/grammars.md is generated 100% by scripts/gen_grammars_md.py (via `suite.py fix`). The table in
stress/README.md must have one "| `name` |" row per stress fixture, and every stress fixture must start
`# kind: stress` without `fieldworks_producible:`.

The XAmple subset is every grammar with no phonological features and no phonological rules, computed from
grammar.xml: no SymbolicFeature or ComplexFeature under PhonologicalFeatureSystem, no SegmentDefinition with a
FeatureValue, and no PhonologicalRule or MetathesisRule.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id, load_words

STRESS_ROW = re.compile(r"^\| `([^`]+)` \|", re.M)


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


def needs_morpher_settings(data: dict) -> bool:
    """True when words.yaml sets morpher: at top level or inside any variants: entry."""
    return bool(data.get("morpher")) or any(
        isinstance(v, dict) and v.get("morpher") for v in (data.get("variants") or [])
    )


def xample_subset(directories: list, root: Path = ROOT) -> dict:
    """fixture id -> needs morpher-settings, for every grammar in the XAmple subset."""
    subset = {}
    for d in directories:
        features, rules = xample_features_and_rules(d / "grammar.xml")
        if not features and not rules:
            subset[fixture_id(d, root)] = needs_morpher_settings(load_words(d / "words.yaml"))
    return subset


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
    for problem in problems:
        print(problem)
    print(
        f"grammars.md: {len(on_disk)} fixtures; "
        f"{stress} stress fixtures; {len(problems)} problems"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
