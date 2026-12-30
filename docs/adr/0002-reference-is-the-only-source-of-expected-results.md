# The reference is the only source of expected results

Status: accepted (owner, 2026-11-27); amended by [ADR 0011](0011-consumers-implement-the-intended-answer.md)

## Context

Conformance requires one authoritative source of expected results, with departures recorded explicitly rather than patched to pass consumers.

## Decision

C# HermitCrab at `reference.commit` ([ADR 0003](0003-reference-commit-may-be-unmerged.md)) is the sole source of expected results.

- Never hand-edit results or copy from a consumer.
- Departures (C# bugs or pending changes per [ADR 0001](0001-aspirational-upstream-fixtures.md)) live in `status.yaml` with upstream links ([ADR 0007](0007-exceptions-live-in-status-yaml.md)).
- Buggy words retain C# output as expected; `intended:` marks the fix so the C# gate fails loudly when fixed.
- Pending-upstream cases use a build of the unmerged PR ([ADR 0001](0001-aspirational-upstream-fixtures.md)).

## Consequences

- Every result is reproducible; fixes turn the C# gate red on affected words.
- Even right consumers need an upstream issue and `status.yaml` row when the reference errs.

## Sources

- <https://en.wikipedia.org/wiki/Differential_testing>
- <https://github.com/csmith-project/csmith>
- <https://github.com/tc39/test262/blob/main/INTERPRETING.md>
