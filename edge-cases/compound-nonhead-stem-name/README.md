# compound-nonhead-stem-name

A compound non-head member's stem-named allomorph is checked against the whole word's features, the head's inflection included. This pins the behaviour of the reference build (C# HermitCrab at `reference.commit`); 18 words have an intended answer that differs from the reference's (status.yaml reference-defect rows, on the owner's ruling and the conformance lead's application of it). It is current behaviour, not a statement of what FieldWorks users intend, tracked as sillsdev/machine#663 (an open question about which feature structure should decide a compound non-head's stem name; the intended rows follow the owner's ruling on sillsdev/machine#663 (https://github.com/sillsdev/machine/issues/663#issuecomment-7503396173): a non-head's stem name answers to the member's own features; these members are bare, so the answers equal option E's).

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

## The check against earlier allomorphs (sillsdev/PanGloss#1819)

HermitCrab takes a root's allomorphs in order, and an earlier one that would also pass rules out a later one (unless the two are in free fluctuation). This section states what that check does with stem names on a compound non-head. It is the conformance lead's application of the machine#663 ruling (https://github.com/sillsdev/machine/issues/663#issuecomment-7503396173), in which an unstated feature counts as compatible and a stem name excludes only when the member's own features lie inside one of its regions. The ruling comment itself does not mention this check.

Rule, for non-heads only. An earlier allomorph A still has to be out of free fluctuation with the used allomorph B, meet its environment and pass its other constraints. On stem names, A rules out B only when A would pass wherever B passes, whatever the unstated features turn out to be:

1. B has no stem name, A has one: A rules out B only if a region of A contains the member's features.
2. B has a stem name, A has none: A never rules out B.
3. Both have one: A rules out B only if every region of B that is compatible with the member's features, taken with those features, lies inside a region of A. The same stem name therefore always rules out, and only the environment can separate the two. This also holds when A's region contains B's (A plural, B plural and first person): once the features are settled, A's stem name excludes B wherever B's own region is met, so B passes in no settled form (checked on the reference at f444ec0d; no word here).
4. Neither has one: unchanged.

B's own check, heads and plain words are unchanged.

The members here are bare. PEM states no case, PUL is case=ill (inside snIll), POL is case=nom (outside it). snIll is case=ill; snIllNom has the regions case=ill and case=nom. S is an allomorph with a stem name, D one without, C one with a required environment. `y` parses, `n` does not; one answer means every head of that member (only ROD has POL words).

Three adjacent pairs, bid/bud, nid/nud and rid/rud, have the same environments and are in free fluctuation (the reference's test ignores stem names), so neither rules out the other and this case does not test the rule on those pairs: bud is tested against bad only, and rud against rad only.

| Member (allomorphs in order) | Used | Head: PEM / PUL (/ POL, ROD only), reference | Intended | Decided by |
|---|---|---|---|---|
| SAF: sof (S), sof (C `/_n`), saf (D) | saf | y / n | y | 1 |
| | sof | n / y | y | own check |
| BUR: bur (D), bor (C `/_n`), bir (S) | bur | y / n | y | own check |
| | bir | n / y | y | 2 |
| GOD: bad (S `/_p`), bid (S), bud (D) | bad | n / y | y | own check |
| | bid | n / n | n | 3 |
| | bud | y / n | y | 1 (bad) |
| NOD: nad (D `/_p`), nid (S), nud (D) | nad | y / n | y | own check |
| | nid | n / y | y | 2 |
| | nud | n / n | n | 4 |
| ROD: rad (S), rod (C `/_n`), rid (S snIllNom), rud (D) | rad | n / y / n | y | own check |
| | rid | n / n / y | y | 3 |
| | rud | y / n / n | y | 1 (rad) |

The heads all begin with p, so `/_p` holds and `/_n` does not, across the compound's `+`.

Released PanGloss 0.56.0 gives no parse where the intended answer parses on 14 of the 29 words (sillsdev/PanGloss#1819): `safpemra`, `safpul`, `birpemra`, `birpul`, `budpemra`, `budpul`, `nidpemra`, `nidpul`, `ridpemra`, `ridpul`, `ridpol`, `rudpemra`, `rudpul`, `rudpol`. These are the detecting words for that bug, with the stem-named allomorph listed first (`saf`, `bud`, `rud`), the unnamed one first (`bir`, `nid`) and two stem names (`rid`). `bidpemra` and `bidpul` detect the too-wide rule "an earlier allomorph rules out only if its region contains the member's features", applied to two allomorphs with the same stem name (derived from the grammar; no parser with that rule was run).

Mutation (reference, `--propose`): changing bad's environment from `/_p` to `/_n` makes `bidpul` parse and `badpul` fail; the control `budpul` does not move, and no other word does.

FieldWorks writes these shapes through HCLoader.cs: the stem-name loop (regions), `LoadLexEntry` for the root allomorphs' order, `StemName`, required environments and the entry's `AssignedHeadFeatures`, and `LoadEndoCompoundingRule`. Read from the source, not witnessed by a project.

## Replay

All 13 words, including the eight added for sillsdev/PanGloss#884, were replayed with `hc-conformance --fixtures <root> --propose` at `reference.commit` (fpc-ref-002bef18): no patch. Every row equals the reference's own answer. The `words.yaml` rows are those reference answers; the four `intended` rows in `status.yaml` for these words are derived from the grammar under the ruling (no fixed build exists). The 29 words of the section on the check against earlier allomorphs were replayed the same way at f444ec0d; a second run prints no patch, and `tools/generation-truth` at that commit generates the reference's readings for all 42 words.
