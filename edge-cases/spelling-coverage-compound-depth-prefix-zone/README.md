# spelling-coverage-compound-depth-prefix-zone

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds its own 2 cells and the cells of `spelling-coverage-compound-depth-medial-suffix`, `spelling-coverage-compound-junction-mark` and `spelling-coverage-compound-depth-mpr-output`, folded in (see "Folded from"). The former ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `prefix-zone` | `edge-cases/spelling-coverage-compound-depth-prefix-zone` | 2 cells in one grammar, each with its own rules and words. `prefix-zone`: 2 cells in one grammar, each with its own rules and words. `prefix-zone`: A suffix-first compounding rule has a prefix rule beside it; `reordered-prefix`: the prefix copies both input parts in reverse order; `depth3`: 2 cells in one grammar, each with its own rules and words. `depth3`: the two rules grow the head at opposite ends; `singleton`: two compounding rules over single-segment roots, with no written boundary, grow past two stems. | unchanged |
| `asymmetric` | `edge-cases/spelling-coverage-compound-depth-asymmetric` | The head-first rule licenses different entries on each side. | `a`→`w`, `p`→`x`, `s`→`z`, `t`→`à`, `á`→`â` |
| `ms` | `edge-cases/spelling-coverage-compound-depth-medial-suffix` | 2 cells in one grammar, each with its own rules and words. `depth-medial-suffix`: A compound grows on both sides of a suffixed stem, so a suffix can sit between two stems; `singleton`: two single-segment stems compound; a third stem makes a suffix between stems possible. | `a`→`ã`, `b`→`ä`, `d`→`å`, `f`→`æ`, `g`→`ç`, `p`→`è`, `s`→`ê`, `t`→`ë`, `á`→`ì` |
| `jm` | `edge-cases/spelling-coverage-compound-junction-mark` | 2 cells in one grammar, each with its own rules and words. `mark`: A phoneme spelling that begins with a combining mark follows a root at the compound junction; `boundary-mark`: the compound boundary is written as the code `é`, a letter that decomposes to a base plus a combining mark. | `a`→`í`, `b`→`î`, `d`→`ï`, `f`→`ð`, `g`→`ñ`, `h`→`ò`, `p`→`ó`, `s`→`ô`, `t`→`õ`, `á`→`ö`, `é`→`ø` |
| `mpr-output` | `edge-cases/spelling-coverage-compound-depth-mpr-output` | A compound subrule adds an MPR feature, so the next application may see a different head MPR set. | `a`→`é`, `p`→`ù`, `s`→`ú`, `t`→`û`, `á`→`ü` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-10). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

## Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

### Cell `prefix-zone`: former README of `spelling-coverage-compound-depth-prefix-zone`

### spelling-coverage-compound-depth-prefix-zone

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `prefix-zone` | `edge-cases/spelling-coverage-compound-depth-prefix-zone` | 2 cells in one grammar, each with its own rules and words. `prefix-zone`: A suffix-first compounding rule has a prefix rule beside it; `reordered-prefix`: the prefix copies both input parts in reverse order. | unchanged |
| `depth3` | `edge-cases/spelling-coverage-compound-depth3` | 2 cells in one grammar, each with its own rules and words. `depth3`: the two rules grow the head at opposite ends; `singleton`: two compounding rules over single-segment roots, with no written boundary, grow past two stems. | `a`→`j`, `b`→`k`, `d`→`l`, `f`→`m`, `g`→`n`, `p`→`o`, `s`→`q`, `t`→`r`, `á`→`v` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-7). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `prefix-zone`: former README of `spelling-coverage-compound-depth-prefix-zone`

##### spelling-coverage-compound-depth-prefix-zone

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

###### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `prefix-zone` | `edge-cases/spelling-coverage-compound-depth-prefix-zone` | A suffix-first compounding rule has a prefix rule beside it. | unchanged |
| `reordered-prefix` | `edge-cases/spelling-coverage-compound-depth-reordered-prefix` | The prefix copies both input parts in reverse order. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g`, `á`→`h` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

###### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

####### Cell `prefix-zone`: former README of `spelling-coverage-compound-depth-prefix-zone`

####### spelling-coverage-compound-depth-prefix-zone

A suffix-first compounding rule has a prefix rule beside it.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

####### Cell `reordered-prefix`: former README of `spelling-coverage-compound-depth-reordered-prefix`

####### spelling-coverage-compound-depth-reordered-prefix

The prefix copies both input parts in reverse order. Prefix placement alone cannot certify this output.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `depth3`: former README of `spelling-coverage-compound-depth3`

##### spelling-coverage-compound-depth3

Two compounding rules that grow the head past two stems (MaxRoots 3). The cells differ in whether the rules write the `+` compound boundary. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

###### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. `MaxRoots: 3` is the setting of every cell.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `depth3` | `edge-cases/spelling-coverage-compound-depth3` | The two rules grow the head at opposite ends. | unchanged |
| `singleton` | `edge-cases/spelling-coverage-compound-singleton-depth3` | Two compounding rules over single-segment roots, with no written boundary, grow past two stems. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

###### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

####### Cell `depth3`: former README of `spelling-coverage-compound-depth3`

####### spelling-coverage-compound-depth3

The two rules grow the head at opposite ends. Each inserts the FieldWorks compound boundary, with three spellings in the character table. One named case uses three distinct roots with a prefix on the middle root. The two-letter neighbors through MaxRoots + 1 test multiplicity and the stem cap.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

####### Cell `singleton`: former README of `spelling-coverage-compound-singleton-depth3`

####### spelling-coverage-compound-singleton-depth3

Two compounding rules over single-segment roots, with no written boundary, grow past two stems.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### Cell `asymmetric`: former README of `spelling-coverage-compound-depth-asymmetric`

### spelling-coverage-compound-depth-asymmetric

The head-first rule licenses different entries on each side. A rule that grows on the left cannot use those entries to hide the asymmetry.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadLanguage` (181-205) builds the MPR feature groups, with `LoadInflClassMprFeature` writing the inflection classes; here `exceptionFeatures` holds m1, m2, m3; compounding production restrictions come from `exceptionFeatures` and a compound's output MPR feature from `inflClasses`.

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `spelling-coverage-compound-depth-medial-suffix` (cell `ms`)

A compound grows on both sides of a suffixed stem (MaxRoots 3). The cells differ in whether the rules write the `+` compound boundary. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. `MaxRoots: 3` is the setting of every cell.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `depth-medial-suffix` | `edge-cases/spelling-coverage-compound-depth-medial-suffix` | A compound grows on both sides of a suffixed stem, so a suffix can sit between two stems. | unchanged |
| `singleton` | `edge-cases/spelling-coverage-compound-singleton-medial-suffix` | Two single-segment stems compound; a third stem makes a suffix between stems possible. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `depth-medial-suffix`: former README of `spelling-coverage-compound-depth-medial-suffix`

##### spelling-coverage-compound-depth-medial-suffix

A compound grows on both sides of a suffixed stem, so a suffix can sit between two stems.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `singleton`: former README of `spelling-coverage-compound-singleton-medial-suffix`

##### spelling-coverage-compound-singleton-medial-suffix

Two single-segment stems compound; a third stem makes a suffix between stems possible.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### `spelling-coverage-compound-junction-mark` (cell `jm`)

Compounds at the junction where a character that decomposes to a base plus a combining mark is in the character table (MaxRoots 3). The cells differ in the role of the character: a spelling of a segment that starts with a combining mark, or a spelling of the compound boundary. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. Each cell has its own boundary definition: the boundary character of every cell after the first is mapped like a letter (the map column), because two cells cannot share a boundary spelling that appears in signatures. A character the cell tests (a quote, a combining mark, a Thai mark, `é`) is never mapped. `MaxRoots: 3` is the setting of every cell.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `mark` | `edge-cases/spelling-coverage-compound-junction-mark` | A phoneme spelling that begins with a combining mark follows a root at the compound junction. | unchanged |
| `boundary-mark` | `edge-cases/spelling-coverage-compound-junction-boundary-mark` | The compound boundary is written as the code `é`, a letter that decomposes to a base plus a combining mark. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g`, `á`→`h`, `+`→`~`, `-`→`#`, `=`→`%` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `mark`: former README of `spelling-coverage-compound-junction-mark`

##### spelling-coverage-compound-junction-mark

A phoneme spelling that begins with a combining mark follows a root at the compound junction.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `boundary-mark`: former README of `spelling-coverage-compound-junction-boundary-mark`

##### spelling-coverage-compound-junction-boundary-mark

The compound boundary is written as the code `é`, a letter that decomposes to a base plus a combining mark.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### `spelling-coverage-compound-depth-mpr-output` (cell `mpr-output`)

A compound subrule adds an MPR feature, so the next application may see a different head MPR set (MaxRoots 3). This test case holds it as a cell; its id is in `docs/renames.tsv` (wave-2026-12-10-6), and the retired `spelling-coverage-compound-depth-mpr-restricted` now reaches it through that chain.

Replay: every former word, mapped by the cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `f710360185038b7d09dca21507cbfe2fbbfbe5ee`).

#### Former README

A compound subrule adds an MPR feature, so the next application may see a different head MPR set.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadLanguage` (181-205) builds the MPR feature groups, with `LoadInflClassMprFeature` writing the inflection classes; here `inflClasses` holds m1, `exceptionFeatures` holds m2; compounding production restrictions come from `exceptionFeatures` and a compound's output MPR feature from `inflClasses`.
