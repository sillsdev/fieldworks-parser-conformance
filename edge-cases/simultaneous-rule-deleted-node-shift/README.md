# simultaneous-rule-deleted-node-shift

Synthetic. Segments `p`, `b`, `m`, `n` differ in voice and nasal; `x` has only `lat +` and no voice or nasal. Three roots: `Rplain` `ppp`, `Rdel` `ppxp`, `Rdel2` `pxpp`. `prDel` is a simultaneous rule that deletes `x`. `prFeat` is a simultaneous rule with a three-node focus, `[p][p][p]`, that rewrites its nodes to `+voice`, `+nasal` and `+voice +nasal`. Each root has exactly three visible `p` nodes, so the focus cannot match twice. It was reduced for sillsdev/machine#691 (PanGloss#1245).

## What it pins

- `bmn`: the detecting word. `Rplain` generates `bmn`. In the reference `Rdel` and `Rdel2` do not: the deletion marks `x` deleted and leaves it in the shape, `prFeat` matches its three visible `p` nodes but pairs its output with every node of the range, `x` included, so the output shifts (`Rdel` gives `bmp`, `Rdel2` gives `bnp`). `bmn` therefore parses only to `Rplain`. `status.yaml` records the intended answer from the #692 build: three analyses, one per root.
- `bmp`, `bnp`: no parse in the reference and on the #692 build. The analysis side pairs each captured node with its own output, so it does not shift and cannot undo a shifted output. The rows pin that the shifted generations are not reachable by parsing.
- `bnn`: control, no parse.

## Mutation

Reference f7103601, driving the library on a copy of the grammar, generating each root and parsing `bmn`, `bmp`, `bnp`:

- Remove `prDel` from the stratum's `phonologicalRules`: `Rdel` and `Rdel2` generate their roots unchanged (`ppxp`, `pxpp`); `bmn` parses to `Rplain` only and does not move: the case detects the shift by the extra analyses a fixed build gives, not by this change.
- Remove `prFeat`: every root generates `ppp`; `bmn` has no parse. `bmn` moves.
- Make `prDel` or `prFeat` left-to-right iterative instead of simultaneous: no change (`Rdel` still `bmp`, `Rdel2` `bnp`). The shift comes from the three-node focus pairing with a range, not from the simultaneous order; the case sits with the simultaneous family because the report was filed against it.

Run on the #692 build (679837de, deleted nodes skipped before the pairing): every root generates `bmn`, and `bmn` has three analyses, one for `Rdel`, `Rplain` and `Rdel2`.

## Existing test cases considered

Admission rung 4 (cannot merge: interaction). `git grep` over every grammar shows no test case with a three-node feature rule and a deletion rule on a partly specified deleted segment together, and adding the roots to `deletion-cells-cascade` or `simultaneous-partial-segment-focus` would add analyses to their words.

## Reference

C# HermitCrab at the commit in `reference.commit`, `hc-conformance --propose`, then a second run with no patch. The `intended` row was observed on sillsdev/machine#692 at 679837de through the library (the pinned runner cannot load that build), not through `hc-conformance`.

## FieldWorks producibility

Claimed from the loader, not witnessed: rewrite rules with a simultaneous order, natural-class contexts and an empty output are written by `LoadPhonologicalRule`-family code in `HCLoader.cs`, and a segment that sets only some features is a normal character definition. Machine's producible-shape guard is run before landing (see the report).
