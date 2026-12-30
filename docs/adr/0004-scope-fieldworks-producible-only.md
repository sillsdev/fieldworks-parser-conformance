# Scope: only grammars FieldWorks can produce; XAmple is out

Status: accepted (owner, 2026-11-27); amended by [ADR 0010](0010-bad-data-cases.md); amended (owner, 2026-12-29) to require FieldWorks application editor representability as well as `.fwdata` / `HCLoader.cs`

## Context

The suite exists so engines that parse for FieldWorks can be compared on the grammars FieldWorks users actually have. FieldWorks builds
every grammar through `HCLoader.cs`, which reaches less than the HermitCrab XML can say. An engine-only grammar,
valid XML that no FieldWorks project can yield, can be expressive but tests behaviour no user can reach; the
[retirement doc](../engine-only-fixture-retirement.md) records what was removed on that ground.
On 2026-12-29 the owner amended this rule to close a second gap: a few valid shapes can be loaded by `HCLoader.cs` from hand-crafted
or LibLCM data-model projects even though the FieldWorks application editors (`AffixRuleFormulaControl.cs`, `MetaRuleFormulaControl.cs`)
cannot author them. Synthetic grammars that rely on those editor-unreachable shapes are out of scope too.
Separately, issue #23 asked for XAmple as a second reference.

## Decision

- Scope is grammars a linguist can author in the **FieldWorks application editors** and produce through **`.fwdata` / `HCLoader.cs`**.
  The evidence is a claim read from both the editor controls and `HCLoader.cs`, optional FieldWorks project witnesses (PROTOCOL.md section 10),
  and the automated editor-realizability check `scripts/check_editor_shapes.py` (run in `scripts/suite.py check`).
  Engine-only and editor-unreachable test cases belong to the consumers' own tests.
- The exceptions remain [ADR 0001](0001-aspirational-upstream-fixtures.md)'s pending-upstream allowance (a grammar needing a construct that an
  open FieldWorks or Machine change would make writable may be kept) and [ADR 0010](0010-bad-data-cases.md)'s bad-data cases.
- XAmple is out of scope as a second reference. [ADR 0002](0002-reference-is-the-only-source-of-expected-results.md) allows one
  source of expected results. XAmple compatibility is at most a descriptive label, never a source of results. Issue #23 is closed with this reasoning.

## Consequences

- Every test case answers "could a FieldWorks user author this in the application editors and load it through `HCLoader.cs`?" with yes, or with a
  cited upstream change (ADR 0001) or bad-data exception (ADR 0010).
- `scripts/check_editor_shapes.py` fails `suite.py check` on any counted `grammar.xml` that uses a multi-column `MoAffixProcess` quantifier
  (`AffixRuleFormulaControl.cs:115-124`) or inverted metathesis switch indices (`MetaRuleFormulaControl.cs:212-222`).
- A shape that is out of scope still gets a verdict: is it a FieldWorks bug? ([ADR 0013](0013-every-unwritable-shape-has-a-verdict.md))
- A consumer's engine-only or editor-unreachable cases have a home that is not this suite, so the suite stays small enough to review.
- Today: no `words.yaml` carries `fieldworks_producible`, and the schema and the checks reject it. The evidence is the census
  `fieldworks-writable-shapes.tsv`, `scripts/check_editor_shapes.py`, and the witnesses. Issue #23 is closed when this ADR lands.

## Alternatives considered

- **Keep every expressible grammar.** Rejected: it tests behaviour no FieldWorks user can reach and inflates the suite.
- **XAmple as a second reference.** Rejected: two sources of expected results need an arbitration rule, XAmple's semantics differ
  from HermitCrab's, and FieldWorks users get HermitCrab results for the grammars in scope.
- **Require a witness for every test case.** Rejected for now: a claim read from the loader is cheaper and the witness
  stays optional strong evidence.
