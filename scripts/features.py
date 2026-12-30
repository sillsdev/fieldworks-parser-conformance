#!/usr/bin/env python3
"""The feature showcase (docs/features.md) and suite behaviour inventory (docs/behaviours.md).

    python3 scripts/features.py            check the picks and that both pages are current (suite.py check runs this)
    python3 scripts/features.py --write    rewrite both pages (suite.py fix does this too)
    python3 scripts/features.py --json     print the same content as JSON, for typesetting
    python3 scripts/features.py --site URL write docs/features.md for a web site to stdout: links into the repository
                                           go to URL (for example https://github.com/OWNER/REPO/blob/SHA)

docs/feature-picks.tsv holds the questions and their sections, the only text written for the page, and points at a word of
a test case. The word, its explanation (the first paragraph of its note) and the refused word come from words.yaml, the
rules from grammar.xml (scripts/rules_render.py), the behaviour inventory from constructs.txt, labels.tsv, status.yaml
and the declined files, and the limits from declined-shapes.tsv and docs/fieldworks-cannot-say.md. Standard library plus PyYAML.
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
BEHAVIOURS_PAGE = "docs/behaviours.md"
PICKS = "docs/feature-picks.tsv"
HEADER = ["section", "question", "test case", "word", "refused word", "rules"]
KEYS = ("section", "question", "case", "word", "refused", "rules")
SHOW = ("templates", "layers", "limits")
MAX_QUESTION_WORDS, MAX_NOTE_SENTENCES = 12, 3
SECTION_SUMMARIES = {
    "Sound changes": "deletion, epenthesis, assimilation, merger, gemination, degemination, vowel harmony, metathesis, boundaries, rule ordering, exceptions",
    "Tone and stress": "combining tone marks, tone-only morphology, high-tone spreading, stress placement",
    "Affixes": "prefixes, suffixes, circumfixes, infixes, ablaut, root-and-pattern, subtraction, zero affixes, category change, repetition, order, co-occurrence",
    "Copying": "full reduplication, partial reduplication, fixed vowel, phonological change in copies",
    "Forms of affixes and stems": "phonological allomorphy, inflection class, grammatical features, free variation, stem names",
    "Inflection": "required template slots, affix agreement",
    "Compounds": "head-final order, compound output inflection class",
    "Clitics": "proclitics and enclitics, sound rules across clitic boundaries",
    "Spelling and unknown words": "multiple spellings per sound, guessing unknown roots",
}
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
    cannot, seen, inside = [], set(), False
    for line in read_text(suite.root / "docs" / "fieldworks-cannot-say.md").split("\n"):
        if line.startswith("| # | Construct | HCLoader / Editor | Verdict | Why / Ticket |"):
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not line.startswith("|---"):
            cols = re.split(r"(?<!\\)\|", line)
            number, construct = cols[1].strip(), cols[2].strip()
            if not construct.startswith("~~") and number not in seen:
                seen.add(number)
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
    gloss = part["gloss"]
    if gloss and re.match(rf"^{re.escape(part['id'])}\s*\(", gloss):
        gloss = ""
    return f"{part['id']} ‘{gloss}’" if gloss else part["id"]


def site_part_text(part: dict) -> str:
    """Morpheme display for --site: drop synthetic _feed/_tone suffixes and internal camelCase/dot-prefixed glosses."""
    pid = re.sub(r"_(?:feed|tone)\b", "", part["id"])
    gloss = part["gloss"]
    if gloss:
        gloss = re.sub(r"^root\.", "", gloss)
        if re.search(r"[a-z][A-Z]", gloss) or re.match(rf"^{re.escape(pid)}\s*\(", gloss):
            gloss = ""
    return f"{pid} ‘{gloss}’" if gloss else pid


def format_rule_notation(text: str) -> str:
    """Normalize ASCII `0 >` / `>` rewrite arrows to match the page's `∅ →` notation."""
    return (text or "").replace("0 > ", "∅ → ").replace(" > ", " → ")


def link_issue_refs(text: str) -> str:
    """Turn bare `owner/repo#N` references into GitHub issue links."""
    return re.sub(r"([\w.-]+/[\w.-]+#\d+)", lambda m: ref_link(m[1]), text or "")


def lower_sentence_start(text: str) -> str:
    """Lowercase the first word of a label meaning unless it starts with an acronym."""
    if len(text) > 2 and text[:2] == "A " and text[2].islower():
        return "a " + text[2:]
    if len(text) > 1 and text[0].isupper() and text[1].islower():
        return text[0].lower() + text[1:]
    return text


def space_slash(text: str) -> str:
    """Insert spaces around unspaced slashes so narrow Markdown table columns can wrap."""
    return re.sub(r"(?<!\s)/(?!\s)", " / ", text or "")


def title(entry: dict) -> str:
    return entry["question"]


def entry_lines(entry: dict, *, details: bool = True, site: bool = False) -> list:
    case = entry["test_case"]
    render_part = site_part_text if site else part_text
    analyses = list(dict.fromkeys(" + ".join(render_part(p) for p in parse["parts"]) for parse in entry["parses"]))
    lines = [f"### {title(entry)}", "", f"**`{entry['word']}`** = {', or '.join(analyses)}. {entry['note']}"]
    if entry["refused"]:
        lines += ["", f"**Not accepted:** `{entry['refused']}`. {entry['refused_note']}"]
    lines.append("")
    if site:
        lines += [f"[See grammar and rules](features.md#{slug(title(entry))})", ""]
        return lines
    if details:
        lines += ["<details>", f"<summary>Rules and classes ({case})</summary>", ""]
    for line in entry["rules"]:
        lines.append(f"  - {line.strip()}" if line.startswith("  ") else f"- {line}")
    if entry["classes"]:
        lines.append("- Classes: " + "; ".join(f"{name} = {members}" for name, members in entry["classes"].items()))
    source = f"[grammar](../{case}/grammar.xml) · [words](../{case}/words.yaml)"
    if details:
        lines += ["", source, "", "</details>", ""]
    else:
        lines += ["", f"Source: {source}", ""]
    return lines


def cell(text: str) -> str:
    return (text or "").replace("|", "\\|")


def example_link(row: dict, anchors: dict) -> str:
    if row["entry"]:
        return f"[`{cell(row['word'])}`](features.md#{anchors[row['entry']]})"
    if row["test_case"]:
        return f"[`{cell(row['word'])}`](../{row['test_case']}/words.yaml)"
    return ""


def defect_and_declined(row: dict) -> str:
    defects = [ref_link(ref).replace("[sillsdev/machine#", "[#", 1) for ref in row["reference_defects"]]
    return " · ".join(defects + list(row["declined_shapes"]))


def behaviours_markdown(data: dict) -> str:
    anchors = {e["number"]: slug(title(e)) for e in data["entries"] if e["word"]}
    top = [row for row in data["labels"] if LABEL_SEP not in row["label"]]
    children = [row for row in data["labels"] if LABEL_SEP in row["label"]]
    out = [
        "# Suite behaviours and reference defects", "",
        "<!-- generated by scripts/features.py --write; do not edit by hand -->", "",
        "Each behaviour label tested in the conformance suite has an example word, known reference defects "
        "(`sillsdev/machine` issues), and declined rule shapes ([ADR 0014](adr/0014-declined-rules.md)). "
        "For a linguist-facing list of examples, see [features.md](features.md).", "",
        f"## Top-level constructs ({len(top)})", "",
        "| Construct | Example | Defects & declined |",
        "|---|---|---|",
    ]
    for row in top:
        out.append(f"| {cell(space_slash(row['label']))} | {example_link(row, anchors)} | {defect_and_declined(row)} |")
    out += ["", f"## Detailed behaviours by construct ({len(children)})", ""]
    groups = {}
    for row in children:
        parent = row["label"].split(LABEL_SEP)[0]
        groups.setdefault(parent, []).append(row)
    for parent, rows in groups.items():
        out += [
            f"### {space_slash(parent)} ({len(rows)})", "",
            "| Behaviour | Example | Defects & declined |",
            "|---|---|---|",
        ]
        for row in rows:
            name = " › ".join(space_slash(part) for part in row["label"].split(LABEL_SEP)[1:])
            meaning = lower_sentence_start(space_slash(row["meaning"]))
            desc = f"**{cell(name)}**: {cell(meaning)}" if meaning else f"**{cell(name)}**"
            out.append(f"| {desc} | {example_link(row, anchors)} | {defect_and_declined(row)} |")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def section_summary(name: str, inside: list) -> str:
    if name in SECTION_SUMMARIES:
        return SECTION_SUMMARIES[name]
    return ", ".join(e["question"].rstrip("?").lower() for e in inside if e["word"])


def declined_shapes_table(shapes: list, *, site: bool = False) -> list:
    if site:
        out = [
            "| Shape | Pattern and rewrite | Request |",
            "|---|---|---|",
        ]
        for shape in shapes:
            pattern = format_rule_notation(shape["looks_like"])
            alternative = format_rule_notation(shape["alternative"])
            desc = f"{cell(pattern)}. Write instead: {cell(alternative)}"
            out.append(f"| `{cell(shape['shape'])}` | {desc} | [Ask for it]({shape['request_url']}) |")
        return out
    out = [
        "| Shape | Pattern and rewrite | Issue |",
        "|---|---|---|",
    ]
    for shape in shapes:
        pattern = format_rule_notation(shape["looks_like"])
        alternative = format_rule_notation(shape["alternative"])
        issue = link_issue_refs(shape["reason"]).rstrip(".")
        desc = f"{cell(pattern)}. Write instead: {cell(alternative)}"
        tracking = f"{cell(issue)} · [Ask for it]({shape['request_url']})"
        out.append(f"| `{cell(shape['shape'])}` | {desc} | {tracking} |")
    return out


def markdown(data: dict, *, details: bool = True, site: bool = False) -> str:
    counts = data["counts"]
    sections = list(dict.fromkeys(e["section"] for e in data["entries"]))
    missing = [e for e in data["entries"] if not e["word"]]
    if site:
        details = False
        out = [
            "FieldWorks morphological parsers break inflected words into roots and affixes to support dictionary "
            "lookup, interlinear glossing, and spellcheck. Most examples use invented words so each rule stands out "
            "clearly, paired with a plain-English explanation and, where useful, a spelling the same grammar rejects.", "",
        ]
    else:
        out = ["# What the parser can do, by example", ""]
        if details:
            out += ["<!-- generated by scripts/features.py --write; do not edit by hand -->", ""]
        out += [
            "FieldWorks morphological parsers break words into roots, affixes, and sound changes. Below, "
            f"{counts['with_example']} of {counts['questions']} questions pair a word with a plain-English "
            "explanation and, where useful, a spelling the same grammar rejects. Expected results come from the "
            "reference parser, C# HermitCrab ([ADR 0002](adr/0002-reference-is-the-only-source-of-expected-results.md)), "
            "except where [status.yaml](../status.yaml) records a reference defect "
            "([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)); none of the words shown has a "
            "recorded defect. See [behaviours.md](behaviours.md) for the full behaviour and defect inventory.", "",
        ]
    out += [
        "## At a glance", "",
        "| Area | Examples | Covered |",
        "|---|---|---|",
    ]
    for name in sections:
        inside = [e for e in data["entries"] if e["section"] == name]
        with_ex = sum(1 for e in inside if e["word"])
        count = f"{with_ex}" if (site or with_ex == len(inside)) else f"{with_ex} of {len(inside)}"
        out.append(f"| [{name}](#{slug(name)}) | {count} | {cell(section_summary(name, inside))} |")
    pointers = [f"[Not yet illustrated ({len(missing)})](#not-yet-illustrated)"] if (missing and not site) else []
    pointers.append("[Limits](#limits)")
    if site:
        pointers.append("[For parser developers](#for-parser-developers)")
    out += ["", "Also on this page: " + " · ".join(pointers) + ".", ""]
    if not site:
        sound_note = (
            "`h → ∅ / V _ V` means that h is dropped between two sounds of class V. The `_` marks "
            "the place of the change, `#` the edge of the word, `+` a boundary between parts, `(X)` an optional X, "
            "`X*` any number of X, `X+` one or more. The notation omits optional morpheme boundaries at stem edges."
        )
        if details:
            out += ["<details>", "<summary>Reading a sound rule</summary>", "", sound_note, "", "</details>", ""]
        else:
            out += [f"**Reading a sound rule.** {sound_note}", ""]
    for name in sections:
        inside = [e for e in data["entries"] if e["section"] == name]
        out += [f"## {name}", ""]
        for e in inside:
            if e["word"]:
                out += entry_lines(e, details=details, site=site)
    if missing and not site:
        out += [
            "## Not yet illustrated", "",
            "These questions do not have a worked example on this page yet. Most are waiting for a clean, "
            "self-contained example; compound linking sounds are not yet exported by FieldWorks's loader.", "",
        ]
        for e in missing:
            out.append(f"- {e['question']} ({e['section']})")
        out.append("")
    n_cannot = len(data["limits"]["fieldworks_cannot_write"])
    if site:
        out += [
            "## Limits", "",
            "A few patterns are outside what the examples show:", "",
            "- **Compound linking sounds:** FieldWorks's parser loader does not yet export linking sounds between compound parts (`LT-22824`).",
            "- **Rare overlapping sound rules:** A few sound-rule shapes that insert or rewrite overlapping sequences are best written as two ordered rules (`∅` = nothing, `#` = word edge, `_` = position).", "",
        ]
        out += declined_shapes_table(data["limits"]["declined_shapes"], site=True)
        out += [
            "", "## For parser developers", "",
            "Expected results come from C# HermitCrab "
            "([ADR 0002](adr/0002-reference-is-the-only-source-of-expected-results.md)), except where "
            "[status.yaml](../status.yaml) records a reference defect "
            "([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)); none of the words shown above has a "
            "recorded defect. Declined rule shapes are specified in [ADR 0014](adr/0014-declined-rules.md) and "
            "[declined-shapes.tsv](../declined-shapes.tsv). See [behaviours.md](behaviours.md) for every construct, "
            "child behaviour, known reference defect, and declined shape in the suite.", "",
            "Tracking issues for declined rule shapes:", "",
        ]
        for shape in data["limits"]["declined_shapes"]:
            issue = link_issue_refs(shape["reason"]).rstrip(".")
            out.append(f"- `{shape['shape']}`: {issue}.")
        out += [
            "",
            f"The HermitCrab XML format (`HermitCrabInput.dtd`) can express {n_cannot} additional constructs that "
            "FieldWorks (`HCLoader.cs`) cannot write, so the suite omits them. See "
            "[what FieldWorks cannot say](fieldworks-cannot-say.md) for the full list and verdicts.",
        ]
    else:
        out += [
            "## Limits", "", "### Rule shapes a parser may decline", "",
            "A parser reports each of these and names what to write instead "
            "([ADR 0014](adr/0014-declined-rules.md), [declined-shapes.tsv](../declined-shapes.tsv)).", "",
        ]
        out += declined_shapes_table(data["limits"]["declined_shapes"])
        out += [
            "", "### Out of scope for FieldWorks", "",
            f"The HermitCrab XML format can express {n_cannot} additional constructs that FieldWorks itself cannot write, "
            "so the conformance suite omits them. See [what FieldWorks cannot say](fieldworks-cannot-say.md) for the full "
            "list and verdicts.", "",
            "See [behaviours.md](behaviours.md) for every construct, child behaviour, known reference defect, "
            "and declined shape in the suite.",
        ]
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
    if "--site" in argv and not problems:
        if argv.index("--site") + 1 >= len(argv):
            print("--site needs the URL of the repository's files")
            return 2
        sys.stdout.write(site_page(markdown(data, details=False, site=True), argv[argv.index("--site") + 1]))
        return 0
    page = markdown(data)
    pages = {PAGE: page, BEHAVIOURS_PAGE: behaviours_markdown(data)}
    for rel, content in pages.items():
        target = ROOT / rel
        if "--write" in argv and not problems:
            target.write_text(content, encoding="utf-8", newline="\n")
        elif not target.is_file() or read_text(target) != content:
            problems.append(f"{rel} is out of date. run: python3 scripts/suite.py fix")
    for problem in problems:
        print(problem)
    counts = data["counts"]
    print(f"features: {counts['with_example']} of {counts['questions']} questions with an example, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
