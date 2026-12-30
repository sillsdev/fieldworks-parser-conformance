# Comparison: a multiset of analyses keyed by signature

Status: accepted (owner, 2026-11-27); clarified (owner, 2026-12-28)

## Context

Words can yield multiple or duplicate analyses; Machine #506 made parallel order nondeterministic (#556 fixes the multiset).

## Decision

- Results are a **multiset** keyed by signature (morph IDs + surface form; `PROTOCOL.md` section 3): ignore order, count duplicates.
- Reference runs are single-threaded and deterministic.
- Reference duplicate bugs are `status.yaml` exceptions ([ADR 0007](0007-exceptions-live-in-status-yaml.md)), never deduplicated.
- Apps may display equal readings once; engines, batch output, and this suite keep all copies (owner, 2026-12-28).

## Consequences

- Count mismatches fail; order differences pass.
- CI does not yet enforce single-threaded execution (`reference.commit` fixes the multiset, not order).

## Sources

- <https://github.com/tc39/test262/blob/main/INTERPRETING.md>
- <https://github.com/sillsdev/machine/pull/506>, <https://github.com/sillsdev/machine/pull/556>
- <https://en.wikipedia.org/wiki/Differential_testing>
