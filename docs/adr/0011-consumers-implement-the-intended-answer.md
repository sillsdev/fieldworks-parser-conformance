# Consumers implement the intended answer, not the reference defect

Status: accepted (owner, 2026-12-02); amends [ADR 0002](0002-reference-is-the-only-source-of-expected-results.md) and [ADR 0007](0007-exceptions-live-in-status-yaml.md); amended by [ADR 0012](0012-rulings-for-reference-defect-rows.md) (2026-12-07), [ADR 0014](0014-declined-rules.md) (2026-12-24), and [ADR 0015](0015-incremental-phonology-unset-features.md) (2026-12-29)

## Context

When [PROTOCOL.md](../../PROTOCOL.md) section 12 ignored `status.yaml` and `intended` was prose, consumers passed only by copying C# bugs. Consumers should instead match fixed behavior.

## Decision

- `words.yaml` keeps C# reference output ([ADR 0002](0002-reference-is-the-only-source-of-expected-results.md)) as the red-gate detector.
- Non-reference consumers are graded on `intended` for `reference-defect` word rows (unless marked `Won't fix:` per [ADR 0014](0014-declined-rules.md)), and on upstream PR results for `pending-upstream` cases ([ADR 0001](0001-aspirational-upstream-fixtures.md)).
- `intended` format: `no parse`, or `PROTOCOL.md` section 3 signatures sorted ordinally and joined by `; ` (repeats kept). Evidence goes in `reason`; `suite.py check` rejects malformed values or values matching expected output.
- Every `reference-defect` word row carries `intended`. Consumers log temporary differences in their own repo and delete them on row closure.

## Consequences

- Fixed consumers pass before the reference fix lands and need no change when the row closes.
- Pre-fix `intended` entries are verified against the fixed build on closure.
