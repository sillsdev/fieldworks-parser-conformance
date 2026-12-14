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
