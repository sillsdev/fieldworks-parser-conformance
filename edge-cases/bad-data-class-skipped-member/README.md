# bad-data-class-skipped-member

A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme. HCLoader skips it (`LoadCharacterDefinitionTable`,
`DuplicateGrapheme`, HCLoader.cs 2733-2739) and drops every segment class that lists it, whole (`TryLoadNaturalClass`, 2838-2877).
The rule `prAE` (a becomes e before class `ncDup`, which lists `dup` and `e`) then loses its environment node
(`LoadPatternNode`, 2363-2437) and applies before anything. Producibility and scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The reference loader that mirrors
the drop is sillsdev/machine#665 (`reference.commit`).

Mutation: respell `dup` as `z q`, so it no longer repeats `a`. The class keeps both members, `prAE` applies only before `e`, and
`ey`, `e`, `ay` and `a` flip. Without #665 the grammar throws at load.
