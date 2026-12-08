# deletion-cells-cascade

Deletion unapplication: cascades and stars that need copies, folded from 5 cells for sillsdev/machine#670 (the deletion star and DelReapps). Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses and carries its cell name as a suffix on ids, so cells share no segment, feature or rule name. They are not fully independent in the reference: see Interaction. Words run at the default setting and at DelReapps 1, 2 and 3 (the variants).

## Why one grammar (admission ladder rung 4)

Rung 4: each cell owns its deletion rules and letters, so no cell can be a word in another (interaction). The cascade, trailing-star, metathesis and copy-needing cells cost the most at DelReapps 1 and 3 (the cost); they are kept out of the affix grammar, where they ran past 60 s.

## Cells

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `cas0` | cascaded-blowup | Synthetic. Three one-segment deletions at one site, between b's: a (iterative), u (simultaneous), i (iterative). Analysis restores a, u and i in every order at the gap, which master's optional-node stacking grew to a 1,024-segment shape at DelReapps 2. | unchanged |
| `lar1` | lardil-final-cascade | Lardil (Hale 1973; Klokeid 1976) (sillsdev/machine#670, DelReapps 0 to 3). | `a`→`f`, `i`→`g`, `k`→`h`, `m`→`j`, `n`→`l`, `p`→`o`, `r`→`q`, `t`→`v`, `u`→`w`, `y`→`x` |
| `tra2` | trailing-star | Synthetic. delT deletes t after i and, in its second subrule, t anywhere, so iptt surfaces as ip; the deleted t's stand at the end of the word. | `a`→`z`, `i`→`à`, `p`→`á`, `t`→`â` |
| `sta3` | star-metathesis | Synthetic. Swapping two consonants, then d -> 0: padd surfaces as pa; both switch groups of the swap take the one d star. | `a`→`ã`, `d`→`ä`, `p`→`å`, `t`→`æ` |
| `env4` | env-needs-copy | Synthetic. delI deletes i before a consonant and i (simultaneous): aitiki surfaces as atki. The i before t has its environment only after the i before k is restored. | `a`→`ç`, `i`→`è`, `k`→`é`, `p`→`ê`, `t`→`ë` |

Most cells have a control word (a root with no deleting segment, or a word that must not surface). No control word: `lar1`, `env4`. Notes name the cell's own letters; map them with the table above.

## Interaction

The cells are not fully independent in the reference. At the default setting the standalone fixture for the cell `tra2` (a trailing star, part 1) missed the generated reading IPTT of its word `ip`. Folded in, the same word (`àá` here) finds it and agrees with generation at every setting, so it has no status row and nothing in the suite pins the standalone miss. A rule of another cell changes it (the same cause as `sta12` in `deletion-cells-affix`). A Machine issue is being filed; cite it here once it exists.

## Producibility

Every cell is something FieldWorks can write: phonological rules are `LoadRewriteRule` (HCLoader.cs:2052), affix rules are `LoadInflAffixProcessRule` (1383-1654), and `RealizationalRule` is not written (HCLoader.cs:1025-1027), so no cell uses one. The metathesis cell is a `MetathesisRule`; the multi-subrule deletion cells are rewrite rules with several subrules, both written by the same loader.

## Mutation evidence

Dropping the cell's own phonological rules from the stratum list (`phonologicalRules`) must change the detecting words and leave the controls alone. The run is a full run at all four settings on the stack below.

| Cell | Rules dropped | Words that change (any setting) | Words that do not |
|---|---|---|---|
| `cas0` | rule1, rule2, rule3 | bb | sa |
| `lar1` | apocope_lar1, clusterReduction_lar1, nonApical_lar1, glottal_lar1 | xwhfq, jwqhwlg, jw?hwjw | none |
| `tra2` | delT_tra2 | àá | àz |
| `sta3` | swap_sta3, delD_sta3 | åã | åãæ |
| `env4` | delI_env4 | çëéè | none |

## Cases by setting

Readings the reference gives versus the readings the grammar generates (`tools/generation-truth`), per setting. "Missing" is a generated reading the reference does not find; a word with missing 0 at every setting is a control that agrees. Readings are counted by derivation (route), as the rows are. No setting finds a reading the grammar does not generate.

| Word | Cell | Generated | Reference at DelReapps 0 | Missing at 0 / 1 / 2 / 3 |
|---|---|---|---|---|
| `bb` | cascaded-blowup | 4 | 4 | 0 / 0 / 0 / 0 |
| `sa` | cascaded-blowup | 1 | 1 | 0 / 0 / 0 / 0 |
| `xwhfq` | lardil-final-cascade | 1 | 1 | 0 / 0 / 0 / 0 |
| `jwqhwlg` | lardil-final-cascade | 1 | 1 | 0 / 0 / 0 / 0 |
| `jw?hwjw` | lardil-final-cascade | 1 | 1 | 0 / 0 / 0 / 0 |
| `xwhfqof` | lardil-final-cascade | 0 | 0 | 0 / 0 / 0 / 0 |
| `àá` | trailing-star | 1 | 1 | 0 / 0 / 0 / 0 |
| `àáââ` | trailing-star | 0 | 0 | 0 / 0 / 0 / 0 |
| `àz` | trailing-star | 1 | 1 | 0 / 0 / 0 / 0 |
| `åã` | star-metathesis | 1 | 0 | 1 / 0 / 0 / 0 |
| `åãæ` | star-metathesis | 1 | 1 | 0 / 0 / 0 / 0 |
| `çëéè` | env-needs-copy | 2 | 1 | 1 / 0 / 0 / 0 |
| `çèëèéè` | env-needs-copy | 0 | 0 | 0 / 0 / 0 / 0 |

## Oracle

Rows are observed from sillsdev/machine#670 head ac596464 merged onto e6b8651a (fpc reference after #620, #655, #660, #665), built with the conformance runner; the intended readings come from `tools/generation-truth` built against the same checkout.
