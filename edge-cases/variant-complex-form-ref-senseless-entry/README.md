# variant-complex-form-ref-senseless-entry

A sense-less FieldWorks entry `tu` whose one `LexEntryRef` is a complex-form ref (`ComplexEntryTypes` set, `VariantEntryTypes` empty, `RefType` 1) to the stem `ta`. HCLoader treats every entry ref of a sense-less entry as a variant source, whatever its type (`LoadLexEntries`, `HCLoader.cs:639-668`), and `GetInflTypes` yields the plain (null) type when `VariantEntryTypes` is empty (`HCLoader.cs:706-710`), so `tu` is loaded once under `ta`'s Noun MSA by `LoadLexEntryOfVariant` (`HCLoader.cs:782-856`), with `ta`'s morpheme name. An importer that models the ref as a complex form only never builds `tu`.

## What it pins

- `ta`: the main stem (control).
- `tu`: parses as `TA`, the variant copy under `ta`'s MSA.
- `tata`: no analysis. The grammar has no compounding rule, so the entry copy does not compound with its stem (control).

Without the `tu` entry the word has no analysis (checked at `ba6dfa10`).

## Grammar shape

`grammar.xml` is the per-copy form: one stratum holds `ta` and `tu`, both with `MorphemeId` `TA`. Nothing was converted from the staged grammar. The grammar cannot itself say the entry came from a complex-form ref, so what the test case holds an importer to is the loader's behaviour on that ref, which this suite pins as the resulting grammar.

## Reference

Every row was taken with `hc-conformance --propose` at sillsdev/machine `ba6dfa10` (tip of #615, the suite pin). The three staged rows, taken at `aab4c598`, replayed unchanged.

## FieldWorks source witness

None is stored. PanGloss staged a `fieldworks/project.fwdata` (authored with `xample-projector author --variant-of eTu=eTa`, then the `LexEntryRef` edited by hand to carry the stock "comp. of" type and `RefType` 1) without the `phonology-mutations.yaml` and `WritingSystemStore/` this suite's witness shape requires, and the hand edit is outside what section 3 of AGENTS.md allows. Its data was read against the loader: `tu` has no senses or MSAs, one `LexEntryRef` (`ComplexEntryTypes` `1f6ae209-141a-40db-983c-bee93af0ca3c`, no variant types, component `ta`) and one stem MoStemAllomorph; `ta` has a sense and a Noun MoStemMsa. That is the input `HCLoader` turns into this grammar. `fieldworks_producible: true` therefore rests on the loader source (FieldWorks origin/main `d36ff645`), not on a certified witness.

Source: PanGloss#174 (staging `conformance-staging/edge-cases/variant-complex-form-ref-senseless-entry`).

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `cf` | `edge-cases/variant-complex-form-ref-senseless-entry` | [XAmple] a sense-less entry whose only entry ref is a complex-form ref, which HCLoader loads as a variant of its component (PanGloss#174). | unchanged |
| `ao` | `edge-cases/variant-of-abstract-only-main-entry` | [XAmple] a variant whose main entry has only an abstract stem allomorph is still loaded under the main entry's MSA, while the main entry's own form has no analysis (2 words; sillsdev/PanGloss#926, #927). | `m`→`b`, `o`→`d`, `s`→`f`, `u`→`g` |
| `ct` | `edge-cases/variant-clitic-typed-form` | [XAmple] a sense-less enclitic entry whose variant ref names a stem, loaded in the clitics stratum as a stem copy and as a clitic rule (PanGloss#174). | `a`→`h`, `e`→`j`, `k`→`l`, `t`→`n`, `u`→`p` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-12-10-2).

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `variant-of-abstract-only-main-entry` (cell `ao`)

A FieldWorks variant `su` whose main entry `mo` has only an abstract stem allomorph. HCLoader skips abstract stem allomorphs (`HCLoader.cs:598`, `IsValidLexEntryForm`) and runs `LoadLexEntries` only when `stemAllos.Count > 0` (`HCLoader.cs:279-299`), so `mo` loads no entry of its own, but `LoadLexEntries` walks the variant's entry ref and `LoadLexEntryOfVariant` (`HCLoader.cs:782-856`) loads `su` once under `mo`'s Noun MSA, with `su`'s own allomorph and `mo`'s sense gloss (`HCLoader.cs:811, 959`). An engine that selects the main MSA only when the main entry has a loadable stem allomorph either drops the variant or fails an internal consistency check (PanGloss#926).

#### What it pins

- `su`: parses as `MO`, the variant under the abstract-only main entry's MSA.
- `mo`: no analysis (control; the abstract allomorph is never loaded).

The grammar holds only the per-copy form (one `su` entry, no `mo`), so the case pins what HCLoader writes, and the loader path is held by the source cites. An engine reading this grammar cannot hit PanGloss#926; that needs a FieldWorks import.

#### Reference

Rows come from `hc-conformance --propose` at the suite pin (`reference.commit`, fpc-ref-002bef18), which printed no patch.

#### FieldWorks source witness

None is stored; `fieldworks_producible: true` rests on the loader source (HCLoader.cs lines above), not on a certified witness. Synthetic forms.

### `variant-clitic-typed-form` (cell `ct`)

A sense-less FieldWorks entry `=ke` of the enclitic morph type, whose one variant entry ref names the stem `ta`. HCLoader splits every entry's forms into stem and clitic buckets and runs `LoadLexEntries` and `LoadMorphologicalRules` for each (`HCLoader.cs:299-305`), so the variant is loaded in the Clitics stratum twice, both times under `ta`'s Noun MSA: as a stem copy (`LoadLexEntryOfVariant`, `HCLoader.cs:782-856`) and as a clitic rule (`LoadMorphologicalRules`, `HCLoader.cs:896-924`, which for a stem MSA calls `LoadCliticAffixProcessRule`). An engine that builds variants for the stem bucket only parses `ke` and never `take`.

#### What it pins

- `ta`: the main stem (control).
- `ke`: the variant's Clitics-stratum stem copy parses alone as `ta`'s MSA (`TA`).
- `take`: the variant's clitic rule `mrKe` attaches to `ta` (`TA+TA`).
- `keke`: the clitic rule attaches to the variant's own stem copy.
- `tu`, `keta`: no analysis. `tu` is spelled by nothing; `keta` shows the enclitic never precedes its host and that the two stems do not compound.

Without the rule, `take` and `keke` have no analysis; without the stem copy, `ke` and `keke` have none (checked at `ba6dfa10`).

#### Grammar shape

`grammar.xml` is the per-copy form: `Main` holds `ta`; a second stratum named `Clitics` holds the clitic rule `mrKe` (no part of speech, listed in that stratum's `morphologicalRules`) beside the stem copy `eKe` with the same `MorphemeId` as `ta`. No `isCliticRule` attribute is set: the rule is a clitic by its stratum's name. HCLoader also makes a Surface stratum, which would hold no rule here (the same two-stratum form as `adhoc-prohibition-variant-enclitic-first`). Nothing was converted from the staged grammar.

#### Reference

Every row was taken with `hc-conformance --propose` at sillsdev/machine `ba6dfa10` (tip of #615, the suite pin). The five staged rows, taken at `aab4c598`, replayed unchanged; `keta` is new.

#### FieldWorks source witness

None is stored. PanGloss staged a `fieldworks/project.fwdata` (authored with `xample-projector author --variant-of eTe=eTa`, then the variant's MoStemAllomorph morph type was edited from stem to enclitic by hand) without the `phonology-mutations.yaml` and `WritingSystemStore/` this suite's witness shape requires, and the hand edit is outside what section 3 of AGENTS.md allows. Its data was read against the loader: the entry has no senses or MSAs, one `LexEntryRef` (RefType 0, no variant types) to `ta`, and one MoStemAllomorph of the enclitic type (`d7f713e1-e8cf-11d3-9764-00c04f186933`); `ta` has a Noun MoStemMsa. That is the input `HCLoader` turns into this grammar. `fieldworks_producible: true` therefore rests on the loader source (`FieldWorks` origin/main `d36ff645`), not on a certified witness.

Source: PanGloss#174 (staging `conformance-staging/edge-cases/variant-clitic-typed-form`).

### Former comments

The comments of the words.yaml headers and grammar.xml files before the merge, which the merged files do not carry (ids and letters are the former ones; the cell table translates them).

#### `variant-complex-form-ref-senseless-entry`
words.yaml header: Synthetic; no real language. tu is a sense-less entry whose one LexEntryRef is a complex-form ref (no variant types) to ta; HCLoader loads every entry ref of a sense-less entry as a variant source (HCLoader.cs:639-668, GetInflTypes 706-710).
grammar.xml comment: A complex-form LexEntryRef on a sense-less entry is a variant source for HCLoader. In FieldWorks the stem ta is an entry with one Noun MoStemMsa and a sense. Its sibling tu is an entry with no senses and no MSAs whose one LexEntryRef carries a complex-form type (ComplexEntryTypes, RefType 1, no VariantEntryTypes) and component ta. HCLoader walks every EntryRefsOS item of a sense-less entry as a variant source, whatever its type (LoadLexEntries, HCLoader.cs:639-668), and GetInflTypes yields the plain (null) type when VariantEntryTypes is empty (HCLoader.cs:706-710), so tu is loaded once under ta's Noun MSA, with ta's morpheme name. This grammar is that per-copy form.

#### `variant-of-abstract-only-main-entry`
words.yaml header: Synthetic; no real language. su is a variant of mo, whose only stem allomorph is abstract; HCLoader skips that allomorph (HCLoader.cs:598, IsValidLexEntryForm; LoadLexEntries only when stemAllos.Count > 0, HCLoader.cs:279-299) but still loads su under mo's MSA (HCLoader.cs:639-668, 782-856).
grammar.xml comment: A variant whose main entry has only abstract stem allomorphs is still loaded. In FieldWorks the stem mo is an entry with one Noun MoStemMsa and one stem allomorph, which is abstract. Its sibling su is an entry with no senses and no MSAs, one concrete stem allomorph, and one variant LexEntryRef whose component is mo. HCLoader skips the abstract allomorph (IsValidLexEntryForm, HCLoader.cs:598; LoadLexEntries runs only when stemAllos.Count > 0, HCLoader.cs:279-299), so mo contributes no allomorph to its own entry, but LoadLexEntries walks su's entry ref and LoadLexEntryOfVariant (HCLoader.cs:782-856) loads su once under mo's Noun MSA with su's own allomorphs and mo's sense gloss (HCLoader.cs:811, 959). This grammar is that per-copy form: one entry su, part of speech Noun, gloss MO; mo itself has no entry.

#### `variant-clitic-typed-form`
words.yaml header: Synthetic; no real language. =ke is a sense-less entry of the enclitic morph type with a variant ref to ta; HCLoader runs LoadLexEntries and LoadMorphologicalRules for the clitic forms too (HCLoader.cs:299-305), so =ke is a Clitics-stratum stem copy and a clitic rule under ta's Noun MSA (the per-copy grammar form, see adhoc-prohibition-variant-enclitic-first).
grammar.xml comment: A variant entry whose form is of the enclitic morph type is loaded in the Clitics stratum. In FieldWorks the stem ta is an entry with one Noun MoStemMsa. =ke is an entry with no senses and no MSAs, of the enclitic morph type, whose one variant LexEntryRef has component ta. HCLoader runs LoadLexEntries and LoadMorphologicalRules once per stratum with that stratum's forms (HCLoader.cs:299-305), so =ke is loaded like any enclitic: a stem entry copy and a clitic MorphologicalRule in the stratum named Clitics, both under ta's MSA (LoadLexEntryOfVariant, HCLoader.cs:782-856; LoadMorphologicalRules, HCLoader.cs:896-924). This grammar is that per-copy form (see adhoc-prohibition-variant-enclitic-first).
