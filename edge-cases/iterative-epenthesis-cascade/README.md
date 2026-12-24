# iterative-epenthesis-cascade

Two iterative epentheses with empty targets, where the first can feed the second (`prRule1`, `prRule2`), and a two-segment insertion beside a deletion rule.

## A two-segment insertion beside a deletion rule (fpc#299, sillsdev/machine#739)

Admission: rung 3. Letters `k`, `s`, `x`, `g`, `h`, each with its own `place` value. The vowel classes of the older rules skip them because they are `cons` + and `voc` - (`HCLoader.LoadRewriteRule`).

| Rule | Change |
|---|---|
| `prTwo` | `0 -> ss / k _` |
| `prOne` | `0 -> h / g _` |
| `prDrop` | `x -> 0 / s _` |

No root contains `x`.

`gh` differs from `kss` in two ways: `prOne` inserts one segment rather than two, and what it inserts is not the `s` that `prDrop` names as its environment. So the control does not isolate either one.

| Word | Role | Reference | `intended` |
|---|---|---|---|
| `gh` | control: root `g`, one segment inserted | `ONE` | |
| `kss` | detector: root `k`, two segments inserted | no parse | `TWO` |

Mutation, run in the reference (hc-conformance at f444ec0d), words.yaml cut to the detector, while the word was placed: dropping `prDrop` makes `kss` parse. PanGloss 0.50.0, on the same change, keeps the parse of `gh`.
