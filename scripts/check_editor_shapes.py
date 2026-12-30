#!/usr/bin/env python3
"""Every grammar must be representable in the FieldWorks application editors as well as HCLoader.cs (ADR 0004).

Two constraints are enforced on every counted grammar.xml:
  1. AffixRuleFormulaControl quantifier gap (AffixRuleFormulaControl.cs:115-124 vs HCLoader.cs:1383-1488):
     A multi-column <MorphologicalSubrule> (> 1 <PhoneticSequence> column in <MorphologicalInput>) cannot carry an
     <OptionalSegmentSequence> quantifier other than a featureless `any` wildcard (`min="0"|"1"`, `max="-1"`).
     Plain 1-column prefixes/suffixes/reduplications (folded from PhEnvironment, HCLoader.cs:1490-1658) and plain
     2-column infixes (`CopyFromInput(left), InsertSegments, CopyFromInput(right)`, HCLoader.cs:1574-1598) are allowed.
     Synthetic cell-partitioning features (`cell`, `outercell`, `innercell`, ...) added by merged grammars are ignored
     when checking whether a FeatureNaturalClass is featureless `any`.
  2. MetaRuleFormulaControl inverted switch indices (MetaRuleFormulaControl.cs:212-222 vs HCLoader.cs:2152-2196):
     In normal FieldWorks/XML metathesis order (`LeftEnv -> LeftSwitch -> RightSwitch -> RightEnv`), HCLoader names the
     later node `leftSwitch` and the earlier node `rightSwitch`. A <MetathesisRule> where `leftSwitch` appears before
     `rightSwitch` in <StructuralDescription>/<PhoneticTemplate>/<PhoneticSequence> cannot be authored in the editor.

Standard library only.
"""
import re
import sys
import xml.etree.ElementTree as ET

from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id

CELL_FEATURE = re.compile(r"^(?:outer|inner)*cell(?:_.*)?$")


def is_cell_feature(feature_id: str) -> bool:
    return bool(CELL_FEATURE.fullmatch(feature_id))


def is_plain_infix(subrule: ET.Element, seqs: list) -> bool:
    """True for a 2-column infix folded from a Lexicon Edit PhEnvironment (HCLoader.cs:1574-1598)."""
    if len(seqs) != 2:
        return False
    left_id, right_id = seqs[0].get("id"), seqs[1].get("id")
    if not left_id or not right_id:
        return False
    output = subrule.find("MorphologicalOutput")
    if output is None:
        return False
    children = list(output)
    return (
        [c.tag for c in children] == ["CopyFromInput", "InsertSegments", "CopyFromInput"]
        and children[0].get("index") == left_id
        and children[2].get("index") == right_id
    )


def is_featureless_any(opt: ET.Element, nc_map: dict) -> bool:
    """True when <OptionalSegmentSequence> is `min="0"|"1" max="-1"` over a featureless `any` FeatureNaturalClass."""
    mn = opt.get("min", "0")
    mx = opt.get("max", "1")
    if (mn, mx) not in (("0", "-1"), ("1", "-1")):
        return False
    children = list(opt)
    if len(children) != 1 or children[0].tag != "SimpleContext":
        return False
    nc_id = children[0].get("naturalClass")
    nc = nc_map.get(nc_id)
    if nc is None or nc.tag != "FeatureNaturalClass":
        return False
    return all(is_cell_feature(fv.get("feature", "")) for fv in nc.findall("FeatureValue"))


def grammar_problems(root: ET.Element, fid: str = "<grammar>") -> list:
    """Return human-readable editor-realizability problems for a parsed grammar.xml root."""
    problems = []
    nc_map = {}
    for tag in ("FeatureNaturalClass", "SegmentNaturalClass"):
        for nc in root.iter(tag):
            nc_id = nc.get("id")
            if nc_id:
                nc_map[nc_id] = nc

    for mr in root.iter("MorphologicalRule"):
        mr_id = mr.get("id") or "<unnamed>"
        for sr in mr.iter("MorphologicalSubrule"):
            sr_id = sr.get("id") or "<unnamed>"
            mi = sr.find("MorphologicalInput")
            if mi is None:
                continue
            seqs = mi.findall("PhoneticSequence")
            if len(seqs) <= 1 or is_plain_infix(sr, seqs):
                continue
            for seq in seqs:
                seq_id = seq.get("id") or "<unnamed>"
                for opt in seq.iter("OptionalSegmentSequence"):
                    if not is_featureless_any(opt, nc_map):
                        mn = opt.get("min", "0")
                        mx = opt.get("max", "1")
                        problems.append(
                            f"{fid}: rule {mr_id} subrule {sr_id} column {seq_id} uses "
                            f"OptionalSegmentSequence(min={mn!r}, max={mx!r}) that is not a featureless any wildcard; "
                            f"AffixRuleFormulaControl.cs:115-124 cannot author PhIterationContext quantifiers "
                            f"on multi-column MoAffixProcess rules (amended ADR 0004)"
                        )

    for mr in root.iter("MetathesisRule"):
        mr_id = mr.get("id") or "<unnamed>"
        lsw = mr.get("leftSwitch")
        rsw = mr.get("rightSwitch")
        ps = mr.find("./StructuralDescription/PhoneticTemplate/PhoneticSequence")
        if ps is None or not lsw or not rsw:
            continue
        ids = [c.get("id") for c in ps]
        if lsw in ids and rsw in ids:
            li, ri = ids.index(lsw), ids.index(rsw)
            if li < ri:
                problems.append(
                    f"{fid}: metathesis rule {mr_id} has inverted switch indices "
                    f"(leftSwitch={lsw!r} at position {li} before rightSwitch={rsw!r} at position {ri}); "
                    f"MetaRuleFormulaControl.cs:212-222 enforces LeftEnv -> LeftSwitch -> RightSwitch -> RightEnv, "
                    f"which HCLoader.cs:2152-2196 emits with leftSwitch naming the later node (amended ADR 0004)"
                )

    return problems


def main() -> int:
    problems = []
    for directory in list(fixture_dirs(ROOT)) + list(fixture_dirs(ROOT, groups=(STRESS_GROUP,))):
        fid = fixture_id(directory)
        grammar = ET.parse(directory / "grammar.xml").getroot()
        problems.extend(grammar_problems(grammar, fid))
    for problem in problems:
        print(problem)
    print(f"editor shapes: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
