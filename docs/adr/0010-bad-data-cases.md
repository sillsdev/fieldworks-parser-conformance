# Bad-data cases: the grammar as the project holds it

Status: accepted (owner, 2026-12-03); amends [ADR 0004](0004-scope-fieldworks-producible-only.md)

## Context

[ADR 0004](0004-scope-fieldworks-producible-only.md) keeps only grammars HCLoader can write. HCLoader never writes a
grammar with a dangling reference, because it drops the offending item first (`LoadCharacterDefinitionTable` skips a
phoneme with no grapheme or a repeated one, `TryLoadNaturalClass` drops a class that lists it, `LoadPatternNode` drops a
rule node that names it, `IsValidEnvironment` drops an allomorph environment, `LoadAffixProcessAllomorphs` drops an
allomorph; FieldWorks PR #1273 (LT-22937) will skip a repeated boundary marker, and PR #1274 (LT-22930) will drop a metathesis rule that lost a switch). A FieldWorks user still hits these drops:
their project data holds the bad item. Once FieldWorks#1273 (LT-22937) lands, the loader never fails the load on it; it warns and parses without the item. Until then a repeated boundary marker still fails the load.

A grammar written after the drops cannot test them, because the dropped item is already gone. [ADR 0001](0001-aspirational-upstream-fixtures.md)
does not cover the case either: it admits a construct once an upstream change makes it writable, and no upstream change will
make HCLoader write a repeated spelling. The suite had no way to say "the engine must drop this and carry on".

## Decision

The owner ruled on 2026-12-01 (Machine's loader): "Do what FieldWorks does - have it warn", and on 2026-12-03, refining
it for the suite: "we should say what FieldWorks WILL do when it is fixed - with an issue link to the FieldWorks bug".

A test case may state the grammar as the project holds it, before the loader drops anything, when the project data that
produces it is something a FieldWorks user can have and HCLoader drops with a warning, or will drop once its bug is fixed.

- A bad-data case expects what FieldWorks will do once its loader bugs are fixed, not today's HCLoader where the two
  differ. This is narrow: it covers only the drops of bad project data in this ADR. Where the expected behaviour goes
  beyond today's HCLoader, the case README and a `pending-upstream` row in `status.yaml` cite the FieldWorks bug (a
  sillsdev/FieldWorks issue, or the LT ticket when FieldWorks tracks it there) and the fix pull request with its head.
  The consumers follow it as ADR 0011 does for the reference's defects.
- The expected rows are what FieldWorks parses once the loader has dropped the item. The reference loader mirrors
  HCLoader's drops; the reference build that does is sillsdev/machine #665 (`XmlLanguageLoader`: a skipped duplicate
  definition, a class, a rule node, an environment, an allomorph or a metathesis rule that names it is dropped and
  recorded; an affix allomorph with a broken environment applies with none, as HCLoader's blank environment does; an
  unsegmentable allomorph is dropped and an entry left with none is dropped).
- HCLoader builds one allomorph per environment (1166-1191) and a blank one beside them when any environment is invalid.
  A subrule with two required environments stands for that one FieldWorks allomorph with two environments: only that shape
  separates the reference loader keeping the valid environment from HCLoader's blank one, which a subrule per environment
  cannot (the broken one is simply dropped, leaving the same result). The new case says so in its README.
- Each case names the HCLoader function and line that does the drop, and each word that pins a drop says which drop.
- A drop the reference loader does differently from HCLoader gets no case until they agree, unless an open FieldWorks
  change makes HCLoader do it (ADR 0001): FieldWorks#1273 (LT-22937) for a repeated boundary marker and FieldWorks#1274 (LT-22930)
  for a metathesis rule that lost a switch. A gap is filed against Machine.
- The reference commit is a merge of sillsdev/machine #665 into the previous reference (ADR 0003), so these cases are
  ordinary expected results and carry no `pending-upstream` row for #665. A case that needs a build beyond the
  reference has one (ADR 0001), naming the Machine pull request and its head. `bad-data-metathesis-skipped-switch` keeps
  its row for FieldWorks#1274 and `duplicate-representation-first-wins` has one for FieldWorks#1273, which HCLoader does
  not do yet. FieldWorks#1273 fixes LT-22937 and was also reported as sillsdev/PanGloss#640.

## Consequences

- The suite pins the drops that today only a unit test of one engine pins, and each engine's loader gets the same check.
- ADR 0004's rule still holds for everything else: a grammar that needs a construct HCLoader never writes stays out. A
  bad-data case uses only constructs HCLoader writes; what is outside its writable set is the broken reference.
- Cost: a bad-data case is not a round trip. A FieldWorks witness (PROTOCOL.md section 10) can back it only with a project
  that holds the bad item, which the loader then drops, so none carries one yet.
- Risk: the reference loader and HCLoader drift. The `reference-engine` check and the HCLoader line citations are the
  evidence; re-read them when either changes.

## Alternatives considered

- **Cite ADR 0001 for each case.** Rejected: ADR 0001 is about a construct the loader cannot write, and the loader will
  never write a repeated spelling.
- **State the post-drop grammar.** Rejected: it tests nothing about the drop and is already covered by ordinary cases.
- **Leave the drops to each engine's own tests.** Rejected: the engines then disagree silently, which is the failure
  the suite exists to catch (sillsdev/PanGloss#640 and #695).
