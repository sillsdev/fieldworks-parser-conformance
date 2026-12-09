# same-form-allomorphs-by-class

Test cases of one family folded into one grammar of 3 cells; this test case keeps the id of its first member and the other members' ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `bc` | `edge-cases/same-form-allomorphs-by-class` | [XAmple] one suffix entry after Merge Entry, whose lexeme form `ra` needs inflection class A and whose alternate form `ra` needs class B; `katra` and `motra` parse, a class C stem has no parse (sillsdev/motif#943). | unchanged |
| `cc` | `edge-cases/class-conditioned-allomorph-does-not-block` | [XAmple] a suffix whose earlier allomorph requires an inflection class blocks the later unconditioned allomorph only for roots of that class (`basku` parses, `banku` does not). | `a`→`d`, `b`→`f`, `k`→`g`, `n`→`h`, `s`→`j`, `u`→`l` |
| `fe` | `edge-cases/disjunctive-folded-env-blocks` | [XAmple] a suffix whose earlier allomorph has its left context folded into its input pattern (no environments), so for `banku` its disjunctive property blocks the later lexeme-form allomorph and the word has no parse; `basku` and `banka` parse. | `a`→`p`, `b`→`q`, `k`→`v`, `n`→`w`, `s`→`x`, `u`→`z` |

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
