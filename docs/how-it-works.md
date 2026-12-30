# How the FieldWorks parsing framework works

FieldWorks turns a linguist's project into a HermitCrab grammar, HermitCrab parses words in two mirror-image passes, and this suite tests engines against that contract.

## From FieldWorks to a parsed word

A `.fwdata` project (LibLCM) never stores `HermitCrabInput` XML. At parse time, `HCLoader.cs` projects the project into HermitCrab's in-memory model ([HermitCrabInput.dtd](../HermitCrabInput.dtd)):

- Character definition table (segments, `#` and `+` boundaries, orthographic representations)
- Symbolic phonological features, head features, natural classes, and stem names
- Rule feature groups (`inflClasses`, `exceptionFeatures`, `lexEntryInflTypes`)
- Phonological and metathesis rules, co-occurrence prohibitions, and strata (`Morphology`, `Clitics`, `Surface`, plus custom `<Strata>`)

Because `HCLoader.cs` writes a subset of the DTD, a grammar belongs here only if a real FieldWorks project can produce it ([fieldworks-cannot-say.md](fieldworks-cannot-say.md)).

## Two-pass analysis-by-synthesis and rule order

Every conforming engine runs two mirror-image passes inside each stratum:

1. **Analysis (tear-down, outermost stratum inward):** un-apply phonological rules first, then affix templates, morphological rules, and compounding rules.
2. **Lexical lookup (hinge):** match stripped candidates against lexical entries (plus `LexicalGuess` when `GuessRoots` is enabled).
3. **Synthesis (build-up, innermost stratum outward):** apply morphological rules and templates first (mutually recursive), then phonological rules last. Final checks enforce allomorph environments, stem names, co-occurrence prohibitions, bound roots, and disjunctive allomorph order.

`Stratum/cyclicity` and `phonologicalRuleOrder` are inert attributes in the reference engine. Within one stratum, phonology cannot feed morphology; across strata, stratum N's phonological output feeds stratum N+1's morphological input.

## Round-trip limits and real-project survey

Because synthesis runs forward once while analysis un-applies rules under bounds, synthesis can generate forms analysis cannot recover:

- `DelReapps` (default `0`, [PROTOCOL.md](../PROTOCOL.md) §8) caps repeated un-application of deletions and 1-to-2 expansions.
- Swaps and multi-sound rules un-apply over a single window, so later edits inside that window can break recovery.
- Multi-subrule rules un-apply in one ordered pass, missing some subrule interactions.
- `AnalysisCompoundingRule` looks up non-head roots only in the compounding rule's own stratum.

A read-only XML survey (2026-12-24) of 14 FieldWorks projects (Cebuano, Icelandic, North Sami, Swahili, Tamil, Turkish, Ejagham, Indonesian, Amharic, Aweti, Mbugwe, Sena, `TestLangProj`, and empty `phl`; 271 active phonological rules, 19 compounding rules, 264 templates, 70,079 stem allomorphs) found:

- **Common:** 1-to-2 expansions (143 subrules), deletions (89 rules / 145 subrules across 10 projects), multi-subrule rules (84 across 6), single insertions (76), 2-to-1 merges (22), stem names (91 across 6), compounding (19 across 5).
- **Rare or absent:** two-sound insertions (`0`), active metathesis (`0`), custom `<Strata>` (`0`), infixes and `[...]` reduplication (`0`), and self-overlapping two-sound changes (5 North Sami geminate-devoicing parts, splitting cleanly into one-sound rules with 0 cluster collisions across 19,198 stems).

## Three separate boundaries

| Boundary | Where it is tracked | Meaning |
|---|---|---|
| Unwritable by FieldWorks | [fieldworks-cannot-say.md](fieldworks-cannot-say.md), [ADR 0004](adr/0004-scope-fieldworks-producible-only.md), [ADR 0013](adr/0013-every-unwritable-shape-has-a-verdict.md) | Valid in the DTD, never written by `HCLoader.cs` or FieldWorks editors; each carries a verdict. |
| Declined rule shapes | [ADR 0014](adr/0014-declined-rules.md), `declined-shapes.tsv`, `declined-rules.tsv` | Writable, ruled won't fix for now (`insert-many`, `change-many-overlap`, `merge-overlap`); parsers warn and still load. |
| Tracked engine defects | `status.yaml`, [tools/pair-grid/README.md](../tools/pair-grid/README.md) | In scope, where the reference gives a wrong result or misses a parse. |

In the 2026-12-24 pair-grid run (656 units, 25,351 planned grammars), excluding the 348 `insert-many` cells left 1,054 tested writable cells: 402 passed, 350 matched a known issue, and 302 matched by shape (plus 314 impossible, 27 hidden by `sillsdev/machine#691`, 4 crashed/not run).

## How XAmple, HermitCrab, and PanGloss compare

| Aspect | XAmple | HermitCrab (C#) | PanGloss (Rust) |
|---|---|---|---|
| Model | Item-and-arrangement on letters | Item-and-process | Item-and-process |
| Phonology | Omits rules and features | Runs both; declared segments required | Featureless, partial-feature, and full-feature |
| Feature-class environments | Lost on export (`LT-22825`, PanGloss [`070`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/070-xample-feature-class-environment.md)) | Bound and checked | Bound and checked |
| Stem names across POS change | Checked at stem level | Checked at end of synthesis | Checked at end of synthesis (`PanGloss#1468`, `fpc#224`) |
| Undefined / partial phonemes | Direct orthographic matching | Rejects undeclared letters; drops unsegmentable allomorphs ([ADR 0010](adr/0010-bad-data-cases.md)) | Provisional definitions and generous unification ([PanGloss ADR 0008](https://github.com/sillsdev/PanGloss/blob/main/docs/adr/0008-provisional-definitions.md), [ADR 0009](https://github.com/sillsdev/PanGloss/blob/main/docs/adr/0009-partial-feature-grammars.md)) |
| Suite coverage | Descriptive subset only ([grammars.md](grammars.md#which-engines-run-which-grammars), [ADR 0004](adr/0004-scope-fieldworks-producible-only.md)) | All conformance and stress grammars | All conformance and stress grammars |

For recorded PanGloss differences, see [PanGloss `docs/divergences/README.md`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/README.md). For what to do with a difference, see [deciding.md](deciding.md).
