# metathesis-middle-context

Rule `mt` is `t i k -> k i t`: a metathesis whose switches are `t` and `k` with the middle segment `i` between them, over
the roots `tika` (TIKA) and `kita` (KITA). Forward, TIKA becomes `kita`, so `kita` has two analyses. The reference finds
only KITA because `AnalysisMetathesisRuleSpec` rebuilds its search pattern from the nodes before the first switch group
and after the last, dropping the middle context (sillsdev/machine#619, open; PanGloss#162). The other #619 cases
(`metathesis-middle-context-emptied-edges`, `-boundary-right-to-left`, `-restored-optional`) add a prefix, a deletion or a
direction and get no parse; this one has none of them, so the one behaviour it fails is the middle context, and it fails by
returning a partial answer. `status.yaml` gives the intended answer, which the #619 fix (293f6f8d on ba6dfa10) produces.

**FieldWorks-producible.** A metathesis rule with a middle context (`HCLoader.LoadMetathesisRule`) and two root entries; the
grammar names the later group as `leftSwitch` (`leftSwitch="x2" rightSwitch="x0"`), the form `LoadMetathesisRule` writes.
All lexemes are synthetic. The row comes from the reference run (`hc-conformance --propose`); no row was taken from PanGloss output.
