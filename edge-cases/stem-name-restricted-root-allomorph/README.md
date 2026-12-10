# stem-name-restricted-root-allomorph

Stem names on root allomorphs, three cells in one grammar. [XAmple] A root allomorph that names a stem name is valid only in a word whose features fall in the stem name's region, and an unnamed allomorph is excluded from every region of its siblings' stem names.

## Cells

This test case holds 3 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other 2 ids are in `docs/renames.tsv`. Cell `restricted` (the survivor) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar has no feature system: the cells are kept apart by their disjoint letters, parts of speech, head features, entries and rule POS requirements.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `restricted` | `edge-cases/stem-name-restricted-root-allomorph` | a stem-named root allomorph used only when the word's features fall inside the stem name's region (`snP1`, person 1) and the unrestricted default excluded there, on a grammar with a second region and stem name (13 words) | unchanged |
| `elsewhere` | `edge-cases/stem-name-elsewhere-allomorph` | an unnamed root allomorph is excluded from every region of its siblings' stem names, so an earlier unnamed allomorph does not block a later stem-named one (`timur` parses, `tamur` does not; 8 words) | `a`→`d`, `i`→`f`, `k`→`g`, `m`→`h`, `o`→`j`, `p`→`l`, `r`→`q`, `t`→`s`, `u`→`v` |
| `multifeature` | `edge-cases/stem-name-multi-feature-region` | a stem name whose one region holds two features: the stem-named allomorph is valid only in a word that holds both, and the default allomorph is excluded only there (10 words) | `a`→`w`, `b`→`x`, `k`→`z`, `m`→`à`, `n`→`á`, `o`→`â` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (13 + 8 + 10 = 31 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour labels. No status.yaml row names any of the three.

## Folded from

### Cell `elsewhere`: `edge-cases/stem-name-elsewhere-allomorph`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

A root allomorph with no stem name is the elsewhere form when a sibling has one: Machine's RootAllomorph.cs CheckAllomorphConstraints (lines 70-90 at 002bef18) excludes it from every region of its siblings' stem names. So an earlier unnamed allomorph (`tam`) does not block a later stem-named one (`tim`) for words in that name's region: `timur` parses, `tamur` does not. Pins sillsdev/motif#1177. No engine fails this case: it pins HermitCrab's mechanism, and the defect was in Motif's composer.
