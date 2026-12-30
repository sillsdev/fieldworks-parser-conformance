"""The suite's one script: every check, the generator of derived files, and the exception report.

    python3 scripts/suite.py check                 run every check (this is what CI runs)
    python3 scripts/suite.py generate [--out DIR]  write the derived files: both manifests, coverage.csv, rules.csv, labels.csv, core-tier.txt
    python3 scripts/suite.py new CASE              scaffold a test case (<tier>/<name>), then run fix; check fails until it is finished
    python3 scripts/suite.py fix                   regenerate the counts, tier table, XAmple lists, bullet stubs and cell-README tables the docs repeat
    python3 scripts/suite.py status [--strict]     list the rows of status.yaml by upstream state
    python3 scripts/suite.py labels [LABEL]        print the label-to-words table (or one label's words); never committed
    python3 scripts/suite.py expand CASE           print a test case's words with generated no-parse words expanded

Also the shared helpers the checks import. Standard library only; PyYAML is used when installed.
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURE_GROUPS = ("languages", "edge-cases")
STRESS_GROUP = Path("stress") / "edge-cases"

try:  # CI installs PyYAML; the fallback keeps the manifest tools usable without it.
    import yaml as _yaml
except ImportError:  # pragma: no cover - exercised only where PyYAML is absent
    _yaml = None


def read_text(path: Path) -> str:
    """UTF-8 text with a BOM stripped and line endings normalised to LF."""
    text = path.read_bytes().decode("utf-8-sig")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def sha256_text(path: Path) -> str:
    return hashlib.sha256(read_text(path).encode("utf-8")).hexdigest()


def fixture_dirs(root: Path = ROOT, groups=FIXTURE_GROUPS):
    """Yield every fixture directory (one holding grammar.xml and words.yaml), sorted by id."""
    found = []
    for group in groups:
        base = root / group
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            if (child / "grammar.xml").is_file() and (child / "words.yaml").is_file():
                found.append(child)
    return found


def fixture_id(directory: Path, root: Path = ROOT) -> str:
    return directory.relative_to(root).as_posix()


def have_yaml() -> bool:
    return _yaml is not None


def load_words(path: Path):
    """Return the parsed words.yaml (PyYAML required)."""
    if _yaml is None:
        raise RuntimeError("PyYAML is required: pip install -r scripts/requirements.txt")
    # The C parser reads the suite about ten times faster; PyYAML wheels carry it, a source build may not.
    return _yaml.load(read_text(path), Loader=getattr(_yaml, "CSafeLoader", _yaml.SafeLoader))


LABEL_SEP = " > "


def _data_lines(path: Path):
    for number, line in enumerate(read_text(path).split("\n"), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            yield number, line


def constructs(root: Path = ROOT) -> list:
    """The top level of the behaviour-label vocabulary: the lines of constructs.txt."""
    return [line.strip() for _, line in _data_lines(root / "constructs.txt")]


def child_labels(root: Path = ROOT) -> dict:
    """The lower levels, from labels.tsv: {label: (checked_against list, meaning)}, in file order."""
    found = {}
    for number, line in _data_lines(root / "labels.tsv"):
        columns = [c.strip() for c in line.split("\t")]
        if len(columns) != 3 or not all(columns):
            raise SystemExit(f"labels.tsv:{number}: expected label, checked_against and meaning separated by tabs")
        found[columns[0]] = ([c for c in columns[1].split(";") if c], columns[2])
    return found


def vocabulary(root: Path = ROOT) -> list:
    """Every behaviour label a word may carry: the constructs, then the child labels."""
    return constructs(root) + list(child_labels(root))


def word_labels(word: dict) -> list:
    """The behaviour labels of a listed or generated word: its own, then those of its parses, without repeats."""
    found = list(word.get("exercises") or [])
    for parse in word.get("parses") or []:
        found += [label for label in parse.get("exercises") or [] if label not in found]
    return found


def label_problem(word: dict):
    """Why a word breaks the one-label rule, or None. A word carries exactly one behaviour label: the distinct labels of
    the word and of all its parses together number one (a parse may repeat the word's label, never add another)."""
    found = word_labels(word)
    if not found:
        return "has no behaviour label"
    if len(found) > 1:
        return f"carries {len(found)} behaviour labels, not one: {'; '.join(found)}"
    return None


MAX_GENERATED_SPACE = 100_000


def generated_space_size(rule: dict) -> int:
    """How many words one generated_no_parse rule spans (before listed words are removed)."""
    alphabet = len(rule["alphabet"])
    return sum(alphabet ** length for length in range(rule.get("min_length", 1), rule["max_length"] + 1))


def expand_words(data: dict) -> list:
    """The word list a test case means: its listed `words`, then the words its `generated_no_parse` rules expand to.

    This is the reference expander (PROTOCOL.md section 13); every consumer must produce exactly this list, as a
    multiset, and may order it as it likes. Each rule is walked in file order, by length from `min_length` (default
    1) up to `max_length`, and within a length in alphabet order (the first alphabet entry varies slowest). A word
    that is listed under `words`, or was produced by an earlier rule, is skipped, so a listed word always wins. Every
    generated word is `{word, note, expect_fail: true}` plus the rule's `exercises` when it has one. Analyses are
    never generated.
    """
    import itertools

    words = list(data["words"])
    seen = {w["word"] for w in words}
    for rule in data.get("generated_no_parse") or []:
        if generated_space_size(rule) > MAX_GENERATED_SPACE:
            raise ValueError(f"generated_no_parse rule spans more than {MAX_GENERATED_SPACE} words: {rule}")
        for length in range(rule.get("min_length", 1), rule["max_length"] + 1):
            for symbols in itertools.product(rule["alphabet"], repeat=length):
                text = "".join(symbols)
                if text in seen:
                    continue
                seen.add(text)
                entry = {"word": text, "note": rule["note"], "expect_fail": True}
                if "exercises" in rule:
                    entry["exercises"] = list(rule["exercises"])
                words.append(entry)
    return words


def load_expanded_words(path: Path) -> list:
    """The expanded word list of a words.yaml (listed words, then generated no-parse words)."""
    return expand_words(load_words(path))


def words_summary(path: Path):
    """Return (language, case_count, expect_crash) for a words.yaml."""
    if _yaml is not None:
        data = load_words(path)
        return data["language"], len(expand_words(data)), bool(data.get("expect_crash", False))
    text = read_text(path)
    if re.search(r"^generated_no_parse:", text, re.M):
        raise RuntimeError("PyYAML is required to count a test case with generated_no_parse: pip install -r scripts/requirements.txt")
    language = re.search(r"^language:\s*(.+?)\s*$", text, re.M).group(1).strip("\"'")
    crash = re.search(r"^expect_crash:\s*true\s*$", text, re.M) is not None
    count, in_words = 0, False
    for line in text.split("\n"):
        if re.match(r"^words:\s*$", line):
            in_words = True
            continue
        if in_words and re.match(r"^[A-Za-z_][\w-]*:", line):
            in_words = False
        if in_words and re.match(r"^\s*- word:", line):
            count += 1
    # The first `- word:` indent defines the top-level list; variants nest deeper but sit
    # under their own `words:` key inside `variants:`, which ends this block above.
    return language, count, crash


# Each check is a module with main() -> exit code; they stay runnable on their own.
CHECKS = (
    ("status.yaml is well formed", "exceptions"),
    ("words.yaml matches the schema", "check_words_schema"),
    ("derived files generate and their invariants hold", "check_derived"),
    ("grammar.xml matches the DTD", "check_dtd"),
    ("No two boundaries of a table share a representation", "check_boundaries"),
    ("No rule is listed both on a stratum and in a template slot", "check_double_listed"),
    ("No unfinished `suite.py new` scaffold", "check_scaffold"),
    ("Every grammar element is reached by a word or listed in unused-allowed.tsv", "check_unused"),
    ("every word carries a behaviour label from the vocabulary", "check_labels"),
    ("docs/grammars.md and stress/README.md list every test case", "check_grammars_md"),
    ("FieldWorks witnesses are well formed", "check_fwdata"),
    ("Every grammar is representable in FieldWorks editors", "check_editor_shapes"),
    ("vendor/fieldworks matches its PROVENANCE hashes", "vendor_fieldworks"),
    ("Calibration families are well formed", "check_calibration"),
    ("Every shape FieldWorks cannot write has a verdict", "check_verdicts"),
    ("docs/renames.tsv is a sound, append-only contract", "check_renames"),
    ("Generated counts, tables and stubs are current (suite.py fix)", "fix"),
    ("Feature page picks are sound and docs/features.md and docs/behaviours.md are current", "features"),
    ("Relative links resolve", "check_links"),
    ("No private paths, emails or user names", "privacy_lint"),
)


def run_checks() -> int:
    import importlib

    failed = []
    for title, module in CHECKS:
        print(f"== {title}")
        sys.stdout.flush()
        if importlib.import_module(module).main():
            failed.append(title)
    print("== " + ("FAILED: " + "; ".join(failed) if failed else f"all {len(CHECKS)} checks passed"))
    return 1 if failed else 0


def main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="run every check")
    new = sub.add_parser("new", help="scaffold a test case: directory, header, grammar skeleton, bullet stub, label line; then fix")
    new.add_argument("case", help="<tier>/<name>: edge-cases/some-name or languages/some-name")
    sub.add_parser("fix", help="regenerate every derived count, table and stub in the docs (idempotent)")
    generate = sub.add_parser("generate", help="write the derived files")
    generate.add_argument("--out", default=str(ROOT / "generated"), help="directory to write into (default: generated/, untracked)")
    expand = sub.add_parser("expand", help="print a test case's expanded word list as JSON (the reference expander)")
    expand.add_argument("case", help="a test case directory or its words.yaml")
    labels = sub.add_parser("labels", help="the label-to-words table: duplicates and unique checks")
    labels.add_argument("label", nargs="?", help="list the test cases and words carrying this label; a construct lists its children's words too")
    status = sub.add_parser("status", help="list status.yaml rows by upstream state")
    status.add_argument("--machine-checkout", help="a sillsdev/machine checkout, for engine ancestry")
    status.add_argument("--strict", action="store_true", help="exit 1 if any row needs action")
    args = parser.parse_args(argv)
    if args.command == "check":
        return run_checks()
    if args.command == "new":
        import scaffold

        return scaffold.new(args.case)
    if args.command == "fix":
        import fix

        changed = fix.write()
        for path in changed:
            print(f"rewrote {path}")
        print(f"fix: {len(changed)} files changed" if changed else "fix: nothing to change")
        return 0
    if args.command == "generate":
        import derive

        for name in derive.write_all(Path(args.out)):
            print(f"wrote {Path(args.out) / name}")
        return 0
    if args.command == "labels":
        import derive

        return derive.print_labels(args.label)
    if args.command == "expand":
        import json

        target = Path(args.case)
        words = load_expanded_words(target / "words.yaml" if target.is_dir() else target)
        json.dump(words, sys.stdout, ensure_ascii=False, indent=1)
        print()
        return 0
    import exceptions

    return exceptions.report(args.machine_checkout, args.strict)


if __name__ == "__main__":
    sys.exit(main())
