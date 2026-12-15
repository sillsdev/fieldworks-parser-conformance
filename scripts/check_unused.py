#!/usr/bin/env python3
"""List grammar elements no word reaches, with an allow-list (fpc#145; the dead-rules style, for everything but rules).

`dead-rules-allowed.tsv` and check_derived.py already cover rules. This check covers the rest. The decision, per element
kind, is whether grammar.xml and words.yaml alone can say, with no false positive, that nothing reaches it:

  Reported (a hit means "no word can reach this"):
    PartOfSpeech, SymbolicFeature, ComplexFeature, Symbol, MorphologicalPhonologicalRuleFeature, StemName,
    FeatureNaturalClass, SegmentNaturalClass, Family, SyntacticRule, VariableFeature
        No IDREF or IDREFS attribute anywhere in grammar.xml names its id (the attributes come from HermitCrabInput.dtd,
        so the list cannot drift), AND its Name (a Symbol's own text) occurs in no PhoneticShape text: a shape names a
        natural class as [Name] by its Name, not its id (edge-cases/loader-pattern-shapes). A reference
        from a rule or entry that is itself unused still counts (the dead rule is in dead-rules-allowed.tsv, the entry is
        reported below); chains therefore clear one level per pass, never ambiguously.
    SegmentDefinition, BoundaryDefinition
        Named by no IDREF, AND its representation (every Representation text) occurs as a substring of no PhoneticShape
        text, no listed word, no parse-signature shape, no generated_no_parse alphabet symbol and no generated word.
        Segments reach a word through the text of a shape, not through an id, so this is the conservative test: any
        occurrence anywhere, even inside a longer string, makes it "reached".
    LexicalEntry
        Has a MorphemeId, no signature of any default or variant run names that morpheme, no co-occurrence rule or other
        IDREF names its id, it is active, AND none of its allomorph shapes occurs in a word that expects no parse (an
        entry used only inside a refused word is the point of many cases, so that is ambiguous and not reported).
    Exception: a FeatureNaturalClass named exactly "Any" with no feature value is never reported. HCLoader.Load adds
        `new NaturalClass(FeatureStruct.New().Value) { Name = "Any" }` to every language it loads (FieldWorks
        Src/LexText/ParserCore/HCLoader.cs, the `anyNC` lines of Load), so a fixture that carries one mirrors real FieldWorks output
        whether or not a rule names it.
  Never reported (not decidable from grammar.xml and words.yaml alone):
    Allomorph (a signature names the morpheme, not the allomorph), AffixTemplate and Slot (a template with every slot
    optional applies with no rule showing), Stratum, CharacterDefinitionTable, MorphologicalSubrule and any rule
    (dead-rules-allowed.tsv), FeatureValue, Environment pieces, Property, and entries without a MorphemeId or with
    isActive="no" (a deliberate decoy).

A morpheme that a status.yaml row of the test case names in its `intended` signature counts as named by a signature, so the
entry is never reported (the reference defect that makes the row is why no recorded parse reaches it).

unused-allowed.tsv lists the hits left on purpose: fixture id, element kind, element id, reason (tab separated). A hit not
listed fails; a listed row whose element is reached now, or gone, fails (delete the row). A reason starting "LEFTOVER" is
a real leftover recorded for a later cleanup wave, not a deliberate decoy. Needs PyYAML.

Allomorphs (optional, `--allomorphs <hc-whynot command>` or the HC_WHYNOT environment variable): a text scan cannot prove an
allomorph dead, so this runs `hc-whynot allomorph-use` (sillsdev/machine#696, in the reference build that carries it) over each
test case's expanded words, with the test case's `morpher` MaxRoots and GuessRoots, and reports the allomorphs it lists as
`unused` (no word parses through them, none is blocked by them, none is rejected by them). `rejected_only` is a weak signal
and is not reported. A word that threw, or an allomorph with no grammar-file id (the tool's exit code 3), fails the run
instead of reporting hits. Allow-list rows of kind Allomorph are checked only in this mode (fpc#198). Only the test cases whose allomorphs are in the allow-list are settled so far (fpc#198: disjunctive-recheck, compound-member-stated-plural); pass `--cases <id>,<id>` to check those. Example, from a
machine build at the reference: `HC_WHYNOT="dotnet <machine>/src/SIL.Machine.Morphology.HermitCrab.WhyNot/bin/Release/net10.0/hc-whynot.dll" python3 scripts/check_unused.py --cases edge-cases/disjunctive-recheck,edge-cases/compound-member-stated-plural`.
Without the command the allomorph step is skipped, so CI is unaffected.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from suite import ROOT, expand_words, fixture_dirs, fixture_id, load_words, read_text

ALLOWED = "unused-allowed.tsv"
ID_ONLY = ("PartOfSpeech", "SymbolicFeature", "ComplexFeature", "Symbol", "MorphologicalPhonologicalRuleFeature",
           "StemName", "FeatureNaturalClass", "SegmentNaturalClass", "Family", "SyntacticRule", "VariableFeature")
TEXT_REACHED = ("SegmentDefinition", "BoundaryDefinition")
KINDS = ID_ONLY + TEXT_REACHED + ("LexicalEntry",)
ALLOMORPH = "Allomorph"


def idref_attributes(root: Path = ROOT) -> dict:
    """{element: {attribute}} for every IDREF and IDREFS attribute HermitCrabInput.dtd declares."""
    text = re.sub(r"<!--.*?-->", "", read_text(root / "HermitCrabInput.dtd"), flags=re.S)
    found = {}
    for block in re.finditer(r"<!ATTLIST\s+(\w+)(.*?)>", text, re.S):
        for attr in re.finditer(r"(\w+)\s+IDREFS?\s", block.group(2)):
            found.setdefault(block.group(1), set()).add(attr.group(1))
    return found


def _words_of(data: dict) -> list:
    """Every listed and variant word entry, and the generated no-parse rules' words are left to the caller."""
    words = list(data["words"])
    for variant in data.get("variants") or []:
        words += variant["words"]
    return words


def intended_morphemes(root: Path = ROOT) -> dict:
    """{case id: {morpheme id}} named by the `intended` signatures of status.yaml's word rows (ADR 0011).

    A reference defect often stops the reference parsing a word, so the morphemes the intended answer names are reached by
    no recorded parse; the entry still has to exist for the intended answer to be reachable."""
    import yaml
    data = yaml.safe_load(read_text(root / "status.yaml")) or {}
    found = {}
    for row in data.get("exceptions") or []:
        intended = row.get("intended")
        if not row.get("case") or not isinstance(intended, str) or intended.strip() == "no parse":
            continue
        for part in intended.split(";"):
            found.setdefault(row["case"], set()).update(part.strip().split("|", 1)[0].split("+"))
    return found


def unused(directory: Path, refs: dict, intended: frozenset = frozenset()) -> list:
    """[(kind, id)] of the elements of one test case no word reaches, in document order (see the module docstring).

    `intended` is the set of morpheme ids the test case's status.yaml rows name in an `intended` signature."""
    grammar = ET.parse(directory / "grammar.xml").getroot()
    data = load_words(directory / "words.yaml")
    referenced = set()
    for el in grammar.iter():
        for attr in refs.get(el.tag, ()):
            referenced.update((el.get(attr) or "").split())
    words = _words_of(data)
    signed = set(intended)
    for word in words:
        for parse in word.get("parses") or []:
            for part in parse["signature"].split(";"):
                chain = part.split("|", 1)[0]
                signed.update(chain.split("+"))
    # Every string a shape could be read out of: listed words, signature shapes, generated alphabet symbols and words.
    texts = [w["word"] for w in words]
    texts += [p["signature"].split("|", 1)[1] for w in words for p in w.get("parses") or [] if "|" in p["signature"]]
    rules = data.get("generated_no_parse") or []
    texts += [symbol for rule in rules for symbol in rule["alphabet"]]
    refused = [w["word"] for w in words if w.get("expect_fail") or w.get("expect_skip") or data.get("expect_crash")]
    shapes_text = "\n".join(el.text or "" for el in grammar.iter("PhoneticShape"))
    haystack = "\n".join(texts) + "\n" + shapes_text
    refused_text = "\n".join(refused)
    generated = [symbol for rule in rules for symbol in rule["alphabet"]]
    found = []
    for el in grammar.iter():
        kind, ident = el.tag, el.get("id")
        if kind not in KINDS or ident is None or ident in referenced:
            continue
        if kind in ID_ONLY:
            name = (el.text if kind == "Symbol" else el.findtext("Name")) or ""
            if name.strip() and name.strip() in shapes_text:
                continue
            if kind == "FeatureNaturalClass" and name == "Any" and len(el) == 1:
                continue
        if kind in TEXT_REACHED:
            reps = [(r.text or "") for r in el.iter("Representation")]
            if not reps or any(r and r in haystack for r in reps):
                continue
        elif kind == "LexicalEntry":
            morpheme = el.findtext("MorphemeId")
            if morpheme is None or morpheme in signed or el.get("isActive") == "no":
                continue
            shapes = [(s.text or "").strip() for s in el.iter("PhoneticShape")]
            if any(s and s in refused_text for s in shapes) or any(s and all(c in "".join(generated) for c in s) for s in shapes if generated):
                continue
        found.append((kind, ident))
    return found


def allowed(root: Path = ROOT, allomorphs: bool = False) -> dict:
    found = {}
    for number, line in enumerate(read_text(root / ALLOWED).split("\n"), 1):
        if not line.strip() or line.startswith("#"):
            continue
        columns = [c.strip() for c in line.split("\t")]
        if len(columns) != 4 or not all(columns):
            raise SystemExit(f"{ALLOWED}:{number}: expected fixture, kind, id and reason separated by tabs")
        if columns[1] not in KINDS + (ALLOMORPH,):
            raise SystemExit(f"{ALLOWED}:{number}: kind {columns[1]!r} is not one of {', '.join(KINDS)}")
        if allomorphs or columns[1] != ALLOMORPH:
            found[tuple(columns[:3])] = columns[3]
    return found


def hits(root: Path = ROOT) -> set:
    refs = idref_attributes(root)
    named = intended_morphemes(root)
    return {(fixture_id(d, root), kind, ident) for d in fixture_dirs(root)
            for kind, ident in unused(d, refs, frozenset(named.get(fixture_id(d, root), ())))}


def problems_for(found: set, listed: dict) -> list:
    problems = [f"{fid}: {kind} {ident} is reached by no word and is not in {ALLOWED}" for fid, kind, ident in sorted(found - set(listed))]
    problems += [f"{ALLOWED}: {fid} {kind} {ident} is reached now or does not exist; delete the row" for fid, kind, ident in sorted(set(listed) - found)]
    return problems


def allomorph_hits(command: str, root: Path = ROOT, only: tuple = ()) -> set:
    """{(fixture id, "Allomorph", id)} that `hc-whynot allomorph-use` lists as unused; exits on a run it cannot trust."""
    found = set()
    for directory in fixture_dirs(root):
        data = load_words(directory / "words.yaml")
        if data.get("expect_crash") or (only and fixture_id(directory, root) not in only):
            continue
        words = [w["word"] for w in expand_words(data)] + [w["word"] for v in data.get("variants") or [] for w in v["words"]]
        options = []
        if data.get("morpher", {}).get("MaxRoots"):
            options += ["--max-roots", str(data["morpher"]["MaxRoots"])]
        if data.get("morpher", {}).get("GuessRoots"):
            options.append("--guess-roots")
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "words.txt").write_text("\n".join(words) + "\n", encoding="utf-8")
            out = Path(tmp) / "use.json"
            run = subprocess.run(shlex.split(command) + ["allomorph-use", str(directory / "grammar.xml"), str(Path(tmp) / "words.txt"),
                                                         str(out)] + options, capture_output=True, text=True)
            if run.returncode != 0 or not out.exists():
                raise SystemExit(f"{fixture_id(directory, root)}: allomorph-use exit {run.returncode}; unused cannot be trusted\n{run.stderr}")
            found |= {(fixture_id(directory, root), ALLOMORPH, a) for a in (u["allomorph"] for u in json.loads(out.read_text(encoding="utf-8"))["unused"])}
    return found


def main(argv=()) -> int:
    command = os.environ.get("HC_WHYNOT", "")
    if "--allomorphs" in argv:
        command = argv[argv.index("--allomorphs") + 1]
    only = tuple(argv[argv.index("--cases") + 1].split(",")) if "--cases" in argv else ()
    listed = allowed(ROOT, bool(command))
    found = hits()
    if command:
        found |= allomorph_hits(command, ROOT, only)
        listed = {k: v for k, v in listed.items() if k[1] != ALLOMORPH or not only or k[0] in only}
    problems = problems_for(found, listed)
    for problem in problems:
        print(problem)
    print(f"unused elements: {len(found)} hits, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
