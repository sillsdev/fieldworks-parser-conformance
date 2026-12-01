# compound-nonhead-stem-name

A compound non-head member's stem-named allomorph is checked against the whole word's features, the head's inflection included. This pins the behaviour of the reference build (C# HermitCrab at `reference.commit`); PanGloss agrees. It is current behaviour, not a statement of what FieldWorks users intend, tracked as sillsdev/machine#663 (a design question about which feature structure should decide a compound non-head's stem name).

| Word | Left member | Head side | Result |
|---|---|---|---|
| dangilii | default allomorph dan | illative (case=ill) | no parse: the default allomorph is excluded in snIll's region |
| dagilii | stem-named allomorph da | illative | parses |
| dangilma | dan | suffix with no feature | parses |
| dagilma | da | suffix with no feature | no parse |
| korgilii | no stem names (control) | illative | parses |

Mutation (run with `--propose` at the reference commit): changing snIll's region from case=ill to case=nom, so the word's features satisfy the stem name, makes dangilii parse (2 readings) and dagilii fail; the controls dangilma, dagilma and korgilii do not move.
