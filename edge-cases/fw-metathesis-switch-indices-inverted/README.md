# fw-metathesis-switch-indices-inverted

Synthetic. The twin of `fw-metathesis-switch-indices` with the switch names swapped: the same segments, entries and eleven
words, but `leftSwitch` names the earlier switch context (`t`) and `rightSwitch` the later (`k`). It pins the intended parse of
that order.

## Why a twin, not a cell

The switch order is an attribute of the one metathesis rule (`leftSwitch`, `rightSwitch`), so the same rule cannot hold both
orders, and a second rule in `fw-metathesis-switch-indices` would make that test case's `fieldworks/` witness stale. A separate
grammar that differs only in the swapped names is the smallest way to pin the other order.

## Why it is producible

LibLCM stores a `PhMetathesisRule`'s `StrucChange` as free text (`GetStrucChangeIndices`), so a project can hold left switch
index 2 and right switch index 1 (`0 1 -1 2 -1` with the structural description `a t k`). `HCLoader.LoadMetathesisRule` names the
contexts from the indices, and the projection writes `leftSwitch` on the earlier one. The editor orders the cells so this cannot
be typed (`MetaRuleFormulaControl.GetNextCell`), which is why it was once excluded; under the round-trip rule a data-model
project counts (issue #3). Measured with the PanGloss `xample-projector` (`author`, then `configure-probe` `metathesis` with
`leftSwitch` 2, `rightSwitch` 1, then `project` and `parse-hc`).

## What it pins

The same eleven words as the normal-order test case, with the same results: `akta`, `aktas` surface from `atka`, `atkas`; the
`i` forms are controls. Machine's metathesis ordered the switch contexts by name, and with `leftSwitch` on the earlier one
that threw (`ArgumentException: Only nodes from the same list can be compared`, `ShapeNode.CompareTo`) in
`SynthesisMetathesisRuleSpec.ApplyRhs`. sillsdev/machine#471 (`60a0925f`, merged to master) orders by shape position instead,
in `SynthesisMetathesisRuleSpec` and `AnalysisMetathesisRuleSpec`.

## Mutation

The `#471` change (`SynthesisMetathesisRuleSpec`, `AnalysisMetathesisRuleSpec`) was reverted in a local Machine build at
`reference.commit` `ee4115cd`. Under `--propose`, this test case then fails: `akta` loses its analysis (the proposed entry is
`expect_fail`) and `atka` makes the engine throw `Failed to compare two elements in the array`. The normal-order test case
`fw-metathesis-switch-indices` still passes, so it does not detect the change; the other metathesis cases that fail in that build
(`metathesis-middle-context`, `metathesis-swap-then-gap`) are #471's own. Unreverted, all 165 test cases pass and `--propose`
prints no patch.

## FieldWorks side

The `hc.dll` that FieldWorks 9.3.10 ships (SIL.Machine 3.8.2) does not have `#471`: on a project with this order it gives no
analysis for `akta` and `aktas` and throws on `atka` and `atkas` (live `HCLoader` language and `XmlLanguageLoader` alike).
FieldWorks `main` pins SIL.Machine 3.9.6, which contains `#471`, so the fix ships with the next FieldWorks release that takes
that pin. The reference answer here is the fixed one.

## No FieldWorks witness

There is no `fieldworks/` directory. The probe project that measured it was a scratch project; `configure-probe` creates one
`probe-metathesis` rule, so a project holding both orders cannot be authored, and the normal-order witness is kept intact.
