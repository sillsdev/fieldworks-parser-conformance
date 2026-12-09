# right-to-left-segments-environment

A right-to-left iterative rewrite rule whose subrule has a literal right context: "a" becomes "e"
only when the next segment is "y". The context is the segment "y" (what an `IPhSimpleContextSeg`
lowers to).

- `ey`: ROOT1 ("ay" underlying) with "a" rewritten to "e" because "y" follows.
- `a`: ROOT2, unchanged; no "y" follows, so the rule does not fire.
- `ay`: `expect_fail`. ROOT1's raw underlying shape is not a surface form, because the rule is
  obligatory wherever its context matches.
- `e`, `y`: `expect_fail`; no root produces either.

Graduated from PanGloss staging into this suite. The grammar was once authored with an inline
`<Segments>` literal in the environment, a shape FieldWorks cannot write (README row 1); it is now
the plain segment.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `se` | `edge-cases/right-to-left-segments-environment` | a right-to-left iterative rewrite gated on one literal segment to its right (5 words). | unchanged |
| `bq` | `edge-cases/right-to-left-bounded-quantifier-rewrite` | 2 cells in one grammar, each with its own rules and words. `bounded-quantifier`: right-to-left rewrites with a bounded repetition in their environment, one with a single child and one with a two-child group (sillsdev/PanGloss#45); `anchor-environment`: a spreading rule whose reach depends on the scan direction. | `a`→`g`, `b`→`h`, `c`→`j`, `d`→`k`, `e`→`l`, `f`→`m`, `o`→`n`, `t`→`p`, `u`→`v` |
| `mr` | `edge-cases/right-to-left-metathesis-reversal` | a right-to-left metathesis where the left switch names the later group, as FieldWorks writes it, with a root whose two switch windows overlap so the direction changes the surface. | `q`→`w`, `r`→`x`, `s`→`z`, `t`→`à` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-12-10-2).

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `right-to-left-bounded-quantifier-rewrite` (cell `bq`)

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 2 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bounded-quantifier` | `edge-cases/right-to-left-bounded-quantifier-rewrite` | right-to-left rewrites with a bounded repetition in their environment, one with a single child and one with a two-child group. | unchanged |
| `anchor-environment` | `edge-cases/right-to-left-anchor-environment` | a spreading rule whose reach depends on the scan direction. | `a`→`b`, `e`→`f` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

#### Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

##### Cell `bounded-quantifier`: former README of `right-to-left-bounded-quantifier-rewrite`

##### right-to-left-bounded-quantifier-rewrite: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### STAGING: right-to-left-bounded-quantifier-rewrite

###### Why this test case exists

`docs/conformance/representative-typology-basis.md` S1.2.2 identifies additional in-scope
`RightToLeftRewrite` pattern shapes as a genuine gap: the 3 already-covered RTL test cases
(`rtl_plain_rule`/`rtl_feature_environment_swap`/`rtl_deletion`, per design.md's own citation) never
exercise a `PatternNode::Quantifier` node anywhere in the rule's own LHS/RHS/environment. This
test case pins the `Quantifier`-in-environment case specifically (directional stress/harmony rule
scanning with a bounded lookahead window, per the metrical-stress-typology citations in the research
doc):

1. **The structural characterization.** `pg-foma::capability::rtl_reversal_construction_attempted`
   re-runs `crate::replace::pattern_slots` over this rule's own LHS/RHS/environment. Contrary to
   this test case's ORIGINAL premise (see "A correction" below), it finds the bounded
   `OptionalSegmentSequence` (in the subrule's own `RightEnvironment`) SUPPORTED --
   `RightToLeftRewriteDetail::reversal_construction_attempted == true`.
2. **The capability gate's own (already-correct) `ConfirmOnly` verdict.**
   `RightToLeftRewriteFaithfulReversalPredicate`
   (`right-to-left-rewrite.faithful-reversal-construction`) returns `ConfirmOnly` via
   `best_case_across_backends_for_grammar` for this grammar -- NOT `Refuse`.
3. **The reference's own correct, bound-aware behavior.** `pg_parse::Morpher` correctly applies the
   alternation exactly up to (and not beyond) the bounded quantifier's own `max="2"` -- see "What it
   pins" below.

###### A correction to the research doc's own premise

The earlier research premise grouped `Quantifier` with other RTL gaps, but the
current lowering accepts both bounded and genuinely unbounded alpha-free quantifiers in RTL
patterns. This test case's bounded-in-environment shape therefore has the expected `ConfirmOnly`
verdict, not `Refuse`, and is a useful conformance witness that the already-correct RTL
propose-and-confirm pipeline handles quantifier environments. The quantifier case is closed; any
remaining RTL pattern-shape gaps are separate from this test case.

###### What it pins

- `acet`/`ecct`: ROOT1/ROOT2's correctly-rewritten surface forms, exercising 0 and (saturating) 2
  intervening consonants respectively -- the bound is genuinely reachable, not vacuously satisfied
  only at 0.
- `accct`: ROOT3's surface form, UNCHANGED from its own underlying shape -- 3 intervening consonants
  is one past the bound, so the obligatory rule correctly does NOT fire. The load-bearing negative
  witness that the quantifier is genuinely bounded, not silently unbounded.
- `acat`/`acct`: **`expect_fail: true`** each -- ROOT1/ROOT2's own RAW, un-rewritten underlying
  shapes, queried directly as surface strings. Since the rule is obligatory wherever its environment
  matches, these strings are NOT valid surface forms for their respective roots at all (proving the
  rule genuinely fires, rather than being vacuously inapplicable).

###### Reference discipline

**Reference: `pangloss` (this repo's own Rust engine), NOT the C# reference.** Authored fresh for
this task; `words.yaml` signatures captured by driving `pg_parse::Morpher::parse_word_opts` directly
over every word (a throwaway test, deleted after transcription -- see "Verification").

###### Verification

Signatures were captured via a throwaway test (`rust/crates/pg-foma/tests/zz_throwaway_sig_dump.rs`,
deleted after transcription) driving `pg_parse::Morpher::parse_word_opts` directly over every word in
`words.yaml`, using the SAME grammar this directory's `grammar.xml` ships. An early all-featureless
draft (matching `subrule-morphosyntactic-gating`'s own identical finding) produced bracket-collapsed
signatures until a fully-specified `PhonologicalFeatureSystem` was added -- see grammar.xml's own G2a
comment. Cross-checked in-repo by `rust/crates/pg-parse/tests/conformance_fixtures_gate.rs`'s
`all_discovered_fixtures_match_oracle` test (dual-root discovery, default `cargo test --workspace`
suite) -- that test is what actually gates CI. The capability-gate `ConfirmOnly` verdict is
additionally pinned directly by `rust/crates/pg-foma/tests/
cover_right_to_left_bounded_quantifier_rewrite.rs`, whose
`capability_gate_confirms_only_for_bounded_quantifier_in_rtl_environment` asserts
`best_case_across_backends_for_grammar` returns `CompileDecision::ConfirmOnly`, and which separately
re-derives every word's reference analysis as an explicit regression gate -- this is the test that
should FAIL (prompting deliberate review) the day this shape either regresses to `Refuse` or is
promoted to `Admit`.

###### Graduation

###### Reference verification (update)

Re-verified against the C# reference (hc.dll, via `hc-conformance.exe` self-check): both
signatures match exactly, and the `rules: []` fields for `acet`/`ecct` have been filled in from the
reference's own trace (`[prRtlBq]` for both). `words.yaml`'s header now reads
`oracle-provenance: founding-oracle`.

###### Coverage-tag correction (post-G9)

`constructs.txt` row 30 (`sillsdev/machine` PR #465, "G9") added
`"RewriteRule direction (Dir): right-to-left"` as this construct's own dedicated row. `words.yaml`'s
`exercises:` entries here previously read the bare characteristic name `"RightToLeftRewrite"`, which
is NOT a `constructs.txt` row id and therefore matched nothing in
`conformance_coverage::construct_ids_for`'s byte-for-byte cross-check -- the tag silently contributed
zero coverage despite this test case genuinely exercising the construct. Fixed to the exact row-30
string; no signature, `parses:`, or ground truth changed.

###### Second rule: a two-child quantifier group (sillsdev/PanGloss#45)

`prRtlBq2` rewrites `o` to `u` before `(c d){1,2} t`: a bounded group with two children, on segments `o`, `u` and `d` that `prRtlBq` never touches, so the words above are unchanged. `ucdt` and `ucdcdt` pin one and two pairs, `ocdcdcdt` pins the bound, and `odct` (d before c) pins the order of the children, which a reversal that kept them in document order would get wrong. PanGloss staged this as its own test case (`right-to-left-multi-child-quantifier-rewrite`, rows verified at c2454760); it is carried here instead, because this grammar already has a right-to-left rewrite with a quantifier group and the new rule changes none of its words. The staged rows replayed at ba6dfa10 with the letters renamed (a to o, e to u). Producibility is read from `HCLoader.LoadPatternNode`, not round-tripped.

### `right-to-left-metathesis-reversal` (cell `mr`)

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

### STAGING: right-to-left-metathesis-reversal

#### Why this test case exists

`docs/conformance/representative-typology-basis.md` S1.2.4 names `Dir::RightToLeft` metathesis as a
genuine gap: `crate::replace::compile_metathesis_rule` used to return `Ok(None)` unconditionally for
any non-`LeftToRight` rule (an honest scope boundary, module doc's "Scope" section, never a wrong
compile). `docs/conformance/needs-decision-resolutions.md` row 8 resolved this **PROVABLE -- build
it**: the same mirror-and-reverse construction `compile_rtl_branch_net` already uses for RTL
*rewrite* rules (`openspec/changes/compile-right-to-left-rewrites`) is not rewrite-specific -- it
operates on `Vec<Slot>` and `Fsm`, and transfers directly. `openspec/changes/
plan-construct-coverage-completion` task 4.6 built it: mirror the pattern (`reversed_slots`), remap
`left_switch`/`right_switch` to their mirrored indices, run the existing swap construction on the
mirror, `fsm_reverse` the result, and `fsm_union` with the plain net -- see `rust/crates/pg-foma/src/
replace.rs`'s module doc ("Metathesis" section) for the full construction and
`crate::capability::MetathesisFaithfulSwapPredicate`'s doc for the disposition.

1. **The structural characterization.** `crate::capability::metathesis_swap_construction_attempted`
   no longer gates on `Dir::LeftToRight` at all (task 4.6's own change) -- the structural admission
   floor (resolvable owning table, `left_switch != right_switch` both in bounds, whole pattern a
   shape `crate::replace::pattern_slots` accepts with no `Slot::Alpha`/`Slot::Repeat` occurrence) is
   now Dir-agnostic, exactly mirroring `rtl_reversal_construction_attempted`'s own convention for
   ordinary rewrite rules. This grammar's own `MetathesisDetail::swap_construction_attempted`
   characterizes `true`.
2. **The capability gate's own verdict.** `MetathesisFaithfulSwapPredicate`
   (`metathesis.faithful-swap-construction`) returns `ConfirmOnly` for this grammar -- the SAME
   verdict `RightToLeftRewriteFaithfulReversalPredicate` gives RTL rewrite rules, for the identical
   reason: the compiled relation (`plain ∪ reverse(mirror)`) is a proven SUPERSET of the true RTL
   relation, sound under propose-and-confirm, never proven exact -- so never `Admit`.
3. **The reference's own recall**, contained in the FST proposer's candidate set -- see "What it pins"
   below.

#### Empirical finding: `pg_rules::metathesis` is direction-blind for an overlapping switch window

While authoring this test case, a throwaway probe (`rust/crates/pg-foma/tests/
zzz_scratch_metathesis_dir_probe.rs`, deleted after the finding was recorded) declared the SAME
two-adjacent-same-class-switch `MetathesisRule` twice, once `Dir::LeftToRight` and once
`Dir::RightToLeft`, and called `pg_rules::metathesis::synthesize` directly on an OVERLAPPING-window
input ("pqp", where positions 0-1 and 1-2 both match the switch pattern). Both declarations
synthesized identically ("qpp", the LEFTMOST window's swap) -- `pg_rules::metathesis`'s own
`match_candidates` (`rust/crates/pg-rules/src/metathesis.rs`) sorts candidates ascending
(leftmost-first) REGARDLESS of `rule.dir`, and `synthesize_with_pattern`'s application loop always
takes the first (i.e. leftmost) candidate from that sorted list. This is the SAME empirical shape
`rust/crates/pg-foma/tests/phase_c_right_to_left.rs`'s own top doc found (**before** its own fix) for
ordinary `Iterative` rewrite rules -- direction-blind pick-order, not direction-aware.

This grammar's own two lexical entries ("qs"/"rt") each have exactly ONE valid switch window (no
overlap), so the empirical direction-blindness above never affects what THIS test case's reference
recalls -- `Dir::RightToLeft` and `Dir::LeftToRight` would give byte-identical reference behavior for
these two words. That is a deliberate, honest choice: this test case's job is the Stage-2 containment
obligation (reference recall ⊆ FST propose), which holds regardless of whether the reference happens to be
direction-aware or -blind for the words it is asked about. The complementary "the FST construction
itself genuinely differs from compiling as if `LeftToRight`" witness -- which DOES need an
overlapping-window scenario -- lives as a bare-automaton, oracle-free test in `rust/crates/pg-foma/
tests/phase_c_metathesis.rs` (mirroring `tests/phase_c_right_to_left.rs`'s own "aa -> b" worked
example), not in this conformance test case.

#### What it pins

- `sq`/`tr`: ROOT1/ROOT2's correctly-metathesized surface forms (two independent roots, so the
  negative controls below are a genuine cross-contamination check, not merely "no root has this
  shape at all").
- `qs`/`rt`: **`expect_fail: true`** each -- ROOT1/ROOT2's own RAW, un-metathesized underlying
  shapes, queried directly. Since metathesis is obligatory wherever the pattern matches, these are
  NOT valid surface forms for their respective roots (proving the rule genuinely fires).
- `sr`/`tq`: **`expect_fail: true`** each -- the two OTHER combinations of SwitchA={q,r} x
  SwitchB={s,t} this rule's own pattern could match against some root, but neither ROOT1 nor ROOT2
  has this shape. Mirrors `phase_c_metathesis.rs`'s own LeftToRight
  `metathesis_multi_member_classes_transpose_precisely_not_naively` precision witness, now checked
  against the conformance reference under `Dir::RightToLeft` too.

#### Reference discipline

**Reference: `pangloss` (this repo's own Rust engine), NOT the C# reference.** Authored fresh for
this task; `words.yaml` signatures captured by driving `pg_parse::Morpher::parse_word_opts` directly
over every word (a throwaway test, `rust/crates/pg-foma/tests/zz_throwaway_sig_dump.rs`, deleted
after transcription).

#### Verification

Signatures transcribed verbatim from the throwaway dump above, using the SAME `grammar.xml` this
directory ships. Cross-checked in-repo by `rust/crates/pg-parse/tests/conformance_fixtures_gate.rs`'s
`all_discovered_fixtures_match_oracle` test (dual-root discovery, default `cargo test --workspace`
suite) -- that test is what actually gates CI. The capability-gate `ConfirmOnly` verdict and the
FST-proposer containment (every reference analysis above is a member of
`crate::replace::compile_metathesis_rule`'s own compiled candidate set) are additionally pinned
directly by `rust/crates/pg-foma/tests/phase_c_metathesis.rs`'s dedicated `Dir::RightToLeft`
containment witness, which re-derives every word's reference analysis as an explicit regression gate.

#### Reference verification (update)

Re-verified against the C# reference (hc.dll, via `hc-conformance.exe` self-check): both
signatures match exactly, and the `rules: []` fields for `sq`/`tr` have been filled in from the
reference's own trace (`[mrRtlReversal]` for both). `words.yaml`'s header now reads
`oracle-provenance: founding-oracle`.

#### Update: overlapping windows (issue 7)

The classes are now A = {q,r} and B = {r,s,t}, and ROOT3 `qrs` has two overlapping windows, q+r and r+s. At ba6dfa10 `rightToLeftIterative` swaps r+s and gives `qsr`; `leftToRightIterative` swaps q+r and gives `rqs`, so the direction is observable (checked by changing the attribute: `qsr` and `rqs` trade places). The earlier belief that the engine picks the leftmost window whatever the direction does not hold for HermitCrab. The rust paths cited above belong to PanGloss and were dropped from `grammar.xml` and `words.yaml`.

### Former producibility notes

The `fieldworks_producible_notes` of the absorbed test cases, which the merged `words.yaml` cannot carry (it keeps one string, the survivor's).

- `right-to-left-bounded-quantifier-rewrite`: The second rule (prRtlBq2, ucdt and the words after it) has a PhIterationContext (minimum 1, maximum 2) whose member is a PhSequenceContext of two simple contexts, which HCLoader LoadPatternNode loads as a Quantifier over a Group. Not round-tripped through FieldWorks, so no witness is claimed.

### Former comments

The comments of the words.yaml headers and grammar.xml files before the merge, which the merged files do not carry (ids and letters are the former ones; the cell table translates them).

#### `right-to-left-segments-environment`
words.yaml header: Verified against the C# founding oracle (hc.dll, via hc-conformance self-check). The right context was once an inline literal <Segments> node (a PanGloss lowering shape); it is now the single segment "y", and all five words keep their signatures.
grammar.xml comment: A right-to-left iterative rewrite rule with a literal right context. One phonological rule, multipleApplicationOrder="rightToLeftIterative": "a" becomes "e" only when the next segment is "y". The context is the segment "y" itself, which is what a FieldWorks rule context that names one phoneme (an IPhSimpleContextSeg) lowers to. Invented VC roots only, no natural-language lexemes.

#### `right-to-left-bounded-quantifier-rewrite`
grammar.xml comment: Synthetic construct-shaped mimic (docs/conformance/representative-typology-basis.md S1.2.2 - "Right-to-left rewrite: additional in-scope pattern shapes"). Invented VC(C)C roots only, no natural-language lexemes. Representative typological pattern: directional (right-to-left-scanned) phonological rule application, most commonly attested in stress-assignment/syllabification systems (end-rule-right/iterative-right-to-left foot construction is one of the two basic parameters in every metrical-stress typology, Hayes 1995 *Metrical Stress Theory*; WALS Ch. 15 "Weight-Sensitive Stress") and in right-to-left iterative vowel harmony/deletion (a standard case study in directional rule-ordering; see the research doc's own citations) - here combined with a BOUNDED (finite, max=2) quantifier group in the rule's own environment, mirroring a bounded extrametricality/ lookahead window in a metrical-stress-style system. Structural shape: one PhonRuleDef, multipleApplicationOrder="rightToLeftIterative", whose subrule's own RightEnvironment contains a Quantifier node (`<OptionalSegmentSequence min=0 max=2>`, a BOUNDED optional-group, not the DTD's -1/unbounded sentinel) before a trigger segment. CORRECTION TO THE RESEARCH DOC'S OWN PREMISE (discovered while authoring this fixture): S1.2.2 assumed a Quantifier node anywhere in an RTL rule's own LHS/RHS/environment is still an excluded shape. That holds for NEITHER bound: `crate::replace::pattern_slots` (rust/crates/pg-foma/src/replace.rs) accepts a well-formed alpha-free quantifier whether it is genuinely UNBOUNDED (min=1 max=-1 in the rule's own LHS, the shape `rust/crates/pg-foma/src/capability.rs`'s own `right_to_left_predicate_confirm_only_for_unbounded_quantifier_shaped_rule` unit test probes) or BOUNDED in the rule's own environment, as built here (per `compile-bounded-fst-quantifiers`'s own `Slot::Repeat` support), so this rule's own `RightToLeftRewriteDetail::reversal_construction_attempted` characterizes `true` and `RightToLeftRewriteFaithfulReversalPredicate` returns `ConfirmOnly`, not `Refuse` (see the paired rust/crates/pg-foma/tests/cover_right_to_left_bounded_quantifier_rewrite.rs regression test, and this directory's STAGING.md for the full account). This fixture is therefore NOT one of the three honestly-refused shapes this task's other three fixtures pin - its job is to pin the ALREADY-CORRECT ConfirmOnly verdict plus the oracle's (pg_parse::Morpher) own correct, direction- and bound-aware analysis of every word below.
grammar.xml comment: G2a discipline (`conformance-staging/edge-cases/mpr-gated-exception`'s own authoring note, re-confirmed empirically while authoring THIS fixture): every segment needs a feature bundle that FULLY and UNIQUELY distinguishes it from every other segment, or a phonological-subrule reversal collapses feature-identical segments into a bracketed alternates class (e.g. "[aect]") instead of the literal input string.
grammar.xml comment: Second rule, on segments the first rule never touches (o, u, d): the same shape with a quantifier group of TWO children, (c d){1,2} t. A reversal that left the two children in document order would read the group as d then c.
grammar.xml comment: Spreading rule: "a" becomes "e" immediately after an "e". Applied iteratively, each rewrite can feed the NEXT candidate position's own left environment, so the scan direction decides how far the spread reaches in a single pass, unlike prRtlAnchor above, whose anchored environment can only ever match once regardless of direction: that is why prRtlAnchor alone never evidenced this fixture's own headline multipleApplicationOrder value, and why ROOT3 exists to give it a rule where direction actually changes the result.

#### `right-to-left-metathesis-reversal`
words.yaml header: Graduation rechecks complete word/status/signature multiplicities and rule traces. Earlier provenance comments below describe the original authoring history. Synthetic construct-shaped probe. Rows were replayed at sillsdev/machine ba6dfa106 (#615 tip).
grammar.xml comment: Right-to-left metathesis whose switches are two-member natural classes, A = {q,r} and B = {r,s,t}. The classes share r on purpose. ROOT1 (qs) and ROOT2 (rt) each have exactly one switch window, so the direction cannot change their surface. ROOT3 (qrs) has two overlapping windows: q+r, which is A then B, and r+s, which is also A then B, sharing r. HermitCrab applies the window nearest the rule's start: rightToLeftIterative swaps r+s and gives qsr, leftToRightIterative swaps q+r and gives rqs. Only ROOT3 tells the two directions apart. Each segment has its own value of one feature, so no two segments are feature-identical.
