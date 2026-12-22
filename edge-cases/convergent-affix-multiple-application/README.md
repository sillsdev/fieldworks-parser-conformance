# affix-multiple-application

Four suffixes spelled `ta`: noun-to-noun (`multipleApplication` 2), verb-to-verb (3) and two category changers
(1). Un-applying them reaches one shape by paths with different per-rule counts.

**Optimization risk.** A match table keyed on the shape must not carry a count decision from another path.
`kattatata` and `kattatatata` pin the exact multiset of rule applications; the count is read from the word's
trail in the caller after a table hit.

**Why it is producible.** Same as `affix-multiple-application`: FieldWorks gives an affix rule its cap from the
ParserParameters entry `HC/AffixRules/AffixRule[@guid][@maxApps]`, read in `HCLoader.cs` 131-138 and applied at
970-971, clamped to 1..10 (`docs/fieldworks-cannot-say.md` row 22). The reader is sillsdev/FieldWorks#1263 at
`0ead571c65df55e88525fe19a1a20e1d1ffe0054` (LT-22699), **not yet merged**: re-point the citation here, in
`status.yaml`, in `fieldworks-writable-shapes.tsv` and in row 22 when it lands. The strata
are `unordered`, as every FieldWorks stratum is.

**Guards.** sillsdev/machine#653: analysis re-matches the same rule on the same shape once per parent path, and the
planned fix skips the re-match. This test case's rows must stay identical (same parses, same multiset) after that
optimization; a changed row is a failure of the optimization, not a reason to edit the row. The rows are C#
HermitCrab at machine `e63b8863` (hc-conformance self-check). All lexemes are invented.

## Cells

This test case holds 5 cells; cell `nullfed` was added for fpc#239 (below). It began with 4 cells in one grammar, folded in wave-2026-12-10 (fpc#74). The survivor keeps its id; the other 3 ids are in `docs/renames.tsv`. Cell `multiple` (the survivor, `edge-cases/convergent-affix-multiple-application`) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` of an absorbed cell starts with `[cell <name>]`, and each word keeps its own behaviour label. Where the grammar has a feature system, a shared symbolic feature `cell` (`outercell` when the survivor already has one) gives every segment and feature class its cell's value, so no class or segment context of one cell accepts another cell's segments.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `multiple` | `edge-cases/convergent-affix-multiple-application` | [XAmple] four suffixes spelled `ta`: a noun-to-noun one that may apply twice and a verb-to-verb one that may apply three times beside two one-shot category changers, so one shape is reached with different per-rule counts; guards an analysis-side match table that must not carry a count decision from another path (15 words). | unchanged |
| `zeroderiv` | `edge-cases/convergent-zero-derivation-identity` | [XAmple] three null affixes beside two homophonous `-ti` suffixes, so un-applying a null affix returns the same shape and every rule is retried on it under a different history; guards an analysis-side match table (13 words). | `a`→`b`, `i`→`d`, `k`→`f`, `m`→`g`, `s`→`h`, `t`→`j`, `u`→`l`, `x`→`o` |
| `compound` | `edge-cases/convergent-compound-homophonous-suffixes` | [XAmple] a right-headed noun-noun and a left-headed verb-noun endocentric compound rule beside four homophonous category-changing suffixes, so the compound path meets one shape from several histories; guards an analysis-side match table (18 words). | `a`→`p`, `i`→`q`, `k`→`r`, `m`→`v`, `s`→`w`, `t`→`z` |
| `reduplication` | `edge-cases/convergent-homophonous-suffix-reduplication` | [XAmple] a CV reduplication prefix beside four homophonous category-changing suffixes and two homophonous agreement suffixes in one template slot, so the copy-agreement check runs on one shape reached by many suffix histories; guards an analysis-side match table (21 words). | `a`→`á`, `i`→`â`, `k`→`ã`, `m`→`ä`, `n`→`å`, `s`→`æ`, `t`→`ç`, `u`→`è`, `x`→`é` |
| `nullfed` | added for fpc#239 | a null noun-to-noun affix that only an overt verb-to-noun suffix feeds (3 words) | own letters `ë ì í î ñ ï` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (15 + 13 + 18 + 21 = 67 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its status.yaml row and its behaviour labels, so every word that fails on a bug build still does; the bug-build results are in the commit that folded this family.

## Cell `nullfed` (fpc#239)

A verb root `ëì`, an overt verb-to-noun suffix `ñï`, and a null noun-to-noun affix. Unlike cell `zeroderiv`, no null affix leads into the noun category, so the overt suffix alone feeds the null one. `ëìñï` is the detecting word; the noun `íî` and the bare verb `ëì` are controls.

**Optimization risk.** A pre-filter that narrows a null affix to the roots of its category must also keep the rules that lead into that category (sillsdev/PanGloss#1478). `zeroderiv` cannot show a loss: its null verb-to-noun affix brings every verb root in by another route.

Mutations on the reference, run on a scratch copy of this grammar:

| Change | Words that move | Words that do not |
|---|---|---|
| drop `niVN_nullfed` | `ëìñï` no parse | `íî`, `ëì` |
| drop `zNN_nullfed` | `ëìñï` and `íî` lose the reading with the null affix | `ëì` |

## Folded from

### Cell `zeroderiv`: `edge-cases/convergent-zero-derivation-identity`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


Three null affixes (noun to verb, verb to noun, noun to noun, each inserting `+∅`) beside two
homophonous `-ti` suffixes that differ in category.

**Optimization risk.** Un-applying a null affix maps a shape to itself, so every rule is retried on an
unchanged shape under a different rule history. The per-path gates (category, one application per rule) must
still decide every arrival: `kattititi` stays rejected and the multiplicities of `kat`, `katti` and `sumsu`
must not change. This is the test case with the most table hits.

**Why it is producible.** FieldWorks writes an affix whose form is empty as `+∅`
(`LoadDerivAffixProcessRule`, null-affix form handling); see `edge-cases/authored-null-affix-allomorph`.

**Guards.** sillsdev/machine#653: analysis re-matches the same rule on the same shape once per parent path, and the
planned fix skips the re-match. This test case's rows must stay identical (same parses, same multiset) after that
optimization; a changed row is a failure of the optimization, not a reason to edit the row. The rows are C#
HermitCrab at machine `e63b8863` (hc-conformance self-check). All lexemes are invented.

### Cell `compound`: `edge-cases/convergent-compound-homophonous-suffixes`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A right-headed noun-noun and a left-headed verb-noun endocentric compound rule beside four homophonous
category-changing suffixes.

**Optimization risk.** The suffixes converge on one shape before the compounding rules are tried on it, and
again on the head after a compound is split. If the skip is ever extended to compounding rules, compound rows
would depend on the root filter, which is not part of the shape: this test case pins the compound path.

**Why it is producible.** The compounding rules are the endocentric shape `LoadEndoCompoundingRule` writes
(head and non-head any one or more segments, joined by `+`); the noun-noun rule carries the compound `maxApps`
setting, which the loader reads for endocentric rules.

**Guards.** sillsdev/machine#653: analysis re-matches the same rule on the same shape once per parent path, and the
planned fix skips the re-match. This test case's rows must stay identical (same parses, same multiset) after that
optimization; a changed row is a failure of the optimization, not a reason to edit the row. The rows are C#
HermitCrab at machine `e63b8863` (hc-conformance self-check). All lexemes are invented.

### Cell `reduplication`: `edge-cases/convergent-homophonous-suffix-reduplication`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.


A CV reduplication prefix `[C^1][V^1]` beside four homophonous category-changing suffixes and two homophonous
agreement suffixes in one optional slot of a verb template.

**Optimization risk.** The reduplication rule is retried on one shape (`kukuma`, `titisu`) once per homophonous
suffix un-applied above it, while the copy-agreement check (`prune_disagreeing_copies`) decides the result.
`tikumasi` and `kutisusi` must stay rejected on every arrival; the prune flag must stay part of the skip's key.
`kukumasina` adds two homophonous template-slot fillers.

**Why it is producible.** The prefix is the bracket pattern `LoadReduplicationPatterns` writes; the slot
suffixes sit in a template and not in the stratum's rule list, as the loader places inflectional slot affixes.

**Guards.** sillsdev/machine#653: analysis re-matches the same rule on the same shape once per parent path, and the
planned fix skips the re-match. This test case's rows must stay identical (same parses, same multiset) after that
optimization; a changed row is a failure of the optimization, not a reason to edit the row. The rows are C#
HermitCrab at machine `e63b8863` (hc-conformance self-check). All lexemes are invented.
