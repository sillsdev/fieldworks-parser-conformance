# underspecified-phoneme-cells-bundles

A phonology that is complete but underspecified in two other ways: several phonemes share one feature bundle, and one phoneme is a multigraph. One grammar of two cells (fpc#24): each cell has its own letters, part of speech, ids (`_<cell>`) and a shared symbolic feature `cell` on every segment, so no feature class of one cell accepts a segment of the other. Scope: a complete phonology, not bad data ([ADR 0010](../../docs/adr/0010-bad-data-cases.md)). The grammar has no featureless phoneme; those are in [underspecified-phoneme-cells-featureless](../underspecified-phoneme-cells-featureless/README.md).

## Cells

| Cell | Source | What it pins | Letters |
|---|---|---|---|
| `identical` | PanGloss staged cases 06 and 11 | `m`, `s`, `x` share the bundle `voc -`; `u`, `a` are `voc +`; Roots `muma` (`R1`), `mum` (`R2`), `mux` (`R3`). `mum` and `mux` each read as both `R2` and `R3`: the two roots are homophones to the engine (3 words). | unchanged |
| `multigraph` | PanGloss staged case 09 | Segments `c`, `h` and the multigraph `ch`, each with its own `id` value; prefix `c`; roots `chwdj` (`R1`) and `hwdj` (`R2`). `chwdj` reads only as `R1`: the engine matches the longest segment, so `c`+`hwdj` is lost. `cchwdj` reads as the prefix and `R1` (3 words). | `c h ch` unchanged, `u`→`w`, `m`→`d`, `a`→`j` |

## What the reference does

Rows are what C# HermitCrab returned from `hc-conformance --propose` at `reference.commit` (f7103601), read against the rules; they equal the C# 3.8.2.0 counts PanGloss staged (`mum` 2, `mux` 2, `chuma` 1). The signature shape of a segment is the set of letters whose feature structures unify with it, written in brackets: `[msx]` is `m`, `s` and `x`. `tools/generation-truth` (built against f7103601) lists `R2` and `R3` for the same shape `mum`, so the reference agrees with generation and no row is a `reference-defect`. For `chwdj` generation lists two readings (`R1`, and the prefix on `R2`) because it prints a surface string and not a segmentation; the reference's analysis segments the word with the longest match, a defined behaviour of the character table, so the cell pins that and not generation.

Detection (ADR 0008), each by mutation, measured with `--propose` on a copy of the grammar:

| Cell | Detecting word | Control | Mutation | Result |
|---|---|---|---|---|
| `identical` | `mum`, `mux` | `muma` | give `m`, `s`, `x` each its own value of one feature | `mum` and `mux` go from 2 parses to 1 each |
| `multigraph` | `chwdj` | `hwdj` | remove segment `ch` | `chwdj` goes from 1 parse to 2 (`R1`, and the prefix on `R2`) |

Words are invented. Producibility is a claim read from the loader (no witness): `LoadCharacterDefinitionTable` writes the phonemes, their feature values and their spellings (a multigraph is a phoneme with a two-letter spelling), and `LoadAffixProcessAllomorphs` the prefix. The staged suffix words (`mums`, `muxs`) are left out: HCLoader writes a lone suffix's environment only on its right, so a left-environment suffix over a class is not producible.
