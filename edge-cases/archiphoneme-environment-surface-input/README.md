# archiphoneme-environment-surface-input

Pins how an allomorph environment reads a segment an archiphoneme rule filled in: the labial left environment of a root holds only where the filled segment is labial. Five further cells pin environments that can match nothing, and a rule that widens two vowels of one word. A last cell pins a harmony rule over a vowel the rule's feature was never set on.

## Cells

This test case holds 9 cells in one grammar. The first two were folded under fpc#177 and are in the table below; the next six are under Environment cells; the ninth is under Unfilled variable cell. The survivor keeps its id; the other id is in `docs/renames.tsv`. Cell `base` (the survivor) keeps its letters, ids and rule ids; the absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar declares a shared symbolic feature `cell` with one symbol for each of the first two cells and one, `cell_environment`, shared by the other six, and every segment and feature class carries its cell's value, because an unspecified feature matches anything.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `base` | `edge-cases/archiphoneme-environment-surface-input` | an archiphoneme N filled by place assimilation, then a labial left environment (sillsdev/machine#648 review) | unchanged |
| `multisymbol` | `edge-cases/multisymbol-environment-containment` | a rule rewrites N as the natural class {m n}; the output's place is labial and coronal, so a root needing a labial segment on its left fails (containment, not overlap; sillsdev/PanGloss#634) | `N`→`H`, `a`→`b`, `k`→`d`, `m`→`f`, `n`→`g`, `p`→`h`, `t`→`j` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged. Detection: every source word and behaviour label is kept (3 + 3 words).

## Unfilled variable cell (sillsdev/machine#746)

Cell `unfilled-variable`: `prHarm` gives the suffix vowel `O` of `FO` the backness of the vowel before it (an alpha variable). `O` has no backness of its own. The reference unifies the rule's output into the segment with the variable still unfilled, so the vowel stays unspecified: `BCADF[AE]`. `prLoan` (one vowel surfaces back) makes analysis leave backness open, and synthesis then accepts either vowel. All six words are reference defects in `status.yaml`; PanGloss gives the intended answers.

Admission (rung 3): this grammar already pins how a rule fills an underspecified segment, and every earlier word replays unchanged. Its letters `B C D F A E U O` are used by no other cell.

| Detector | Control |
|---|---|
| `BCADFE`, `BCEDFA`, `CBADFA` (vowel against harmony) | `BCADFA`, `BCEDFE` (vowel with harmony), `CBADFE` (`prLoan` applies after `prHarm`) |

Mutation: giving `O` a backness value of its own (the control grammar the intended answers come from) turns `BCADFE`, `BCEDFA` and `CBADFA` into no parse and spells the other three vowels in full. Removing `prLoan` turns all but `BCADFA` and `BCEDFE` into no parse. Checked with the reference.

Producibility: an alpha variable in a rewrite rule is a feature constraint on its natural classes (`HCLoader.cs` `LoadRewriteRule`); a phoneme may leave a feature unset.

## Folded from

### Cell `multisymbol`: `edge-cases/multisymbol-environment-containment`

It had no README and no `fieldworks/` witness. Its words.yaml header said: inspired by archiphoneme-environment-surface-input; synthetic. Ids and letters in its words are the source ones; the cell table above translates them. Folded under fpc#177 and fpc#74 (2026-12-15 coverage review, slice 1: 0 unique engine lines or branches against the rest of the suite); the old id is in `docs/renames.tsv`. PanGloss's `csharp_port_rewrite.rs` names the old id only in a doc comment.

## Environment cells (fpc#293)

Five of these cells pin readings that a PanGloss build before cdc1413d7 lost or wrongly gave, beside an environment that can match nothing or a segment a rule widened. The sixth, `root-and-suffix`, needs a deletion to apply twice. Each cell has its own part of speech and rule ids, and its own letters except that `allomorph-required` and `allomorph-earlier` share `u` and `root-and-suffix` shares `z` and `prDelz_left` with `after-deletion`, and its words' notes start with `[cell <name>]`.

Admission (rung 3): no word of these shapes was found in an existing test case, and this grammar already pins how an environment reads a segment. A new grammar was not needed.

| Cell | Rule or environment | Detector | Control |
|---|---|---|---|
| `left-optional` | `prCE_left`: c becomes e after any run of e | `ses` | `s` |
| `after-deletion` | `prQO_left`: q becomes o after any run of o, beside `prDelz_left`, which deletes z | `ol` | `l` |
| `allomorph-required` | the only allomorph requires an optional u on its left | `rvr` | `rv` |
| `allomorph-earlier` | the first allomorph requires an optional u, so the second never applies | `wxw`, `wxy` | `wx` |
| `widened-vowels` | `prIK_widen`: a vowel class becomes K before any run of vowels and then X | `KKXK` | `I` |
| `root-and-suffix` | `prDelz_left` deletes the root z and the suffix z at one place | `i` | `zi` |

There is no cell for an excluded environment: FieldWorks never writes `ExcludedEnvironments` on a root allomorph.

### Mutation

Each row is one change to the grammar, checked with PanGloss 0.50.0 (cde13784), which agrees with the reference on the 17 words of the first seven cells.

| Change | Words whose answer changes |
|---|---|
| `prCE_left`: e run needs at least one | `ses` |
| `prQO_left`: o run needs at least one | `ol` |
| required allomorph: u not optional | `rvr` |
| earlier allomorph: u not optional | `wxw`, `wxy` |
| drop `prIK_widen` | `KKXK` |
| drop `prDelz_left` (`DelReapps` 1) | `i` |

Dropping `prDelz_left` changes only `i`: `ol` keeps its answer in a correct engine. Keep the rule for `ol` too: PanGloss before cdc1413d7 lost it only because the rule was there.

The last row is the variant `del-reapps-one`, checked with PanGloss cdc1413d7 instead. At `DelReapps` 0 the reference misses `i`; `status.yaml` records it under sillsdev/machine#679. PanGloss 5984b7e73 misses `i` at `DelReapps` 1. This cell needs a grammar with one deletion rule: beside others, that build finds the reading.

### Producibility

The rules are ordinary rewrite and deletion rules (`LoadRewriteRule`); a run of zero or more is an iteration context (`LoadPatternNode`); an optional segment in an allomorph environment is `(u)` (`LoadPatternNodes`), written as a required environment (`HCLoader.cs` 862-876). There is no witness for these cells.
