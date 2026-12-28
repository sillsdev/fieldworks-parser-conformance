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
- `declined-rules.tsv` and `declined-shapes.tsv` list every rule shape the owner has declined for now, along with the alternative and request link ([ADR 0014](adr/0014-declined-rules.md)).
- `tools/pair-grid/` systematically pairs rule steps in tiny generated grammars to find places where analysis fails to parse back a word that synthesis generated ([tools/pair-grid/README.md](../tools/pair-grid/README.md)).

For what to do with a grammar, word or parser difference, see [deciding.md](deciding.md).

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
| Declined rule shapes | [ADR 0014](adr/0014-declined-rules.md), `declined-shapes.tsv`, `declined-rules.tsv`, `.github/ISSUE_TEMPLATE/declined-rule.yml` | Writable by FieldWorks, ruled won't fix for now. Has three shapes: `insert-many` (`0 > dd`) and `change-many-overlap` (`bb > pp`, `ab > dd`, simultaneous `aa > db`), each with a one-sound split, and `merge-overlap` (simultaneous `aa > d`), made iterative. Parsers report them and still load the grammar. |
| Tracked engine defects | `status.yaml`, [tools/pair-grid/README.md](../tools/pair-grid/README.md) | Writable and in scope, where the reference engine produces the wrong result or misses a parse. `tools/pair-grid` maps 2,580 rule-pair combinations (`fpc#295`): 1,747 writable and 833 not writable. |

In the 2026-12-24 pair-grid run (656 units, 25,351 planned grammars), dropping the 348 `insert-many` cells leaves 1,054 tested writable cells (0 not exercised, 0 unexplained): 402 pass, 350 match a known issue, and 302 match a known issue by shape, alongside 314 impossible, 27 hidden by `sillsdev/machine#691`, and 4 crashed or not run.

## How XAmple, HermitCrab, and PanGloss compare

FieldWorks ships XAmple alongside HermitCrab, and PanGloss is a Rust port of HermitCrab. All three read FieldWorks projects, though they differ in parsing model, phonology support, and which test cases they run.

| Aspect | XAmple | HermitCrab (C#) | PanGloss (Rust) |
|---|---|---|---|
| Parsing model | Item-and-arrangement on orthographic letters | Item-and-process, unapplying and reapplying rules | Item-and-process, unapplying and reapplying rules |
| Phonological rules and features | Ignores both; FieldWorks's XAmple export omits them | Runs both; every letter must be a declared segment | Runs featureless, partial-feature, and full-feature grammars |
| Allomorph environments with feature-defined natural classes | Lost by FieldWorks's XAmple export (`LT-22825`; PanGloss [`070`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/070-xample-feature-class-environment.md)) | Bound and checked | Bound and checked |
| Stem names across a POS-changing derivation | Checked at the stem level (`FxtM3ParserToXAmpleGrammar.xsl`) | Checked at the end of synthesis | Checked at the end of synthesis ([stem-name-restricted-root-allomorph](../edge-cases/stem-name-restricted-root-allomorph/README.md), `PanGloss#1468`, `fpc#224`) |
| Undefined or partially featured phonemes | Works directly on orthographic letters | Rejects undeclared letters in input words (`InvalidShapeException`), and `HCLoader.cs` drops unsegmentable allomorphs ([ADR 0010](adr/0010-bad-data-cases.md)) | Supplies provisional definitions for undefined letters and underdefined projects ([PanGloss ADR 0008](https://github.com/sillsdev/PanGloss/blob/main/docs/adr/0008-provisional-definitions.md), [`076`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/076-underdefined-natural-class-membership-decision.md), [`078`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/078-xample-minimum-authored-phonology.md), [`086`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/086-stored-analyses-lost-to-authored-phonology.md); [`077`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/077-missing-natural-class-environment-info.md) keeps whole-environment drop). For partial-feature grammars, keeps generous unification and undoing on rewrite and morphological rules, excluding allomorph environments ([PanGloss ADR 0009](https://github.com/sillsdev/PanGloss/blob/main/docs/adr/0009-partial-feature-grammars.md), [`128`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/128-featureless-modify-from-input-keeps-every-root.md), [`129`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/129-unspecified-feature-satisfies-minus-pin.md)) |
| Suite coverage | Does not run the suite or act as a second reference; 58 conformance and 6 stress grammars form a descriptive subset with no phonological features or rules, and `stem-name-restricted-root-allomorph` (`deriv`) differs under XAmple ([subset](grammars.md#which-engines-run-which-grammars), [ADR 0004](adr/0004-scope-fieldworks-producible-only.md)) | All 146 conformance and 18 stress grammars | All 146 conformance and 18 stress grammars |

## PanGloss divergences from C# HermitCrab

PanGloss tracks its recorded differences from C# HermitCrab and related non-divergence notes in [PanGloss `docs/divergences/README.md`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/README.md), which lists 41 active entries (including XAmple-only `070`, harness-only `028`, and entries documenting no parse difference: `077`, `086`, `089`, `121`).

### Reference-defect and upstream-pending entries

These 16 entries cover differences tracked in upstream Machine or FieldWorks issues and PRs, including confirmed reference defects where PanGloss follows the intended answer.

| Entry | Upstream | What differs |
|---|---|---|
| [`049`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/049-copy-agreement-prune.md) copy-agreement pruning | `sillsdev/machine#634`, PR `#645` (merged; awaits `fpc` `reference.commit` and PanGloss oracle pin refresh, `fpc#224`) | Prunes disagreeing reduplication copies using the updated empty-copy rule |
| [`132`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/132-metathesis-analysis-pairs-a-switch-with-a-restored-segment.md) metathesis and restored optional | `sillsdev/machine#649` (`#520`) | Keeps both pairings when a deletion restores an optional segment beside a switch |
| [`133`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/133-metathesis-overlapping-morph-annotations.md) metathesis morph annotations | `sillsdev/machine#650` | Keeps shape order after a swap moves a segment out of its morph |
| [`135`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/135-affix-max-applications-honoured.md) per-affix `maxApps` | `sillsdev/FieldWorks#1263` (`LT-22699`) | Applies stored per-affix `maxApps` before FieldWorks merges `HCLoader` support |
| [`136`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/136-duplicate-representation-warn-and-skip.md) duplicate representation | `sillsdev/machine#665` (in this repo's `reference.commit`; awaits PanGloss's oracle pin refresh, `fpc#224`) | Warns and skips a duplicate phoneme or boundary representation; older C# builds threw before `sillsdev/machine#665` updated `XmlLanguageLoader` |
| [`137`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/137-rtl-metathesis-synthesis-boundary-between-switches.md) RTL metathesis boundary | `sillsdev/machine#649` | Keeps a skipped boundary in place during right-to-left metathesis synthesis |
| [`138`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/138-infix-split-root-allomorph-environment-whole-root.md) split-root and circumfix span | `sillsdev/machine#630` | Checks root and circumfix allomorph environments over the whole span |
| [`140`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/140-redundant-deletion-unapplications.md) redundant deletion unapplications | `sillsdev/machine#655` (in this repo's `reference.commit`; awaits PanGloss's oracle pin refresh, `fpc#224`) | Drops readings produced only by an accidental second deletion unapplication (superseded in effect by [`141`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/141-deletion-star.md)) |
| [`141`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/141-deletion-star.md) deletion star and joint unapplication | `sillsdev/machine#670`, `#679`, `#701` | Undoes a one-segment deletion as any number of copies, plus joint simultaneous unapplication |
| [`142`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/142-compound-nonhead-stem-name.md) compound non-head stem name | `sillsdev/machine#663`, `#677`, `LT-22942` | Checks a non-head root's stem name against its own member's features. The same reading in the [check against earlier allomorphs](../edge-cases/compound-nonhead-stem-name/README.md#the-check-against-earlier-allomorphs-sillsdevpangloss1819) is the conformance lead's application and is intended behaviour that PanGloss does not have yet (sillsdev/PanGloss#1819, open) |
| [`144`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/144-reference-defects-awaiting-machine-fixes.md) four suite reference-defect cases | `sillsdev/machine#500`, `#687`, `#691`, `#692`, `#727` | Tracks `compound-metathesis-root-drop`, `simultaneous-rule-deleted-node-shift`, `underspecified-phoneme-cells-featureless`, and `simultaneous-subrule-genuine-overlap` |
| [`145`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/145-generate-words-compound-output-pos.md) generated compound output POS | `sillsdev/machine#700` | Keeps compound rules apart in generation when output POS or member forms differ |
| [`146`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/146-swap-unapplied-at-every-place.md) swap unapplied at every place | `sillsdev/machine#649`, `#740` | Unapplies a swap rule at every matching site in analysis |
| [`147`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/147-subrule-rounds.md) rewrite subrule rounds | `sillsdev/machine#701` | Undoes the subrules of a rewrite rule in rounds |
| [`148`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/148-generate-from-analysis-affix-order.md) generate affix order | `sillsdev/machine#736` | Also applies affixes outermost first in generation from an analysis and keeps forms that parse back |
| [`149`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/149-compound-non-head-earlier-stratum.md) earlier-stratum compound non-head | `sillsdev/machine#738` (`PanGloss#1701`) | Searches strata `0..=k` for non-head roots when analyzing a compounding rule in stratum `k`, excluding later strata `j > k` |

### Permanent, XAmple, partial-feature, loader, and runtime entries

These 25 entries stay in PanGloss by design, for XAmple and partial-feature handling, loader choices, diagnostics, or runtime behavior.

| Category | Summary | Entries |
|---|---|---|
| XAmple and authored phonology | Feature-class environments XAmple drops, authored phonology taking precedence, and stored-analysis health checks | [`070`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/070-xample-feature-class-environment.md) feature-class env (`LT-22825`), [`078`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/078-xample-minimum-authored-phonology.md) authored phonology over XAmple, [`086`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/086-stored-analyses-lost-to-authored-phonology.md) lost stored analyses report, [`089`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/089-grammar-health-bounded-stored-analysis-comparison.md) bounded health comparison |
| Partial-feature and underdefined grammars | Class membership, missing-class Info diagnostics, and partial-feature rewrite and morph rules | [`076`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/076-underdefined-natural-class-membership-decision.md) class membership (`sillsdev/machine#537`), [`077`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/077-missing-natural-class-environment-info.md) missing class Info, [`128`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/128-featureless-modify-from-input-keeps-every-root.md) featureless `ModifyFromInput` (`sillsdev/machine#686`), [`129`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/129-unspecified-feature-satisfies-minus-pin.md) unspecified feature satisfies `[feature:-]` |
| Loader and FieldWorks options | Unauthorable fast-path refusals, parser settings, malformed-input handling, and opt-in affixed compound non-heads | [`059`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/059-fieldworks-unauthorable-variants.md) unauthorable variants (`LT-22826`, `LT-22827`), [`097`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/097-hc-max-alternatives.md) `MaxAlternatives`, [`120`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/120-named-strata-move-keeps-the-item.md) named `<Strata>` move (`sillsdev/machine#618`), [`121`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/121-do-not-use-for-parsing-ignored.md) `DoNotUseForParsing` ignored, [`124`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/124-reduplication-form-token-without-index.md) redup token without index, [`125`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/125-exocentric-compound-max-applications-honoured.md) exocentric compound `maxApps`, [`126`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/126-malformed-pattern-members-refuse-the-allomorph-or-rule.md) malformed pattern member, [`143`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/143-compound-non-head-before-compounding.md) affixed compound non-head (`LT-22721`) |
| Runtime, search, and representation | Quantifier limits, memoization, variable-domain split, memo-key saturation, guesser, work cap, canonical tilings, and blocked-seed deduplication | [`020`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/020-bounded-quantifier-whole-pattern-unsupported.md) whole-pattern quantifier, [`024`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/024-memo-key-count-saturation.md) memo-key count saturation, [`026`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/026-featstruct-variable-domain-split.md) variable-domain split, [`027`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/027-guesser-bypasses-fst.md) guesser bypasses FST, [`028`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/028-confirmation-free-accuracy-hazard.md) confirmation-free screen, [`045`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/045-memoization-removed.md) memoization removed, [`052`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/052-shared-search-work-cap.md) shared per-word work cap, [`130`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/130-optional-run-canonical-tilings.md) optional-run canonical tilings (`sillsdev/machine#635`), [`134`](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/134-blocked-seed-duplicates-the-lookup.md) blocked-seed dedup (`sillsdev/machine#656`; stays until Machine seed equality changes) |
