# infix-split-root-allomorph-environment

a root allomorph conditioned on a following vowel, with an infix inside the root; infix segments are not the root's neighbours.

## Cells

This test case holds 7 cells in one grammar. Four were folded in wave-2026-12-10 (fpc#74); the survivor keeps its id and the other 3 ids are in `docs/renames.tsv`. Cells `circumfix` and `selfcompound` were added later from the words of the unlanded branch `allomorph-environment-compound-circumfix` (they never had a test case id). Cell `redup` was added for a root that reduplication splits. Cell `infix` (the survivor, `edge-cases/infix-split-root-allomorph-environment`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `infix` | `edge-cases/infix-split-root-allomorph-environment` | a root allomorph conditioned on a following vowel, with an infix inside the root; infix segments are not the root's neighbours. | unchanged |
| `compound` | `edge-cases/infix-split-root-allomorph-environment-compound` | a root allomorph conditioned on `# _ V`, an infix inside the root and a compounding rule; a split root is tested around its whole span and a root compounded with itself around each copy. | `a`→`f`, `b`→`h`, `d`→`j`, `g`→`k`, `i`→`l`, `m`→`p`, `n`→`q`, `o`→`r`, `s`→`v` |
| `wordedge` | `edge-cases/infix-split-root-allomorph-word-boundary-environment` | a root allomorph conditioned on `# _ #` (word alone), with an infix inside the root; over the whole root span both neighbours are word edges, so the allomorph applies and blocks the elsewhere form. | `a`→`w`, `b`→`x`, `g`→`z`, `i`→`à`, `n`→`á`, `s`→`â` |
| `nfa` | `edge-cases/nfa-literal-allomorph-environment` | required literal right context on a stem allomorph, with suffix and infix controls. | `a`→`ã`, `b`→`ä`, `g`→`å`, `i`→`æ`, `n`→`ç`, `s`→`è` |
| `circumfix` | graduated from `allomorph-environment-compound-circumfix` | a circumfix whose single Require environment (`/ V _ ... _ C`, merged from the prefix half's left context and the suffix half's right context, `HCLoader.LoadCircumfixAffixProcessAllomorph`) is tested around the whole circumfix, not at each piece; outer prefix and suffix supply the neighbours.; also a second circumfix (rule `mrCircE`, new segments `ù` and `û`) whose prefix and suffix allomorphs, with and without an environment, give four subrules in the loader's order (`HCLoader.LoadAffixProcessAllomorphs`), so the first (`/ V _ ... _ C`) is the disjunctive candidate of the rest and is read around the whole circumfix (PanGloss#1314) | `a`→`é`, `b`→`ê`, `d`→`ë`, `e`→`ì`, `i`→`í`, `k`→`î`, `l`→`ï`, `m`→`ð`, `n`→`ñ`, `o`→`ò`, `t`→`ó`; new `ù`, `û` (mrCircE only) |
| `selfcompound` | graduated from `allomorph-environment-compound-circumfix` | a root whose only allomorph has the Require environment `/ _ #` (`HCLoader.LoadRootAllomorph`) in a compound: the environment holds around a copy that ends the word and fails around a copy that does not, and a root compounded with itself is tested around each copy. | `a`→`ô`, `d`→`õ`, `p`→`ö`, `t`→`ø` |
| `redup` | added under sillsdev/machine#630 | a root split by reduplication: the affix copies the root vowel after an inserted segment (`LoadAffixProcessAllomorph`, an infix, so the reduplication hint is implicit), and the root's `/ _ #` environment is read around the whole root. | own letters `ķ ő ţ ā ļ` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (8 + 6 + 4 + 5 = 23 words, plus 6 circumfix and 6 selfcompound words that replay on the same terms, 35 in all;  `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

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

## Cell `redup`

Admission (rung 3): the case already pins the whole-span reading for infixed and circumfixed forms; reduplication is the third way a morph is split, and every earlier word replays unchanged.

`ķőļőţā` is the detector: the reference rejects it at the piece `ķő` (status.yaml). `ķőļőţāţ` is the control where the environment fails around the whole root too, `ţāļāķő` is the same reduplication on a root with no environment, and `ţāķőţ` is that root with the suffix.

Mutation: deleting the root's environment turns both `ķőļőţā` and `ķőļőţāţ` into parses on the reference.

## Mutation evidence for cells `circumfix` and `selfcompound`

Run on reference.commit with `hc-conformance --propose`, changing one thing in the grammar and reading which words move.

- `circumfix`: delete the Require environment of the circumfix subrule. The four words whose answer rests on it flip from no parse to a parse (the circumfix alone, the whole-circumfix word, the word with the wrong left neighbour, the word with the wrong right neighbour). The two controls (bare root, outer affixes without the circumfix) do not move. In the unmutated grammar the reference also rejects the whole-circumfix word, which is the reference defect in status.yaml (sillsdev/machine#630); a build with the closed fix sillsdev/machine#631 (787d7600, merged onto reference.commit and run) parses it and rejects the other three.
- `selfcompound`: delete the Require environment of `pat`. The two words where `pat` is not word-final (`pat` compounded with itself, `pat` first) flip from no parse to a parse. The bare root, the free root, `dat` compounded with itself and `dat` + `pat` do not move.
