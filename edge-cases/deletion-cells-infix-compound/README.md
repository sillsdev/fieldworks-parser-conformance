# deletion-cells-infix-compound

Deletion unapplication: infixes, compounds and haplology, folded from 12 cells for sillsdev/machine#670 (the deletion star and DelReapps). Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses and carries its cell name as a suffix on ids, so cells share no segment, feature or rule name. Words run at the default setting and at DelReapps 1, 2 and 3 (the variants).

## Why one grammar (admission ladder rung 4)

Rung 4: the infix and compound cells each own a deletion rule and cannot be words of one another (interaction: a deleting t in one cell would act on the roots of the next). They are kept together because they run in about 20 s in all four settings; the haplology cell (an Arabic-shaped ta suffix) is in this grammar for cost, because with the star cells it takes 56 s at DelReapps 3.

## Cells

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `c1` | c-junction-run | a compound whose t-run on either side of the junction, or split across it, deletes before p or t. | unchanged |
| `c3` | c-junction-both-orders | two compounding rules, head first and non-head first, so every signature appears under each rule. | `a`→`d`, `e`→`f`, `i`→`g`, `k`→`h`, `p`→`j`, `t`→`l`, `u`→`m` |
| `c4` | c-junction-plus-suffix | a junction t-run plus a word-final suffix -t or -tt after the compound. | `a`→`n`, `e`→`o`, `i`→`q`, `k`→`r`, `p`→`s`, `t`→`v`, `u`→`w` |
| `c5` | c-linker-deleted | a suffixing linker t on the head that deletes before the non-head. | `a`→`x`, `e`→`z`, `i`→`à`, `k`→`á`, `p`→`â`, `t`→`ã`, `u`→`ä` |
| `i1` | i-final-run-right-of-site | an infix u with the word-final t-run to its right. | `a`→`å`, `e`→`æ`, `i`→`ç`, `k`→`è`, `p`→`é`, `t`→`ê`, `u`→`ë` |
| `i2` | i-infix-deleted-run | infixes -t, -tt and -ttt (one optional slot) that are deleted runs sharing a site with the root t-run. | `a`→`ì`, `i`→`í`, `p`→`î`, `t`→`ï`, `u`→`ð` |
| `i3` | i-infix-supplies-env | an infix u after p supplies the environment of the t that deletes (roots pta, ptta, pttta). | `a`→`ñ`, `i`→`ò`, `p`→`ó`, `t`→`ô`, `u`→`õ` |
| `i4` | i-deleted-env-segment | an infix u after t whose environment contains the segment that deletes (roots pata, patta, pattta). | `a`→`ö`, `e`→`ø`, `i`→`ù`, `k`→`ú`, `p`→`û`, `t`→`ü`, `u`→`ý` |
| `i5` | i-anchored-first-segment-deleted | an infix anchored after the first segment of tapa, and that segment (t) deletes before u. | `a`→`þ`, `i`→`ÿ`, `p`→`c`, `t`→`y`, `u`→`α` |
| `i6` | i-deleted-left-of-env | an infix u after k with the t-run to its left deleting (roots atka, attka, atttka). | `a`→`β`, `e`→`γ`, `i`→`δ`, `k`→`ε`, `p`→`ζ`, `t`→`η`, `u`→`θ` |
| `i7` | i-infix-supplies-env | an infix u inside a t-run (roots ptta, pttta, ptttta), so stars stand on both sides of the infix. | `a`→`ι`, `i`→`κ`, `p`→`λ`, `t`→`μ`, `u`→`ν` |
| `hap11` | haplology-multisegment | Arabic-shaped haplology (a ta suffix after a stem ending in ta collapses): ta -> 0 after ta, a two-segment target, so one optional copy per pass whatever the star (sillsdev/machine#670, DelReapps 0 to 3). | `a`→`ξ`, `b`→`ο`, `k`→`π`, `t`→`ρ` |

Most cells have a control word (a root with no deleting segment, or a word that must not surface). No control word: `c4`, `hap11`. Notes name the cell's own letters; map them with the table above.

## Producibility

Every cell is something FieldWorks can write: phonological rules are `LoadRewriteRule` (HCLoader.cs:2052), affix rules are `LoadInflAffixProcessRule` (1383-1654), and `RealizationalRule` is not written (HCLoader.cs:1025-1027), so no cell uses one. Infix cells use the infix branch of `LoadInflAffixProcessRule` (HCLoader.cs:1576-1594: left side any* or an anchor plus left environment, right side right environment plus any* or an anchor; valid-form check 575-577); infixes in an inflectional slot share the interfix branch. Compound cells use `LoadEndoCompoundingRule` and `LoadExoCompoundingRule` (1891-2050: Copy, Insert +, Copy, so `+` needs a BoundaryDefinition); the linker is a suffixing interfix affix rule (568-570, 1537, 1554) on the head only. The haplology cell is a suffix rule.

## Mutation evidence

Dropping the cell's own phonological rules from the stratum list (`phonologicalRules`) must change the detecting words and leave the controls alone. The run is a full run at all four settings on the stack below.

| Cell | Rules dropped | Words that change (any setting) | Words that do not |
|---|---|---|---|
| `c1` | delJ | papa | kike, ki |
| `c3` | delJ_c3 | jdjd | hghf |
| `c4` | delJ_c4, delF_c4 | snsn, rqro | none |
| `c5` | delJ_c5 | âxâx | áàáz |
| `i1` | delFin_i1 | éåë, éå | èç |
| `i2` | delT_i2 | îì, îìì | îí |
| `i3` | delT_i3 | óõñ, óôñ | óò |
| `i4` | delT_i4 | ûöýö, ûöüö | úù |
| `i5` | delT_i5 | αþcþ | yþcþ, cÿ |
| `i6` | delT_i6 | βεθβ, βεβ | εδ |
| `i7` | delT_i7 | λμνι, λμι | λκ |
| `hap11` | haplology_hap11 | οξρξ | none |

## Cases by setting

Readings the reference gives versus the readings the grammar generates (`tools/generation-truth`), per setting. "Missing" is a generated reading the reference does not find; a word with missing 0 at every setting is a control that agrees. Readings are counted by derivation (route), as the rows are. No setting finds a reading the grammar does not generate.

| Word | Cell | Generated | Reference at DelReapps 0 | Missing at 0 / 1 / 2 / 3 |
|---|---|---|---|---|
| `papa` | c-junction-run | 15 | 5 | 10 / 1 / 4 / 4 |
| `kike` | c-junction-run | 1 | 1 | 0 / 0 / 0 / 0 |
| `ki` | c-junction-run | 1 | 1 | 0 / 0 / 0 / 0 |
| `jdjd` | c-junction-both-orders | 30 | 10 | 20 / 2 / 8 / 8 |
| `hghf` | c-junction-both-orders | 2 | 2 | 0 / 0 / 0 / 0 |
| `snsn` | c-junction-plus-suffix | 48 | 21 | 27 / 0 / 4 / 4 |
| `rqro` | c-junction-plus-suffix | 3 | 3 | 0 / 0 / 0 / 0 |
| `âxâx` | c-linker-deleted | 8 | 6 | 2 / 0 / 0 / 0 |
| `áàáz` | c-linker-deleted | 1 | 1 | 0 / 0 / 0 / 0 |
| `éåë` | i-final-run-right-of-site | 4 | 2 | 2 / 1 / 0 / 0 |
| `éå` | i-final-run-right-of-site | 4 | 2 | 2 / 1 / 0 / 0 |
| `èç` | i-final-run-right-of-site | 1 | 1 | 0 / 0 / 0 / 0 |
| `îì` | i-infix-deleted-run | 12 | 3 | 9 / 3 / 5 / 5 |
| `îìì` | i-infix-deleted-run | 4 | 1 | 3 / 1 / 2 / 2 |
| `îí` | i-infix-deleted-run | 1 | 1 | 0 / 0 / 0 / 0 |
| `óõñ` | i-infix-supplies-env | 4 | 2 | 2 / 0 / 0 / 0 |
| `óôñ` | i-infix-supplies-env | 3 | 2 | 1 / 0 / 0 / 0 |
| `óò` | i-infix-supplies-env | 1 | 1 | 0 / 0 / 0 / 0 |
| `ûöýö` | i-deleted-env-segment | 3 | 1 | 2 / 0 / 0 / 0 |
| `ûöüö` | i-deleted-env-segment | 3 | 2 | 1 / 0 / 0 / 0 |
| `úù` | i-deleted-env-segment | 1 | 1 | 0 / 0 / 0 / 0 |
| `αþcþ` | i-anchored-first-segment-deleted | 1 | 1 | 0 / 0 / 0 / 0 |
| `yþcþ` | i-anchored-first-segment-deleted | 1 | 1 | 0 / 0 / 0 / 0 |
| `cÿ` | i-anchored-first-segment-deleted | 1 | 1 | 0 / 0 / 0 / 0 |
| `βεθβ` | i-deleted-left-of-env | 4 | 2 | 2 / 0 / 0 / 0 |
| `βεβ` | i-deleted-left-of-env | 4 | 2 | 2 / 0 / 0 / 0 |
| `εδ` | i-deleted-left-of-env | 1 | 1 | 0 / 0 / 0 / 0 |
| `λμνι` | i-infix-supplies-env | 3 | 2 | 1 / 0 / 0 / 0 |
| `λμι` | i-infix-supplies-env | 3 | 1 | 2 / 0 / 0 / 0 |
| `λκ` | i-infix-supplies-env | 1 | 1 | 0 / 0 / 0 / 0 |
| `οξρξ` | haplology-multisegment | 7 | 4 | 3 / 0 / 0 / 0 |
| `ρξ` | haplology-multisegment | 0 | 0 | 0 / 0 / 0 / 0 |

## Oracle

Rows are observed from sillsdev/machine#670 head ac596464 merged onto e6b8651a (fpc reference after #620, #655, #660, #665), built with the conformance runner; the intended readings come from `tools/generation-truth` built against the same checkout.
