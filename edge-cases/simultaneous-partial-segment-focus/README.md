# simultaneous-partial-segment-focus

Motivation: sillsdev/PanGloss#1030 (screen overlap focus) and sillsdev/PanGloss#941. PanGloss's screen judged whether two nodes of a simultaneous rule's focus can overlap from the written feature values of the classes. HermitCrab unifies, so a segment that leaves a feature unset could match both of two classes that look disjoint. This test case pins the parser answers for that shape.

## The grammar

Features `f0`-`f3` (`+`/`-`). `a` = f0+ f1- f2- f3-; `t` = f0- f1+ f2- f3-; `k` = f0- f1- f2+ f3-; `n` authors only f2+ (a partly specified phoneme). Classes `ncFA` [f0+ f1-], `ncFT` [f0- f1+], `ncK` (segment class {k}). One simultaneous rule, no environment: focus `ncFA ncFT`, output `ncK ncK`. Roots `kantk`, `kat`, `kan`, `knt`.

## Rung and reason

Ladder rung 4, family member, cannot-merge reason **grammar-wide**: the partly specified `n` is a different character definition table, and PanGloss's screen refuses a whole grammar for this shape, so the shape cannot share a grammar with other words. The fully specified companion (`n` = f0- f1- f2- f3+) is words, segments and a rule added to `edge-cases/simultaneous-subrule-genuine-overlap` (cell `feeding`, formerly `simultaneous-feeding`) (its existing segments gained f0-f3 all `-` so that its signatures replay unchanged; without that, unset features made the old signatures print as `[getkn]...`).

## What the C# reference returns (sillsdev/machine e6b8651a, `reference.commit` when observed; 66bf49f4 adds only coverage reporting)

It disagrees with the PanGloss request (HC-Rust: `kkknk` is root `kantk`, one analysis). C# gives `kkknk` no parse, and the same for `kknkk`, `kkkkk`, `kknk`. `tools/generation-truth --roundtrip --del-reapps 0` on this grammar generates only `kak` (KAN), `kaktk` (KANTK), `kkk` (KAT) and `kkt` (KNT), with 0 MISSING, so the engine's own synthesis never produces `kkknk`. The rule never fires at `a n` or `n t`: `n` (f2+ only) is not taken as a member of `ncFT` or `ncFA`. The shape of `n` prints as the `k` that shares f2+, so `kaktk`, `kak` and `kkt` parse too, beside the spellings `kantk`, `kan`, `knt`. `kat` is rewritten, so it has no parse and `kkk` is root `kat`. The fully specified companion gives the same answers, so C# does not distinguish the two shapes. `knt` carries `prSim` in its rule trace and `kkt` and `kan` do not; unexplained, taken as the reference returned it.

No screen rows: the screen decision is PanGloss's own gate.

The 10 words where PanGloss differs (`kantk`, `kan`, `knt`, `kkk`, `kkknk`, `kknkk`, `kkkkk`, `kaktk`, `kak`, `kkt`) carry `reference-defect` rows in `status.yaml` citing `sillsdev/machine#751` (closed as `NOT_PLANNED`), with PanGloss's parse as `intended` under the owner's incremental-phonology ruling ([ADR 0015](../../docs/adr/0015-incremental-phonology-unset-features.md)). The C# answers above remain the suite's reference output in `words.yaml` ([ADR 0002](../../docs/adr/0002-reference-is-the-only-source-of-expected-results.md)); PanGloss also tracks them under divergence 129.

## Producibility

Phonemes with some features unset, feature-defined classes, segment classes and a simultaneous two-node rule are written by `HCLoader.cs` (phoneme feature structures hold only the features set; PhSegmentRule with PhSimpleContextNC/Seg). Relying on loader source; a FieldWorks witness exists (fieldworks/, FieldWorks 9.3.10, verified with PanGloss xample-projector).
