# clitic-phonological-rule-across-boundary

A rewrite rule listed on the Clitics stratum (fpc#192). The rule voices a voiceless segment after a vowel. The only voiceless segment a word can hold is the `p` of the enclitic `-p` or of the root `pev`, so the rule changes a segment that a clitic placed next to a vowel: `rei` + `-p` surfaces `reiv`, and the proclitic `e-` + `pev` surfaces `evev`.

FieldWorks can write it: `HCLoader.LoadLanguage` line 108 reads `NotOnClitics` (default true; false puts the rule on the clitic stratum) and lines 319-333 load the `PhRegularRule`. Segments, rule and clitics are invented.

## Why a separate test case

`edge-cases/clitic-enclitic-and-proclitic` was the planned home (building-grammars rung 3). Every existing word must replay unchanged there, and none could be kept. Two experiments, both against the reference:

1. Extension with a feature system, a `phonologicalRules` attribute on its Clitics stratum and a third cell, leaving the existing segments featureless: the first `--propose` run mismatched 24 of 24 words. A featureless segment unifies with any segment in analysis (label `NaturalClass: Segments vs FeatureNaturalClass/SegmentNaturalClass precision > featureless segment matches any segment in analysis and no feature class`), so every host and cell `cl` word also read as a root of the new cell.
2. The same extension after giving every existing segment the same two feature values: 21 of the 24 words still mismatched. Segments with one feature bundle are indistinguishable in analysis, so `sagd` read as `REV+PAST`.

The cell separation of that grammar relies on featureless segments, so the rung-4 reason is **grammar-wide** (feature system) and **interaction** (the existing words move). The existing test case is unchanged.

## Words

| Word | Parse | Pins |
|---|---|---|
| `rei`, `rev`, `pev` | the root | controls: no clitic, nothing for the rule to change |
| `reiv` | `REI+ENC` | enclitic after a vowel: the rule applies on the Clitics stratum after the enclitic attaches |
| `reip` | none | the rule is obligatory, so `p` after a vowel never surfaces |
| `revp` | `REV+ENC` | control: after a consonant the rule's left context fails |
| `evev` | `PROC+PEV` | proclitic before a `p`-initial root: the rule crosses the proclitic boundary |
| `epev` | none | obligatory rule, proclitic side |
| `evevp` | `PROC+PEV+ENC` (two parses, see below) | both clitics; the unordered stratum gives one parse per clitic order; the enclitic `p` after the root-final `v` stays `p` |

The two `evevp` parses carry one signature: the unordered Clitics stratum applies the two clitics in either order. They are derivation-order duplicates, pinned as the reference gives them (PROTOCOL.md section 4: a repeated signature is repeated; `compound-metathesis-root-drop` pins one too). FieldWorks gives no independent answer on the duplicate, so there is no defect row.

## Mutations (reference engine f710360185, scratch copies of this directory, `hc-conformance` run without the suite)

- Drop `phonologicalRules="prVoice"` from the Clitics stratum: `reiv`, `evev`, `evevp` lose their parse and `reip`, `epev` gain one. 5 of 9 words move.
- Move the rule to the Morphology stratum (the `NotOnClitics=true` layout): the same 5 words move, because that stratum finishes before the clitics attach, so it never sees the enclitic or proclitic.
- Change the rule's left context from a vowel to any voiced segment: `revp` and `evevp` lose their parse, because `p` after the voiced `v` is now voiced too. `reiv`, `reip`, `evev`, `epev` do not move.

Every word that depends on the rule moves in at least one mutation; the controls `rei`, `rev`, `pev` never move.

Replay: `hc-conformance --include-pathological --propose` at the reference prints no patch.
