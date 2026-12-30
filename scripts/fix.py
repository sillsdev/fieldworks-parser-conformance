"""`suite.py fix`: regenerate every derived file committed in docs/ and root, so none can go stale.

What it rewrites (each is a pure function of the tree, so running it twice changes nothing):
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

from suite import ROOT

HINT = "run: python3 scripts/suite.py fix"

# Hand-maintained prose files no longer hardcode suite counts (all live counts live in generated docs/grammars.md).
COUNT_SITES = ()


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

    texts = {}
    problems = []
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
    return changed


def main() -> int:
    problems = stale()
    for problem in problems:
        print(problem)
    print(f"generated content: {len(problems)} stale")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
