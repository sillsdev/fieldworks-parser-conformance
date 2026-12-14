# compound-metathesis-root-drop

Synthetic. Two verb roots, `Re3` `sa` and `Re2` `pa`; `Mmr10`, a rule that swaps the first two segments of its input; `Mmr16`, a rule that rewrites a vowel after a consonant with a Modify output (no features, so it changes no segment); and `cr23`, a compounding rule (head, `+`, non-head). It was reduced from a fuzzer grammar (PanGloss#1242); the segment `t` and the natural classes no rule uses were removed.

## What it pins

- `aspa`: the detecting word. The reference (sillsdev/machine#500 stacked on master) lists five analyses. One, `Mmr16+Mmr10+Re2|as+?pa`, has no `Re3`: its root morph is missing (`RootMorphemeIndex` -1; synthesising it would index morphemes[-1]). `Mmr16+Re3+Re2+Mmr10|a+?spa` appears twice. `status.yaml` records the intended answer: four signatures, each keeping `Re3`.
- `as`: control without compounding. `Re3` under `Mmr10`, with and without `Mmr16`; both keep `Re3`.
- `sa`: control that needs no reorder; `Re3` with and without `Mmr16`.

The runner has no marker for a missing root morph: it prints the chain of the morphs the analysis kept, so the defective analysis reads `Mmr16+Mmr10+Re2|as+?pa`, a normal signature that merely lacks the root's id. The row therefore pins the root-less analysis as an ordinary signature.

## Mutation

Run `hc-conformance --propose` at the reference commit on a copy of the grammar:

- Remove `cr23` from the stratum's `morphologicalRules`: `aspa` has no parse; `as` and `sa` do not move.
- Remove `Mmr16`: `aspa` loses the root-less analysis and keeps `Re3+Mmr10+Re2|as+?pa` and `Re3+Re2+Mmr10|a+?spa`; `sa` and `as` lose their `Mmr16` analyses (as they must).

Both pieces are needed: the reference's node reassignment for a zero-width rule (#500) and the compounding rule that rebuilds morphs from node parents.

## Existing test cases considered

Admission rung 4 (cannot merge: interaction). No test case has both a `CompoundingRule` and a `ModifyFromInput` (`git grep` over every grammar); the four with a Modify output (`deletion-cells-affix`, `process-morphology-in-place-mutation`, `metathesis-phase-isolation`, `templatic-root-modification`) have no compounding rule. The nearest, `zero-width-morpheme-identity` (#500 and #506), would need a compounding rule, a second root and a Modify rule added; that would change which words of `sag` and `sagui` are ambiguous, so it was not extended.

## Reference

C# HermitCrab at the commit in `reference.commit`, `hc-conformance --propose`, then a second run with no patch. The intended row was observed on sillsdev/machine#500 at b599b1c2, which gives the four signatures with the repeated pair counted twice.

## FieldWorks producibility

Claimed from the loader, not witnessed: metathesis as a reordered `CopyFromInput` output and a `ModifyFromInput` output are affix process rules (`HCLoader.cs` `LoadAffixProcessAllomorph`), and the compounding rule is written by `LoadEndoCompoundingRule`. Machine's producible-shape guard (FieldWorksProducibleShapeTests) passes on the grammar; it first rejected `blockable="false"` on the compounding rule, which was removed.
