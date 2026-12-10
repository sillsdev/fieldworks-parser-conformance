# spelling-coverage-copy-slots

Root aliases, compatible distinct definitions, prefix and suffix insertion, an optional final slot and copied underlying nodes with independently chosen spellings; this variant has the base grammar.

The suffix rule `SUF` applies once (`multipleApplication="1"`). The staged copy asked for two applications, which `HCLoader.cs` never writes for a morphological rule (cannot-say row 22), so the repeated-suffix words are rewritten to what C# returns for a single application; two words (`ass`, `pass`) differ from the staged rows because of that. Structural neighbors stay rejected.

Synthetic forms. Source: sillsdev/PanGloss pull request 350. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

## Cells

This test case holds 5 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other ids are in `docs/renames.tsv`. Cell `base` (the survivor, `edge-cases/spelling-coverage-copy-slots`) keeps its letters, ids and rule ids; cell `aliasdeleted` spells its segments with letters no other cell uses and carries `_aliasdeleted` on its grammar, morpheme and rule ids. Cells `completed`, `one` and `reversed` do the same with their own letters and ids suffix. Each word's `note` of an absorbed cell starts with `[cell NAME]`.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `base` | `edge-cases/spelling-coverage-copy-slots` | the base grammar | unchanged |
| `aliasdeleted` | `edge-cases/spelling-coverage-copy-slots-alias-deleted` | the same 49 words with the accented alias removed from the root definitions | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l` |
| `completed` | `edge-cases/spelling-coverage-copy-slots-completed` | the root definition's omitted second feature filled with minus | `a`→`m`, `á`→`ḿ`, `e`→`n`, `i`→`o`, `p`→`q`, `s`→`r`, `x`→`v`, `y`→`w` |
| `one` | `edge-cases/spelling-coverage-copy-slots-one` | one feature in the character table | `a`→`z`, `á`→`ź`, `e`→`à`, `i`→`â`, `p`→`ã`, `s`→`ä`, `x`→`å`, `y`→`æ` |
| `reversed` | `edge-cases/spelling-coverage-copy-slots-reversed` | the root definition's spellings declared in reverse order | `a`→`ç`, `á`→`ḉ`, `e`→`è`, `i`→`é`, `p`→`ê`, `s`→`ë`, `x`→`ì`, `y`→`í` |

A decomposed word (`a` plus U+0301) in `completed`, `one` and `reversed` composes to the cell's mapped alias letter, because cellmerge maps a letter together with its precomposed form (`composing_target`).

Replay: every source word of each absorbed cell, mapped by its cell's letters and ids, returns the reference's result unchanged (5 x 49 = 245 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another.

## Folded from

### Cell `aliasdeleted`: `edge-cases/spelling-coverage-copy-slots-alias-deleted`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

Root aliases, compatible distinct definitions, prefix and suffix insertion, an optional final slot and copied underlying nodes with independently chosen spellings; this variant has the accented alias removed from the root definitions.

The suffix rule `SUF` applies once (`multipleApplication="1"`). The staged copy asked for two applications, which `HCLoader.cs` never writes for a morphological rule (cannot-say row 22), so the repeated-suffix words are rewritten to what C# returns for a single application; two words (`ass`, `pass`) differ from the staged rows because of that. Structural neighbors stay rejected.

Synthetic forms. Source: sillsdev/PanGloss pull request 350. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

### Cell `completed`: `edge-cases/spelling-coverage-copy-slots-completed`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

Root aliases, compatible distinct definitions, prefix and suffix insertion, an optional final slot and copied underlying nodes with independently chosen spellings; this variant has the root definition's omitted second feature filled with minus.

The suffix rule `SUF` applies once (`multipleApplication="1"`). The staged copy asked for two applications, which `HCLoader.cs` never writes for a morphological rule (cannot-say row 22), so the repeated-suffix words are rewritten to what C# returns for a single application; two words (`ass`, `pass`) differ from the staged rows because of that. Structural neighbors stay rejected.

Synthetic forms. Source: sillsdev/PanGloss pull request 350. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

### Cell `one`: `edge-cases/spelling-coverage-copy-slots-one`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

Root aliases, compatible distinct definitions, prefix and suffix insertion, an optional final slot and copied underlying nodes with independently chosen spellings; this variant has one feature in the character table.

The suffix rule `SUF` applies once (`multipleApplication="1"`). The staged copy asked for two applications, which `HCLoader.cs` never writes for a morphological rule (cannot-say row 22), so the repeated-suffix words are rewritten to what C# returns for a single application; two words (`ass`, `pass`) differ from the staged rows because of that. Structural neighbors stay rejected.

Synthetic forms. Source: sillsdev/PanGloss pull request 350. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

### Cell `reversed`: `edge-cases/spelling-coverage-copy-slots-reversed`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

Root aliases, compatible distinct definitions, prefix and suffix insertion, an optional final slot and copied underlying nodes with independently chosen spellings; this variant has the root definition's spellings declared in reverse order.

The suffix rule `SUF` applies once (`multipleApplication="1"`). The staged copy asked for two applications, which `HCLoader.cs` never writes for a morphological rule (cannot-say row 22), so the repeated-suffix words are rewritten to what C# returns for a single application; two words (`ass`, `pass`) differ from the staged rows because of that. Structural neighbors stay rejected.

Synthetic forms. Source: sillsdev/PanGloss pull request 350. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.
