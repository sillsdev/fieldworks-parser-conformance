# metathesis-middle-context

Rule `mt` is `t i k -> k i t`: a metathesis whose switches are `t` and `k` with the middle segment `i` between them, over
the roots `tika` (TIKA) and `kita` (KITA). Forward, TIKA becomes `kita`, so `kita` has two analyses, and the reference finds both. Before
sillsdev/machine#620 fixed #619 it found only KITA, because `AnalysisMetathesisRuleSpec` rebuilt its search pattern from
the nodes before the first switch group and after the last, dropping the middle context (PanGloss#162). This is the plain
form of that bug: no prefix, deletion or direction, so the one behaviour it detects is the middle context. No
`status.yaml` row remains; the words are the reference's own answers.

**FieldWorks-producible.** A metathesis rule with a middle context (`HCLoader.LoadMetathesisRule`) and two root entries; the
grammar names the later group as `leftSwitch` (`leftSwitch="x2" rightSwitch="x0"`), the form `LoadMetathesisRule` writes.
All lexemes are synthetic. The row comes from the reference run (`hc-conformance --propose`); no row was taken from PanGloss output.
