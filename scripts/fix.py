"""`suite.py fix`: regenerate every derived number and table the docs repeat, so none can go stale.

What it rewrites (each is a pure function of the tree, so running it twice changes nothing):
  - the witness sentences of docs/witnesses.md, docs/README.md and stress/README.md (count and stress witness names where listed);
  - the counts of test cases, languages, edge cases, stress grammars, witnesses and XAmple-subset grammars that
    README.md, docs/README.md, docs/grammars.md and stress/README.md state (see COUNT_SITES);
  - the tier table of docs/grammars.md (scripts/tiers.py);
  - the XAmple subset lists of docs/grammars.md and the `[XAmple]` tag on each fixture bullet;
  - the "(N words)" count on each fixture bullet of docs/grammars.md that states exactly one (not the per-cell counts of a cell bullet): the case count of its words.yaml,
    listed plus generated no-parse words (the `caseCount` rule of docs/what-it-is.md); bullets without a count stay so;
  - a stub bullet in docs/grammars.md for each test case with no bullet, taken from the header sentence of its
    words.yaml (move the bullet to its group and say what it pins);
  - the generated tables of the cell-fixture READMEs (scripts/cell_readmes.py);
  - declined-rules.tsv and declined-shapes.tsv (scripts/declined.py, ADR 0014);
  - docs/features.md and docs/behaviours.md (scripts/features.py).

`suite.py check` runs `stale()` and fails with the hint to run `suite.py fix` when any of it differs.
Standard library plus PyYAML.
"""
import re
import sys
from pathlib import Path

from suite import ROOT, STRESS_GROUP, expand_words, fixture_dirs, fixture_id, load_words, read_text

HINT = "run: python3 scripts/suite.py fix"
STUB_HEADING = "## New test cases (move each bullet to its group and say what it pins)"

# (file, pattern, value keys): one capture group per key; every match is rewritten, and no match is a problem.
COUNT_SITES = (
    ("README.md", r"\*\*(\d+) conformance grammars\*\* \((\d+) languages, (\d+) edge cases\) · \*\*(\d+) stress grammars\*\* · \*\*(\d+) FieldWorks witnesses\*\*",
     ("conformance", "languages", "edge_cases", "stress", "witnesses")),
    ("README.md", r"^\|\s*XAmple\s*\|[^|\n]*?the (\d+) conformance and (\d+) stress grammars",
     ("xample_conformance", "xample_stress")),
    ("docs/what-it-is.md", r"Today the conformance manifest lists (\d+) test cases \((\d+) in `languages/`, (\d+) in `edge-cases/`\) with (\d+) words",
     ("conformance", "languages", "edge_cases", "case_count")),
    ("docs/what-it-is.md", r"That exceeds the (\d+) `- word:` lines", ("word_lines",)),
    ("docs/grammars.md", r"^The list has (\d+) test cases: (\d+) languages and (\d+) edge cases\.", ("conformance", "languages", "edge_cases")),
    ("docs/grammars.md", r"^All (\d+) conformance and (\d+) stress grammars are Hermit Crab grammars", ("conformance", "stress")),
    ("docs/grammars.md", r"\*\*(\d+) conformance grammars and (\d+) stress grammars\*\*", ("xample_conformance", "xample_stress")),
    ("docs/grammars.md", r"^The (\d+) grammars under `stress/`", ("stress",)),
    ("docs/grammars.md", r"grammars a FieldWorks project can produce\. All (\d+) are claims", ("stress",)),
    ("docs/README.md", r"^\| \[\.\./stress/README\.md\]\(\.\./stress/README\.md\) \| Active \| the (\d+) stress grammars", ("stress",)),
    ("docs/README.md", r"^stress/\s+(\d+) timing", ("stress",)),
    ("docs/README.md", r"^The (\d+) timing grammars in `stress/`", ("stress",)),
    ("stress/README.md", r"^These (\d+) grammars are for timing", ("stress",)),
    ("stress/README.md", r"^All (\d+) test cases are claims", ("stress",)),
    ("stress/README.md", r"\*\*(\d+) of (\d+) stress test cases carry a FieldWorks witness\*\*", ("stress_witnesses", "stress")),
    # The witness sentences below were hand-edited (issue #179): the counts and the name lists come from the tree.
    ("docs/witnesses.md", r"(?s)only the (\d+) test cases that carry one are certified \((\w+) of them, (.*?), are stress test cases; the other (\d+) stress test cases have none\)",
     ("witnesses", "stress_witness_word", "stress_witness_names", "stress_without_witness")),
    ("docs/README.md", r"^(\d+) of the (\d+) stress grammars have a FieldWorks witness so far", ("stress_witnesses", "stress")),
    ("stress/README.md", r"^All \d+ test cases are claims read from the loader, except (.*?), which carry witnesses\.", ("stress_witness_names",)),
    ("stress/README.md", r"so those (\w+) are certified, except that", ("stress_witness_word",)),
    ("stress/README.md", r"; the other (\d+) are not\.", ("stress_without_witness",)),
)

NUMBER_WORDS = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
                "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty")


def name_list(names: list) -> str:
    """`a`, `b` and `c` (a lone name stays alone)."""
    quoted = [f"`{n}`" for n in names]
    return quoted[0] if len(quoted) == 1 else ", ".join(quoted[:-1]) + " and " + quoted[-1]

XAMPLE_HEADING = "## Which engines run which grammars"
SUBSET_LISTS = (("#### Conformance subset", False), ("#### Stress subset", True))
BULLET = re.compile(r"^- `((?:languages|edge-cases)/[^`]+)`(: .*)?$")


def values(root: Path = ROOT) -> dict:
    """Every number the docs state, counted from the tree."""
    import check_grammars_md as cg

    conformance = fixture_dirs(root)
    stress = fixture_dirs(root, groups=(STRESS_GROUP,))
    groups = [fixture_id(d, root).split("/")[0] for d in conformance]
    texts = [(d / "words.yaml") for d in conformance]
    return {
        "case_count": sum(len(expand_words(load_words(t))) for t in texts),
        "word_lines": sum(len(re.findall(r"^\s*- word:", read_text(t), re.M)) for t in texts),
        "conformance": len(conformance),
        "languages": groups.count("languages"),
        "edge_cases": groups.count("edge-cases"),
        "stress": len(stress),
        "witnesses": sum(1 for d in conformance + stress if (d / "fieldworks").is_dir()),
        "stress_witnesses": sum(1 for d in stress if (d / "fieldworks").is_dir()),
        "stress_without_witness": sum(1 for d in stress if not (d / "fieldworks").is_dir()),
        "stress_witness_names": name_list(sorted(d.name for d in stress if (d / "fieldworks").is_dir())),
        "stress_witness_verb": "has a" if sum(1 for d in stress if (d / "fieldworks").is_dir()) == 1 else "have a",
        "stress_witness_word": (NUMBER_WORDS[n] if (n := sum(1 for d in stress if (d / "fieldworks").is_dir())) < len(NUMBER_WORDS) else str(n)),
        "xample_conformance": len(cg.xample_subset(conformance, root)),
        "xample_stress": len(cg.xample_subset(stress, root)),
    }


def apply_sites(path: str, text: str, vals: dict, sites=COUNT_SITES) -> tuple:
    """(new text, problems): every count site of `path` rewritten to `vals`."""
    problems = []
    for site_path, pattern, keys in sites:
        if site_path != path:
            continue
        matches = list(re.finditer(pattern, text, re.M))
        if not matches:
            problems.append(f"{path}: no count site matches {pattern!r}; fix.py COUNT_SITES and the page disagree")
            continue
        for match in reversed(matches):
            for index in range(len(keys), 0, -1):
                text = text[:match.start(index)] + str(vals[keys[index - 1]]) + text[match.end(index):]
    return text, problems


def header_sentence(words_yaml: Path) -> str:
    """The first sentence of the `#` header of a words.yaml, without a leading 'What this pins:'."""
    lines = []
    for line in words_yaml.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"):
            lines.append(line.lstrip("#").strip())
        elif lines or line.startswith(("language:", "---")):
            break
    text = " ".join(lines).strip()
    text = re.sub(r"^What this pins:\s*", "", text, flags=re.I)
    sentence = re.split(r"(?<=[.;])\s", text, maxsplit=1)[0].rstrip(".;").strip()
    return sentence or "TODO: say what this test case pins"


def stub_bullet(case_dir: Path, tagged: bool, root: Path = ROOT) -> str:
    data = load_words(case_dir / "words.yaml")
    tag = "[XAmple] " if tagged else ""
    return f"- `{fixture_id(case_dir, root)}`: {tag}{header_sentence(case_dir / 'words.yaml')} ({len(expand_words(data))} words)."


def split_xample(text: str) -> tuple:
    start = text.find(XAMPLE_HEADING + "\n")
    end = text.find("\n## ", start + len(XAMPLE_HEADING)) if start >= 0 else -1
    end = len(text) if end < 0 else end + 1
    return text[:start], text[start:end], text[end:]


def apply_subset_lists(section: str, subsets: dict) -> str:
    """Rewrite the bullet block under each '#### ... subset' heading of the XAmple section to the computed subset:
    entries still in it keep their place, new ones follow in id order."""
    for heading, is_stress in SUBSET_LISTS:
        start = section.find(heading + "\n")
        if start < 0:
            continue
        lines = section[start:].split("\n")
        first = next((i for i, line in enumerate(lines) if line.startswith("- `")), None)
        if first is None:
            continue
        last = first
        while last < len(lines) and lines[last].startswith("- `"):
            last += 1
        wanted = {i for i in subsets if i.startswith("stress/") == is_stress}
        kept = [i for i in (re.match(r"- `([^`]+)`", line).group(1) for line in lines[first:last]) if i in wanted]
        ids = kept + sorted(wanted - set(kept), key=lambda i: i.encode("utf-8"))
        block = [f"- `{i}`" + (" (needs `morpher-settings`)" if subsets[i] else "") for i in ids]
        section = section[:start] + "\n".join(lines[:first] + block + lines[last:])
    return section


def apply_tags_and_stubs(rest: str, tagged: dict, dirs: dict, root: Path) -> str:
    """Add or drop the [XAmple] tag on each fixture bullet and stub a bullet for each unlisted conformance fixture."""
    out, listed = [], set()
    for line in rest.split("\n"):
        match = BULLET.match(line)
        if match and match.group(1) in tagged:
            case, tail = match.group(1), match.group(2)
            listed.add(case)
            if tail is not None:
                body = tail[2:]
                has = body.startswith("[XAmple] ")
                if tagged[case] and not has:
                    body = "[XAmple] " + body
                elif not tagged[case] and has:
                    body = body[len("[XAmple] "):]
                line = f"- `{case}`: {body}"
        elif match:
            listed.add(match.group(1))
        out.append(line)
    text = "\n".join(out)
    missing = sorted((c for c in dirs if c not in listed), key=lambda c: c.encode("utf-8"))
    if missing:
        stubs = [stub_bullet(dirs[c], tagged.get(c, False), root) for c in missing]
        if STUB_HEADING in text:
            head, _, after = text.partition(STUB_HEADING + "\n\n")
            block, sep, tail = after.partition("\n\n## ")
            text = head + STUB_HEADING + "\n\n" + block.rstrip("\n") + "\n" + "\n".join(stubs) + ("\n\n## " + tail if sep else "\n")
        else:
            marker = "\n## Stress grammars\n"
            at = text.find(marker)
            new = "\n" + STUB_HEADING + "\n\n" + "\n".join(stubs) + "\n"
            text = text[:at] + new + text[at:] if at >= 0 else text.rstrip("\n") + "\n" + new
    return text


COUNTED_BULLET = re.compile(r"^- `((?:languages|edge-cases|stress/edge-cases)/[^`]+)`: .*$")
WORDS_COUNT = re.compile(r"\((\d+) words\)(?=\.(?:\s|$))")


def apply_word_counts(text: str, counts: dict) -> str:
    """Rewrite the '(N words)' of each fixture bullet that states exactly one to `counts[id]`. A cell bullet ('N cells in one grammar') or
    a bullet with several counts states per-cell counts, which this does not own; other bullets are untouched."""
    out = []
    for line in text.split("\n"):
        match = COUNTED_BULLET.match(line)
        if match and match.group(1) in counts:
            found = list(WORDS_COUNT.finditer(line))
            if len(found) == 1 and " cells in one grammar" not in line:
                only = found[0]
                line = line[:only.start(1)] + str(counts[match.group(1)]) + line[only.end(1):]
        out.append(line)
    return "\n".join(out)


def word_counts(root: Path = ROOT) -> dict:
    """fixture id -> words the fixture means (listed plus generated no-parse words)."""
    dirs = fixture_dirs(root) + fixture_dirs(root, groups=(STRESS_GROUP,))
    return {fixture_id(d, root): len(expand_words(load_words(d / "words.yaml"))) for d in dirs}


def computed(root: Path = ROOT) -> dict:
    """{relative path: regenerated text} for every file fix owns, as it should read now."""
    import cell_readmes
    import check_grammars_md as cg
    import declined
    import features
    import tiers

    tiers.facts.cache_clear()
    vals = values(root)
    texts = {}
    for path in {p for p, _, _ in COUNT_SITES}:
        texts[path] = (root / path).read_text(encoding="utf-8")
    problems = []
    for path in list(texts):
        texts[path], found = apply_sites(path, texts[path], vals)
        problems += found
    grammars = texts["docs/grammars.md"]
    tiers_new = tiers.block(tiers.compute(root))
    old = tiers.current_block(grammars)
    grammars = grammars.replace(old, tiers_new, 1) if old else grammars
    conformance = fixture_dirs(root)
    subsets = {**cg.xample_subset(conformance, root), **cg.xample_subset(fixture_dirs(root, groups=(STRESS_GROUP,)), root)}
    head, section, rest = split_xample(grammars)
    if section:
        section = apply_subset_lists(section, subsets)
    tagged = {i: (i in subsets) for i in (fixture_id(d, root) for d in conformance + fixture_dirs(root, groups=(STRESS_GROUP,)))}
    dirs = {fixture_id(d, root): d for d in conformance}
    grammars = apply_tags_and_stubs(head, tagged, {}, root) + section + apply_tags_and_stubs(rest, tagged, dirs, root)
    texts["docs/grammars.md"] = apply_word_counts(grammars, word_counts(root))
    cell_texts, cell_problems = cell_readmes.computed(root)
    texts.update(cell_texts)
    problems += cell_problems
    found = declined.rows(root)
    if found or (root / declined.TSV).is_file():
        texts[declined.TSV] = declined.render(found)
        texts[declined.SHAPES_TSV] = declined.render_shapes()
    if (root / features.PICKS).is_file():
        data, found = features.build(root)
        texts[features.PAGE] = features.markdown(data)
        texts[features.BEHAVIOURS_PAGE] = features.behaviours_markdown(data)
        problems += found
    texts["__problems__"] = problems
    return texts


def stale(root: Path = ROOT) -> list:
    """Problem lines: each file whose text differs from what `fix` would write, and every count site that matches nothing."""
    texts = computed(root)
    problems = list(texts.pop("__problems__"))
    for path, new in sorted(texts.items()):
        if not (root / path).is_file() or (root / path).read_text(encoding="utf-8") != new:
            problems.append(f"{path} has stale generated content; {HINT}")
    return problems


def write(root: Path = ROOT) -> list:
    """Rewrite every stale file; return the paths changed."""
    texts = computed(root)
    problems = texts.pop("__problems__")
    if problems:
        for problem in problems:
            print(problem)
        raise SystemExit("fix refused: the problems above make the generated content unreliable; correct them first")
    changed = []
    for path, new in sorted(texts.items()):
        target = root / path
        if not target.is_file() or target.read_text(encoding="utf-8") != new:
            target.write_text(new, encoding="utf-8", newline="\n")
            changed.append(path)
    for problem in problems:
        print(problem)
    return changed


def main() -> int:
    problems = stale()
    for problem in problems:
        print(problem)
    print(f"generated content: {len(problems)} stale")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
