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

This test case holds 2 cells in one grammar, folded in wave-2026-12-10-4 (fpc#177). The survivor keeps its id; the other id is in `docs/renames.tsv`. Cell `base` (the survivor, `edge-cases/spelling-coverage-copy-slots`) keeps its letters, ids and rule ids; cell `aliasdeleted` spells its segments with letters no other cell uses and carries `_aliasdeleted` on its grammar, morpheme and rule ids. Each word's `note` of the absorbed cell starts with `[cell aliasdeleted]`.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `base` | `edge-cases/spelling-coverage-copy-slots` | the base grammar | unchanged |
| `aliasdeleted` | `edge-cases/spelling-coverage-copy-slots-alias-deleted` | the same 49 words with the accented alias removed from the root definitions | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l` |

**Not folded (measured).** `-completed`, `-one` and `-reversed` stay separate test cases. Each carries the word `á` written as `a` plus U+0301 (decomposed), which the grammar's `á` alias matches after normalization. A cell maps letters one by one, so the word becomes the cell's `a` letter plus U+0301, which no longer composes to the cell's alias letter: 3 of 245 words (`ḿ`, `à́`, `é́`) returned no parse where the source rows expect a parse (hc-conformance at reference.commit). `-alias-deleted` has no alias, so its decomposed word still returns the same (empty) result.

Replay: every source word of the absorbed cell, mapped by its cell's letters and ids, returns the reference's result unchanged (2 x 49 = 98 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another.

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
