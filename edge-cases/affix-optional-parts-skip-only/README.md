# affix-optional-parts-skip-only

Detects an engine that rejects an affix pattern because an optional part is absent. Written for
[PanGloss#585](https://github.com/sillsdev/PanGloss/pull/585) and [machine#662](https://github.com/sillsdev/machine/issues/662).

The rule's output begins at the word start with a run of three adjacent optional single-segment parts (`s`, `t`, `u`),
then inserts `ka` and copies the stem.

- `kapo`: all three optional parts skipped. The word matches only by skipping them, and must parse.
- `ukapo`: only the last of the run matches.
- `stkapo`: the first two match and the third is skipped.
- `kupo`: control, no `ka`, so no analysis.

Mutation (reference d492d100): make the `u` part required (`min="1"`) and `kapo` and `stkapo` stop parsing; `ukapo`
and `kupo` do not move. A right-to-left pattern cannot be written in this format for an affix allomorph, so none is
covered here.
