# compound-nonhead-stem-name

A compound non-head member's stem-named allomorph is checked against the whole word's features, the head's inflection included. This pins the behaviour of the reference build (C# HermitCrab at `reference.commit`); PanGloss differs on four words by owner ruling (status.yaml reference-defect rows) and agrees on the rest. It is current behaviour, not a statement of what FieldWorks users intend, tracked as sillsdev/machine#663 (an open question about which feature structure should decide a compound non-head's stem name; the intended rows follow the owner's ruling on sillsdev/machine#663 (https://github.com/sillsdev/machine/issues/663#issuecomment-7503396173): a non-head's stem name answers to the member's own features; these members are bare, so the answers equal option E's).

| Word | Left member | Head side | Result |
|---|---|---|---|
| dangilii | default allomorph dan | illative (case=ill) | no parse: the default allomorph is excluded in snIll's region |
| dagilii | stem-named allomorph da | illative | parses |
| dangilma | dan | suffix with no feature | parses |
| dagilma | da | suffix with no feature | no parse |
| korgilii | no stem names (control) | illative | parses |

Mutation (run with `--propose` at the reference commit): changing snIll's region from case=ill to case=nom, so the word's features satisfy the stem name, makes dangilii parse (2 readings) and dagilii fail; the controls dangilma, dagilma and korgilii do not move.

## Head-side controls and the Oblique-stem shape

MON (head side, the same two allomorphs as LST) and TAV plus PEM (the Oblique-stem shape: TAV has a default `tavlu` and an oblique stem `tavllu`, stem name snIll, and is the left member of PEM) were added for sillsdev/PanGloss#884. The reference's rows are unchanged by that addition.

| Word | Reference | Intended (status.yaml) |
|---|---|---|
| kormonii, kormoii, kormoma, kormonma | the head's stem name is checked against the whole word: no parse, parses, no parse, parses | same: a head root is unchanged |
| tavllupemraii | parses (illative head is in snIll) | same |
| tavllupemrama | no parse (the oblique first member is required-matched against a head outside snIll) | parses: a compound non-head's required stem name is not enforced |
| tavlupemraii | no parse (the head's case excludes the default allomorph) | parses: excluded stem names are checked against the non-head's own features |
| tavlupemrama | parses | same |

Intended answers for `dangilii`, `dagilma`, `tavllupemrama` and `tavlupemraii` follow the owner's ruling on sillsdev/machine#663 (https://github.com/sillsdev/machine/issues/663#issuecomment-7503396173): a non-head's stem name answers to the member's own features; these members are bare, so the answers equal option E's. The required half follows XAmple's waiver (`FxtM3ParserToXAmpleLex.xsl` 864-883, FieldWorks 936ae91fe7, endocentric percolation `FxtM3ParserToToXAmpleGrammar.xsl` 512-533); the excluded check against the non-head's own features is the owner's rule, not XAmple's.

## Replay

All 13 words, including the eight added for sillsdev/PanGloss#884, were replayed with `hc-conformance --fixtures <root> --propose` at `reference.commit` (fpc-ref-002bef18): no patch. Every row equals the reference's own answer. The `words.yaml` rows are those reference answers; the four `intended` rows in `status.yaml` are derived from the grammar under the ruling (no fixed build exists).
