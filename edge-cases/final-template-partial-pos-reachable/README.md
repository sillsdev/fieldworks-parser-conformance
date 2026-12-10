# final-template-partial-pos-reachable

A final template with an ordinary suffix after it, and a partial suffix reachable only through a part-of-speech change. One grammar of two cells (fpc#177): each cell has its own segments, rules and words, kept apart by separate part-of-speech ids, natural classes, letters and ids (the `colliding` cell's ids end in `_colliding`).

## Cells

| Cell | What it pins | Letters |
|---|---|---|
| `reachable` | Final template `ti` (verbs), ordinary suffix `o` (verbs), partial suffix `u` (nominals) and a nominal-to-verb suffix `e`. `pomauetio` reaches `o` after the final template only because `u` ran first and made the word partial; the verb stem `kata` can never become nominal, so no `u` and no `o` after the final template. | unchanged |
| `colliding` | Two templates, one final and one not, take the same slot suffix. The non-final one lets `o` follow, so `o` after the suffix has one parse through it; the final template's path alone would not have it. The grammar still holds a partial rule, so the reference's whole-grammar rule applies. | `a`→`b`, `i`→`d`, `k`→`f`, `m`→`g`, `o`→`h`, `p`→`j`, `t`→`l`, `u`→`n` |

## What the reference does

With any partial rule in the language, HermitCrab does not refuse a final template followed by an ordinary suffix during analysis by default; it refuses during synthesis instead, where only a partial word may take an ordinary suffix after a final template. A partial rule in either cell turns that analysis check off for the whole grammar, so neither cell tests the other's absence. The reference keeps the check on despite partial rules only when `AlwaysEnforceFinalTemplates` is set, which is off by default. A word is partial once a partial rule has applied to it or when its root is partial, and a partial root takes no template at all. A final reading is the analysis result intersected with the synthesis result, so the refusal is visible only through which readings survive.

These rows therefore catch an analysis prune that is too aggressive: one that treats the part of speech as unable to reach a partial rule, or that lets a refused final-template path hide its non-final sibling, loses `pomauetio` or the `colliding` cell's `o`-after-suffix word. They do not show whether the reference's own analysis-side check is on or off, because every row would pass either way.

Words are invented. The expected rows are what C# HermitCrab returned on a `hc-conformance --propose` run at `reference.commit`, read against the rules.
