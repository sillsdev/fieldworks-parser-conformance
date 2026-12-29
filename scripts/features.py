#!/usr/bin/env python3
"""The feature page, docs/features.md: what the parser can do, each feature with a word and the rules that do it.

    python3 scripts/features.py            check the picks and that docs/features.md is current (suite.py check runs this)
    python3 scripts/features.py --write    rewrite docs/features.md (suite.py fix does this too)
    python3 scripts/features.py --json     print the same content as JSON, for typesetting
    python3 scripts/features.py --site URL write the page for a web site to stdout: links into the repository go to
                                           URL (for example https://github.com/OWNER/REPO/blob/SHA)

Nothing on the page is written for the page. Feature names come from constructs.txt and labels.tsv, words and
explanations from words.yaml, rules from grammar.xml (scripts/rules_render.py), limits from status.yaml, the declined
files and docs/fieldworks-cannot-say.md. docs/feature-picks.tsv only points: label, test case, word, refused word,
ids of the rules the example is about, and `yes` for the short table. This module holds the plain question and the group
of each top-level label, which no data file has. Standard library plus PyYAML.
"""
import json
import posixpath
import re
import sys
from pathlib import Path

from check_links import slug
from declined import SHAPES, SHAPES_HEADER, rows as declined_rows
from rules_render import UNKNOWN, Grammar
from suite import LABEL_SEP, ROOT, child_labels, constructs, fixture_dirs, fixture_id, load_words, read_text, word_labels

PAGE = "docs/features.md"
PICKS = "docs/feature-picks.tsv"
HEADER = ["label", "test case", "word", "refused word", "rules", "short"]
GROUPS = ("Sounds and sound changes", "Tone and stress", "Affixes", "Copying", "Inflection", "Compounds",
          "Exceptions and conditions", "Clitics", "Spelling", "Parser behaviour")
SOUNDS, TONE, AFFIXES, COPYING, INFLECTION, COMPOUNDS, EXCEPTIONS, CLITICS, SPELLING, PARSER = GROUPS
# Top-level label -> (question, group). A label missing here is still listed, under its own name.
TITLES = {
    "Stratum (Linear/Unordered rule order)": ("Can some affixes belong to an earlier layer than others?", INFLECTION),
    "AffixProcessRule: prefix/suffix/circumfix/infix": ("Can it do prefixes, suffixes, circumfixes and infixes?", AFFIXES),
    "AffixProcessRule: reduplication (ReduplicationHint)": ("Can it copy part or all of a stem?", COPYING),
    "AffixProcessRule: subtraction/truncation": ("Can an affix take sounds away?", AFFIXES),
    "CompoundingRule": ("Can it make compounds?", COMPOUNDS),
    "MorphologicalOutputAction: CopyFromInput/InsertSegments": ("Can an affix simply add sounds to a stem?", AFFIXES),
    "MorphologicalOutputAction: ModifyFromInput/InsertSimpleContext": ("Can an affix change or insert a vowel inside the stem?", AFFIXES),
    "RewriteRule Iterative (epenthesis/deletion/feature/expansion/merge)": ("Can sounds change, drop out, appear or merge?", SOUNDS),
    "RewriteRule Simultaneous": ("Can a sound rule change every match at once?", SOUNDS),
    "RewriteRule direction (Dir): left-to-right": ("Can a sound rule work from left to right?", SOUNDS),
    "RewriteRule direction (Dir): right-to-left": ("Can a sound rule work from right to left?", SOUNDS),
    "RewriteSubruleDef gating: required/excluded POS or MPR at the subrule level": (
        "Can a sound rule apply only to some word classes or some words?", EXCEPTIONS),
    "MetathesisRule": ("Can two sounds change places?", SOUNDS),
    "Affix template slots (obligatory/disjunctive/ordering)": ("Can affixes go in fixed slots, some required?", INFLECTION),
    "Clitic rules (Clitics stratum) after a final template": ("Can a clitic follow a fully inflected word?", CLITICS),
    "Clitics stratum: clitic designation by stratum name alone": ("Can it do proclitics and enclitics?", CLITICS),
    "NaturalClass: Segments vs FeatureNaturalClass/SegmentNaturalClass precision": (
        "Can classes of sounds be listed or defined by features?", SOUNDS),
    "Boundary markers (CharacterDefinitionTable)": ("Can rules and spellings see morpheme boundaries?", SPELLING),
    "MorphemeCoOccurrenceRule/AllomorphCoOccurrenceRule": ("Can it forbid two morphemes from occurring together?", EXCEPTIONS),
    "MPR features/groups": ("Can some words be marked as exceptions or as a class of their own?", EXCEPTIONS),
    "Guesser/LexicalGuess": ("Can it guess a root that is not in the dictionary?", PARSER),
    "Disjunctive allomorphs / free-fluctuation": ("Can an affix have several forms?", AFFIXES),
    "Stem names": ("Can a root have a special stem for some inflections?", INFLECTION),
    "Syntactic feature agreement (RequiredHeadFeatures/OutputHeadFeatures/RequiredFootFeatures/OutputFootFeatures)": (
        "Can affixes require or assign grammatical features?", INFLECTION),
    "Alpha-variable phonological environments (VariableFeature/AlphaVariables)": (
        "Can a sound copy a feature from its neighbour?", SOUNDS),
    "CharacterDefinitionTable pattern shapes: optional group / Kleene star": (
        "Can a rule look past optional or repeated sounds?", SOUNDS),
    "CompoundingRule constraints (MaxApplicationCount/Blockable/head-nonhead syntactic features)": (
        "Can compounding be limited?", COMPOUNDS),
    "Ordinary/realizational rule constraints (MaxApplicationCount/RequiredStemName/Blockable)": (
        "Can an affix be allowed to repeat, or be limited?", AFFIXES),
    "Tracing (TraceType)": ("Can it show how a word was analysed?", PARSER),
    "Element deactivation (isActive) across loader collections": ("Can a rule be switched off without deleting it?", PARSER),
    "Variant entries (sense-less entry loaded under its component entry's MSA)": ("Can a dictionary entry be a variant of another?", PARSER),
}
CELL_TAGS = re.compile(r"^(\s*\[cells? [^\]]*\])+\s*")
SOUND_LABELS = ("RewriteRule", "MetathesisRule")


def plain_note(note: str) -> str:
    return " ".join(CELL_TAGS.sub("", note or "").split())


def ancestry(label: str) -> list:
    parts = label.split(LABEL_SEP)
    return [LABEL_SEP.join(parts[:n]) for n in range(1, len(parts) + 1)]


def read_picks(root: Path = ROOT) -> tuple:
    """(rows, problems)."""
    lines = [l for l in read_text(root / PICKS).split("\n") if l.strip() and not l.startswith("#")]
    if not lines or lines[0].split("\t") != HEADER:
        return [], [f"{PICKS}: the header row must be: {', '.join(HEADER)} (tab separated)"]
    rows, problems = [], []
    for line in lines[1:]:
        cells = line.split("\t")
        if len(cells) != len(HEADER):
            problems.append(f"{PICKS}: {len(cells)} cells, not {len(HEADER)}: {line!r}")
            continue
        rows.append(dict(zip(("label", "case", "word", "refused", "rules", "short"), (c.strip() for c in cells))))
    return rows, problems


class Suite:
    def __init__(self, root: Path = ROOT):
        self.root = root
        self.cases = {fixture_id(d, root): d for d in fixture_dirs(root)}
        self.words = {fid: load_words(d / "words.yaml")["words"] for fid, d in self.cases.items()}
        self.labels = constructs(root) + list(child_labels(root))
        self.meanings = {label: meaning for label, (_, meaning) in child_labels(root).items()}
        status = load_words(root / "status.yaml") or {}
        self.defects = [r for r in status.get("exceptions") or [] if r["kind"] == "reference-defect"]
        self.declined = declined_rows(root)
        self.shapes = [{name: getattr(shape, name) for name in SHAPES_HEADER if name != "shape"} | {"shape": shape.name} for shape in SHAPES]

    def word(self, case: str, text: str):
        return next((w for w in self.words.get(case, []) if w["word"] == text), None)

    def carries(self, word: dict, label: str) -> bool:
        return any(label in ancestry(found) for found in word_labels(word))

    def defects_of(self, label: str) -> list:
        """The recorded reference defects on words that carry this label."""
        found = {}
        for row in self.defects:
            words = [self.word(row["case"], row["word"])] if row.get("word") else self.words.get(row["case"], [])
            if any(w and self.carries(w, label) for w in words):
                found.setdefault(row["ref"], set()).add(row["case"])
        return [{"ref": ref, "test_cases": sorted(cases)} for ref, cases in sorted(found.items())]

    def declined_for(self, label: str) -> list:
        """Declined rule shapes in a grammar that holds words for a sound-rule label."""
        if not label.startswith(SOUND_LABELS):
            return []
        return sorted({row[2] for row in self.declined if any(self.carries(w, label) for w in self.words.get(row[0], []))})


def defective(suite: Suite, case: str, word: str) -> bool:
    return any(r["case"] == case and r.get("word") in (None, word) for r in suite.defects)


def heading(suite: Suite, label: str) -> str:
    if label in TITLES:
        return TITLES[label][0]
    meaning = suite.meanings.get(label)
    if not meaning:
        return label
    first = meaning.split()[0]
    if first in ("A", "An", "The"):
        meaning = meaning[0].lower() + meaning[1:]
    return f"Can it handle this: {meaning.rstrip('.?')}?"


def group(label: str) -> str:
    text = label.lower()
    for words, found in ((("reduplication", "repeated copy"), COPYING), (("compound",), COMPOUNDS),
                         (("boundary marker", "multigraph", "spelling"), SPELLING), (("template", "stem names", "inflection"), INFLECTION),
                         (("exception feature", "skipped segment", "dropped"), EXCEPTIONS)):
        if LABEL_SEP in label and any(w in text for w in words):
            return found
    return TITLES.get(ancestry(label)[0], (None, PARSER))[1]


def parses_of(suite: Suite, grammar: Grammar, word: dict) -> list:
    found = {}
    for parse in word.get("parses") or []:
        found[parse["signature"]] = found.get(parse["signature"], 0) + 1
    return [{"signature": signature, "count": count,
             "parts": [{"id": m, "gloss": grammar.gloss(m)} for m in signature.split("|")[0].split("+") if m]}
            for signature, count in found.items()]


def entry(suite: Suite, row: dict, problems: list) -> dict:
    """The record for one pick, or None with the reason added to `problems`."""
    label, case, text, refused = row["label"], row["case"], row["word"], row["refused"]
    where = f"{PICKS}: {label}"
    before = len(problems)
    if label not in suite.labels:
        problems.append(f"{where}: not a label of constructs.txt or labels.tsv")
    if case not in suite.cases:
        problems.append(f"{where}: no test case {case!r}")
        return None
    word = suite.word(case, text)
    if word is None:
        problems.append(f"{where}: {case} has no word {text!r}")
        return None
    if not word.get("parses"):
        problems.append(f"{where}: word {text!r} has no expected parse")
    if not suite.carries(word, label):
        problems.append(f"{where}: word {text!r} does not carry this label")
    if defective(suite, case, text):
        problems.append(f"{where}: word {text!r} has a recorded reference defect")
    if not plain_note(word.get("note")):
        problems.append(f"{where}: word {text!r} has no note")
    other = None
    if refused:
        other = suite.word(case, refused)
        if other is None:
            problems.append(f"{where}: {case} has no word {refused!r}")
        elif not other.get("expect_fail"):
            problems.append(f"{where}: refused word {refused!r} is not expect_fail")
        elif not plain_note(other.get("note")):
            problems.append(f"{where}: refused word {refused!r} has no note")
        if other is not None and defective(suite, case, refused):
            problems.append(f"{where}: refused word {refused!r} has a recorded reference defect")
    if len(problems) > before:
        return None
    grammar = Grammar(suite.cases[case] / "grammar.xml")
    parses = parses_of(suite, grammar, word)
    named = row["rules"].split()
    for rule in named:
        if any(found[0] == case and found[1] == rule for found in suite.declined):
            problems.append(f"{where}: rule {rule!r} of {case} is a declined rule")
    morphemes = [part["id"] for part in parses[0]["parts"]]
    try:
        lines, legend = grammar.explain(morphemes, named)
    except KeyError as missing:
        problems.append(f"{where}: {case} has no element with id {missing}")
        return None
    if any(UNKNOWN in line for line in lines):
        problems.append(f"{where}: the renderer cannot show part of {case}: " + "; ".join(l for l in lines if UNKNOWN in l))
    return {
        "word": text, "parses": parses, "note": plain_note(word.get("note")),
        "refused": refused or None, "refused_note": plain_note(other.get("note")) if other else None,
        "rules": lines, "classes": legend, "test_case": case, "grammar": f"{case}/grammar.xml",
        "short": row["short"] == "yes",
    }


def limits(suite: Suite) -> dict:
    """What the data says is not done, or not written by FieldWorks."""
    cannot, inside = [], False
    for line in read_text(suite.root / "docs" / "fieldworks-cannot-say.md").split("\n"):
        if line.startswith("| # | Construct |"):
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not line.startswith("|---"):
            construct = re.split(r"(?<!\\)\|", line)[2].strip()
            if not construct.startswith("~~"):
                cannot.append(construct)
    return {"fieldworks_cannot_write": cannot,
            "declined_shapes": suite.shapes}


def build(root: Path = ROOT) -> tuple:
    """(page data, problems)."""
    suite = Suite(root)
    rows, problems = read_picks(root)
    examples = {}
    for row in rows:
        if row["label"] in examples:
            problems.append(f"{PICKS}: {row['label']}: listed twice")
        examples[row["label"]] = entry(suite, row, problems)
    features = []
    for label in suite.labels:
        features.append({"label": label, "heading": heading(suite, label), "group": group(label),
                         "meaning": suite.meanings.get(label), "top_level": LABEL_SEP not in label,
                         "example": examples.get(label), "reference_defects": suite.defects_of(label),
                         "declined_shapes": suite.declined_for(label)})
    top = [f for f in features if f["top_level"]]
    counts = {"features": len(features), "with_example": sum(1 for f in features if f["example"]),
              "with_refused_word": sum(1 for f in features if f["example"] and f["example"]["refused"]),
              "top_level": len(top), "top_level_with_example": sum(1 for f in top if f["example"])}
    return {"counts": counts, "groups": list(GROUPS), "features": features, "limits": limits(suite)}, problems


# -- the page -------------------------------------------------------------------------------------------------------


def ref_link(ref: str) -> str:
    match = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)", ref)
    return f"[{ref}](https://github.com/{match[1]}/issues/{match[2]})" if match else ref


def part_text(part: dict) -> str:
    return f"{part['id']} ‘{part['gloss']}’" if part["gloss"] else part["id"]


def entry_lines(number: int, feature: dict) -> list:
    example = feature["example"]
    case = example["test_case"]
    lines = [f"### {number}. {feature['heading']}", "", f"Feature label: {feature['label']}", ""]
    analyses = [" + ".join(part_text(p) for p in parse["parts"]) for parse in example["parses"]]
    shown = list(dict.fromkeys(analyses))
    lines.append(f"**Word:** `{example['word']}` = {shown[0]}" + (
        f" (and {len(shown) - 1} other analyses)" if len(shown) > 2 else f", or {shown[1]}" if len(shown) == 2 else ""))
    lines += ["", "**Rules:**", ""]
    for line in example["rules"]:
        lines.append(f"  - {line.strip()}" if line.startswith("  ") else f"- {line}")
    if example["classes"]:
        lines += ["", "Classes: " + "; ".join(f"{name} = {members}" for name, members in example["classes"].items())]
    lines += ["", f"**How it comes out:** {example['note']}", ""]
    if example["refused"]:
        lines.append(f"**Not accepted:** `{example['refused']}`. {example['refused_note']}")
    else:
        lines.append("**Not accepted:** no refused word is picked for this feature.")
    lines += ["", f"[grammar](../{case}/grammar.xml) · [words](../{case}/words.yaml)"]
    lines += warnings(feature)
    return lines + [""]


def warnings(feature: dict) -> list:
    lines = []
    if feature["reference_defects"]:
        lines += ["", "Known defects of the reference parser on this feature: "
                  + ", ".join(ref_link(d["ref"]).replace("sillsdev/machine#", "#", 1) for d in feature["reference_defects"])
                  + " ([status.yaml](../status.yaml))."]
    if feature["declined_shapes"]:
        lines += ["", "Shapes a parser may decline, in a grammar tested for this feature: "
                  + ", ".join(feature["declined_shapes"]) + "."]
    return lines


def markdown(data: dict) -> str:
    counts = data["counts"]
    numbered = []
    for name in data["groups"]:
        numbered += [f for f in data["features"] if f["group"] == name and f["example"]]
    numbers = {f["label"]: n for n, f in enumerate(numbered, 1)}
    out = [
        "# What the parser can do, by example", "",
        "<!-- generated by scripts/features.py --write; do not edit by hand -->", "",
        "Each entry asks a question a linguist might ask, shows one word, the rules of its grammar that build it, and a "
        "word the same grammar refuses.", "",
        "The words are mostly invented and belong to no real language. The answers are the conformance suite's: they "
        "are what its reference parser, the C# HermitCrab, returns, and another parser must return the same. "
        f"{counts['top_level_with_example']} of the {counts['top_level']} top-level features have an example here, and "
        f"{counts['with_example']} of {counts['features']} features counting the finer ones.", "",
        "**Reading a sound rule.** `h → ∅ / V _ V` means that h is dropped between two sounds of class V. The `_` marks "
        "the place of the change, `#` the edge of the word, `+` a boundary between parts, `(X)` an optional X, `X*` any "
        "number of X, `X+` one or more. Where an affix allows an optional boundary at the edge of a stem, it is left out.", "",
        "## Index", "",
    ]
    for name in data["groups"]:
        inside = [f for f in data["features"] if f["group"] == name]
        out += [f"**{name}**", ""]
        for f in inside:
            if f["example"]:
                title = f"{numbers[f['label']]}. {f['heading']}"
                out.append(f"- [{title}](#{slug(title)})")
        missing = sum(1 for f in inside if not f["example"])
        if not inside:
            out.append("- No feature label of the suite is filed here.")
        elif missing:
            out.append(f"- {missing} more without an example: see [the end of this page](#features-without-an-example).")
        out.append("")
    for name in data["groups"]:
        inside = [f for f in data["features"] if f["group"] == name and f["example"]]
        if not inside:
            continue
        out += [f"## {name}", ""]
        for f in inside:
            out += entry_lines(numbers[f["label"]], f)
    out += ["## What it does not do, or does awkwardly", "", "### Shapes a parser may decline", "",
            "A parser reports each of these and names what to write instead "
            "([ADR 0014](adr/0014-declined-rules.md), [declined-shapes.tsv](../declined-shapes.tsv)).", ""]
    for shape in data["limits"]["declined_shapes"]:
        out.append(f"- **{shape['shape']}** ({shape['looks_like']}): {shape['reason']} Instead: {shape['alternative']} "
                   f"[Ask for it]({shape['request_url']}).")
    out += ["", "### What FieldWorks cannot write", "",
            "The grammar format can say these, but FieldWorks cannot, so the suite does not test them "
            "([details and verdicts](fieldworks-cannot-say.md)).", ""]
    out += [f"- {item}" for item in data["limits"]["fieldworks_cannot_write"]]
    out += ["", "### Features without an example", "",
            "The suite names these behaviours, but no word is picked for them here. Many are tested only by words that "
            "are hard to read.", ""]
    for f in data["features"]:
        if not f["example"]:
            flags = "".join(f" Recorded reference defect: {ref_link(d['ref'])}." for d in f["reference_defects"])
            out.append(f"- {f['label']}" + (f": {f['meaning']}" if f["meaning"] else "") + ("." + flags if flags else ""))
    return "\n".join(out).rstrip() + "\n"


def site_page(page: str, base: str) -> str:
    """The page for the web site: a relative link would not resolve there, so it goes to the file in the repository."""
    def absolute(match):
        return f"]({base.rstrip('/')}/{posixpath.normpath(posixpath.join(posixpath.dirname(PAGE), match[1]))})"

    return "---\ntitle: What the parser can do, by example\n---\n\n" + re.sub(r"\]\((?!#|https?:)([^)\s]+)\)", absolute, page)


def render(root: Path = ROOT) -> str:
    return markdown(build(root)[0])


def main(argv=()) -> int:
    data, problems = build()
    if "--json" in argv and not problems:
        json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return 0
    page = markdown(data)
    if "--site" in argv and not problems:
        sys.stdout.write(site_page(page, argv[argv.index("--site") + 1]))
        return 0
    target = ROOT / PAGE
    if "--write" in argv and not problems:
        target.write_text(page, encoding="utf-8", newline="\n")
    elif not target.is_file() or read_text(target) != page:
        problems.append(f"{PAGE} is out of date. run: python3 scripts/suite.py fix")
    for problem in problems:
        print(problem)
    counts = data["counts"]
    print(f"features: {counts['with_example']} of {counts['features']} with an example, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
