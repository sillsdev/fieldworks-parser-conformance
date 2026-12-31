"""The tier of every conformance test case, computed (ADR 0009) and written into docs/grammars.md via gen_grammars_md.

    python3 scripts/tiers.py            print the per-case tier-reason table
    python3 scripts/tiers.py --write    regenerate docs/grammars.md (delegates to gen_grammars_md.write)
    python3 scripts/tiers.py --core     print the core tier, one id per line (what a consumer runs on every PR)

Never authored: a tier is not a key in words.yaml and never part of an id (Q5). It follows from data the suite holds.

  core        languages/*; a test case with a fieldworks/ witness; or one of the two carriers of a behaviour
              label (a vocabulary label: constructs.txt or labels.tsv; carriers are the test
              cases with that label, fewest words first, then id; a test case with a variant
              at DelReapps 2 or more reruns its words at a search depth that cost minutes on
              infix-compound, so it carries only when fewer than two other test cases hold the label)
  regression  not core, and it has an exception in status.yaml, is the only test case citing some bug, or has
              300 or more words
  extended    the rest

Consumers' own divergences are not recorded here: they live in the consumer's repo under its issue (ADR 0007).
Standard library plus PyYAML.
"""
import functools
import sys
from pathlib import Path

from suite import ROOT, fixture_dirs, fixture_id, load_words

CARRIERS_PER_LABEL = 2
REGRESSION_WORDS = 300
DEEP_DEL_REAPPS = 2
TIERS = ("core", "regression", "extended")


@functools.lru_cache(maxsize=None)
def facts(root: Path = ROOT) -> dict:
    """id -> {words, labels, witness} for every conformance test case."""
    found = {}
    for d in fixture_dirs(root):
        data = load_words(d / "words.yaml")
        labels = set()
        for word in data["words"]:
            labels.update(word.get("exercises") or [])
            for parse in word.get("parses") or []:
                labels.update(parse.get("exercises") or [])
        found[fixture_id(d, root)] = {
            "words": len(data["words"]),
            "labels": labels,
            "witness": (d / "fieldworks").is_dir(),
            "deep_reapps": max((v.get("morpher", {}).get("DelReapps", 0) for v in data.get("variants") or []), default=0)
            >= DEEP_DEL_REAPPS,
        }
    return found


def compute(root: Path = ROOT, excepted=None) -> dict:
    """id -> (tier, why). `excepted` is the set of test cases with an exception in status.yaml,"""
    import exceptions

    if excepted is None:
        excepted = {row["case"] for row in exceptions.load(root / "status.yaml")}
    found = facts(root)
    carriers = {}
    for label in sorted({l for f in found.values() for l in f["labels"]}):
        holders = sorted((f["words"], case) for case, f in found.items() if label in f["labels"])
        cheap = [h for h in holders if not found[h[1]]["deep_reapps"]]
        for _, case in (cheap if len(cheap) >= CARRIERS_PER_LABEL else holders)[:CARRIERS_PER_LABEL]:
            carriers.setdefault(case, []).append(label)
    import fixture_value

    sole = {}
    for bug, cases in fixture_value.cited_bugs(root).items():
        if len(cases & found.keys()) == 1 and len(cases) == 1:
            sole.setdefault(next(iter(cases)), []).append(bug)
    result = {}
    for case, f in found.items():
        why = []
        if case.startswith("languages/"):
            why.append("language profile")
        if f["witness"]:
            why.append("FieldWorks witness")
        if case in carriers:
            why.append("carries " + ", ".join(carriers[case]))
        if why:
            result[case] = ("core", "; ".join(why))
        elif case in excepted or case in sole or f["words"] >= REGRESSION_WORDS:
            why = (["exception in status.yaml"] if case in excepted else []) + (
                ["only test case citing " + ", ".join(sorted(sole[case]))] if case in sole else []) + (
                [f"{f['words']} words"] if f["words"] >= REGRESSION_WORDS else [])
            result[case] = ("regression", "; ".join(why))
        else:
            result[case] = ("extended", "")
    return result


def block(tiers: dict) -> str:
    count = {t: sum(1 for tier, _ in tiers.values() if tier == t) for t in TIERS}
    lines = [
        "## Tier of every test case",
        "",
        "The tier says how often a consumer should run a test case: **core** on every pull request, **regression** and "
        "**extended** on the full run. It is computed by `scripts/tiers.py` from data the suite holds, never authored, "
        "and never part of an id. "
        "A test case is core when it is a language profile, has a FieldWorks witness, or is one "
        "of the two smallest carriers of a behaviour label (a vocabulary label, constructs.txt or labels.tsv; "
        "fewest words first, then id; test cases with a variant at DelReapps 2 or more search so deep that they carry only "
        "when fewer than two other test cases hold the label). Otherwise it is regression when it has an exception in `status.yaml`, is the only test case citing some bug (the last "
        "detector of a bug is never removed, ADR 0008), or has 300 or more words, and extended when it has none of these.",
        "",
        f"{count['core']} core, {count['regression']} regression, {count['extended']} extended.",
        "",
        "| test case | tier | why |",
        "| --- | --- | --- |",
    ]
    for case in sorted(tiers, key=lambda c: c.encode("utf-8")):
        tier, why = tiers[case]
        lines.append(f"| `{case}` | {tier} | {why} |")
    return "\n".join(lines)


def core(tiers: dict) -> list:
    return sorted((c for c, (t, _) in tiers.items() if t == "core"), key=lambda c: c.encode("utf-8"))


def main(argv=None) -> int:
    args = (sys.argv[1:] if argv is None else argv)
    tiers = compute()
    if "--core" in args:
        print("\n".join(core(tiers)))
        return 0
    if "--write" in args:
        import gen_grammars_md

        gen_grammars_md.write(ROOT)
        return 0
    print(block(tiers))
    return 0


if __name__ == "__main__":
    sys.exit(main())
