# Documentation index

Consumers (`sillsdev/machine` and PanGloss) pin a commit of `main` in `conformance.commit` and clone this repository into `conformance/` (or point `HC_CONFORMANCE_SUITE` at a local copy). Declined-rule diagnostics are graded with `scripts/compare_declined.py`. No hardcoded suite counts live here; see [grammars.md](grammars.md).

## Hand-maintained docs (`docs/`)

| Document | What it covers |
|---|---|
| [README.md](README.md) | This index, layout, and tool map |
| [how-it-works.md](how-it-works.md) | FieldWorks loading, HermitCrab's two-pass loop, three boundaries, real-project survey, and engine comparison |
| [deciding.md](deciding.md) | Decision checklist for a grammar, word, or parser difference |
| [fieldworks-cannot-say.md](fieldworks-cannot-say.md) | Producibility rule, round-trip standard, unwritable shapes, and verdicts |

## Generated docs (`suite.py fix`)

| Document | What it covers |
|---|---|
| [grammars.md](grammars.md) | Every conformance and stress grammar, live counts, tiers, witness status, and the XAmple subset |
| [features.md](features.md) | Linguist showcase built from `docs/feature-picks.tsv` |
| [behaviours.md](behaviours.md) | Full behaviour-label inventory, examples, defects, and declined shapes |

## Core root documents

| Document | What it covers |
|---|---|
| [../README.md](../README.md) | Front door and audience routing |
| [../AGENTS.md](../AGENTS.md) | Operating rules, admission ladder, checks, and landing |
| [../PROTOCOL.md](../PROTOCOL.md) | Adapter contract, word format, witnesses (§10), `status.yaml` (§12), declined rules (§15) |
| [../GLOSSARY.md](../GLOSSARY.md) | Canonical suite terms |
| [../CONTRIBUTING.md](../CONTRIBUTING.md) | Pointer to `AGENTS.md` and `PROTOCOL.md` |
| [../stress/README.md](../stress/README.md) | Timing and optimisation-parity workloads (not conformance) |
| [../calibration/README.md](../calibration/README.md) | Calibration-only synthetic families (never run in conformance) |

## Architecture decision records (`docs/adr/`)

[0001](adr/0001-aspirational-upstream-fixtures.md) aspirational upstream ·
[0002](adr/0002-reference-is-the-only-source-of-expected-results.md) reference source ·
[0003](adr/0003-reference-commit-may-be-unmerged.md) reference commit ·
[0004](adr/0004-scope-fieldworks-producible-only.md) FieldWorks-producible scope ·
[0005](adr/0005-consumer-contract-and-test-case-identity.md) consumer contract ·
[0006](adr/0006-comparison-semantics.md) comparison semantics ·
[0007](adr/0007-exceptions-live-in-status-yaml.md) `status.yaml` ·
[0008](adr/0008-value-is-detection.md) value is detection ·
[0009](adr/0009-repo-commits-authored-files-only.md) authored files only ·
[0010](adr/0010-bad-data-cases.md) bad-data cases ·
[0011](adr/0011-consumers-implement-the-intended-answer.md) intended answers (amended by 0016) ·
[0012](adr/0012-rulings-for-reference-defect-rows.md) decisions & rulings (amended by 0016) ·
[0013](adr/0013-every-unwritable-shape-has-a-verdict.md) unwritable verdicts ·
[0014](adr/0014-declined-rules.md) declined rules ·
[0015](adr/0015-incremental-phonology-unset-features.md) incremental phonology ·
[0016](adr/0016-contract-first-and-engine-deviations.md) contract-first & engine deviations

## Layout and tools

| Path | Role |
|---|---|
| `languages/`, `edge-cases/` | Conformance test cases (`grammar.xml`, `words.yaml`, optional `README.md`, `fieldworks/`) |
| `stress/edge-cases/` | Stress workloads (`# kind: stress`), excluded from the conformance manifest |
| `calibration/` | Calibration-only families (never enumerated by consumers) |
| `generated/` | Untracked outputs of `suite.py generate`: `hc-conformance-manifest.v2.json`, `stress-manifest.v2.json`, `coverage.csv`, `rules.csv`, `labels.csv`, `core-tier.txt` |
| `HermitCrabInput.dtd`, `schema/`, `reference.commit` | Authoritative DTD, JSON schemas, and pinned C# reference commit |
| `status.yaml`, `declined-rules.tsv`, `declined-shapes.tsv` | Tracked `pending-upstream` dependencies and `engine-deviation` rows (`version: 2`, ADR 0007, ADR 0016) and generated declined-rule lists (ADR 0014) |
| `constructs.txt`, `labels.tsv`, `docs/feature-picks.tsv`, `docs/renames.tsv` | Behaviour vocabulary, showcase picks, and append-only test case ID log |
| `dead-rules-allowed.tsv`, `unused-allowed.tsv`, `duplicate-boundaries-allowed.tsv`, `compound-joins-allowed.tsv`, `double-listed-allowed.tsv` | Hand-edited allowlists enforced by `suite.py check` |
| `fieldworks-writable-shapes.tsv`, `fieldworks-witness-*.tsv`, `fieldworks-stale-witnesses.tsv` | Loader census and witness provenance TSVs (`PROTOCOL.md` §10) |
| `scripts/`, `parity-check.py` | CI checks (`suite.py check`, `fix`, `generate`, `new`, `labels`, `expand`, `status`), `compare_declined.py`, and migration parity |
| `tools/generation-truth/`, `tools/hc-project/`, `tools/pair-grid/` | Optional tools outside `suite.py check`: contract-answer generator ([README](../tools/generation-truth/README.md)), Linux witness projector ([README](../tools/hc-project/README.md)), and rule-pair tester ([README](../tools/pair-grid/README.md)) |
