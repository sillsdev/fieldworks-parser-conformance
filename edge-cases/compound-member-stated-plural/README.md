# compound-member-stated-plural

The compound rule states the form of its non-head member (plural) in `NonHeadRequiredHeadFeatures`. The proposed rule (sillsdev/PanGloss#939, sillsdev/machine#677): a root answers to the features of the member it sits in; a required stem name passes when one of its regions is compatible (unifiable) with them, and the default allomorph is ruled out when they lie inside another allomorph's region. An unstated feature is unknown, and unknown is compatible.

The expected rows are the reference's (`--propose` at `reference.commit`). The reference checks a non-head's stem name against the head's whole word and ignores the stated features (machine#663), so the words where it differs from the proposed rule are `reference-defect` rows in `status.yaml`, with `intended` the answer under that rule (derived from the grammar, as PanGloss#950 implements it; no fixed hc.dll build exists).

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `pl` | `edge-cases/compound-member-stated-plural` | [XAmple] a compound rule states its non-head member's form (plural); the member's stem name answers to it (14 words). | unchanged |
| `sg` | `edge-cases/compound-member-stated-singular` | [XAmple] a compound rule states its non-head member's form (singular); the member's stem name answers to it (9 words). | `a`→`b`, `e`→`d`, `i`→`f`, `k`→`g`, `l`→`h`, `m`→`j`, `n`→`q`, `o`→`r`, `p`→`v`, `t`→`w`, `u`→`x` |
| `gs` | `edge-cases/compound-member-stated-gen-sg` | [XAmple] a compound rule states its non-head member's form (genitive singular); the member's stem name answers to it (7 words). | `e`→`z`, `i`→`à`, `m`→`á`, `n`→`â`, `o`→`ã`, `p`→`ä`, `s`→`å`, `t`→`æ`, `u`→`ç` |
| `go` | `edge-cases/compound-member-stated-gen-only` | [XAmple] a compound rule states its non-head member's form (genitive, number open); the member's stem name answers to it (7 words). | `e`→`è`, `i`→`é`, `m`→`ê`, `o`→`ë`, `p`→`ì`, `s`→`í`, `t`→`î`, `u`→`ï` |
| `po` | (added for fpc#138, not folded) | [XAmple] a compound rule states genitive plural against a stem name whose region is genitive singular: the region partly overlaps the stated features, so `sup` is out and the default `sop` stays (8 words). | the `gs` letters: `z`→`ð`, `à`→`ñ`, `á`→`ò`, `â`→`ó`, `ã`→`ô`, `ä`→`õ`, `å`→`ö`, `æ`→`ø`, `ç`→`ù` |
| `tm` | (added for fpc#138, not folded) | [XAmple] three members: the rule applies twice (`MaxRoots` 3) and states singular for every non-head it cuts off; each non-head answers to that, whatever the head's plural suffix says (7 words). | the `sg` letters: `b`→`ā`, `d`→`ă`, `f`→`ą`, `g`→`ć`, `h`→`ĉ`, `j`→`ċ`, `q`→`č`, `r`→`ď`, `v`→`đ`, `w`→`ē`, `x`→`ĕ` |
| `ns` | (added for fpc#138, not folded) | [XAmple] a North Sami-style first member: two compound rules, one for lexemes with the exception feature Reg (states genitive singular) and one for lexemes with Cmp (states genitive plural), so one reading per surface form and the head's case never decides the member (7 words). | the `gs` letters: `z`→`ú`, `à`→`û`, `á`→`ü`, `â`→`ý`, `ã`→`þ`, `ä`→`ÿ`, `å`→`ś`, `æ`→`ŝ`, `ç`→`ş` |

Cell `po` is a copy of cell `gs` (same entries, stem names and suffixes, new letters) whose rule states genitive plural, so `sup`'s first region `{gen sg}` shares the case and conflicts on the number, and its second region `{ill}` conflicts on the case. Under the proposed rule `sup` is out (no region compatible) and `sop` stays (the stated features lie inside no region). The head's illative decides `sup` and `sop` in the reference and not under the rule, which is where the four `status.yaml` rows differ (`suppetii`, `soppetii`, `tumpet`, `timpet`; `soppet` and `suppet` are the controls where both agree).

Cell `tm` is a copy of cell `sg` whose rule has `multipleApplication="2"`; the test case's `morpher` block sets `MaxRoots` 3 (the other cells' rules apply once, so the setting changes none of their rows). A three-member word shows each non-head answering to its own stated form: with a plural suffix on the head the reference rules the defaults `tum` and `kal` out and allows `tim` and `kil`, the reverse of the intended answer, and two of the `status.yaml` rows (`tumkalpetee`, `timkilpetee`) say so. Every analysis of a suffixed three-member word appears three times (the suffix on the head, on the inner compound or on the outer one).

Mutation (a local build of the reference with the stem-name checks of `RootAllomorph.CheckAllomorphConstraints` skipped, never pushed): of the `po` and `tm` words, `suppet`, `soppetii`, `timpet` (cell `po`) and `tumkalpetee`, `tumkilpetee` (cell `tm`) gain parses, `suppetii`, `tumpet`, `soppet`, `timpetee`, `monpet`, `timkilpetee`, `tumkalpet`, `monkalpet` and `tumkalpetii` do not change. In cell `ns`, `suppet` and `timpet` gain parses and `soppet`, `tumpet`, `suppetii`, `timpetee` and `monpet` do not (the default allomorph is allowed in the reference either way). The reference's stem-name check is the gate; no stated feature reaches it.

Cell `ns` is a copy of cell `gs` with two compound rules: `r_ns` requires the exception feature Reg on its non-head (`nonHeadProdRestrictionsMprFeatures`, which `HCLoader` writes from the member's exception features) and states genitive singular; `rCmp_ns` requires Cmp and states genitive plural. SOP carries Reg and TUM carries Cmp. FieldWorks reads the member's required exception feature today but not its stated form (LT-22942), and not an excluded exception feature (LT-22941), so the two rules select by requiring a feature each, not by one excluding the other's. The real language has the Cmp/SgNom and Cmp/PlGen lexemes (tag set quoted from memory in machine#677, the lane confirms it); the stated forms here are genitive singular and genitive plural from the cell's symbols, not nominative singular.

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-12-10-2).

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `compound-member-stated-singular` (cell `sg`)

The compound rule states the form of its non-head member (singular) in `NonHeadRequiredHeadFeatures`. The proposed rule (sillsdev/PanGloss#939, sillsdev/machine#677): a root answers to the features of the member it sits in; a required stem name passes when one of its regions is compatible (unifiable) with them, and the default allomorph is ruled out when they lie inside another allomorph's region. An unstated feature is unknown, and unknown is compatible.

The expected rows are the reference's (`--propose` at `reference.commit`). The reference checks a non-head's stem name against the head's whole word and ignores the stated features (machine#663), so the words where it differs from the proposed rule are `reference-defect` rows in `status.yaml`, with `intended` the answer under that rule (derived from the grammar, as PanGloss#950 implements it; no fixed hc.dll build exists).

### `compound-member-stated-gen-sg` (cell `gs`)

The compound rule states the form of its non-head member (genitive singular) in `NonHeadRequiredHeadFeatures`. The proposed rule (sillsdev/PanGloss#939, sillsdev/machine#677): a root answers to the features of the member it sits in; a required stem name passes when one of its regions is compatible (unifiable) with them, and the default allomorph is ruled out when they lie inside another allomorph's region. An unstated feature is unknown, and unknown is compatible.

The expected rows are the reference's (`--propose` at `reference.commit`). The reference checks a non-head's stem name against the head's whole word and ignores the stated features (machine#663), so the words where it differs from the proposed rule are `reference-defect` rows in `status.yaml`, with `intended` the answer under that rule (derived from the grammar, as PanGloss#950 implements it; no fixed hc.dll build exists).

### `compound-member-stated-gen-only` (cell `go`)

The compound rule states the form of its non-head member (genitive (number open)) in `NonHeadRequiredHeadFeatures`. The proposed rule (sillsdev/PanGloss#939, sillsdev/machine#677): a root answers to the features of the member it sits in; a required stem name passes when one of its regions is compatible (unifiable) with them, and the default allomorph is ruled out when they lie inside another allomorph's region. An unstated feature is unknown, and unknown is compatible.

The expected rows are the reference's (`--propose` at `reference.commit`). The reference checks a non-head's stem name against the head's whole word and ignores the stated features (machine#663), so the words where it differs from the proposed rule are `reference-defect` rows in `status.yaml`, with `intended` the answer under that rule (derived from the grammar, as PanGloss#950 implements it; no fixed hc.dll build exists).

### Former producibility notes

The `fieldworks_producible_notes` of the absorbed test cases, which the merged `words.yaml` cannot carry (it keeps one string, the survivor's).

- `compound-member-stated-singular`: Not producible by HCLoader today (aspirational, ADR 0001, LT-22942). The rule's member stated form is NonHeadRequiredHeadFeatures; HCLoader reads only the member's category and exception features (HCLoader.cs:1899-1917). Everything else is what the loader writes: stem names with regions, a compound rule, two suffix rules.
- `compound-member-stated-gen-sg`: Not producible by HCLoader today (aspirational, ADR 0001, LT-22942). The rule's member stated form is NonHeadRequiredHeadFeatures; HCLoader reads only the member's category and exception features (HCLoader.cs:1899-1917). Everything else is what the loader writes: stem names with regions, a compound rule, two suffix rules.
- `compound-member-stated-gen-only`: Not producible by HCLoader today (aspirational, ADR 0001, LT-22942). The rule's member stated form is NonHeadRequiredHeadFeatures; HCLoader reads only the member's category and exception features (HCLoader.cs:1899-1917). Everything else is what the loader writes: stem names with regions, a compound rule, two suffix rules.
