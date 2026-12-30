# Scope: only grammars FieldWorks can produce; XAmple is out

Status: accepted (owner, 2026-11-27); amended by [ADR 0010](0010-bad-data-cases.md); amended (owner, 2026-12-29) to require editor representability as well as `.fwdata` / `HCLoader.cs`

## Context

`HCLoader.cs` writes a subset of HermitCrab XML; engine-only cases were retired ([fieldworks-cannot-say.md](../fieldworks-cannot-say.md)). The 2026-12-29 amendment also excludes valid `.fwdata` shapes unauthorable in FieldWorks editors (`AffixRuleFormulaControl.cs`, `MetaRuleFormulaControl.cs`). Issue #23 requested XAmple as a second reference.

## Decision

- Grammars must be authorable in the **FieldWorks application editors** and loadable via **`.fwdata` / `HCLoader.cs`** (`fieldworks-writable-shapes.tsv`, optional witnesses, `scripts/check_editor_shapes.py` in `suite.py check`).
- Exceptions: pending-upstream ([ADR 0001](0001-aspirational-upstream-fixtures.md)) and bad-data cases ([ADR 0010](0010-bad-data-cases.md)).
- XAmple is out of scope ([ADR 0002](0002-reference-is-the-only-source-of-expected-results.md) allows one reference); compatibility is descriptive only. Closes #23.

## Consequences

- `check_editor_shapes.py` rejects multi-column `MoAffixProcess` quantifiers (`AffixRuleFormulaControl.cs:115-124`) and inverted metathesis switch indices (`MetaRuleFormulaControl.cs:212-222`).
- Out-of-scope shapes get verdicts ([ADR 0013](0013-every-unwritable-shape-has-a-verdict.md)).
- `words.yaml` forbids `fieldworks_producible`.
