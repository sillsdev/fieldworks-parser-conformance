# metathesis-context-and-middle-restored-optional

Rule `pr1` is `t s t a -> t a t s`: a context `t`, switches `s` and `a`, a middle `t` (`leftSwitch="pr1n2" rightSwitch="pr1n0"`, default
`leftToRightIterative`). Deletions `pd` (`p -> 0`) and `td` (`t -> 0`) run after it; prefix `PRE` (`pp+`) takes verbs only (R0, R2, R4 are
verbs). Roots: R0 `tstapa`, R1 `ata`, R2 `stpa`, R3 `ptsa`, R4 `stta`, R5 `spta`. The grammar is the sibling of
`metathesis-middle-context-restored-optional` with a context `t` added in front of the switches (it is PanGloss's
`skipped-context-and-middle.xml`, PanGloss #786).

**What it pins.** Observed at `reference.commit` (002bef18): `GenerateWords` gives `asa` from `R0` and from `R0+PRE`, and from no other root or
root plus prefix (PanGloss `docs/divergences/evidence/132` observer). `hc-conformance --propose` shows `ParseWord` finds nothing for `asa` and
`+asa`; `aa` and `sa` parse (controls). So `asa` and `+asa` are `expect_fail` rows, with `reference-defect` rows in `status.yaml` whose
`intended` answers (`R0|asa; PRE+R0|+?asa`, `PRE+R0|+?asa`) are the forward derivations undone.

**Why it differs from the sibling.** There the middle `t` alone matches a restored optional node; here the context `t` and the middle `t` both do,
so a count-based widened-match filter that admits one missing segment misses the match (PanGloss's pre-#786 bound). The mechanism of the
reference's failure is sillsdev/machine#649, as in the sibling: the restored `p?` next to the right switch joins that switch's capture.

**Engines.** PanGloss gives `R0|asa` only. `PRE+R0` needs `p`, `p` and `t` restored in one gap before the root, and deletion analysis restores one
optional node per gap, so it stays a tracked PanGloss divergence (PanGloss divergence 132, "Not closed here").

**FieldWorks-producible** (claim read from the loader, no witness): a metathesis rule with a context and a middle node, two deletion rewrite
rules and a prefix process (`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadAffixProcessRule`). All lexemes are synthetic.
