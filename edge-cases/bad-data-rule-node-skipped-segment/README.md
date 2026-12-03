# bad-data-rule-node-skipped-segment

A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips it (HCLoader.cs 2733-2739). A rewrite
rule node that names it is dropped alone: `LoadPatternNode` returns false and `LoadRewriteRule` (2053-2142) adds nothing. Three
rules with disjoint alphabets pin the three places a node sits: the environment (`prEnv`), the input (`prLhs`) and the output
(`prRhs`). Each keeps its other nodes. Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The reference loader that mirrors the drop is
sillsdev/machine#665 (`reference.commit`).

The input of a rule that loses every input node stays an empty pattern, which HCLoader loads as an epenthesis rule
(`prule.StrucDescOS.Count > 0` counts the project's nodes, 2083), so no case here drops all of them: the reference stops with an
infinite-loop error on that shape.

Mutation: respell `dup` as `z q`. The three rules keep their dropped nodes, which now match nothing, so `ey`, `ay`, `us`, `ut` and `ui`
flip. Without #665 the grammar throws at load.
