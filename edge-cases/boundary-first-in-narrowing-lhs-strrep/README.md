# boundary-first-in-narrowing-lhs-strrep

Test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. This test case holds 5 cells and keeps the id of its first member; the other members' ids are in `docs/renames.tsv`. Cell `mid` was folded in under fpc#177. Cells `allatonce` and `marks` were added here for sillsdev/PanGloss#1893 and #1894; they are not former test cases.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `first-strrep` | `edge-cases/boundary-first-in-narrowing-lhs-strrep` | the same merge in a grammar with no phonological features. | unchanged |
| `leftover-strrep` | `edge-cases/boundary-leftover-in-narrowing-lhs-strrep` | a merge that absorbs a nasal and a boundary, with no phonological features. | `a`→`d`, `b`→`f`, `k`→`g`, `m`→`h`, `n`→`j`, `o`→`l`, `t`→`p` |
| `mid` | `edge-cases/boundary-mid-in-narrowing-lhs-strrep` | a boundary in the middle of a three-segment target and a two-segment output, `n + b -> n m`, with no phonological features (6 words) | `a`→`q`, `b`→`r`, `k`→`s`, `m`→`v`, `n`→`w`, `o`→`x`, `t`→`z` |
| `allatonce` | none | an all-at-once rule, `c -> e / c _`, undone until nothing changes (3 words) | new: `c`, `e` |
| `marks` | none | two subrules of one iterative rule, `uu -> uy / _ i` then `uu -> ŋu`, that share a segment when undone (4 words) | new: `u`, `y`, `i`, `ŋ` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-9). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`).

Replay of the fold: the six `mid` words, mapped by its letters and ids, return the reference's result unchanged (6 + 8 + 6 = 20 words after that fold; `hc-conformance --include-pathological --propose` prints no patch on reference.commit). The grammar has no feature system, so the cells are told apart by letters alone.

## Cell `allatonce`

**What it pins.** A simultaneous rule `c -> e / c _` on sounds with no phonological features. Root `ccc` surfaces as `cee`. Undoing the rule takes a second pass: after the middle `e` is undone to `c`, the last `e` has a `c` before it. C# HermitCrab repeats the pass because a sound with no features carries its spelling as a feature (`CharacterDefinitionTable.Add`), so `e` and `c` differ (`AnalysisRewriteRule.IsUnifiable`). PanGloss 0.57.0 compared features only and undid the rule once (sillsdev/PanGloss#1893). Label: `RewriteRule Simultaneous > self-opaquing subrule`. Cell `opaque` of `simultaneous-subrule-genuine-overlap` pins the same repeat for sounds with features.

**Words.** `cee` parses. `ccc` does not: the rule is obligatory. `cec` does not: both later `c` change at once.

## Cell `marks`

**What it pins.** One iterative rule with two subrules of the same length, `uu -> uy / _ i` and `uu -> ŋu`. Root `uuyi` surfaces as `ŋuyi` by the second subrule. Analysis first undoes the first subrule on the `uy` before `i`, although that subrule never applied. The second subrule must still be undone on the `ŋu`, which shares the `u` with that `uy`. C# clears its marks after each subrule (`IterativePhonologicalPatternRule.Apply` ends with `ResetDirty`). PanGloss 0.57.0 kept them (sillsdev/PanGloss#1894). Label: `RewriteRule Iterative (epenthesis/deletion/feature/expansion/merge) > two subrules that change one segment`.

**Words.** `ŋuyi` and `uyi` parse. `uuyi` and `uui` do not: the second subrule is obligatory before `y`, the first before `i`. `uyi` (root `uui`) shows the first subrule applying; in `ŋuyi` its part is the mark it leaves in analysis.

## Mutations run on cells `allatonce` and `marks`

Each row is `hc-conformance --include-pathological --propose` on a copy of this test case, with the reference build of sillsdev/machine `f444ec0d40c3b9ffb457b1bbfaf2bc0461a0f59c`. Only the named words moved.

| Change to the grammar | Words that moved |
|---|---|
| `prAllAtOnce_allatonce` left to right instead of simultaneous | `cee` stops parsing, `cec` parses |
| `prAllAtOnce_allatonce` taken off the stratum | `cee` stops parsing, `ccc` parses |
| its left environment removed | `cee` stops parsing |
| `prTwoSubrules_marks` taken off the stratum | `ŋuyi` and `uyi` stop parsing, `uuyi` and `uui` parse |
| its second subrule removed | `ŋuyi` stops parsing, `uuyi` parses |
| the first subrule's right environment removed | `ŋuyi` stops parsing |
| its first subrule removed | `uyi` stops parsing |

Each row below is a change to the reference engine instead, in a scratch build of the same commit, run over every test case here and in `stress/` with `--include-pathological`. The unchanged scratch build failed none. Words `uyi` and `uui` were added after these runs.

| Fault put into the engine | Words that moved, in the whole suite |
|---|---|
| marks are cleared only after all the subrules of a rule | `ŋuyi`, and `ыддды` of `simultaneous-subrule-genuine-overlap` |
| the same, for feature subrules only | the same two words |
| the same, for insertion subrules only | none |
| the test for repeating a simultaneous rule ignores spelling | `cee` |

No other word catches the spelling fault. `ыддды` catches the engine change for marks, but PanGloss 0.57.0 reads it: its rule is simultaneous and has a declined shape (`change-many-overlap`). `ŋuyi` catches the fault PanGloss has, with an iterative rule that is not declined.

No word here catches marks kept after insertion subrules. Only subrules that insert two or more sounds can show it, because a one-sound insertion that is already undone is not matched again. That shape is declined (`insert-many`), so no cell pins it.

## Admission and producibility of cells `allatonce` and `marks`

**Rung 3** (extend a grammar). No grammar had a rule to add words to. The 20 earlier words replay unchanged. This grammar already holds cells for sounds with no features, and it has no `fieldworks/` witness that new cells would make stale.

**FieldWorks.** Read from `HCLoader.cs` at FieldWorks `936ae91fe7bb2d5b9759e47eb5e95fc9bd8b388d`; no witness.
- `LoadCharacterDefinitionTable` adds a phoneme with no features with a null feature structure.
- `LoadRewriteRule` writes direction 2 as simultaneous and direction 0 as left to right iterative. It writes the input and each subrule's output and environments from their contexts, and the subrules in order.
- `LoadPatternNode` writes a phoneme context as a segment.
- `LoadLexEntry` writes the roots.

Neither rule has a declined shape ([ADR 0014](../../docs/adr/0014-declined-rules.md)): `suite.py fix` lists no rule of this test case.

**PanGloss.** The released PanGloss 0.57.0 (`01e1519a`), run on this grammar with `batch`, reads neither `cee` nor `ŋuyi`. It gives the expected result for the other 25 words.

## Folded from

### Cell `mid`: `edge-cases/boundary-mid-in-narrowing-lhs-strrep`

It had no README; this is the comment block at the head of its `words.yaml`. Ids and letters in it are the source ones; the cell table above translates them.

> Signatures transcribed verbatim from the C# founding oracle (hc-conformance self-check, --propose)
>
> built from sillsdev/machine 18cf242f (the integrate-conformance-framework head).
>
>
>
> Pins a narrowing rule with a morpheme boundary in the MIDDLE of a three-segment target and a
>
> TWO-segment output, in a grammar with NO phonological feature system (segments identified by their
>
> string representation alone). prPostNasal: n + b -> n m. "kanmo" is ambiguous between KAN+BO (rule
>
> applied, boundary absorbed) and KAN+MO (underlying m, boundary kept), and the founding oracle finds
>
> both. Sibling of boundary-first-in-narrowing-lhs-strrep (+ b -> m, same loss) and
>
> boundary-leftover-in-narrowing-lhs-strrep (n + b -> m, no loss): what matters is whether the
>
> boundary falls inside the first |output| positions of the target.
>
>
>
> An engine that merges each of the first |output| target segments into the corresponding surface
>
> node (sillsdev/machine PR #539) turns the surface "m" into a mandatory node with string set {m, +},
>
> which neither the suffix "b" nor the root "n" can consume, so KAN+BO is lost. RED on PR #539 head
>
> and on its no-dirty-marks variant alike.
>
