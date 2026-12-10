# spelling-coverage-compound-singleton-boundary

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 3 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. Each cell has its own boundary definition: the boundary character of every cell after the first is mapped like a letter (the map column), because two cells cannot share a boundary spelling that appears in signatures. The `junction-deletion` cell folded under fpc#177 is the exception: its `+` boundary is the host's `+` boundary (cellmerge maps a member boundary to the host boundary with the same spelling), so the grammar holds one `+` boundary, and neither the host nor the folded grammar has a rule node that names a boundary. A character the cell tests (a quote, a combining mark, a Thai mark) is never mapped.

The grammar declares three cell-feature layers: `outercell` (one value per source grammar), `cell_singleton-boundary` (the singleton-boundary cells) and `innercell_junction-deletion` (the junction-deletion cell). Every segment carries its cell's values, and each feature-defined natural class is restricted to its cell's values. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `singleton-boundary` | `edge-cases/spelling-coverage-compound-singleton-boundary` | 4 cells in one grammar, each with its own rules and words. `boundary`: at two stems, the literal `+` boundary is typed in accepted compounds of single-segment roots; `quote-boundary`: A literal double quote is a spelling of the `+` boundary used by both compounding rules; `thai-mark`: thai mai ek (U+0E48), a combining mark, is listed as a segment and starts a root; `merging-mark`: A segment U+0301 (a combining acute) follows a root, and neither compounding rule writes a boundary at the junction. | unchanged |
| `boundary` | `edge-cases/spelling-coverage-compound-boundary` | The compound inserts a `+` morpheme boundary between the stems, as the loader writes it; the boundary may also be declared explicitly in the character table (the same grammar), and a doubled boundary is not a route. | `a`→`r`, `e`→`v`, `i`→`w`, `p`→`z`, `s`→`à`, `x`→`â`, `y`→`ã`, `á`→`ä`, `+`→`&` |
| `junction-deletion` | `edge-cases/spelling-coverage-compound-singleton-junction-deletion` | 6 cells in one grammar (folded under fpc#177): a compound junction with a boundary of `+` and one phonological rule across or at it: deletion, epenthesis, feature change, a word-final feature change in the same stratum, metathesis, and a word-final feature change in a root stratum before the compounding stratum. Its `+` boundary is the host's `+` boundary: cellmerge maps a member boundary to the host boundary with the same spelling, so the grammar holds one `+` boundary and no rule node names a second one. | `a`→`e`, `à`→`è`, `á`→`é`, `â`→`ê`, `b`→`å`, `d`→`æ`, `f`→`ç`, `g`→`ë`, `h`→`ì`, `j`→`í`, `k`→`î`, `l`→`ï`, `m`→`ð`, `n`→`ñ`, `o`→`ò`, `p`→`ó`, `q`→`ô`, `r`→`õ`, `s`→`ö`, `t`→`ø`, `v`→`ù`, `w`→`ú`, `x`→`û`, `z`→`ü`, `+`→`+` (the host's `+` boundary, shared) |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-7; the junction-deletion cell was folded in wave-2026-12-10-100). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

## Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

### Cell `singleton-boundary`: former README of `spelling-coverage-compound-singleton-boundary`

### spelling-coverage-compound-singleton-boundary

Compounds of single-segment roots at two stems, where the character table holds an unusual character. The cells differ in that character: the literal `+` boundary, a double quote as a boundary spelling, a Thai combining mark as a segment, and a combining acute as a segment. This test case holds all 4 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. Each cell has its own boundary definition: the boundary character of every cell after the first is mapped like a letter (the map column), because two cells cannot share a boundary spelling that appears in signatures. A character the cell tests (a quote, a combining mark, a Thai mark) is never mapped. `MaxRoots: 2` is the setting of every cell.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `boundary` | `edge-cases/spelling-coverage-compound-singleton-boundary` | At two stems, the literal `+` boundary is typed in accepted compounds of single-segment roots. | unchanged |
| `quote-boundary` | `edge-cases/spelling-coverage-compound-singleton-quote-boundary` | A literal double quote is a spelling of the `+` boundary used by both compounding rules. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g`, `+`→`~` |
| `thai-mark` | `edge-cases/spelling-coverage-compound-singleton-thai-mark` | Thai mai ek (U+0E48), a combining mark, is listed as a segment and starts a root. | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l`, `+`→`#` |
| `merging-mark` | `edge-cases/spelling-coverage-compound-singleton-merging-mark` | A segment U+0301 (a combining acute) follows a root, and neither compounding rule writes a boundary at the junction. | `a`→`m`, `p`→`n`, `s`→`o`, `t`→`q`, `+`→`%` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `boundary`: former README of `spelling-coverage-compound-singleton-boundary`

##### spelling-coverage-compound-singleton-boundary

At two stems, the literal `+` boundary is typed in accepted compounds of single-segment roots.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `quote-boundary`: former README of `spelling-coverage-compound-singleton-quote-boundary`

##### spelling-coverage-compound-singleton-quote-boundary

A literal double quote is a spelling of the `+` boundary used by both compounding rules.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `thai-mark`: former README of `spelling-coverage-compound-singleton-thai-mark`

##### spelling-coverage-compound-singleton-thai-mark

Thai mai ek (U+0E48), a combining mark, is listed as a segment and starts a root.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `merging-mark`: former README of `spelling-coverage-compound-singleton-merging-mark`

##### spelling-coverage-compound-singleton-merging-mark

A segment U+0301 (a combining acute) follows a root, and neither compounding rule writes a boundary at the junction.

Synthetic roots and compounding rules; MaxRoots is set in `words.yaml` where the row needs it. Source: sillsdev/PanGloss pull request 367. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`, and every compounding rule here is an endocompound (names are unique, so `CheckExocompoundCaps` finds no mirrored pair); no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### Cell `boundary`: former README of `spelling-coverage-compound-boundary`

### spelling-coverage-compound-boundary

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

The compound inserts a boundary between the stems. The boundary may appear in the word as its explicit spelling or be omitted; C# accepts both and rejects it anywhere else, including a doubled boundary (`a++a`).

This test case absorbed `spelling-coverage-compound-boundary-explicit`, whose grammar was identical apart from its `<Name>`; its one extra word is `a++a` (see `docs/renames.tsv`).

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound with the `+` boundary between the stems, the output the loader writes (1952-1961).

### Cell `junction-deletion`: former README of `spelling-coverage-compound-singleton-junction-deletion`

#### spelling-coverage-compound-singleton-junction-deletion

A compound junction with a boundary of `+` and one phonological rule across or at it. The cells differ in the rule: deletion, epenthesis, feature change, a word-final feature change in the same stratum, metathesis, and a word-final feature change in a root stratum before the compounding stratum. This test case holds all 6 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The root-stratum cell keeps its two strata: its inner stratum (its rule and lexical entries) is the first stratum of the merged grammar and holds nothing of another cell; every other cell's rules and entries sit in the last stratum. `MaxRoots: 2` is stated once for the whole test case; two former members did not state it, and 2 is the engine's default.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `deletion` | `edge-cases/spelling-coverage-compound-singleton-junction-deletion` | A deletion rule removes a stem-final segment before a stem-initial segment across a compound junction that writes a boundary. | unchanged |
| `epenthesis` | `edge-cases/spelling-coverage-compound-singleton-junction-epenthesis` | An epenthesis rule inserts a segment between a stem-final and a stem-initial segment across the compound junction. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `featchange` | `edge-cases/spelling-coverage-compound-singleton-junction-featchange` | A feature-change rule rewrites a stem-final segment before a stem-initial segment across the compound junction. | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |
| `final-change` | `edge-cases/spelling-coverage-compound-singleton-junction-final-change` | A one-node feature change applies only at a word-final anchor, in the same stratum as the compounding rules. | `a`→`m`, `p`→`n`, `s`→`o`, `t`→`q` |
| `metathesis` | `edge-cases/spelling-coverage-compound-singleton-junction-metathesis` | A metathesis rule swaps a stem-final `p` and a stem-initial `t` across a compound junction with no written boundary. | `a`→`r`, `p`→`v`, `s`→`w`, `t`→`x` |
| `root-stratum-final-change` | `edge-cases/spelling-coverage-compound-singleton-junction-root-stratum-final-change` | a word-final one-node feature change in the root stratum, with the compounding rules and lexical entries in a later stratum. | `a`→`z`, `p`→`à`, `s`→`á`, `t`→`â` |

Two words are shared: `+` and `++` were negative controls in both `final-change` and `root-stratum-final-change`, with no analysis and the same label, and spell the same input in the merged grammar, where inputs must be unique. Each is kept once, noted for both cells. Every other former word is kept.

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-4). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `deletion`: former README of `spelling-coverage-compound-singleton-junction-deletion`

##### spelling-coverage-compound-singleton-junction-deletion

A deletion rule removes a stem-final segment before a stem-initial segment across a compound junction that writes a boundary. C# deletes through the junction (`p` is accepted as the compound `Z+Y`).

Synthetic roots, two compounding rules `cr1` and `cr2`, and a prefix `PRE` (the last grammar of the group has no compounding rule). The word list is the words C# HermitCrab accepts over the grammar's symbols, with a few rejected controls where a row says so; each row is what C# returns.

Source: sillsdev/PanGloss pull request 376. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadRewriteRule` writes the phonological rule.

##### Cell `epenthesis`: former README of `spelling-coverage-compound-singleton-junction-epenthesis`

##### spelling-coverage-compound-singleton-junction-epenthesis

An epenthesis rule inserts a segment between a stem-final and a stem-initial segment across the compound junction. C# accepts `tap` and `ta+p` as `Z+Y`.

Synthetic roots, two compounding rules `cr1` and `cr2`, and a prefix `PRE` (the last grammar of the group has no compounding rule). The word list is the words C# HermitCrab accepts over the grammar's symbols, with a few rejected controls where a row says so; each row is what C# returns.

Source: sillsdev/PanGloss pull request 376. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadRewriteRule` writes the phonological rule.

##### Cell `featchange`: former README of `spelling-coverage-compound-singleton-junction-featchange`

##### spelling-coverage-compound-singleton-junction-featchange

A feature-change rule rewrites a stem-final segment before a stem-initial segment across the compound junction. C# accepts the rewritten compound (`sp`, `s+p`, `ssp` as `Z+Y`).

Synthetic roots, two compounding rules `cr1` and `cr2`, and a prefix `PRE` (the last grammar of the group has no compounding rule). The word list is the words C# HermitCrab accepts over the grammar's symbols, with a few rejected controls where a row says so; each row is what C# returns.

Source: sillsdev/PanGloss pull request 376. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadRewriteRule` writes the phonological rule.

##### Cell `final-change`: former README of `spelling-coverage-compound-singleton-junction-final-change`

##### spelling-coverage-compound-singleton-junction-final-change

A one-node feature change applies only at a word-final anchor, in the same stratum as the compounding rules.

Synthetic roots, two compounding rules `cr1` and `cr2`, and a prefix `PRE` (the last grammar of the group has no compounding rule). The word list is the words C# HermitCrab accepts over the grammar's symbols, with a few rejected controls where a row says so; each row is what C# returns.

Source: sillsdev/PanGloss pull request 376. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadRewriteRule` writes the phonological rule.

##### Cell `metathesis`: former README of `spelling-coverage-compound-singleton-junction-metathesis`

##### spelling-coverage-compound-singleton-junction-metathesis

A metathesis rule swaps a stem-final `p` and a stem-initial `t` across a compound junction with no written boundary. C# accepts `tp` as `Z+Y` through the swap.

Synthetic roots, two compounding rules `cr1` and `cr2`, and a prefix `PRE` (the last grammar of the group has no compounding rule). The word list is the words C# HermitCrab accepts over the grammar's symbols, with a few rejected controls where a row says so; each row is what C# returns.

C# at Machine e63b8863 returns four analyses for `tp` (`Z+Y|tp`) and six for `stp` (`PRE+Z+Y|stp`) through the metathesis; `pt` and `spt` are rejected controls, for which C# finds no analysis.

Source: sillsdev/PanGloss pull request 376. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadMetathesisRule` writes the metathesis rule.

##### Cell `root-stratum-final-change`: former README of `spelling-coverage-compound-singleton-junction-root-stratum-final-change`

##### spelling-coverage-compound-singleton-junction-root-stratum-final-change

A one-node feature change that applies only at a word-final anchor, but the rule belongs to the root stratum and the compounding rules to a later stratum, with lexical entries in both. The compound junction is a word edge for the inner stratum's rule.

Synthetic roots, two compounding rules `cr1` and `cr2`, and a prefix `PRE` (the last grammar of the group has no compounding rule). The word list is the words C# HermitCrab accepts over the grammar's symbols, with a few rejected controls where a row says so; each row is what C# returns.

Source: sillsdev/PanGloss pull request 376. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadRewriteRule` writes the phonological rule.
- `CreateStrata` writes the strata.
