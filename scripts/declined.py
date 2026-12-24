"""Declined rules (ADR 0014): the rules of the suite's grammars that have a shape a parser is not asked to support.

`rows()` reads every grammar and `render()` is the text of declined-rules.tsv, which `suite.py fix` writes and
`suite.py check` compares. SHAPES is the one table of declined shapes: a shape is added by adding a row.
A sound is a segment or a natural class. Boundary markers and optional or repeated groups are not counted.
Standard library only.
"""
import unicodedata
import xml.etree.ElementTree as ET
from typing import Callable, NamedTuple

from suite import ROOT, STRESS_GROUP, fixture_dirs, fixture_id

TSV = "declined-rules.tsv"
HEADER = ("case", "rule", "shape", "advice")


class Shape(NamedTuple):
    name: str
    applies: Callable  # (input elements, input sounds, output sounds) -> bool, of one subrule
    advice: str


SHAPES = (
    # A boundary-only input has elements, so it is not an empty input.
    Shape("insert-many", lambda elements, before, after: elements == 0 and after >= 2,
          "Insert one sound per rule: 0 > dd / # _ becomes 0 > d / # _, then 0 > d / # _ d."),
)


def _nfd(text: str) -> str:
    return unicodedata.normalize("NFD", text)


def _segment_spellings(root) -> dict:
    """{table id: [spellings of its segments, longest first]}."""
    return {table.get("id"): sorted((_nfd(r.text or "") for d in table.iter("SegmentDefinition") for r in d.iter("Representation")),
                                    key=len, reverse=True)
            for table in root.iter("CharacterDefinitionTable")}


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


def _sequence(parent, tag: str) -> list:
    sequence = parent.find(f"{tag}/PhoneticSequence")
    return [] if sequence is None else list(sequence)


def rule_shapes(root) -> list:
    """[(rule id, shape name)] of one parsed grammar. Inactive rules and subrules are not loaded and are not judged."""
    segments, boundaries = _segment_spellings(root), _boundary_spellings(root)
    every = sorted((s for spellings in segments.values() for s in spellings), key=len, reverse=True)

    def sounds(elements) -> int:
        total = 0
        for element in elements:
            if element.tag in ("Segment", "SimpleContext"):
                total += 1
            elif element.tag == "Segments":
                table = segments.get(element.get("characterDefinitionTable"), every)
                total += _count_shape(element.findtext("PhoneticShape") or "", table, boundaries)
        return total

    found = []
    for rule in root.iter("PhonologicalRule"):
        if rule.get("isActive") == "no":
            continue
        before = _sequence(rule, "PhoneticInput")
        outputs = [_sequence(s, "PhoneticOutput") for s in rule.iter("PhonologicalSubrule") if s.get("isActive") != "no"]
        for shape in SHAPES:
            if any(shape.applies(len(before), sounds(before), sounds(after)) for after in outputs):
                found.append((rule.get("id"), shape.name))
    return found


def rows(root=ROOT) -> list:
    """[(case, rule, shape, advice)] over every conformance and stress grammar."""
    advice = {shape.name: shape.advice for shape in SHAPES}
    found = []
    for directory in fixture_dirs(root) + fixture_dirs(root, groups=(STRESS_GROUP,)):
        for rule, shape in rule_shapes(ET.parse(directory / "grammar.xml").getroot()):
            found.append((fixture_id(directory, root), rule, shape, advice[shape]))
    return found


def render(found: list) -> str:
    return "".join("\t".join(row) + "\n" for row in [HEADER, *found])
