# bad-data-allomorph-environment-skipped-segment

A project whose phoneme `dup` repeats the spelling `a` of an earlier phoneme, so HCLoader skips it (HCLoader.cs 2733-2739). Root `ka` has one
required environment that names it. `LoadRootAllomorph` (858-880) logs `InvalidEnvironment` and adds nothing, so `ka` has no
environment and applies anywhere. Scope: [ADR 0010](../../docs/adr/0010-bad-data-cases.md). The reference loader that mirrors the drop is
sillsdev/machine#665 (`reference.commit`).

A root with two required environments is not covered here; an affix allomorph with one valid and one broken environment is in
[bad-data-affix-environment-and-unsegmentable-allomorph](../bad-data-affix-environment-and-unsegmentable-allomorph/README.md).

Mutation: respell `dup` as `z q`. The environment now names a real phoneme `z` that a bare word never has, so `ka` flips to no parse.
Without #665 the grammar throws at load.
