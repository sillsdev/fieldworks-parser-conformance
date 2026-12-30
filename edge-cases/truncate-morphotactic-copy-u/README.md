# truncate-morphotactic-copy-u

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds all 4 as cells, so it keeps the id of its first member; the other members' ids are in `docs/renames.tsv`.

> **Pruned under amended ADR 0004 (2026-12-29):** The `mruleTruncOptIns_<cell>` rule (`OptionalSegmentSequence(0,1)` on `<Segment segment="charS_<cell>"/>`, unreachable from `AffixRuleFormulaControl.cs:115-124`) and its dependent words (`gau`, `hdh`, `om`, `vrzrwrw`, `vpx`, `vp`) were removed from all 4 cells. The 18 surviving words and all remaining rules (`mruleTruncTrail_<cell>`, `mruleTruncLead_<cell>`, `mrU_copy-u`, `mrulePrefixX_subsumption`) are unchanged and match `hc-conformance` at `reference.commit` (`f444ec0d`).

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `copy-u` | `edge-cases/truncate-morphotactic-copy-u` | the truncation grammar with explicit morpheme ids and a copying suffix rule, so one surface form has several parses with different rule histories. | unchanged |
| `subsumption` | `edge-cases/truncate-morphotactic-subsumption` | a prefix rule, a leading truncation and an insertion rule over the root `ag`, so a rule can remove what an earlier rule added. | `a`→`d`, `b`→`f`, `g`→`h`, `s`→`k` |
| `identity` | `edge-cases/truncate-morphotactic-identity` | the truncation grammar with explicit morpheme ids, so repeated signatures stay distinct rows. | `a`→`m`, `b`→`n`, `g`→`o`, `i`→`p`, `s`→`q`, `u`→`r` |
| `tm` | `edge-cases/truncate-morphotactic` | rules that remove a final or initial segment of the stem, matched by literal segment, with optional insertion; no `MorphemeId` on the entries or rules, so signatures are the plain `++\|a` shape. | `a`→`p`, `b`→`r`, `g`→`v`, `i`→`w`, `s`→`x`, `u`→`z` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-9). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

Cell `tm` (folded under fpc#177): its words, notes and provenance are carried in words.yaml; `hc-conformance --propose` at reference.commit prints no patch for the 4-cell grammar. Its `a`/`ga` rows depend on the tie-loss behaviour of machine#506, which is unchanged. Its former README follows, with source letters (`a`, `g`, `s`) as in the former grammar; the cell table above translates them to the cell letters.

### Cell `tm`: `edge-cases/truncate-morphotactic`

### `truncate-morphotactic`: complete derivations for `a` and `ga`

This note documents the two added words and why their expected signatures preserve repeated
identities. The grammar is unchanged.

#### Provenance and fresh-process tie behavior

The entries for `a` and `ga` are hand-derived from forward synthesis, not transcribed from the
unpatched C# reference. At head `fa8d9b25`, the C# parser
occasionally loses tied, zero-width morph annotations when it copies a word (`Shape.CopyTo` reaches
`AnnotationList.GetNodes` and `BidirList.Find`). The resulting signatures are nondeterministic even
though the parser still returns two parses for `a` and five for `ga`. These rows intentionally make
a conformance check on a build with the tie loss fail on incomplete outputs; a run can pass by chance if it retains
all annotations. Do not regenerate these expectations from an unpatched run. The open investigation is
[machine issue 506](https://github.com/sillsdev/machine/issues/506).

The expected multiset was observed on the directional-boundary fix
`d98d12a5`, based at
`25992041`: ten fresh loads returned the complete two-parse and
five-parse sets. The fix is proposed in [Machine #556](https://github.com/sillsdev/machine/pull/556).
It is not included in this test case branch.

#### Features and allomorph identities

Every lexical entry has `partOfSpeech="posV"`; each of the three rules requires `posV`, and none
sets a new part of speech or head feature. Thus all seven paths retain `posV`. `HeadFeatures` is
empty, and no rule has an MPR requirement or output. The constructor-default realizational feature
structure is `ANY`; the MPR set is empty.

The phonological values used by the patterns are:

- `s` is `cons+`, `cont+`, `place=alveolar`; it is the only segment in `ncFricative`.
- `g` is `cons+`, `cont-`, `place=velar`; `mruleTruncTrail` matches it by literal segment identity.
- `a` is `cons-`, `height=low`.

The source identities below use the XML lexical allomorph ID `root32_1` and each rule's unique
`MorphologicalSubrule` ID. Each has exactly one runtime allomorph, index 0. The grammar intentionally
omits `<MorphemeId>` on the lexical entry and rules; their loaded morpheme IDs are null. HermitCrab
also creates internal allomorph GUIDs at load time, so those runtime GUIDs are not stable test case
identities. The stable identity is the owning entry/rule and subrule listed below.

| Label | Stable source identity | Gloss | Forward action |
| --- | --- | --- | --- |
| root | `root32` / `root32_1` | `32` | underlying `sag`, POS `posV` |
| A | `mruleTruncTrail` / `msubTruncTrail` / allomorph 0 | `3SGA` | copy `ptt1` and drop final literal `g` |
| B | `mruleTruncLead` / `msubTruncLead` / allomorph 0 | `3SGB` | copy `ptl2` and drop initial `ncFricative` segment `s` |
| C | `mruleTruncOptIns` / `msubTruncOptIns` / allomorph 0 | `3SGC` | consume optional initial `s`, insert `g`, then copy `pto2` |

All rule applications below preserve POS `posV`. “Application order” is forward synthesis order;
“morph order” is the annotation order observed through `Word.AllomorphsInMorphOrder`. Those orders
can differ for zero-width process morphs. Every row also has a distinct allomorph identity chain,
even where the protocol signature serializes to the same text.

#### Complete forward derivations

| Word | # | Forward application chain and surface transitions | Morph order | Signature |
| --- | ---: | --- | --- | --- |
| `a` | 1 | `root32_1: sag` → A: `sa` → B: `a` | B, root, A | `++|a` |
| `a` | 2 | `root32_1: sag` → B: `ag` → A: `a` | A, root, B | `++|a` |
| `ga` | 1 | `root32_1: sag` → A: `sa` → B: `a` → C: `ga` | B, root, C, A | `+++|ga` |
| `ga` | 2 | `root32_1: sag` → B: `ag` → A: `a` → C: `ga` | A, root, C, B | `+++|ga` |
| `ga` | 3 | `root32_1: sag` → B: `ag` → C: `gag` → A: `ga` | B, C, A, root | `+++|ga` |
| `ga` | 4 | `root32_1: sag` → A: `sa` → C: `ga` | A, C, root | `++|ga` |
| `ga` | 5 | `root32_1: sag` → C: `gag` → A: `ga` | C, A, root | `++|ga` |

The signature counts follow the number of morphs, not the glosses: three allomorphs (root plus two
rules) with null morpheme IDs serialize as `++|…`; four allomorphs (root plus three rules) serialize
as `+++|…`. The semicolon-joined signature therefore contains two `++|a` entries, three `+++|ga`
entries, and two `++|ga` entries. Neither repeated value is deduplicated.

#### Exhaustiveness

Only `root32` can produce either target. `root33` (`sas`) can lose its initial `s` to B, producing
`as`, or C can consume that `s` and insert `g`, producing `gas`; neither result ends in `g`, so A
cannot produce `a` or `ga` from that root. `root42` (`bubibi`) matches neither A's final literal
`g` nor B's initial fricative `s`; C can only add a `g` before the unchanged root.

From `sag`, `a` requires both truncations A and B, in either order. C cannot occur in a derivation of
`a` because it inserts a leading `g`. For `ga`, C must occur once. It can apply after A and B have
reduced the stem to `a`, between B and A on `ag` (`ag` → `gag` → `ga`), or after A on `sa` (`sa` →
`ga`). It can also precede A directly (`sag` → `gag` → `ga`). These are exactly the five rows
above: three paths use A, B, C, and two use A, C. A second C adds another leading `g`; neither A
nor B can remove that leading `g`, so it cannot return `ga`. After each listed terminal form, no
remaining rule applies in a way that preserves the target. This rules out additional root/rule
chains rather than inferring completeness from a parser's count.

#### Runtime comparison recorded for this slice

The unpatched head returned `ok`, 2 parses for `a`, and 5 for `ga` in ten fresh parser loads,
but only 2/10 loads emitted both complete expected signature multisets. Other loads emitted `+|a`
or `|a`, and/or `+|ga` among the five `ga` results. The isolated directional-boundary candidate
returned the full multisets and the same seven application/morph-order identities on 10/10 loads.
The comparison used the same grammar and constructor-default `Morpher` settings, with one worker.
Every load compared the complete signature multiset, source allomorph owner/index, forward rule
application order, morph order, and feature state against the rows above.

#### Counterfactual evidence and the unstable reference

An unpatched semantic-coverage sweep reported apparent effects from deleting `Gloss`, deleting
the empty `HeadFeatures`, swapping adjacent rules within the unordered stratum, and removing
lexical or rule part-of-speech attributes. Its baseline already lost morph identities; a difference
between two such runs does not demonstrate that the grammar mutation changed semantics.

Each mutation was rerun against the corrected engine in ten fresh processes over all eleven test case
words. Removing `Gloss`, empty `HeadFeatures`, lexical `partOfSpeech`, or rule
`requiredPartsOfSpeech`, and either adjacent rule swap, preserved every status and signature
multiset. Those apparent new evidence rows were rejected. Existing witnesses from other test cases
remain intact. The interface ledger's unchanged outcomes now cover eleven words.

Changing the stratum from unordered to linear rule execution did change the `a` and `ga` results
consistently. The counterfactual ledger therefore retains this test case as an additional witness for
that distinction. Construct claims still use the existing coarse truncation tag; its seven added
parse claims are recorded as unmapped, without claiming new semantic coverage.

#### Merge with the former `truncate-morphotactic-identity`: interaction

Wave 1 (issue 69) proposed folding `truncate-morphotactic-identity` (now cell `identity` of `truncate-morphotactic-copy-u`) into this test case by giving this grammar the identity case's explicit `MorphemeId` values. That is not a clean merge. With the identity grammar and this word list, `hc-conformance --propose` at the reference commit changes 10 of the 11 existing results here (for example `sag` goes from `|sag` to `ROOT|sag`, `sa` from `+|sa` to `ROOT+A|sa`), because a signature is made of the morpheme ids. The two are now cells of one grammar, each with its own MorphemeIds; the ids are not shared between cells.
