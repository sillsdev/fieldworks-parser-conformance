# deletion-cells-template-triggers

A deleted trigger sound has to be restored between affix-template slots: a template suffix supplies the segment a rule looks for, a deletion rule then removes it, and only the rest of the word shows where it was (fpc#285, sillsdev/PanGloss#1556). All forms are invented.

## Admission (rung 4, grammar-wide)

The need is a whole grammar with templates and deletion rules, no infix, no reduplication and no `ModifyFromInput`, whose triggers (q, w, y, z) are in no root or prefix. A PanGloss speed filter acts only on such a grammar, so one added infix anywhere switches it off. `deletion-cells-affix` has `ModifyFromInput` rules and `deletion-cells-infix-compound` has infixes, so neither can take a cell; `partial-rule-deleted-material` pins a partial template under `DelReapps` 1. `git grep` of the issue ids and of a "deleted trigger" label finds no test case that carries them.

## Cells

Each cell has its own part of speech, so the cells do not mix. A and C share three rules; B has its own letters (e m y z). Cell D (a trigger deleted only after a vowel, both slots required) is not here yet; it needs a part of speech and rules of its own.

| Cell | Rules, in order | Template | Words |
|---|---|---|---|
| A (nouns) | `a -> i / _ q`; `k -> p / _ w`; `q`, `w` delete | two optional slots: GEN `q`, LOC `qta`, ILL `wa`, ESS `ti`; P1 `wu`, PL `i` | 30 |
| B | `e` deletes before `y`; `y`, `z` delete | two optional slots: ZE `ze`; YM `ym` | 11 |
| C (verbs) | cell A's rules | two required slots: PST `q`, NPST `i`, PRF `kiq`; 3SG `wu`, 3PL `ta`, IMP `q` | 13 |

Roots: `pa`, `pi`, `pak`, `tik` (A), `e`, `me` (B), `tu` (C).

A word's `signature` shape keeps the `+` boundaries, and a deleted segment that analysis restored shows as `?`. `pa`, `e` and `me` are controls whose trace still lists the deletion rules.

## Producibility

Suffixes are `+form` affix rules used only in template slots (`LoadFormAffixProcessAllomorph`, `LoadAffixTemplate`); a required slot is a slot that is not optional (`LoadAffixTemplate`); the rules are ordinary rewrite and deletion rules (`LoadRewriteRule`); `[q w]` and `[y z]` are segment classes. There is no witness. `xample-projector author` and `project` accept the grammar, and `verify-parity` refuses it because the engine of the installed FieldWorks (SIL.Machine 3.8.2.0) loses readings on nine words (`fieldworks-witness-refusals.tsv`); the reference gives the expected counts on the projected XML.

## Mutation

Each row is `hc-conformance --propose` at `reference.commit` with one change to the grammar. Words that change only in their `rules` list are left out.

| Change | Words whose answer changes | Controls that do not |
|---|---|---|
| drop `a -> i` | `pa`, `pi`, `pii`, `pai`, `pita`, `pau`, `piu`, `pitai`, `pata` | `pati`, `piti`, `tik` |
| drop `k -> p` | `paku`, `papa`, `papu`, `tiku`, `tipa`, `tipu`, `paka`, `pakau` | `pak`, `pakta` |
| keep `q`, `w` | every A and C word with a deleted `q` or `w`, for example `pi`, `pia`, `papa`, `tiku`, `tuu`, `tuki` | `pa`, `pai`, `pati`, `piti`, `tuita` |
| keep `e` before `y` | `em`, `m`, `mem`, `mm`, `eem` | `ee`, `mee` |
| keep `y`, `z` | `ee`, `em`, `m`, `mee`, `mem`, `mm`, and through analysis `piu`, `paku`, `tiku`, `tuu`, `tu`, `tukiu`, `tuki` | `pa`, `pi`, `tuta` |
| make cell C's slots optional | `tuu`, `tuta`, `tu`, `tui`, `tuki` | `tuiu`, `tuita`, `tukiu`, `tukita` |

## Interaction: cell B's rules decide what the reference finds in A and C

Every one of the 54 expected results is also what `tools/generation-truth` generates from the grammar. The reference finds all of them only because cell B's two deletion rules are listed after cell A's three. With `prDelE` and `prDelYZ` removed, or listed first, it loses readings of seven words that need two deleted segments at one place: `piu` (two of three), `paku`, `tiku`, `tuu`, `tu`, `tukiu` and `tuki` (all). Analysis undoes rules last first, so the optional segments that B's rules add are already there when A's deletion is undone. This is the reference's miss of two deletions at one site (sillsdev/machine#679), hidden here. Do not reorder the rules or split cell B out without expecting those rows to change; a cell D added after these rules changes the positions too.

Cell B's answers do not change with cell A's and C's rules removed.
