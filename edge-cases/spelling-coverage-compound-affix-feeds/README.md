# spelling-coverage-compound-affix-feeds

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds 18 cells: its own 4, and the 14 cells of `spelling-coverage-compound-allomorphs` (5), `-orders-pos` (3), `-multirule-affixes` (2), `-template-free-feeds` (3) and `-strata` (1), folded in (see "Folded from"). The former ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `affix-feeds` | `edge-cases/spelling-coverage-compound-affix-feeds` | one compound and a free prefix and a free suffix in one stratum. | unchanged |
| `affixes` | `edge-cases/spelling-coverage-compound-affixes` | A prefix and a suffix around a compound, with aliased roots and inserted segments; derivations place the affixes before, between and after the stems. | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l` |
| `prefix-feeds` | `edge-cases/spelling-coverage-compound-prefix-feeds` | a compound and a free prefix in one stratum. | `a`→`m`, `e`→`n`, `i`→`o`, `p`→`q`, `s`→`r`, `x`→`v`, `y`→`w`, `á`→`z` |
| `suffix-feeds` | `edge-cases/spelling-coverage-compound-suffix-feeds` | a compound and a free suffix in one stratum. | `a`→`à`, `e`→`â`, `i`→`ã`, `p`→`ä`, `s`→`å`, `x`→`æ`, `y`→`ç`, `á`→`è` |
| `al` | `edge-cases/spelling-coverage-compound-allomorphs` | 5 cells in one grammar, each with its own rules and words. `allomorphs`: one entry with two root allomorphs under ordinary head-then-non-head compounding; `alias-deleted`: the aliased segment loses one alias; words using it are an invalid shape in C# and the remaining aliases still spell every stem; `completed`: the aliased segment is given a complete feature bundle, so it no longer unifies with the vowels; C# rejects the compounds that depended on it; `repeated-root`: two-node self-compounds of one root are accepted and structural neighbors are rejected; `reversed-table`: the repeated-root compound with the character table's segment definitions declared in reverse order. | `a`→`ñ`, `b`→`ò`, `d`→`ó`, `e`→`ô`, `f`→`õ`, `g`→`ö`, `h`→`ø`, `i`→`ù`, `j`→`ú`, `k`→`û`, `m`→`ü`, `n`→`ý`, `o`→`þ`, `p`→`ÿ`, `q`→`c`, `r`→`t`, `s`→`u`, `v`→`α`, `w`→`β`, `x`→`γ`, `y`→`δ`, `z`→`ε`, `à`→`ζ`, `á`→`η`, `â`→`θ`, `ã`→`ι`, `ä`→`κ`, `å`→`λ`, `æ`→`μ`, `ç`→`ν`, `è`→`ξ`, `é`→`ο`, `ê`→`π`, `ë`→`ρ`, `ì`→`σ`, `í`→`τ`, `î`→`υ`, `ï`→`φ`, `ð`→`χ`, `l`→`ψ` |
| `op` | `edge-cases/spelling-coverage-compound-orders-pos` | 3 cells in one grammar, each with its own rules and words. `pos`: two endocompounding rules, one head-first and one non-head-first, restricted by head and non-head part of speech; `orders`: two endocompounding rules, one head-first and one non-head-first, both stems licensed by the same MPR feature, plus a third entry outside the licence; `asymmetric`: two endocompounding rules, one head-first and one non-head-first, whose head and non-head MPR licences differ. C# accepts only the head-first order here. | `a`→`ω`, `b`→`а`, `d`→`б`, `e`→`в`, `f`→`г`, `g`→`д`, `h`→`е`, `i`→`ж`, `j`→`з`, `k`→`и`, `l`→`й`, `m`→`к`, `n`→`л`, `o`→`м`, `p`→`н`, `q`→`о`, `r`→`п`, `s`→`р`, `v`→`с`, `w`→`т`, `x`→`у`, `y`→`ф`, `z`→`х`, `á`→`ц` |
| `mr` | `edge-cases/spelling-coverage-compound-multirule-affixes` | 2 cells in one grammar, each with its own rules and words. `affixes`: two compounding rules, a free prefix and a free suffix; `multirule`: two compounding rules that each write a `+` boundary, one head-first and one non-head-first, with both orders in the same stratum. | `a`→`ч`, `b`→`ш`, `d`→`щ`, `e`→`ā`, `f`→`ă`, `g`→`ą`, `h`→`ć`, `i`→`ĉ`, `j`→`ċ`, `k`→`č`, `l`→`ď`, `p`→`đ`, `s`→`ē`, `x`→`ĕ`, `y`→`ė`, `á`→`ę` |
| `tf` | `edge-cases/spelling-coverage-compound-template-free-feeds` | 3 cells in one grammar, each with its own rules and words. `free-feeds`: a compound with a free suffix in the stratum and a prefix and suffix that exist only in an affix template; `template`: an affix template with a prefix slot and a suffix slot around a compound; template-less words are rejected; `feeds`: a compound whose affixes come only from the slots of an affix template. | `a`→`ě`, `b`→`ĝ`, `d`→`ğ`, `e`→`ġ`, `f`→`ģ`, `g`→`ĥ`, `h`→`ħ`, `i`→`ĩ`, `j`→`ī`, `k`→`ĭ`, `l`→`į`, `m`→`ĳ`, `n`→`ĵ`, `o`→`ķ`, `p`→`ĺ`, `q`→`ļ`, `r`→`ľ`, `s`→`ŀ`, `v`→`ł`, `w`→`ń`, `x`→`ņ`, `y`→`ň`, `z`→`ŋ`, `á`→`ō` |
| `st` | `edge-cases/spelling-coverage-compound-strata` | The compounding rule and a prefix in the first stratum and a suffix in a second stratum sharing the same character table. | `a`→`ŏ`, `e`→`ő`, `i`→`œ`, `p`→`ŕ`, `s`→`ŗ`, `x`→`ř`, `y`→`ś`, `á`→`ŝ` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-8). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

## Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

### Cell `affix-feeds`: former README of `spelling-coverage-compound-affix-feeds`

### spelling-coverage-compound-affix-feeds

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. A compound and both a prefix and a suffix rule in one stratum: the compound `cr1` joins head and non-head with nothing inserted, `PRE` writes `s` before a verb and `SUF` writes `i` after one, all in one unordered stratum.

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### Cell `affixes`: former README of `spelling-coverage-compound-affixes`

### spelling-coverage-compound-affixes

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

A prefix and a suffix around a compound, with aliased roots and inserted segments; derivations place the affixes before, between and after the stems.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### Cell `prefix-feeds`: former README of `spelling-coverage-compound-prefix-feeds`

### spelling-coverage-compound-prefix-feeds

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. One compound `cr1` and one free prefix `PRE` (writes `s` before a verb) in an unordered stratum. The rows show where C# lets the prefix apply relative to the compounding.

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

### Cell `suffix-feeds`: former README of `spelling-coverage-compound-suffix-feeds`

### spelling-coverage-compound-suffix-feeds

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. One compound `cr1` and one free suffix `SUF` (writes `i` after a verb) in an unordered stratum. The rows show where C# lets the suffix apply relative to the compounding.

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `spelling-coverage-compound-allomorphs` (cell `al`)

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 5 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `allomorphs` | `edge-cases/spelling-coverage-compound-allomorphs` | One entry with two root allomorphs under ordinary head-then-non-head compounding. | unchanged |
| `alias-deleted` | `edge-cases/spelling-coverage-compound-alias-deleted` | The aliased segment loses one alias; words using it are an invalid shape in C# and the remaining aliases still spell every stem. | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l` |
| `completed` | `edge-cases/spelling-coverage-compound-completed` | The aliased segment is given a complete feature bundle, so it no longer unifies with the vowels; C# rejects the compounds that depended on it. | `a`→`m`, `e`→`n`, `i`→`o`, `p`→`q`, `s`→`r`, `x`→`v`, `y`→`w`, `á`→`z` |
| `repeated-root` | `edge-cases/spelling-coverage-compound-repeated-root` | Two-node self-compounds of one root are accepted and structural neighbors are rejected. | `a`→`à`, `e`→`â`, `i`→`ã`, `p`→`ä`, `s`→`å`, `x`→`æ`, `y`→`ç`, `á`→`è` |
| `reversed-table` | `edge-cases/spelling-coverage-compound-reversed-table` | The repeated-root compound with the character table's segment definitions declared in reverse order. | `a`→`é`, `e`→`ê`, `i`→`ë`, `p`→`ì`, `s`→`í`, `x`→`î`, `y`→`ï`, `á`→`ð` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `allomorphs`: former README of `spelling-coverage-compound-allomorphs`

##### spelling-coverage-compound-allomorphs

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

One entry with two root allomorphs under ordinary head-then-non-head compounding. Reusing one allomorph and mixing both are both accepted; the aliases of the aliased segment spell each stem.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.

##### Cell `alias-deleted`: former README of `spelling-coverage-compound-alias-deleted`

##### spelling-coverage-compound-alias-deleted

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

The aliased segment loses one alias; words using it are an invalid shape in C# and the remaining aliases still spell every stem.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.

##### Cell `completed`: former README of `spelling-coverage-compound-completed`

##### spelling-coverage-compound-completed

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

The aliased segment is given a complete feature bundle, so it no longer unifies with the vowels; C# rejects the compounds that depended on it.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.

##### Cell `repeated-root`: former README of `spelling-coverage-compound-repeated-root`

##### Repeated-root compound spelling control

Two-node self-compounds of one root are accepted and structural neighbors are rejected.

Synthetic forms. Source: sillsdev/PanGloss pull request 350. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.

##### Cell `reversed-table`: former README of `spelling-coverage-compound-reversed-table`

##### spelling-coverage-compound-reversed-table

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

The repeated-root compound with the character table's segment definitions declared in reverse order.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.

### `spelling-coverage-compound-orders-pos` (cell `op`)

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 3 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `pos` | `edge-cases/spelling-coverage-compound-orders-pos` | Two endocompounding rules, one head-first and one non-head-first, restricted by head and non-head part of speech. | unchanged |
| `orders` | `edge-cases/spelling-coverage-compound-orders` | Two endocompounding rules, one head-first and one non-head-first, both stems licensed by the same MPR feature, plus a third entry outside the licence. | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l` |
| `asymmetric` | `edge-cases/spelling-coverage-compound-orders-asymmetric` | Two endocompounding rules, one head-first and one non-head-first, whose head and non-head MPR licences differ. C# accepts only the head-first order here. | `a`→`m`, `e`→`n`, `i`→`o`, `p`→`q`, `s`→`r`, `x`→`v`, `y`→`w`, `á`→`z` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-10). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `pos`: former README of `spelling-coverage-compound-orders-pos`

##### spelling-coverage-compound-orders-pos

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

Two endocompounding rules, one head-first and one non-head-first, restricted by head and non-head part of speech.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.

##### Cell `orders`: former README of `spelling-coverage-compound-orders`

##### spelling-coverage-compound-orders

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

Two endocompounding rules, `cr1` with the head first and `cr2` with the non-head first, both stems licensed by the same MPR feature, plus a third entry outside the licence. C# accepts both stem orders for the licensed pair and rejects every word containing the unlicensed entry.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadLanguage` (181-205) builds the MPR feature groups, with `LoadInflClassMprFeature` writing the inflection classes; here `exceptionFeatures` holds m1, m2; compounding production restrictions come from `exceptionFeatures` and a compound's output MPR feature from `inflClasses`.

##### Cell `asymmetric`: former README of `spelling-coverage-compound-orders-asymmetric`

##### spelling-coverage-compound-orders-asymmetric

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

Two endocompounding rules, one head-first and one non-head-first, whose head and non-head MPR licences differ. C# accepts only the head-first order here.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadLanguage` (181-205) builds the MPR feature groups, with `LoadInflClassMprFeature` writing the inflection classes; here `exceptionFeatures` holds m1, m2; compounding production restrictions come from `exceptionFeatures` and a compound's output MPR feature from `inflClasses`.

### `spelling-coverage-compound-multirule-affixes` (cell `mr`)

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. Each cell has its own boundary definition: the boundary character of every cell after the first is mapped like a letter (the map column), because two cells cannot share a boundary spelling that appears in signatures. A character the cell tests (a quote, a combining mark, a Thai mark) is never mapped.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `affixes` | `edge-cases/spelling-coverage-compound-multirule-affixes` | two compounding rules, a free prefix and a free suffix. | unchanged |
| `multirule` | `edge-cases/spelling-coverage-compound-multirule` | Two compounding rules that each write a `+` boundary, one head-first and one non-head-first, with both orders in the same stratum. | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l`, `+`→`~` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `affixes`: former README of `spelling-coverage-compound-multirule-affixes`

##### spelling-coverage-compound-multirule-affixes

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. The two compounding rules of `multirule` (head-first `cr1` and non-head-first `cr2`) together with the free prefix `PRE` (writes `s`) and suffix `SUF` (writes `i`).

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.

##### Cell `multirule`: former README of `spelling-coverage-compound-multirule`

##### spelling-coverage-compound-multirule

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. Two compounding rules in one stratum: `cr1` joins head then non-head with a null boundary insertion (`^0`), `cr2` joins non-head then head. The stem cap is the default of two.

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 2 rules here are separate endocompounds (unique names), each with the `+` boundary between the stems, the output the loader writes (1952-1961).

### `spelling-coverage-compound-template-free-feeds` (cell `tf`)

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 3 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `free-feeds` | `edge-cases/spelling-coverage-compound-template-free-feeds` | a compound with a free suffix in the stratum and a prefix and suffix that exist only in an affix template. | unchanged |
| `template` | `edge-cases/spelling-coverage-compound-template` | An affix template with a prefix slot and a suffix slot around a compound; template-less words are rejected. | `a`→`b`, `e`→`d`, `i`→`f`, `p`→`g`, `s`→`h`, `x`→`j`, `y`→`k`, `á`→`l` |
| `feeds` | `edge-cases/spelling-coverage-compound-template-feeds` | a compound whose affixes come only from the slots of an affix template. | `a`→`m`, `e`→`n`, `i`→`o`, `p`→`q`, `s`→`r`, `x`→`v`, `y`→`w`, `á`→`z` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `free-feeds`: former README of `spelling-coverage-compound-template-free-feeds`

##### spelling-coverage-compound-template-free-feeds

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. The `template-feeds` grammar plus a free suffix `DSUF` (writes `e`) listed in the stratum beside the compound. The rows show how C# combines the free suffix, the compounding and the template affixes.

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

##### Cell `template`: former README of `spelling-coverage-compound-template`

##### spelling-coverage-compound-template

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

An affix template with a prefix slot and a suffix slot around a compound; template-less words are rejected.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

##### Cell `feeds`: former README of `spelling-coverage-compound-template-feeds`

##### spelling-coverage-compound-template-feeds

Synthetic grammar with two verb roots `x` and `y`, aliased vowels and no phonological rules. One compound `cr1` listed in the stratum, and a prefix `TPRE` and suffix `TSUF` reachable only through the slots of one affix template for verbs. The rows show how C# lets the template affixes combine with the compounding.

Every word over the grammar's symbols up to the length shown in `words.yaml` is listed, with the analyses C# HermitCrab returns for it (an empty list means no analysis), so the rows pin which spellings parse and how many analyses each gets.

Source: sillsdev/PanGloss pull request 355. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `LoadAffixTemplate` writes the affix template and its slots.

### `spelling-coverage-compound-strata` (cell `st`)

A compounding grammar over partial-feature segments and aliases, so the character table has no single spelling per segment. The words are the strings over the grammar's symbols; the rows are what C# HermitCrab accepts as compounds. The set pins which spellings, orders and boundaries count as a route.

The compounding rule and a prefix in the first stratum and a suffix in a second stratum sharing the same character table.

Source: sillsdev/PanGloss pull request 354. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings (aliases included).
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadEndoCompoundingRule` writes each compounding rule as one subrule, so the 1 rule here is an endocompound joining the stems with no `+` between them. The loader writes a `+` there (see "What producible does not cover" in docs/fieldworks-cannot-say.md), so the boundary is left out of this grammar.
- `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadFormAffixProcessAllomorph` write the affix rules and their allomorphs.
- `CreateStrata` writes the strata.

### Former producibility notes

The `fieldworks_producible_notes` of the absorbed test cases, which the merged `words.yaml` cannot carry (it keeps one string, the survivor's).

- `spelling-coverage-compound-allomorphs`: Fully specified literal segments with partial-feature aliases and ordinary non-recursive compounding or affix rules; no fwdata round-trip witness is claimed. | Literal stem, partial feature definition and ordinary non-recursive compounding rule; no fwdata round-trip witness is claimed. | Fully specified literal segments with partial-feature aliases and ordinary non-recursive compounding or affix rules; no fwdata round-trip witness is claimed.
- `spelling-coverage-compound-orders-pos`: Fully specified literal segments with partial-feature aliases and ordinary non-recursive compounding or affix rules; no fwdata round-trip witness is claimed.
- `spelling-coverage-compound-multirule-affixes`: Fully specified literal segments with partial-feature aliases and ordinary non-recursive compounding or affix rules; no fwdata round-trip witness is claimed.
- `spelling-coverage-compound-template-free-feeds`: Fully specified literal segments with partial-feature aliases and ordinary non-recursive compounding or affix rules; no fwdata round-trip witness is claimed.
- `spelling-coverage-compound-strata`: Fully specified literal segments with partial-feature aliases and ordinary non-recursive compounding or affix rules; no fwdata round-trip witness is claimed.
