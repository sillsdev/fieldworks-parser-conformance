# prefix-required-environment-after-epenthesis

Pins the allomorph environment of a morph beside an epenthetic segment: a prefix `p` requires `s` on its right, the roots are `sa`, `st` and `ta`, and one rule inserts `a` between `p` and `s`. C# reads a morph's environment from its annotation range, which never holds a node inserted at its edge, so `pasa` has no analysis; HC-Rust accepted it because the inserted segment sat inside the neighbouring morph's span. Every word of the probe space that is not listed with a parse is pinned as `generated_no_parse`. FieldWorks writes no such loader shape yet (LT-22922), so the whole test case carries one pending-upstream row in `status.yaml`.

## Cells

This test case holds 3 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other 2 ids are in `docs/renames.tsv`. Cell `base` (the survivor) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (the survivor's words are the `base` cell and keep their notes), and each word keeps its own behaviour label. The grammar declares a shared symbolic feature `cell` with one symbol per cell and every segment and feature class carries its cell's value, because an unspecified feature matches anything.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `base` | `edge-cases/prefix-required-environment-after-epenthesis` | the prefix environment beside the epenthesis, no later stratum (340-word probe space) | unchanged |
| `suffix` | `edge-cases/prefix-required-environment-after-epenthesis-later-suffix` | the same, with a suffix `t` joining in a later stratum (1364-word probe space, length 1 to 5) | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `compound` | `edge-cases/prefix-required-environment-after-epenthesis-later-compound` | the same, with a compounding rule adding the root `t` in a later stratum that rebuilds the shape (C# keeps the inserted node outside every morph's range through the compound's re-marking; HC-Rust cleared the bare marks and read the node as part of the prefix; 1364-word probe space) | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged, and the `generated_no_parse` rows of each cell range over that cell's own letters. Detection: every source word and behaviour label is kept.

## Folded from

### Cell `suffix`: `edge-cases/prefix-required-environment-after-epenthesis-later-suffix`

It had no README; its words.yaml header said: pins the allomorph environment of a morph beside an epenthetic segment (prefix p requires s on its right; roots sa st ta; one rule inserts a between p and s; a suffix t joins in a later stratum). C# reads a morph's environment from its annotation range, which never holds a node inserted at its edge, so `pasat` has no analysis; HC-Rust accepted it because the inserted segment sat inside the neighbouring morph's span. Every word of the 1364-word probe space (length 1 to 5 over a p s t) that is not listed with a parse is pinned. Ids and letters in its words are the source ones; the cell table above translates them. No `fieldworks/` witness is claimed.

### Cell `compound`: `edge-cases/prefix-required-environment-after-epenthesis-later-compound`

It had no README; its words.yaml header said: pins the allomorph environment of a morph beside an epenthetic segment after a compounding rule rebuilds the shape (prefix p requires s on its right; roots sa st ta; one rule inserts a between p and s; a compounding rule adds the root t in a later stratum). C# keeps an inserted node at a morph's edge outside every morph's annotation range through the compound's re-marking, so `pasat` has no analysis; HC-Rust cleared the bare marks on a compound rebuild and read the node as part of the prefix. Every word of the 1364-word probe space is pinned. Sources: C# AnnotationList.cs:131-138, AllomorphEnvironment.cs:88-97; FieldWorks HCLoader.LoadAffixProcessRule, LoadRewriteRule (epenthesis), LoadCompoundingRule. Ids and letters in its words are the source ones; the cell table above translates them. No `fieldworks/` witness is claimed.
