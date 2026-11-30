# affix-optional-parts-late-mismatch

Detects an engine that rejects an affix allomorph's pattern before it has read the whole pattern, or accepts a word whose
pattern fails only at its last segment. Written for [PanGloss#585](https://github.com/sillsdev/PanGloss/pull/585) and
[machine#662](https://github.com/sillsdev/machine/issues/662): an acceptance pass that runs before each allomorph's full
match must never skip a call that would have matched.

The one suffix has two allomorphs, `-ti` and `-te`, with identical (empty) constraints, so they free-fluctuate. Each
allomorph's input is three optional single-segment parts (`a`, `e`, `u`) and then the stem.

- `katti`: control, all three optional parts skipped.
- `aekatte`: two optional parts matched, the third skipped, the second allomorph.
- `aekattu`: matches through every optional part and the stem and fails only at the last suffix segment.
- `aekatt`: fails at the end of the word, in the suffix.

Mutation (reference d492d100): change `-te` to `-tu` and `aekatte` stops parsing and `aekattu` parses; `katti` does
not move. A right-to-left pattern cannot be written in this format for an affix allomorph, so none is covered here.
