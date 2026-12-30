# Bad-data cases: the grammar as the project holds it

Status: accepted (owner, 2026-12-03); amends [ADR 0004](0004-scope-fieldworks-producible-only.md)

## Context

`HCLoader.cs` drops invalid project items with a warning (`LoadCharacterDefinitionTable`, `TryLoadNaturalClass`, `LoadPatternNode`, `IsValidEnvironment`, `LoadAffixProcessAllomorphs`). Post-drop grammars cannot test those drops, and [ADR 0001](0001-aspirational-upstream-fixtures.md) covers only constructs upstream will make writable.

Owner rulings: "Do what FieldWorks does - have it warn" (2026-12-01) and "we should say what FieldWorks WILL do when it is fixed - with an issue link to the FieldWorks bug" (2026-12-03).

## Decision

Test cases may represent project data **before** loader drops that `HCLoader.cs` performs (or will perform once fixed) with a warning.

- **Expected target:** fixed FieldWorks behavior. Beyond current `HCLoader.cs`, the README and a `pending-upstream` row in `status.yaml` cite the FieldWorks issue/LT ticket and fix PR head; consumers follow it as [ADR 0011](0011-consumers-implement-the-intended-answer.md) does for reference defects.
- **Reference alignment:** `sillsdev/machine#665` mirrors these drops in `XmlLanguageLoader` (skipping bad/duplicate items, keeping blank-environment affix fallback, dropping unsegmentable allomorphs and empty entries) and is merged into `reference.commit` (no `status.yaml` row for #665).
- **Multi-environment affix:** `HCLoader.cs` (1166-1191) emits one allomorph per environment plus a blank one when any environment is invalid. Use one subrule with two required environments and explain why in the README.
- **Admission & citations:** name `HCLoader.cs` function and line per case, and drop per word. A drop where `XmlLanguageLoader` disagrees with `HCLoader.cs` gets no case until they agree, unless an open FieldWorks PR aligns `HCLoader.cs` ([ADR 0001](0001-aspirational-upstream-fixtures.md)); file the gap against Machine. Open exceptions: FieldWorks#1273 (`LT-22937`, sillsdev/PanGloss#640; repeated boundary marker, fails load until fixed) in `duplicate-representation-first-wins`, and FieldWorks#1274 (`LT-22930`; drops metathesis rule missing a switch) in `bad-data-rule-node-skipped-segment`.

## Consequences

- Shared tests catch loader mismatches across engines (e.g., sillsdev/PanGloss#640, #695).
- [ADR 0004](0004-scope-fieldworks-producible-only.md) still governs all other constructs; only the broken reference is outside writable shapes.
- Cases are not round-trips and lack FieldWorks witnesses; re-read `HCLoader.cs` citations when either loader changes.
