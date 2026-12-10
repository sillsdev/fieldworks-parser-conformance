# category-limited-phonological-rule

Pins sillsdev/motif#468. A FieldWorks regular rule can be limited to a category on its right-hand side
("Category", `PhSegRuleRHS.InputPOSes`; Black, Conceptual Introduction 6.1.2.2.1). `HCLoader.cs` (`LoadRewriteRule`,
lines 2102-2103 at FieldWorks `origin/main`) copies the category and its subcategories into the subrule's
`RequiredSyntacticFeatureStruct`; FieldWorks stores no excluded category. The XML says it as
`requiredPartsOfSpeech` on a `PhonologicalSubrule`.

One rule `prVerbUI` (u becomes i between a and n) has one subrule that requires Verb. Roots:

- `kaun` as a verb: the rule fires, the surface form is `kain`.
- `kaun` as a noun: same segments, same context, but not a verb, so the surface form stays `kaun`. The trace
  lists the rule because it is tried; `kain` has no noun parse and `kaun` has no verb parse.
- `kaut` and `pun` (verbs): controls outside the context, unchanged.

Without the category gate `kain` also parses as the noun and `kaun` has no parse (checked on `e63b8863`). The XML
cannot nest parts of speech, so a Verb-subcategory variant is not expressible here.

## Cells

This test case holds 2 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other id is in `docs/renames.tsv`. Cell `category` (the survivor) keeps its letters, ids and rule ids; the absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar declares a shared symbolic feature `cell` and every segment and feature class carries its cell's value, because an unspecified feature matches anything.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `category` | `edge-cases/category-limited-phonological-rule` | a phonological subrule limited to the category Verb fires on a verb root and not on a noun root with the same segments (sillsdev/motif#468; 6 words) | unchanged |
| `gating` | `edge-cases/subrule-morphosyntactic-gating` | a phonological subrule that applies only after a rule has changed the part of speech: the same trigger fires only after the derivation (2 words) | `a`→`d`, `b`→`f`, `p`→`g`, `t`→`h` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (6 + 2 = 8 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour labels.

## Folded from

### Cell `gating`: `edge-cases/subrule-morphosyntactic-gating`

It had no README; its words.yaml header said: signatures were first transcribed from a PanGloss run, not the C# oracle (the cell's words now replay on the reference), and an all-featureless draft collapsed the analysis into a bracketed alternates class, so every segment carries a unique feature bundle. Sources: docs/conformance/representative-typology-basis.md S1.2.7 (subrule-level phonological gating). Ids and letters in its words are the source ones; the cell table above translates them.

Cell `merge` was split back out to `edge-cases/merge-subrules-pos-template` on 2026-12-10: PanGloss admits per grammar and refuses this case, so folding it into an admitted host cost that host's coverage (fpc#177).
