# metathesis-middle-context-restored-optional

Rule `pr1` is `s t a -> a t s`: switches `s` and `a` with a middle `t` between them (`leftSwitch="pr1n2" rightSwitch="pr1n0"`,
default `leftToRightIterative`). Deletions `pd` (`p -> 0`) and `td` (`t -> 0`) run after it; prefix `PRE` (`pp+`) takes verbs only
(R0 and R2 are verbs; R1, R3, R5 nouns). Roots: R0 `stapa`, R1 `ata`, R2 `stpa`, R3 `ptsa`, R5 `spta`.

**What it pins.** Observed with `hc.dll` at d492d100: `GenerateWords` gives `asa` from `R0` and from `R0+PRE`, and from no
other root or root plus prefix (`R1` gives `aa`; `R2`, `R3` and `R5` give `sa`). `ParseWord` finds nothing for `asa`, `+asa`, `pp+asa`,
`stapa` or `ptsa`. The case has `asa` and `+asa` as `expect_fail` rows with `reference-defect` rows in `status.yaml`; the
intended answers (`R0|asa`, `PRE+R0|+?asa`; the `+?` spelling follows the sibling case) are derived by undoing the forward derivation
(`pp+stapa -> pp+atspa -> +asa`), not observed. `aa` and `sa` are controls that parse.

**Mechanism: #649, not #619.** Observed trace of `parse asa`: `td`'s analysis restores `t?` and `pd`'s restores `p?` at every gap;
`pr1`'s analysis then outputs `p?t?p?[apts][apts]?t?p?sp?...`. An instrumented `ApplyRhs` (conformance lead, with #619 applied) shows the
left switch capture `[a]` and the right switch capture `[p?, s]`: the optional `p` that `pd` restores next to the right switch joins that
switch's capture (`TraversalMethodBase.Advance` re-runs the arc's commands for each skipped optional annotation), and
`AnalysisMetathesisRuleSpec.ApplyRhs` zips the two captures, so `a` is paired with the restored `p?`, the swap is never undone and the
lexical lookup never sees `stapa`. The middle `t?` is the pattern's middle node, in neither capture. That is sillsdev/machine#649. #619 also
applied in the code (the analysis pattern dropped the middle node between the switch groups; #620 fixed that), but it was not what failed here: with the #619 fix
(`293f6f8d`) cherry-picked onto d492d100, the same four words give the same results (no parse for `asa` and `+asa`, `aa` and `sa`
unchanged). A variant grammar without `td` (so the middle `t` is a real surface segment, `atsa`) was still unparsed with the #619 fix, because
`pd` restores a `p?` between the switches too.

**How it differs from its neighbours.** `metathesis-skipped-optional-both-pairings` (and `-rtl`) has a two-node rule with no middle
node, and the skipped node is a `p` between the switches; the miss there is the clean pairing, derived. `metathesis-middle-context-emptied-edges`
has a three-node rule `s p t -> t p s` whose middle `p` is a real surface segment: it failed on #619 alone, which #620 fixed. Here the middle node of a three-node rule is
the segment a deletion restores, so the analysis has to both keep the middle context and not pair the restored node with a switch; the
reference keeps the context since #620 and still gets the second wrong.

**Rule direction.** `pr1` is `leftToRightIterative` (the default). No right-to-left control was run.

**FieldWorks-producible** (claim read from the loader, no witness): a metathesis rule with a middle context, two deletion rewrite
rules and a prefix process (`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadAffixProcessRule`). All lexemes are synthetic.
Rows come from the self-check (`hc-conformance --propose`) at d492d100.
