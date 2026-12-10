# optional-template-composite

Affix template slots, two cells in one grammar: optional and mandatory slots over templates that share a part of speech, and a suffix shared by templates of different parts of speech.

## Cells

This test case holds 2 cells in one grammar, folded in wave-2026-12-10-5 (fpc#177). The survivor keeps its id; the other 1 id is in `docs/renames.tsv`. Cell `composite` (the survivor) keeps its letters, ids and rule ids; the absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar has no feature system and no `cell` feature: the cells are kept apart by their parts of speech (`posAweti` for `composite`, `posN`/`posTv`/`posIv`/`posA` with the `_sharedsuffix` id for `sharedsuffix`) and by disjoint letters.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `composite` | `edge-cases/optional-template-composite` | optional and mandatory template slots over three templates sharing one part of speech, a vacuous mandatory slot (two analyses for a bare root), a truncation rule and a non-ASCII root (11 words) | unchanged |
| `sharedsuffix` | `edge-cases/shared-template-unconstrained-suffix` | a template with a mandatory suffix shared by roots of different parts of speech, the suffix carrying no required features (10 words) | `d`→`b`, `i`→`f`, `k`→`g`, `m`→`h`, `t`→`j`, `v`→`q` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (11 + 10 = 21 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour labels. No status.yaml row names either case.

## Folded from

### Cell `composite`: `edge-cases/optional-template-composite`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

#### optional-template-composite: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

#### STAGING: optional-template-composite

##### Why this test case exists

Mimics the **composite-explosion** pathology named in `docs/conformance-staging-plan.md`'s pathology
catalog, at deliberately miniature scale (8 roots / 3 templates / 6 rules vs. that reference corpus's
855 roots / 47 fusion-eligible rules — see
`docs/fst-plan/morphotactic-composite-pruning.md`'s 2026-07-18 "end-to-end result" section for
the measured finding this pins). The plan doc is explicit that a miniature version is the intended
scope here: "the point is exercising the code paths (pruning automaton, struct composites, fusion
classes), not reproducing the blow-up."

Three sub-pathologies, all mechanically checkable at Morpher-correctness level without needing
foma/emit scale:

1. **Composite-explosion structure**: three `AffixTemplate`s share one `requiredPartsOfSpeech`
   (`posAweti`) on an `Unordered` stratum, mostly-optional slots — the same shared-category idea as
   this repo's own `template-category-sharing` test case, widened to 3 templates and a genuinely
   mandatory slot.
2. **Vacuous (zero-morph) rules in MANDATORY slots** — the recall trap in the morphotactic-pruning
   automaton that `docs/fst-plan/morphotactic-composite-pruning.md` names directly. `mrVacuous`
   occupies template2's one non-optional slot; its `MorphologicalOutput` is pure `CopyFromInput`,
   changing nothing in the surface string. `monu` (bare root) and `monu` (via template2 with ONLY
   the mandatory `mrVacuous` slot filled) are surface-identical but are two DISTINCT valid analyses.
   An engine/pruning-automaton that treats a silent-output rule as prunable-because-optional-looking
   loses this second analysis outright.
3. **Truncation-shaped rules (structural-composite path)**: `mrTrunc` drops a literal trailing
   segment from the copied stem rather than only appending to it — the same mechanism as
   `machine/conformance/edge-cases/truncate-morphotactic`'s `mruleTruncTrail`.

Plus **non-ASCII multi-codepoint glyphs in root spellings** (the tokenization-bug family): `eToa`'s
root is spelled with U+02BC MODIFIER LETTER APOSTROPHE (ʼ), exercised through a real affixed
derivation (`katoʼata`), not just a bare-tokenization smoke test.

All lexemes (`sipu`, `monu`, `waru`, `toʼa`) are invented; none are
copied from the real (gitignored, uncommitted) reference corpus.

##### What it pins

- `monu` has **two** distinct analyses (bare, and template2-with-only-`mrVacuous`) — the load-bearing
  assertion for the vacuous-mandatory-slot recall trap. (Empirically, this generalizes: EVERY
  posAweti root gets this same extra silent analysis via template2 alone, since all three templates
  share one `requiredPartsOfSpeech` — so `sipu`/`waru`/`toʼa`'s own bare-root rows carry two analyses
  each too, not just `monu`'s. `monu` is called out in the pathology description because it is the
  cleanest single illustration, not because it is uniquely affected.)
- `pimonu` / `monuki` / `pimonuki` exercise template2's mandatory slot combined with each optional
  slot independently and together.
- `warmo` / `warmolu` exercise the truncation-shaped rule alone and combined with an ordinary suffix.
- `toʼa` / `katoʼata` exercise the non-ASCII glyph bare and through a real derivation.

##### A finding this test case required: templates must be made self-contained

An earlier draft listed every rule (`mrOpt1`...`mrOpt5`, `mrVacuous`, `mrTrunc`) in the Stratum's own
`morphologicalRules=` attribute, in addition to each rule's own template `Slot`. Measured
consequence: templates could recursively cross-compose (the same engine behavior found independently
while authoring `template-category-sharing` — see that test case's own `STAGING.md` section on
this for the full mechanism citation). Concretely, `mrOpt3` (nominally "template2's own slot 1")
turned out to also be reachable as a free-standing rule WITHOUT template2's mandatory `mrVacuous` at
all, and several affixed words (`kasiputa`, `katoʼata`) produced the SAME signature two, four, or
eight times over (genuinely distinct internal derivation orders that happen to serialize identically)
— noise that would have buried this test case's actual pin under an unrelated, harder-to-explain
phenomenon. Fixed by omitting the Stratum's `morphologicalRules=` attribute entirely (see
`grammar.xml`'s own `Stratum` comment) so every rule is reachable ONLY through its own template.
Re-verified: every affixed word now has exactly one signature; only the deliberately-bare-root words
(where template2's silent slot genuinely is a second, distinct, intended analysis) carry two.

##### What this test case deliberately does NOT attempt

This test case pins Morpher-level (`pg_parse`) parse correctness only. It does **not** reproduce or
assert on the actual composite-generation/pruning-automaton COST behavior (`pg_foma::emit`,
`pg_foma::morphotactics`) that motivated the real reference-corpus investigation — doing so at any
representative scale would defeat the point of a small, committed, non-ignored, always-green test case.
A future `pg-foma`-level test loading this same `grammar.xml` to exercise `emit()`/pruning directly
(checking it doesn't crash and reports the expected `Tier`) would be a natural, separately-scoped
follow-up; not built as part of this task (see the task's final report for what was and wasn't done).

##### Reference discipline

**Reference: `pangloss` (this repo's own Rust engine), NOT the C# reference.** Authored fresh for
this task; `words.yaml` signatures captured by driving `pg_parse::Morpher::parse_word` directly (a
throwaway in-repo test — see "Verification" below). Per `docs/conformance-staging-plan.md`'s
oracle-discipline note, machine acceptance must re-verify against the C# reference before
graduation.

##### Verification

Signatures were captured via a throwaway test driving `pg_parse::Morpher::parse_word` directly over
every word in `words.yaml` (equivalent to `pangloss batch grammar.xml words.txt out.tsv`'s signature
column, without needing a release build of the `pg-cli` binary — a from-scratch release build in
this task's environment took over 30 minutes under heavy concurrent load and was abandoned in favor
of a debug-profile `pg-parse` test driving the same engine). Output transcribed into `words.yaml`
above. Cross-checked in-repo by `rust/crates/pg-parse/tests/conformance_fixtures_gate.rs`'s
`all_discovered_fixtures_match_oracle` test (dual-root discovery, default `cargo test --workspace`
suite) — that test is what actually gates CI; the throwaway dump test was deleted after transcription.

##### Reference verification (update)

hc.dll originally could not even LOAD this grammar: `mrTrunc`'s `MorphologicalInput` had a second
`PhoneticSequence` (the truncated `<Segment segment="cU" />`) with no `id` attribute. hc.dll's own
`AnalysisMorphologicalTransform` constructor builds `lhs.ToDictionary(p => p.Name)`, and while a
single `null`-named entry does not itself collide, the surrounding compile path
(`AffixTemplate.CompileAnalysisRule` -> `AnalysisAffixTemplateRule`) threw with
"Could not compile affix template named template3" for this shape; giving that `PhoneticSequence` an
explicit `id="stemTruncDrop"` (matching `machine/conformance/edge-cases/truncate-morphotactic`'s own
convention of naming every part of a multi-part `MorphologicalInput`, even ones never referenced by
`MorphologicalOutput`) fixed it, with no linguistic content change. Re-verified against the C#
reference (hc.dll, via `hc-conformance.exe` self-check): every signature in this test case
matches exactly, including the `monu`/vacuous-slot double analysis and the truncation words --
`words.yaml`'s header now reads `oracle-provenance: founding-oracle`.

##### Graduation

##### Also depended on by task 7.7 (added 2026-08-03)

This is **complete-template exercise 2** of the first `Morphotactics -> BoundaryCleanup` vertical
slice, `rust/crates/pg-foma/tests/morphotactics_boundary_cleanup_slice.rs` (task 7.7 of
`openspec/changes/cleanup-and-recipe-parity`). It replaced `recipe-template-generic`, which the
dossier originally named but which ABORTS the test process and so cannot host a gate at all — see
`docs/fst-plan/subrecipes/morphotactics.md`'s exercise 2 for that finding.

Its load-bearing row there is `monu`: the bare root and the mandatory-but-silent `mrVacuous` slot must
be TWO distinct identities of one surface, distinguished by their morpheme sequence. The gate also
pins the whole-fixture shape — the silent slot doubles exactly the four bare roots and nothing else.

That gate reads every expected count OUT OF the `parses:` rows in this directory's `words.yaml` — it
hand-derives nothing — so editing a word entry here changes what it asserts. If you add, remove, or
re-count a `parses:` row, re-run that gate as well as `conformance_fixtures_gate`.

Its words.yaml header comments before the fold:

```
# Graduation rechecks complete word/status/signature multiplicities and rule traces.
# Earlier provenance comments below describe the original authoring history.
# composite-explosion reference corpus's pathology mimic -- see STAGING.md and grammar.xml's own
# header comment (and docs/fst-plan/morphotactic-composite-pruning.md's 2026-07-18 end-to-end
# result section for the measured finding this pins). Verified against the C# founding oracle
# (hc.dll, via hc-conformance.exe self-check) after the grammar was fixed to be loadable (the
# truncated PhoneticSequence in mrTrunc's MorphologicalInput needs an explicit id): every signature
# below matches exactly.
#
# Authoring note: the "vacuous mandatory slot creates a second, silent analysis" pin turned out to
# generalize further than first assumed -- EVERY root on posAweti (not just "monu") gets this extra
# silent analysis via template2 alone, since all three templates share one requiredPartsOfSpeech.
# Bare-root words below (sipu/monu/waru/toʼa) each carry two analyses accordingly. A separate, related
# issue this same authoring pass found and fixed: template rules ALSO listed in the Stratum's own
# morphologicalRules= attribute let templates recursively cross-compose (e.g. template1's rules
# combining with template2's mrVacuous in more than one internal order, producing several
# textually-identical duplicate signatures for one word) -- fixed by omitting that attribute
# entirely (see grammar.xml's own Stratum comment, and template-category-sharing/words.yaml's header
# for the same underlying engine behavior found independently while authoring that fixture). Once
# templates are self-contained, every AFFIXED word below (kasiputa/pimonu/monuki/pimonuki/warmo/
# warmolu/katoʼata) carries exactly one clean signature.
```

Its grammar.xml comments before the fold:

```
composite-explosion reference corpus's pathology mimic (docs/conformance-staging-plan.md's
         pathology catalog; see also docs/fst-plan/morphotactic-composite-pruning.md's 2026-07-18
         end-to-end result section for the measured finding this pins). That reference corpus: 855
         roots x 47
         fusion-eligible rules across several mostly-optional AffixTemplates on an Unordered
         stratum - a combinatorial composite-generation/pruning-automaton stress case, NOT
         reproduced at scale here (this fixture has 8 roots / 3 templates / 6 rules, deliberately
         miniature per the plan doc's own instruction: "the point is exercising the code paths...
         not reproducing the blow-up"). Three pathologies pinned at fixture-correctness (Morpher)
         level, all mechanically checkable without needing foma/emit scale:
           1. Several mostly-optional AffixTemplates sharing one requiredPartsOfSpeech (posAweti)
              on an Unordered stratum - the composite-explosion STRUCTURE (candidate space =
              roots x templates x slot-rule choices), same shared-category idea as this repo's
              own template-category-sharing fixture, here with 3 templates instead of 2 and
              a genuinely mandatory slot (below) rather than all-optional.
           2. mrVacuous: a MANDATORY (non-optional) slot whose rule's own MorphologicalOutput is
              PURE CopyFromInput - no InsertSegments at all, i.e. a real morpheme that changes
              NOTHING in the surface string. "monu" (bare root) and "monu" (via template2 with
              ONLY the mandatory mrVacuous slot filled) are surface-IDENTICAL but distinct
              analyses - the recall trap the morphotactic-pruning automaton must not collapse:
              an engine that treats a silent-output rule as prunable/optional loses this second
              analysis entirely (docs/fst-plan/morphotactic-composite-pruning.md's "vacuous rules
              in mandatory slots" finding).
           3. mrTrunc: a truncation-shaped AffixProcessRule (structural-composite path, same
              mechanism as edge-cases/truncate-morphotactic's mruleTruncTrail) - a literal
              trailing segment is dropped from the copied stem, not just appended-to.
         Plus one root ("toʼa") spelled with U+02BC MODIFIER LETTER APOSTROPHE, mirroring that
         reference corpus's own non-ASCII root-spelling glyphs (the tokenization-bug family) -
         exercised through a real affixed derivation (katoʼata), not just a bare-tokenization smoke
         test. All lexemes invented; none copied from the real (gitignored) corpus.

No PhonologicalFeatureSystem/PhonologicalRuleDefinitions - pure morphotactics (the
         composite/pruning pathology is a morphotactic-automaton concern, not phonological), so
         requires: [] (mechanically derived).

Deliberately NO morphologicalRules= attribute: every rule below is referenced ONLY from
           its own AffixTemplate's Slot, never listed as a free-standing stratum rule - confirmed
           load-bearing empirically (see template-category-sharing/grammar.xml's own comment on
           this same point for the full citation). Listing these rules at the stratum level too
           would let e.g. mrOpt3 apply free-standing without template2's mandatory mrVacuous slot,
           and would let template1's rules recursively re-enter template2's silent slot in more
           than one internal order (multiple textually-identical analyses for the same word) -
           both would blur this fixture's actual pin (the vacuous MANDATORY slot itself, not
           incidental cross-template noise).

Template 1's pair.

Template 2's trio - mrVacuous (mandatory, silent) sits between two optional
               slots.

The vacuous mandatory-slot rule: a REAL morpheme (its own MorphemeId, its own rule
               identity) whose MorphologicalOutput is pure CopyFromInput - zero surface change.

Template 3's pair - mrTrunc (truncation-shaped, structural-composite path) +
               an ordinary optional suffix.

Non-ASCII root spelling: U+02BC MODIFIER LETTER APOSTROPHE (that reference corpus's
               own tokenization-bug family).

Structural bulk only (no dedicated words.yaml rows) - widening the roots x
               templates combinatorial space a little further, gesturing at that reference corpus's
               real "dozens of roots" without inflating this fixture's own verification burden.
```

### Cell `sharedsuffix`: `edge-cases/shared-template-unconstrained-suffix`

Its words.yaml header comments before the fold:

```
# Expected identities follow forward derivations, not a Rust parser run.
```

Its explanation stays in `docs/shared-template-unconstrained-suffix.md` (source letters and ids).
