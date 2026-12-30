# Some rule shapes are declined, and a parser says so

Status: accepted (owner, 2026-12-24); amends [ADR 0009](0009-repo-commits-authored-files-only.md), [ADR 0011](0011-consumers-implement-the-intended-answer.md), [ADR 0012](0012-rulings-for-reference-defect-rows.md); decline routes added (owner, 2026-12-28)

## Context

HermitCrab can fail to undo multi-sound insertion or self-overlapping rules ([sillsdev/machine#739](https://github.com/sillsdev/machine/issues/739#issuecomment-8035407438), won't fix for now). Parsers diagnose these and suggest simpler equivalents.

## Decision

A **declined rule** is an active phonological rule (in an active stratum, with an active subrule) matching a shape below; new shapes are declined only via [How a shape gets declined](#how-a-shape-gets-declined). Sounds are segments or natural classes (with/without alpha variables); boundary markers are not sounds, and boundary-only inputs are non-empty. `HCLoader.LoadRewriteRule` emits no optional/repeated groups.

| Shape | Rule | Alternative |
|---|---|---|
| `insert-many` | empty input, 2+ output sounds | one insertion rule per sound (`0 > d / # _`, `0 > d / # _ d`) |
| `change-many-overlap` | 2+ to 2+ sounds, self-overlapping output (or input if `simultaneous`) | ordered one-sound rules (`b > p / _ b`, `b > p / p _`) |
| `merge-overlap` | `simultaneous`, 2+ sounds to 1, self-overlapping input (`aa > d`) | split per environment/alpha value, make iterative |

- **Self-overlap (rule-only):** for some shift `1 <= k < m`, every pair `o[i]`/`o[i+k]` (or input `i`/`i+k` when `simultaneous`) matches a common phoneme ([sillsdev/machine#727](https://github.com/sillsdev/machine/issues/727#issuecomment-8039296275), [sillsdev/machine#691](https://github.com/sillsdev/machine/issues/691#issuecomment-8039296845), [sillsdev/machine#742](https://github.com/sillsdev/machine/issues/742#issuecomment-8150231698)). A 14-project census (2026-12-28) found no `merge-overlap` rules.
- **Not declined:** 1-sound, 1-to-many, non-overlapping many-to-many (`ab > cd`, iterative `aa > db`), non-overlapping/iterative merges (`ai > e`, iterative `aa > d`), multi-deletions, metathesis, affixes.
- **`status.yaml`:** rows caused only by a declined shape put `Won't fix: <URL>` in `reason` (checked like ADR 0012's `Owner ruling:`; no new key). Consumers are not graded on `intended`.
- **Diagnostic & derived files:** `suite.py fix` writes committed `declined-rules.tsv` and `declined-shapes.tsv` (`suite.py check` enforces freshness). Consumers warn/error on exactly those rules, still load and parse, and emit: **This is not supported. Do this instead. If you need this feature, open an issue in fpc and say which rule is needed for which language.** plus `.github/ISSUE_TEMPLATE/declined-rule.yml` (`PROTOCOL.md` section 15).

## How a shape gets declined

When in doubt, do not decline. Grammar-visible feature combinations may be declined too (none yet; requires updating `PROTOCOL.md` section 15, `docs/consuming.md`, `scripts/declined.py`, `scripts/compare_declined.py`).

- **Synthetic only:** absent from real projects and published grammars; lead decides and notifies owner. If HermitCrab is right, allowed only if it slows real projects. Reopens for a real language.
- **Real, with a replacement:** fix impractical, replacement tested lossless, owner approves (not allowed if HermitCrab is right). `change-many-overlap` (North Sámi, [sillsdev/machine#727](https://github.com/sillsdev/machine/issues/727#issuecomment-8039296275)) predates this rule and stands.

### A right word with a declined shape

If HermitCrab gets a word right under a declined shape, add no `status.yaml` row; parser differences are consumer divergences ([ADR 0007](0007-exceptions-live-in-status-yaml.md)).

## Alternative for `merge-overlap`

Split per environment (same order) and alpha-variable value; make each iterative left-to-right (right-to-left if the right environment matches an input sound; try both if both sides match). Tested 2026-12-28 on HermitCrab `f444ec0d` (`DeletionReapplications` 0, environments of at most 1 sound a side): 1-environment rules with 2-3 input sounds (and alpha-split rules) parsed back in at least one direction; for 2-environment input-`aa` splits, all 192 rules parsed back in either rule order, and all 32 alpha-variable rules split both ways lost no readings; longer or 3+ environments remain untested.

## Consequences

- Non-overlapping many-to-many rules altered by a later rule can still lose readings unwarned (2026-12-24: 107/2022 HermitCrab, 50/2022 PanGloss; 0/2121 alone).
- HermitCrab emits no declined-rule diagnostic.
- `declined-rules.tsv` and `declined-shapes.tsv` are committed exceptions to [ADR 0009](0009-repo-commits-authored-files-only.md); new shapes extend `scripts/declined.py`'s `SHAPES` and this ADR.
