# Test cases may be aspirational for upstream Machine and FieldWorks

Status: accepted (owner, 2026-11-25); amended by [ADR 0007](0007-exceptions-live-in-status-yaml.md) (2026-11-27: exceptions move from `words.yaml`'s `upstream` field to `status.yaml`)

## Context

The suite covers what Machine (HermitCrab) and FieldWorks (`HCLoader.cs`) should do, including pending changes. The [retirement rule](../engine-only-fixture-retirement.md) alone would block needed tests behind slow merges.

## Decision

A grammar may land once a Machine or FieldWorks issue/PR exists for its needed capability, before merge. Expected rows must still come from a real C# run (using a PR build SHA if needed), never PanGloss alone.

Precedents: `edge-cases/affix-multiple-application` (FieldWorks PR #1263, `0ead571c`); reference on machine PR #615 (`e63b8863`).

## Consequences

- `fieldworks-writable-shapes.tsv` and `fieldworks-cannot-say.md` cite the issue/PR; `status.yaml` tracks it ([PROTOCOL.md](../../PROTOCOL.md) section 12; `suite.py status`).
- Re-point citations on merge; retire (convert or delete) if upstream rejects it.
