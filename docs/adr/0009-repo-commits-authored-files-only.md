# The repo commits authored files only; no-parse words may be generated

Status: accepted (owner, 2026-11-27); amended by [ADR 0014](0014-declined-rules.md) (`declined-rules.tsv`, `declined-shapes.tsv`)

## Context

Committed derived files churned and conflicted on most PRs; long no-parse word lists are mechanical to derive.

## Decision

- Commit authored files only (grammars, words, `status.yaml`, READMEs, `renames.tsv`, PROTOCOL, docs).
- Generate manifests, `coverage.csv`, `rules.csv` into untracked `generated/` via `suite.py generate`; Machine #615 generates them in memory.
- Freshness-checked committed exceptions: `docs/grammars.md`, `docs/features.md`, `docs/behaviours.md`, and ([ADR 0014](0014-declined-rules.md)) `declined-rules.tsv`, `declined-shapes.tsv`.
- `words.yaml` may declare deterministic `generated_no_parse` rules (`PROTOCOL.md` section 13, `suite.py expand`), for no-parse words only.

## Consequences

- Fewer conflicts; committed views stay freshness-checked by `suite.py check`.
- Analyses are never generated ([ADR 0002](0002-reference-is-the-only-source-of-expected-results.md)).

## Sources

- <https://github.com/tc39/test262/blob/main/CONTRIBUTING.md>
- <https://github.com/sillsdev/machine/pull/615>
- <https://github.com/sillsdev/machine/pull/506>, <https://github.com/sillsdev/machine/pull/556>
