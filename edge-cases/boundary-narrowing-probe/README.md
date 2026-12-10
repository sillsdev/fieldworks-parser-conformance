# Boundary-initial narrowing probe

Four narrowing rules whose target holds a morpheme boundary, in a grammar with a phonological feature system, one cell each. Folded under fpc#177: the four test cases below had the same shape (one rule narrows a boundary and its neighbour, one root, one or four suffixes) and differed in the rule's target and the segment classes.

## Cells

This test case holds 4 cells in one grammar. The survivor keeps its id; the other 3 ids are in `docs/renames.tsv`. Cell `probe` (the survivor) keeps its letters, ids and rule ids; each absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar has a feature system, so a shared symbolic feature `cell` gives every segment and feature class its cell's value. The stem-any natural classes of the suffix rules (`ncAny*`) carry no feature: they are any-segment runs, which HCLoader reads as featureless (`HCLoader.cs:213-215`, `2348-2360`), and each cell's suffix rule is kept to its cell by the required part of speech (`posN`, `posN_first`, ...).

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `probe` | `edge-cases/boundary-narrowing-probe` | a post-nasal rewrite narrows the boundary-initial `+b` sequence to `m` (3 words) | unchanged |
| `first` | `edge-cases/boundary-first-in-narrowing-lhs` | a narrowing rule whose target starts with a boundary, `+ b -> m / [+nas] _`; `kanmo` is ambiguous between KAN+BO and KAN+MO (6 words) | `a`→`d`, `b`→`g`, `k`→`h`, `m`→`j`, `n`→`l`, `o`→`q`, `t`→`r` |
| `alphafirst` | `edge-cases/narrowing-boundary-first-alpha-lhs` | a boundary then a stop carrying an alpha voicing variable, `+ [stop alpha-voice] -> [fricative alpha-voice]` (4 words) | `a`→`s`, `b`→`w`, `f`→`x`, `p`→`z`, `v`→`à` |
| `alphaorder` | `edge-cases/narrowing-boundary-order-alpha-lhs` | a vowel, a boundary and a stop with the alpha variable, three nodes to two (4 words) | `a`→`á`, `b`→`â`, `f`→`ã`, `p`→`ä`, `v`→`å` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (3 + 6 + 4 + 4 = 17 words; `hc-conformance --include-pathological --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour label. No status.yaml row names any of the four.

The featureless twins (`edge-cases/boundary-first-in-narrowing-lhs-strrep`, which holds `boundary-mid-in-narrowing-lhs-strrep` as a cell) stay a separate grammar: the point of `first` is that a feature system gives segments no string identity, and the twin is where the same shape has none. A featureless cell cannot join a grammar that has a feature system (`cellmerge.py` refuses it).

## Folded from

### Cell `probe`: `edge-cases/boundary-narrowing-probe`

Its README before the fold.

A post-nasal rewrite narrows the boundary-initial `+b` sequence to `m`. This test case pins the positive surface `nmo`, the forbidden unnarrowed spelling `nbo`, and the bare root `n`. It exposed a junction-probe defect in [PanGloss issue #14](https://github.com/sillsdev/PanGloss/issues/14): the inserted `m` was discarded, and the ordinary suffix path missed `nmo` unless a fusion composite masked the defect.

The expected signatures were recorded by C# adapter replay at Machine commit `aab4c598`: `nmo` gives `KAN+BO|nmo`, `nbo` has no analysis, and `n` gives `KAN|n`. The same results were observed at Machine commit `c2454760`.

### Cell `first`: `edge-cases/boundary-first-in-narrowing-lhs`

It had no README; this is the comment block at the head of its `words.yaml`.

> Signatures transcribed verbatim from the C# founding oracle (hc-conformance self-check, --propose)
>
> built from sillsdev/machine 18cf242f (the integrate-conformance-framework head).
>
>
>
> Regression guard: a narrowing rule whose target STARTS with a morpheme boundary, in a grammar
>
> WITH a phonological feature system. prPostNasal: + b -> m / [+nas] _ (the suffix-initial b of
>
> "+bo" becomes m after a nasal and the boundary is absorbed). "kanmo" is therefore ambiguous between
>
> KAN+BO (rule applied) and KAN+MO (underlying m). Analysis must recover both. Segments carry no
>
> string identity here, so whatever an engine does to the "m" node when it undoes the rule, the
>
> result unifies with "b" and with "m" alike. The ZERO-feature twin
>
> (boundary-first-in-narrowing-lhs-strrep) is where this shape actually discriminates.
>

### Cell `alphafirst`: `edge-cases/narrowing-boundary-first-alpha-lhs`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

#### narrowing-boundary-first-alpha-lhs

An obligatory rewrite rule `prSpirant` whose input is a morpheme boundary followed by a stop carrying an alpha voicing variable, `+ [stop alpha-voice] -> [fricative alpha-voice]`, with no environment. The grammar has one root `aa` and four suffixes `+pa`, `+ba`, `+fa`, `+va`. The rule has two nodes on the left and one on the right, so analysing a word means undoing it by narrowing: the boundary node comes back as an optional marker and the surface fricative is widened back to a stop with the variable carried over.

## What it pins

- `aafa`: two parses. `AA+FA` (the suffix is underlying `f`, the rule does not apply, the boundary survives as the optional marker in `aa+?fa`) and `AA+PA` (underlying `p` spirantized to `f`, voicelessness kept by the variable).
- `aava`: two parses, `AA+VA` and `AA+BA`, the same pair with voiced segments, so the variable carries `+voice` as well as `-voice`.
- `aapa`, `aaba`: no analysis. The rule is obligatory after the boundary, so a stop never surfaces there. These are the negative controls.

With `prSpirant` removed from the stratum, `aafa` and `aava` lose their `AA+PA` and `AA+BA` parses and `aapa` and `aaba` parse, so the rule alone causes each row (checked at `ba6dfa10`).

## Grammar shape

Nothing was converted from the staged grammar. The grammar is the staged one byte for byte (its leading XML comment still says "Staged for PanGloss issue 33").

`fieldworks_producible: true` rests on `HCLoader.cs`, not on a witness. The rule is a `PhSegmentRule`, and `LoadPhonologicalRule` builds the left-hand side from every `IPhSimpleContext` in `StrucDescOS` through `LoadPatternNode`, which handles a boundary-marker context (FieldWorks `origin/main` `d36ff645`). PanGloss staged this test case as `false` because FieldWorks' rule editor offers boundary markers only in environments; the census (`fieldworks-writable-shapes.tsv`, `phonological-rule PhoneticInput`) does not forbid a boundary in the input, and `edge-cases/boundary-first-in-narrowing-lhs` (flagged `true` since the import) has the same shape. A FieldWorks project whose rule input holds a boundary is not witnessed.

## Reference

Every row was taken with `hc-conformance --propose` at sillsdev/machine `ba6dfa10` (tip of #615, the suite pin). All four staged rows, verified at `c2454760` (which contains sillsdev/machine#539), replayed unchanged.

Source: PanGloss#33 (staging `conformance-staging/edge-cases/narrowing-boundary-first-alpha-lhs`, divergence 087).

### Cell `alphaorder`: `edge-cases/narrowing-boundary-order-alpha-lhs`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

#### narrowing-boundary-order-alpha-lhs

An obligatory rewrite rule `prSpirant` whose input is a vowel, a morpheme boundary and a stop carrying an alpha voicing variable, `V + [stop alpha-voice] -> V [fricative alpha-voice]`, with no environment. The grammar has one root `aa` and four suffixes `+pa`, `+ba`, `+fa`, `+va`. The rule has three nodes on the left (segment, boundary, segment) and two on the right, so analysing a word means undoing it by narrowing across the boundary: the vowel comes back, the boundary node comes back as an optional marker, and the surface fricative is widened back to a stop with the variable carried over. It is the boundary-order companion of `narrowing-boundary-first-alpha-lhs`, where the boundary is the first node.

## What it pins

- `aafa`: two parses. `AA+FA` (the suffix is underlying `f`, the rule does not apply, the boundary survives as the optional marker in `aa+?fa`) and `AA+PA` (underlying `p` spirantized to `f` after the root's vowel, voicelessness kept by the variable).
- `aava`: two parses, `AA+VA` and `AA+BA`, the same pair with voiced segments.
- `aapa`, `aaba`: no analysis. The rule is obligatory after the root's final vowel, so a stop never surfaces there. These are the negative controls.

With `prSpirant` removed from the stratum, `aafa` and `aava` lose their `AA+PA` and `AA+BA` parses and `aapa` and `aaba` parse, so the rule alone causes each row (checked at `ba6dfa10`).

## Grammar shape

Nothing was converted from the staged grammar, which is the staged file byte for byte (its leading XML comment still says "Staged for PanGloss issue 33").

`fieldworks_producible: true` rests on `HCLoader.cs`, not on a witness; see `narrowing-boundary-first-alpha-lhs` for the reading. `LoadPhonologicalRule` builds the left-hand side from every `IPhSimpleContext` in `StrucDescOS` through `LoadPatternNode`, which handles a boundary-marker context (FieldWorks `origin/main` `d36ff645`). PanGloss staged this test case as `false` because FieldWorks' rule editor offers boundary markers only in environments; the census does not forbid a boundary in the input, and `edge-cases/boundary-first-in-narrowing-lhs` (flagged `true`) has the same shape. A FieldWorks project whose rule input holds a boundary is not witnessed.

## Reference

Every row was taken with `hc-conformance --propose` at sillsdev/machine `ba6dfa10` (tip of #615, the suite pin). All four staged rows, verified at `c2454760` (which contains sillsdev/machine#539), replayed unchanged.

Source: PanGloss#33 (staging `conformance-staging/edge-cases/narrowing-boundary-order-alpha-lhs`, divergence 087).

## FieldWorks witness

`fieldworks/` holds the witness, authored with PanGloss xample-projector from PanGloss 1f5de36f2 (main, after #1150; #1150 is `ea871508e`), FieldWorks 9.3.10, Machine 3.8.2.0, default pin set. All 17 words are verified, 0 skipped, 0 resource-limit, with `--word-timeout-seconds 120 --max-memory-mb 8000`. The boundary-in-left-hand-side readings above still rest on `HCLoader.cs`: the witness shows the project the tool authored reproduces every row, not that a person can enter a boundary there in the rule editor. Command:

```sh
XampleProjector author --grammar grammar.xml --out-dir author --name BoundaryNarrowingProbe
```

No author flags. The `.ldml` files are the suite's minimal ones.
