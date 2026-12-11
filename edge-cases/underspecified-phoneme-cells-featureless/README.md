# underspecified-phoneme-cells-featureless

A phonology that is complete but gives one phoneme no feature values. HCLoader writes a phoneme whose project entry has no features with an empty feature structure (`LoadCharacterDefinitionTable`, FieldWorks origin/main adaaa51dc4 line 2725), and a feature class names no such phoneme. One grammar of two cells (fpc#24): each cell has its own letters, part of speech, ids (`_<cell>`) and a shared symbolic feature `cell` on every segment except the featureless one, so no feature class of one cell accepts a segment of the other. Scope: this is a complete phonology, not bad data; undefined letters are in the `bad-data-*` cases ([ADR 0010](../../docs/adr/0010-bad-data-cases.md)).

The grammar is a separate test case from [underspecified-phoneme-cells-bundles](../underspecified-phoneme-cells-bundles/README.md) because a featureless segment unifies with every segment of the table: in a grammar with the other cells every signature shape of a root that holds one spells the other cells' letters (measured: one grammar of all four cells gave `[msxuanzqoektgiych(ch)wdj]` for it), and an edit to another cell's alphabet would move it. Neither cell has a suffix: HCLoader writes a lone suffix's environment only on its right, so a left-environment suffix over a class is not producible, and the class test is the rewrite rule of `rulemembership`. The suite caps a family at two grammars.

## Cells

| Cell | Source | What it pins | Letters |
|---|---|---|---|
| `featureless` | PanGloss staged case 07 | `q` has no features; `n`, `z` are `voc -`, `o`, `e` are `voc +`. Roots `none` (`R1`), `non` (`R2`), `noq` (`R3`). A word that ends in `n` or `q` reads as both roots `non` and `noq`, because the featureless `q` unifies with `n` (3 words). | `m`→`n`, `s`→`z`, `x`→`q`, `u`→`o`, `a`→`e` |
| `rulemembership` | PanGloss staged case 12 | Obligatory `k` to `t` after the class `V` = `[voc +]` (`k` is `nas +`, `t` is `nas -`), featureless `g`. Roots `kiky` (`R1`), `gkiky` (`R2`), `giky` (`R3`). `kity` reads as `R1` and also as `R3`, whose featureless `g` unifies with `k`; the unrewritten `kiky` has no parse; a `k` after the featureless `g` is not rewritten (6 words). | `m`→`k`, `p`→`t`, `x`→`g`, `u`→`i`, `a`→`y` |

## What the reference does

Rows are what C# HermitCrab returned from `hc-conformance --propose` at `reference.commit` (f7103601), read against the rules; the C# 3.8.2.0 counts PanGloss staged (`none` 1, `non` 2, `noq` 2, `kity` 2, `gkity` 1) are the same; the staged suffix words (`mums`, `muxs`) are left out for the producibility reason above. The signature shape of a segment is the set of letters whose feature structures unify with it, written in brackets: `[nzqg]` is every letter that unifies with `n`'s `voc -` bundle plus the two featureless letters. `non` and `noq` have the same two rows because `R2` (`non`) and `R3` (`noq`) generate the same shape, which `tools/generation-truth` (built against f7103601) lists for both roots with the same shapes the reference's analysis returns; the reference therefore agrees with generation and no row is a `reference-defect`.

Detection (ADR 0008), each by mutation, measured with `--propose` on a copy of the grammar:

| Cell | Detecting word | Control | Mutation | Result |
|---|---|---|---|---|
| `featureless` | `non`, `noq` | `none` | give `n`, `z`, `q` each its own value of one feature | `non` and `noq` go from 2 parses to 1 each |
| `rulemembership` | `kity` | `gkity` | give `g` the features `voc -`, `nas -` | `kity` goes from 2 parses to 1 |

The reference loader (`XmlLanguageLoader`) conflates the two featureless letters `q` and `g`, because it gives a featureless segment an empty feature structure, and FieldWorks keeps them distinct, because HCLoader gives it `fs = null` and `CharacterDefinitionTable.Add` writes its spelling (`StrRep`); the rows above are the reference's, and `status.yaml` holds the FieldWorks readings for `non`, `noq`, `kity` and `gkity` (sillsdev/machine#687).

Words are invented. Producibility is a claim read from the loader (no witness): `LoadCharacterDefinitionTable` writes the phonemes and their feature values, `TryLoadNaturalClass` the feature classes, `LoadRewriteRule` the rule and its environment.
