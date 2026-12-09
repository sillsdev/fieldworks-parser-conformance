# simultaneous-feeding

a simultaneous feature-changing rule whose sites overlap, and a second two-node simultaneous rule over fully specified segments (the companion of simultaneous-partial-segment-focus).

## Cells

This test case holds 2 cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 1 ids are in `docs/renames.tsv`. Cell `feeding` (the survivor, `edge-cases/simultaneous-feeding`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `feeding` | `edge-cases/simultaneous-feeding` | a simultaneous feature-changing rule whose sites overlap, and a second two-node simultaneous rule over fully specified segments (the companion of simultaneous-partial-segment-focus). | unchanged |
| `iterative` | `edge-cases/simultaneous-feeding-control-iterative` | the same feature-changing rule applied iteratively, as a control. | `a`→`b`, `g`→`d`, `i`→`f`, `u`→`h` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (12 + 4 = 16 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `iterative`: `edge-cases/simultaneous-feeding-control-iterative`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.
