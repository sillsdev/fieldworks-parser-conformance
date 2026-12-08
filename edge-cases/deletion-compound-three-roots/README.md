# deletion-compound-three-roots

Compounds of three roots under the deletion star (sillsdev/machine#670). It is the cell `c3` of `deletion-cells-infix-compound` (two compounding rules, a deleting t before p or t at the junction), with the morpher block `MaxRoots: 3`, so a compound can be the head of another compound. Words run at the default setting and at DelReapps 1, 2 and 3 (each variant sets `MaxRoots: 3` too).

## Why its own grammar (admission ladder rung 4)

Cannot merge: `scripts/cellmerge.py` requires every cell of a grammar to share one `morpher` block, and this test case needs `MaxRoots: 3` where the cells of `deletion-cells-infix-compound` use the default. It is the smallest case of the cost the brief calls C7: three-root compounds multiply every junction run; it runs in about 4 s in all four settings on the stack below, so it needs no further split.

## Mutation evidence

Dropping the rule `delJ` from the stratum list (`phonologicalRules`) must change the detecting words and leave the control alone.

| Rules dropped | Words that change (any setting) | Words that do not |
|---|---|---|
| delJ | papapa, pa | kikeki |

## Cases by setting

Readings the reference gives versus the readings the grammar generates (`tools/generation-truth --max-roots 3`). "Missing" is a generated reading the reference does not find. `kikeki` has no t, so nothing deletes; the reference gives the one generated signature twice at DelReapps 0 (once per compounding rule), a count the rows pin as emitted, and no reading at DelReapps 1 to 3, where the grammar generates it.

| Word | Generated | Reference at DelReapps 0 | Missing at 0 / 1 / 2 / 3 |
|---|---|---|---|
| `papapa` | 57 | 26 | 49 / 7 / 28 / 28 |
| `pa` | 3 | 2 | 1 / 0 / 0 / 0 |
| `kikeki` | 1 | 2 | 0 / 0 / 0 / 0 |

## Oracle

Rows are observed from sillsdev/machine#670 head ac596464 merged onto e6b8651a, built with the conformance runner; the intended readings come from `tools/generation-truth` built against the same checkout.
