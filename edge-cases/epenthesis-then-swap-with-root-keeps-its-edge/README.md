# epenthesis-then-swap-with-root-keeps-its-edge

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds both as cells, beside cell `skip` added later, so it keeps the id of its first member; the other member's id is in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `with-root` | `edge-cases/epenthesis-then-swap-with-root-keeps-its-edge` | the same chain with the metathesis swapping the inserted segment with the root's first segment. | unchanged |
| `before-suffix` | `edge-cases/epenthesis-then-swap-keeps-its-edge-before-suffix` | an epenthesis between a prefix and a root, then a metathesis that swaps the prefix segment with the inserted one, before a suffix. | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `skip` | fpc#299 | a swap that skips its own last match after an insertion (sillsdev/machine#650). | own letters `i`, `m` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

## Cell `skip`: the swap skips its own last match (fpc#299, sillsdev/machine#650)

Admission: rung 3. Letters `i`, `m`; roots `m` and `mmm`. `pe_skip` is `0 -> i / _ m`, right to left, then `pm_skip` swaps `i m` to `m i`, left to right (`HCLoader.LoadRewriteRule`, `LoadMetathesisRule`).

| Word | Role | Reference | `intended` |
|---|---|---|---|
| `mi` | control: root `m` becomes `im`, then `mi` | `R0_skip` | |
| `mimimi` | detector: root `mmm` becomes `imimim`, then `mimimi` | no parse | `R2_skip` |
| `mimiim` | the wrong form: the last `i m` is not swapped | `R2_skip` | no parse |

`intended` comes from applying the rules by hand, not from generation: `tools/generation-truth` runs the reference's synthesis and gives the wrong form.

Mutation: drop `pe_skip` from the stratum and spell root `m` as `im` and root `mmm` as `imimim`. In the reference (hc-conformance at f444ec0d) `mi` keeps its parse and `mimimi` gains `R2_skip`. PanGloss 0.50.0 reads both words before and after, since it already gives `mimimi` the right answer.
