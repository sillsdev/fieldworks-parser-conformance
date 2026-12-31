"""status.yaml: tracked departures from the contract (ADR 0007, ADR 0016, PROTOCOL.md section 12).

load() reads it, problems() checks it against schema/status.schema.json and the test cases it names, and report()
resolves each row's upstream reference (scripts/upstream.py) and groups the rows by what the owner must do.
Needs PyYAML and jsonschema (scripts/requirements.txt); the report also needs an authenticated gh for states.
"""
import json
import re
import sys

from suite import ROOT, fixture_dirs, fixture_id, load_expanded_words, load_words
from upstream import resolve

STATUS = ROOT / "status.yaml"
NO_PARSE = "no parse"
GROUPS = [
    ("merged", "MERGED: re-point the reference commit past the merge, then delete the row"),
    ("closed-unmerged", "CLOSED UNMERGED: decide, retire (docs/fieldworks-cannot-say.md or git history) or re-check"),
    ("issue-closed", "ISSUE CLOSED: decide, retire or re-check"),
    ("rejected", "REJECTED (Jira Won't Fix/Won't Do): decide, retire or re-check"),
    ("unreadable", "UNREADABLE: gh could not read these GitHub refs, so the rows are unchecked (strict fails)"),
    ("pending", "PENDING"),
    ("satisfied", "SATISFIED"),
]


def load(path=STATUS) -> list:
    """The rows of status.yaml, or [] when it does not exist."""
    if not path.is_file():
        return []
    return (load_words(path) or {}).get("exceptions") or []


def test_cases() -> dict:
    """Every conformance test case id (languages/ and edge-cases/; stress words are a parity workload and take no
    exceptions) -> {word: its expected signatures, sorted; [] for a rejected or skipped word}. A word row may sit on a
    parsing word too."""
    found = {}
    for d in fixture_dirs():
        found[fixture_id(d)] = {w["word"]: sorted(p["signature"] for p in w.get("parses") or []) for w in load_expanded_words(d / "words.yaml")}
    return found


def case_variants() -> dict:
    """Every test case id -> {variant name: {word: its expected signatures in that variant's run, sorted}}; {} when the
    test case has no `variants`."""
    found = {}
    for d in fixture_dirs():
        variants = (load_words(d / "words.yaml") or {}).get("variants") or []
        found[fixture_id(d)] = {
            v["name"]: {w["word"]: sorted(p["signature"] for p in w.get("parses") or []) for w in v.get("words") or []}
            for v in variants
        }
    return found


# Checks no census row refines (the names the machine gate's `check/<name>` offences carry).
NAMED_CHECKS = frozenset({"check/language-foot-features", "check/mpr-feature-groups"})
# Base engine-deviation refs exempt from requiring variant rows when a variant repeats the base output:
# deletion-cells-affix `pa` at del-reapps-two/three keeps base output under #679 without variant rows.
VARIANT_EXEMPT_REFS = frozenset({"sillsdev/machine#679"})
SHAPES = ROOT / "fieldworks-writable-shapes.tsv"


def census_keys(path=SHAPES) -> set:
    """The keys a row's `shapes` may list: `<kind>/<member>` of every census row, plus the named checks."""
    lines = path.read_text(encoding="utf-8").splitlines()[1:]
    return {"/".join(line.split("\t")[:2]) for line in lines if line} | NAMED_CHECKS


def _set_classes(signature: str) -> str:
    """A signature with the members of each bracketed class sorted: PROTOCOL.md section 4 compares them as a set.
    A member is one character or a parenthesized multi-character segment such as `(ch)`, which stays whole."""
    members = lambda body: "".join(sorted(re.findall(r"\([^)]*\)|.", body)))  # a member is one character or a (digraph)
    return re.sub(r"\[(\^?)([^\]]*)\]", lambda m: "[" + m.group(1) + members(m.group(2)) + "]", signature)


def actual_signatures(actual: str) -> list:
    """The signatures an `actual` value names: [] for `no parse`, else its `; `-joined signatures."""
    return [] if actual == NO_PARSE else actual.split("; ")


def actual_problems(actual: str, expected: list) -> list:
    """Why a word row's `actual` is not a machine-readable output that differs from the contract signatures (ADR 0016)."""
    sigs = actual_signatures(actual)
    if any("|" not in s or ";" in s or s != s.strip() for s in sigs):
        return [f"actual must be `{NO_PARSE}` or signatures (morph chain, then |, then shape) joined by '; ', and is {actual!r}"]
    if sigs != sorted(sigs):
        return [f"actual signatures must be sorted ordinally: {'; '.join(sorted(sigs))!r}"]
    if [_set_classes(s) for s in sigs] == [_set_classes(s) for s in expected]:
        return ["actual equals the word's contract result in words.yaml, so the row is no deviation"]
    return []


# The markers a row's reason may cite a comment with, each with the ADR that defines it.
RULING = "Owner ruling:"
WONT_FIX = "Won't fix:"
CITATIONS = ((RULING, "ADR 0012"), (WONT_FIX, "ADR 0014"))
RULING_URL = re.compile(r"^ (https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)#issuecomment-\d+)(?![\w#/-])")


def ruling_problems(row: dict) -> list:
    """Why an `Owner ruling:` (ADR 0012) or `Won't fix:` (ADR 0014) in a row's reason is not a citation of a comment on
    the row's own issue. Each occurrence must be followed by
    `https://github.com/<owner>/<repo>/issues/<N>#issuecomment-<digits>` with `<owner>/<repo>#<N>` equal to the row's
    `ref`. Only an engine-deviation row with `actual` may carry one."""
    reason = row["reason"]
    found = []
    for marker, adr in CITATIONS:
        if marker not in reason:
            continue
        if row["kind"] != "engine-deviation" or "actual" not in row:
            found.append(f"`{marker}` appears only on an engine-deviation row that has `actual` ({adr})")
            continue
        for m in re.finditer(re.escape(marker), reason):
            url = RULING_URL.match(reason[m.end():])
            if not url:
                found.append(f"`{marker}` must be followed by a URL of the form https://github.com/<owner>/<repo>/issues/<N>#issuecomment-<digits>")
            elif f"{url.group(2)}#{url.group(3)}" != row["ref"]:
                found.append(f"`{marker}` cites {url.group(2)}#{url.group(3)}, and the row's ref is {row['ref']}")
    return found


def problems(path=STATUS, cases=None, variants=None, shapes=None) -> list:
    from jsonschema import Draft202012Validator

    if not path.is_file():
        return []
    schema = json.loads((ROOT / "schema" / "status.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    data = load_words(path)
    found = [
        f"status.yaml: {'/'.join(str(p) for p in e.absolute_path) or '(root)'}: {e.message[:200]}"
        for e in sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.absolute_path))
    ]
    if found:
        return found
    variants = case_variants() if cases is None and variants is None else (variants or {})
    cases = test_cases() if cases is None else cases
    shapes = census_keys() if shapes is None else shapes
    seen = set()
    for row in data["exceptions"]:
        where = (f"status.yaml: {row['case']}" + (f" word {row['word']!r}" if "word" in row else "")
                 + (f" variant {row['variant']!r}" if "variant" in row else ""))
        expected = None
        if row["case"] not in cases:
            found.append(f"{where}: names no test case")
        elif "word" in row and row["word"] not in cases[row["case"]]:
            found.append(f"{where}: the test case has no such word")
        elif "variant" in row and row["variant"] not in variants.get(row["case"], {}):
            found.append(f"{where}: the test case has no such variant (its words.yaml `variants` name "
                         f"{', '.join(sorted(variants.get(row['case'], {}))) or 'none'})")
        elif "word" in row:
            expected = (variants[row["case"]][row["variant"]] if "variant" in row else cases[row["case"]]).get(row["word"])
            if expected is None:
                found.append(f"{where}: the variant has no such word")
            else:
                found.extend(f"{where}: {m}" for m in actual_problems(row["actual"], expected))
        found.extend(f"{where}: shapes lists {k!r}, which is no census row of fieldworks-writable-shapes.tsv "
                     f"(<kind>/<member>) and no named check" for k in row.get("shapes", []) if k not in shapes)
        found.extend(f"{where}: {m}" for m in ruling_problems(row))
        key = (row["case"], row.get("word"), row.get("variant"), row.get("engine"), row["ref"])
        if key in seen:
            found.append(f"{where}: duplicate row for {row['ref']}")
        seen.add(key)
    for row in data["exceptions"]:
        if (row["kind"] != "engine-deviation" or "word" not in row or "variant" in row
                or row["ref"] in VARIANT_EXEMPT_REFS or row["case"] not in cases
                or row["word"] not in cases[row["case"]]):
            continue
        base_expected = [_set_classes(s) for s in cases[row["case"]][row["word"]]]
        for variant_name, variant_words in sorted(variants.get(row["case"], {}).items()):
            if row["word"] not in variant_words:
                continue
            if [_set_classes(s) for s in variant_words[row["word"]]] != base_expected:
                continue
            if (row["case"], row["word"], variant_name, row.get("engine"), row["ref"]) not in seen:
                found.append(
                    f"status.yaml: {row['case']} word {row['word']!r}: base engine-deviation {row['ref']} "
                    f"has identical contract output in variant {variant_name!r}; add a matching variant row"
                )
    return found


def has_owner_ruling(row: dict) -> bool:
    """Whether an engine-deviation engine row carries a valid `Owner ruling:` citation (ADR 0012, ADR 0015, ADR 0016)."""
    return (row.get("kind") == "engine-deviation"
            and row.get("affects") == "engine"
            and "actual" in row
            and RULING in row.get("reason", "")
            and not ruling_problems(row))


def entry(row: dict) -> dict:
    """A row as scripts/upstream.py reads an upstream entry."""
    return {"ref": row["ref"], "kind": row["ref_type"], "head": row.get("head"), "affects": row["affects"], "note": row["reason"],
            "shapes": row.get("shapes"), "owner_ruling": has_owner_ruling(row)}


def report(machine_checkout=None, strict=False, rows=None, resolver=resolve, check=problems) -> int:
    """Print every row by state. Exit 0 always; with strict, 1 when any row is merged, closed-unmerged, issue-closed or
    rejected, when a GitHub ref could not be read (each such row is named with the fix), or when `check()` finds a
    problem in the file (a `variant` the test case does not define, a `shapes` key no census row names). A Jira row with
    no credentials stays pending and gets one warning line."""
    rows = load() if rows is None else rows
    broken = check() if strict else []
    for line in broken:
        print(line)
    found = {k: [] for k, _ in GROUPS}
    states = {}  # many rows cite one upstream issue: ask about each once per report
    for row in rows:
        owner_ruling = has_owner_ruling(row)
        upstream = (row["ref"], row["ref_type"], row.get("head"), row["affects"], owner_ruling)  # all that resolve() reads
        if upstream not in states:
            states[upstream] = resolver(entry(row), machine_checkout)
        state, reason = states[upstream]
        word = (f" {row['word']!r}" if "word" in row else "") + (f" (variant {row['variant']})" if "variant" in row else "")
        line = f"  {row['case']}{word}: {row['ref']} ({row['kind']}, affects {row['affects']}): {reason}"
        if state == "unreadable":
            line += ("\n    fix: make `gh auth status` succeed (set GITHUB_TOKEN or run `gh auth login`) and check the network, "
                     "then rerun; the row was NOT checked")
        found[state].append(line)
        if state == "pending" and reason.startswith("jira unchecked"):
            print(f"WARNING: {row['case']}{word}: {row['ref']} not checked ({reason})")
    for key, title in GROUPS:
        if found[key]:
            print(f"{title} [{len(found[key])}]")
            print("\n".join(found[key]))
    print(f"status.yaml: {len(rows)} exceptions, " + ", ".join(f"{len(found[k])} {k}" for k, _ in GROUPS))
    needs = sum(len(found[k]) for k in ("merged", "closed-unmerged", "issue-closed", "rejected", "unreadable"))
    return 1 if strict and (needs or broken) else 0


def main() -> int:
    found = problems()
    for p in found:
        print(p)
    print(f"status.yaml: {len(load())} exceptions, {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
