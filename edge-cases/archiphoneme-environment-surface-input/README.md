# archiphoneme-environment-surface-input

Pins how an allomorph environment reads a segment an archiphoneme rule filled in: the labial left environment of a root holds only where the filled segment is labial.

## Cells

This test case holds 2 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other id is in `docs/renames.tsv`. Cell `base` (the survivor) keeps its letters, ids and rule ids; the absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar declares a shared symbolic feature `cell` with one symbol per cell and every segment and feature class carries its cell's value, because an unspecified feature matches anything.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `base` | `edge-cases/archiphoneme-environment-surface-input` | an archiphoneme N filled by place assimilation, then a labial left environment (sillsdev/machine#648 review) | unchanged |
| `multisymbol` | `edge-cases/multisymbol-environment-containment` | a rule rewrites N as the natural class {m n}; the output's place is labial and coronal, so a root needing a labial segment on its left fails (containment, not overlap; sillsdev/PanGloss#634) | `N`→`H`, `a`→`b`, `k`→`d`, `m`→`f`, `n`→`g`, `p`→`h`, `t`→`j` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged. Detection: every source word and behaviour label is kept (3 + 3 words).

## Folded from

### Cell `multisymbol`: `edge-cases/multisymbol-environment-containment`

It had no README and no `fieldworks/` witness. Its words.yaml header said: inspired by archiphoneme-environment-surface-input; synthetic. Ids and letters in its words are the source ones; the cell table above translates them. Folded under fpc#177 and fpc#74 (2026-12-15 coverage review, slice 1: 0 unique engine lines or branches against the rest of the suite); the old id is in `docs/renames.tsv`. PanGloss's `csharp_port_rewrite.rs` names the old id only in a doc comment.
