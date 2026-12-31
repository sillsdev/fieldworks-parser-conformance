# Incremental phonology: phonemes without a feature do not fail rules naming it

Status: accepted (owner, 2026-12-29); amends [ADR 0011](0011-consumers-implement-the-intended-answer.md) and [ADR 0012](0012-rulings-for-reference-defect-rows.md)

## Context

XAmple migrations add phonology incrementally. HermitCrab requires complete feature matrices and fails phonological rewrite-rule targets/environments naming unset features; PanGloss accepts incomplete phonology in phonological rewrite rules.

On 2026-12-29 the owner ruled on `sillsdev/machine#751` ([comment 8205886578](https://github.com/sillsdev/machine/issues/751#issuecomment-8205886578)) to record PanGloss's behavior in `fpc` and closed `#751` as `NOT_PLANNED`.

## Decision

- A phoneme without a feature does not fail a phonological rewrite rule target or environment naming that feature. Allomorph environments (`<RequiredEnvironments>` / `<ExcludedEnvironments>`) are not covered by this ruling and continue to follow standard HermitCrab subsumption.
- Diverging words keep C# output in `words.yaml` ([ADR 0002](0002-reference-is-the-only-source-of-expected-results.md)) with `reference-defect` rows citing `sillsdev/machine#751`, `Owner ruling:` to comment 8205886578 ([ADR 0012](0012-rulings-for-reference-defect-rows.md)), and PanGloss's parse as `intended` ([ADR 0011](0011-consumers-implement-the-intended-answer.md)).
- Rows are **not** marked `Won't fix:` ([ADR 0014](0014-declined-rules.md)): consumers are graded on `intended`.
- `reference-defect` (`affects: engine`) issues closed `NOT_PLANNED` with a valid `Owner ruling:` stay open permanently (amending ADR 0011/0012); `scripts/upstream.py` keeps them `pending` under `suite.py status --strict`.

## Consequences

- Covers 14 words across `edge-cases/partial-inherited-output-target` (cells `minus-env` and `minus-target`: `Hdvd`, `ndvd`, `ww`, `w`) and `edge-cases/simultaneous-partial-segment-focus` (`kantk`, `kan`, `knt`, `kkk`, `kkknk`, `kknkk`, `kkkkk`, `kaktk`, `kak`, `kkt`). `kknkk` and `kkkkk` also touch overlapping two-token focus (`PanGloss#1544`, `sillsdev/machine#727`).
- `CLOSED` issues marked `COMPLETED` or lacking a valid `Owner ruling:` still report `issue-closed` under `--strict`.
