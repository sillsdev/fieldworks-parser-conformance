# Consumers implement the intended answer, not the reference defect

Status: accepted (owner, 2026-12-02); amends [ADR 0002](0002-reference-is-the-only-source-of-expected-results.md) and [ADR 0007](0007-exceptions-live-in-status-yaml.md)

Amended 2026-12-24: a consumer is not graded on `intended` for a row marked `Won't fix:`; see [ADR 0014](0014-declined-rules.md).

Amended 2026-12-07: a row that picks between defensible behaviours cites the owner's ruling; see [ADR 0012](0012-rulings-for-reference-defect-rows.md).

## Context

When the reference gets a word wrong, ADR 0002 keeps the C# result as the expected result and records the intended answer only in `status.yaml`, as free prose (`intended: R2 (and NU0+R2)`). [PROTOCOL.md](../../PROTOCOL.md) section 12 said PanGloss ignores that file, and ADR 0007 keeps a consumer's own differences in the consumer's repository. Taken together, a consumer passed only by matching the C# bug. The owner's rule is the reverse: when Machine's HermitCrab is wrong, PanGloss does what Machine will do once it is fixed.

## Decision

- Expected results still come only from the reference, and the C# gate still fails when a fix lands. ADR 0002's detector is unchanged.
- A consumer other than the reference is graded against the intended answer on every reference-defect word row. It must not reproduce the defect.
- A consumer runs pending-upstream test cases against the upstream PR's results, as PanGloss already does (ADR 0001).
- The intended answer is machine-readable in the existing `intended` key of a word row: the literal `no parse`, or the signatures of PROTOCOL.md section 3 sorted ordinally and joined by `; `, repeats kept. No new key is added, so a strict reader of `status.yaml` keeps working. Prose and the evidence for the value go in `reason`. `suite.py check` fails a value that is not in that form or equals the word's expected result.
- Every reference-defect word row carries a value. Where no fixed build exists, the value is derived from an experiment or the source and `reason` says which.
- The consumer records the temporary difference from the reference in its own repository, citing the `status.yaml` row and the upstream issue, and removes that record when the row is closed.

## Consequences

- A consumer that is right passes its own gate while the reference is wrong, and a consumer that copies the defect fails.
- Closing a row (the C# gate turned red) leaves the consumer with nothing to change, because it already agreed with the intended answer.
- Cost: `intended` is written from reading the grammar and the upstream fix, not from a run, until the fixed build exists; a wrong entry misleads the consumer. Each entry is checked against the fixed build when the row closes.

## Alternatives considered

- **Keep prose and make every consumer parse it.** Rejected: no consumer can compare against `R2 (and NU0+R2)`.
- **Put the intended parses in `words.yaml` beside the expected result.** Rejected: re-pointing an upstream fix would rehash the test case, which ADR 0007 avoided.
- **Record every consumer divergence here.** Rejected for the reason in ADR 0007: it gives one consumer's quirks a place in everyone's pinned copy. Only the intended answer is shared.
