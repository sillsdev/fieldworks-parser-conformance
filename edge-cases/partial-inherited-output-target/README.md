# partial-inherited-output-target

Four cells are former test cases of one family (the grammars are the same shape and differ in one parameter each), folded into one grammar. `alpha` and `alphapair` were added later (below). The test case keeps the id of the family's first member; the other members' ids are in `docs/renames.tsv`.

## Cells

Each former test case is one **cell**: its own segments, natural classes, rules, entries and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`, and each word keeps its own behaviour label.

The grammar declares a shared symbolic feature `cell`, every segment carries its cell's value, and each feature-defined natural class is restricted to its cell's value. Without it a feature class or a segment context of one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `target` | `edge-cases/partial-inherited-output-target` | intervocalic lenition in a grammar whose symbolic feature covers only some segments, in two cells (the target a two-member segment class plus two rules whose output is the class {s,z}, or a one-member segment class): both output spellings parse and the unchanged root does not. | unchanged |
| `feature` | `edge-cases/partial-inherited-output-feature` | intervocalic lenition in a grammar whose symbolic feature covers only some segments, with the target class written as a feature class: both output spellings parse and the unchanged root does not. | `a`→`h`, `i`→`j`, `k`→`l`, `s`→`m`, `t`→`n`, `z`→`q` |
| `minus-env` | `edge-cases/unspecified-feature-minus-environment` (never on main; fpc#181, PR #35) | a segment with no value for `nasal` meets an environment `[nasal:-]`: C# does not fire on it; `Hdvd` and `ndvd` carry `reference-defect` rows citing `sillsdev/machine#751` ([ADR 0015](../../docs/adr/0015-incremental-phonology-unset-features.md)). | `N`→`H`, `a`→`d`, `m`→`n`, `p`→`r`, `t`→`v` |
| `minus-target` | `edge-cases/unspecified-feature-minus-target` (never on main; fpc#181, PR #35) | a segment with no value for `nasal` meets a target `[nasal:-]`: C# does not delete it; `ww` and `w` carry `reference-defect` rows citing `sillsdev/machine#751` ([ADR 0015](../../docs/adr/0015-incremental-phonology-unset-features.md)). | `a`→`w`, `p`→`á`, `t`→`â` |
| `alpha` | new (sillsdev/machine#744) | one rule, `[T/D αvoice][T/D αvoice] > M`: a root where it merges twice with different voices. | new: `A`, `O`, `T`, `D`, `M` |
| `alphapair` | new (sillsdev/machine#744) | two rules of the same form, each naming its variable α, merging once each in one root. | new: `E`, `I`, `P`, `B`, `W`, `K`, `G`, `Y` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv` (wave-2026-11-27-6). The expected rows are what C# HermitCrab returned on a fresh `hc-conformance --propose` run over the merged grammar and the cell-mapped word list (sillsdev/machine `d492d1005e18358f35d8b7b9527d01e1dac9e644`). The rows of `alpha` and `alphapair` are from f444ec0d.

## Cells `alpha` and `alphapair`: alpha variables left by two merges

Undoing `[C αvoice][C αvoice] > M` restores two sounds whose voice is the rule's variable. The reference keeps the
variable's name in the restored root and looks the root up with one set of bindings, so two restored pairs in one root
must have the same voice, whether one rule or two made them (sillsdev/machine#744). Generation gives the words; the
reference gives no parse for `OMAMA` (one rule twice) or `IWEYE` (two rules once each). Their `status.yaml` rows hold
the intended readings. Controls: one merge (`AMA`, `EWE`, `EYE`) and two merges with the same voice (`AMAMA`, `EWEYE`).
FieldWorks names each rule's first variable α (`HCLoader.LoadRewriteRule`), so two rules with different names are not a
control here.

Mutation, run with `--propose` at f444ec0d: taking the variable out of the `alpha` rule, and renaming the second
`alphapair` rule's variable to β, makes `OMAMA` and `IWEYE` parse with the intended readings; no other word changes. Taking the variables out of all
three rules makes the same two words parse with the same readings.

## Former READMEs

Each cell's own rationale, as it stood before the merge. Ids and letters in them are the former ones; the cell map above translates them.

### Cell `target`: former README of `partial-inherited-output-target`

### partial-inherited-output-target

Intervocalic lenition in a grammar whose symbolic feature covers only some segments, where the target class is written as a segment class. Both output spellings parse and the unchanged root does not surface. The `literal` cell writes the target as a two-member segment class and adds two rules whose output is the segment class {s,z}: it drops voice, so a voiceless input gives s and a voiced input gives z (the words isi, izi, ipi, ibi). The `singleton` cell writes the target as a one-member segment class.

#### Cells

Each former test case is one **cell**: its own segments, natural classes, rule, roots and words, so cells cannot interact. Cell 1 keeps its letters; every later cell spells its segments with letters no other cell uses. Every grammar id, morpheme id and rule id in a cell ends in `_<cell>`, so a signature or a rule trace names its cell. Each word's `note` starts with `[cell <name>]`.

The grammar declares a shared symbolic feature `cell` and every segment carries its cell's value. Without it, a feature class in one cell accepts the other cells' segments, because an unspecified feature matches anything.

| Cell | Former test case | What differs | Letters (former to cell) |
|---|---|---|---|
| `literal` | `edge-cases/partial-inherited-output-literal` | the target is a two-member segment class, plus the {s,z} output-class rules | unchanged |
| `singleton` | `edge-cases/partial-inherited-output-singleton` | the target is a one-member segment class | `a`→`e`, `i`→`o`, `k`→`u`, `s`→`g`, `t`→`d`, `z`→`f` |

Replay: every former word, mapped by its cell's letters and ids, returns the reference's result unchanged, and no word of one cell parses in another (`hc-conformance --propose` prints no patch). Former ids are in `docs/renames.tsv`.

Source: sillsdev/PanGloss pull request 339. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70`) returned on a fresh `hc-conformance --propose` run over each member grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadFeatureStruct` and `LoadNaturalClass` write single-valued feature structures and an omitted segment feature.
- `LoadPatternNode` and `TryLoadSimpleContext` read the natural-class output context.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadRewriteRule` writes the phonological rule.

### Cell `feature`: former README of `partial-inherited-output-feature`

### partial-inherited-output-feature

Words over a small rewrite grammar. Each row is what C# HermitCrab returns: the output spellings of the rewrite parse to the root, and the unchanged root does not surface. The set pins that a spelling-based shortcut must keep every spelling and every root identity.

Source: sillsdev/PanGloss pull request 339. The expected rows are what C# HermitCrab (sillsdev/machine `e63b8863d37d3189c2b11fcaf9d43be74962ad70` returned on a fresh `hc-conformance --propose` run over this grammar and word list; none is copied from PanGloss's staged copy.

FieldWorks producibility is read from `HCLoader.cs`; no `fieldworks/` witness is claimed.

- `LoadCharacterDefinitionTable` writes the segments and their spellings.
- `LoadRootAllomorph` writes each root's allomorph.
- `LoadRewriteRule` writes the phonological rule.

### Cell `minus-env`: from PR #35 (fpc#181), grammar `unspecified-feature-minus-environment`

Synthetic nasal-place assimilation. The rule prNas turns the archiphoneme N into m before a stem whose first segment is `[nasal:-]`. The vowel a carries no value for `nasal` (the cell's own `cell` value does not touch that feature), so the environment does not match it and `Nata` keeps N, while `mata` has no parse. The positive control `mpa` shows the rule still fires before p. The premise is that `nasal` stays unspecified on a; the host's shared cell feature is a different feature.

Rows: hc.dll at reference f7103601, identical to closed fpc PR #35's rows from Machine 4d9b454d.

FieldWorks producibility: `LoadFeatureStruct` and `LoadNaturalClass` write a segment with an omitted feature; `LoadRewriteRule` writes the rule and its environment `[nasal:-]`. No fieldworks/ witness is claimed.

### Cell `minus-target`: from PR #35 (fpc#181), grammar `unspecified-feature-minus-target`

Synthetic obligatory consonant deletion. The rule prDel deletes a `[nasal:-]` segment with no environment. The vowel a carries no value for `nasal`, so it is not a target: `ata` surfaces as `aa` and `pa` as `a`, and the undeleted `ata` and `pa` have no parse.

Rows: hc.dll at reference f7103601, identical to closed fpc PR #35's rows from Machine 4d9b454d.

FieldWorks producibility: as for `minus-env` (`LoadFeatureStruct`, `LoadNaturalClass`, `LoadRewriteRule` with an empty environment).
