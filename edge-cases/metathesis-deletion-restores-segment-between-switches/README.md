# metathesis-deletion-restores-segment-between-switches

Two cells, one per direction of the metathesis rule: a metathesis across a prefix boundary, then a deletion whose analysis restores an optional segment between the switches (sillsdev/machine#649). Folded from `metathesis-deletion-restores-segment-between-switches` (cell `ltr`) and `metathesis-deletion-restores-segment-between-switches-rtl` (cell `rtl`) for fpc#147 (naming and twins, wave-2026-12-09-2). Cell `ltr` is the survivor and keeps its letters, ids and rule ids; cell `rtl` spells its segments with other letters and carries `_rtl` on its ids.

## Why one grammar (admission ladder rung 4)

`multipleApplicationOrder` is a property of the rule, not a Morpher setting, so the pair cannot be a `variants:` run. The rule is `rightToLeftIterative` in cell `rtl` and has no order (left to right) in cell `ltr`. Each cell owns its own letters, rule, prefix and roots, so the cells share no segment, feature value or rule. Folding saves one analysis build and keeps the twin as words, not a grammar (owner direction 2026-12-08).

## Cells

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `ltr` | metathesis-deletion-restores-segment-between-switches | the rule applies left to right (no order stated). | unchanged |
| `rtl` | metathesis-deletion-restores-segment-between-switches-rtl | the same rule with `multipleApplicationOrder="rightToLeftIterative"`. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |

## Interaction

None found. All 22 words of the two source fixtures replay in their cells with the same results under the cell map (reference e6b8651a, `--propose` prints no patch), and the behaviour labels of the sources are all carried over. The status.yaml rows moved with their words: a row of cell `rtl` names the word in the `rtl` letters and its `intended` in the `rtl` morpheme ids, and its reason starts with the cell and letter map.

## Detection (ADR 0008)

Every source word is kept (cell `ltr` and cell `rtl` word counts add up to the folded fixture's), so every word that fails on the bug (sillsdev/machine#649) still does, with the same status.yaml row; the label sets before and after are equal.
