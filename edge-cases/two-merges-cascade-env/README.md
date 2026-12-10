# two-merges-cascade-env

Test cases of one family (single-rule or two-rule merge and expansion grammars of 2 to 6 words, citing machine#539 and machine#540), folded into one grammar under fpc#177. This test case holds all 3 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

## Cells

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and every feature-defined natural class is restricted to its cell, so no word of one cell parses in another. Cell `tm` keeps its letters and ids; the other cells' ids carry the cell suffix (`_eio`, `_iom`).

| Cell | Former test case | What differs | Letter map |
| --- | --- | --- | --- |
| `tm` | `edge-cases/two-merges-cascade-env` | a vowel-fronting rule feeding two merges (alpha variables), one with a morpheme boundary in the middle of its target | unchanged |
| `eio` | `edge-cases/expansion-interposed-optional` | an expansion rule undone across an optional segment (inverse of a vacuous deletion) between its two output segments | `i`→`f`, `u`→`g`, `z`→`h` |
| `iom` | `edge-cases/interposed-optional-multi-rhs` | a merge rule whose several output segments have an optional segment (inverse of a vacuous deletion) between them | `a`→`j`, `b`→`l`, `c`→`m`, `d`→`n`, `e`→`o`, `x`→`p` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` at reference.commit prints no patch). Former ids are in `docs/renames.tsv`.

Cell `tm` carries its rationale in the notes of `words.yaml` (it had no README).

Cells `eio` and `iom` (folded under fpc#177): their words, notes and provenance are carried in words.yaml. Their former READMEs follow, with source letters as in the former grammars; the cell table above translates them to the cell letters.

### Cell `eio`: `edge-cases/expansion-interposed-optional`

##### expansion-interposed-optional: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### STAGING: expansion-interposed-optional

###### Why this test case exists

Issue 8 tracks expansion-rule unapplication when an earlier deletion unapplication can insert an
Optional segment between the expansion's RHS target positions. The pinned C# regression is
`ExpandRuleUnappliesAcrossInterposedOptionalSegment` in Machine's
`RewriteRuleTests.cs` at commit `aab4c598`.

This test case reduces that shape to one root and two rules. Forward synthesis maps `ROOT/u` to `ii`
with `prExpand`; `prDelete` then deletes `z` only in `i_z_i`, so it is inert for this root. During
analysis, unapplying deletion may leave an optional `z` between the two `i` target segments. The
expansion must still recover `u`. `ii` is the positive complete-identity check; `u`, `i`, and `iz`
are negative controls.

###### Reference and status

The expected complete identity is `ROOT|ii`; `words.yaml` is verified against the pinned C#
`hc-conformance.exe` from Machine commit `aab4c598`. Its self-check
passed the test case with the positive identity and traced rule `[prExpand]`; `u`, `i`, and `iz` each
had no analysis.

The published PanGloss v0.10.0 Windows binary was run before the fix through
`rust/tools/pg.ps1 -Mode run -Exe ... -- batch ... --threads 1`. Its SHA-256 was
`90bc73e2a9154db0bc6bfd3fdb518fd134a722f7e75f20a3b3940f261f7b5729`. The batch completed all four
words without skips, caps, or timeouts, but `ii` had no analysis. This is the test case's baseline RED.

The direct Rust regression also failed before the implementation change:
`rewrite_gate::expansion_unapply_crosses_interposed_optional_in_uncached_traced_and_cached_paths`
returned zero results for uncached expansion unapplication where one was expected. After changing
the matcher, the same test passed across uncached, traced-uncached, and `RuleCache` paths (1 passed,
132 skipped). `pg-parse`'s `conformance_fixtures_gate::all_discovered_fixtures_match_oracle` then
passed with this staged test case in the discovered set (1 passed, 127 skipped). The focused
`pg-rules` managed check also passed.

Upstream PR: not yet proposed.


### Cell `iom`: `edge-cases/interposed-optional-multi-rhs`

##### interposed-optional-multi-rhs: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

##### Interposed Optional multi-node RHS

T4 from the narrowing-unapplication experiment. It pins analysis of a multi-node narrowing RHS
when a prior deletion unapplication inserts an Optional segment between the RHS positions.

The expected positive is independently justified by forward synthesis: root `ABC` has shape `abc`;
the merge rule maps `abc` to `de`; the `x -> 0 / d _ e` deletion rule has no `x` to delete, so the
surface remains `de`, with signature `ABC|de`. In analysis, deletion unapplication may insert
`(x)` between `d` and `e`. The merge matcher must recover `d` and `e` as its two target positions,
leave `x` Optional, and reconstruct `abc`.

The C# implementation has the same pre-existing defect and loses this parse, as reported for this
task. The test case is intentionally red against that result. The C# reference was not run locally in
this lane; the expected signature comes from the forward derivation above. The staged words include
four negative controls (`abc`, `dex`, `dxe`, `dd`) so the grammar does not turn the lost parse into
unrestricted acceptance.

The PanGloss baseline reproduction used this command:

```sh
<build-dir>/pangloss-main batch \
  conformance-staging/edge-cases/interposed-optional-multi-rhs/grammar.xml \
  <work-dir>/f3-words.txt \
  <work-dir>/f3-main.tsv \
  --threads 1 --word-timeout-ms 5000
```

It completed all five rows with no skipped words, caps, or timeouts. `de` had signature `-`; the
four negative controls also had signature `-`. The binaries and TSV are outside the worktree under
a local work directory.

No boundary-inside-RHS variant is included: analysis target matching calls `MutShape::segs(false)`,
which omits physical boundary nodes. Such a node is not an interposed RHS capture position in this
matcher; adding one would probe boundary matching rather than this Optional-skip defect.

Upstream report: [Machine PR #540](https://github.com/sillsdev/machine/pull/540).


FieldWorks 9.3.10 ships SIL.Machine 3.8.2, without machine#540 (first in Machine 3.9.6, FieldWorks 9.3.13). Under it, the words of cells `eio` ("ff") and `iom` ("no") get 0 analyses, so this case gets a FieldWorks witness only from a 9.3.13+ build. These were the last 9.3.10 zero-parse words.

Class `ncAny` is featureless, unlike the other feature-defined classes (fpc#164). Its only use is the stem run of suffix rule `mrSfxA` (subrule `subSfxA`), and FieldWorks has no field for a stem-pattern class: HCLoader builds every affix stem from its own featureless Any (FieldWorks HCLoader.cs (Src/LexText/ParserCore):213, :2348-2360, :1600-1655), and synthesis matches by subsumption (Machine Matching/MatcherSettings.cs default MatchingMethod; FiniteState/Input.cs:51-58; FeatureModel/FeatureStruct.cs SubsumesImpl around :1022), so a featured class is never provably equal to Any. The PanGloss xample-projector therefore refused the featured form; with a featureless `ncAny` this case is authorable as a FieldWorks witness (still only from a 9.3.13+ build, see above). Cell isolation does not need the feature here: `mrSfxA` requires `posN`, only cell `tm` roots (`eTaka`, `eTak`, `eKata`) have `posN` (cell `eio` roots use `posN_eio`, cell `iom` roots `posN_iom`), and no phonological rule uses `ncAny`, so the suffix never meets another cell's stems or segments.

## FieldWorks witness

`fieldworks/` holds the witness, authored with PanGloss xample-projector PR #1150, merged as `ea871508e` (FieldWorks 9.3.13+, Machine 3.9.6, pin set 9.3.13, which carries machine#540). All 15 words are verified (`teK` 2, `tek` 1, `KT` 1, `KTa` 1, `ff` 1, `no` 1, the rest 0), 0 skipped, 0 resource-limit, with `--word-timeout-seconds 120 --max-memory-mb 8000`. Under FieldWorks 9.3.10 (Machine 3.8.2) `ff` and `no` get 0 analyses, so the witness is not certified there. Command, with `PANGLOSS_FIELDWORKS_DIR` set to a 9.3.13 build and `PANGLOSS_FIELDWORKS_PINS=9.3.13`:

```sh
XampleProjector author --grammar grammar.xml --out-dir author --name TwoMergesCascadeEnv
```

No author flags. The `.ldml` files are the suite's minimal ones.
