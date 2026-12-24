# How the FieldWorks parsing framework works

FieldWorks turns a linguist's project into a parser grammar, HermitCrab parses words in two passes, and this conformance suite checks engines against those rules.

## From a FieldWorks project to a parsed word

A FieldWorks project stores lexicon entries, phonological rules, morphological rules, templates, and parser settings in a `.fwdata` file (LibLCM). FieldWorks never writes `HermitCrabInput` XML directly. At parse time, `HCLoader.cs` projects the project into HermitCrab's in-memory model, which serializes to the `HermitCrabInput` XML format defined by [HermitCrabInput.dtd](../HermitCrabInput.dtd):

- Character definition table: segments, boundary markers (`#` and `+`), and orthographic representations.
- Feature systems: symbolic phonological features and syntactic head features (inflectional features and category features).
- Natural classes and stem names (regions of syntactic features that restrict which stem allomorph can appear).
- Morphological/phonological rule feature groups: `inflClasses`, `exceptionFeatures`, and `lexEntryInflTypes`.
- Phonological rules and metathesis rules.
- Strata (`Morphology`, `Clitics`, `Surface`, plus any custom strata from the `Strata` parser parameter), each holding its lexicon entries and rules (`Surface` holds phonological rules only, with no morphological rules).
- Co-occurrence rules (morpheme and allomorph ad-hoc prohibitions).

Because `HCLoader.cs` writes less than the XML DTD can describe, a grammar belongs in this suite only if a real FieldWorks project can produce it through the loader ([fieldworks-cannot-say.md](fieldworks-cannot-say.md)).

## HermitCrab's two-pass analysis-by-synthesis loop

HermitCrab parses a word in two mirror-image passes: it strips the word down to propose candidate underlying stems, then rebuilds each candidate from scratch to verify it produces the original surface form.

1. Analysis (tear-down, outermost stratum to innermost). Inside each stratum, HermitCrab un-applies phonological rules first, then un-applies inflectional affix templates, morphological rules, and compounding rules. Un-application guesses what might have been deleted, changed, swapped, or stripped off, so one surface word can branch into many candidates.
2. Lexical lookup (the hinge). Every stripped candidate is looked up in the lexicon. When root guessing is enabled (`guessRoot` / `GuessRoots`), shapes that do not match a stored root can also enter synthesis via the `LexicalGuess` path. `Morpher.Synthesize` places lexical lookup at the start of the build-up pass.
3. Synthesis (build-up, innermost stratum to outermost). Inside each stratum, morphological rules and inflectional affix templates run first and can call each other recursively. Phonological rules run last, in order, turning the underlying stem plus affixes into a surface form. If that synthesized surface form matches the input word, the candidate survives.
4. Final validity checks. Synthesis also enforces constraints that cannot always be checked during tear-down: phonological environments on allomorphs, stem names and their feature regions, morpheme and allomorph co-occurrence (ad-hoc) prohibitions, bound roots that cannot surface alone, and disjunctive allomorph precedence (the earlier allomorph in the list whose environment fits wins over a later one, unless they free-fluctuate).

[rule-order.md](rule-order.md) gives the exact stratum ordering and explains why phonology cannot feed morphology within one stratum, yet can feed morphology across strata.

## How this conformance suite fits around it

Each test case in `languages/` or `edge-cases/` holds two authored files: `grammar.xml` and `words.yaml`.

- `reference.commit` names the single C# HermitCrab build that generates expected parses ([ADR 0002](adr/0002-reference-is-the-only-source-of-expected-results.md), [ADR 0003](adr/0003-reference-commit-may-be-unmerged.md)).
- `status.yaml` records every tracked departure from the reference: `reference-defect` rows give the `intended` answer that consumers must match ([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)), `pending-upstream` rows wait on an upstream FieldWorks or Machine change, and `Won't fix:` reasons mark declined-rule rows where consumers are not graded on `intended` (while still required to emit the declined-rule diagnostic; [ADR 0014](adr/0014-declined-rules.md)).
- `fieldworks/` witness directories store real `.fwdata` projects (52 test cases total, including 12 stress grammars) that prove `HCLoader.cs` can produce those grammars ([witnesses.md](witnesses.md)).
- `declined-rules.tsv` and `declined-shapes.tsv` list every rule shape the owner has declined for now, along with the one-sound workaround and issue link ([ADR 0014](adr/0014-declined-rules.md)).
- `tools/pair-grid/` systematically pairs rule steps in tiny generated grammars to find places where analysis fails to parse back a word that synthesis generated ([tools/pair-grid/README.md](../tools/pair-grid/README.md)).

## What the framework can express

Phonology:
- Symbolic phonological features, natural classes, and alpha variables (`+`/`-` feature agreement inside rewrite rules).
- Rewrite rules covering single-sound changes, deletions, insertions, 1-to-2 expansions (`a > bb`), 2-to-1 merges (`ai > e`), and multi-sound rules with ordered subrules.
- Metathesis rules that swap two sequences (adjacent or separated by a middle context).
- Application modes: left-to-right iterative, right-to-left iterative, and simultaneous.
- Word (`#`) and morpheme (`+`) boundary markers inside rules and environments.

Morphology:
- Prefixes, suffixes, infixes, and circumfixes.
- Full and partial reduplication (bracketed copying `[...]` patterns).
- Subtractive truncation rules.
- Zero affixes.
- Inflectional templates with required and optional slots, slot ordering, and inflection classes.
- Derivational affix rules (changing category or features), unclassified/partial rules, and compounding rules (endocentric and exocentric, with recursion caps on endocentric rules).
- Clitics and multi-stratum ordering.

Constraints and lexical machinery:
- Phonological environments on roots, prefixes, suffixes, and circumfixes (within the sites `HCLoader.cs` writes).
- Exception features (`exceptionFeatures` MPR group) and inflection-class restrictions (`inflClasses`).
- Stem names with syntactic feature regions.
- Morpheme and allomorph ad-hoc co-occurrence prohibitions (exclude only in FieldWorks).
- Irregular variant entries (`lexEntryInflTypes`) and optional root guessing.

## Characteristics and limits in practice

### Fixed per-stratum rule order

The reference engine uses a fixed cascade inside each stratum: morphology and templates before phonology in synthesis, and phonology before morphology and templates in analysis. `Stratum/cyclicity` and `phonologicalRuleOrder` are inert attributes in the engine; they do not change the order ([rule-order.md](rule-order.md)). Within one stratum, a phonological rule cannot feed a morphological rule. Across strata, stratum N's phonological output feeds stratum N+1's morphological input.

### Analysis-by-synthesis round-trip asymmetry

Synthesis only runs forward once per candidate, so it easily generates forms that analysis can fail to recover. Several engine limits cause these misses:

- `DelReapps` (`DeletionReapplications`, default `0` in [PROTOCOL.md](../PROTOCOL.md) section 8) caps how many times an analysis rewrite rule may reapply to recover consecutive deletions, including 1-to-2 expansions (for example, `a > dd` fails at 6 applications when `DelReapps=4`). A word requiring more reapplications than the cap can be generated without being parsed back.
- Analysis un-applies swaps and multi-sound rules over a single window. If a later rule alters, deletes, or inserts a sound inside that window, tear-down can miss the original pre-rule shape.
- Multi-subrule rules un-apply in a single ordered pass, so an earlier subrule's inverse can miss a form created when two subrules interacted.
- `AnalysisCompoundingRule` looks up non-head roots only in the compounding rule's own stratum's entries, so a non-head root defined in an earlier stratum fails to parse back (synthesis never runs earlier-stratum rules on the non-head; separately, FieldWorks and HermitCrab keep only bare-root non-heads).

### What real FieldWorks projects use

A read-only XML survey on 2026-12-24 inspected 14 distinct FieldWorks `.fwdata` projects (Cebuano, Icelandic, North Sami, Swahili, Tamil, Turkish, Ejagham, Indonesian, Amharic, Aweti, Mbugwe, Sena, `TestLangProj`, and an empty project `phl`), totaling 271 active phonological rules, 19 compounding rules, 264 inflectional templates, and 70,079 stem allomorphs.

Common in real projects:
- 1-to-2 expansions (`a > bb`): 143 subrules (North Sami 111, Tamil 30, Cebuano 2).
- Deletions: 89 rules (145 subrules) across 10 of 14 projects; 7 projects have two or more deletion rules (North Sami 48, Tamil 12, Icelandic 8, Cebuano 7, Mbugwe 7, Aweti 2, Indonesian 2).
- Multi-subrule rules: 84 rules across 6 of 14 projects (North Sami 43, Cebuano 18, Tamil 11, Icelandic 7, Turkish 4, Swahili 1).
- Single-sound insertions: 76 subrules (North Sami 40, Cebuano 21, Tamil 14, Mbugwe 1).
- 2-to-1 merges (`ai > e`): 22 subrules (North Sami 10, Cebuano 6, Amharic 5, Ejagham 1).
- Stem names: 91 across 6 of 14 projects (North Sami 58, Icelandic 13, Aweti 8, Swahili 6, Tamil 4, Turkish 2).
- Compounding rules: 19 across 5 of 14 projects (North Sami 7, `TestLangProj` 6, Sena 4, Amharic 1, Mbugwe 1).

Rare or absent in those 14 projects:
- Two-sound insertions (`0 > dd`): 0 rules.
- Active metathesis rules: 0 rules.
- Custom `<Strata>` parser parameters: 0 projects.
- Infixes and `[...]` reduplication rules: 0 rules.
- Self-overlapping two-sound changes: 5 rule parts total, all North Sami geminate devoicing (`bb > pp`, `dd > tt`, `gg > kk`, `zz > cc`, `žž > čč`). Splitting each into two one-sound rules causes 0 stem-final cluster collisions across all 19,198 North Sami stem allomorphs. (The 36 two-sound rule parts in Cebuano, 1 in Aweti, and 2 in Mbugwe have zero self-overlap.)

## Three separate boundaries

This repository keeps three kinds of limitation separate so contributors and engine authors do not confuse them.

| Boundary | Where it is tracked | Meaning |
|---|---|---|
| Shapes FieldWorks cannot write | [fieldworks-cannot-say.md](fieldworks-cannot-say.md), [ADR 0004](adr/0004-scope-fieldworks-producible-only.md), [ADR 0013](adr/0013-every-unwritable-shape-has-a-verdict.md) | Valid in the DTD, never written by `HCLoader.cs`. Each shape carries a verdict (`FieldWorks bug`, `don't care`, or `uncertain`); open bugs without a Jira ticket sit under `fpc#281`. |
| Declined rule shapes | [ADR 0014](adr/0014-declined-rules.md), `declined-shapes.tsv`, `declined-rules.tsv`, `.github/ISSUE_TEMPLATE/declined-rule.yml` | Writable by FieldWorks, ruled won't fix for now. Has two shapes: `insert-many` (`0 > dd`) and `change-many-overlap` (`bb > pp`, `ab > dd`, simultaneous `aa > db`), each with a one-sound split workaround. Parsers report them and still load the grammar. |
| Tracked engine defects | `status.yaml`, [tools/pair-grid/README.md](../tools/pair-grid/README.md) | Writable and in scope, where the reference engine produces the wrong result or misses a parse. `tools/pair-grid` maps 2,580 rule-pair combinations (`fpc#295`): 1,747 writable and 833 not writable. |

In the 2026-12-24 pair-grid run (656 units, 25,265 planned grammars), dropping the 348 `insert-many` cells leaves 987 tested writable cells: 347 pass, 317 match a known issue, 304 match a known issue by shape, and 19 are unexplained (mostly `DelReapps=4` cap exhaustion on 1-to-2 expansions and simultaneous width-2 merge overlaps).
