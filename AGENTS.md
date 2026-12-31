# Working on the conformance suite

This repository holds grammars, words, and expected parses that every FieldWorks parser engine (`sillsdev/machine` C# HermitCrab, PanGloss) must reproduce. Engines consume it as a clone pinned in `conformance.commit` (or `HC_CONFORMANCE_SUITE`). Commands run from the repository root. If this file disagrees with `.github/workflows/`, `scripts/`, or the files you are changing, trust the executable behaviour and say so.

## The one rule

`words.yaml` holds the contract answer: what a linguist and a FieldWorks parser should produce ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md), amending [ADR 0002](docs/adr/0002-reference-is-the-only-source-of-expected-results.md) and [ADR 0003](docs/adr/0003-reference-commit-may-be-unmerged.md)). When engines agree on a new word, that agreed answer goes into `words.yaml`; when they disagree, a recorded decision settles the contract answer in `words.yaml` and the disagreeing engine gets a tracked deviation (`engine-deviation` in `status.yaml` for HermitCrab, or in the consumer's own repo). Never invent an expected result from memory. Every grammar must be producible by a real FieldWorks project through `HCLoader.cs` and FieldWorks editors ([docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md), [ADR 0004](docs/adr/0004-scope-fieldworks-producible-only.md)). Every unwritable shape gets a verdict before a case is turned away ([ADR 0013](docs/adr/0013-every-unwritable-shape-has-a-verdict.md)). Canonical terms live in [GLOSSARY.md](GLOSSARY.md).

## Extend first (admission ladder)

Even when asked to add a test case, run the ladder in [building-grammars §2](.claude/skills/building-grammars/SKILL.md#2-admission-decide-where-it-goes) and take the first rung that fits:

1. Already detected: update `status.yaml` if due, and stop.
2. Add words to an existing grammar that already produces the case.
3. Extend a grammar, if every existing word replays unchanged under `--propose`.
4. New test case beside its family, with a named cannot-merge reason (`settings`, `grammar-wide`, `order`, `loader`, `interaction`) in the commit body.
5. New test case or language profile, only for a behaviour label or loader function nothing detects, or a named bug.

Name the rung and evidence in the commit body. A test case earns its place by what it detects ([ADR 0008](docs/adr/0008-value-is-detection.md)).

## Adding a test case

A test case is a directory under `languages/` or `edge-cases/` with `grammar.xml` and `words.yaml` (optional `README.md`, `fieldworks/`).

1. Run `python3 scripts/suite.py new edge-cases/<name>` to scaffold the files and run `fix`.
2. Fill in `grammar.xml` and `words.yaml` with the contract answer (using `--propose` at `reference.commit` for uncontested words, or recording a decision when engines disagree). Name each construct's `HCLoader.cs` function and add a row to `fieldworks-writable-shapes.tsv` if needed.
3. Run `python3 scripts/suite.py fix` to regenerate `docs/grammars.md` (never hand-edit it), `docs/features.md`, `docs/behaviours.md`, `declined-rules.tsv`, and `declined-shapes.tsv`.
4. Add any tracked `pending-upstream` dependency or HermitCrab `engine-deviation` to `status.yaml` ([PROTOCOL.md](PROTOCOL.md) §12).

No other derived files are committed ([ADR 0009](docs/adr/0009-repo-commits-authored-files-only.md)); `suite.py generate` writes them to untracked `generated/`.

## Before you push

```
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt   # once
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/suite.py check
python3 parity-check.py
```

Stage new files with `git add` first because `privacy_lint.py` scans tracked files only. `parity-check.py` stays separate because Machine's manifest generator reads it. Before landing test case changes, also run each consumer's self-check and Machine's conformance gate tests ([land-a-conformance-change §4](.claude/skills/land-a-conformance-change/SKILL.md#4-checks-before-each-pr)).

## Landing

- All changes go through a pull request targeting `main` with current `main` included and green CI (CI does not re-run on `main`).
- Test case changes require a `sonnet-reviewer` LAND verdict before merge.
- The conformance lead files and updates Machine conformance-tool PRs (`hc-conformance`, `hc-whynot`) and never merges them.
- PR order and `conformance.commit` pin rules live in [land-a-conformance-change](.claude/skills/land-a-conformance-change/SKILL.md).

## Calibration grammars

CALIBRATION ONLY: never run in conformance or engine test runs. `calibration/` holds slow synthetic grammars for PanGloss cost calibration. No test, adapter, or CI job may enumerate it (`scripts/check_calibration.py`). See [calibration/README.md](calibration/README.md).

## Where each topic lives

| Topic | Read |
|---|---|
| Grammar, word, or parser difference | [docs/deciding.md](docs/deciding.md) |
| Building, merging, retiring, renaming cases | [building-grammars](.claude/skills/building-grammars/SKILL.md), [maintaining.md](.claude/skills/building-grammars/maintaining.md) |
| PR order, pins, checks per PR | [land-a-conformance-change](.claude/skills/land-a-conformance-change/SKILL.md) |
| Producibility, unwritable shapes, verdicts | [docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md) |
| Word format, witnesses (§10), `status.yaml` (§12), declined rules (§15) | [PROTOCOL.md](PROTOCOL.md) |
| Stress / calibration workloads | [stress/README.md](stress/README.md), [calibration/README.md](calibration/README.md) |
| Full index, layout, allowlists, tools | [docs/README.md](docs/README.md) |
