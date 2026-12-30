"""`suite.py fix`: regenerate every derived number and table the docs repeat, so none can go stale.

What it rewrites (each is a pure function of the tree, so running it twice changes nothing):
  - the witness sentences of docs/witnesses.md, docs/README.md and stress/README.md (count and stress witness names where listed);
  - the counts of test cases, languages, edge cases, stress grammars, witnesses and XAmple-subset grammars that
    README.md, docs/README.md, docs/what-it-is.md and stress/README.md state (see COUNT_SITES);
  - docs/grammars.md in full (scripts/gen_grammars_md.py);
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

# (file, pattern, value keys): one capture group per key; every match is rewritten, and no match is a problem.
COUNT_SITES = (
    ("README.md", r"\*\*(\d+) conformance grammars\*\* \((\d+) languages, (\d+) edge cases\) · \*\*(\d+) stress grammars\*\* · \*\*(\d+) FieldWorks witnesses\*\*",
     ("conformance", "languages", "edge_cases", "stress", "witnesses")),
    ("README.md", r"^\|\s*XAmple\s*\|[^|\n]*?the (\d+) conformance and (\d+) stress grammars",
     ("xample_conformance", "xample_stress")),
    ("docs/what-it-is.md", r"Today the conformance manifest lists (\d+) test cases \((\d+) in `languages/`, (\d+) in `edge-cases/`\) with (\d+) words",
     ("conformance", "languages", "edge_cases", "case_count")),
    ("docs/what-it-is.md", r"That exceeds the (\d+) `- word:` lines", ("word_lines",)),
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


def computed(root: Path = ROOT) -> dict:
    """{relative path: regenerated text} for every file fix owns, as it should read now."""
    import cell_readmes
    import declined
    import features
    import gen_grammars_md

    vals = values(root)
    texts = {}
    for path in {p for p, _, _ in COUNT_SITES}:
        texts[path] = (root / path).read_text(encoding="utf-8")
    problems = []
    for path in list(texts):
        texts[path], found = apply_sites(path, texts[path], vals)
        problems += found
    texts[gen_grammars_md.PAGE] = gen_grammars_md.render(root)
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
