# metathesis-middle-context-emptied-edges

Rule `pr0` is `s p t -> t p s`: a metathesis whose switches are `s` and `t` with the middle segment `p` between them,
plus a deletion `pd0` (`a -> 0`), prefixes `PR0` (`s+`) and `PR1` (`p+`) and roots `t`, `st` and `at`. Forward,
`s+p+t` becomes `t+p+s`, shown as `tps`, `tp+s` or `t+ps`. C# generates these. Before sillsdev/machine#620 fixed #619 (divergence 127; PanGloss#388) it could not parse them,
because `AnalysisMetathesisRuleSpec` dropped everything between the switch groups, so analysis looked for adjacent
switches and could not undo the swap; the four words (`tps`, `tp+s`, `t+ps`, `t+p+s`) now parse as `R0+PR0+PR1` and
`R2+PR0+PR1`, and the reference's answer is the recorded row (no `status.yaml` row remains). `st` and `p+t` are controls.
`st` has no middle segment, so `pr0` does not apply and the result is the same before and after #620. The grammar is the
issue's own probe and is kept whole; the four words were rejected without `pd0` too, so the deletion is incidental and
only supplies the control's `R2` and `PR0+R2` rows.

**FieldWorks-producible.** A metathesis rule with a middle context, a deletion rewrite rule and two prefix processes
(`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadAffixProcessRule`). `pr0` already names the later group as
`leftSwitch` (`leftSwitch="pr0n2" rightSwitch="pr0n0"`), the form `LoadMetathesisRule` (2152) writes, so no
conversion was needed and all 4 staged rows replayed unchanged; control `p+t` was added so the prefix `PR1` is exercised by a parse, and `pr0` is reached by the four swapped words. All lexemes are synthetic. Rows come from the C#
self-check (`hc-conformance --propose`) at the reference commit; no row was filled from PanGloss output.
