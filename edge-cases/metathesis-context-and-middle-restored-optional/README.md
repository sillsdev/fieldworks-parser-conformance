# metathesis-context-and-middle-restored-optional

Rule `pr1` is `t s t a -> t a t s`: a context `t`, switches `s` and `a`, a middle `t` (`leftSwitch="pr1n2" rightSwitch="pr1n0"`, default
`leftToRightIterative`). Deletions `pd` (`p -> 0`) and `td` (`t -> 0`) run after it; prefix `PRE` (`pp+`) takes verbs only (R0 and R2 are
verbs). Roots: R0 `tstapa`, R1 `ata`, R2 `stpa`, R3 `ptsa`, R5 `spta`. The grammar is the sibling of
`metathesis-middle-context-restored-optional` with a context `t` added in front of the switches (it is PanGloss's
`skipped-context-and-middle.xml`, PanGloss #786).

**What it pins.** `GenerateWords` gives `asa` from `R0` and from `R0+PRE`, and from no other root or root plus prefix (observed at 002bef18, where this case was authored; PanGloss `docs/divergences/evidence/132` observer). At the current `reference.commit` (ee4115cd), `hc-conformance --propose` shows `ParseWord` finds `R0` for `asa` and nothing for `+asa`, so the case no longer pins "no parse" for `asa` (the 002bef18 build found nothing): `asa` records `R0|asa`, `+asa` is an `expect_fail` row, and `status.yaml` has a `reference-defect` row for each whose `intended` answer (`PRE+R0|+?asa; R0|asa`, `PRE+R0|+?asa`) is the forward derivation undone. `aa` and `sa` parse (controls).

**Why it differs from the sibling.** There the middle `t` alone matches a restored optional node; here the context `t` and the middle `t` both do,
so a count-based widened-match filter that admits one missing segment misses the match (PanGloss's pre-#786 bound). The mechanism of the
reference's failure is sillsdev/machine#649, as in the sibling: the restored `p?` next to the right switch joins that switch's capture.

**Engines.** PanGloss gives `R0|asa` only. `PRE+R0` needs `p`, `p` and `t` restored in one gap before the root, and deletion analysis restores one
optional node per gap, so it stays a tracked PanGloss divergence (PanGloss divergence 132, "Not closed here").

**FieldWorks-producible** (claim read from the loader, no witness): a metathesis rule with a context and a middle node, two deletion rewrite
rules and a prefix process (`HCLoader.LoadMetathesisRule`, `LoadRewriteRule`, `LoadAffixProcessRule`). All lexemes are synthetic.

## Why its own grammar (admission ladder rung 4, reasons: interaction and cost)

The case was rebuilt as a fourth cell of `metathesis-swap-then-gap` with `scripts/cellmerge.py` (letters a→m, p→n, s→o, t→q, ids suffixed `_context`) and replayed with `--propose` at `reference.commit`:

- the merged grammar moves the emptied cell's answers: `ljk`, `lj+k`, `l+jk` and `l+j+k` (four rows that parse on `main`) get no parse;
- the case takes 106 s to run, against 7.5 s without the cell.

As a cell of `metathesis-skipped-optional-both-pairings` (a three-cell grammar with `ltr`, `rtl` and this one, letters a→h, p→j, s→k, t→l) it moves the `rtl` cell's rows instead: `bfb` and `bfgg` gain `PRE+R0` and `PRE+R2` parses and `+bfb` and `+bfgg` gain a parse. A rule or entry outside a cell changes another cell's answer, so the cells are not disjoint and the replay does not hold. The standalone grammar runs in about 1 s.

As a second cell of `metathesis-middle-context` (the nearest sibling by shape: two words, no cells yet, the grammar without the context `t`) it moves that case's own rows. The host has no feature classes or boundary, so cellmerge needed a boundary added and gave every host segment the `cell` feature; replayed with `--propose` at `reference.commit`, `kita` then reads `[KITA|[aitk][aitk][aitk][aitk] | TIKA|[aitk][aitk][aitk][aitk]]` instead of `KITA|kita | TIKA|kita`, and `tika`, which has no parse on `main`, gets both readings. The two old rows move, so the host cannot take the cell.
