# prefix-required-environment-after-epenthesis

Pins the allomorph environment of a morph beside an epenthetic segment: a prefix `p` requires `s` on its right, the roots are `sa`, `st` and `ta`, and one rule inserts `a` between `p` and `s`. C# reads a morph's environment from its annotation range, which never holds a node inserted at its edge, so `pasa` has no analysis; HC-Rust accepted it because the inserted segment sat inside the neighbouring morph's span. Every word of the probe space that is not listed with a parse is pinned as `generated_no_parse`. FieldWorks writes no such loader shape yet (LT-22922), so the whole test case carries one pending-upstream row in `status.yaml`.

## Cells

This test case holds 3 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other id is in `docs/renames.tsv`. Cell `base` (the survivor) keeps its letters, ids and rule ids; the absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (the survivor's words are the `base` cell and keep their notes), and each word keeps its own behaviour label. The grammar declares a shared symbolic feature `cell` with one symbol per cell and every segment and feature class carries its cell's value, because an unspecified feature matches anything.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `base` | `edge-cases/prefix-required-environment-after-epenthesis` | the prefix environment beside the epenthesis, no later stratum (340-word probe space) | unchanged |
| `suffix` | `edge-cases/prefix-required-environment-after-epenthesis-later-suffix` | the same, with a suffix `t` joining in a later stratum (1364-word probe space, length 1 to 5) | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `root` | `edge-cases/root-required-environment-after-epenthesis-before-suffix` | roots that require a segment on their right, with the epenthesis between a root and a suffix (340-word probe space, length 1 to 4) | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |

The LT-22922 row in `status.yaml` covers the `base` and `suffix` cells only; the `root` cell has no loader gap of its own (its roots carry the required environment, which FieldWorks can write today).

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged, and the `generated_no_parse` rows of each cell range over that cell's own letters. Detection: every source word and behaviour label is kept.

## Folded from

### Cell `suffix`: `edge-cases/prefix-required-environment-after-epenthesis-later-suffix`

It had no README; its words.yaml header said: pins the allomorph environment of a morph beside an epenthetic segment (prefix p requires s on its right; roots sa st ta; one rule inserts a between p and s; a suffix t joins in a later stratum). C# reads a morph's environment from its annotation range, which never holds a node inserted at its edge, so `pasat` has no analysis; HC-Rust accepted it because the inserted segment sat inside the neighbouring morph's span. Every word of the 1364-word probe space (length 1 to 5 over a p s t) that is not listed with a parse is pinned. Ids and letters in its words are the source ones; the cell table above translates them. No `fieldworks/` witness is claimed.

### Cell `root`: `edge-cases/root-required-environment-after-epenthesis-before-suffix`

It had no README; its words.yaml header said: pins the allomorph environment of a morph beside an epenthetic segment (roots ap tp ta with suffix s; the rule inserts a between p and s). C# reads a morph's environment from its annotation range, which never holds a node inserted at its edge, so `apas` has no analysis; HC-Rust accepted it because the inserted segment sat inside the neighbouring morph's span. Every word of the 340-word probe space (length 1 to 4 over a p s t) that is not listed with a parse is pinned as expect_fail. Its four listed words (`ta`, `tp`, `tas`, `tpas`) are kept with their labels; ids and letters in them are the source ones, and the cell table above translates them. It had no `fieldworks/` witness and no `status.yaml` row. Folded under fpc#177 and fpc#74 (2026-12-15 pruning review, slice 1); the old id is in `docs/renames.tsv`.

Cell `compound` was split back out to `edge-cases/prefix-required-environment-after-epenthesis-later-compound` on 2026-12-10: PanGloss admits per grammar and refuses this case, so folding it into an admitted host cost that host's coverage (fpc#177).
