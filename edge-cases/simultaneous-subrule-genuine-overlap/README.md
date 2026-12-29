# simultaneous-subrule-genuine-overlap: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

# simultaneous-subrule-genuine-overlap

**Status:** `upstream_candidate`

## Why this test case exists

It closes the only **NEEDS-ORACLE** verdict in the project. ADR 0001
(`docs/adr/0001-honest-capability-boundary.md`) names simultaneous-subrule overlap by hand as its
worked example of a configuration that is "unsupported by definition" *because the reference itself is
unverified* for it — "never pinned against `hc.dll`".
`openspec/changes/plan-construct-coverage-completion` design.md row 6 records it as the one row whose
blocker is not construction quality but reference trust, and tasks.md 5.2 tracks it.

Every other staged test case in this repo is authored against `pangloss` per the `conformance-grammars`
skill's oracle-discipline note. That is exactly what ADR 0001 says is *insufficient here*. **This is
the first test case in the repo whose ground truth comes from the C# reference.**

## The grammar

Three `posV` roots — `pu` (PU), `pi` (PI), `pe` (PE) — and one `Simultaneous` phonological rule
(`prOverlapDemo`) whose focus is `ncStop` = {p}, carrying two subrules that share that focus:

| Subrule | Rewrites | Right environment | Class members |
|---|---|---|---|
| 1 (declared first) | p → b | `ncBackOrMid` | {u, e} |
| 2 (declared second) | p → d | `ncMidOrFront` | {e, i} |

The two right environments **genuinely intersect on the mid vowel `e`**. That is not asserted in
prose: `rust/crates/pg-foma/tests/simultaneous_overlap_capability_refuses.rs` checks it against the
real lowered-span intersection (`crate::lower`, via `is_fully_supported_shape`), so the test case's
central claim is mechanically verified rather than believed.

## What the overlap actually verifies

Agreement on the underlying form alone would be weak evidence — a shared "no analysis" for `pe` is
equally consistent with both engines simply *failing* on overlap. The load-bearing evidence is the
**discriminating pair**:

- `be` **analyzes** — the overlapping position resolved by subrule 1
- `de` **does not** — the same position resolved by subrule 2

If subrule 2 had won the overlap, those two results would be exactly swapped. Both engines agree on
the pair, so what is verified is the **overlap resolution order** (first-declared subrule wins), not
merely that both engines are equally silent.

`bu` and `di` are single-subrule controls, one per subrule, so a regression in overlap handling cannot
silently take the ordinary case with it, and so subrule 2 is provably live rather than dead code that
overlap resolution happens to shadow.

## Verification

Reference — `hc.dll`, built from the pinned `machine` submodule revision, invoked through the
repo's own protocol adapter (`machine/conformance/adapters/hc-dotnet-wrapper.sh`, PROTOCOL.md §7):

```
dotnet build machine/src/SIL.Machine.Morphology.HermitCrab.Tool/...   # produces hc.dll
bash machine/conformance/adapters/hc-dotnet-wrapper.sh batch \
     grammar.xml words.txt output.tsv
```

`hc.dll` loaded the grammar and compiled the rules without error or warning
(`SimultaneousSubruleGenuineOverlap loaded.`), then parsed all 9 words. Its output is kept verbatim
in `output.tsv`, with its console log in `hc_stderr.txt`, as the raw provenance for every signature in
`words.yaml`.

Cross-check — this repo's engine, same grammar, same wordlist:

```
pangloss batch grammar.xml words.txt out.tsv --threads 1 --engine=default
```

**Result: the `(word, signature)` projection is byte-identical across all 9 words.** Diffed
mechanically, not eyeballed.

## What this does and does not license

- **Does:** discharge ADR 0001's stated blocker for this configuration. The Rust confirm engine — the
  reference every other test case is authored against — is now verified against the reference for
  genuinely overlapping simultaneous subrules, including on the case that discriminates resolution
  order. Row 6's verdict is no longer NEEDS-ORACLE.
- **Does NOT:** change the compiled proposer's disposition. The capability gate still refuses this
  grammar on the `--engine=foma` path (`simultaneous.subrule-overlap`, with a real span-intersection
  witness), and that refusal is about whether the *proposer* can faithfully represent overlap — a
  construction question, entirely separate from reference trust. Row 6 becomes an ordinary open
  construct row rather than an oracle-blocked one.
- **Does NOT:** generalize beyond two subrules sharing one focus position with one shared class
  member. Deeper overlap shapes (three-way, or overlap in the left environment, or overlap combined
  with a feature-changing output) are unverified and would each need their own reference run.

## Promotion note

`upstream_candidate`: it isolates one HermitCrab behavior, records the pinned `machine` revision and
the evidence method (a real `hc.dll` run through the documented adapter contract), and checks both the
Rust HermitCrab and the FST-plus-Rust outcomes. Unusually for this repo, upstream acceptance would
*not* need to re-derive ground truth against the reference — it already is that.

## Cells

This test case holds 7 cells in one grammar, not counting those added later, which have their own sections below. The 7 were folded in wave-2026-12-10 (fpc#74) and under fpc#177. The survivor keeps its id; the other 5 ids are in `docs/renames.tsv`. Cell `overlap` (the survivor, `edge-cases/simultaneous-subrule-genuine-overlap`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `overlap` | `edge-cases/simultaneous-subrule-genuine-overlap` | two subrules that both match one position, where the first subrule wins. | unchanged |
| `opaque` | `edge-cases/simultaneous-self-opaquing-chain` | a simultaneous voicing rule whose output contradicts its own environment is un-applied to a fixpoint. | `k`→`f`, `t`→`g` |
| `insert` | `edge-cases/simultaneous-insertion-subrules-at-one-gap` | two simultaneous insertion subrules whose environments both hold at one gap; the first wins. | `a`→`h`, `i`→`j`, `p`→`l` |
| `features` | `edge-cases/simultaneous-subrules-changing-different-features` | two simultaneous subrules changing different features at one site; only the first applies. | `b`→`o`, `e`→`q`, `m`→`r`, `n`→`s`, `p`→`v` |
| `expansion` | `edge-cases/simultaneous-expansion-terminates` | a simultaneous expansion that must be undone at two sites in one pass. | `b`→`w`, `i`→`x`, `u`→`z` |
| `feeding` | `edge-cases/simultaneous-feeding` | a simultaneous feature-changing rule whose sites overlap, a second two-node simultaneous rule over fully specified segments, and its iterative control (this source holds two cells of its own, `feeding` and `iterative`, kept as the inner cell feature `innercell_feeding`). | `a`→`m`, `b`→`à`, `d`→`á`, `e`→`â`, `f`→`ã`, `g`→`ä`, `h`→`å`, `i`→`æ`, `k`→`ç`, `n`→`è`, `t`→`é`, `u`→`ê` |
| `selfov` | (added for fpc#224, not folded) | a simultaneous rule whose same-length two-segment focus overlaps itself (`nn -> yy`): odd runs are generated by synthesis but not found by analysis (sillsdev/machine#727); 9 words. | the cell's own letters `k`, `n`, `y` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (9 + 5 + 4 + 4 + 2 + 16 = 40 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `opaque`: `edge-cases/simultaneous-self-opaquing-chain`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


Synthetic. A simultaneous voicing rule `[vless] -> [vd] / [vless] _` over roots `ttt` and `tttt`. The output `[vd]` contradicts the `[vless]` left environment, so C# `AnalysisRewriteRule` marks the subrule self-opaquing and its analysis repeats the un-application until nothing more un-applies.

##### What it pins

- `tkk`: parses as root `ttt` (signature `TTT|tkk`). One un-application pass turns `tkk` into `ttk` only (the second `k` has a `k` on its left); the repeat turns it into `ttt`. A parser that computes the flag as false, as one compile path once did for every feature-changing simultaneous subrule, finds no analysis.
- `tkkk`: parses as root `tttt` (signature `TTTT|tkkk`). It needs three un-application passes (`tkkk`, `ttkk`, `tttk`, `tttt`), so a parser that stops after two passes finds no analysis; only a repeat to a fixpoint does.
- `ttt`, `tkt`, `ttk`: no analysis. `tkk` is the only word that tells the alternatives apart (repeat to a fixpoint, single pass, no un-application); `ttt`, `tkt` and `ttk` guard against an analysis accepted without the synthesis check.

##### Producibility

Read from the loader, with no FieldWorks witness (docs/fieldworks-cannot-say.md): `HCLoader.LoadRewriteRule` writes the simultaneous rule (`ApplicationMode = RewriteApplicationMode.Simultaneous`, census row `phonological-rule @multipleApplicationOrder=simultaneous`).

##### Status

The rows come from the reference engine (see `words.yaml`). Written by the PanGloss grammar builder work (#970); not a FieldWorks round trip.

### Cell `insert`: `edge-cases/simultaneous-insertion-subrules-at-one-gap`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `features`: `edge-cases/simultaneous-subrules-changing-different-features`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `expansion`: `edge-cases/simultaneous-expansion-terminates`

It had no README; its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

### Cell `feeding`: `edge-cases/simultaneous-feeding`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them. Folded under fpc#177.

Its first cell was the test case itself: a simultaneous feature-changing rule whose sites overlap, and a second two-node simultaneous rule over fully specified segments (the companion of `simultaneous-partial-segment-focus`). Its second cell `iterative` (`edge-cases/simultaneous-feeding-control-iterative`, folded in wave-2026-12-10) was the same feature-changing rule applied iteratively, as a control; it had no README, and its words.yaml header and grammar comment are carried in this test case's `words.yaml`.

## Cell `selfov`: a focus that overlaps itself (fpc#224, sillsdev/machine#727)

Admission (building-grammars section 2, rung 3): `git grep` of the machine#727 shape finds no word; the cell `overlap` has a single-token overlap, the 3-node focus of `simultaneous-rule-deleted-node-shift` cannot match twice, and the rule of cell `feeding` cannot overlap itself. Own letters `k` (anchor), `n` (focus), `y` (output), part of speech `posN_selfov`, one simultaneous rule `prSelf_selfov` (`nn -> yy`, no environment), roots `kn`, `knn`, `knnn`, `knnnn` (`R1`-`R4`) and one suffix `mrSuf_selfov` that appends `n`. Every earlier word replays unchanged (`hc-conformance --propose` at reference.commit 14dbef92 prints no patch, 0 failed).

Producibility: `HCLoader.LoadRewriteRule` writes a two-token `PhoneticInput` with `RewriteApplicationMode.Simultaneous` for any simultaneous rule with a two-segment focus; the suffix is an ordinary affix process rule.

The reference's analysis finds no parse for an odd run, though its synthesis generates it (`tools/generation-truth`: `kyyy` from `knnn` and from `knn` plus the suffix, `kyyyyy` from `knnnn` plus the suffix). Detectors `kyyy` and `kyyyyy` carry reference-defect rows citing sillsdev/machine#727 with the owner ruling (ADR 0012); `intended` is the generation-truth reading. Controls: `kn` (no run, one reading), `kyy` and `kyyyy` (even runs parse, two readings each), and the underlying forms `knn`, `knnn`, `knnnnn` (not surface words). The brief's root-plus-suffix boundary form (`kyy+y`) cannot be asked: the runner skips it (InvalidShapeException); `kyyyyy` is the word whose only reading is root plus suffix.

Mutation (scratch copy): giving the rule a one-segment focus (`n -> yy` shape reduced to `n -> y`, so nothing overlaps) moves `kyyy` to `R2_selfov+SUF_selfov|kyyy; R3_selfov|kyyy` and `kyyyyy` to `R4_selfov+SUF_selfov|kyyyyy`, exactly the intended answers; the even-run controls `kyy` and `kyyyy` do not move (`kn` does, because `n` is now rewritten). Removing the rule from the stratum instead makes `kyy`, `kyyyy` lose their parses and the underlying forms parse; the detectors stay no parse, since nothing generates them either. Changing the rule to `leftToRightIterative` moves nothing (iteration gives other surface forms, `kyyn`).

Longer runs (PanGloss#1544, item a): two roots `knnnnnn` and `knnnnnnn` (`R6`, `R7`) widen the cell without moving an earlier word (none of the earlier surfaces has a reading through them). `kyyyyyyy` (seven) is a detector, generated from `knnnnnn` plus the suffix and from `knnnnnnn`, with a reference-defect row; `kyyyyyy` (six, `R6`) and `kyyyyyyyy` (eight, `R7` plus the suffix) parse and are controls; `knnnnnnn` is the underlying form. Seven is the whole new odd length: eight and six are even.

### More selfov-style cells (PanGloss#1544, machine#727)

Each cell below has its own letters, its own part of speech, feature symbols, natural classes, rule and roots (ids end `_<cell>`), and the `cell` feature keeps its segments out of every other cell, so no earlier word moves (`hc-conformance --propose` prints no patch for any earlier row). Every odd-run word the synthesis generates and the reference does not analyse has a `reference-defect` row (ref sillsdev/machine#727, `intended` from `tools/generation-truth` at reference.commit, the owner ruling in the reason). Producibility: `HCLoader.LoadRewriteRule` (vendored `HCLoader.cs` 2053-2124) builds the focus from every `StrucDescOS` context and every `StrucChangeOS` context of the right-hand side, so a focus of any length, a left context and `Direction` 2 (simultaneous) are all written (census rows `phonological-rule @multipleApplicationOrder=simultaneous`, `PhoneticInput`, `PhonologicalSubrules`); a root is a free `PhoneticShape` (census `root-allomorph PhoneticShape`), so a root of only target segments is writable. Nothing was skipped.

| Cell | Letters (target, output, other) | Rule | Roots | Words |
|---|---|---|---|---|
| `selfov` (item a) | `k n y` | `nn -> yy` | adds `knnnnnn`, `knnnnnnn` | `kyyyyyyy` detector; `kyyyyyy`, `kyyyyyyyy` controls |
| `edge` (item b) | `ò` -> `ó`, anchor `ô` | `òò -> óó` | `òò`, `òòò`, `òòòò`, `òòòòò` (whole word), `òòòô` (run at the left edge), `ôòòò` (run at the right edge) | detectors `óóó`, `óóóóó`, `óóóô`, `ôóóó`; controls `óó`, `óóóó`, underlying `òòò` |
| `split` (item c) | `ù` -> `ú`, splitter `û` | `ùù -> úú` | `ùùùûùùù`, `ùùùûùù`, `ùùûùùù`, `ùùûùù` | detectors odd/odd `úúúûúúú`, odd/even `úúúûúú`, even/odd `úúûúúú`; control even/even `úúûúú` |
| `inter` (item d) | anchor `ì`, `í` -> `î` -> `ï` -> `ö` | earlier `í -> î`, then `îî -> ïï`, then later `ï -> ö / ì _` (one stratum, in that order) | `ìîîî`, `ìííí` (fed by the earlier rule), `ìíí`, `ìîî` | detector `ìöïï` (read by the later rule, reached from both `ìîîî` and `ìííí`); control `ìöï`; `ìïïï` has no derivation (the later rule is obligatory) |
| `ctrl` (item e) | `ð þ -> ø ø`, anchor `ü` | `ðþ -> øø` | `üðþ`, `üðþðþ`, `üðþð`, `üððþþ` | all controls, plain rows, no status row: the focus cannot overlap itself, so reference and synthesis agree |
| `tri` (item f) | `ñ` -> `ÿ`, anchor `ý` | `ñññ -> ÿÿÿ` | runs of 3, 4, 5, 6 after `ý` | control `ýÿÿÿ` (one match); detectors `ýÿÿÿÿ` (matches overlap by two) and `ýÿÿÿÿÿ` (by two and by one); control `ýÿÿÿÿÿÿ` parses (the run is covered by two tiled matches, and the reference finds it) |

Item d uses one stratum with the rules in order; a later stratum was not added (the brief offers either).

Mutations (scratch copies of the case, not committed): giving `edge`, `split` and `inter` a one-segment focus (`ò -> ó` shape) moves exactly their detectors to the intended readings (`óóó`, `óóóóó`, `óóóô`, `ôóóó`; `úúúûúúú`, `úúúûúú`, `úúûúúú`; `ìöïï` to `I1_inter|ìöïï | I2_inter|ìöïï`) and nothing else of the cell; the even-run controls keep their parses (the underlying words, which are not surface words, then parse). Giving `tri` a one-segment focus moves `ýÿÿÿÿ` and `ýÿÿÿÿÿ` to `T4_tri` and `T5_tri` and leaves `ýÿÿÿ` and `ýÿÿÿÿÿÿ` alone. Making the `ctrl` rule `leftToRightIterative` moves no word of the cell (the controls are unmoved by the shape of the rule's application mode).

## Cells `alpha`, `alphacont`, `reuse`, `disagree`: shared variable, two subrules, disagreeing outputs (fpc#229)

Admission (building-grammars section 2, rung 3): `git grep` finds no simultaneous rule whose overlapping focus carries an alpha variable, has two subrules that share a segment, or writes outputs that disagree on a shared segment. Each cell has its own letters, part of speech, features, natural classes, rule and roots. Every earlier word replays unchanged. Producibility: `HCLoader.LoadRewriteRule` (vendored `HCLoader.cs` 2053) builds the variable table (2055) used by the focus and output contexts, writes one subrule per right-hand side with its left and right contexts, and takes `Direction` 2 as simultaneous (census rows `phonological-rule VariableFeatures`, `@multipleApplicationOrder=simultaneous`, `PhoneticInput`, `PhonologicalSubrules`).

| Cell | Letters | Rule | Words |
|---|---|---|---|
| `alpha` | anchor `α`, `π` (voiceless), `β` (voiced) | `[C αvoice][C αvoice] -> [C αvoice][C αvoice]` | runs of 2, 3, 4 and mixed voice; the rule changes nothing, so every word is its own root. The detector is that analysis terminates with that answer |
| `alphacont` | anchor `ω`, `τ` `δ` (stops), `θ` `ζ` (continuants) | `[C αvoice][C αvoice] -> [C αvoice +cont][C αvoice +cont]` | detectors `ωθθθ`, `ωζζζ`, `ωτζζζ` |
| `reuse` | anchor `ы`, `т` -> `д` | `тт -> дд` / `ы` _ , then `тт -> дд` / _ `ы` | `ыддды` needs both subrules on a shared `т`; all plain rows |
| `disagree` | `ц` -> `ч` | `цц -> чц` | detectors `ччц`, `чччц`, `ччччц`; control `чц` |

Mechanism of the `disagree` rejections, read from the source at reference.commit 14dbef92 (not traced under a debugger): the same branch as the other machine#727 rows. `AnalysisRewriteRule.cs` leaves an equal-length subrule at one iterative pass; `IterativePhonologicalPatternRule.cs` resumes after the end of each unapplied match, and `FeatureAnalysisRewriteRuleSpec.cs` admits clean nodes only and marks what it unapplies dirty. Unlike the earlier cells, the surface holds only one match of the output (`чц`), so collecting every match of the surface shape does not recover these words; analysis has to match again after un-applying.

`reuse` parses on the reference because each environment fails to unify with the output, which marks both subrules self-opaquing and repeats them.

Mutations (scratch copies of the case, not committed): 
- `alpha`: giving the output the opposite value of the variable (`polarity="minus"`) moves every run (`απππ`, `αππππ`, `αβββ`, `αππββ` lose their parse, `αππ` and `αββ` become the other-voiced root); the mixed control `απβπ` does not move.
- `alphacont`: replacing the rule with two one-segment subrules, `C -> Cf` before a `C` of the same voice and after one (the same surfaces, no overlapping focus), gives exactly the intended answers on `ωθθθ`, `ωζζζ`, `ωτζζζ`; the controls `ωθθ`, `ωθθθθ`, `ωτδτ`, `ωθθζζ` do not move.
- `reuse`: removing the second subrule takes away the parses of `ыддды`, `ыдддды` and `дды`; the controls `ыдды`, `ыдд`, `ыдддт` do not move.
- `disagree`: replacing the rule with `ц -> ч` before `ц` (the same surfaces, no overlapping focus) gives exactly the intended answers on `ччц`, `чччц`, `ччччц`; the control `чц` does not move.

## Cell `lenv`: an overlapping two-segment focus after a left environment (fpc#286)

Admission: rung 3. The `disagree` rule has no environment, and no word ran this shape of rule, two outputs that disagree on a shared segment, behind a left environment (sillsdev/PanGloss#1566). Every earlier word replays unchanged.

`prSplit_lenv` is `фф -> вф` / [`э` `ф`] _, simultaneous. Roots `эфф` and `эффф`. Producibility: `HCLoader.LoadRewriteRule` (vendored `HCLoader.cs` 2053), with the left context a natural class of segments.

| Word | Label | Reference |
|---|---|---|
| `эвф` | detecting | `R1_lenv` |
| `эввф` | detecting, known miss | no parse; intended `R2_lenv` |
| `эффф` | control: the underlying run of three is not a surface word | no parse |

The reference gives no parse for `эввф` (the same overlapping-match miss as the `disagree` words, sillsdev/machine#727), so `words.yaml` records no parse and `status.yaml` records the intended `R2_lenv`, which `tools/generation-truth` prints.

Mutation (`hc-conformance --propose` at `reference.commit`):

| Change | Words that change | Words that do not |
|---|---|---|
| `prSplit_lenv` dropped from the stratum | `эвф` (to no parse), `эффф` (to `R2_lenv`) | `эввф` |
| the left environment narrowed to `ф` | `эвф` (to no parse) | `эввф`, `эффф` |

## Cells `ltrpair`, `rtlpair`, `order`: iterative rules (fpc#299)

Admission: rung 3. These three rules are iterative, not simultaneous; they share the grammar so that the case's cells stay in one place (`HCLoader.LoadRewriteRule`).

| Cell | Letters | Rule | Roots |
|---|---|---|---|
| `ltrpair` | `κ`, `γ` | `κκ -> γγ`, left to right | `κκ`, `κκγ` |
| `rtlpair` | `λ`, `μ` | `λλ -> μμ`, right to left | `λλ`, `μλλ` |
| `order` | `ж`, `з`, `и` | one rule, two subrules in order: `ж -> з / _ ж`, then `ж -> и` | `ж`, `жж` |

| Word | Role | Reference | `intended` |
|---|---|---|---|
| `γγ` | control | `R1_ltrpair` | |
| `γγγ` | detector: root `κκγ` | no parse | `R2_ltrpair` (sillsdev/machine#727) |
| `μμ` | control | `R1_rtlpair` | |
| `μμμ` | detector: root `μλλ` | no parse | `R2_rtlpair` (sillsdev/machine#727) |
| `и` | control | `R1_order` | |
| `зи` | detector: root `жж` | no parse | `R2_order` (sillsdev/machine#701) |

Mutations, run in the reference (hc-conformance at f444ec0d), words.yaml cut to the detector, while the word was placed:

- `pr_ltrpair` to right to left and `pr_rtlpair` to left to right: `γγγ` and `μμμ` parse.
- `pr_order` split into two rules in the same order: `зи` parses.

PanGloss 0.50.0, on the same changes, keeps the parses of `γγ`, `μμ` and `и`.

## Cells `rbfar`, `rbnear`: a left environment with two bindings (sillsdev/machine#745, sillsdev/PanGloss#1873)

Admission (building-grammars section 2, rung 3): no word had a left environment that can bind an alpha variable from two different segments. Both cells have their own letters, part of speech, features and rules: `o -> u / (DT) DT[alpha voice] _ [Stop, alpha voice]`, then `t -> 0 / d _`, with roots spelled `adob`, `atop`, `adta` in the cell's letters. Undoing the deletion restores an optional `t`, so in `adub` the variable can come from it (voiceless, rejected by `b`) or from `d` (voiced). In `rbfar` the class members fall on either side of the 63rd character definition; in `rbnear` both come before it. The `adub` words have reference-defect rows; the other five words of each cell are controls. Producibility: `HCLoader.LoadRewriteRule` writes a variable table, an iteration context (`PhIterationContext`) and a segments natural class.

Mutations (reference at f444ec0d, these twelve words, each made in both cells):

- Without the optional `(DT)`, or without the variable on either side: `ադւբ` and `ადუბ` parse.
- Without `prDrop`: `ադւբ` and `ადუბ` parse, and `ադա` and `ადა` stop parsing.
- Without `prHarm`: `ատւպ`, `ադօբ`, `ատօպ`, `ატუპ`, `ადობ` and `ატოპ` change.
