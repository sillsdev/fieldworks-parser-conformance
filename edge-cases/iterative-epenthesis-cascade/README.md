# iterative-epenthesis-cascade

Two iterative epentheses with empty targets that feed each other (`prRule1`, `prRule2`), and a two-segment insertion beside a deletion rule.

## A two-segment insertion beside a deletion rule (fpc#299, sillsdev/machine#739)

Admission: rung 3. Letters `k`, `s`, `x`, `g`, `h`, each with its own `place` value, so the vowel classes of the older rules skip them (`HCLoader.LoadRewriteRule`).

| Rule | Change |
|---|---|
| `prTwo` | `0 -> ss / k _` |
| `prOne` | `0 -> h / g _` |
| `prDrop` | `x -> 0 / s _` |

No root contains `x`.

| Word | Role | Reference | `intended` |
|---|---|---|---|
| `gh` | control: root `g`, one segment inserted | `ONE` | |
| `kss` | detector: root `k`, two segments inserted | no parse | `TWO` |

Mutation, run in the reference (hc-conformance at f444ec0d), words.yaml cut to the detector, while the word was placed: dropping `prDrop` makes `kss` parse. PanGloss 0.50.0, on the same change, keeps the parse of `gh`.
