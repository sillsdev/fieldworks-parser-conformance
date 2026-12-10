# affix-optional-parts-late-mismatch

Affix patterns with optional parts, two cells in one grammar. [PanGloss#585](https://github.com/sillsdev/PanGloss/pull/585) and [machine#662](https://github.com/sillsdev/machine/issues/662): an engine must not reject an affix pattern early, nor accept a word that fails only at the last segment.

## Cells

This test case holds 2 cells in one grammar, folded in wave-2026-12-10-5 (fpc#177). The survivor keeps its id; the other 1 id is in `docs/renames.tsv`. Cell `latemismatch` (the survivor) keeps its letters, ids and rule ids; the absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar has a feature system, so a shared symbolic feature `cell` gives every segment and feature class its cell's value.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `latemismatch` | `edge-cases/affix-optional-parts-late-mismatch` | a suffix with two free-fluctuating allomorphs whose input has three optional single-segment parts before the stem: words that parse and words that fail only at the last suffix segment (4 words) | unchanged |
| `skiponly` | `edge-cases/affix-optional-parts-skip-only` | a rule whose output begins with a run of three adjacent optional parts and then inserts `ka`: a word that matches only by skipping all of them, and ones that skip some (4 words) | `a`→`b`, `k`→`d`, `o`→`f`, `p`→`g`, `s`→`h`, `t`→`j`, `u`→`l` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (4 + 4 = 8 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour labels. No status.yaml row names either case.

## Folded from

### Cell `latemismatch`: `edge-cases/affix-optional-parts-late-mismatch`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

#### affix-optional-parts-late-mismatch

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

Its grammar.xml comments before the fold:

```
One suffix with two allomorphs (-ti, -te) and identical (empty) constraints, so they free-fluctuate.
               Three optional single-segment input parts (a, e, u) precede the stem; each may match or be skipped.
```

### Cell `skiponly`: `edge-cases/affix-optional-parts-skip-only`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

#### affix-optional-parts-skip-only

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

Its grammar.xml comments before the fold:

```
Output: a run of three adjacent optional single-segment parts (s, t, u), the inserted material ka, then the stem.
               The rule's pattern begins at the word start, so every word must match by skipping the optional parts it lacks.
```
