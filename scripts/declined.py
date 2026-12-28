"""Declined rules (ADR 0014): the rules of the suite's grammars that have a shape a parser is not asked to support.

SHAPES is the one table of declined shapes: a shape is added by adding a row. `suite.py fix` writes declined-shapes.tsv
from it (`render_shapes()`) and declined-rules.tsv from the grammars (`render(rows())`); `suite.py check` compares both.
A sound is a segment or a natural class. Boundary markers and optional or repeated groups are not counted.
Standard library only.
"""
import itertools
import unicodedata
import xml.etree.ElementTree as ET
from typing import Callable, NamedTuple

from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id

TSV = "declined-rules.tsv"
HEADER = ("case", "rule", "shape")
SHAPES_TSV = "declined-shapes.tsv"
SHAPES_HEADER = ("shape", "looks_like", "reason", "alternative", "request_url")
# Where a user asks for a declined rule: the form of .github/ISSUE_TEMPLATE/declined-rule.yml.
REQUEST_URL = "https://github.com/sillsdev/fieldworks-parser-conformance/issues/new?template=declined-rule.yml"


class Slot(NamedTuple):
    members: frozenset  # segment IDs that can match this sound slot
    alphas: tuple = ()  # ((var_id, feat_id, polarity), ...)


class SubruleInfo(NamedTuple):
    input_elements: int  # raw element count in PhoneticInput/PhoneticSequence (boundary markers included)
    before_count: int
    after_count: int
    before_slots: list  # [Slot, ...]
    after_slots: list  # [Slot, ...]
    simultaneous: bool
    segments: dict  # {seg_id: {feat_id: frozenset(sym_ids)}}
    feat_syms: dict  # {feat_id: tuple(sym_ids)}


class Shape(NamedTuple):
    name: str
    applies: Callable  # (SubruleInfo) -> bool
    looks_like: str
    reason: str
    alternative: str
    request_url: str = REQUEST_URL


def _slot_ok(seg_feats: dict, alphas: tuple, binding: dict) -> bool:
    for var, feat, polarity in alphas:
        svals = seg_feats.get(feat)
        if not svals:
            return False
        val = binding[var]
        if polarity == "minus":
            if not any(sv != val for sv in svals):
                return False
        elif val not in svals:
            return False
    return True


def _can_overlap(before_slots: list, after_slots: list, simultaneous: bool, segments: dict, feat_syms: dict) -> bool:
    """Whether `after_slots` (or `before_slots` when simultaneous) can overlap itself under a joint binding."""
    n, m = len(before_slots), len(after_slots)
    after_shifts = [k for k in range(1, m) if all(after_slots[i].members & after_slots[i + k].members for i in range(m - k))]
    before_shifts = ([k for k in range(1, n) if all(before_slots[i].members & before_slots[i + k].members for i in range(n - k))]
                     if simultaneous else [])
    if not after_shifts and not before_shifts:
        return False
    all_slots = before_slots + after_slots
    var_feats = {}
    for slot in all_slots:
        for var, feat, _ in slot.alphas:
            var_feats[var] = feat
    if not var_feats:
        return True
    vars_list = list(var_feats)
    domains = []
    for var in vars_list:
        syms = feat_syms.get(var_feats[var], ())
        if not syms:
            return True
        candidates = set(syms)
        for slot in all_slots:
            for v, f, pol in slot.alphas:
                if v != var:
                    continue
                if pol == "plus":
                    allowed = set()
                    for sid in slot.members:
                        allowed.update(segments[sid].get(f, ()))
                    candidates &= allowed
        domain = tuple(s for s in syms if s in candidates)
        if not domain:
            return False
        domains.append(domain)
    total = 1
    for domain in domains:
        total *= len(domain)
    if total > 4096:
        return True
    valid_after = set()
    valid_before = set()
    for combo in itertools.product(*domains):
        binding = dict(zip(vars_list, combo))
        b_sets = tuple(frozenset(sid for sid in slot.members if _slot_ok(segments[sid], slot.alphas, binding))
                       for slot in before_slots)
        if not all(b_sets):
            continue
        a_sets = tuple(frozenset(sid for sid in slot.members if _slot_ok(segments[sid], slot.alphas, binding))
                       for slot in after_slots)
        if not all(a_sets):
            continue
        valid_after.add(a_sets)
        if simultaneous:
            valid_before.add(b_sets)
    for k in after_shifts:
        for b1 in valid_after:
            for b2 in valid_after:
                if all(b2[i] & b1[i + k] for i in range(m - k)):
                    return True
    for k in before_shifts:
        for b1 in valid_before:
            for b2 in valid_before:
                if all(b2[i] & b1[i + k] for i in range(n - k)):
                    return True
    return False


def _change_many_overlap(info: SubruleInfo) -> bool:
    if info.before_count < 2 or info.after_count < 2:
        return False
    return _can_overlap(info.before_slots, info.after_slots, info.simultaneous, info.segments, info.feat_syms)


def _merge_overlap(info: SubruleInfo) -> bool:
    if not info.simultaneous or info.before_count < 2 or info.after_count != 1:
        return False
    return _can_overlap(info.before_slots, info.after_slots, info.simultaneous, info.segments, info.feat_syms)


SHAPES = (
    # A boundary-only input has elements, so it is not an empty input.
    Shape("insert-many", lambda info: info.input_elements == 0 and info.after_count >= 2,
          "An empty input and two or more sounds in an output: 0 > dd / # _",
          "C# HermitCrab generates the word and can give no parse for it (sillsdev/machine#739).",
          "Insert one sound per rule: 0 > dd / # _ becomes 0 > d / # _, then 0 > d / # _ d."),
    Shape("change-many-overlap", _change_many_overlap,
          "Two or more sounds changed to two or more sounds that can overlap themselves "
          "(in the output, or in the input when simultaneous): bb > pp, ab > dd, or simultaneous aa > db",
          "C# HermitCrab generates the word and can give no parse for it (sillsdev/machine#727, sillsdev/machine#691).",
          "Split into one rule per sound in order, each with context "
          "(for example, bb > pp becomes b > p / _ b, then b > p / p _)."),
    Shape("merge-overlap", _merge_overlap,
          "A simultaneous rule that merges two or more sounds into one and whose input can overlap itself: "
          "simultaneous aa > d",
          "C# HermitCrab writes a wrong word where two matches overlap and, at its default setting, can give no parse "
          "for it (sillsdev/machine#742).",
          "Write one rule per environment, in the same order, and one per value of the feature if the input uses an "
          "alpha variable. Make each rule iterative: left to right, or right to left if its right environment can match "
          "an input sound (try both if both its left and right environments can). The words change: aaa becomes da (left to right) or ad."),
)


def _nfd(text: str) -> str:
    return unicodedata.normalize("NFD", text)


def _segment_spellings(root) -> dict:
    """{table id: [spellings of its active segments, longest first]}."""
    return {
        table.get("id"): sorted(
            (_nfd(r.text or "") for d in table.iter("SegmentDefinition")
             if d.get("isActive") != "no" for r in d.iter("Representation")),
            key=len, reverse=True,
        )
        for table in root.iter("CharacterDefinitionTable")
    }


def _segment_spelling_ids(root) -> dict:
    """{table id: {nfd spelling: frozenset(seg_ids)}} for active segment definitions."""
    tables = {}
    for table in root.iter("CharacterDefinitionTable"):
        mapping = {}
        for sd in table.iter("SegmentDefinition"):
            if sd.get("isActive") == "no":
                continue
            sid = sd.get("id")
            for rep in sd.iter("Representation"):
                spelling = _nfd(rep.text or "")
                if spelling:
                    mapping.setdefault(spelling, set()).add(sid)
        tables[table.get("id")] = {k: frozenset(v) for k, v in mapping.items()}
    return tables


def _inventory(root) -> tuple:
    """(feat_syms, segments, natural_classes) for active definitions."""
    feat_syms = {
        sf.get("id"): tuple(s.get("id") for s in sf.findall("Symbols/Symbol") if s.get("isActive") != "no")
        for sf in root.iter("SymbolicFeature")
        if sf.get("isActive") != "no"
    }
    has_features = any(sf.get("isActive") != "no" for system in root.iter("PhonologicalFeatureSystem")
                       if system.get("isActive") != "no" for sf in system if sf.tag.endswith("Feature"))
    segments = {}
    for sd in root.iter("SegmentDefinition"):
        if sd.get("isActive") == "no":
            continue
        if not has_features:
            # HermitCrab CharacterDefinitionTable.cs:100-107: in a grammar without phonological features a segment's
            # only feature is its spelling, so a SegmentNaturalClass matches just the segments it lists.
            segments[sd.get("id")] = {"strRep": frozenset(_nfd(r.text or "") for r in sd.iter("Representation"))}
            continue
        feats = {}
        for fv in sd.findall("FeatureValue"):
            if fv.get("isActive") == "no":
                continue
            sv = (fv.get("symbolValues") or "").split()
            if sv:
                feats[fv.get("feature")] = frozenset(sv)
        segments[sd.get("id")] = feats
    natural_classes = {}
    for snc in root.iter("SegmentNaturalClass"):
        if snc.get("isActive") == "no":
            continue
        # HermitCrab SegmentNaturalClass.cs:15-26 computes FeatureStruct.Union of its members.
        member_feats = [segments[s.get("segment")] for s in snc.findall("Segment") if s.get("segment") in segments]
        if not member_feats:
            req = {}
        else:
            common = set(member_feats[0]).intersection(*member_feats[1:])
            req = {fid: frozenset().union(*(mf[fid] for mf in member_feats)) for fid in common}
        natural_classes[snc.get("id")] = req
    for fnc in root.iter("FeatureNaturalClass"):
        if fnc.get("isActive") == "no":
            continue
        req = {}
        for fv in fnc.findall("FeatureValue"):
            if fv.get("isActive") == "no":
                continue
            sv = (fv.get("symbolValues") or "").split()
            if sv:
                req[fv.get("feature")] = frozenset(sv)
        natural_classes[fnc.get("id")] = req
    return feat_syms, segments, natural_classes


def _boundary_spellings(root) -> list:
    return sorted((_nfd(r.text or "") for d in root.iter("BoundaryDefinition") for r in d.iter("Representation")), key=len, reverse=True)


def _count_shape(text: str, segments: list, boundaries: list) -> int:
    """The sounds of a `Segments` string: longest match, boundaries skipped."""
    text, found, at = _nfd(text), 0, 0
    while at < len(text):
        boundary = next((b for b in boundaries if b and text.startswith(b, at)), "")
        segment = next((s for s in segments if s and text.startswith(s, at)), "")
        if len(boundary) > len(segment):
            at += len(boundary)
            continue
        found += 1
        at += len(segment) or 1
    return found


def _shape_slots(text: str, spelling_ids: dict, boundaries: list) -> list:
    """The Slot list of a `Segments` string: longest match, boundaries skipped."""
    text, found, at = _nfd(text), [], 0
    spellings = sorted(spelling_ids, key=len, reverse=True)
    while at < len(text):
        boundary = next((b for b in boundaries if b and text.startswith(b, at)), "")
        segment = next((s for s in spellings if s and text.startswith(s, at)), "")
        if len(boundary) > len(segment):
            at += len(boundary)
            continue
        found.append(Slot(spelling_ids[segment] if segment else frozenset()))
        at += len(segment) or 1
    return found


def _sequence(parent, tag: str) -> list:
    sequence = parent.find(f"{tag}/PhoneticSequence")
    return [] if sequence is None else list(sequence)


def rule_shapes(root) -> list:
    """[(rule id, shape name)] of one parsed grammar. A rule that no active stratum names, and an inactive rule or
    subrule, is not loaded and is not judged."""
    spellings, boundaries = _segment_spellings(root), _boundary_spellings(root)
    spelling_ids = _segment_spelling_ids(root)
    every = sorted((s for table in spellings.values() for s in table), key=len, reverse=True)
    every_ids = {}
    for table in spelling_ids.values():
        for k, v in table.items():
            every_ids[k] = every_ids.get(k, frozenset()) | v
    feat_syms, segments, natural_classes = _inventory(root)

    def sounds(elements, default_spellings: list) -> int:
        total = 0
        for element in elements:
            if element.tag in ("Segment", "SimpleContext"):
                total += 1
            elif element.tag == "Segments":
                table = spellings.get(element.get("characterDefinitionTable"), default_spellings)
                total += _count_shape(element.findtext("PhoneticShape") or "", table, boundaries)
        return total

    def to_slots(elements, var_feats: dict, default_spelling_ids: dict) -> list:
        slots = []
        for element in elements:
            if element.tag == "Segment":
                sid = element.get("segment")
                slots.append(Slot(frozenset((sid,)) if sid in segments else frozenset()))
            elif element.tag == "SimpleContext":
                nc_id = element.get("naturalClass")
                alphas = tuple(
                    (a.get("variableFeature"), var_feats[a.get("variableFeature")], a.get("polarity") or "plus")
                    for a in element.findall("AlphaVariables/AlphaVariable")
                    if a.get("variableFeature") in var_feats
                )
                if nc_id not in natural_classes:
                    members = frozenset()
                else:
                    # HermitCrab SimpleContext.cs:18-21 overrides the variable's feature in the class FeatureStruct.
                    req = dict(natural_classes[nc_id])
                    for _, fid, _ in alphas:
                        req.pop(fid, None)
                    members = frozenset(
                        sid for sid, sfeats in segments.items()
                        if all(sfeats.get(fid, frozenset()) & allowed for fid, allowed in req.items())
                    )
                slots.append(Slot(members, alphas))
            elif element.tag == "Segments":
                table = spelling_ids.get(element.get("characterDefinitionTable"), default_spelling_ids)
                slots.extend(_shape_slots(element.findtext("PhoneticShape") or "", table, boundaries))
        return slots

    rule_tables = {}
    for stratum in root.iter("Stratum"):
        if stratum.get("isActive") == "no":
            continue
        tid = stratum.get("characterDefinitionTable")
        for rid in (stratum.get("phonologicalRules") or "").split():
            rule_tables.setdefault(rid, []).append(tid)
    found = []
    for rule in root.iter("PhonologicalRule"):
        rid = rule.get("id")
        if rule.get("isActive") == "no" or rid not in rule_tables:
            continue
        tids = [tid for tid in rule_tables[rid] if tid in spellings]
        if tids:
            default_spellings = sorted((s for tid in tids for s in spellings[tid]), key=len, reverse=True)
            default_spelling_ids = {}
            for tid in tids:
                for k, v in spelling_ids[tid].items():
                    default_spelling_ids[k] = default_spelling_ids.get(k, frozenset()) | v
        else:
            default_spellings, default_spelling_ids = every, every_ids
        var_feats = {
            vf.get("id"): vf.get("phonologicalFeature")
            for vf in rule.findall("VariableFeatures/VariableFeature")
        }
        before = _sequence(rule, "PhoneticInput")
        before_count = sounds(before, default_spellings)
        before_slots = to_slots(before, var_feats, default_spelling_ids)
        simultaneous = rule.get("multipleApplicationOrder") == "simultaneous"
        outputs = [_sequence(s, "PhoneticOutput") for s in rule.iter("PhonologicalSubrule") if s.get("isActive") != "no"]
        infos = [
            SubruleInfo(len(before), before_count, sounds(after, default_spellings), before_slots,
                        to_slots(after, var_feats, default_spelling_ids), simultaneous, segments, feat_syms)
            for after in outputs
        ]
        for shape in SHAPES:
            if any(shape.applies(info) for info in infos):
                found.append((rid, shape.name))
    return found


def rows(root=ROOT) -> list:
    """[(case, rule, shape)] over every conformance and stress grammar."""
    found = []
    for directory in fixture_dirs(root) + fixture_dirs(root, groups=(STRESS_GROUP,)):
        for rule, shape in rule_shapes(ET.parse(directory / "grammar.xml").getroot()):
            found.append((fixture_id(directory, root), rule, shape))
    return found


def render(found: list, header=HEADER) -> str:
    return "".join("\t".join(row) + "\n" for row in [header, *found])


def render_shapes() -> str:
    return render([(s.name, s.looks_like, s.reason, s.alternative, s.request_url) for s in SHAPES], SHAPES_HEADER)
