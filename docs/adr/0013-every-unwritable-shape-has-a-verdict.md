# Every shape FieldWorks cannot write has a verdict

Status: accepted (owner, 2026-12-23); adds to [ADR 0004](0004-scope-fieldworks-producible-only.md)

## Context

[ADR 0004](0004-scope-fieldworks-producible-only.md) keeps only grammars FieldWorks can write. When it cannot write a shape, the suite recorded why and
stopped. Nobody asked whether users need that shape, so real gaps in FieldWorks went unreported (fpc#266).

## Decision

Every shape in [fieldworks-cannot-say.md](../fieldworks-cannot-say.md) gets one of three verdicts. A row that mixes
shapes gets one verdict per part.

The test: could there be a realistic need for it, or would a person expect it to work? If either is true, it is a bug.
A workaround does not decide.

| Verdict | Meaning | What the row must carry |
|---|---|---|
| FieldWorks bug | grammars need it, or a person would expect it to work | its Jira (LT) key, or its fpc issue under [fpc#281](https://github.com/sillsdev/fieldworks-parser-conformance/issues/281) until it has one |
| don't care | no need and no expectation | the reason |
| uncertain | we cannot say yet | its fpc issue |

## Consequences

- A shape gets its verdict before a test case that needs it is turned away.
- A bug does not by itself let the case in. [ADR 0001](0001-aspirational-upstream-fixtures.md) still needs an issue or PR
  in Machine or FieldWorks (an LT ticket counts). An fpc issue does not.
- A verdict is a best judgement. A real example can reopen it.
- `suite.py check` fails on a row without a verdict, on a bug or uncertain verdict without a key or issue, and on a
  don't care without a reason, on a row outside its table, and on an fpc link whose label and number differ. It cannot tell whether a verdict is right.
