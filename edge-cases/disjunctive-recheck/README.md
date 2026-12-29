# disjunctive-recheck

Test cases of one family folded into one grammar of 7 cells; this test case keeps the id of its first member and the other members' ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id of an absorbed cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]` (a cell absorbed from an already merged test case is `<cell>-<former cell>`), and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `rc` | `edge-cases/disjunctive-recheck` | allomorphs chosen in order, where the first allomorph's right environment is re-checked against the rest of the word. | unchanged |
| `ev` | `edge-cases/same-form-allomorphs-by-environment` | the same shape split by environment, `ra` after a vowel and `ra` after a nasal; `satara` and `tamra` parse, a liquid-final stem has no parse (sillsdev/motif#943). | `a`→`b`, `l`→`f`, `m`→`h`, `r`→`j`, `s`→`n`, `t`→`q` |
| `ff` | `edge-cases/free-fluctuating-allomorph-pair` | two unconstrained allomorphs of one root that free-fluctuate, so both parse and neither is rejected as a passed-over alternative. | `e`→`v`, `i`→`x`, `k`→`à`, `l`→`á`, `o`→`â`, `p`→`ã`, `s`→`ä`, `t`→`å` |
| `af` | `edge-cases/affix-free-fluctuation-class-tags` | affix allomorphs `a` and `ra` with identical class tags both parse; a differing or non-adjacent allomorph between them blocks the first. | `a`→`æ`, `i`→`ç`, `k`→`è`, `l`→`é`, `m`→`ê`, `o`→`ë`, `p`→`ì`, `r`→`í`, `s`→`î`, `t`→`ï` |
| `dup` | `edge-cases/duplicate-environments-free-fluctuate` (never on main; ported from fpc#123) | an allomorph that lists the same environment twice compares as a set equal to a sibling that lists it once, so the two free-fluctuate (`ñóöõ` parses); in the reference a different second environment blocks (`ôóòõ`, no parse; reference defect under part 3 of sillsdev/machine#748, [below](#reference-defect-forms-with-equal-or-overlapping-environment-sets)). | `i`→`ð`, `k`→`ñ`, `l`→`ò`, `o`→`ó`, `p`→`ô`, `s`→`õ`, `t`→`ö` |
| `me` | `edge-cases/multi-environment-free-fluctuation` (never on main; sillsdev/motif#1277) | two forms whose environment lists hold two or more environments each: equal sets free-fluctuate, in the reference overlapping but different sets block, and in the reference the order of a form's per-environment allomorphs decides whether affix forms free-fluctuate, for right-context and for left-context (suffix) environments. For equal sets that dependence is a reference defect, and overlapping sets are covered under part 3 ([below](#reference-defect-forms-with-equal-or-overlapping-environment-sets)). | `a`→`ø`, `p`→`þ`, `k`→`ú`, `l`→`û`, `m`→`ü`, `n`→`ý`, `i`→`ù`, `r`→`ÿ`, `s`→`c`, `t`→`α`, `u`→`β` (left-context rows add `γ δ ε ζ η θ ι κ μ`) |
| `tw` | (added for fpc#230, not folded) | one affix form with two environments on its far side, which the loader writes as two allomorphs that strip the same segments: either-environment acceptance, one reading, a near-side split and the blocking of a later form, on a suffix and a prefix (26 words). | its own Cyrillic alphabet, no former letters |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-12-10-2, wave-2026-12-10-11); cells `dup` and `me` have none, because their test cases never landed on main.

## Subrules no word parses through (cells `me`, `af`, `dup`)

A blocked allomorph never appears in a parse, so `check_unused.py --allomorphs` lists the very subrule a no-parse word tests. 18 entries were removed as unused and restored by fpc#234: 6 are blocked on purpose, and 12 set the order or pairing a word depends on. Their `unused-allowed.tsv` rows name the word. Mutations, each run on a copy of this case with `--propose`; words not named are unchanged.

| Change to the grammar | Words that flip |
|---|---|
| Remove the allomorphs ahead of `eDif1_dup`, `sw2_af`, `sg3_af`, `fwBs_me`, `lqBg_me` or `lrBd_me` (one blocked subrule per run) | `ôóòõ`, `êëéíæ`, `ìçííæ`, `ûøþýøc`, `θøγη`, `κøδη` in turn gain a parse (the removed allomorphs' own words lose theirs) |
| Remove only the allomorph between blocker and blocked: `sg2_af`, `fwAt_me`, `lqAd_me` or `lrAg_me` | `ìçííæ`, `ûøþýøc`, `θøγη`, `κøδη` in turn gain a parse |
| Give `intAs_me` or `oneA_me` a third environment, or `loAd_me` or `lvAd_me` a wider left context | `ûøþýùc`, `ûøþýÿc`, `ιøδη`, `μøδη` in turn lose their parse |
| List `rInt` form by form (`intAt_me` before `intBs_me`), or `intBt_me` before `intBs_me` | `ûøþýùc` loses its parse |
| List `loBe_me` before `loBd_me` | `ιøδη` loses its parse |
| List `lvAg_me` after `lvAd_me`, or `lvBg_me` before `lvBd_me` | `μøδη` loses its parse |
| One allomorph per form for `rLEq` (contexts joined) | `θøγη` gains a parse, the intended answer (sillsdev/machine#748); it does not once `lqBd_me` is removed |

`lrBe_me` has no mutation of its own: it keeps `rLOr` the same two forms as `rLOv`, so that `κøδη` against `ιøδη` differs only in the order of form A.

## Cell `tw`: one affix form with two far-side environments

`HCLoader.LoadAffixProcessAllomorphs` writes one `AffixProcessAllomorph` per environment of a form (`HCLoader.cs:1165-1171`), in the order of `PhoneEnvRC.Concat(PositionRS)` (1217-1220). For a suffix, the left side of an environment goes into the input pattern and the right side into `RequiredEnvironments` (1604-1627); a prefix is the mirror (1634-1654). So a suffix with `/ _ [C]` and `/ _ [V]` is two subrules with the same output that differ only in an environment analysis cannot see. sillsdev/PanGloss#1536 proposes to load one allomorph holding both. These words are what that change has to keep, except `гуфп` and `гуфа`, where C# HermitCrab is wrong ([below](#reference-defect-forms-with-equal-or-overlapping-environment-sets)). Read from the loader, no witness (ADR 0004). Expected results are C# HermitCrab's.

| Rule | Shape | Words |
|---|---|---|
| `rFar_tw` | suffix form `д` {before C, before V}, then form `л` with no environment | `гудп` `гуда` parse; `гуд` none; `гулп` `гула` blocked; `гул` parses |
| `rOv_tw` | suffix form `м` {before C, before voiced} | `гумб` (both hold) one reading; `гумп` `гума` parse; `гум` none |
| `rNear_tw` | suffix form `н` {after `к` (near side, in the stem pattern), before V} | `гукн` `гуна` `гукнп` `гукна` parse, each once; `гун` `гунп` none |
| `rPre_tw` | prefix form `з` {after C, after V}, then form `ш` with no environment | `тзгу` `изгу` parse; `згу` none; `тшгу` `ишгу` blocked; `шгу` parses |
| `rPair_tw` | suffix forms `р` then `ф`, each {before C, before V} | `гурп` parses; `гуфп` `гуфа` blocked by `р`; `гуф` none |

Loading one allomorph per form is not neutral across forms. `Allomorph.FreeFluctuatesWith` compares each adjacent pair of allomorphs from the earlier to the later one. Written one per environment, `р`'s before-vowel allomorph sits between the two consonant allomorphs, so `ф` is blocked. Merged, `р` and `ф` hold equal environment sets, free-fluctuate, and `гуфп` and `гуфа` parse, which is the intended answer.

Mutations, each run on a copy of the grammar with `--propose`; every word not named is unchanged, the other cells included.

| Change to the grammar | Wrong merge it imitates | Words that flip |
|---|---|---|
| Require both environments: drop `д`'s and `з`'s two allomorphs, give `м` one environment of the voiced consonants, give `н`'s near-side allomorph the far-side environment too and delete its far-side allomorph; `р` and `ф` are left alone | environments ANDed | `гудп` `гуда` `гумп` `гума` `гукн` `гуна` `гукнп` `тзгу` `изгу` lose their parse; `гулп` `гула` `тшгу` `ишгу` gain one |
| Delete the second allomorph of `д`, `м`, `н` and `з` | only the first environment kept | `гуда` `гума` `гуна` `изгу` lose their parse; `гула` `ишгу` gain one |
| Give `н`'s far-side allomorph the near-side stem pattern | near-side pattern kept for both | `гуна` loses its parse |
| Drop `к` from `н`'s near-side stem pattern | near-side context lost | `гун` `гунп` gain a parse |
| Turn `н`'s near-side context into a right environment | near side treated as far side | `гукн` `гукнп` lose their parse |
| Move `м`'s second allomorph into its own rule with its own morpheme id | the two copies stop excluding each other | `гумб` gets two readings (`гума` changes morpheme id) |
| Move `л` and `ш` into their own rules | the later form is not blocked | `гулп` `гула` `тшгу` `ишгу` gain a parse (`гул` `шгу` change morpheme id) |
| One allomorph with both environments for each of `р` and `ф` | none: the merged result is the intended answer (sillsdev/machine#748) | `гуфп` `гуфа` gain a parse |

Control: one allomorph with both environments for `д`, `м` and `з`, the forms with no same-environment sibling, moves no word.

## Reference defect: forms with equal or overlapping environment sets

sillsdev/machine#748. Part 2 (equal sets, no ruling needed): two forms of one affix that list the same set of environments are free variants, so both parse. The reference compares each neighbouring pair of allomorphs from the earlier one to the later one (`Allomorph.FreeFluctuatesWith`, `Allomorph.cs:86-104`), and HCLoader writes one affix allomorph per environment, so a form's own second environment sits between the two forms and blocks the later one. The order of the environments is not something a FieldWorks user can see or choose. Stem forms are not affected by part 2, because one allomorph holds all their environments and the sets are compared whole.

| Word | Rule / entry | Part | Each form's environments | Reference (f444ec0d) | Intended |
|---|---|---|---|---|---|
| `ûøþýøc` | `rFw_me` | 2 | right: {before c, before α} | no parse | one parse |
| `θøγη` | `rLEq_me` | 2 | left: {after γ, after δ} | no parse | one parse |
| `гуфп` | `rPair_tw` | 2 | right: {before C, before V} | no parse | one parse |
| `гуфа` | `rPair_tw` | 2 | right: {before C, before V} | no parse | one parse |
| `κøδη` | `rLOr_me` | 3 (pending) | left: {after δ, after γ} vs {after δ, after ε} | no parse | one parse |
| `úøúα` | `eOver_me` | 3 (pending) | root right: {before c, before α} vs {before α, before β} | no parse | one parse |
| `ôóòõ` | `eDif_dup` | 3 (pending) | root right: {before õ, before ö} vs {before õ} | no parse | one parse |

Part 3 (partly overlapping sets, Owner ruling: `https://github.com/sillsdev/machine/issues/748#issuecomment-8205876282`): both forms are allowed in any environment they share while the earlier form still blocks the later one in environments only the earlier one lists, covering affixes, roots (`úøúα`), and proper subsets (`ôóòõ`, `{õ} ⊂ {õ, ö}`). `ιøδη` (`rLOv_me`) already parses in the reference under this ruling. `ìçííæ` (cell `af`, a form for another inflection class listed between two same-class forms with no environments) is outside this ruling and remains excluded.

`suite.py` keeps the reference's result as the expected result; the intended answers are `status.yaml` rows. They are derived from the grammar, not observed on a fixed engine.

## Folded from

Folded in wave-2026-12-10-2; each section is the former README of the absorbed test case, with its former ids and letters (the table above translates them).

### `same-form-allomorphs-by-environment` (cell `ev`)

No README. the same shape split by environment, `ra` after a vowel and `ra` after a nasal; `satara` and `tamra` parse, a liquid-final stem has no parse (sillsdev/motif#943).

### `free-fluctuating-allomorph-pair` (cell `ff`) and `affix-free-fluctuation-class-tags` (cell `af`)

No README. Folded under fpc#177 in wave-2026-12-10-11; the table above gives each cell's former test case and letters.

### `duplicate-environments-free-fluctuate` (cell `dup`)

HermitCrab keeps an allomorph's environments in a `HashSet` and compares two allomorphs with `SetEquals` (machine `Allomorph.cs`), so an environment listed twice under two identities (two FieldWorks `PhEnvironment` objects with the same structure) counts once. Two allomorphs whose lists are equal as sets free-fluctuate and neither blocks the other (`ñóöõ`, former `kots`, parses). A list that differs by one environment does not (`ôóòõ`, former `pols`, blocked). Raised by PanGloss #848; ported from fpc#123.

FieldWorks producibility (read from the loader, no witness; ADR 0004): `HCLoader.LoadRootAllomorph` (`Src/LexText/ParserCore/HCLoader.cs`, FieldWorks `936ae91fe7`, lines 864-870) loops over `allo.PhoneEnvRC` and calls `hcAllo.Environments.Add(new AllomorphEnvironment(...) { Name = env.StringRepresentation.Text })` once per `IPhEnvironment`. The name is not part of `AllomorphEnvironment` equality, so two distinct `PhEnvironment` objects of the same shape reach the allomorph's `HashSet` as equal members. Affix allomorphs add one environment per `IPhEnvironment` the same way (lines 1626 and 1653).

### `multi-environment-free-fluctuation` (cell `me`)

Asked for by motif-cli for sillsdev/motif#1277 (a Dry Run warning that an alternate form will be blocked). Two forms of one entry, each with the same constraints and two environments (following `s`, following `t`), against two forms whose sets overlap but differ (`{s,t}` and `{t,u}`). `Allomorph.FreeFluctuatesWith` (machine `Allomorph.cs:80`, used at `:132`) compares every adjacent pair between the two forms with `ConstraintsEqual`, which is `SetEquals` of the environment sets.

| Sub-pair | Shape | FieldWorks writes it? | Words |
|---|---|---|---|
| `eFree` roots, forms `pap`/`pak`, each {s,t} | one root allomorph per form holding both environments | yes, for a stem form | `þøþc` and `þøúc` both parse |
| `eOver` roots, `kap` {s,t}, `kak` {t,u} | same | yes, for a stem form | `úøúα` no parse in the reference (blocked by `kap`); intended under #748 part 3: one parse; `úøúβ` parses |
| `rFw` suffix forms `ma`/`na`, each {s,t}, subrules A's then B's (A's environment order is the collection's, not sorted) | one subrule per form and environment, form after form | **yes, for an affix form** | `ûøþüøc` parses; `ûøþýøc` no parse in the reference when A lists s then t (A-t sits between A-s and B-s); intended: one parse |
| `rInt` forms `mi`/`ni`, subrules A-s, B-s, A-t, B-t | interleaved order | no, a contrast for the order only | `ûøþýùc` parses: each pair is adjacent |
| `rOne` forms `mr`/`nr`, one subrule per form with {s,t} | one subrule with two environments | no, an affix form never writes this | `ûøþýÿc` parses |
| `rLEq` suffix forms `ζ`/`η`, left-context environments, each {g,d}, order A-g A-d B-g B-d | the left context goes into the subrule's input pattern, one subrule per form and environment | **yes** | `θøγη` no parse in the reference (A-d sits between A-g and B-g); intended: one parse |
| `rLOv` forms `ζ`/`η`, A {g,d}, B {d,e}, order A-g A-d B-d B-e | same | **yes** | `ιøδη` parses: A-d and B-d are adjacent with the same input pattern |
| `rLOr` forms `ζ`/`η`, A {d,g}, B {d,e}, order A-d A-g B-d B-e | same, A lists its environments in the other order | **yes** | `κøδη` no parse in the reference (A-g sits between A-d and B-d); intended under #748 part 3: one parse |
| `rLRv` forms `ζ`/`η`, A {g,d}, B {d,g}, order A-g A-d B-d B-g | same, equal sets in opposite order | **yes** | `μøδη` parses: A-d and B-d are adjacent |

FieldWorks producibility (read from the loader, no witness; ADR 0004; FieldWorks `origin/main` 87fa0be9c0): a root form (`IMoStemAllomorph`) with several `PhoneEnvRC` environments is ONE `RootAllomorph` that carries all of them, `HCLoader.LoadRootAllomorph` (`Src/LexText/ParserCore/HCLoader.cs:858-870`, `hcAllo.Environments.Add` once per environment). An affix form (`IMoAffixAllomorph`) is written as one `AffixProcessAllomorph` PER environment: `LoadAffixProcessAllomorphs` loops `foreach (IPhEnvironment env in GetAffixAllomorphEnvironments(affixAllo, msa))` and calls `LoadFormAffixProcessAllomorph(affixAllo, env)` (`HCLoader.cs:1166-1171`; each carries one environment, `:1627` for a suffix, `:1654` for a prefix), and the forms are walked in the entry's order, so form A's allomorphs all come before form B's. The order of the environments within one form is the collection order of `PhoneEnvRC.Concat(PositionRS)` (`HCLoader.cs:1217-1220`), which is not sorted, so the reference blocks the later form in at least one environment; which ones depend on that order. That is the `rFw` shape, and where the two sets are equal it is a reference defect (above). A suffix form whose environments are LEFT context is written the same way, one allomorph per environment, except that the left context moves into the allomorph's input pattern (`HCLoader.cs:1602-1627`: `.*` then the context, then the right edge), and only a right context becomes an `AllomorphEnvironment`. `AffixProcessAllomorph.ConstraintsEqual` (machine `Allomorph.cs:75-85`) compares that pattern as well as the environment set, so two adjacent subrules free-fluctuate only when they carry the same left context. The `rLEq`, `rLOv`, `rLOr` and `rLRv` rules (tam's `/ w _` shape) show it behaves like right-context: the same adjacent-pair rule decides, and the order of environments inside a form decides which of the later form's subrules is blocked (`ιøδη` against `κøδη`: the same two forms, A's environments swapped). Each of these rules has its own part of speech and its own stem, so no word can parse through another rule. The suffix subrules take `.+` or `.*` over `ncAnyRun_me`, a feature natural class with no features, because that is the input HCLoader writes (the producible-shape test accepts a RequiredEnvironments only on such a form). The `rInt` and `rOne` shapes are what the XML can say but FieldWorks does not write for an affix. The rows are hc.dll's answer at f7103601, replayed in full (`hc-conformance --include-pathological --propose`: 155 passed, 0 failed, 16 skipped).

### Former producibility notes

The `fieldworks_producible_notes` of the absorbed test cases, which the merged `words.yaml` cannot carry (it keeps one string, the survivor's).

- `same-form-allomorphs-by-environment`: Read from HCLoader.cs, not witnessed by a project. One inflectional affix entry (an affix-template slot rule) with two MoAffixAllomorph forms spelled ra, each with one environment: LoadAffixProcessAllomorphs (the MoAffixAllomorphTags case) writes one AffixProcessAllomorph per form and environment, and LoadFormAffixProcessAllomorph (suffix branch) turns the left side of a suffix environment into the input pattern (Any* then the context), so the two allomorphs share a form and differ only in the stem-final class they match. The slot is required (IMoInflAffixSlot.Optional false).
- `affix-free-fluctuation-class-tags`: Read from HCLoader.cs, not witnessed by a project. One inflectional affix entry with two MoAffixAllomorph forms; the loader writes no free-fluctuation marker, HermitCrab infers it from equal conditioning of adjacent allomorphs.

### Former comments

The comments of the words.yaml headers and grammar.xml files before the merge, which the merged files do not carry (ids and letters are the former ones; the cell table translates them).

#### `disjunctive-recheck`
words.yaml header: Converted from conformance/allomorphy/disjunctive-recheck (v1, removed after the v1->v2 migration's parity proof). grammar.xml is that file with ruleD's left environment written as a stem pattern and ruleE added; deliberately NO <MorphemeId> element on either MorphologicalRule (ruleT, ruleD) -- the v1 fixture pins signatures like "+|wokta" (an empty morph-chain component joined by "+"), which would change if a MorphemeId were added, so this fixture cannot gain one without breaking its own pin. This exposed a genuine GrammarRuleIndex gap while authoring this conversion (see the cross-cutting finding below); fixed in the same commit as this fixture's authoring. What this pins (from the v1 fixture's README.md/manifest.json, carried forward verbatim): C# Allomorph.IsWordValid's second loop (Allomorph.cs:127-152, introduced by history-matrix row 51 987be2fd): a synthesized word is REJECTED when a passed-over disjunctive alternative -- an earlier-indexed allomorph of the same morpheme that does not free-fluctuate with the used one -- would ALSO have matched (its environments are absent or satisfied at the same morph position, and its other constraints hold). - Root disjunctivity (eWalk): allomorph 0 "wok" requires a following "t"; allomorph 1 "wak" is the elsewhere case. ruleT (unconstrained suffix "-ta") supplies the following "t". - Affix disjunctivity (ruleE): subrule 0 "-ze" requires a following "t" (a right environment, the one HCLoader writes on a suffix, so C#'s synthesis loop does not break after it and subrule 1 "-de" also fires, recording subrule 0 as passed-over). ruleT's "-ta" after it makes the candidate's environment satisfied; without it the environment fails. - Plain affix order (ruleD): subrule 0 "-za" applies to a k-final stem, which HCLoader writes as part of the stem pattern (a suffix's left context is never an environment). The subrule has no environment, so the synthesis loop stops after it and subrule 1 "-da" is never tried: "pakda" fails (AllomorphNotApplicable) because "pak" ends in k, and "pitda" parses because "pit" does not. This is an ordinary disjunctive stop, not the re-check. Before the conversion subrule 0 carried a left environment, which HCLoader cannot write on a suffix, and the re-check rejected "pakda"; ruleE keeps a re-check witness. Roots pak/pit make the stem pattern match/not match. - Free-fluctuation escape (eGray): gray/grey, both unconstrained -- identical constraint sets free-fluctuate (Allomorph.FreeFluctuatesWith), so the later-indexed "grey" is NOT rejected. Words pakde, pakze, pakzeta and pakdeta (ruleE) were added when ruleD's left environment was rewritten as a stem pattern, so that an affix keeps a re-check witness HCLoader can produce. Every segment carries a unique featPh symbol specifically so a SegmentNaturalClass constraint does NOT degrade to "any segment" (the allomorphy/strrep-identity fixture is the deliberate opposite case) -- this fixture isolates the disjunctive re-check only. CROSS-CUTTING FINDING (GrammarRuleIndex, affects this fixture AND edge-cases/strrep-identity): both ruleT and ruleD genuinely fire during synthesis for several words below (e.g. ruleT fires for every "-ta"-suffixed word), but GrammarRuleIndex.ResolveMorphologicalRuleId could not attribute them at all before this commit -- it translates a runtime rule back to its grammar.xml id via Morpheme.Id (sourced from <MorphemeId>), and neither rule declares one (see above). Self-check's traced-rules verification (RunnerV2.RunAllWords) therefore reported an empty actual set for every parse no matter what fired, which would force a dishonest "rules: []" on parses that visibly use ruleT/ruleD -- and separately made both rule ids permanently "dead" in rules.csv (CoverageReportV2 computes dead-rule status from declared "rules:"/"blocked_by", not the trace), which the ledger's floor forbids introducing. Fixed in GrammarRuleIndex.cs: when a MorphologicalRule/RealizationalRule has no <MorphemeId> at all, its <Name> text is registered in the SAME name-keyed fallback dict CompoundingRule/PhonologicalRule/MetathesisRule already use -- conservative because it only ever gains an entry in the no-MorphemeId case, so all 8 existing language grammars (which assign MorphemeId to every rule) are byte-for-byte unaffected. Confirmed empirically: before the fix, a draft "rules: [ruleT]" declaration on "wokta" FAILed self-check with "declared rules [ruleT] != traced []"; after the fix, the same declaration passes and the traced set is the honest, non-empty one used throughout this file.
grammar.xml comment: Every segment gets a UNIQUE symbol of one phonological feature: without features, a SegmentNaturalClass constraint degrades to "any segment" in the Rust port (the documented pre-existing Tier-1 #3 residual, hc-rules/src/bridge.rs::nat_class_lanes) - that residual is NOT what this fixture probes, and letting it fire here would contaminate the disjunctive-recheck rows (same fixture-authoring technique as affix-shapes/infix).
grammar.xml comment: ruleT: plain unconstrained suffix "-ta" (feeds the ROOT disjunctivity probe: it puts a "t" immediately after the root morph, satisfying eWalk allomorph 0's environment).
grammar.xml comment: ruleD: plain affix disjunctivity. Two disjunctive subrules (= two AffixProcessAllomorphs of one rule): subrule 0 ("-za") applies only to a stem ending in k, which HCLoader writes as part of the stem pattern (a suffix's left context is never an environment, LoadFormAffixProcessAllomorph, HCLoader.cs:1604-1626); subrule 1 ("-da") is the elsewhere case. Because subrule 0 has no environment, the synthesis loop stops after it (SynthesisAffixProcessRule.cs:235-242), so "-da" is never tried on a k-final stem and the final-validity re-check has nothing to reject. The re-check on an affix is pinned by ruleE below, whose first subrule takes a right environment, which HCLoader can write.
grammar.xml comment: ruleE: the AFFIX disjunctivity probe, with the one environment HCLoader writes on a suffix: a RIGHT environment. Subrule 0 ("-ze") requires a following t, so the synthesis loop does NOT break after it (SynthesisAffixProcessRule.cs:235-242) and subrule 1 ("-de", the elsewhere case) also produces an output, which records subrule 0 in its passed-over set (appliedAllomorphIndices, cs:138,201-202). At final validity (Allomorph.IsWordValid's second loop, Allomorph.cs:127-152) a "-de" parse is rejected whenever subrule 0's environment is ALSO satisfied at the same morph position, that is, when ruleT's "-ta" follows.
grammar.xml comment: eWalk: the ROOT disjunctivity probe. Allomorph 0 "wok" requires a following t; allomorph 1 "wak" is the unconstrained elsewhere case. Per the disjunctive rule a "wak" parse is rejected whenever "wok"'s environment is ALSO satisfied at the root's position (i.e. when the "-ta" suffix follows), because the earlier-indexed allomorph would have matched and the two do not free-fluctuate.
grammar.xml comment: eGray: the free-fluctuation ESCAPE. Two unconstrained allomorphs with identical (empty) constraint sets free-fluctuate, so the later-indexed "grey" is NOT rejected even though the earlier "gray" "would also have matched" - pins Allomorph.FreeFluctuatesWith short-circuiting the rejection.

#### `same-form-allomorphs-by-environment`
grammar.xml comment: The shape of a FieldWorks project after Merge Entry joins two suffix entries spelled ra: one entry, one inflectional MSA, whose lexeme form ra has the environment / V _ and whose alternate form ra has the environment / N _. The loader writes one allomorph per form (HCLoader.LoadAffixProcessAllomorphs, MoAffixAllomorphTags case, one per environment), and the left side of a suffix environment becomes the allomorph's input pattern (LoadFormAffixProcessAllomorph, suffix branch), so the rule has two allomorphs with the same form that differ only in what the stem ends in: a vowel for one, a nasal for the other. The stems are sata (ends in a vowel), tam (ends in a nasal) and sal (ends in a liquid), and the suffix slot is required.
