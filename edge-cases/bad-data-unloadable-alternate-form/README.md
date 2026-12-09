# bad-data-unloadable-alternate-form

Alternate forms HCLoader never loads, ordered ahead of a loadable one, and the loadable one still parses (fpc#174, sillsdev/motif#1184,
Motif PR #1479, whose alternate-order guard mirrors these skips). Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The grammar is the
project as it holds the entry, before the loader drops the form; HCLoader's own grammar has no trace of it.

| Bad form (first in the order) | HCLoader | Word |
|---|---|---|
| root allomorph with empty text | `IsValidLexEntryForm` (592-602) returns false at `string.IsNullOrEmpty` (598), so `LoadLexEntries` never receives it (281). The reference drops the empty `PhoneticShape` the same way (`InvalidShapeException`). | `kat` |
| root allomorph that spells `q`, no phoneme | `LoadLexEntry` (773-776) catches `InvalidShapeException`, logs it, adds nothing | `tun`; `qa` is skipped |
| suffix allomorph that spells `q` | `LoadAffixProcessAllomorphs` catches it at 1181; the rule keeps `-n` | `katn`; `katq` is skipped |

Controls: `R_CTL` (`nak`, `nuk`) and `SFXC` (`katk`, `katu`) have only loadable forms, so the alternate parses with or without a bad form
ahead of it; HermitCrab applies every loadable allomorph whatever its place in the entry.

## What no case can pin

HCLoader skips more than the grammar can say, because the dropped form leaves nothing in `grammar.xml` and the XML has no way to
state it (the reference loader reads only what the XML holds):

- **Abstract form** (`IsAbstract`, `IsValidRuleForm` 556 and `IsValidLexEntryForm` 598): the XML has no abstract flag.
  [docs/fieldworks-cannot-say.md](../../docs/fieldworks-cannot-say.md) row 7 already rules `isActive="no"` out as a stand-in.
- **Clitic or particle type on an affix allomorph** (`IsValidRuleForm` 561-584 returns false for `kMorphClitic` and `kMorphParticle`; a
  stem form must be a stem or clitic type, 601): the XML carries no morph type, only the stratum the rule sits in.
- **Empty text on an affix allomorph** (`IsValidRuleForm` 556): a subrule with an empty `InsertSegments` does not mirror the drop.
  The reference crashes with a `NullReferenceException` while parsing (probe on `reference.commit`), so no word can be pinned until
  Machine drops it the way HCLoader does. That is the gap ADR 0010 says is filed against Machine, not a case.

Mutation: add `q` to the character table. `qa` and `katq` stop being skipped and parse (R_UNSEG by `qa`, SFXU by `q`), so the dropped
forms were what kept them out. The empty root form has no mutation that changes a row: its text would have to be non-empty, which
makes it a different form; the word `kat` pins that the entry loads at all.
