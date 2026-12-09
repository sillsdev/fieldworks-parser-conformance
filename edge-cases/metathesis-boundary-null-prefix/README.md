# metathesis-boundary-null-prefix

a metathesis across a prefix and a null prefix `^0+`, whose boundaries stay while the root segment moves in front of them, so the null prefix is listed after the root.

## Cells

This test case holds 5 groups of cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 4 ids are in `docs/renames.tsv`. Cell `nullprefix` (the survivor, `edge-cases/metathesis-boundary-null-prefix`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `nullprefix` | `edge-cases/metathesis-boundary-null-prefix` | a metathesis across a prefix and a null prefix `^0+`, whose boundaries stay while the root segment moves in front of them, so the null prefix is listed after the root. | unchanged |
| `swapcompound` | `edge-cases/metathesis-boundary-between-switches-compound` | 3 cells in one grammar, each with its own rules and words. `compound`: a metathesis whose two switches are the last segment of one compound part and the first of the next, with a `+` junction between them; `marker`: a metathesis whose pattern writes a boundary marker between the switches, applied where the prefix adds a second boundary; `prefix`: a metathesis whose switches are split by the `+` that closes a prefix, which the matcher steps over. | `a`→`m`, `d`→`n`, `f`→`o`, `g`→`q`, `j`→`r`, `k`→`v`, `l`→`w`, `p`→`x`, `s`→`z`, `t`→`à` |
| `ordercompound` | `edge-cases/metathesis-boundary-morph-order-compound` | 2 cells in one grammar, each with its own rules and words. `compound`: a metathesis across a compound junction with no boundary, listing the morphs in surface order after the swap; `prefix-root`: a metathesis across a prefix and its root with no boundary, listing the morphs in surface order after the swap. | `a`→`á`, `d`→`â`, `f`→`ã`, `g`→`ä`, `p`→`å`, `s`→`æ`, `t`→`ç` |
| `rtlprefix` | `edge-cases/metathesis-boundary-right-to-left-prefix` | 2 cells in one grammar, each with its own rules and words. `prefix`: a right-to-left metathesis across the `+` that closes a prefix, where only segments move and the boundary ends up in front of the swapped pair; `suffix`: a right-to-left metathesis across the `+` that opens a suffix, where only segments move and the boundary ends up in front of the swapped pair. | `a`→`è`, `b`→`é`, `d`→`ê`, `f`→`ë`, `g`→`ì`, `p`→`í`, `s`→`î`, `t`→`ï` |
| `rtlcontext` | `edge-cases/metathesis-boundary-context-left-right-to-left` | 3 cells in one grammar, each with its own rules and words. `left-right-to-left`: a right-to-left metathesis with a left context across the `+` that closes a prefix, where the reference hands the skipped boundary to the group of the switch matched before it, so it moves after the swapped segment (at+s; a fixed Machine gives a+ts, status.yaml, sillsdev/machine#649); `right`: a metathesis with a right context across the `+` that opens a suffix, where the boundary joins the group of the switch matched before it and only segments move; `segments`: a metathesis whose right context, after segment-class switches, crosses the `+` that opens a suffix, so a root segment lands after the root's boundary. | `a`→`ð`, `b`→`ñ`, `d`→`ò`, `f`→`ó`, `g`→`ô`, `h`→`õ`, `j`→`ö`, `k`→`ø`, `l`→`ù`, `p`→`ú`, `s`→`û`, `t`→`ü` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (20 + 28 + 9 + 19 + 47 = 123 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `swapcompound`: `edge-cases/metathesis-boundary-between-switches-compound`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A metathesis whose two switches have a boundary between them. The cells differ in where the boundary comes from (a compound junction, a boundary marker written in the pattern, the `+` closing a prefix). This test case holds all 3 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

##### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `compound` | `edge-cases/metathesis-boundary-between-switches-compound` | a metathesis whose two switches are the last segment of one compound part and the first of the next, with a `+` junction between them. | unchanged |
| `marker` | `edge-cases/metathesis-boundary-between-switches-marker` | a metathesis whose pattern writes a boundary marker between the switches, applied where the prefix adds a second boundary. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `prefix` | `edge-cases/metathesis-boundary-between-switches-prefix` | a metathesis whose switches are split by the `+` that closes a prefix, which the matcher steps over. | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

### Cell `ordercompound`: `edge-cases/metathesis-boundary-morph-order-compound`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A metathesis across a morph boundary with no boundary written, listing the morphs in surface order after the swap. The cells differ in the morphs: two compound parts, or a prefix and its root. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

##### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `compound` | `edge-cases/metathesis-boundary-morph-order-compound` | a metathesis across a compound junction with no boundary, listing the morphs in surface order after the swap. | unchanged |
| `prefix-root` | `edge-cases/metathesis-boundary-morph-order-prefix-root` | a metathesis across a prefix and its root with no boundary, listing the morphs in surface order after the swap. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

### Cell `rtlprefix`: `edge-cases/metathesis-boundary-right-to-left-prefix`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A right-to-left metathesis across a `+` boundary, where only segments move. The cells differ in which affix owns the boundary: a prefix's closing `+` or a suffix's opening `+`. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

##### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `prefix` | `edge-cases/metathesis-boundary-right-to-left-prefix` | a right-to-left metathesis across the `+` that closes a prefix, where only segments move and the boundary ends up in front of the swapped pair. | unchanged |
| `suffix` | `edge-cases/metathesis-boundary-right-to-left-suffix` | a right-to-left metathesis across the `+` that opens a suffix, where only segments move and the boundary ends up in front of the swapped pair. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

### Cell `rtlcontext`: `edge-cases/metathesis-boundary-context-left-right-to-left`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A metathesis with a boundary inside the switch context. The cells differ in the side of the context, the direction of application and whether the switches are segment classes. This test case holds all 3 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

##### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `left-right-to-left` | `edge-cases/metathesis-boundary-context-left-right-to-left` | a right-to-left metathesis with a left context across the `+` that closes a prefix, where the reference hands the skipped boundary to the group of the switch matched before it, so it moves after the swapped segment (at+s); a fixed Machine keeps it ahead of the pair (a+ts; status.yaml, sillsdev/machine#649). | unchanged |
| `right` | `edge-cases/metathesis-boundary-context-right` | a metathesis with a right context across the `+` that opens a suffix, where the boundary joins the group of the switch matched before it and only segments move. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `segments` | `edge-cases/metathesis-boundary-context-segments` | a metathesis whose right context, after segment-class switches, crosses the `+` that opens a suffix, so a root segment lands after the root's boundary. | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).
