# flex-null-affix-environments

Allomorph environments on null and overt affixes: what a required environment is matched against.

## Cells

The first cell keeps the words and letters the case had. The `boundary` and `spellings` cells have their own letters, part
of speech, root and suffixes, so no rule of one cell applies to another cell's words.

| Cell | What it pins | Letters |
|---|---|---|
| `null` (words without a tag) | a null prefix or suffix whose environment looks at the neighbouring affix | `z s a g t` |
| `boundary` | a required environment `_ m u` is met when a morpheme boundary typed in the word lies between `m` and `u` | `k i f m u` |
| `spellings` | a required environment `_ r` is met by either written representation of the phoneme, `r` or `rh` | `n o v r rh` |

FieldWorks writes these shapes: a suffix's required environment (`HCLoader.cs` 1626), one segment per phoneme with every
non-empty code as a representation (`HCLoader.cs` 2728-2748) and the phoneme set's boundary markers (2751-2759).

## Mutations

Grammar mutations, each run with `--propose` on the reference:

| Cell | Change | Words that flip | Controls that do not move |
|---|---|---|---|
| `boundary` | environment `_ m u` to `_ u m` | `kifmu`, `kifm+u` lose their parse | `kimu`, `kifm` |
| `boundary` | environment removed | `kifm` parses | `kifmu`, `kifm+u`, `kimu` |
| `spellings` | environment `_ r` to `_ m` | `novr`, `novrh` lose their parse | `norh`, `nov` |
| `spellings` | environment removed | `nov` parses | `novr`, `novrh`, `norh` |

Consumer mutations, planted in PanGloss's surface-environment witness (`pg-foma/src/env_witness.rs`, gate
`cascade_env_witness_gate`, sillsdev/PanGloss#839):

| Fault | Meaning | Word that notices |
|---|---|---|
| `NoBoundarySkip` | a typed boundary may not stand between the sounds of an environment | `kifm+u` |
| `LongestFormOnly` | only the longest representation of a segment is tried | `novr` |

Two further faults of that witness have no word here: `AttestedRowsOnly` (a segment only a rule makes is ignored) and
`NoEmptySpelling` (a sound with no spelling may not stand between two others). Only one shape is known to show them: a rule
inserts a sound whose features match no phoneme, and an environment reads it. The reference leaves such a sound out of the
surface form (`HermitCrabExtensions.cs` `ToRegexString`) but still matches the environment against it, so the word parses.
FieldWorks can write the rule. It is not pinned, because nobody has decided whether a word holding a sound no letter can
spell should parse; the grammar and its results are on fpc#238.

A rule-made sound that a letter does spell cannot show `AttestedRowsOnly`: the letter's own segment also matches the
environment's class.

That an environment reads a segment a rule changed is already pinned by `archiphoneme-environment-surface-input` (word
`mpa`), so no cell here repeats it.
