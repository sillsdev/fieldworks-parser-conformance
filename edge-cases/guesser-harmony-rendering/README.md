# guesser-harmony-rendering

Pins `LexicalGuess` match rendering when vowel-harmony un-application widens stem vowels into
underspecified multi-`CharacterDefinition` feature bundles
([sillsdev/machine#754](https://github.com/sillsdev/machine/issues/754),
[sillsdev/PanGloss#2171](https://github.com/sillsdev/PanGloss/issues/2171)).

## Admission ladder

Rung 4 (`grammar-wide` cannot-merge reason): neither sibling (`edge-cases/guess-roots-settings`
nor `edge-cases/guesser-pattern-root-fallback`) has a feature-bearing `CharacterDefinitionTable`
with `a` (`[+back]`) ordered before `e` (`[-back]`), an alpha-variable vowel-harmony
`PhonologicalRule`, or a single-`CharacterDefinition` multi-representation vowel (`o` / `o\u0301`).

## Why `prAHarmony` requires `C+ + C*`

In a plain progressive `A`-harmony rule with no morpheme boundary (`[V, αback] C* _`), disharmonic
stems such as `abena'` and `ebna'` are rewritten during forward synthesis (`abena'ya -> abana'ya`,
`ebna'ya -> ebne'ye`) and cannot parse even if the guesser recovers the exact input stem. Adding
`C+ + C*` to the left environment (with `bPlus` between stem and suffix) preserves both:

- stem-internal disharmony (`abena'`, `ebna'`, `abene'`), and
- unharmonized vowel-initial stems after the `e+` prefix (`e+abana'`, `e+abene'`),

while still harmonizing `+ya`/`+ye` across the stem-final consonant/apostrophe and `+` boundary.
Because HermitCrab un-applies the rule across stem-internal vowels too (ignoring `bPlus`), `e`
after `e` widens to `{a, e}` during analysis. With `cA` ordered before `cE`,
`table.GetMatchingStrReps(node).FirstOrDefault()` renders the widened node as `a`, so forward
synthesis produces `...a'ya != ...e'ye` and drops `bene'ye`, `abene'ye`, `ebene'ye`, and
`eabene'ye`.

## Producibility (`HCLoader.cs`)

All grammar constructs are writable by `HCLoader.cs`:

- Feature system and single-`CharacterDefinition` multi-representation segment (`cO`: `o`, `o\u0301`):
  `LoadFeatureSystem` / `LoadCharacterDefinitionTable` (rows checked in `fieldworks-writable-shapes.tsv`).
- Alpha-variable phonological rule with `OptionalSegmentSequence` and `BoundaryMarker`:
  `LoadRewriteRule` (`HCLoader.cs:2055-2146`).
- Inflectional template with optional prefix and suffix slots: `LoadAffixTemplate` /
  `LoadInflAffixProcessRule` (`HCLoader.cs:1025-1055`, `1723-1856`).
- Pattern root `[Letter][Letter]*'` with `GuessRoots: true`: same refusal class as
  `edge-cases/guess-roots-settings` and `edge-cases/guesser-pattern-root-fallback` (recorded in
  `fieldworks-witness-refusals.tsv`).

## Mutation check (`pangloss v0.67.0 --guess`)

Swapping `cA` and `cE` in `SegmentDefinitions` (`e` before `a`) flips every detecting word from
`no parse` to its contract answer and flips the back-vowel controls to `no parse`:

| Word | `a` before `e` (committed) | `e` before `a` (mutation) |
|---|---|---|
| `bene'ye` | `-` | `bene'+DAT\|bene'+?ye` |
| `abene'ye` | `-` | `abene'+DAT\|abene'+?ye` |
| `ebene'ye` | `-` | `PREF+bene'+DAT\|e+?bene'+?ye; ebene'+DAT\|ebene'+?ye` |
| `eabene'ye` | `-` | `PREF+abene'+DAT\|e+?abene'+?ye; eabene'+DAT\|eabene'+?ye` |
| `bana'ya` | `bana'+DAT\|bana'+?ya` | `-` |
| `abena'ya` | `abena'+DAT\|abena'+?ya` | `abena'+DAT\|abena'+?ya` |
| `ebna'ya` | `PREF+bna'+DAT\|e+?bna'+?ya; ebna'+DAT\|ebna'+?ya` | `PREF+bna'+DAT\|e+?bna'+?ya; ebna'+DAT\|ebna'+?ya` |
| `eabana'ya` | `PREF+abana'+DAT\|e+?abana'+?ya; eabana'+DAT\|eabana'+?ya` | `-` |
| `ban` | `BAN\|ban` | `BAN\|ban` |
| `banya` | `BAN+DAT\|ban+?ya` | `BAN+DAT\|ban+?ya` |
| `bóna'ya` | `bona'+DAT\|b[o(ó)]na'+?ya` | `-` |
| `bóna'ya` | `bona'+DAT\|b[o(ó)]na'+?ya` | `-` |

This proves that table-order `FirstOrDefault()` rendering on the widened `{a, e}` bundle is the
sole cause of the four dropped parses.
