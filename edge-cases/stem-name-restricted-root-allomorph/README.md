# stem-name-restricted-root-allomorph

Stem names on root allomorphs, four cells in one grammar. [XAmple] A root allomorph that names a stem name is valid only in a word whose features fall in the stem name's region, and an unnamed allomorph is excluded from every region of its siblings' stem names.

## Cells

This test case holds 4 cells in one grammar, folded under fpc#177. The survivor keeps its id; the other 2 ids are in `docs/renames.tsv`. Cell `restricted` (the survivor) keeps its letters, ids and rule ids; every absorbed cell spells its segments with letters no other cell uses and carries `_<cell>` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label. The grammar has no feature system: the cells are kept apart by their disjoint letters, parts of speech, head features, entries and rule POS requirements.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `restricted` | `edge-cases/stem-name-restricted-root-allomorph` | a stem-named root allomorph used only when the word's features fall inside the stem name's region (`snP1`, person 1) and the unrestricted default excluded there, on a grammar with a second region and stem name (13 words) | unchanged |
| `elsewhere` | `edge-cases/stem-name-elsewhere-allomorph` | an unnamed root allomorph is excluded from every region of its siblings' stem names, so an earlier unnamed allomorph does not block a later stem-named one (`timur` parses, `tamur` does not; 8 words) | `a`→`d`, `i`→`f`, `k`→`g`, `m`→`h`, `o`→`j`, `p`→`l`, `r`→`q`, `t`→`s`, `u`→`v` |
| `multifeature` | `edge-cases/stem-name-multi-feature-region` | a stem name whose one region holds two features: the stem-named allomorph is valid only in a word that holds both, and the default allomorph is excluded only there (10 words) | `a`→`w`, `b`→`x`, `k`→`z`, `m`→`à`, `n`→`á`, `o`→`â` |
| `deriv` | (added for fpc#224 and PanGloss#1468, not folded) | a stem-named root allomorph followed by a derivation that changes the part of speech (`MoDerivAffMsa` Noun to Adjective): the stem name's region carries the part of speech, so the stem-named word loses its allomorph (`beciyìí` no parse) and the default allomorph keeps it (`beniyìí`; 10 words) | the cell's own letters `b`, `e`, `c`, `n`, `i`, `y`, `ì`, `í` |

Replay: every source word, mapped by its cell's letters and ids, returns the reference's result unchanged (13 + 8 + 10 = 31 words; `hc-conformance --propose` prints no patch on reference.commit), and no word of one cell parses in another. Detection (ADR 0008): every source word is kept with its behaviour labels. No status.yaml row names any of the three.

## Folded from

### Cell `elsewhere`: `edge-cases/stem-name-elsewhere-allomorph`

Its README before the fold. Ids and letters in it are the source ones; the cell table above translates them.

A root allomorph with no stem name is the elsewhere form when a sibling has one: Machine's RootAllomorph.cs CheckAllomorphConstraints (lines 70-90 at 002bef18) excludes it from every region of its siblings' stem names. So an earlier unnamed allomorph (`tam`) does not block a later stem-named one (`tim`) for words in that name's region: `timur` parses, `tamur` does not. Pins sillsdev/motif#1177. No engine fails this case: it pins HermitCrab's mechanism, and the defect was in Motif's composer.

## Cell `deriv`: a stem name across a category-changing derivation (fpc#224, PanGloss#1468)

Rung 3 (building-grammars section 2): no other cell has a derivation whose output part of speech differs from its stem name's, `git grep` of `outputPartOfSpeech` against the stem-name grammars finds none, and every existing word replays unchanged (`--propose`: no patch, 0 failed). Own part of speech `posN_deriv` and `posA_deriv`, head feature `num_deriv`, stem name `snPl_deriv` (region `num=pl`, on `posN_deriv`), one root with the default allomorph `ben` and the stem-named allomorph `bec`, a plural suffix `iy` (`posN_deriv` to `posN_deriv`, assigns `num=pl`) and a derivation `ìí` (`posN_deriv` to `posA_deriv`).

Producibility: `HCLoader.LoadLanguage` (where stem names are loaded) embeds the part of speech in the region (`hcFS.AddValue(m_posFeature, ...)`), the root allomorph's stem name is written by `LoadRootAllomorph`, and the derivation is `LoadDerivAffixProcessRule` with an `outputPartOfSpeech` from the `MoDerivAffMsa`.

Rows (reference 14dbef92): `ben`, `beciy`, `benìí` and `beniyìí` parse; `bec`, `beniy`, `becìí`, `beciyìí` and `beniyìíiy` have no parse. The shape of the issue: `beciyìí` (the issue's `tapikum`) has no parse and `beniyìí` (`tamikum`) parses. Generation agrees (the tool's readings for the cell match the parses).

**Deviation from XAmple.** The owner ruled HermitCrab's answer intended (2026-12-21): the stem name region carries the part of speech and is checked against the word at the end of synthesis. XAmple checks stem names at the stem level (`FxtM3ParserToXAmpleGrammar.xsl`), so under XAmple `beciyìí` (`tapikum`) would parse and `beniyìí` (`tamikum`) would not. FieldWorks' HermitCrab answer is the one pinned here, with plain rows and no `status.yaml` row (PanGloss#1468, fpc#224).

Mutation (scratch copy): making the derivation part-of-speech preserving (`posN_deriv` output) flips `beciyìí` to a parse (`ROOT_deriv+PL_deriv+DER_deriv`) and `beniyìí` to no parse; the other eight words do not move. Dropping the stem name was not run: with the stem name gone the same words change in the same way (`bec` and `ben` both unrestricted), and the part-of-speech mutation is the one that isolates the cell.
