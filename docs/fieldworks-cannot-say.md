# What FieldWorks can produce, and what it cannot

The suite holds only grammars a real FieldWorks project can produce. This page states the rule and the
standard of evidence, then lists every construct the XML can say and FieldWorks cannot.

**The one rule: the suite holds only what a real FieldWorks project can produce.** FieldWorks never
authors HermitCrab XML; it builds a grammar from a LibLCM project through `HCLoader.cs`, and that
loader reaches less than the XML can say. A grammar that needs something the loader never writes does
not belong here, however expressible it is in the XML and however well an engine handles it. Every
test case is in scope only on that ground; there is no flag ([ADR 0004](adr/0004-scope-fieldworks-producible-only.md)). The constructs left
out, why FieldWorks cannot write each one, and the 23 test cases removed for using them are in
[what the XML can say but FieldWorks cannot, so we do not test it](#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it).
[`grammars.md`](grammars.md) lists every grammar that remains.

**The standard is the round trip.** "Producible" means a real FieldWorks project round-trips to the grammar: a
project built in FieldWorks (LibLCM), put through `HCLoader.cs`, yields the test case's `grammar.xml`. That the
loader source could write a construct is weaker evidence. Until a test case has a FieldWorks witness (a
`fieldworks/` directory, [PROTOCOL.md](../PROTOCOL.md) section 10), its producibility is a claim
read from the loader. Test cases without a witness rest on the loader reading alone; [witnesses.md](witnesses.md) says how many have one.

## Before you author, change or keep a test case

- Check each construct it uses against the table below, against the census `fieldworks-writable-shapes.tsv` (every DTD
  member, with the `HCLoader.cs` line that writes it, only labels it, or never writes it), and against
  [PROTOCOL.md](../PROTOCOL.md) section 9. Name the `HCLoader.cs` function that writes each construct you rely on.
- If the grammar needs a construct in that table, stop. First make sure the shape has a [verdict](#verdicts); add one
  if it does not ([ADR 0013](adr/0013-every-unwritable-shape-has-a-verdict.md)). Then rewrite the grammar without it or do not add it. There is no flag:
  `fieldworks_producible` is not a `words.yaml` key, and the consuming engines' gates fail a grammar that uses a shape the
  loader never writes.
- A new construct goes into `fieldworks-writable-shapes.tsv`, with its loader line, before a test case may use it.
- Exception: a construct FieldWorks cannot write today may be used once an issue or PR exists upstream to make it writable,
  and the test case cites it ([ADR 0001](adr/0001-aspirational-upstream-fixtures.md)).
- Exception: a bad-data test case states the project data before HCLoader drops an item it cannot load (a repeated spelling,
  a class or environment naming it), when HCLoader drops that item with a warning ([ADR 0010](adr/0010-bad-data-cases.md)).
- Consumers: an engine other than the reference is graded on a `reference-defect` word row against its `intended`, never
  against the reference's defect ([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)). Write `intended` as
  `no parse` or sorted signatures joined by `; `, and say in `reason` where the value comes from. A row that chooses between
  defensible behaviours cites the owner's ruling in `reason` as `Owner ruling: <URL>`
  ([ADR 0012](adr/0012-rulings-for-reference-defect-rows.md)).

## What the XML can say but FieldWorks cannot, so we do not test it

The suite keeps only grammars a real FieldWorks project can produce (see the rule at the top). The
constructs below are valid in `HermitCrabInput.dtd`, and the engine implements them except where a row
says otherwise, but `HCLoader.cs` never writes them. No FieldWorks project can reach them, so a test case
that needs one would test the engine against input FieldWorks never sends, and the suite does not pin
them. Do not author a test case for any of them. Each row also has a [verdict](#verdicts): is it a
FieldWorks bug, do we not care, or are we not sure yet. The `todo` lines in `semantic-coverage-baseline.txt` (from sillsdev/machine#480) for
`Family`, `RealizationalRule`, `CharacterDefinitionTable/isActive/no`,
`MorphologicalPhonologicalRuleFeatureGroup/outputType/append`, `isCliticRule`, `ExcludedEnvironments`,
`blockable/false`, the foot-feature elements and `HeadRequiredHeadFeatures` and
`NonHeadRequiredHeadFeatures` name constructs in this table; leave them `todo`.

This is a different list from the surfaces that no engine reads at all (the semantic-coverage ledgers tracked eleven of those).
These the engine does read, and FieldWorks never writes. Subcategorization (row 17) and row 18 are read by no
engine path either.

**Where this was checked.** FieldWorks commit `620cd9903f46941ee85947615dba15c8888c8e7a`,
`Src/LexText/ParserCore/HCLoader.cs`, which was last changed by
`6b8a75287221a1b5ab6d15d6f6eedc117690ef98`; LibLCM commit `d564a719b1cce16c25ebea53a537393cb757f5d1`.
The line numbers below are for that file. `fieldworks-producibility.tsv` and its generator (from sillsdev/machine#480, not in this repository) were written
against an earlier revision, so their line numbers are stale; their verdicts are unchanged. The
protocol's section 9 holds the rule that applies these to a test case.

| # | Construct | Why FieldWorks cannot produce it (`HCLoader.cs`) | Deleted test cases |
|---|---|---|---|
| 1 | More than one `CharacterDefinitionTable`, or a `characterDefinitionTable` on `Segments`/`InsertSegments` (producibility rows `InsertSegments.characterDefinitionTable`, `Segments.characterDefinitionTable`) | `LoadLanguage` calls `LoadCharacterDefinitionTable` once, with `PhonemeSetsOS[0]` (217). Every stratum is built from the one `m_table` (240, 243, 246, `CreateStrata` 387), and `Segments()` (2881) reads it. | 9 |
| 2 | `SymbolicFeature.defaultSymbol` | `LoadFeatureSystem` (2700) reads names and symbols and sets no default; the file never mentions a default symbol. | 6 |
| 3 | `RealizationalRule` | `LoadInflAffixProcessRule` (1025) carries `// TODO: use realizational affix process rules` (1027); the loader builds no realizational rule. | 2 |
| 4 | A custom-named or append-mode `MorphologicalPhonologicalRuleFeatureGroup` | `LoadLanguage` builds exactly three groups: `inflClasses` (181), `exceptionFeatures` (192) and `lexEntryInflTypes` (201). | 3 |
| 5 | A metathesis whose `leftSwitch` names the earlier group (loader-yes, editor-no) | `LoadMetathesisRule` (2152-2196) names the groups from the structural-change indices (2183-2186), and LibLCM stores the indices as free text (`GetStrucChangeIndices`), so a hand-built data-model project can hold left switch 2, right switch 1. The editor never types that order (`MetaRuleFormulaControl.GetNextCell`, 212-222 enforces `LeftEnv -> LeftSwitch -> RightSwitch -> RightEnv`). Under amended [ADR 0004](adr/0004-scope-fieldworks-producible-only.md) (2026-12-29), editor-unreachable shapes are out of scope. `scripts/check_editor_shapes.py` enforces this, and `edge-cases/fw-metathesis-switch-indices-inverted` was retired. | 2 |
| 6 | `morphologicalRuleOrder="linear"` that changes a parse (producibility row `morphologicalRuleOrder`) | Every stratum that holds rules is built `Unordered`: `Morphology` (240), `Clitics` (243), each custom stratum (387). The `Surface` stratum (246) keeps the default `Linear` but holds no rule. A `linear` stratum with no listed morphological rule and no active affix template is harmless and stays allowed. | none (seven test cases were rewritten to `unordered`, and `feature-gating-breadth` was restored without its three order-dependent words) |
| 7 | `isActive="no"` on a kind the loader does not filter, and a second `PhonologicalFeatureSystem` | The loader filters `Disabled` compound rules (254), affix templates (308), phonological rules (315) and ad hoc prohibitions (355, 361), and skips an `IsAbstract` allomorph form (`IsValidRuleForm` 549 at 556, `IsValidLexEntryForm` 592 at 598). It reads no inactive state for features, feature values, natural classes, lexical entries, strata, character tables or `Properties`, and `LoadFeatureSystem` is called once for the phonological feature system (211). | 3 |
| 8 | `LexicalEntry.family` | The file never reads a family. | 2 |
| 9 | Obligatory output features: `CompoundingRule.outputObligatoryFeatures`, `MorphologicalRule.outputObligatoryFeatures`, `LexicalEntry.obligatoryHeadFeatures`, `LexicalEntry.obligatoryFootFeatures`, and the `ObligatorySyntacticFeatures` failure reason | The file never mentions an obligatory feature. The engine reads `outputObligatoryFeatures` (`XmlLanguageLoader` 898, 1229) but never `obligatoryHeadFeatures` or `obligatoryFootFeatures`, which are engine-dead. | 1 |
| 10 | Head-input MPR features on a compound (`HeadMorphologicalInput.requiredMPRFeatures`, `.excludedMPRFeatures`) and `CompoundingRule.outputProdRestrictionsMprFeatures` | `LoadEndoCompoundingRule` (1892) sets only `OutMprFeatures` (1950) and the head and non-head production restrictions; `LoadExoCompoundingRule` (1972) sets `OutMprFeatures` at 2011 and 2038. Nothing sets head-input MPR features or an output production restriction. FieldWorks Jira LT-22941 (open) asks for an excluded exception feature on a compound member; `edge-cases/compound-head-excluded-exception-feature` depends on it and is kept as aspirational under [ADR 0001](adr/0001-aspirational-upstream-fixtures.md). | 1 |
| 11 | MPR output (`MPRFeatures`) from a template-slot rule | A rule reached through an `AffixTemplate` slot is inflectional. `LoadInflAffixProcessRule` (1025) sets `RequiredMprFeatures` (1050) but never `OutMprFeatures`; only `LoadDerivAffixProcessRule` (975) does (1018). | 1 |
| 12 | Different `requiredMPRFeatures` on the subrules of one non-inflectional rule | `LoadDerivAffixProcessRule` adds one per-MSA list to every allomorph (1017); `LoadUnclassifiedAffixProcessRule` (1057) adds none. An inflectional rule also adds each allomorph's inflection classes (1118, 1145, 1172), so its subrules may differ. | none |
| 13 | `MorphemeCoOccurrenceRule` or `AllomorphCoOccurrenceRule` with `type="require"` | `LoadAllomorphCoOccurrenceRules` (2212) builds `ConstraintType.Exclude` (2232) and `LoadMorphemeCoOccurrenceRules` (2262) builds it at 2282. | none (one language was rewritten) |
| 14 | A `RequiredEnvironments` the loader has no site for: on an infix, a reduplication or a multi-action process rule, a left environment on a suffix, or a right environment on a prefix | `.Environments.Add` appears only in `LoadRootAllomorph` (870), `LoadCircumfixAffixProcessAllomorph` (1372) and `LoadFormAffixProcessAllomorph` (1626, 1653). The circumfix site writes one `Require` environment on a prefix-plus-suffix output, left from the prefix's context and right from the suffix's, so one environment on a circumfix is producible. The suffix site writes only a right environment (1626) and the prefix site only a left one (1653); the other side becomes part of the input pattern (1604-1619, 1632-1646). FieldWorks Jira LT-22922 (open) asks the loader to keep a prefix's right-hand environment as an environment (its text says a suffix's left-hand one is the mirror case); three test cases (`edge-cases/prefix-required-environment-after-epenthesis` and its `-later-compound` and `-later-suffix` variants) depend on it and are kept as aspirational under [ADR 0001](adr/0001-aspirational-upstream-fixtures.md). The infix and reduplication branches and `LoadAffixProcessAllomorph` (1384-1489), the path for a multi-action output, never touch environments. | 1 |
| 15 | `isCliticRule` on any rule except the one built from a `MoStemMsa` of an entry with an affix-typed form | Only from FieldWorks 9.3.14 (LT-22872, FieldWorks PR #1223): `LoadCliticAffixProcessRule` (1079) sets `mrule.IsCliticRule = true` (1088). `LoadMorphologicalRule` (926) calls it for every `MoStemMsa` of an affix-typed entry (948), in any stratum, not only `Clitics` (243), so the stem-MSA rule of such an entry is `isCliticRule="true"`. `LoadInflAffixProcessRule`, `LoadDerivAffixProcessRule` and `LoadUnclassifiedAffixProcessRule` never set it, and no other path does. Before 9.3.14 the loader never set it and a rule was a clitic only through the stratum named `Clitics`. | none (three test cases were rewritten before 9.3.14 and keep their rewrite; the narrow shape is not yet pinned) |
| 16 | A slot rule with `outputPartOfSpeech`; a partial stem entry that has a part of speech; a partial rule inside a slot or with `outputPartOfSpeech` | `LoadInflAffixProcessRule` sets no output part of speech. `IsPartial` is set on an entry only when it has no part of speech (`LoadLexEntry` 757, `LoadLexEntryOfVariant` 817), and on a rule only when it has no slot (1031) or is unclassified (`LoadUnclassifiedAffixProcessRule` 1062, which a slot cannot hold). sillsdev/machine's `FieldWorksProducibleShapeTests` enforces these. | none (many were rewritten) |
| 17 | Syntactic subcategorization: the nine producibility rows `AffixTemplate.requiredSubcategorizedRules`, `CompoundingRule.headSubcategorizedRules`, `.nonHeadSubcategorizedRules`, `.outputSubcategorization`, `LexicalEntry.subcategorizations`, `MorphologicalRule.outputSubcategorization`, `.requiredSubcategorizedRules` and the two `OutputSubcategorizationOverride` attributes | The file never mentions subcategorization. The engine reads none of it either, so these are also among the surfaces no engine reads. | none |
| 18 | `LexicalEntry.morphologicalRules` | Never loaded; the engine does not read it either. | none |
| 19 | Foot features: `FootFeatures`, `AssignedFootFeatures`, `RequiredFootFeatures`, `OutputFootFeatures`, `HeadRequiredFootFeatures` and `NonHeadRequiredFootFeatures` | `LoadLanguage` adds only the head feature (`AddHeadFeature` 208) and never `AddFootFeature`; the file does not mention a foot feature. Every syntactic feature structure the loader builds is stored under the head feature (226, 759, 983, 991, 1038, 1175, 1826). | none (`feature-gating-breadth` and `suffixing-extension-slot-ordering` were rewritten) |
| 20 | `ExcludedEnvironments` on an allomorph | Every `AllomorphEnvironment` the loader builds is `ConstraintType.Require` (870, 1372, 1627, 1654); the file builds no `Exclude` environment. The open FieldWorks issue Jira LT-22922 covers only `Require` environments on a prefix or suffix (row 14), not an excluded one. | 2 |
| 21 | `blockable="false"` on a `MorphologicalRule` or a `CompoundingRule` | The loader never sets `Blockable`, so it keeps the engine default `true`. (A `RealizationalRule` is row 3.) | none |
| 22 | `multipleApplication` of 0, or above 9 (the DTD's range; HCLoader itself clamps `maxApps` to 1..10, `HCLoader.cs` 131-138 at FieldWorks #1263 @ 0ead571c), on a `MorphologicalRule`; any value other than 1 on a rule whose MSA no `HC/AffixRules` entry names | `HCLoader.cs` assigns an affix rule's `MaxApplicationCount` only from the `HC/AffixRules/AffixRule[@guid][@maxApps]` entry for the MSA it was built from (read at 131-138, applied at 970-971), clamped to 1..10 (`MaxAffixApplicationCount`, 48-49), so a rule is never capped at 0, and a rule without an entry keeps the engine default of 1. Cited at FieldWorks 0ead571c, PR #1263 (unmerged): re-point on merge. Before that PR no `AffixProcessRule` was given a cap. `edge-cases/affix-multiple-application` is the producible case; `MergeMSAs=false` keying the entry on the MSA itself is covered by the PR's HCLoader unit test, not here. | none |
| 23 | A compound-rule cap of 0, or above 9 | The Parser Parameters dialog (`HCMaxCompoundRulesDlg.ValidateValues`, `EnforceValidValue(rule, "MaxApps", 1, 9, true)`) accepts 1 to 9. `LoadExoCompoundingRule` (1972) never reads the entry, so an exocompound keeps 1, and a cap on either half of an exocompound pair is unproducible. (Affix rules take their cap from a different entry: row 22.) A cap of 2 to 9 changes a parse only for a recursive endocentric rule with `MaxRoots` (user-set, 1 to 10, default 2) of 3 or more: `edge-cases/compound-max-applications`. | none (`compounding-breadth` lost one rule; row 24 cost it two more words) |
| 24 | `HeadRequiredHeadFeatures` or `NonHeadRequiredHeadFeatures` on a `CompoundingRule` | `LoadEndoCompoundingRule` (1892) builds the head and non-head required structures from the part of speech alone (1898-1921), and `LoadExoCompoundingRule` (1972) does the same (1974-1981). No compound rule reads a head feature of the word it joins, so a compound cannot select a root by its head features. The output is the part of speech alone as well (1923-1926, 1982-1985), so `OutputHeadFeatures` on a compound is unproducible too. | 2 words (`compounding-breadth`: `kaki`, `kutu`) |
| 25 | A stem name whose region is empty | `LoadLanguage` keeps only the regions that are not empty (`stemName.RegionsOC.Where(fs => !fs.IsEmpty)`, 223) and adds the stem name only when one is left (232). An empty `Region` therefore matches every word of its part of speech in the XML and matches nothing in FieldWorks. | none (`suffixing-extension-slot-ordering` gave `snG5` a region) |
| 26 | `OutputHeadFeatures`, `outputObligatoryFeatures` and `requiredStemName` on a template-slot rule | `LoadInflAffixProcessRule` (1025) sets the required part of speech (1035-1036), the required head features from the inflection features (1037-1038) and the required production restrictions, and nothing else: no output feature structure, no stem name. Only `LoadDerivAffixProcessRule` sets `OutputSyntacticFeatureStruct` (990-991) and `RequiredStemName` (1009-1011). Output MPR is row 11. | none (cell `trace` of `final-template-partial-reachability` was rewritten) |
| 27 | An MPR feature outside the three loader groups; an excluded MPR feature on anything but a slot rule's inflection-type feature; an inflection-type feature that a rule requires or writes; more than one inflection class on an entry or an output | `LoadLanguage` puts every MPR feature in `inflClasses`, `exceptionFeatures` or `lexEntryInflTypes` (181-205). A slot rule's `ExcludedMprFeatures` come only from the irregular inflection types of its slot (1766), and only a variant entry carries such a feature (`LoadLexEntryOfVariant` 795). A derivational affix writes one inflection class and the production restrictions (1015-1018), an entry has one inflection class (745-751), and a compound writes one (1950, 2011, 2038). | 3 words (`morphotactic-attribute-breadth`: `topdori`, `topdo`, `topri`) |
| 28 | An affix-template slot with no loaded affix rules | `LoadLanguage` filters out a slot unless an affix MSA has a loaded morpheme (308-312). `LoadMorphologicalRule` adds an affix rule to that map only when it has an allomorph (923-971), and `LoadAffixTemplate` takes its rules from that map (1754-1780). An empty slot in a FieldWorks project is therefore absent from the HC grammar. Checked at FieldWorks commit `936ae91fe7bb2d5b9759e47eb5e95fc9bd8b388d`; see [sillsdev/machine#542](https://github.com/sillsdev/machine/issues/542). | none |
| 29 | ~~A `+` morpheme boundary spelled inside a root's own phonetic shape, between two of its segments~~ (producible; no longer a row of this table) | `HCLoader` reads a root with the character table that holds the boundary markers, so a root typed `ka+ta` keeps the boundary and a phonological rule conditioned on `+` applies inside it ([#279](https://github.com/sillsdev/fieldworks-parser-conformance/issues/279)). Tested with the loader and parser of FieldWorks 9.3.10.1452 on a project built through LibLCM; typing `+` into a lexeme form on the FLEx screen is untested. | none |
| 30 | A compound rule whose output writes `+` anywhere but once between the head and the non-head (before the first part, after the last, or twice in a row) | `LoadEndoCompoundingRule` builds each compound subrule's output as the head, one inserted `+`, then the non-head, or the non-head, one `+`, then the head (1956-1958). No other output shape is written. | none |
| 31 | An `AlphaVariable` on a context of an affix process rule's `MorphologicalInput` | `LoadAffixProcessAllomorph` (1384) loads each input context with the two-argument `LoadPatternNode` (2363), which passes a null variable table (2365). `TryLoadSimpleContext` (2795) reads the context's `PlusConstrRS` and `MinusConstrRS` through `GetVariables` (2815), which indexes that table (2819), so a context with an alpha constraint would throw instead of loading. Only `LoadRewriteRule` (2053) builds a table (2055). | none (two staged PanGloss cells, `nullable-copy-partition-alpha-ltr` and `-alpha-rtl`, were not admitted) |
| 32 | The compound-rule options `inflectBeforeCompounding` and `deriveBeforeCompounding` | `LoadEndoCompoundingRule` and `LoadExoCompoundingRule` write no such attribute and `AnalysisCompoundingRule.Apply` (`AnalysisCompoundingRule.cs:66-70`) keeps only a bare-root non-head. FieldWorks LT-22721 (open) proposes the inflection option; the derivation option is PanGloss's proposal, sillsdev/machine#676. Fixtures that set either are PanGloss-only until a loader writes them. | none |
| 33 | A compound member pattern other than one open-ended part: fixed segments, a bounded sequence, or two or more `PhoneticSequence` parts in `HeadMorphologicalInput` or `NonHeadMorphologicalInput` | `LoadEndoCompoundingRule` (1892) gives the head and the non-head one part each, built from `AnyPlus()` (1928, 1930), and `LoadExoCompoundingRule` (1972) does the same (1993, 1995). Neither reads any other pattern from the project. | none (two proposed PanGloss cells, `cmpf` and `cmpo` of sillsdev/PanGloss#1654, were not admitted) |
| 34 | Linking sounds in a compound: a compound rule output that inserts segments between the two parts (a `MoBinaryCompoundRule`'s Linker) | `LoadEndoCompoundingRule` and `LoadExoCompoundingRule` insert only a `+` between the parts (1956-1958; `LoadExoCompoundingRule` at 2018 and 2045) and never read the Linker. The `sr` cell of `edge-cases/compound-member-stated-plural` uses linking sounds and is kept as aspirational under [ADR 0001](adr/0001-aspirational-upstream-fixtures.md) while LT-22824 is open. | none |
| 35 | A compound rule that joins its two parts with no boundary | Both compound loaders always insert one `+` between the parts (1956-1958, 2018, 2045). | none (cells were respelled with `+`, fpc#246) |
| 36 | A compound rule that marks the join with a boundary other than `+` | Both compound loaders write `+` and no other marker (1956-1958, 2018, 2045). | none (cells were respelled with `+`, fpc#246) |
| 37 | `RequiredHeadFeatures` on a subrule that comes from an affix process rule (`MoAffixProcess`) | `LoadAffixProcessAllomorphs` sets a subrule's required features only from `MoAffixAllomorph.MsEnvFeatures` (1175-1178); its `MoAffixProcess` case (1139-1160) sets none, and the model has no such field on an affix process. The features of the whole rule, from its MSA (982-983, 1037-1038), are still written. FieldWorks Jira LT-22779 (open) asks for the field. | none |
| 38 | Quantifiers (`OptionalSegmentSequence` / `PhIterationContext`) other than a featureless `any` wildcard inside a multi-column `MoAffixProcess` rule (loader-yes, editor-no) | `LoadAffixProcessAllomorph` (`HCLoader.cs:1383-1488`) loads `PhIterationContext` via `LoadPatternNode` (2387-2395), but `AffixRuleFormulaControl.cs:115-124` has no `PhIterationContext` or occurrence-count authoring option (unlike `RegRuleFormulaControl.cs:211,712-742` for phonological rules, and plain 1-column prefixes/suffixes or 2-column infixes whose Lexicon Edit `PhEnvironment` strings are folded by `HCLoader.cs:1490-1658`). Under amended [ADR 0004](adr/0004-scope-fieldworks-producible-only.md) (2026-12-29), editor-unreachable shapes are out of scope. `scripts/check_editor_shapes.py` enforces this. | 3 retired (`affix-optional-parts-late-mismatch`, `nullable-copy-partition-ltr`, `nullable-copy-partition-rtl`), plus rules pruned in `convergent-deletion-optional-reduplication` (cells `copy` and `pair`) and `truncate-morphotactic-copy-u` (`mruleTruncOptIns_<cell>` in all 4 cells) |

Rows 1 to 6, 8, 9, 10, 17 and 18 cover the 26 `No` rows of `fieldworks-producibility.tsv` (row 17
holds nine, row 9 five, row 10 three, row 1 two, and rows 2 to 6, 8 and 18 one each). Rows 7, 11 to 16, 19 to 28 and 30 to 38
are shapes that no per-attribute row can express: the usage-level and mechanical checks of the protocol's
section 9 and the retirement record's list of what the suite no longer covers. Test cases were deleted for
rows 1 to 5, 7 to 11, 14, 20 and 38; rows 6, 12, 13, 15, 16, 19, 21 to 28 and 30 to 37 cost no test case, though rows 24 and 27 cost
words. Row 29 is struck.

`fieldworks-writable-shapes.tsv` is the census behind rows 11 to 28: for each rule kind (slot rule, unslotted
partial rule, derivational rule, clitic rule, compounding rule, template, slot, stratum, stem name, lexical
entry, root allomorph, phonological and metathesis rules, co-occurrence rules) it says per DTD attribute and
element whether `HCLoader.cs` writes it, with the line. sillsdev/machine's `FieldWorksProducibleShapeTests` reads it and fails
a test case that uses a member the table calls `never` or does not list, so a new construct must be
added to the table with a loader line before a test case may use it. The conditions a row cannot say
(rows 14, 16 and 25 to 27, and a cap on an exocompound) are checked in that project's `FieldWorksWritableShapes`.

**What "producible" does not cover, measured: the six census assumptions (issue #3).** The census above says which
members a grammar uses. Six things it did not say were measured by authoring a project with the PanGloss
`xample-projector` (`author`, `project`, `parse-hc`; FieldWorks 9.3.10.1452) and comparing the projected grammar and the
live `HCLoader` parses with the test case's expected parse counts. Counts below are from this tree on 2026-12-09, over the 165 test cases under `edge-cases/` and `languages/` and the 18 under `stress/edge-cases/` (a count is of grammar.xml files; method: parse each grammar.xml and test for a `BoundaryDefinition` with `Representations/Representation` equal to `+`, for the absence of any `CompoundingRule` element, and for more than one `Stratum` other than a second one named `Clitics`). The tool authors 11 of the 165 test cases (10 parse through `parse-hc`; `adhoc-prohibition-affix-environment-copies` uses a circumfix that `parse-hc` refuses). Its refusals for the other 154 are the limit of every measurement below: 94 `<PhonologicalFeatureSystem> is present`, 11 `<HeadFeatures>`, 9 `MorphologicalPhonologicalRuleFeatures`, 9 `<PhonologicalRuleDefinitions>`, 7 `Strata`, the rest one-offs.

| Assumption | Measured result | Evidence |
|---|---|---|
| `+` boundary | FieldWorks writes `ta+` where an unwitnessed test case may write `ta` (all 52 witnessed test cases under `edge-cases/`, `languages/` and `stress/edge-cases/` write it too, fpc#284 and fpc#289), and wraps every stem pattern in an optional pair of boundary markers; 88 of 164 grammars (76 of 146 test cases and 12 of 18 stress) declare a `BoundaryDefinition` whose representation is exactly `+`. In the 10 test cases that parse, all 111 words return the expected count through the live loader, so the boundary changes no parse of a grammar with no phonological rule. Not measured for any grammar with a phonological rule or metathesis: the tool refuses all of them. | `author`, `project`, `parse-hc` on the 10; projected `InsertSegments` `ta+`; `HCLoader.cs` 1359-1361, 1650 |
| Default compounding | The loader adds two default compounding rules when the project has no compound rule and `NoDefaultCompounding` is not set; the setting is a checkbox in `ParserParametersDlg` (default off). With it off, `adhoc-prohibition-whynot` gains `daba`, `gada`, `dada`, `baga` (2 analyses each); with it on (what `author` writes) it gains nothing. 133 of 165 test cases and all 18 stress cases have no `CompoundingRule`, so each is producible only with the setting on; `edge-cases/fieldworks-default-compounding` pins the default rules and its pair `edge-cases/fieldworks-compound-rules` the authored side. | scratch copy of the authored project with the setting flipped; `HCLoader.cs` 107, 248 |
| Strata names and count | FieldWorks always loads `Morphology`, `Clitics`, `Surface`, whatever the test case calls its strata; the 10 measured test cases parse identically (24 other test cases declare strata the loader cannot name that way and are not measured). A `Strata` parser parameter makes more strata, but a stratum takes the name of the first rule token in its group (`Templates`, `Morphology`, ...), and a stratum whose first token is unknown (`Late`) still gets that name; only the move of rules into it is skipped, with an `InvalidStrata` diagnostic. `author` refuses the 7 it was run on (`Strata: expected exactly 1 Stratum, or one plus a second named "Clitics"`). | `project` stratum list; three scratch `Strata` values; `HCLoader.cs` 133-164, 375-420 |
| Slot part-of-speech scope | `TemplateSlotOutOfScope` only logs. A slot moved to another part of speech in a scratch copy projects an `OutOfScopeSlot` diagnostic and all 6 words keep their counts. No test case needs the case: all 99 templates in the 165 test cases name one part of speech and no slot rule requires a part of speech outside its template's; the one repeated slot name inside a template is `duplicate-slot-name`, by design. | scratch project with a moved slot; `HCLoader.cs` 1738-1745 |
| Variant-entry image | Not measured. `author` refuses both halves: `MorphologicalPhonologicalRuleFeatures: <MorphologicalPhonologicalRuleFeatureGroup> is present (unsupported in this slice)` and `MorphologicalRule "mrPfxA" subrule "subPfxA": excludedMPRFeatures is unsupported`. The named test case `mpr-gated-exception` (it absorbed `deletion-reduplication-exception-composite`) is also refused for `<PhonologicalFeatureSystem>`. | `author` exit 7 on a scratch grammar and on both test cases |
| Pattern content | FieldWorks writes a stem pattern as optional boundary markers, the segment run, optional boundary markers (the test case writes only the run), and an environment's `Segment` as `Segments`/`PhoneticShape`. Same counts on the 10. Contexts inside phonological rules are not measured: refused. | structural diff of `PhoneticSequence` and `Environment` in the projected and source grammars |

**The producibility census (issue #1).** `fieldworks-witness-refusals.tsv` has one row for every counted test case
(`edge-cases/`, `languages/`, `stress/edge-cases/`) that has no FieldWorks witness: the case, the PanGloss sha of the
projector (`e07629cb4`, or a later one for a row re-run since), the step that refused (`author`), and the first refusal cause. Every counted test case is
therefore either witnessed (`fieldworks-witness-grammars.tsv`, 52) or listed here with a cause (109); the two make the 161
counted. The census is measured when every case has a witness or a known cause, not when every case has a witness.
`scripts/check_fwdata.py` (part of `suite.py check`) fails a case with neither, a row for a case that now has a
witness, and a malformed row. A new test case therefore needs `author` run on it: a witness if it succeeds, else a row.

The causes are gaps in the PanGloss `xample-projector`, tracked in sillsdev/PanGloss#1100. `author` stops at the first
unsupported construct, so a cause is the first, not the only one. To regenerate: build the projector on Windows
(`build.ps1 -Mode check` in PanGloss) and run it through `stile run --placement windows -- <command>`; run
`author --grammar grammar.xml --out-dir <dir> --name <name>` on each case without a witness, then `project` and
`verify-parity` on the ones it accepts. Exit 7 from `author` is a refusal; copy its message into a row. Re-run when
PanGloss releases a projector that changes what `author` accepts, and replace the sha in the rows you re-ran.

**XML-only controls.** A value the census marks `omitted` or `inert` is one a round trip cannot return, so
a test case is rewritten without it (PROTOCOL.md section 9). The only values kept are those a word depends
on, listed here with the reason. The loader drops the value, so the project loads to the same grammar as the
file without it.

| Test case | Value | Census status | Word that depends on it | Why it stays |
|---|---|---|---|---|
| `edge-cases/compounding-breadth` | `CompoundingRule isActive="no"` (`crDecoy`) | `omitted` (`HCLoader.cs` 254) | `kaptu`, `blocked_by: [crDecoy]` | `kaptu` is the negative control for the inactive flag: `crDecoy` would join with a "p", and it is refused because the rule is inactive. A project that disables a compound rule loads without it, so the word fails there too. |

Removed under the same rule (issue #28): the two `isActive="no"` co-occurrence rules and
`cyclicity="cyclic"` and `phonologicalRuleOrder="simultaneous"` from `edge-cases/morphotactic-attribute-breadth`.
No word depended on any of them.

The 23 test cases removed for these constructs, each mapped to the construct that disqualified it, are in
[`docs/engine-only-fixture-retirement.md`](engine-only-fixture-retirement.md).

## Verdicts

Every shape in the table above has a verdict ([ADR 0013](adr/0013-every-unwritable-shape-has-a-verdict.md)):
**FieldWorks bug** (grammars need it, or a person would expect it to work), **don't care**, or **uncertain**.
A workaround does not change the verdict. A real example can reopen any verdict.

A bug or an uncertain row links a Jira key or an fpc issue under
[fpc#281](https://github.com/sillsdev/fieldworks-parser-conformance/issues/281). A verdict does not mean anyone has reproduced the problem in FieldWorks. The problems of [#269](https://github.com/sillsdev/fieldworks-parser-conformance/issues/269), [#270](https://github.com/sillsdev/fieldworks-parser-conformance/issues/270), [#271](https://github.com/sillsdev/fieldworks-parser-conformance/issues/271), [#272](https://github.com/sillsdev/fieldworks-parser-conformance/issues/272), [#274](https://github.com/sillsdev/fieldworks-parser-conformance/issues/274) and [#276](https://github.com/sillsdev/fieldworks-parser-conformance/issues/276) were reproduced with the loader and parser of FieldWorks 9.3.10.1452, on projects built through LibLCM, not on FLEx screens.
`suite.py check` fails when a row has no verdict.

| Row | Part of the row | Verdict | Why | Ticket or issue |
|---|---|---|---|---|
| 1 | all | don't care | one orthography per grammar; FieldWorks has one phoneme set | - |
| 2 | all | FieldWorks bug | an unmarked stem should get the default (unmarked noun is singular) | [#274](https://github.com/sillsdev/fieldworks-parser-conformance/issues/274) |
| 3 | all | don't care | templates with features do the same job | - |
| 4 | all | don't care | internal engine bookkeeping | - |
| 5 | all | don't care | the FieldWorks editor enforces `LeftEnv -> LeftSwitch -> RightSwitch -> RightEnv` (`MetaRuleFormulaControl.cs:212-222`), and no checked real project uses inverted switch order | - |
| 6 | all | FieldWorks bug | users need derivational affixes in a set order | LT-22749 |
| 7 | inactive lexical entry | FieldWorks bug | users want to hide an entry from the parser only | LT-22810 |
| 7 | any other inactive item, and a second feature system | don't care | no need, and no user would look for it | - |
| 8 | all | FieldWorks bug | the regular form still parses beside the irregular one | LT-22920 |
| 9 | all | don't care | templates and "requires more derivation" do the same job | - |
| 10 | a compound member must not carry an exception feature | FieldWorks bug | some stems never head a compound | LT-22941 |
| 10 | exception features on the compound result | FieldWorks bug | FieldWorks saves them and no parser reads them | LT-22793, LT-22824 |
| 10 | a compound member limited by inflection class | FieldWorks bug | some languages compound only some classes | LT-22794 |
| 11 | all | don't care | derivational affixes can do it | - |
| 12 | all | FieldWorks bug | the field and its help text are there, and the limit is ignored | [#269](https://github.com/sillsdev/fieldworks-parser-conformance/issues/269) |
| 13 | all | FieldWorks bug | an affix allowed only with another morpheme | [#275](https://github.com/sillsdev/fieldworks-parser-conformance/issues/275) |
| 14 | a prefix's right-hand environment | FieldWorks bug | what the user types is checked too early | LT-22922 |
| 14 | a suffix's left-hand environment | FieldWorks bug | what the user types is checked too early | LT-22922 |
| 14 | environment on a reduplication form | FieldWorks bug | the field accepts it and the parser drops it | [#270](https://github.com/sillsdev/fieldworks-parser-conformance/issues/270) |
| 14 | environment on an infix | FieldWorks bug | the field accepts it and it is read as a position | [#271](https://github.com/sillsdev/fieldworks-parser-conformance/issues/271) |
| 14 | environment on an affix process | don't care | the input pattern already says it | - |
| 15 | all | don't care | internal engine flag | - |
| 16 | all | don't care | derivational affixes change the category, and "partial" only marks a missing part of speech or slot | - |
| 17 | all | don't care | no engine reads it | - |
| 18 | all | don't care | no engine reads it | - |
| 19 | all | don't care | head features carry the same data | - |
| 20 | all | FieldWorks bug | users asked for "not in this environment" | LT-22921 |
| 21 | all | don't care | nothing blocks today (row 8), so there is nothing to switch off; look again if row 8 is fixed | - |
| 22 | an affix applies 2 to 9 times | FieldWorks bug | users need an affix to repeat | LT-22699 |
| 22 | a cap of 0, or above 9 | don't care | no such need | - |
| 23 | a cap of 0, or above 9 | don't care | no such need; the dialog allows 1 to 9 | - |
| 23 | a cap on a non-headed compound rule | FieldWorks bug | the dialog accepts the number and the loader ignores it; a word fails from four roots | [#272](https://github.com/sillsdev/fieldworks-parser-conformance/issues/272) |
| 24 | head features required of a compound member | FieldWorks bug | some compounds need, say, a genitive first word | LT-22942, LT-22795 |
| 24 | features of the compound result | FieldWorks bug | a compound may have its own gender or number | [#276](https://github.com/sillsdev/fieldworks-parser-conformance/issues/276) |
| 25 | all | don't care | an empty region is unfinished data | - |
| 26 | all | don't care | the affix's features already pass to the word and select the stem that has a stem name, and no field asks for obligatory features | - |
| 27 | rule features outside the three groups | don't care | no such need | - |
| 27 | an affix barred from stems with an exception feature | FieldWorks bug | phonological rules offer this, so users expect it on affixes | [#273](https://github.com/sillsdev/fieldworks-parser-conformance/issues/273) |
| 27 | inflection type required or written by a rule | don't care | no such need | - |
| 27 | two inflection classes on one entry | don't care | two senses, one per class, make both sets of endings parse ([#278](https://github.com/sillsdev/fieldworks-parser-conformance/issues/278)) | - |
| 27 | two inflection classes on a compound or affix output | uncertain | untested; only entries were tried, and a second rule or sense per class may cover it | [#278](https://github.com/sillsdev/fieldworks-parser-conformance/issues/278) |
| 28 | all | don't care | an empty slot is unfinished data | - |
| 30 | all | don't care | no language need | - |
| 31 | all | FieldWorks bug | users asked twice for affix rules where features agree or disagree | LT-22266 |
| 32 | all | FieldWorks bug | many languages inflect or derive a word before compounding it | LT-22721, LT-22151 |
| 33 | a member limited by its sounds (fixed or bounded segments) | uncertain | best guess don't care; one real language example makes it a bug | [#280](https://github.com/sillsdev/fieldworks-parser-conformance/issues/280) |
| 33 | a member split into parts that are all copied | don't care | another spelling of the same limit | - |
| 33 | a member split into parts, some dropped (clipped compounds) | uncertain | best guess don't care; one real language example makes it a bug | [#280](https://github.com/sillsdev/fieldworks-parser-conformance/issues/280) |
| 34 | all | FieldWorks bug | German and Slavic compounds have linking sounds, and the data model has a field for them | LT-22824 |
| 35 | all | don't care | sound rules that do not name `+` apply across it | - |
| 36 | all | FieldWorks bug | a sound rule may apply only where compound parts join | [#277](https://github.com/sillsdev/fieldworks-parser-conformance/issues/277) |
| 37 | all | FieldWorks bug | a user can require features on any other allomorph, so expects it on an affix process | LT-22779 |
| 38 | all | don't care | `AffixRuleFormulaControl.cs:115-124` does not offer `PhIterationContext` quantifiers on multi-column `MoAffixProcess` rules (plain affixes use `PhEnvironment`), and no checked real project uses them | - |
