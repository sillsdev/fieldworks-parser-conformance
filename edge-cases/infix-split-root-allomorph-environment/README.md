# infix-split-root-allomorph-environment

a root allomorph conditioned on a following vowel, with an infix inside the root; infix segments are not the root's neighbours.

## Cells

This test case holds 4 cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 3 ids are in `docs/renames.tsv`. Cell `infix` (the survivor, `edge-cases/infix-split-root-allomorph-environment`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `infix` | `edge-cases/infix-split-root-allomorph-environment` | a root allomorph conditioned on a following vowel, with an infix inside the root; infix segments are not the root's neighbours. | unchanged |
| `compound` | `edge-cases/infix-split-root-allomorph-environment-compound` | a root allomorph conditioned on `# _ V`, an infix inside the root and a compounding rule; a split root is tested around its whole span and a root compounded with itself around each copy. | `a`→`f`, `b`→`h`, `d`→`j`, `g`→`k`, `i`→`l`, `m`→`p`, `n`→`q`, `o`→`r`, `s`→`v` |
| `wordedge` | `edge-cases/infix-split-root-allomorph-word-boundary-environment` | a root allomorph conditioned on `# _ #` (word alone), with an infix inside the root; over the whole root span both neighbours are word edges, so the allomorph applies and blocks the elsewhere form. | `a`→`w`, `b`→`x`, `g`→`z`, `i`→`à`, `n`→`á`, `s`→`â` |
| `nfa` | `edge-cases/nfa-literal-allomorph-environment` | required literal right context on a stem allomorph, with suffix and infix controls. | `a`→`ã`, `b`→`ä`, `g`→`å`, `i`→`æ`, `n`→`ç`, `s`→`è` |
| `infix` | `edge-cases/infix-split-root-allomorph-environment` | a root allomorph conditioned on a following vowel, with an infix inside the root; infix segments are not the root's neighbours. | unchanged |
| `compound` | `edge-cases/infix-split-root-allomorph-environment-compound` | a root allomorph conditioned on `# _ V`, an infix inside the root and a compounding rule; a split root is tested around its whole span and a root compounded with itself around each copy. | `a`→`f`, `b`→`h`, `d`→`j`, `g`→`k`, `i`→`l`, `m`→`p`, `n`→`q`, `o`→`r`, `s`→`v` |
| `wordedge` | `edge-cases/infix-split-root-allomorph-word-boundary-environment` | a root allomorph conditioned on `# _ #` (word alone), with an infix inside the root; over the whole root span both neighbours are word edges, so the allomorph applies and blocks the elsewhere form. | `a`→`w`, `b`→`x`, `g`→`z`, `i`→`à`, `n`→`á`, `s`→`â` |
| `nfa` | `edge-cases/nfa-literal-allomorph-environment` | required literal right context on a stem allomorph, with suffix and infix controls. | `a`→`ã`, `b`→`ä`, `g`→`å`, `i`→`æ`, `n`→`ç`, `s`→`è` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (8 + 6 + 4 + 5 = 23 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `compound`: `edge-cases/infix-split-root-allomorph-environment-compound`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `wordedge`: `edge-cases/infix-split-root-allomorph-word-boundary-environment`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `nfa`: `edge-cases/nfa-literal-allomorph-environment`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


The stem has a conditioned allomorph `gabs` before `a` and an elsewhere allomorph `gabas`.
The suffix and infix are synthetic. FieldWorks `HCLoader.LoadRootAllomorph` attaches a required
environment and `LoadEnvironmentPattern`/`LoadPatternNodes` build a literal segment as an unnamed
group. Machine's XML loader also builds the `<Segments>` node here as an unnamed group and inherits
the allomorph's character table. This is based on the loader source, without a FieldWorks witness.

Machine `4d9b454d` produced the recorded rows in `hc-conformance` self-check mode. Replacing the
`<Segments>` node with `<Segment segment="cA" />` produced the same five rows at that pin. An
earlier eight-word probe, which included infix-plus-suffix forms, also showed the same rows under
both encodings. Thus these words do not demonstrate a parse-selection difference caused by the
group's trailing epsilon; the test case records the reachable construction and its reference output.
It is not a failing-before regression for [PanGloss #300](https://github.com/sillsdev/PanGloss/issues/300).

Folded again in wave-2026-12-10 (fpc#74): 3 more cells, each source in the `Former test case` column above. Replay of this fold: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (8 + 6 + 4 + 5 = 23 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `compound`: `edge-cases/infix-split-root-allomorph-environment-compound`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `wordedge`: `edge-cases/infix-split-root-allomorph-word-boundary-environment`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `nfa`: `edge-cases/nfa-literal-allomorph-environment`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


The stem has a conditioned allomorph `gabs` before `a` and an elsewhere allomorph `gabas`.
The suffix and infix are synthetic. FieldWorks `HCLoader.LoadRootAllomorph` attaches a required
environment and `LoadEnvironmentPattern`/`LoadPatternNodes` build a literal segment as an unnamed
group. Machine's XML loader also builds the `<Segments>` node here as an unnamed group and inherits
the allomorph's character table. This is based on the loader source, without a FieldWorks witness.

Machine `4d9b454d` produced the recorded rows in `hc-conformance` self-check mode. Replacing the
`<Segments>` node with `<Segment segment="cA" />` produced the same five rows at that pin. An
earlier eight-word probe, which included infix-plus-suffix forms, also showed the same rows under
both encodings. Thus these words do not demonstrate a parse-selection difference caused by the
group's trailing epsilon; the test case records the reachable construction and its reference output.
It is not a failing-before regression for [PanGloss #300](https://github.com/sillsdev/PanGloss/issues/300).
