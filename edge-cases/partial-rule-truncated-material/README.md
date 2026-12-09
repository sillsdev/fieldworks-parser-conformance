# partial-rule-truncated-material

Test cases of one family folded into one grammar of 3 cells; this test case keeps the id of its first member and the other members' ids are in `docs/renames.tsv`. Cell `truncated` (the former words.yaml header): partial rule pk adds the suffix ko; the ordinary truncation rule tr replaces the final o of its input with a. The truncation consumes the partial rule's last segment, so the partial material is not visible in the surface form. The final template T1 closes the word.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `truncated` | `edge-cases/partial-rule-truncated-material` | [XAmple] a partial suffix whose last segment an ordinary truncation rule replaces, under a final template. | unchanged |
| `infixed` | `edge-cases/partial-rule-infixed-material` | [XAmple] partial affix rules whose material an ordinary infix splits, under a final template. | `a`→`f`, `b`→`h`, `d`→`j`, `e`→`v`, `g`→`à`, `i`→`á`, `k`→`â`, `l`→`ã`, `n`→`ä`, `o`→`å`, `p`→`æ`, `q`→`ç`, `r`→`è`, `s`→`é`, `t`→`ê`, `u`→`ë`, `w`→`ì`, `x`→`í`, `y`→`î`, `z`→`ï` |
| `wrapped` | `edge-cases/partial-rule-wrapped-material` | [XAmple] partial affix rules whose material ordinary affixes and a reduplication wrap or copy, under a final template. | `a`→`ð`, `b`→`ñ`, `d`→`ò`, `e`→`ó`, `g`→`ô`, `i`→`õ`, `k`→`ö`, `l`→`ø`, `m`→`ù`, `n`→`ú`, `o`→`û`, `p`→`ü`, `q`→`ý`, `r`→`þ`, `s`→`ÿ`, `t`→`c`, `u`→`α`, `w`→`β`, `x`→`γ`, `y`→`δ`, `z`→`ε` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-12-10-2).

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `partial-rule-infixed-material` (cell `infixed`)

No README. [XAmple] partial affix rules whose material an ordinary infix splits, under a final template.

The former `words.yaml` header: Partial rules pk (suffix ko) and pc (prefix ka) apply to the stem, and the ordinary infix ix (x before the last segment) then splits the partial material. The final template T1 closes the word.

### `partial-rule-wrapped-material` (cell `wrapped`)

No README. [XAmple] partial affix rules whose material ordinary affixes and a reduplication wrap or copy, under a final template.

The former `words.yaml` header: Partial rules pk (suffix ko) and pc (prefix ka) apply to the stem, then ordinary prefixes and suffixes (n, m) and a reduplication (rd) wrap or copy the partial material before the final template T1 (suffix t) closes the word. A prune of final templates that looked only at the last rule applied would lose these words.
