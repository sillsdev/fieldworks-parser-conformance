# Every shape FieldWorks cannot write has a verdict

Status: accepted (owner, 2026-12-23); adds to [ADR 0004](0004-scope-fieldworks-producible-only.md)

## Context

Unwritable shapes were recorded and dropped without checking user need, hiding FieldWorks gaps (fpc#266).

## Decision

Every row in [fieldworks-cannot-say.md](../fieldworks-cannot-say.md) carries a verdict (one per part for mixed rows). If a shape has a realistic need or users would expect it to work, it is a bug regardless of workarounds.

| Verdict | Meaning | Required field |
|---|---|---|
| FieldWorks bug | needed or expected | Jira (`LT-*`) key, or fpc issue under [fpc#281](https://github.com/sillsdev/fieldworks-parser-conformance/issues/281) |
| don't care | no need or expectation | reason |
| uncertain | unclear yet | fpc issue |

## Consequences

- Verdicts precede rejection and reopen on real examples.
- A bug verdict does not admit a case: [ADR 0001](0001-aspirational-upstream-fixtures.md) requires a Machine or FieldWorks issue/PR (`LT-*` counts; an fpc issue does not).
- `suite.py check` validates verdicts, fields, table placement, and fpc link label-number match.
