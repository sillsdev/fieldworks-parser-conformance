# deletion-optional-reduplication

An h-deletion rule undone before CV reduplication and four homophonous suffixes.

**Optimization risk.** Undoing the deletion puts an optional `h` before every consonant, so the reduplication
pattern `[C^1][V^1]` is matched on shapes with optional segments inside and between the copies. A skip must
compare the optional flags on shape nodes: two shapes that differ only in an optional mark are different.
`kahta` and `kakahta` stay rejected.

**Why it is producible.** The rule is an ordinary deletion (empty output) with a right environment; the
reduplication is the bracket pattern `LoadReduplicationPatterns` turns into two copies of the same input parts.

**Guards.** sillsdev/machine#653: analysis re-matches the same rule on the same shape once per parent path, and the
planned fix skips the re-match. This test case's rows must stay identical (same parses, same multiset) after that
optimization; a changed row is a failure of the optimization, not a reason to edit the row. The rows are C#
HermitCrab at machine `e63b8863` (hc-conformance self-check). All lexemes are invented.

## Cells

This test case holds 16 cells in one grammar. Cell `redup` (the survivor) keeps its letters, ids and rule ids. Cell `alpha` came from `edge-cases/convergent-alpha-assimilation-homophonous` (folded under fpc#177; its id is in `docs/renames.tsv`). Cell `sites` came from the fpc branch `fix-626-deletion-prune` (`edge-cases/deletion-prune-optional-sites`, never on `main`), so it adds no `docs/renames.tsv` row. It spells its segments with letters `redup` does not use and carries `_sites` on its grammar, morpheme and rule ids; the shared symbolic feature `cell` gives every segment and feature class its cell's value. The cells `tworule`, `xsub` and `xsub-open` do the same with their own suffix. Each word's `note` of `sites` starts with `[cell sites]`; the notes spell letters as the source did, and the header of `words.yaml` names the map.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `redup` | `edge-cases/convergent-deletion-optional-reduplication` | an h-deletion undone before CV reduplication: optional segments inside and between the copies (sillsdev/machine#653) | unchanged |
| `sites` | fpc branch `fix-626-deletion-prune` | that pruning redundant deletion matches (sillsdev/machine PR 655) loses no reading when an optional trigger node sits beside the gap (sillsdev/PanGloss#874 (PR #875)): root `kaniia` for `kana` needs the gaps on both sides of an optional X | `X`→`H`, `a`→`d`, `b`→`f`, `i`→`g`, `k`→`j`, `n`→`l`, `p`→`m`, `t`→`o` |
| `alpha` | `edge-cases/convergent-alpha-assimilation-homophonous` (folded under fpc#177) | nasal place assimilation written with one feature variable, a nasal-final prefix `an-` and four homophonous suffixes: undoing the rule leaves an underspecified nasal whose variable is unresolved, and `an-` is retried on that shape once per suffix; a skip of the re-match must key on the feature lanes and the unresolved variables (sillsdev/machine#653) | `a`→`b`, `i`→`q`, `k`→`r`, `m`→`v`, `n`→`w`, `p`→`x`, `t`→`z`, `ŋ`→`à` |
| `tworule` | PanGloss probe `fixtures-1036/tworule` (sillsdev/PanGloss#1036; never on `main`) | control: two separate rules delete the same segment (a before k) at one place; the reference finds both roots of the word `pk` (paak and pak). PanGloss's first deletion star lost paak | `a`→`n`, `k`→`ã`, `p`→`ä` |
| `xsub` | PanGloss probe `fixtures-1036/xsub/grammar.xml` (sillsdev/PanGloss#1036; never on `main`) | one simultaneous rule with two subrules that each need the other's restored copy (a after p before a, a after a before k): root paak surfaces as `pk`, and the reference misses it at every DelReapps (sillsdev/machine#679) | `a`→`æ`, `k`→`é`, `p`→`ê` |
| `xsub-open` | PanGloss probe `fixtures-1036/xsub/grammar2.xml` (sillsdev/PanGloss#1036; never on `main`) | the same rule with the second subrule open on the left (a before k): root paak and root pak both surface as `pk`, and the reference misses paak at DelReapps 0 only (sillsdev/machine#679) | `a`→`ì`, `k`→`ï`, `p`→`ð` |
| `rd` | fpc#231, sillsdev/PanGloss#1248 | an enclitic in the Clitics stratum reduplicates a whole stem after two rules of the inner stratum changed or deleted its segments | new: `п`, `а`, `т`, `д`, `и` |
| `cmp` | fpc#231, sillsdev/PanGloss#1247 | a compound member whose only segment was deleted at a place the other member also lost one, on the head side and on the non-head side | new: `պ`, `ա`, `տ`, `ի` |
| `cmpn` | fpc#265, sillsdev/PanGloss#1247 | a compound whose first member ends at a deleted segment, where no root is spelled like what is left | new: `პ`, `ა`, `ტ`, `ი` |
| `cmpl` | fpc#265, sillsdev/PanGloss#1247 | control: a compound whose first member begins at a deleted segment (word-initial deletion) | new: `ፐ`, `አ`, `ተ`, `ኢ` |
| `inf` | fpc#231, sillsdev/PanGloss#1247 | an infix whose inserted segment and right part are both deleted at one place | new: `π`, `α`, `τ`, `ι` |
| `wedge` | fpc#286 | a whole-root copy read across a segment deleted at a word edge (own section below) | new: `ⲛ`, `ⲁ`, `ⲧ` |
| `copy` | fpc#286 | a suffix that copies its input around two unbounded runs of a deleted segment (own section below) | new: `ⴰ`, `ⵜ` |
| `pair` | sillsdev/PanGloss#1732 | suffix parts that re-read a restored segment and then take the next restored one (own section below) | new: `ⱅ`, `ⱂ`, `ⰽ` |
| `edge` | sillsdev/PanGloss#1588 | a split-stem doubling beside a right-to-left word-initial deletion (own section below) | new: `ᑎ`, `ᓂ`, `ᐊ` |
| `mrg` | sillsdev/PanGloss#1735 | morph order after a merge or expansion replaces a whole root and a proclitic then reduplicates (own section below) | new: `ᚨ`, `ᛞ`, `ᛖ`, `ᚷ` |

Rules of `sites`: `prDelB` (`b -> 0 / C _ C`), `prSimP` (simultaneous, `p -> 0 / V _` and `/ C _`), `prDelI` (`i -> 0 / n _ V`, two i's in a row both delete) and `prTrig` (`X -> 0`, last), with suffixes `sufX` (`Xi`) and `sufB` (`btik`). All lexemes are synthetic; the rows are the reference's (`hc-conformance --propose` at `reference.commit`). The key word is `kana` (here `jdld`): the grammar generates it from roots `kaniia` and `kania`, and the reference finds only `kania`, so it carries a `reference-defect` row (sillsdev/machine#679). `kantaitik` and `kanbta` are `expect_fail` controls.

The three cells from sillsdev/PanGloss#1036 (the deletion star) were trimmed to the segments their words use (a, k, p; the probes' unused e, i, t and two natural classes are dropped) and have no `docs/renames.tsv` row: their ids were never on `main`. Each has a detecting word `pk` (`äã`, `êé`, `ðï`) and a control `pak` (`änã`, `êæé`, `ðìï`) whose notes start with `[cell <name>]` and spell the letters as the source did. `xsub` and `xsub-open` carry `reference-defect` rows in `status.yaml` (sillsdev/machine#679) with `intended` from `tools/generation-truth` run on this grammar; `tworule` is a control with no row, kept so a consumer that loses the second of two same-site deletions fails. The probe `suftt` (suffix -tt after a deleting t) was not adopted: `deletion-cells-affix` cells `suf11` and `r1` already pin the suffix run.

Mutation (a run of `hc-conformance --propose` at `reference.commit` with the cell's phonological rules dropped from the stratum list; measured on the same cells before the `alpha` fold, which changed only their letters):

| Cell | Rules dropped | Words that change | Words that do not |
|---|---|---|---|
| `tworule` | delA1_tworule, delA2_tworule | `äã` (two readings to none), `änã` (PAAAK to PAK) | none of the cell |
| `xsub` | delX_xsub | `êæé` (PAAAK, PAK to PAK) | `êé` (no parse either way: the reference's miss) |
| `xsub-open` | delX_xsub-open | `ðï` (PAK to none), `ðìï` (PAAAK to PAK) | none of the cell |

The detecting word of `xsub` is a reference miss, so no mutation can flip it; its control `êæé` and the generation-truth round trip carry the detection.

This test case has no `variants:`, so the DelReapps 1 to 3 results of the new cells are recorded in the `reason` of their rows only. The host was chosen because `deletion-cells-*` carry `variants:` and are skipped at `reference.commit` (pending machine#670), so their new rows could not be replayed.

Why this survivor and not a `deletion-cells-*` test case: those grammars carry `variants:` over the machine#670 `DelReapps` setting, which the reference skips (16 skipped runs) and this default-setting pin does not use, and a cell without variants cannot join them. `deletion-elsewhere-pair-root-recovery`, the machine PR 655 detector, was tried first: giving its feature-free grammar the `cell` feature alone made its own words `i` and `ia` return no parse on the reference, so it cannot take a cell.

## Cell `rd`: a clitic that copies what an inner rule changed

Admission: rung 3. No test case had a clitic that copies, or a copy outside the stratum whose rules changed the stem (`git grep -l isCliticRule edge-cases/*/grammar.xml` finds three test cases, none with two `CopyFromInput` of one part). Every earlier word replays unchanged.

`voiceT_rd` (`т -> д / а _`) and then `delD_rd` (`д -> 0 / а _ #`) sit in `Morphology`; `redCl_rd` sits in `Clitics` and copies the whole stem twice. Roots `па`, `пат`, `пад`, `пата`, `пи`.

Producibility: an entry with an enclitic or proclitic form goes to the Clitics stratum (HCLoader.cs 283-306), its `MoStemMsa` builds a rule through `LoadCliticAffixProcessRule` (948, 1079-1093, which FieldWorks 9.3.14 marks `isCliticRule`), and an allomorph typed as a `[...]` form copies the whole stem twice (1194-1201 calls `LoadFormAffixProcessAllomorph`, whose `[...]` branch is 1498-1517). Phonological rules stay in the morphology stratum by default (`NotOnClitics`, 108 and 326-330).

| Word | Label | Reference |
|---|---|---|
| `падапада` | detecting: both copies hold the changed `д` | `PATA+RED` |
| `папа` | detecting: the copied stem lost `д`, or `т` voiced then lost | `PA+RED`, `PAD+RED`, `PAT+RED` |
| `пада` | control: no enclitic | `PATA` |
| `пипи` | control: enclitic, no rule touches the stem | `PI+RED` |

Mutation (`hc-conformance --propose` on the cell alone at `reference.commit`):

| Rules dropped | Words that change | Words that do not |
|---|---|---|
| `delD_rd` | `папа` (three readings to `PA+RED`) | `падапада`, `пада`, `пипи` |
| `voiceT_rd` | `падапада` and `пада` (to no parse), `папа` (loses `PAT+RED`) | `пипи` |
| `redCl_rd` | `падапада`, `папа`, `пипи` (to no parse) | `пада` |

The reference finds every generated reading (`tools/generation-truth --max-affixes 1 --max-roots 1 --roundtrip` on the cell alone: 10 readings, none missing), so the cell has no `status.yaml` row.

## Cell `wedge`: a whole-root copy across a segment deleted at a word edge (fpc#286)

Admission: rung 3. No word doubled a whole stem in the stratum whose rule deleted a segment at a word edge: cell `rd` copies in the Clitics stratum after its deletions have run, and cells `cmp`, `cmpn` and `cmpl` compound two roots. Every earlier word replays unchanged. Need: a consumer that checks the two copies against each other before restoring a deleted segment refuses `ⲁⲧⲁⲛⲁⲧⲁ` (sillsdev/PanGloss#1588).

`delNi_wedge` (`ⲛ -> 0 / # _`) and `delNf_wedge` (`ⲛ -> 0 / _ #`) follow the suffix `red_wedge`, which writes the stem, `+`, the stem. Roots `ⲛⲁⲧⲁ`, `ⲧⲁⲛ`, `ⲧⲁ`, `ⲛⲁⲛ`.

Producibility: the suffix is a `[...]` form, which `LoadFormAffixProcessAllomorph` writes as two copies of the stem around `+` with `redupMorphType` suffix (`HCLoader.cs` 1498-1517); the two deletions are `LoadRewriteRule` (2053).

Mutation (`hc-conformance --propose` at `reference.commit`, one rule dropped from its stratum list):

| Rule dropped | Words that change | Words that do not |
|---|---|---|
| `delNi_wedge` | `ⲁⲧⲁ`, `ⲁⲧⲁⲛⲁⲧⲁ`, `ⲁ`, `ⲁⲛⲛⲁ`, `ⲛⲁⲧⲁⲛⲁⲧⲁ` | `ⲧⲁⲧⲁ`, `ⲧⲁⲛⲧⲁ` |
| `delNf_wedge` | `ⲧⲁ`, `ⲧⲁⲛⲧⲁ`, `ⲁ`, `ⲁⲛⲛⲁ`, `ⲧⲁⲛⲧⲁⲛ` | `ⲁⲧⲁⲛⲁⲧⲁ`, `ⲧⲁⲧⲁ` |
| `red_wedge` | `ⲁⲧⲁⲛⲁⲧⲁ`, `ⲧⲁⲧⲁ`, `ⲧⲁⲛⲧⲁ`, `ⲁⲛⲛⲁ` | `ⲁⲧⲁ`, `ⲧⲁ`, `ⲁ` |

## Cell `copy`: an unbounded run that only re-reads a restored segment (fpc#286)

Admission: rung 3. No suffix here copied its input around two unbounded runs of a segment that a rule deletes. Every earlier word replays unchanged. Need: analysis restores a deleted `ⵜ` and the suffix pattern can read it over and over (sillsdev/PanGloss#1654).

`delT_copy` (`ⵜ -> 0 / [ⴰ ⵜ] _`) follows the suffix `aff_copy`, which takes the stem as X Y Z (Y and Z runs of `ⵜ`) and writes X X Y Z. Roots `ⵜ`, `ⵜⵜ`, `ⵜⵜⵜ`.

Producibility: the suffix is an affix process (`LoadAffixProcessAllomorph`, `HCLoader.cs`); the deletion is `LoadRewriteRule`.

| Word | Label | Reference | `intended` (status.yaml) |
|---|---|---|---|
| `ⵜ` | detecting | `TT`, `T` | adds `TTT`, `TTT+AFF` |
| `ⵜⵜ` | control | no parse | the same |

`tools/generation-truth --max-roots 1 --max-affixes 1` on this grammar gives exactly the `intended` readings, and its round trip finds all four at `DelReapps` 1, 2 and 3. The reference reads no word through `aff_copy` at the default run, so it is listed in `dead-rules-allowed.tsv`. A `DelReapps` 1 variant was not added: a replay of the whole case with it had not finished after 17 CPU minutes.

Mutation (`hc-conformance` at `reference.commit`, this grammar with only the two words, one rule dropped from its stratum list):

| Rule dropped | Setting | Words that change | Words that do not |
|---|---|---|---|
| `delT_copy` | default and `DelReapps` 1 | `ⵜ` (loses `TT`), `ⵜⵜ` (parses as `TT`) | none of the cell |
| `aff_copy` | default | none | `ⵜ`, `ⵜⵜ` |
| `aff_copy` | `DelReapps` 1 | `ⵜ` (four readings to three, `TTT+AFF` lost) | `ⵜⵜ` |

## Cells `cmp` and `inf`: parts that read one deletion site

Admission: rung 3. No word had two parts of one rule that both need the same deleted place: in `deletion-cells-infix-compound` cells `c1` and `c3` every compound member keeps a segment, and in `i2` and `i7` only one input part of the infix rule is all deleted. These cells are here rather than there because that case runs only on a build with sillsdev/machine#670.

`delT_cmp` and `delT_inf` delete `t` after `a` or `t` (`տ` after `ա` or `տ`, `τ` after `α` or `τ`). `cmp` has roots `pa`, `pat`, `t`, `pi` and two compounding rules, `cr1_cmp` (head first) and `cr2_cmp` (non-head first), so the one-segment root is a non-head under the first and a head under the second. `inf` has roots `pa`, `pat`, `patt`, `pi` and the infix `+t+` between `t` and `t`.

Producibility: compound rules are `LoadEndoCompoundingRule` (HCLoader.cs 1892-2051, Copy, Insert `+`, Copy). The infix is the infix branch of `LoadFormAffixProcessAllomorph` (1577-1601) with environment `t _ t`; the deletion rule is `LoadRewriteRule` (2053). A root of one consonant is a free stem form.

| Word | Label | Reference | `intended` (status.yaml) |
|---|---|---|---|
| `պա` | detecting | `PAT`, `PA+T` (twice), `PA` | adds `PAT+T` twice |
| `պի` | control | `PI` | the same |
| `πα` | detecting | `PAT`, `PA` | adds `PATT`, `PATT+INFT` |
| `πι` | control | `PI` | the same |

Mutation (`hc-conformance --propose` on each cell alone at `reference.commit`):

| Removed | Words that change | Words that do not |
|---|---|---|
| `delT_cmp` | `պա` (to `PA`) | `պի` |
| `cr1_cmp`, or `cr2_cmp` | `պա` (loses one `PA+T` route) | `պի` |
| `delT_inf` | `πα` (to `PA`) | `πι` |

Removing `infT_inf` moves no reference row, because the reference reads no infix here; it removes `PATT+INFT` from `intended`, and `infT_inf` is listed in `dead-rules-allowed.tsv` until the reference reads it.

The default setting restores one deleted segment at a place, so the readings that need two are `intended` only and grade an engine through the rows (sillsdev/machine#679).

## Cells `cmpn` and `cmpl`: a first member that ends or begins at a deleted segment

Admission: rung 3. In cell `cmp` a root `պա` is spelled like the part of `պատ` that is left, and no cell had a compound whose first member begins at a deleted segment. Every earlier word replays unchanged.

Each cell is a copy of `cmp` (both compounding rules, output joined by one `+`). `cmpn` has roots `პატ`, `ტ`, `პი`, and `delT_cmpn` deletes `ტ` after `ა` or `ტ`. `cmpl` has roots `ተአ`, `ፐ`, `ፐኢ`, and `delT_cmpl` deletes a word-initial `ተ`. The rules are `cr3_` and `cr4_` because `cr1_cmpn` and `cr2_cmpn` are already sequence ids of cell `cmp`.

Producibility: compound rules are `LoadEndoCompoundingRule` (HCLoader.cs 1892), each member one `AnyPlus()` part; the deletion rules, after a segment and word-initial, are `LoadRewriteRule` (2053).

| Word | Label | Reference | `intended` (status.yaml) |
|---|---|---|---|
| `პა` | detecting | `PAT` | adds `PAT+T` twice |
| `პაპი` | second detecting word: one restore is enough, so the reference itself reads the compound | `PAT+PI` twice | the same |
| `პი` | control | `PI` | the same |
| `አፐ` | detecting | `TA+P` twice | the same |
| `ፐኢ` | control | `PI` | the same |

Mutation (`hc-conformance --propose` on each cell alone at `reference.commit`):

| Removed | Words that change | Words that do not |
|---|---|---|
| `delT_cmpn` | `პა` and `პაპი` (to no parse) | `პი` |
| `cr3_cmpn`, or `cr4_cmpn` | `პაპი` (loses one route); `პა` loses one `PAT+T` route of `intended` | `პი`, and the reference row of `პა` |
| `delT_cmpl` | `አፐ` (to no parse) | `ፐኢ` |
| `cr3_cmpl`, or `cr4_cmpl` | `አፐ` (loses one route) | `ፐኢ` |

At `DelReapps` 1, 2 and 3 the reference gives exactly the `intended` readings of `პა` (run by hand on the cell alone). `tools/generation-truth --max-roots 2 --max-affixes 0` on each cell alone lists no other reading of these words.

## Cell `pair`: a part that re-reads one deleted segment and takes the next one

Admission: rung 3. Cell `copy` re-reads one segment deleted by one rule; no word had a stem part that reads a restored segment again and then a second, different restored segment. Every earlier word replays unchanged. Need: a consumer that keeps only the segment after the re-read loses the reading (sillsdev/PanGloss#1732).

`delT_pair` (`ⱅ -> 0 / ⱅ _`) and `delP_pair` (`ⱂ -> 0 / _ #`) follow two suffixes that take the stem as X Y Z and write X X Y Z: `affB_pair` with Y `ⱅ` and Z `ⱂ`, `affU_pair` with Y and Z runs of them. Roots `ⱅⱅⱂ` (`TTP`) and `ⰽⱅⱂ` (`KTP`).

Producibility: each suffix is an affix process with one input context per part, a run being an iteration context (`LoadAffixProcessAllomorph`, `HCLoader.cs` 1384-1489, and `LoadPatternNode`); it changes the category (`LoadDerivAffixProcessRule`, 975-993), so the two do not stack; the deletions are `LoadRewriteRule` (2052). A compound member with the parts `ⱅ+ ⱂ+` is not here: `LoadEndoCompoundingRule` gives each member one any-segment part.

| Word | Label | Reference | `intended` (status.yaml) |
|---|---|---|---|
| `ⱅ` | detecting | `TTP` | adds `AFFB+TTP`, `AFFU+TTP` |
| `ⰽⰽⱅ` | control: nothing is read twice | `AFFB+KTP`, `AFFU+KTP` | the same |

`tools/generation-truth --max-roots 1 --max-affixes 1` on the cell alone gives exactly the `intended` readings, and the reference gives them at `DelReapps` 1, 2 and 3. PanGloss 0.50.0, built before the fix, gives only `TTP` for `ⱅ`.

Mutation (`hc-conformance` at `reference.commit`, one rule dropped):

| Rule dropped | Words that change | Words that do not |
|---|---|---|
| `delT_pair` | `ⱅ` (to no parse) | `ⰽⰽⱅ` |
| `delP_pair` | `ⱅ`, `ⰽⰽⱅ` (to no parse) | none of the cell |
| `affB_pair`, or `affU_pair` | `ⰽⰽⱅ` (loses that suffix's reading) | `ⱅ` (the reference row) |

## Cell `edge`: a copy read only from a restored segment (sillsdev/PanGloss#1588)

Admission: rung 3 for two shapes no word had: a right-to-left deletion beside a doubling that splits the stem, and a word made only of segments the deletion can restore. Every earlier word replays unchanged. The issue's other shapes already have words: a word really doubled across a restored segment (`tptpa` in `edge-cases/syncope-redup-optional-vowel-lattice`, `ⲁⲧⲁⲛⲁⲧⲁ` in cell `wedge`) and a nullable copied part (`edge-cases/nullable-copy-partition-ltr` and `-rtl`).

These words are meant to catch a parser that refuses a real copy because it was read from a restored segment. That is reasoned from the shapes; no such parser was run. The fix for sillsdev/PanGloss#1588 saves work and changes no reading, so no word here detects the old wasted work, and PanGloss 0.50.0, built before the fix, reads them as the reference does.

`delN_edge` (`ᓂ -> 0 / # _` before `ᑎ ᐊ` or before `ᓂ`, right to left) follows `red3_edge`, which takes the stem as three segments and a rest, possibly empty, and writes all four twice. Roots `ᓂᑎᐊᐊ` (`NTAA`) and `ᓂᓂᓂ` (`NNN`).

Producibility: the suffix is an affix process with three one-segment contexts and a variable (`LoadAffixProcessAllomorph`, `HCLoader.cs` 1384-1489); the deletion is `LoadRewriteRule`, which writes right to left from the rule's direction (2064-2074).

| Word | Label | Reference |
|---|---|---|
| `ᑎᐊᐊᓂᑎᐊᐊ` | detecting: the first segment of the first copy is restored | `NTAA+RED` |
| `ᓂᓂᓂᓂᓂ` | detecting: a word of restorable segments only | `NNN+RED` |
| `ᑎᐊᐊ` | control: nothing is doubled | `NTAA` |

Mutation (`hc-conformance` at `reference.commit`, one rule dropped):

| Rule dropped | Words that change | Words that do not |
|---|---|---|
| `delN_edge` | all three (to no parse) | none of the cell |
| `red3_edge` | `ᑎᐊᐊᓂᑎᐊᐊ`, `ᓂᓂᓂᓂᓂ` (to no parse) | `ᑎᐊᐊ` |

## Cell `mrg`: morph order after a whole root is replaced (sillsdev/PanGloss#1735)

Admission: rung 3. No test case had a reduplication beside a rule that merges two segments into one or expands one into two. Every earlier word replays unchanged.

`merge_mrg` (`ᚨ ᚨ -> ᛞ / # _`) and `expand_mrg` (`ᛖ -> ᚷ ᚷ / # _`) sit in `Morphology`; `redPre_mrg`, a proclitic that copies the first segment (`X Y` to `X + X Y`), sits in `Clitics`. Roots `ᚨᚨ`, `ᚨᚨᚨ`, `ᛖ`.

The order comes from HermitCrab's handling of replaced nodes, not from how a linguist would write the word: when no segment of the root survives, the reference lists the root before the proclitic that stands before it. These rows record the reference; a consumer matches them.

Producibility: both rules are `LoadRewriteRule` (`HCLoader.cs` 2052); the proclitic is a `[C^1]` form, which `LoadFormAffixProcessAllomorph` writes without a reduplication hint (its proclitic branch), as a clitic rule (`LoadCliticAffixProcessRule`, 1079-1093).

| Word | Label | Reference |
|---|---|---|
| `ᛞᛞ` | detecting: merge | `AA+RED` |
| `ᚷᚷᚷ` | detecting: expansion | `E+RED` |
| `ᛞᛞᚨ` | control: one root segment survives | `RED+AAA` |

PanGloss 0.50.0, built before the fix, lists `RED` first for `ᛞᛞ` and `ᚷᚷᚷ`.

Mutation (`hc-conformance` at `reference.commit`, one rule dropped):

| Rule dropped | Words that change | Words that do not |
|---|---|---|
| `merge_mrg` | `ᛞᛞ`, `ᛞᛞᚨ` (to no parse) | `ᚷᚷᚷ` |
| `expand_mrg` | `ᚷᚷᚷ` (to no parse) | `ᛞᛞ`, `ᛞᛞᚨ` |
| `redPre_mrg` | all three (to no parse) | none of the cell |
