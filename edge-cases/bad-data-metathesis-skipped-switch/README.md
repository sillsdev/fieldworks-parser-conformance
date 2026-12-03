# bad-data-metathesis-skipped-switch

A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips it (HCLoader.cs 2733-2739). Metathesis rule
`mrLost` names it as a switch, so it loses that switch context. `LoadMetathesisRule` (2153-2201) today loads the rule without the
group, and it throws when applied; FieldWorks will drop such a rule and warn (LT-22930, fix PR sillsdev/FieldWorks#1274, open), and the reference loader does the same
(sillsdev/machine#665). `mrKept`, which swaps `u` and `v`, is the control. No word reaches `mrLost`, so the case pins only that the
load survives and the other rule still applies. [ADR 0010](../../docs/adr/0010-bad-data-cases.md) gives the scope and
the FieldWorks#1274 row in `status.yaml`.

Mutation: none changes a row, because the dropped rule matches nothing either way. Without #665 the grammar throws at load.
