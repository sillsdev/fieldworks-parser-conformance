# deletion-cells-required-slots

Readings that need a deleted segment restored, or a rewrite undone, beside an optional segment or an affix slot. A PanGloss engine or speed filter lost them or could lose them (fpc#293, sillsdev/PanGloss#1556). All forms are invented.

## Admission (rung 4, cost)

No word of these shapes was found in an existing test case. Added to `deletion-cells-template-triggers` with their own letters and rules, the cells that need two deleted triggers to meet made its default run pass 300 seconds (7 seconds before). They are together here instead, and a reference replay of this test case takes under 40 seconds.

## Filter note

This grammar mixes shapes on purpose, so a PanGloss speed filter that acts only on some grammars may switch itself off for all of it. A word here does not show that the filter keeps the reading.

## Cells

Each cell has its own part of speech. Rules, in order: `K -> j / _ j`; `s -> x / (j) _`; `X, Y -> 0 / [A I] _`; `o -> 0 / _ (o) j`; `E -> 0 / (j) _ [j V]`, right to left; `a -> 0 / _ y`; `j, b, O, y -> 0`.

| Cell | What it needs | Detector | Control |
|---|---|---|---|
| `deleted-inside` | two required suffixes each lose a segment, side by side between two vowels | `AA` | `A` |
| `deleted-at-end` | the same with both lost segments at the end of the word | `CI` | `C` |
| `two-slots` | two required suffixes, three deletions | `d`, `do` | `dooj` |
| `right-to-left` | the same with a right-to-left rule, two roots | `D` | `DEEj` |
| `changed-trigger` | a segment changes into the deleted trigger | `U` | `Uj` |
| `rewrite-bare-root` | a rewrite after an optional segment, no affix | `ex` | `es` |
| `delete-bare-root` | a deletion after an optional segment, no affix | `VV` | `VEV` |
| `class-rule-root` | a class rule deletes a root consonant and a suffix vowel | `T` | `OT` |
| `class-rule-vowels` | a class rule deletes a root vowel and a suffix vowel | `W` | `OW` |
| `class-rule-slot` | the same with another suffix | `M` | `OM` |
| `two-rules-bracket` | one rule deletes a suffix vowel and a later rule deletes both consonants around it (`+yay`) (fpc#324) | `k` | `kyay` |

## Expected results

At `DelReapps` 0 the reference misses `AA`, `CI`, `d`, `D`, `U`, `T`, `W`, `M` and the `K2+YAY|k+?` reading of `k`; `status.yaml` records each under sillsdev/machine#679. At `DelReapps` 1 (variant `del-reapps-one`) it gives every reading `tools/generation-truth` generates.

PanGloss 5984b7e73 misses `AA`, `CI`, `D` and `U`. The other detectors do not tell that build apart here. PanGloss cdc1413d7 misses `U` at both settings, although the reference finds it at `DelReapps` 1.

## Mutation

Each row drops or changes one rule (or ordering) in the grammar. The first was checked with the reference, the next five with PanGloss cdc1413d7 at `DelReapps` 1 on the words that build gets right (all but `U`), and the last three with `tools/generation-truth --roundtrip` at `DelReapps` 1.

| Dropped rule | Words whose answer changes |
|---|---|
| `K -> j` (reference) | `U` |
| `s -> x` | `ex`, `es` |
| delete `X`, `Y` | `AA`, `CI` |
| delete `o` | `d`, `do` |
| delete `E` | `D`, `VV`, `VEV` |
| delete `j`, `b`, `O` | `d`, `do`, `D`, `T`, `W`, `M` |
| `a -> 0 / _ y` (generation-truth roundtrip, `DelReapps` 1) | `k` (loses `K2+YAY|k+?`; `kyay` stays no parse) |
| remove `y` from `j, b, O, y -> 0` (generation-truth roundtrip, `DelReapps` 1) | `k` (loses `K2+YAY|k+?`; `kyay` stays no parse) |
| reverse `a -> 0 / _ y` and `j, b, O, y -> 0` (generation-truth roundtrip, `DelReapps` 1) | `k` (loses `K2+YAY|k+?`; `kyay` stays no parse) |

## Producibility

Suffixes are `+form` affix rules used only in template slots (`LoadFormAffixProcessAllomorph`, `LoadAffixTemplate`); a required slot is a slot that is not optional (`LoadAffixTemplate`); the rules are ordinary rewrite and deletion rules (`LoadRewriteRule`), with segment classes and an optional segment as an iteration context (`LoadPatternNode`). There is no witness: FieldWorks can write the grammar, but the older HermitCrab in FieldWorks 9.3.10 gives other counts on `AA`, `CI`, `d` and `ex` (`fieldworks-witness-refusals.tsv`).
