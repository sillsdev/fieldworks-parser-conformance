# deletion-cells-affix

Deletion unapplication: affixes and the star bound, folded from 14 cells for sillsdev/machine#670 (the deletion star and DelReapps). Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses and carries its cell name as a suffix on ids, so cells share no segment, feature or rule name. They are not fully independent in the reference: see Interaction. Words run at the default setting and at DelReapps 1, 2 and 3 (the variants).

## Why one grammar (admission ladder rung 4)

Rung 4 (a cell that cannot be a word of an existing grammar, merged with its siblings): each cell owns one deletion rule and its own letters, and a cell cannot be a word in another cell because the deletion rule of one would act on the roots of the next (interaction); the cells are kept apart in one grammar, one per area, so the grammar costs one analysis build and no more (cost). The 14 cells were split across three grammars by cost: DelReapps 1 analysis time grows with the number of deletion rules and stars in one grammar, so the star, haplology and cascade cells are kept from piling up in one.

## Cells

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `r6` | r-modify-bound | a suffix whose ModifyFromInput devoices dd to tt before the deleting t rule applies. | unchanged |
| `r1` | r-medial-runs | a t-run inside the root and a suffix t-run after it, sharing one deletion site; roots pa, pat, patt, pattt and the suffixes -ta, -tta, -ttta. | `a`→`b`, `i`→`f`, `p`→`g`, `t`→`h` |
| `r2` | r-prefix-medial | prefixes at-, att-, attt- whose t-run joins the root t-run at one site. | `a`→`j`, `i`→`l`, `p`→`m`, `t`→`n` |
| `r4` | r-three-slots | three one-t suffixes in three template slots, so a run of t crosses morpheme boundaries in slot order. | `a`→`o`, `i`→`q`, `p`→`r`, `t`→`v` |
| `r5` | r-class-choice | two same-form roots of different inflection classes, one taking the deleting suffix -ta and the other the non-deleting -a. | `a`→`w`, `i`→`x`, `p`→`z`, `t`→`à` |
| `bou5` | bound-one-star | Synthetic. t deletes after a. The suffix -ss has no segment that can become t, so one star per place suffices. | `a`→`á`, `d`→`â`, `p`→`ã`, `s`→`ä`, `t`→`å` |
| `bou6` | bound-two-stars | Synthetic. t deletes after a and a devoicing rule makes every consonant voiceless first, so the suffixes -t, -tt and -dd can claim stars. | `a`→`æ`, `d`→`ç`, `p`→`è`, `s`→`é`, `t`→`ê` |
| `hia7` | hiatus-root-and-affix | Synthetic hiatus resolution (sillsdev/machine#670, DelReapps 0 to 3). | `a`→`ë`, `e`→`ì`, `i`→`í`, `k`→`î` |
| `nex8` | next-to-optional-node | Synthetic. r0 deletes a between t and a vowel. taai -> tai -> ti. | `a`→`ï`, `i`→`ð`, `p`→`ñ`, `t`→`ò` |
| `pre9` | prefix-runs | Synthetic. Prefixes t-, tt-, ttt- whose t's delete before a or t (left to right, iterative); roots apa, tapa, kapa. | `a`→`ó`, `i`→`ô`, `k`→`õ`, `p`→`ö`, `t`→`ø` |
| `run10` | run-roots | Synthetic. delT deletes t after a or after another t (left to right, iterative), so a run of t's after a deletes completely: pa, pat, patt ... patttttt (0 to 6 t's) all surface as "pa". Roots KIT and nothing else keep their t: after i nothing deletes. | `a`→`ù`, `i`→`ú`, `k`→`û`, `p`→`ü`, `t`→`ý` |
| `suf11` | suffix-runs | Synthetic. Suffixes -t, -tt and -ttt (one optional slot) whose t's all delete after a or t; roots pa, pat, patt, ki. | `a`→`þ`, `i`→`ÿ`, `k`→`c`, `p`→`y`, `t`→`α` |
| `sta12` | star-feature-change-ltr | Synthetic. tt -> dd (two-target voicing, ltr) then d -> 0: pa, pad and patt all surface as "pa"; patd and pat surface as "pat". | `a`→`β`, `d`→`γ`, `p`→`δ`, `t`→`ε` |
| `sta13` | star-feature-change-rtl | Synthetic. tt -> dd (two-target voicing, rtl) then d -> 0: pa, pad and patt all surface as "pa"; patd and pat surface as "pat". | `a`→`ζ`, `d`→`η`, `p`→`θ`, `t`→`ι` |

Most cells have a control word (a root with no deleting segment, or a word that must not surface). No control word: `bou5`, `bou6`, `nex8`, `sta12`, `sta13`. Notes name the cell's own letters; map them with the table above.

## Interaction

The cells are not fully independent in the reference. At the default setting the standalone fixture `deletion-star-feature-change-ltr` (part 1) gives its word `pa` two readings (PAD, PA) and misses the generated PATT. Folded in as the cell `sta12`, the same word (`δβ` here) gets all three, and agrees with generation at every setting, so it has no status row and nothing in the suite pins the standalone miss. Removing another cell's deletion rule from the stratum list restores two readings, so a rule of another cell changes this word. A Machine issue is being filed for it; cite it here once it exists.

## Producibility

Every cell is something FieldWorks can write: phonological rules are `LoadRewriteRule` (HCLoader.cs:2052), affix rules are `LoadInflAffixProcessRule` (1383-1654), and `RealizationalRule` is not written (HCLoader.cs:1025-1027), so no cell uses one. Prefix and suffix cells are ordinary inflectional affix-process rules in template slots or outside them; the inflection-class cell uses the MPR gate on the input of the same loader (1015-1018).

## Mutation evidence

Dropping the cell's own phonological rules from the stratum list (`phonologicalRules`) must change the detecting words and leave the controls alone. The run is a full run at all four settings on the stack below.

| Cell | Rules dropped | Words that change (any setting) | Words that do not |
|---|---|---|---|
| `r6` | delT | pa | pi |
| `r1` | delT_r1 | gbb, gb, gfhb | gf |
| `r2` | delT_r2 | jmj | mj, ml |
| `r4` | delT_r4 | ro, rqv | rq |
| `r5` | delT_r5 | zww, zw | zxàw, zxw |
| `bou5` | delT_bou5 | ãá, ãáä, ãáää | none |
| `bou6` | devoice_bou6, delT_bou6 | èæ | none |
| `hia7` | delA_hia7, delE_hia7 | îí, îì | îíì |
| `nex8` | r0_nex8 | òð | none |
| `pre9` | delT_pre9 | óöó | õóöó |
| `run10` | delT_run10 | üù | ûúý |
| `suf11` | delT_suf11 | yþ, cÿα | cÿ |
| `sta12` | voicing_sta12, delD_sta12 | δβ, δβε | none |
| `sta13` | voicing_sta13, delD_sta13 | θζ, θζι | none |

## Cases by setting

Readings the reference gives versus the readings the grammar generates (`tools/generation-truth`), per setting. "Missing" is a generated reading the reference does not find; a word with missing 0 at every setting is a control that agrees. Readings are counted by derivation (route), as the rows are. No setting finds a reading the grammar does not generate.

| Word | Cell | Generated | Reference at DelReapps 0 | Missing at 0 / 1 / 2 / 3 |
|---|---|---|---|---|
| `pa` | r-modify-bound | 2 | 1 | 1 / 0 / 1 / 1 |
| `pi` | r-modify-bound | 1 | 1 | 0 / 0 / 0 / 0 |
| `gbb` | r-medial-runs | 12 | 1 | 11 / 6 / 7 / 7 |
| `gb` | r-medial-runs | 4 | 2 | 2 / 0 / 0 / 0 |
| `gfhb` | r-medial-runs | 3 | 2 | 1 / 0 / 0 / 0 |
| `gf` | r-medial-runs | 1 | 1 | 0 / 0 / 0 / 0 |
| `jmj` | r-prefix-medial | 5 | 3 | 2 / 0 / 1 / 1 |
| `mj` | r-prefix-medial | 1 | 1 | 0 / 0 / 0 / 0 |
| `ml` | r-prefix-medial | 1 | 1 | 0 / 0 / 0 / 0 |
| `ro` | r-three-slots | 16 | 5 | 11 / 1 / 5 / 5 |
| `rqv` | r-three-slots | 7 | 6 | 1 / 0 / 0 / 0 |
| `rq` | r-three-slots | 1 | 1 | 0 / 0 / 0 / 0 |
| `zww` | r-class-choice | 4 | 2 | 2 / 0 / 0 / 0 |
| `zw` | r-class-choice | 4 | 3 | 1 / 0 / 0 / 0 |
| `zxàw` | r-class-choice | 1 | 1 | 0 / 0 / 0 / 0 |
| `zxw` | r-class-choice | 1 | 1 | 0 / 0 / 0 / 0 |
| `ãá` | bound-one-star | 4 | 2 | 2 / 1 / 0 / 0 |
| `ãáä` | bound-one-star | 4 | 2 | 2 / 1 / 0 / 0 |
| `ãáää` | bound-one-star | 4 | 2 | 2 / 1 / 0 / 0 |
| `èæ` | bound-two-stars | 16 | 3 | 13 / 9 / 6 / 6 |
| `îí` | hiatus-root-and-affix | 3 | 3 | 0 / 0 / 0 / 0 |
| `îì` | hiatus-root-and-affix | 1 | 1 | 0 / 0 / 0 / 0 |
| `îíì` | hiatus-root-and-affix | 1 | 1 | 0 / 0 / 0 / 0 |
| `îëì` | hiatus-root-and-affix | 0 | 0 | 0 / 0 / 0 / 0 |
| `òð` | next-to-optional-node | 2 | 1 | 1 / 0 / 0 / 0 |
| `òïïð` | next-to-optional-node | 0 | 0 | 0 / 0 / 0 / 0 |
| `óöó` | prefix-runs | 8 | 3 | 5 / 1 / 3 / 3 |
| `õóöó` | prefix-runs | 1 | 1 | 0 / 0 / 0 / 0 |
| `øóöó` | prefix-runs | 0 | 0 | 0 / 0 / 0 / 0 |
| `üù` | run-roots | 7 | 2 | 5 / 3 / 0 / 0 |
| `ûúý` | run-roots | 1 | 1 | 0 / 0 / 0 / 0 |
| `üùý` | run-roots | 0 | 0 | 0 / 0 / 0 / 0 |
| `ûú` | run-roots | 0 | 0 | 0 / 0 / 0 / 0 |
| `yþ` | suffix-runs | 12 | 3 | 9 / 3 / 5 / 5 |
| `cÿα` | suffix-runs | 3 | 2 | 1 / 0 / 0 / 0 |
| `cÿ` | suffix-runs | 1 | 1 | 0 / 0 / 0 / 0 |
| `yþα` | suffix-runs | 0 | 0 | 0 / 0 / 0 / 0 |
| `cÿαα` | suffix-runs | 0 | 0 | 0 / 0 / 0 / 0 |
| `δβ` | star-feature-change-ltr | 3 | 3 | 0 / 0 / 0 / 0 |
| `δβε` | star-feature-change-ltr | 2 | 2 | 0 / 0 / 0 / 0 |
| `δβγγ` | star-feature-change-ltr | 0 | 0 | 0 / 0 / 0 / 0 |
| `θζ` | star-feature-change-rtl | 3 | 2 | 1 / 0 / 0 / 0 |
| `θζι` | star-feature-change-rtl | 2 | 2 | 0 / 0 / 0 / 0 |
| `θζηη` | star-feature-change-rtl | 0 | 0 | 0 / 0 / 0 / 0 |

## Oracle

Rows are observed from sillsdev/machine#670 head ac596464 merged onto e6b8651a (fpc reference after #620, #655, #660, #665), built with the conformance runner; the intended readings come from `tools/generation-truth` built against the same checkout.
