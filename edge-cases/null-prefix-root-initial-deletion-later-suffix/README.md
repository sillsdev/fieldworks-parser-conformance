# null-prefix-root-initial-deletion-later-suffix

a null prefix before a root that loses its first segment to a later deletion, with a later suffix (sillsdev/PanGloss#405).

## Cells

This test case holds 5 cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 4 ids are in `docs/renames.tsv`. Cell `nullprefix` (the survivor, `edge-cases/null-prefix-root-initial-deletion-later-suffix`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `nullprefix` | `edge-cases/null-prefix-root-initial-deletion-later-suffix` | a null prefix before a root that loses its first segment to a later deletion, with a later suffix (sillsdev/PanGloss#405). | unchanged |
| `swap` | `edge-cases/swap-leaves-a-deleted-node-in-place-before-suffix` | a deletion, then a metathesis whose switches sit beside the deleted node, which stays where it was, before a suffix (sillsdev/PanGloss#405). | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `epenth` | `edge-cases/epenthesis-beside-prefix-then-prefix-deletion` | an epenthesis beside a prefix segment that a later deletion removes, with a later suffix (sillsdev/PanGloss#406). | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |
| `chain` | `edge-cases/change-epenthesis-prefix-deletion-chain` | the same chain with a segment change ahead of the epenthesis and the deletion (sillsdev/PanGloss#406). | `a`→`m`, `p`→`n`, `s`→`o`, `t`→`q` |
| `compound` | `edge-cases/compound-after-an-insertion-keeps-the-bare-node` | an epenthesis beside a prefix, then a compounding rule that rebuilds the shape: the inserted node stays outside every morph (sillsdev/PanGloss#405). | `a`→`r`, `p`→`v`, `s`→`w`, `t`→`x` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (4 + 2 + 8 + 8 + 757 = 779 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `swap`: `edge-cases/swap-leaves-a-deleted-node-in-place-before-suffix`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `epenth`: `edge-cases/epenthesis-beside-prefix-then-prefix-deletion`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `chain`: `edge-cases/change-epenthesis-prefix-deletion-chain`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `compound`: `edge-cases/compound-after-an-insertion-keeps-the-bare-node`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.
