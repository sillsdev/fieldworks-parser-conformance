# Incremental phonology: phonemes without a feature do not fail rules naming it

Status: accepted (owner, 2026-12-29); amends [ADR 0011](0011-consumers-implement-the-intended-answer.md) and [ADR 0012](0012-rulings-for-reference-defect-rows.md)

## Context

XAmple grammars have no phonology, so linguists migrating from XAmple add phonological features incrementally. HermitCrab
demands complete phonological feature matrices and fails rules or environments naming a feature on phonemes that omit
that feature (subsumption matching). PanGloss accepts incomplete phonology, so a phoneme that does not specify a feature
does not fail a rule or environment naming it.

On 2026-12-29 the owner ruled on `sillsdev/machine#751`
([comment 8205886578](https://github.com/sillsdev/machine/issues/751#issuecomment-8205886578)):

> XAmple grammars don't have phonology. We can incrementally add phonology and PanGloss will accept it, even if it is not
> complete. XAmple ignored phonology and HermitCrab demands complete phonology. That should be in the fpc...

`sillsdev/machine#751` was closed as not planned: Machine will not implement incremental phonology.

## Decision

- In `fpc`, a phoneme that has not been given a feature does not fail a rule or environment naming that feature.
- Words where the C# reference differs under its complete-matrix requirement are recorded as `reference-defect` rows in
  `status.yaml` citing `sillsdev/machine#751`, with `Owner ruling:` pointing to the comment above
  ([ADR 0012](0012-rulings-for-reference-defect-rows.md)) and PanGloss's parse as `intended`
  ([ADR 0011](0011-consumers-implement-the-intended-answer.md)).
- Expected results in `words.yaml` still come only from the C# reference
  ([ADR 0002](0002-reference-is-the-only-source-of-expected-results.md)).
- The rows are **not** marked `Won't fix:` ([ADR 0014](0014-declined-rules.md)): consumers other than the reference
  are still graded on `intended`.
- When the owner closes a `reference-defect` (`affects: engine`) GitHub issue as `NOT_PLANNED` ("won't implement") with
  a valid `Owner ruling:`, the row stays in the suite permanently rather than being dropped (distinct from upstream
  maintainers rejecting a ruling under [ADR 0012](0012-rulings-for-reference-defect-rows.md), where the row is dropped,
  and amending [ADR 0011](0011-consumers-implement-the-intended-answer.md), whose rows otherwise track an eventual
  Machine fix). `scripts/upstream.py` keeps such rows in `pending` under `suite.py status --strict`.

## Consequences

- Consumers implementing incremental phonology pass on the 14 affected words across
  `edge-cases/partial-inherited-output-target` (cells `minus-env` and `minus-target`: `Hdvd`, `ndvd`, `ww`, `w`) and
  `edge-cases/simultaneous-partial-segment-focus` (`kantk`, `kan`, `knt`, `kkk`, `kkknk`, `kknkk`, `kkkkk`, `kaktk`,
  `kak`, `kkt`).
- Because `sillsdev/machine#751` is closed as `NOT_PLANNED` by owner decision, these `reference-defect` rows stay open
  permanently as the suite's record of the intended behavior (distinct from upstream maintainers disagreeing with a
  ruling under ADR 0012, where the row is dropped). `CLOSED` issues with `stateReason: COMPLETED` or without a valid
  `Owner ruling:` still report `issue-closed` under `--strict`.
- `kknkk` and `kkkkk` in `edge-cases/simultaneous-partial-segment-focus` also involve overlapping two-token simultaneous
  focus at the unset phoneme (`PanGloss#1544`, `sillsdev/machine#727`); their rows record PanGloss's parse under the
  `#751` ruling.

## Alternatives considered

- **Strict HermitCrab complete-matrix requirement.** Rejected: blocks incremental addition of phonology when migrating
  XAmple grammars that carry no phonology.
- **Mark the rows `Won't fix:` (ADR 0014).** Rejected: `Won't fix:` exempts consumers from grading on `intended`,
  whereas the owner ruled that incremental phonology is the intended behavior recorded in `fpc`.
- **Keep the difference only in PanGloss's divergence table.** Rejected: intended migration behavior belongs in the
  shared suite rather than as a consumer-only divergence (ADR 0011).
