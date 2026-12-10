# clitic-enclitic-and-proclitic

Two test cases of one family (a Clitics stratum after a final affix template), folded into one grammar. This test case holds both as cells, so it keeps the id of its first member; the other member's id is in `docs/renames.tsv` (folded under fpc#177).

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, template, entry and words. Cell 1 keeps its letters; the later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in the later cell ends in `_cl`, so a signature or a rule trace names its cell. The later cell's words say `[cell cl]` in their `note`; every word keeps its own behaviour label.

Neither former grammar has a feature system, so the merged grammar has none and no `cell` feature. The cells are kept apart by disjoint single-character alphabets: host `{s a g d z}`, cell `cl` `{l b f j h m}`. Each cell has its own POS (`posV`, `posV_cl`), but only its two templates and its two entries are POS-gated; the clitics and `mrPast` are not. A word that mixes both alphabets (e.g. `msagd`) can parse across cells, so such words are outside the case and must never be added. The any-segment classes `ncAny` and `ncAny_cl` are featureless.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| host | `edge-cases/clitic-enclitic-and-proclitic` | an enclitic and a proclitic in an unordered Clitics stratum, both outside the final template, plus an enclitic with a required right environment. | unchanged |
| `cl` | `edge-cases/clitic-proclitic-after-final-template` | a proclitic after the final template, with an ordinary (non-clitic) prefix that is refused there. | `a`→`b`, `g`→`f`, `k`→`h`, `p`→`j`, `s`→`l`, `z`→`m` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged (`hc-conformance --include-pathological --propose` prints no patch).

Source and rationale (both former test cases): the expected parses are derived from the HC clitic and final-template rules (Machine #529); the engine run only confirms them. Sources: https://github.com/sillsdev/machine/pull/529, `SynthesisAffixProcessRule.cs`, `Morpher.cs: IsBlockingStratum`.
