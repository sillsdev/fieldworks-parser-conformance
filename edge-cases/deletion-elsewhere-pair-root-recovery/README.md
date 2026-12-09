# deletion-elsewhere-pair-root-recovery

The detector for sillsdev/machine#655 (analysis of deletion rules). It is kept as its own grammar after the fpc#154 review of folding it into `deletion-cells-cascade` as one more cell (next to `tra2`, trailing-star, which also deletes t twice).

## Detection (ADR 0008)

The word `i` is the root `iptt` after `prDelT` removes both t's and `prDelP` removes p. Run with the conformance runner, standalone fixture, at DelReapps 0:

| Build | Result for `i` |
|---|---|
| fpc reference (e6b8651a) | RIPTT found, passes |
| machine#670 stack (e6b8651a + machine#670 ac596464, 410c52f7) | RIPTT found, passes |
| #655 head f1284617 on d492d100 (the build that lost the reading) | no analysis, FAILS: `i: expected [RIPTT|i] got []` |

It is the only test case citing machine#655 (`fixture_value.py bugs`), so it cannot be retired.

## Why it is not a cell of `deletion-cells-cascade` (admission ladder rung 4, reason: interaction, and cost)

`scripts/cellmerge.py` rebuilt the cascade grammar with this fixture as a sixth cell `pai5` (letters a->d, i->k, p->m, t->n, ids suffixed `_pai5`, the cell feature extended by one symbol). The merged grammar fails the replay:

- `--propose` on the merged `deletion-cells-cascade` moves an existing result of another cell. At the default setting the word `åã` (cell `sta3`, star-metathesis; `expect_fail` in the committed rows because the reference misses the generated PADD at DelReapps 0) now gets `PADD_sta3|åã`. This is the cross-cell interaction the README of `deletion-cells-cascade` already names (a deletion rule of one cell changes another cell's result): a rule outside the cell changes a pinned row, so the cells are not disjoint and the replay does not hold.
- The merged fixture did not finish in 100 s (stopped; `--propose`, one fixture). The committed `deletion-cells-cascade` with its three variants runs inside the 47 s whole-suite replay, and it is already the costliest fixture at DelReapps 1 and 3, so a cell that adds two deletion rules is not free.

So the #655 detection could not be shown to survive in the merged grammar, which is the condition fpc#154 set. The standalone grammar is 36 lines and runs in about 0.6 s.
