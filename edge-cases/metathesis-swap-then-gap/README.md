# metathesis-swap-then-gap

Rule `pm0` swaps `p s`, and rule `pd0` deletes `t`. Roots `tpsa`, `ptsa` and `pst`, a prefix `NU0` (`+`) and a
suffix `SU1` (`a`). Forward, `NU0+pst` swaps to `+spt` and `pd0` deletes `t`, giving `+sp`. C# generates `+sp`,
`+spa`, `sp`, `spa`, `spaa` and `+spaa` but cannot parse them: analysis un-applies `pd0` first, restores an optional
`t?` between the switches of `pm0`, adds it to the first switch's capture and pairs the captures node by node, so the
swap is never undone. This is **divergence 132, sillsdev/machine#649** (open; PanGloss#411, a duplicate of #381);
the mechanism is that of `metathesis-deletion-restores-segment-between-switches`.

The six rows are `expect_fail: true`: they pin what the C# reference does today, which #649 calls a bug, and each note
says the parse it should give once #649 is fixed. `psa` and `psaa` are controls both engines agree on (the `t` of `ptsa` is
deleted, so no swap is needed). Removing `pd0` and the `t` of the roots makes all six words parse in C#, so the
deletion alone causes the rejection. Each of the six has a `reference-defect` row in `status.yaml` with the intended answer.

**FieldWorks-producible.** A metathesis rule, a deletion rewrite rule, a prefix process and a suffix process
(`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadAffixProcessRule`). The staged grammar named the earlier
switch as `leftSwitch`; `LoadMetathesisRule` (2153) sets `LeftSwitchName = "r"`, so the producible form names the
later group, and `pm0` now has `leftSwitch="pm0n1" rightSwitch="pm0n0"` (row 5 of
[docs/fieldworks-cannot-say.md](../../docs/fieldworks-cannot-say.md)). All 7 staged rows replayed unchanged; control `psaa` was added so the suffix rule `SU1` is exercised by a parse. All lexemes are
synthetic. Rows come from the C# self-check (`hc-conformance --propose`) at sillsdev/machine `ba6dfa10`; no row was
filled from PanGloss output.

## Cells

This test case holds 6 cells in one grammar (cell `feed` added for fpc#232, `swapchange` for fpc#299; the others folded in wave-2026-12-10 (fpc#74) and under fpc#177). The survivor keeps its id; the other 3 ids are in `docs/renames.tsv`. Cell `gap` (the survivor, `edge-cases/metathesis-swap-then-gap`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `gap` | `edge-cases/metathesis-swap-then-gap` | a metathesis swap followed by a deletion whose analysis restores an optional segment between the switches; the reference cannot parse six words it generates (sillsdev/machine#649, PanGloss#411). | unchanged |
| `restored` | `edge-cases/metathesis-middle-context-restored-optional` | a three-node metathesis (`s t a -> a t s`) whose middle segment t a deletion restores as an optional node; the reference joins the optional p that pd restores to a switch and cannot parse asa or +asa, which its own GenerateWords produces from R0 and PRE+R0 (sillsdev/machine#649; the #619 fix alone does not change it). | `a`→`b`, `p`→`d`, `s`→`f`, `t`→`g` |
| `emptied` | `edge-cases/metathesis-middle-context-emptied-edges` | a metathesis with a middle segment between the switches, which the reference's analysis keeps since sillsdev/machine#620, so it parses the four words it generates (they had no parse while analysis dropped the middle context, #619; PanGloss#388). | `a`→`h`, `p`→`j`, `s`→`k`, `t`→`l` |
| `pos` | `edge-cases/pos-scoped-deletion-blocks-metathesis` | a part-of-speech-gated deletion in a later stratum (3 strata in all) whose analysis restores an optional `h`, so the metathesis rules of the earlier strata cannot undo their swaps in `wzr`, `vz+r` and `vzr` (sillsdev/machine#649; sillsdev/machine#520, PanGloss#28); 7 words. | `a`→`o`, `h`→`q`, `i`→`r`, `m`→`v`, `n`→`w`, `p`→`x`, `u`→`z` |
| `feed` | fpc#232 | a metathesis across a morph boundary, then rewrite rules that change, delete or are conditioned by the moved segment (left or right environment); 17 words. | own letters `c ç m n y u i e š ž đ ħ ŧ ā` |
| `swapchange` | fpc#299 | a swap followed by a change, which the reference cannot parse (sillsdev/machine#649). | own letters `ɛ ɓ ɗ` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (8 + 4 + 6 + 7 = 25 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Cell `feed`: a later rule reads the segment a swap moved (fpc#232)

Rule `pm_feed` swaps a consonant `c`, `m`, `n`, `š`, `đ` or `ħ` with a following `y` or `u`. The later rules, ordered
after it, are `pc_feed` (`c -> ç / y _`), `pd_feed` (`m -> 0 / u _`), `pe_feed` (`i -> e / n _`), `pz_feed`
(`š -> ž / _ ā`), `pg_feed` (`đ -> 0 / _ ā`) and `pt_feed` (`ħ -> ŧ` at the word end). Prefixes `c+`, `m+`, `n+`, `š+`,
`đ+`, `ħ+` and suffix `+yi`.

The rules with a left environment or none, where the reference is right:

| Word | Forward | What it shows |
|---|---|---|
| `yçi` | `c+yi` -> `y c i` -> `yçi` | the moved segment is the later rule's focus (change) |
| `ui` | `m+ui` -> `u m i` -> `ui` | the moved segment is deleted (the bare root `ui` is the second reading) |
| `yne` | `n+yi` -> `y n i` -> `yne` | the moved segment is the later rule's environment |
| `iyçi` | `ic+yi` -> `i y c i` -> `iyçi` | the same as `yçi` across a suffix boundary |
| `ymi` | `m+yi` -> `y m i` | control: swap across the boundary, no later rule matches |
| `yçii`, `uii`, `ynei` | roots `cyii`, `muii`, `nyii` | controls: the same swap and rule inside one morph |
| `ħyçii` | `ħ+cyii` -> `ħ y c i i` -> `ħyçii` | control: prefix `ħ+` before a swap inside the root; the reference agrees |
| `yci`, `umi` | | controls: the later rule is obligatory |

The rules with a right environment, where the reference differs (sillsdev/machine#650). Each pairs a prefix on root
`yā` with a root (`šyā`, `đyā`, `ħyā`) that has the same swap inside one morph:

| Word | Reference | Intended |
|---|---|---|
| `yžā` | root `šyā` | root `šyā`, and `š+yā` |
| `yšā` | `š+yā` | no parse |
| `yā` | `đyā`, `yā` | `đyā`, `đ+yā`, `yā` |
| `yđā` | `đ+yā` | no parse |
| `yħā` | root `ħyā` | root `ħyā`, and `ħ+yā` |
| `yŧā` | no parse | no parse (control) |

**The intended answers of this cell are derived by hand**, not generated. `tools/generation-truth` runs the reference's
own synthesis, which rebuilds the same overlapping morph ranges after a swap, so it repeats the reference's answer. The
intended answers are what the rules give when applied one after another to the segments in surface order (owner ruling on
sillsdev/machine#650); each `status.yaml` row shows its derivation. PanGloss 0.49.0 gives the same answers.

The expected rows of the cell agree with the reference's generation (`tools/generation-truth`) except `yŧā`, which it
generates from `ħ+yā` (the same defect) while the reference's analysis rejects it. The rows of the first table also
agree with the forward derivations above.

**Mutations** (scratch, the whole grammar with one rule taken out of the stratum; reference results):

- without `pm_feed` every cell word with a parse loses the reading that needs the swap (`yçi`, `yne`, `ui`, `iyçi`,
  `ymi`, `yçii`, `ħyçii`, `ynei`, `uii`, `yžā`, `yšā`, `yā`, `yđā`, `yħā`);
- without `pc_feed` `yçi`, `iyçi`, `yçii` and `ħyçii` lose their parse and `yci` gains one;
- without `pd_feed` `ui` loses its swapped reading, `uii` its parse and `umi` gains one;
- without `pe_feed` `yne` and `ynei` lose their parse;
- without `pz_feed` `yžā` loses its parse and `yšā` gains the root `šyā`;
- without `pg_feed` `yā` loses `đyā` and `yđā` gains it;
- without `pt_feed` `yħā` gains `ħ+yā`.

The control `ymi` moves only with `pm_feed`, and `yŧā` moves with none.

`pd_feed` follows `u`, not `y`: with `m -> 0 / y _` its analysis restores an optional `m` between the switches of
`pm_feed` and `yçi` and `yne` are no longer parsed (sillsdev/machine#649, pinned by the other cells).

**FieldWorks-producible.** A metathesis rule over segment classes, six rewrite rules with a segment focus and a left
environment, a right environment or a word-final boundary, six prefix processes and a suffix process
(`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadAffixProcessRule`). All lexemes are synthetic.

## Folded from

### Cell `restored`: `edge-cases/metathesis-middle-context-restored-optional`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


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

### Cell `emptied`: `edge-cases/metathesis-middle-context-emptied-edges`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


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
`leftSwitch` (`leftSwitch="pr0n2" rightSwitch="pr0n0"`), the form `LoadMetathesisRule` (2153) writes, so no
conversion was needed and all 4 staged rows replayed unchanged; control `p+t` was added so the prefix `PR1` is exercised by a parse, and `pr0` is reached by the four swapped words. All lexemes are synthetic. Rows come from the C#
self-check (`hc-conformance --propose`) at the reference commit; no row was filled from PanGloss output.

### Cell `pos`: `edge-cases/pos-scoped-deletion-blocks-metathesis`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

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

## Cell `swapchange`: a change after a swap (fpc#299, sillsdev/machine#649)

Admission: rung 3. Letters `ɛ`, `ɓ`, `ɗ`; roots `ɛɓ` and `ɛɓɛ`. `pm_swapchange` swaps `ɛ ɓ` to `ɓ ɛ`, then `pr_swapchange` is `ɛ -> ɗ` (`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`). Nothing is deleted.

| Word | Role | Reference | `intended` |
|---|---|---|---|
| `ɓɗ` | control: root `ɛɓ` | `R1_swapchange` | |
| `ɓɗɗ` | detector: root `ɛɓɛ` becomes `ɓɛɛ`, then `ɓɗɗ` | no parse | `R2_swapchange` |

Mutation, run in the reference (hc-conformance at f444ec0d), words.yaml cut to the detector, while the word was placed: dropping `pm_swapchange` from the stratum and spelling root `ɛɓɛ` as `ɓɛɛ` makes `ɓɗɗ` parse. PanGloss 0.50.0, on the same change, loses `ɓɗ`, which needs the swap.
