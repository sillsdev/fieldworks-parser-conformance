#!/usr/bin/env python3
"""The feature page, docs/features.md: what the parser can do, each question with a word and the rules that build it.

    python3 scripts/features.py            check the picks and that docs/features.md is current (suite.py check runs this)
    python3 scripts/features.py --write    rewrite docs/features.md (suite.py fix does this too)
    python3 scripts/features.py --json     print the same content as JSON, for typesetting
    python3 scripts/features.py --site URL write the page for a web site to stdout: links into the repository go to
                                           URL (for example https://github.com/OWNER/REPO/blob/SHA)

docs/feature-picks.tsv holds the questions and their sections, the only text written for the page, and points at a word of
a test case. The word, its explanation (the first paragraph of its note) and the refused word come from words.yaml, the
rules from grammar.xml (scripts/rules_render.py), the table at the end from constructs.txt, labels.tsv, status.yaml and
the declined files, and the limits from docs/fieldworks-cannot-say.md. Standard library plus PyYAML.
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
HEADER = ["section", "question", "test case", "word", "refused word", "rules"]
KEYS = ("section", "question", "case", "word", "refused", "rules")
SHOW = ("templates", "layers", "limits")
MAX_QUESTION_WORDS, MAX_NOTE_SENTENCES = 12, 3
CELL_TAGS = re.compile(r"^(\s*\[cells? [^\]]*\])+\s*")
CONTROL = re.compile(r"^(Head-side control|Control)[.:]\s*")
SOUND_LABELS = ("RewriteRule", "MetathesisRule")
RULE_TAGS = ("PhonologicalRule", "MetathesisRule", "CompoundingRule")


def plain_note(note: str) -> str:
    """What the page shows of a word's note: its first paragraph, without the cell tag and the word "Control"."""
    first = (note or "").strip().split("\n")[0]
    text = CONTROL.sub("", " ".join(CELL_TAGS.sub("", first).split()))
    return text[:1].upper() + text[1:] if CONTROL.match(CELL_TAGS.sub("", first)) else text


def sentences(text: str) -> int:
    return len([part for part in re.split(r"(?<=[.?!])\s+", text) if part])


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
        rows.append(dict(zip(KEYS, (c.strip() for c in cells))))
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
        self.shapes = [{name: getattr(shape, "name" if name == "shape" else name) for name in SHAPES_HEADER} for shape in SHAPES]

    def word(self, case: str, text: str):
        return next((w for w in self.words.get(case, []) if w["word"] == text), None)

    def carries(self, word: dict, label: str) -> bool:
        return any(label in ancestry(found) for found in word_labels(word))

    def defects_of(self, label: str) -> list:
        """The recorded reference defects on words that carry this label."""
        found = set()
        for row in self.defects:
            words = [self.word(row["case"], row["word"])] if row.get("word") else self.words.get(row["case"], [])
            if any(w and self.carries(w, label) for w in words):
                found.add(row["ref"])
        return sorted(found)

    def declined_for(self, label: str) -> list:
        """Declined rule shapes in a grammar that holds words for a sound-rule label."""
        if not label.startswith(SOUND_LABELS):
            return []
        return sorted({row[2] for row in self.declined if any(self.carries(w, label) for w in self.words.get(row[0], []))})


def defective(suite: Suite, case: str, word: str) -> bool:
    return any(r["case"] == case and r.get("word") in (None, word) for r in suite.defects)


def parses_of(grammar: Grammar, word: dict) -> list:
    found = {}
    for parse in word.get("parses") or []:
        found[parse["signature"]] = found.get(parse["signature"], 0) + 1
    return [{"signature": signature, "count": count,
             "parts": [{"id": m, "gloss": grammar.gloss(m)} for m in signature.split("|")[0].split("+") if m]}
            for signature, count in found.items()]


def entry(suite: Suite, row: dict, problems: list) -> dict:
    """The record for one row, or None with the reason added to `problems`."""
    question, case, text, refused = row["question"], row["case"], row["word"], row["refused"]
    where = f"{PICKS}: {question}"
    before = len(problems)
    if len(question.split()) > MAX_QUESTION_WORDS or not question.endswith("?"):
        problems.append(f"{where}: a question ends in ? and has at most {MAX_QUESTION_WORDS} words")
    record = {"section": row["section"], "question": question, "word": None, "labels": []}
    if not case:
        if text or refused or row["rules"]:
            problems.append(f"{where}: a word or rule without a test case")
        return record
    if case not in suite.cases:
        problems.append(f"{where}: no test case {case!r}")
        return record
    word = suite.word(case, text)
    if word is None or not word.get("parses"):
        problems.append(f"{where}: {case} has no word {text!r} with a parse")
        return record
    other = suite.word(case, refused) if refused else None
    if refused and (other is None or not other.get("expect_fail")):
        problems.append(f"{where}: {case} has no expect_fail word {refused!r}")
        return record
    for found, most in ((word, MAX_NOTE_SENTENCES), (other, 1)):
        if found is None:
            continue
        note = plain_note(found.get("note"))
        if not note or sentences(note) > most:
            problems.append(f"{where}: the first paragraph of the note of {found['word']!r} needs 1 to {most} sentences")
        if defective(suite, case, found["word"]):
            problems.append(f"{where}: word {found['word']!r} has a recorded reference defect")
    grammar = Grammar(suite.cases[case] / "grammar.xml")
    parses = parses_of(grammar, word)
    named = [token for token in row["rules"].split() if token not in SHOW]
    if not named:
        named = [r for r in word["parses"][0].get("rules") or []
                 if r in grammar.by_id and grammar.by_id[r].tag in RULE_TAGS]
    for rule in named:
        if any(found[0] == case and found[1] == rule for found in suite.declined):
            problems.append(f"{where}: rule {rule!r} of {case} is a declined rule")
    try:
        lines, legend = grammar.explain([part["id"] for part in parses[0]["parts"]], named,
                                        **{token: token in row["rules"].split() for token in SHOW})
    except KeyError as missing:
        problems.append(f"{where}: {case} has no element with id {missing}")
        return record
    if any(UNKNOWN in line for line in lines):
        problems.append(f"{where}: the renderer cannot show part of {case}: " + "; ".join(l for l in lines if UNKNOWN in l))
    if len(problems) > before:
        return record
    labels = [l for w in (word, other) if w for l in word_labels(w)]
    record.update({
        "word": text, "parses": parses, "note": plain_note(word.get("note")),
        "refused": refused or None, "refused_note": plain_note(other.get("note")) if other else None,
        "rules": lines, "classes": legend, "test_case": case, "grammar": f"{case}/grammar.xml",
        "labels": sorted({a for l in labels for a in ancestry(l)}),
    })
    return record


def any_word(suite: Suite, label: str):
    """(test case, word) of the plainest word that carries the label: a parsed one with no defect, where there is one."""
    found = [(defective(suite, case, w["word"]), not w.get("parses"), case, w["word"])
             for case, words in suite.words.items() for w in words if suite.carries(w, label)]
    return min(found, key=lambda f: f[:2])[2:] if found else None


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
    return {"fieldworks_cannot_write": cannot, "declined_shapes": suite.shapes}


def build(root: Path = ROOT) -> tuple:
    """(page data, problems)."""
    suite = Suite(root)
    rows, problems = read_picks(root)
    entries, number = [], 0
    for row in rows:
        record = entry(suite, row, problems)
        if record["word"]:
            number += 1
            record["number"] = number
        entries.append(record)
    for question in {r["question"] for r in rows if [o["question"] for o in rows].count(r["question"]) > 1}:
        problems.append(f"{PICKS}: {question}: listed twice")
    labels = []
    for label in suite.labels:
        carrying = [e for e in entries if label in e["labels"]]
        # the most focused entry: one whose word has an affix or a second root, then the one with the fewest labels
        shown = min(carrying, key=lambda e: (len(e["parses"][0]["parts"]) < 2, len(e["labels"])), default=None)
        other = None if shown else any_word(suite, label)
        labels.append({"label": label, "meaning": suite.meanings.get(label), "entry": shown["number"] if shown else None,
                       "test_case": shown["test_case"] if shown else other[0] if other else None,
                       "word": shown["word"] if shown else other[1] if other else None,
                       "reference_defects": suite.defects_of(label), "declined_shapes": suite.declined_for(label)})
    counts = {"questions": len(entries), "with_example": number,
              "with_refused_word": sum(1 for e in entries if e.get("refused")),
              "labels": len(labels), "labels_in_an_entry": sum(1 for l in labels if l["entry"])}
    return {"counts": counts, "entries": entries, "labels": labels, "limits": limits(suite)}, problems


# -- the page -------------------------------------------------------------------------------------------------------


def ref_link(ref: str) -> str:
    match = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)", ref)
    return f"[{ref}](https://github.com/{match[1]}/issues/{match[2]})" if match else ref


def part_text(part: dict) -> str:
    return f"{part['id']} ‘{part['gloss']}’" if part["gloss"] else part["id"]


def title(entry: dict) -> str:
    return f"{entry['number']}. {entry['question']}"


def entry_lines(entry: dict) -> list:
    case = entry["test_case"]
    analyses = list(dict.fromkeys(" + ".join(part_text(p) for p in parse["parts"]) for parse in entry["parses"]))
    links = f"[grammar](../{case}/grammar.xml), [words](../{case}/words.yaml)"
    lines = [f"### {title(entry)}", "", f"**Word:** `{entry['word']}` = {', or '.join(analyses)} ({links})", ""]
    for line in entry["rules"]:
        lines.append(f"  - {line.strip()}" if line.startswith("  ") else f"- {line}")
    if entry["classes"]:
        lines.append("- Classes: " + "; ".join(f"{name} = {members}" for name, members in entry["classes"].items()))
    lines += ["", f"**How it comes out:** {entry['note']}"]
    if entry["refused"]:
        lines += ["", f"**Not accepted:** `{entry['refused']}`. {entry['refused_note']}"]
    return lines + [""]


def cell(text: str) -> str:
    return (text or "").replace("|", "\\|")


def label_table(data: dict) -> list:
    anchors = {e["number"]: slug(title(e)) for e in data["entries"] if e["word"]}
    lines = ["| Behaviour the suite names | Meaning | Example | Known reference defects | Shapes a parser may decline |",
             "|---|---|---|---|---|"]
    for row in data["labels"]:
        if row["entry"]:
            link = f"[entry {row['entry']}](#{anchors[row['entry']]})"
        else:
            link = f"[`{cell(row['word'])}`](../{row['test_case']}/words.yaml)" if row["test_case"] else ""
        defects = ", ".join(ref_link(ref).replace("[sillsdev/machine#", "[#", 1) for ref in row["reference_defects"])
        lines.append(f"| {cell(row['label'].split(LABEL_SEP)[-1])} | {cell(row['meaning'])} | {link} | {defects} | "
                     f"{', '.join(row['declined_shapes'])} |")
    return lines


def markdown(data: dict) -> str:
    counts = data["counts"]
    out = [
        "# What the parser can do, by example", "",
        "<!-- generated by scripts/features.py --write; do not edit by hand -->", "",
        "Each entry asks a question, shows one word, the rules of its grammar that build it, and often a word the same "
        "grammar refuses.", "",
        "The words are mostly invented and belong to no real language. An expected result is what the reference parser, "
        "the C# HermitCrab, returns ([ADR 0002](adr/0002-reference-is-the-only-source-of-expected-results.md)). Where "
        "[status.yaml](../status.yaml) records that the reference is wrong about a word, it also records the intended "
        "answer, and other parsers are held to that ([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)). "
        "No word shown in an entry has such a record.", "",
        f"{counts['with_example']} of the {counts['questions']} questions have an example.", "",
        "**Reading a sound rule.** `h → ∅ / V _ V` means that h is dropped between two sounds of class V. The `_` marks "
        "the place of the change, `#` the edge of the word, `+` a boundary between parts, `(X)` an optional X, `X*` any "
        "number of X, `X+` one or more. Where an affix allows an optional boundary at the edge of a stem, it is left out.",
        "",
    ]
    for name in dict.fromkeys(e["section"] for e in data["entries"]):
        inside = [e for e in data["entries"] if e["section"] == name]
        out += [f"## {name}", ""]
        for e in inside:
            if e["word"]:
                out += entry_lines(e)
        missing = [e["question"] for e in inside if not e["word"]]
        if missing:
            out += ["**No clear example in the suite yet:** " + " ".join(missing), ""]
    out += ["## Appendix: limits", "", "### Shapes a parser may decline", "",
            "A parser reports each of these and names what to write instead "
            "([ADR 0014](adr/0014-declined-rules.md), [declined-shapes.tsv](../declined-shapes.tsv)).", ""]
    for shape in data["limits"]["declined_shapes"]:
        out.append(f"- **{shape['shape']}** ({shape['looks_like']}): {shape['reason']} Instead: {shape['alternative']} "
                   f"[Ask for it]({shape['request_url']}).")
    out += ["", "### What FieldWorks cannot write", "",
            "The grammar format can say these, but FieldWorks cannot, so the suite does not test them "
            "([details and verdicts](fieldworks-cannot-say.md)).", ""]
    out += [f"- {item}" for item in data["limits"]["fieldworks_cannot_write"]]
    out += ["", "## Appendix: every behaviour the suite tests", "",
            "The suite names each behaviour it tests. A defect number is an issue of the reference parser "
            "(sillsdev/machine) on words that test the behaviour; a shape is one found in a grammar that tests it.", ""]
    out += label_table(data)
    return "\n".join(out).rstrip() + "\n"


def site_page(page: str, base: str) -> str:
    """The page for the web site: a relative link would not resolve there, so it goes to the file in the repository."""
    def absolute(match):
        return f"]({base.rstrip('/')}/{posixpath.normpath(posixpath.join(posixpath.dirname(PAGE), match[1]))})"

    return "---\ntitle: What the parser can do, by example\n---\n\n" + re.sub(r"\]\((?!#|https?:)([^)\s]+)\)", absolute, page)


def main(argv=()) -> int:
    data, problems = build()
    if "--json" in argv and not problems:
        json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return 0
    page = markdown(data)
    if "--site" in argv and not problems:
        if argv.index("--site") + 1 >= len(argv):
            print("--site needs the URL of the repository's files")
            return 2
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
    print(f"features: {counts['with_example']} of {counts['questions']} questions with an example, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
