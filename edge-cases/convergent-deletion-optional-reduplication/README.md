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

This test case holds 3 cells in one grammar. Cell `redup` (the survivor) keeps its letters, ids and rule ids. Cell `alpha` came from `edge-cases/convergent-alpha-assimilation-homophonous` (folded under fpc#177; its id is in `docs/renames.tsv`). Cell `sites` came from the fpc branch `fix-626-deletion-prune` (`edge-cases/deletion-prune-optional-sites`, never on `main`), so it adds no `docs/renames.tsv` row. It spells its segments with letters `redup` does not use and carries `_sites` on its grammar, morpheme and rule ids; the shared symbolic feature `cell` gives every segment and feature class its cell's value. Each word's `note` of `sites` starts with `[cell sites]`; the notes spell letters as the source did, and the header of `words.yaml` names the map.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `redup` | `edge-cases/convergent-deletion-optional-reduplication` | an h-deletion undone before CV reduplication: optional segments inside and between the copies (sillsdev/machine#653) | unchanged |
| `sites` | fpc branch `fix-626-deletion-prune` | that pruning redundant deletion matches (sillsdev/machine PR 655) loses no reading when an optional trigger node sits beside the gap (sillsdev/PanGloss#874 (PR #875)): root `kaniia` for `kana` needs the gaps on both sides of an optional X | `X`→`H`, `a`→`d`, `b`→`f`, `i`→`g`, `k`→`j`, `n`→`l`, `p`→`m`, `t`→`o` |
| `alpha` | `edge-cases/convergent-alpha-assimilation-homophonous` (folded under fpc#177) | nasal place assimilation written with one feature variable, a nasal-final prefix `an-` and four homophonous suffixes: undoing the rule leaves an underspecified nasal whose variable is unresolved, and `an-` is retried on that shape once per suffix; a skip of the re-match must key on the feature lanes and the unresolved variables (sillsdev/machine#653) | `a`→`b`, `i`→`q`, `k`→`r`, `m`→`v`, `n`→`w`, `p`→`x`, `t`→`z`, `ŋ`→`à` |

Rules of `sites`: `prDelB` (`b -> 0 / C _ C`), `prSimP` (simultaneous, `p -> 0 / V _` and `/ C _`), `prDelI` (`i -> 0 / n _ V`, two i's in a row both delete) and `prTrig` (`X -> 0`, last), with suffixes `sufX` (`Xi`) and `sufB` (`btik`). All lexemes are synthetic; the rows are the reference's (`hc-conformance --propose` at `reference.commit`). The key word is `kana` (here `jdld`): the grammar generates it from roots `kaniia` and `kania`, and the reference finds only `kania`, so it carries a `reference-defect` row (sillsdev/machine#679). `kantaitik` and `kanbta` are `expect_fail` controls.

Why this survivor and not a `deletion-cells-*` test case: those grammars carry `variants:` over the machine#670 `DelReapps` setting, which the reference skips (16 skipped runs) and this default-setting pin does not use, and a cell without variants cannot join them. `deletion-elsewhere-pair-root-recovery`, the machine PR 655 detector, was tried first: giving its feature-free grammar the `cell` feature alone made its own words `i` and `ia` return no parse on the reference, so it cannot take a cell.
