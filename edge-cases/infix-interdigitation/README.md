# infix-interdigitation

Test cases of one family (an infix rule over a root, in a grammar with no phonology), folded into one grammar. This test case holds both as cells, so it keeps the id of its first member; the other member's id is in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; the later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in the later cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

Neither former grammar has a feature system, so the merged grammar has none either and no `cell` feature: the letters alone keep the cells apart (no word of one cell is tokenised by the other's segments).

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `interdigitation` | `edge-cases/infix-interdigitation` | two infixes inserted around a copied root in a templatic Semitic shape, and one segment spelled two ways (ጸ and ፀ) that must tokenise to the same segment. | unchanged |
| `site` | `edge-cases/infix-ambiguous-site` | an infix whose environment matches at more than one place in the stem (root `mime`), so the reference applies it at one place only and two words have no parse. | `e`→`d`, `g`→`h`, `i`→`j`, `m`→`l`, `u`→`q` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in the other (`hc-conformance --propose` prints no patch). The former id is in `docs/renames.tsv` (folded under fpc#177). The words in `words.yaml` use the cell letters; the former README below uses the former ones.

### Cell `interdigitation`: `edge-cases/infix-interdigitation`

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

## STAGING: infix-interdigitation

### Why this test case exists

Mimics two of the **templatic-Semitic** pathologies named in `docs/conformance-staging-plan.md`'s
pathology catalog:

1. **Infix interdigitation rules (`InsertSegments` around a root Copy).** `mrPfv`/`mrConv` each
   split the root after its first consonant and insert a literal marker in the gap — the same
   mechanism `machine/conformance/languages/austronesian-phase`'s `mrInfixUm` (that test case's own
   infix, `-um-`) already exercises, here modeling templatic perfective/converb marking instead.
2. **A merged letter-series (two unifiable `CharDef`s sharing a phoneme).** `cSTz`'s
   `SegmentDefinition` carries TWO `<Representation>` strings (U+1338 ጸ, U+1268 ፀ) for the SAME
   segment — the general "two graphemes, one phoneme" render-variant trap the project's own
   pathology catalog names via a templatic-Semitic reference corpus's real ጸ/ፀ pair. No existing `machine/conformance` test case
   declares more than one `<Representation>` per `SegmentDefinition` (checked: all 130 existing
   `SegmentDefinition`/`BoundaryDefinition` blocks across every language/edge-case test case carry
   exactly one), so this is new coverage — distinct from `edge-cases/strrep-identity`, which is
   about single-representation `StrRep` **identity** as a matching dimension on a feature-less
   grammar, not a many-representations-to-one-segment merge.

### What it pins

- `kpfotab` / `kcvotab`: the two independent infixes each produce their own distinct signature —
  the interdigitation mechanism working correctly, and not conflating the two markers.
- `ጸa` and `ፀa` (the two spellings of the SAME underlying segment sequence) parse to the
  **identical** signature — the load-bearing assertion. An engine that treats a `SegmentDefinition`'s
  representations as anything other than fully interchangeable spellings of one segment would
  either fail to parse one of the two, or (worse) parse them to different, non-matching signatures.
- `ጸan` exercises the merged segment inside a real derivation (root + suffix), not just a bare-root
  tokenization smoke test.

Empirically confirmed (see "Verification"): `ጸa` and `ፀa` both render as `TSU|[ጸፀ]a` — the bracketed
alternates class, not a literal `ጸ`/`ፀ`, because `cSTz`'s two representations are feature-identical
and no other segment in this small grammar shares that bundle. That bracket rendering IS the pin
holding (both spellings collapse to "matches either representation of this one segment"), not an
artifact to fix.

### Reference discipline

**Reference: `pangloss` (this repo's own Rust engine), NOT the C# reference.** Authored fresh for
this task; `words.yaml` signatures captured by driving `pg_parse::Morpher::parse_word` directly (a
throwaway in-repo test — see "Verification" below), no C# tool run available in this environment.
Per `docs/conformance-staging-plan.md`'s oracle-discipline note, machine acceptance must re-verify
against the C# reference before graduation — the Unicode-representation-merge behavior in
particular is worth an explicit C#-side re-check, since it touches character-table tokenization, an
area where engine-specific implementation choices could plausibly diverge.

### Verification

Signatures were captured via a throwaway test driving `pg_parse::Morpher::parse_word` directly over
every word in `words.yaml` (equivalent to `pangloss batch grammar.xml words.txt out.tsv`'s signature
column, without needing a release build of the `pg-cli` binary — a from-scratch release build in
this task's environment took over 30 minutes under heavy concurrent load and was abandoned in favor
of a debug-profile `pg-parse` test driving the same engine). Output transcribed into `words.yaml`
above. Cross-checked in-repo by `rust/crates/pg-parse/tests/conformance_fixtures_gate.rs`'s
`all_discovered_fixtures_match_oracle` test (dual-root discovery, default `cargo test --workspace`
suite) — that test is what actually gates CI; the throwaway dump test was deleted after transcription.

### Graduation

### Reference provenance (reconciled 2026-08-31)


ust/tools/oracle-conformance.ps1 ran hc-conformance.exe self-check (C# reference,
machine commit caa4ddde) directly against this test case's
grammar.xml + words.yaml: PASS -- every word's signature and traced 
ules: list matched. The
test case's words.yaml now carries # oracle-provenance: reference. Any "Reference discipline"
section below describes how this test case was originally authored, not its current verification
status.


### Cell `site`: `edge-cases/infix-ambiguous-site`

Source letters (`m`, `i`, `e`, `u`, `g`) are the former grammar's; the cell table above translates them to the cell letters.

An infix whose environment matches at more than one place in the stem. The root `mime` has two vowels, so
`mrAfter` (insert `gu` after a vowel) and `mrBefore` (insert `gu` before a vowel) can each go in two places.
All lexemes are invented.

| Word | Reading | C# reference (4d9b454d) |
|---|---|---|
| `migume` | `mrAfter` at the first vowel | parses |
| `mimegu` | `mrAfter` at the last vowel, empty right part | no parse |
| `mimgue` | `mrBefore` at the last vowel | parses |
| `mguime` | `mrBefore` at the first vowel | no parse |

The reference applies an affix-process allomorph at one place only (`SynthesisAffixProcessRule` takes
`SingleOrDefault` of the anchored match), and a parse is kept only if re-synthesis reproduces the word
(`Morpher.IsWordValid`). So the reference's parse set is its synthesis output, not every legal reading. Its
determinized matcher prefers the greedy `any*` branch (High-priority quantifier arcs, determinized in arc order).
The two `expect_fail` rows record that the other site is never synthesized; they are not a claim that the other
reading is wrong.

Both grammars use the two-part shape HCLoader writes for a form-allomorph infix
(`HCLoader.LoadFormAffixProcessAllomorph`, infix branch): left = `any*` + left context, right = right context +
`any*`. The `+` boundary segments FieldWorks adds around the form are omitted, as in most test cases here.

Bug source: the Rust port. PanGloss up to 0.19.5 failed `mimgue` and `mguime` because its matcher NFA and subset
construction differed from C# (arc priority types, arc insertion order, epsilon-closure keying), so it took the
first site. Reported as sillsdev/PanGloss#297 and fixed by PanGloss#299; PanGloss 0.19.6 passes every word. C#
itself is not at fault. Related: sillsdev/machine#630 and #638 (same comparator family), and conformance #39
(`infix-split-root-allomorph-environment`, a different problem).
