# circumfix-conditioned-halves: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

# STAGING: circumfix-conditioned-halves

## Why this test case exists

Upstream `machine/conformance/edge-cases/circumfix-cross-product-and-infix-drop` pins the bare
2-prefix x 2-suffix circumfix cross-product with NO phonological conditioning on either half. This
test case is the conditioned counterpart: each half (prefix `pu-`/`ki-`, suffix `-mo`/`-zo`) is gated
by the adjacent stem edge, built the way HCLoader's `IsCircumfix()` path actually builds one
(`HCLoader.cs:1051-1082`): one `MorphologicalSubrule` per prefix-half x suffix-half pairing, with
each half's phonological context embedded as literal mandatory pattern nodes inside the ONE shared
stem `Lhs` (`HCLoader.cs:1289-1290` for the prefix-side first stem segment, `:1298-1299` for the
suffix-side last stem segment) -- never as a `RequiredEnvironments` element, which
`LoadCircumfixAffixProcessAllomorph` never stacks more than once per allomorph
(`HCLoader.cs:1273-1332`, `hcAllo.Environments.Add` at `:1322`).

An earlier version of this test case encoded the same intent as two separate
`RequiredEnvironments`/`Environment` entries stacked on one `MorphologicalSubrule` (a `Right`-only
prefix-side gate plus a `Left`-only suffix-side gate). That shape has no HCLoader code path at all
and was ruled out by the repository owner; this test case now pins only the shape FieldWorks can
actually build.

## What it pins

- `aa` (bare root): a plain control.
- `puaamo`: `mrCirc`'s `subVV` (prefix `pu-`, suffix `-mo`) applied to a V-initial, V-final stem
  (`eAA`, "aa") -- both of `subVV`'s embedded stem-pattern gates (first segment `[V]`, last segment
  `[V]`) hold.
- `puabzo`: `subVC` (prefix `pu-`, suffix `-zo`) applied to a V-initial, C-final stem (`eAB`, "ab").
- `kibamo`: `subCV` (prefix `ki-`, suffix `-mo`) applied to a C-initial, V-final stem (`eBA`, "ba").
- `kibbzo`: `subCC` (prefix `ki-`, suffix `-zo`) applied to a C-initial, C-final stem (`eBB`, "bb").
- `pubbmo`/`puabmo`: over-generation controls proving `subVV`'s own embedded first/last stem-pattern
  gates still correctly reject a stem that violates one or both sides (both gates required, not
  "one side is enough").
- `aamo`: a structurally-invalid control (missing the required prefix material entirely).

## Grammar shape

One `MorphologicalRule` (`mrCirc`) with four `MorphologicalSubrule`s, one per
(prefix half, suffix half) combination. Each subrule's `MorphologicalInput` splits the stem into
three `PhoneticSequence` parts: a mandatory first segment carrying a `[V]`/`[C]` `SimpleContext`
gate (the prefix half's condition), an ungated `OptionalSegmentSequence` interior (`min="0"
max="-1"`), and a mandatory last segment carrying its own `[V]`/`[C]` `SimpleContext` gate (the
suffix half's condition). `MorphologicalOutput` wraps the three copied parts with the literal
prefix/suffix `InsertSegments`. This is the literal-HC-XML equivalent of `IsCircumfix()`'s
cross-product build (`HCLoader.cs:1051-1082`, `:1289-1299`): each half's environment is a pattern
node embedded in the one shared stem `Lhs`, never a `RequiredEnvironments` element. Four root
entries (`aa`/`ab`/`ba`/`bb`) cover the four initial/final V-or-C combinations.

## Conversion (2026-09-16)

The prior grammar gated each half via two stacked `RequiredEnvironments`/`Environment` entries on
one `MorphologicalSubrule`. FieldWorks' `HCLoader` never emits that shape
(`LoadCircumfixAffixProcessAllomorph`, `HCLoader.cs:1273-1332`, calls `hcAllo.Environments.Add` at
most once, `:1322`), so the repository owner ruled that encoding, and the rejection it produced for
`puabzo`/`kibamo`/`kibbzo` (via `pg-rules/src/validity.rs`'s disjunctive-allomorph re-check), out of
scope for this test case.

Rewriting the grammar to embed each half's `[V]`/`[C]` gate directly in the stem pattern (the
`IsCircumfix()`-faithful shape) and re-running against the C# reference flips the outcome for
those three words: the reference now PARSES `puabzo`, `kibamo`, and `kibbzo` (each satisfies its own
subrule's embedded first/last stem-pattern gates, with no cross-subrule disjunctive-allomorph check
in play, since there is no `RequiredEnvironments` at all in this shape). `pubbmo` and `puabmo`
remain rejected, since neither satisfies `subVV`'s embedded gates on both stem edges. This is the
expected, intended result of the grammar change -- ground truth from the reference for the new grammar
shape -- not a regression: `words.yaml`'s `parses:` entries for the three flipped words were derived
from `rust/tools/oracle-conformance.ps1 -Propose`'s output against the rewritten grammar.

## Reference discipline

**Reference: the C# reference (`hc-conformance.exe`), self-check mode.** Command run:
```
rust\tools\oracle-conformance.ps1 -Propose
```
Against the rewritten grammar, this reported:
```
[FAIL] edge-cases/circumfix-conditioned-halves (14ms) 3/8 word(s) mismatched
    word 'puabzo': expected [] got [CIRC+ROOTAB|puabzo]
    word 'kibamo': expected [] got [CIRC+ROOTBA|kibamo]
    word 'kibbzo': expected [] got [CIRC+ROOTBB|kibbzo]
```
i.e. the C# reference ITSELF now produces an analysis for those three words (they were previously
`expect_fail: true`). `words.yaml` was updated with the proposed `parses:` entries (`rules: [mrCirc]`,
confirmed by re-running without `-Propose` -- no `declared rules [...] != traced [...]` mismatch was
reported). `pubbmo`/`puabmo` remained rejected and needed no change. The self-check now reports:
```
[PASS] edge-cases/circumfix-conditioned-halves (16ms)
```
with zero divergence for this test case, and the overall run ends `PASSED` (the one `[FAIL]` line
remaining, `edge-cases/head-ambiguous-compounding`, is a pre-existing baselined
rules-attribution-only divergence unrelated to this test case). `machine` checkout commit
`f150e2a0`. This test case's `words.yaml` carries
`# oracle-provenance: founding-oracle`.

## Verification

Signatures for the now-parsing words (`puabzo`, `kibamo`, `kibbzo`) came directly from
`rust/tools/oracle-conformance.ps1 -Propose`'s `# --propose:` block, which runs the C# reference
against the rewritten grammar. The `rules: [mrCirc]` attribution was confirmed by re-running without
`-Propose` and observing no rules-mismatch report (the harness prints `declared rules [...] !=
traced [...]` when the declared list is wrong). The `expect_fail` words (`pubbmo`, `puabmo`, `aamo`)
were confirmed by the same self-check run producing no mismatch for them.

## Cells

This test case holds 3 cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 2 ids are in `docs/renames.tsv`. Cell `halves` (the survivor, `edge-cases/circumfix-conditioned-halves`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `halves` | `edge-cases/circumfix-conditioned-halves` | [XAmple] a circumfix built as a cross product of two prefix halves and two suffix halves, each pairing conditioned on the stem edges. | unchanged |
| `crossprod` | `edge-cases/circumfix-cross-product-and-infix-drop` | [XAmple] a two-prefix by two-suffix circumfix cross product, and an infix rule that drops material. | `a`→`f`, `b`→`g`, `d`→`h`, `i`→`j`, `m`→`q`, `n`→`r`, `p`→`s`, `t`→`v`, `u`→`w` |
| `slot` | `edge-cases/circumfix-in-template-slot` | [XAmple] a circumfix rule that sits in an affix template slot. | `a`→`x`, `d`→`à`, `e`→`á`, `i`→`â`, `l`→`ã`, `m`→`ä`, `n`→`å`, `o`→`æ`, `t`→`ç`, `u`→`è` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (8 + 7 + 4 = 19 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Folded from

### Cell `crossprod`: `edge-cases/circumfix-cross-product-and-infix-drop`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

#### STAGING: circumfix-cross-product-and-infix-drop

##### Why this test case exists

Continues the circumfix-structural-composite census
(`docs/research/circumfix-composite-precedence-census.md`) with two constructs that pin two
distinct, previously-uncensused shapes:

1. **A genuine circumfix cross-product**: a `MorphologicalRule` (`mrCross`) whose 4
   `MorphologicalSubrule`s realize a 2-prefix (`pa-`/`ma-`) x 2-suffix (`-an`/`-in`) combination,
   one subrule per prefix-allomorph x suffix-allomorph pairing, mirroring the shape a
   FieldWorks/LCM `MoAffixProcess` cross-multiplies from two separately-declared allomorph sets.
   Every subrule classifies `Role::CircumfixPrefix` (leading AND trailing `InsertSegments` around
   the copied stem), so all 4 are individually admissible into `build_structural_composites`
   today. `subCrossBA`/`subCrossBB` are declared 3rd/4th (non-first), echoing census C1's own
   "declared later" reachability concern.
2. **A genuinely `Infix`-shaped allomorph that drops LHS material**: `mrInfixDrop`'s one subrule
   has a 3-part LHS whose final part is never copied into the RHS. `classify_affix` correctly
   reads this `Role::Infix` (an interior `InsertSegments` strictly between two `Copy` actions, no
   leading/trailing insert) rather than misclassifying it as `CircumfixPrefix` -- unlike census
   C1-C3, which were all about `classify_affix` misclassifying a genuinely-circumfix shape.
   The test case exposed that structural classification formerly excluded `Role::Infix` even when
   the allomorph drops LHS material. Such rules now move into structural-composite ownership and
   are removed from pre-expansion to avoid competing paths.

##### What it pins

- `batid` (bare root): a plain control.
- `pabatidan`/`pabatidin`/`mabatidan`/`mabatidin`: the four cross-product cells of `mrCross`
  (`subCrossAA`/`AB`/`BA`/`BB` respectively) -- see "Deviations from the original sketch" below
  for why each subrule's own conditioning is carried by its literal insert text alone, not a
  live environment gate.
- `bumat` (`mrInfixDrop`): the oracle/confirm side (`pg_parse::Morpher`) finds this analysis. The
  companion FST-reachability test,
  `rust/crates/pg-foma/tests/circumfix_cross_product_and_infix_drop_candidate_selection.rs`, shows
  this surface is reachable through `build_structural_composites`, with the rule classified as a
  structural candidate and excluded from pre-expansion. This `words.yaml` entry alone does not
  exercise the FST path at all, matching
  this repo's own documented limit for `assert_matches_oracle` (it only ever checks the
  oracle/confirm side).
- `pidatan`: a structurally-invalid negative control (does not begin with either `mrCross`
  prefix), pinning that the grammar rejects an unrelated form rather than over-admitting.

##### Deviations from the original sketch

The originating design sketch described `mrCross`'s per-subrule conditioning as literal
phonological environments ("root ends in i", "root starts with b/labial"), authored against a
single fixed root ("batid"). Two environment-encoding attempts were tried and abandoned during
authoring, both empirically (against the real `pg_parse::Morpher`, not by inspection alone):

1. **LHS-embedded `SegmentNaturalClass` constraints** on the stem's own first/last segment (a
   3-part `first`/`mid`/`last` split, with `first`/`last` constrained to specific classes for the
   axis-gated subrules). Empirically: the subrule with NO constraint (`ncAny` throughout) parsed
   correctly; every subrule with a real class constraint on `first` or `last` failed to parse at
   all (`signature: "-"`), even though "batid" trivially satisfies both intended classes (starts
   with "b", ends with "d").
2. **`RequiredEnvironments`/`LeftEnvironment`/`RightEnvironment`** on a single unsplit stem
   `PhoneticSequence`, mirroring `edge-cases/disjunctive-recheck`'s own proven suffix-rule
   pattern. Reading `pg-rules/src/validity.rs`'s own module doc (the W3.3 discontinuous-morph
   fix) surfaced why this cannot work for a circumfix: a rule that inserts both a prefix AND a
   suffix produces TWO separate contiguous `MorphRecord` runs for the SAME allomorph, and
   `environments_ok` is checked independently against EACH run's own span. A `RightEnvironment`
   meant to gate only the prefix side (checking the segment after the prefix run) still gets
   evaluated against the suffix run too (checking the segment after the *suffix*, i.e. past the
   end of the word) and fails there with nothing to match -- there is no way to declare "this
   environment applies to only one of a circumfix's two pieces" through this mechanism.

Given both real, proven mechanisms for asymmetric per-side conditioning either don't fire during
analysis for this shape (1) or apply to the wrong span of a discontinuous morph (2), `mrCross`'s 4
subrules are authored UNCONSTRAINED (identical `ncAny`-only stem patterns), matching
cell `non-first-allomorph` of `circumfix-infix-interior-action-precedence`'s own proven 2-subrule pattern exactly, just scaled to
4. The literal `pa`/`ma`/`-an`/`-in` insert text alone already uniquely discriminates which
subrule produced which of the 4 surface words at analysis time, so the test case still proves what
task 2 actually needs: all 4 cross-product cells are individually admissible into
`build_structural_composites` and reachable in the compiled net. The "genuinely combinatorial, not
2+2 independent choices" framing is preserved as a narrative property of the 4-subrule shape
itself (a lowering that only emitted 2+2 subrules rather than the full 2x2 product would be
missing `subCrossBB` outright, not merely misrouting an environment), rather than as a live
environment-conjunction gate. Gap 1's own environment/MPR-asymmetry semantics belong to the
`pg-grammar` cross-product lowering itself and are pinned there, not in this HC-XML-authored
front end.

The negative control word was authored as `pidatan` (matching the sketch) rather than reusing any
root material, since it already fails to begin with either `mrCross` prefix and needs no further
tuning.

##### Findings for unit 3

The companion tests establish four current properties: `bumat` remains reachable;
`mrInfixDrop` is a structural candidate; it is absent from the pre-expansion candidate set; and
the capability predicate no longer refuses the grammar merely because this dropping allomorph is
classified `Role::Infix`. Classification is evaluated per allomorph, so declaration order cannot
hide a later structural shape. Whether the real motivating grammar's more complex "mrule 166"
case behaves identically remains unverified here; this test case establishes the mechanism, not that
every Infix-with-drop grammar is otherwise within the tuned backend's capacity.

##### Reference discipline

**Reference: `pangloss` (this repo's own Rust engine), NOT the C# reference.** Authored fresh
for this task; `machine/src` (the C# reference's own source) was not widened into this worktree's
sparse `machine/conformance` checkout. Per `docs/conformance-staging-plan.md`'s oracle-discipline
note, this must be treated as `pangloss`-only ground truth until independently re-verified against
the C# reference.

##### Verification

Signatures captured by running a throwaway `pg-parse` test (`zz_throwaway_transcribe_cross_
product.rs`, deleted once transcription was done) driving `pg_parse::Morpher::parse_word` directly
over every word in this test case and printing each `word`/`invalid_shape`/`outcome.signature()`
(the conformance-grammars skill's own step-3 shortcut for a from-scratch `pg-cli`/`pg-foma` release
build). Final transcription run (`pg.ps1 -Mode test -Package pg-parse -TestTarget zz_throwaway_
transcribe_cross_product -- --nocapture`):

```
word="batid" invalid_shape=false signature="ROOT|batid"
word="pabatidan" invalid_shape=false signature="CROSS+ROOT|pabatidan"
word="pabatidin" invalid_shape=false signature="CROSS+ROOT|pabatidin"
word="mabatidan" invalid_shape=false signature="CROSS+ROOT|mabatidan"
word="mabatidin" invalid_shape=false signature="CROSS+ROOT|mabatidin"
word="bumat" invalid_shape=false signature="ROOT+INFIXDROP|bumat"
word="pidatan" invalid_shape=false signature="-"
```

transcribed verbatim into `words.yaml` above. See the PR/task report for the `cargo test -p
pg-parse --test conformance_fixtures_gate` pass/fail counts confirming this test case replays.

##### Graduation

##### Reference provenance (reconciled 2026-08-31)


ust/tools/oracle-conformance.ps1 ran hc-conformance.exe self-check (C# reference,
machine commit caa4ddde) directly against this test case's
grammar.xml + words.yaml: PASS -- every word's signature and traced 
ules: list matched. The
test case's words.yaml now carries # oracle-provenance: reference. Any "Reference discipline"
section below describes how this test case was originally authored, not its current verification
status.

### Cell `slot`: `edge-cases/circumfix-in-template-slot`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

#### STAGING: circumfix-in-template-slot

##### Why this test case exists

Pins a formerly unmeasured containment hole identified during backend-routing review. No existing
test case puts a genuinely circumfix-shaped `MorphologicalRule` (a subrule whose output is
`[InsertSegments, CopyFromInput, InsertSegments]`, classifying `Role::CircumfixPrefix` per
`crate::emit::rule_role`/`classify_affix`) inside an `<AffixTemplate>` `<Slot>`:
`suffixing-vowel-harmony (since removed)` keeps its own circumfix off-template, on a different part of speech, and
`fusional-realizational-morphology (since removed)`'s `mrCircumfixGeT` is loose/unordered at the Stratum level,
never template-referenced. This test case's `mrCircum` is reachable ONLY through
`templateMain`'s `slotMain` (deliberately NOT listed in the Stratum's own `morphologicalRules=`
attribute — `template-category-sharing`'s own proven finding is that Slot membership alone does
not create exclusivity; omitting the Stratum-level listing is what does).

The test case exposed two implementation assumptions that are now pinned by regression tests:
template slots must expand a circumfix into both insertion halves, and structural classification
must inspect every allomorph rather than only the first. The latter matters when an ordinary
allomorph precedes a circumfix allomorph in the same rule.

##### What it pins

- `lodi` (bare root): a plain control — `slotMain` is optional, so the bare root is valid with no
  slot filled.
- `talodien` (`mrCircum` occupying `slotMain`): the load-bearing word — a circumfix rule (`ta-...-
  en`) reachable only through the template. Before the fix, `TemplatedUnderlyingTokens` offered no
  matching proposal while the other two backends held. It now holds on all three backends because
  the template-slot chain preserves both circumfix insertions.
- `mulodi` (`mrOrdPfx` occupying the SAME slot): the control proving `templateMain` itself works
  correctly on every backend, including tuned, when the occupying rule is an ordinary
  (non-discontinuous) affix rather than a circumfix.
- `enlodi` (negative control, `expect_fail`): the circumfix's trailing material alone, with no
  matching leading piece — no subrule in `slotMain` produces this shape (a circumfix's two pieces
  are inseparable within one subrule application), so it has no valid derivation. Pins that the
  grammar doesn't over-generate a "half a circumfix" analysis.

##### Reference discipline

**Reference: the C# reference (`SIL.Machine.Morphology.HermitCrab.Tool`/`hc.dll`), run through
`machine/conformance/adapters/hc-dotnet-wrapper.sh`, cross-checked against `pangloss`
(`pg_parse::Morpher`, driven directly).** `machine/src` (the reference's own source) was widened into
this worktree's sparse `machine/conformance` checkout for this authoring session only
(`git -C machine sparse-checkout set conformance src`, narrowed back to `conformance` alone once
transcription was done — see the conformance-grammars skill's own oracle-discipline section), and
`dotnet build machine/src/SIL.Machine.Morphology.HermitCrab.Tool` succeeded (dotnet 10.0.302). Both
runs agreed on every word's status and signature.

##### Verification

C# reference run (`hc-dotnet-wrapper.sh batch grammar.xml words.txt out.tsv`):

```
0	lodi	99	ok	ROOT|lodi
1	talodien	27	ok	CIRCUM+ROOT|talodien
2	mulodi	2	ok	ORDPFX+ROOT|mulodi
3	enlodi	1	ok	-
```

Cross-checked against `pg_parse::Morpher` via a throwaway `pg-parse` test
(`zz_throwaway_transcribe_new_fixtures.rs`, deleted once transcription was confirmed), run via
`pg.ps1 -Mode test -Package pg-parse -TestTarget zz_throwaway_transcribe_new_fixtures`. Both
references agree exactly; the C# output above is transcribed verbatim into `words.yaml`.

`pg.ps1 -Mode test -Package pg-parse -TestTarget conformance_fixtures_gate` confirms this test case
replays inside the default suite. `pg.ps1 -Mode test -Package pg-foma -TestTarget
faithfulness_coverage_gate -Filter report_faithfulness_coverage -NoNextest` reports this test case's
containment outcomes; the gate's own `FaithfulnessRequirement::NonVacuity` reads failures without
breaking the build on them. Isolated per-fixture measurement (a throwaway `pg-foma` test calling
`crate::faithfulness_coverage::observe_fixture_containment` directly, deleted after reporting) found:

```
=== staging:edge-cases/circumfix-in-template-slot ===
kinds: [Affixation, UnorderedMorphRuleApplication, NaturalClassDefinition]
  plan-composed: Held
  tuned-surface-probed: Held
  templated-underlying-tokens: Failed { word: "talodien", detail: "word \"talodien\": oracle identity (morphemes=[0, 2], root_index=1) required multiplicity 1, proposal set offered 0" }
```

The block above records the pre-fix measurement. After the fix, no containment-failure triple is
expected for this test case; the committed regression test asserts the proposal directly.

##### Graduation

##### Reference provenance (reconciled 2026-08-31)


ust/tools/oracle-conformance.ps1 ran hc-conformance.exe self-check (C# reference,
machine commit caa4ddde) directly against this test case's
grammar.xml + words.yaml: PASS -- every word's signature and traced 
ules: list matched. The
test case's words.yaml now carries # oracle-provenance: reference. Any "Reference discipline"
section below describes how this test case was originally authored, not its current verification
status.
