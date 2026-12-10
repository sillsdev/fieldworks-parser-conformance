# boundary-first-in-narrowing-lhs-strrep

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds 3 cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`. Cell `mid` was folded in under fpc#177.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `first-strrep` | `edge-cases/boundary-first-in-narrowing-lhs-strrep` | the same merge in a grammar with no phonological features. | unchanged |
| `leftover-strrep` | `edge-cases/boundary-leftover-in-narrowing-lhs-strrep` | a merge that absorbs a nasal and a boundary, with no phonological features. | `a`→`d`, `b`→`f`, `k`→`g`, `m`→`h`, `n`→`j`, `o`→`l`, `t`→`p` |
| `mid` | `edge-cases/boundary-mid-in-narrowing-lhs-strrep` | a boundary in the middle of a three-segment target and a two-segment output, `n + b -> n m`, with no phonological features (6 words) | `a`→`q`, `b`→`r`, `k`→`s`, `m`→`v`, `n`→`w`, `o`→`x`, `t`→`z` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-9). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

Replay of the fold: the six `mid` words, mapped by its letters and ids, return the reference's result unchanged (6 + 8 + 6 = 20 words in the grammar; `hc-conformance --include-pathological --propose` prints no patch on reference.commit). The grammar has no feature system, so the cells are told apart by letters alone.

## Folded from

### Cell `mid`: `edge-cases/boundary-mid-in-narrowing-lhs-strrep`

It had no README; this is the comment block at the head of its `words.yaml`. Ids and letters in it are the source ones; the cell table above translates them.

> Signatures transcribed verbatim from the C# founding oracle (hc-conformance self-check, --propose)
>
> built from sillsdev/machine 18cf242f (the integrate-conformance-framework head).
>
>
>
> Pins a narrowing rule with a morpheme boundary in the MIDDLE of a three-segment target and a
>
> TWO-segment output, in a grammar with NO phonological feature system (segments identified by their
>
> string representation alone). prPostNasal: n + b -> n m. "kanmo" is ambiguous between KAN+BO (rule
>
> applied, boundary absorbed) and KAN+MO (underlying m, boundary kept), and the founding oracle finds
>
> both. Sibling of boundary-first-in-narrowing-lhs-strrep (+ b -> m, same loss) and
>
> boundary-leftover-in-narrowing-lhs-strrep (n + b -> m, no loss): what matters is whether the
>
> boundary falls inside the first |output| positions of the target.
>
>
>
> An engine that merges each of the first |output| target segments into the corresponding surface
>
> node (sillsdev/machine PR #539) turns the surface "m" into a mandatory node with string set {m, +},
>
> which neither the suffix "b" nor the root "n" can consume, so KAN+BO is lost. RED on PR #539 head
>
> and on its no-dirty-marks variant alike.
>
