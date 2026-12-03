# pos-scoped-deletion-blocks-metathesis

Three strata: `ComplexMeta` (root MI, suffix 3SGU `+u`, boundary metathesis `mrComplexMeta`), `SimpleMeta` (root NIU,
`mrSimpleMeta`) and `Morphology` (roots AHI and PAN, deletion `prHDel`: `h -> 0 / V _ V`, gated to part of speech
`posDel`). Forward, `niu` surfaces as `nui` and `mi+u` as `mu+i`. Analysing them, `prHDel` is unapplied first and restores an
optional `h` between every pair of vowels, since it cannot know the part of speech; the metathesis analysis then pairs that
optional node with a switch and the swap is never undone (sillsdev/machine#649; sillsdev/machine#520 is the original report of this grammar, PanGloss fixed it in PanGloss#28). The reference gives no
parse to `nui`, `mu+i` or `mui`; `status.yaml` gives the intended analyses. `ai` and `pan` are controls the reference agrees on,
`ahi` and `niu` are raw shapes that cannot surface.

**FieldWorks-producible.** Metathesis rules, a rewrite rule with a part-of-speech-gated subrule, a suffix process and
roots in three strata (`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadMorphologicalRule` and `LoadFormAffixProcessAllomorph`). All lexemes are synthetic.
Rows come from the reference run (`hc-conformance --propose`); no row was taken from PanGloss output.
