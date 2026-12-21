# same-form-allomorphs-by-class

Test cases of one family folded into one grammar of 5 cells; this test case keeps the id of its first member and the other members' ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar has no phonological feature system and no `cell` feature. The cells are kept apart by their disjoint letters, parts of speech and inflection classes; the `uc` affix and template require `posN_uc`, which only `uc` stems carry.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bc` | `edge-cases/same-form-allomorphs-by-class` | [XAmple] one suffix entry after Merge Entry, whose lexeme form `ra` needs inflection class A and whose alternate form `ra` needs class B; `katra` and `motra` parse, a class C stem has no parse (sillsdev/motif#943). | unchanged |
| `cc` | `edge-cases/class-conditioned-allomorph-does-not-block` | [XAmple] a suffix whose earlier allomorph requires an inflection class blocks the later unconditioned allomorph only for roots of that class (`basku` parses, `banku` does not). | `a`→`d`, `b`→`f`, `k`→`g`, `n`→`h`, `s`→`j`, `u`→`l` |
| `fe` | `edge-cases/disjunctive-folded-env-blocks` | [XAmple] a suffix whose earlier allomorph has its left context folded into its input pattern (no environments), so for `banku` its disjunctive property blocks the later lexeme-form allomorph and the word has no parse; `basku` and `banka` parse. | `a`→`p`, `b`→`q`, `k`→`v`, `n`→`w`, `s`→`x`, `u`→`z` |
| `uc` | (added for Motif #382, not folded) | [XAmple] an affix restricted to the subclasses of one parent class P: stems of either subclass take it, a stem of the top-level class X and a stem with no class (and no default class) do not, and a stem the part of speech's default class tags with a subclass does (5 words). | `a`→`b`, `i`→`à`, `k`→`á`, `l`→`â`, `m`→`ã`, `n`→`ä`, `o`→`å`, `p`→`æ`, `r`→`ç`, `s`→`è`, `t`→`é` |
| `tw` | (added for PanGloss #890, not folded) | [XAmple] same-form allomorph twins of one affix in an unordered stratum with affix templates: twins that differ in required environment or inflection class (each order), disjunctive and free-fluctuating twins, a prohibition naming one twin, twins under a maximum application count, twins in a compound's head and after the compound, a twin followed by rules outside the template, and twins that behave the same (98 words in 8 sub-cases). | the cell's own alphabet, mapped by `scripts/cellmerge.py` (the sub-cases' words use the letters of the replay table above, not the standalone ones) |

Cell `uc` pins Motif #382 (the Tamil dative and Swahili causative shape: an affix on every inflection class except one). In FieldWorks terms X stays a top-level class, the other classes are subclasses of one parent P, and the affix is restricted to P; `HCLoader.LoadAllInflClasses` expands P into its subclasses, so the allomorph requires `clsA` and `clsB`. A stem with no class and no default class carries no class feature (`LoadLexEntry` adds a class only when `GetInflClass` finds one), so it never matches the restricted allomorph (the detecting word, `kisni` in the former letters). Once the part of speech has a default class under P, `GetInflClass` falls back to it (walking parent categories) and FieldWorks tags the otherwise unclassed stem with it, so the affix applies (`patni`); in the XML that stem is simply a class A stem, and the word is the control that the unclassed one differs by having no class. Sources: Black 2025, section 2.1.2.6 and rule 29 (3b). The five words are `takni`, `molni`, `pirni`, `kisni` and `patni` in the former letters; the table translates them and each note says what it pins. The rows come from a replay at `reference.commit` and agree with the intended answers, so there is no `status.yaml` row. The cell has no phonological features, like the others, so the grammar stays XAmple and has no `cell` feature: the letters and the MPR class features keep the cells apart (the `uc` affix needs `clsA_uc` or `clsB_uc`, which only `uc` stems carry).

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-12-10-2).

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `class-conditioned-allomorph-does-not-block` (cell `cc`)

An inflection-class-conditioned earlier suffix allomorph blocks the later unconditioned one only for words of
its class. `basku` (class B) parses with the later allomorph; `banku` (class A) does not. Pins Motif #1159. No engine fails this case: it pins HermitCrab's mechanism (Allomorph.cs:127-148), and the defect was in Motif's composer (motif#1159).

### `disjunctive-folded-env-blocks` (cell `fe`)

Pins sillsdev/PanGloss#444 (Motif #316). One suffix rule `mrDat` has two allomorphs, in this order:

- allomorph 0, input `stem* n`, adds `ka`: what `HCLoader.cs` builds for a FieldWorks suffix allomorph with the
  environment `/ n _`. The left context is folded into the input pattern and no `AllomorphEnvironment` is written
  (`Environments` is empty).
- allomorph 1, input `stem+`, adds `ku`: the lexeme form.

Roots `ban` and `bas`. C# HermitCrab's disjunctive property (`SynthesisAffixProcessRule`) stops after an allomorph
that produced output when it has no environments and does not free-fluctuate with the next one, so `banku` is
never offered allomorph 1: allomorph 0 matches the stem `ban`, the word it builds is `banka`, validity rejects
it against the surface, and `ban+ku` has no parse. This is documented HermitCrab behaviour, not a defect. PanGloss
agrees on the result; its guided synthesis discards allomorph 0's output silently rather than rejecting it
later, which is the explanation gap in PanGloss#444.

| word | C# result | pins |
|---|---|---|
| `banku` | no parse | the #444 shape |
| `basku` | `bas+DAT` | control: allomorph 0 does not match `bas`, allomorph 1 applies |
| `banka` | `ban+DAT` | the alternate itself still parses |
| `ban` | bare root | control |

The rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70`, the tip of
machine #615 returned in `hc-conformance` self-check mode.
FieldWorks producibility is read from `HCLoader.cs` (`LoadFormAffixProcessAllomorph`); no `fieldworks/` witness is
claimed.

### Former producibility notes

The `fieldworks_producible_notes` of the absorbed test cases, which the merged `words.yaml` cannot carry (it keeps one string, the survivor's).

- `class-conditioned-allomorph-does-not-block`: Read from HCLoader.cs, not witnessed by a project. One inflectional affix entry (an affix-template slot rule; a derivational affix would give every allomorph one class list, HCLoader.cs 1015-1018) with two MoAffixAllomorphTags forms: LoadAffixProcessAllomorphs writes one AffixProcessAllomorph per form, and LoadAllInflClasses(affixAllo.InflectionClassesRC) writes the first form's required class. The second form has no class.

### Former comments

The comments of the words.yaml headers and grammar.xml files before the merge, which the merged files do not carry (ids and letters are the former ones; the cell table translates them).

#### `same-form-allomorphs-by-class`
grammar.xml comment: The shape of a FieldWorks project after Merge Entry joins two suffix entries spelled ra: one entry, one inflectional MSA, whose lexeme form ra is restricted to inflection class A and whose alternate form ra is restricted to class B. The loader writes one allomorph per form (HCLoader.LoadAffixProcessAllomorphs, MoAffixAllomorphTags case) and gives each the form's own classes (LoadAllInflClasses(affixAllo.InflectionClassesRC)), so the rule has two allomorphs with the same form that differ only in their required class. The stems are kat (A), mot (B) and sut (C), and the suffix slot is required.

#### `class-conditioned-allomorph-does-not-block`
grammar.xml comment: A suffix with two allomorphs. HCLoader (Src/LexText/ParserCore/HCLoader.cs ~1164-1172) writes each affix allomorph as an AffixProcessAllomorph whose RequiredMprFeatures are the allomorph's InflectionClassesRC. The rule sits in an affix-template slot, because only there does HCLoader keep per-allomorph classes (a derivational rule gets one class list, HCLoader.cs 1015-1018). Allomorph 0 (adds ka) requires inflection class icA; allomorph 1 (adds ku) has no class. An earlier allomorph blocks a later one only for words where it applied (Machine Allomorph.cs IsWordValid, disjunctive check), so a class-B root skips allomorph 0 and takes allomorph 1, while a class-A root is blocked from allomorph 1. Pins Motif #1159: a class-conditioned earlier alternate is restricted, not unconditioned.

#### `disjunctive-folded-env-blocks`
grammar.xml comment: An earlier suffix allomorph whose left context is folded into its input pattern, then the lexeme-form allomorph. HCLoader builds a FieldWorks suffix allomorph with environment "/ n _" as the input pattern "stem* n" and no AllomorphEnvironment. Allomorph 0 (input stem* n, adds ka) comes before allomorph 1 (input stem+, adds ku). For banku, allomorph 0 matches the stem ban and, with no environments, its disjunctive property stops allomorph 1 from applying, so ban+ku has no parse (C# and PanGloss agree). Pins sillsdev/PanGloss#444 (Motif #316).

## Cell `tw`: same-form allomorph twins (PanGloss #890)

PanGloss searches once for an allomorph and replays the result for the other allomorphs of the same affix with the same form ("twins"). The cell holds words where twins must not come out the same, and words where they do. It is one cell of eight sub-cases; each sub-case has its own part of speech (`pEnv`, `pCls`, `pDis`, `pCo`, `pMax`, `pCmp`, `pPost`, `pAll`), rules, roots and, where it has one, affix template, so the sub-cases cannot interact. A twin's identity shows in the count of readings: the signature does not name an allomorph, so a twin that fits adds a reading with the same signature (the C# engine keeps twins apart, as `Word.ValueEquals` compares the allomorph trail).

| Sub-case (part of speech) | Twins | Words show |
|---|---|---|
| `env` | `ka` with the left context `a` then `i`; `ki` in the reverse order; both in template slots | the fitting twin is found whichever is listed first; no fitting twin means no parse |
| `cls` | `ga` requiring class A then B; `gi` reversed; `go` twice requiring A | same, by inflection class; equal twins give two readings |
| `dis` | `ha` (left `a`, then unconditioned); `hi` (unconditioned, then left `a`); `hu` twice; `ho` twice with the same environment | disjunction leaves one reading; free fluctuation gives two |
| `co` | `wa` twice; allomorph prohibitions on one twin (`lat`, `vat`) or both (`zat`, one prohibition each); a morpheme prohibition on the rule (`jat`) | a prohibition naming one twin leaves the other; naming both, or the morpheme, blocks |
| `max` | `su` (left `a`, left `u`) and `ta` twice, both capped at 2 applications | the third application fails; twins multiply per application |
| `cmp` | `cu` (left `a`, left `u`, an unslotted rule) in a compound's head and after the compound; template twin `qa` after the compound or after a twin in the head | a twin in the head or after the compound parses, and the two positions give different words; `cu` in both places gives no parse, because the default cap of 1 (`AffixProcessRule.cs:28`) is counted on the head word's lineage (`AnalysisAffixProcessRule.cs:73`, `SynthesisAffixProcessRule.cs:46`, `Word.cs:371,387,405,438`; the compound output clones the head word, `SynthesisCompoundingRule.cs:236`). The reference keeps only a bare-root non-head (`AnalysisCompoundingRule.cs:66-70`), so no twin can sit in the non-head: `[na][nucu]` is `cu` on the compound. Intended by the code, not a defect |
| `post` | template twins `ya` and free twins `yi`, followed in analysis by a suffix, a prefix and a null affix outside the template | the twin's result must be continued correctly |
| `all` | free twins in two slots, a prefix, a null affix and a compound (the draft in PanGloss's `fpc-890.md`); also the prefix with both slots (`βþðñóñóþ`, 12 readings), the compound with both slots (`ðêðñóñóþ`, 12) and all three (`βþðêðñóñóþ`, 32, the draft's `amimidt` shape), the combinations the cell lacked (fpc#224) | every reading kept with its own allomorph |

Why a cell and not a new test case (building-grammars section 2, rung 3): this test case already holds the same-form allomorph family and its template cells; no existing word reaches these shapes (`git grep` of the twin shapes finds twins in this test case, `adhoc-prohibition-affix-environment-copies` and `allomorph-prohibition-merged-alternatives`, none with disjunctive or free twins in a template, a cap, a compound member or rules after the template). Every earlier word replays unchanged (`hc-conformance --propose` prints no patch).

Producibility (`HCLoader.cs`, read from the loader, no witness): a template slot rule's allomorphs are `AffixProcessAllomorph`s from `LoadAffixProcessAllomorphs`, which writes one per form and environment (a suffix's left environment is folded into the input pattern, as in cell `fe`: the twins' input is the stem then one segment, and no `RequiredEnvironments` is written) and the class features of `LoadAllInflClasses` (`requiredMPRFeatures`, 1015-1018, 1050); an unslotted derivational rule and a compounding rule are as in their own rows of `fieldworks-writable-shapes.tsv`; the cap is the `AffixRule maxApps` reader (FieldWorks PR #1263, unmerged, as in `affix-multiple-application`); ad hoc prohibitions are `LoadAllomorphCoOccurrenceRules` and `LoadMorphemeCoOccurrenceRules` (2213-2308), which write one rule per member of the "rest of" product, so a rule naming two twins in one `otherAllomorphs` bars only their co-occurrence and the cell uses one rule per twin.

Left out: twins that differ in part of speech or stem name within one rule. `LoadInflAffixProcessRule` and `LoadDerivAffixProcessRule` write the part of speech (`1035-1036`) and `RequiredStemName` (1009-1011) once per rule, from one MSA, so FieldWorks cannot put two same-form allomorphs of one rule under different ones; two MSAs give two rules (the homophone rules of `convergent-stemname-mpr-homophones`, which sillsdev/machine#653 covers). Slot rules never carry a stem name (1025-1055), and an excluded environment is never written.

Mutation (building-grammars section 3): in a scratch copy, the second `rEnvA` twin was given the first twin's environment (left `a` instead of `i`) and the class B twin of `rClsA` was made to require class A. Nine words changed: `paka` went from one reading to two, `pika` and `buga` to no parse, and their companions with them; the other cells' words and the controls did not move.
