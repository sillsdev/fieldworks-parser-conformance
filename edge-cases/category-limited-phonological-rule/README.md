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

This test case holds 3 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other 2 ids are in `docs/renames.tsv`. Cell `category` (the survivor) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar declares a shared symbolic feature `outercell` (the `merge` cell already holds its own `cell` feature for its three order cells) and every segment and feature class carries its cell's value, because an unspecified feature matches anything.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `category` | `edge-cases/category-limited-phonological-rule` | a phonological subrule limited to the category Verb fires on a verb root and not on a noun root with the same segments (sillsdev/motif#468; 6 words) | unchanged |
| `gating` | `edge-cases/subrule-morphosyntactic-gating` | a phonological subrule that applies only after a rule has changed the part of speech: the same trigger fires only after the derivation (2 words) | `a`→`h`, `b`→`j`, `p`→`l`, `t`→`m` |
| `merge` | `edge-cases/merge-subrules-pos-template` | a narrowing merge whose two subrules are gated by part of speech beside a verb template, itself three order cells `ltr`, `rtl`, `simultaneous` (24 words; their own `[cell ltr]` tags stay in each note) | `F`→`M`, `G`→`N`, `H`→`P`, `J`→`Q`, `K`→`R`, `L`→`W`, `a`→`q`, `d`→`r`, `e`→`v`, `f`→`w`, `g`→`x`, `o`→`z`, `s`→`à`, `t`→`á`, `u`→`â` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (6 + 2 + 24 = 32 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour labels; the `RewriteSubruleDef gating` label now sits on one test case.

## Folded from

### Cell `gating`: `edge-cases/subrule-morphosyntactic-gating`

It had no README; its words.yaml header said: signatures were first transcribed from a PanGloss run, not the C# oracle (the cell's words now replay on the reference), and an all-featureless draft collapsed the analysis into a bracketed alternates class, so every segment carries a unique feature bundle. Sources: docs/conformance/representative-typology-basis.md S1.2.7 (subrule-level phonological gating). Ids and letters in its words are the source ones; the cell table above translates them.

### Cell `merge`: `edge-cases/merge-subrules-pos-template`

Its README before the fold, with ids and letters the source ones (its own `ltr`, `rtl` and `simultaneous` letters are in its earlier README table, which the `merge` letter map applies on top of):

A narrowing rule (t a becomes one fused character) with two subrules gated by requiredPartsOfSpeech (nouns fuse to F, verbs to G), and a verb AffixTemplate whose single mandatory slot adds the suffix s. TA_N becomes F; TA_V becomes ta+s then Gs; TATA (noun, two sites) becomes FF. The cells differ only in the rule's `multipleApplicationOrder`: `leftToRightIterative`, `rightToLeftIterative` or `simultaneous`. Every engine must gate the two outputs by part of speech and must still find the fused root under the template suffix.

Signatures were taken from the C# reference (hc-conformance `--propose`). PanGloss separately keeps strategy-specific complete-identity assertions for all three orders; individual FST strategies may intentionally refuse an order that another strategy covers. Synthetic part-of-speech-gated syllabary merge, not modeling any real language. FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.
