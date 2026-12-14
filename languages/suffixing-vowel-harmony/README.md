# suffixing-vowel-harmony: optional group in an allomorph environment (fpc#194)

The root `BU` (part of speech `q`, kept off every other part of speech so no older word gains an analysis) carries one required environment, `/ _ (t) [Vowel]`: after the root an optional `t`, then a vowel. FieldWorks writes the group as environment text (`HCLoader.LoadPatternNodes`, `case '('`, a zero-or-one `Quantifier` over a `Group`); Machine reads it in `AllomorphEnvironment` (right matcher anchored at the morph edge, deleted nodes skipped).

## What it pins

- `buan`: group absent. `-an` puts a vowel right after the root; the environment is met.
- `buta`: group present. `-ta` puts `t` then a vowel after the root; the environment is met.
- `busa`: near miss. `s` is neither the group's `t` nor a vowel; no parse, whichever way the group is read.
- `bu`: the bare root is followed by the word end only; no parse, because the vowel after the group is not optional.

## Mutation

Reference f7103601 (`hc-conformance` replay of a copy of the language with one edit each time; only the listed words move):

- Remove the group (`[Vowel]` only): `buta` loses its parse.
- Make the group required (`min="1"`): `buan` loses its parse.
- Change the group's segment from `t` to `s`: `buta` loses its parse and `busa` gains one.
- Raise the group's maximum to 2: nothing moves (no word has two group segments; the bound is not pinned here).
- Replace the vowel after the group with any segment: `busa` gains a parse.
- Remove the environment: `busa` and `bu` gain parses.

## FieldWorks producibility

Claimed from the loader, not witnessed: a root allomorph's required environment (`HCLoader.cs` 862-876) with an environment pattern that holds a zero-or-one group. Machine's producible-shape guard passes on the grammar.

## Two-segment group and its upper limit (fpc#194b)

Root `BI` (also part of speech `q`) carries `/ _ (ta) [Vowel]`, written as FieldWorks writes it: `HCLoader.LoadPatternNodes` `case '('` builds `Quantifier(0, 1, Group(t, a))`, which is `OptionalSegmentSequence min=0 max=1` around two segments. A fourth free suffix `-tata` (`mrQTTSuf`) exists only so the group can be offered twice, because a rule applies once per word and `-ta` cannot be stacked on itself. No older row moved.

- `bian`: group absent (`-an`); parses.
- `bitaan`: group present, both segments (`-ta` then `-an`); parses.
- `bita`: near miss. `ta` then the word end; no vowel follows the group. No parse.
- `bitataan`: upper limit. `tata` then `a`: the group takes one `ta`, the next segment is `t`, not a vowel. No parse.

Mutations (reference f7103601, `hc-conformance` on scratch copies of the language with one edit each; only the listed words move):

- Group reduced to `t` (drop the second segment): `bita` and `bitataan` gain parses.
- Group reduced to `a` (drop the first segment): `bitaan` loses its parse.
- Group maximum raised to 2: `bitataan` gains a parse (nothing else moves).
- Group made required (`min=1`): `bian` loses its parse.
- Group removed: `bitaan` loses its parse.

Claimed from the loader, not witnessed, as for `bu`.

`-tata` is a free posQ rule, so it also applies to `BU`: `butata` would parse (group `t`, then `a`). No row pins it; it is a by-product of the shared suffix, not a claim.
