# deletion-cells-template-single-trigger

At most one deleted trigger sound has to be restored between two affix-template slots (fpc#285, sillsdev/PanGloss#1556). All forms are invented.

## Admission (rung 4, grammar-wide)

This is cell A of `deletion-cells-template-triggers` without the suffix `wu`. The need is a whole grammar in which two deleted triggers can never meet in one place. In that grammar they can (`q` then `wu`), and a PanGloss speed filter then switches itself off for the whole grammar, so its words test the switch-off and never the filter. Adding `wu`, or cell B or C, here would do the same. Do not add them.

## Rules, template and roots

- Rules, in order: `a -> i / _ q`; `k -> p / _ w`; `q` and `w` delete.
- Two optional slots: GEN `q`, LOC `qta`, ILL `wa`, ESS `ti`; then PL `i`.
- Roots: `pa`, `pi`, `pak`, `tik`.

A deleted segment that analysis restored shows as `?` in a word's `signature`. `u` stays in the character table so that `pau`, `papu` and the like are no-parse words and not bad input.

## Expected results

Every row is what `tools/generation-truth` generates from the grammar. With `--roundtrip --del-reapps 0` the reference finds all 40 generated readings, and here that does not depend on any unrelated rule (compare the Interaction section of `deletion-cells-template-triggers`).

## Producibility

The shapes are those of `deletion-cells-template-triggers`. There is no witness. `xample-projector author` and `project` accept the grammar, and `verify-parity` refuses it: the engine of the installed FieldWorks (SIL.Machine 3.8.2.0) gives fewer analyses than `words.yaml` on six of the 30 words (`fieldworks-witness-refusals.tsv`).

| Word | `words.yaml` | FieldWorks engine |
|---|---|---|
| `pi`, `pii` | 3 | 2 |
| `pita`, `pitai` | 2 | 1 |
| `papa`, `tipa` | 1 | 0 |

The reference gives the `words.yaml` counts on the XML FieldWorks projected.
