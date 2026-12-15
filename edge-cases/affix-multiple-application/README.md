# affix-multiple-application

Pins HermitCrab's per-rule `multipleApplication` on derivational suffixes, on a template slot rule and on a Clitics-stratum rule (below). On the derivational suffixes: CAUS (-ish) and APPL (-el) may each
apply twice, in either order, and CTL (-ox) keeps the default of 1. The negative rows fix the count at exactly 2.

**Why it is producible.** FieldWorks gives an affix rule its cap from the ParserParameters entry
`HC/AffixRules/AffixRule[@guid][@maxApps]` (motif#436), read in `HCLoader.cs` 131-138 and applied at 970-971,
clamped to 1..10. A rule with no entry keeps 1, which is what `mrCtl` stands for. The strata are `unordered`, as
every FieldWorks stratum is, so `katelish` (APPL then CAUS) parses.

**What is cited.** The FieldWorks reader is sillsdev/FieldWorks#1263 at `0ead571c65df55e88525fe19a1a20e1d1ffe0054`
(Jira LT-22699), **not yet merged**: re-point the FieldWorks citation here, in
`status.yaml`, in `fieldworks-writable-shapes.tsv` and in `docs/fieldworks-cannot-say.md` row 22 to
the merge commit when #1263 lands, alongside the existing machine #615 note. The rows come from C# HermitCrab at
machine `e63b8863` (self-check), reading `multipleApplication` from the XML.

**Not covered here.** `MergeMSAs=false` (the cap keyed on the MSA itself, not a merged representative) is a
FieldWorks loader option with no channel in this suite. #1263's HCLoader unit test covers it.

## Slot rule and clitic rule (fpc#203)

AGR (`-mu`) is a slot rule: it is in the slot of the non-final `verbTemplate` and not in the stratum's `morphologicalRules`.
ENC (`-ti`) is a rule of the `Clitics` stratum only; the final template `verbClose` of that stratum completes `verbTemplate`. Both carry `multipleApplication="2"`. The new letters `m` and `u` and the two suffixes keep every
earlier word's result unchanged (the replay of the 15 earlier words under `--propose` printed no patch).

- Slot rule, one, two, three: `katmu` (once), `katmuishmu` (AGR, CAUS, AGR: twice), `katmuishmuishmu` (a third AGR fails;
  CAUS is at its own cap of 2, so the cap on AGR is what refuses it).
- Clitic rule, one, two, three: `katti`, `kattiti`, `kattititi` (fails).
- Across strata: `katmutiti`, `katmuishmuti`.

**Why a stratum rule sits between the two AGRs.** A template walk fills each slot once, and an unordered stratum re-walks a
template only after a stratum rule applies (`SynthesisStratumRule.ApplyTemplates` calls `ApplyMorphologicalRules`, which calls
`ApplyTemplates` on each result). The template must also be non-final: a final template cannot be followed by a stratum
rule in analysis (`AnalysisAffixTemplateRule.CanApply`, `NonPartialRuleProhibitedAfterFinalTemplate`). So `katmumu` (AGR twice with
nothing between) is a reference no-parse whatever the cap, and is pinned as `expect_fail` (lead ruling 2026-12-14; motif#437
item 2 stays open). A slot rule therefore reaches count 2 only as AGR, stratum rule, AGR.

**PanGloss.** PanGloss applies the count on a template slot rule and on a Clitics-stratum rule, as the reference does: at 884c92f all words agree with no engine change.

**Mutations** (cap changed on the grammar, every other word unchanged; run with `--propose` on the reference):

| Mutation | Words that move |
|---|---|
| AGR cap 1 | `katmuishmu` and `katmuishmuti` become no parse |
| AGR cap 3 | `katmuishmuishmu` parses (`KAT+AGR+CAUS`) |
| ENC cap 1 | `kattiti` and `katmutiti` become no parse |
| ENC cap 3 | `kattititi` parses (`KAT+ENC`) |

Producibility is the same claim as above: both caps are `HC/AffixRules/AffixRule[@maxApps]` keyed on the rule's MSA
(`fieldworks-writable-shapes.tsv` `slot-rule` and `clitic-rule` `@multipleApplication=2`), aspirational on
sillsdev/FieldWorks#1263 (ADR 0001), with the existing `status.yaml` row for this case. AGR is slot-only, as FieldWorks writes a slotted inflectional affix: a slotted inflectional MSA gets a null stratum and `AddMorphologicalRule` then skips the stratum (`HCLoader.cs` 936-939 and 965-972 at FieldWorks origin/main; 889-892 and 916-925 in the vendored `vendor/fieldworks/HCLoader.cs`, release/9.3.10). ENC is on the Clitics stratum only; the final `verbClose` template that completes `verbTemplate` holds a placeholder slot rule DUM (`-ka`) that no word reaches (`dead-rules-allowed.tsv`).
