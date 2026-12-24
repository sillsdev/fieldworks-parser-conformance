# Rule order is part of the contract

This is the order in which a conforming engine applies phonological and morphological rules. It is fixed by the reference engine, so every consumer must reproduce it. For the surrounding FieldWorks loading and parsing flow, see [how-it-works.md](how-it-works.md).

Rule order is part of the contract. A parse runs in two passes: the word is torn down to find candidate stems, then built back up to check that the rebuild reproduces the surface form. This is analysis-by-synthesis (propose by stripping, confirm by regenerating), and the engine calls the first pass `unapply` and the second pass `apply`.

| Pass | Direction | Per-stratum order |
|---|---|---|
| Analysis: tearing down (`unapply`) | surface inward | phonological rules unapplied first, then affix templates and morphological rules |
| Lexical lookup | the hinge | each stripped form is looked up for real lexical entries; `Morpher.Synthesize` calls this at the start of build-up |
| Synthesis: building up (`apply`) | stem outward | morphological rules and affix templates first (mutually recursive, each may call the other), then phonological rules last |

Strata run in declaration order building up, and reversed tearing down. The two passes are mirror images: whatever runs last on the way up runs first on the way down.

Two consequences follow for every consumer. Within one stratum pass, a phonological rule cannot feed a morphological rule or template because phonology runs after morphology in synthesis and before it in analysis. Across strata it can: stratum N's phonological output is stratum N+1's morphological input. Because analysis is the inverse of synthesis, an interaction that feeds in one direction bleeds in the other, so an interaction witnessed only in synthesis is untested in the direction a proposer runs.

The order is fixed by the engine as an unconditional cascade. `Stratum/cyclicity` and `phonologicalRuleOrder` are inert attributes because there is no branch point for them to select.

`PROTOCOL.md` specifies the adapter contract in engine-agnostic terms; nothing in this repository depends on any engine's build, layout, or language. The C# HermitCrab supplies the seed construct vocabulary (`constructs.txt`) and is the reference that generated every test case's ground truth. Any engine that implements `PROTOCOL.md`'s contract can be validated here, declaring a partial capability profile (for example, morphotactics-only with no phonological rules) to be measured against just the subset it claims to support.
