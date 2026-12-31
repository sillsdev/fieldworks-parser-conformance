# Changelog

All notable changes to the FieldWorks parser conformance contract are documented here.
This suite uses Semantic Versioning as defined in [ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md).

## [0.9.0] - Unreleased (SIL LangTech review draft)

### Added
- **`edge-cases/adhoc-prohibition-repeated-key/` (`fpc#363`, `sillsdev/machine#752`).** Added a 36-word test case covering directional `AllomorphCoOccurrenceRule` and `MorphemeCoOccurrenceRule` prohibitions when the key morpheme or allomorph repeats in one word (`((key + X) + key)`), with 7 `status.yaml` v2 `engine-deviation` rows recorded against HermitCrab `04b310d0`.

### Changed
- **Contract-first `words.yaml` ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)).** Every word in `words.yaml` now holds the contract answer directly rather than storing buggy C# HermitCrab output with `intended:` overrides in `status.yaml`. HermitCrab, PanGloss, XAmple, and future engines are peers graded against `words.yaml`.
- **`status.yaml` v2 (`engine-deviation`).** Migrated `status.yaml` from `version: 1` (`kind: reference-defect` + `intended:`) to `version: 2` (`kind: engine-deviation` + `engine: hermitcrab` + `actual:`). Updated `schema/status.schema.json`, `scripts/`, `PROTOCOL.md` §12, `AGENTS.md`, and `docs/README.md` to validate and report v2 rows.
- **Migrated existing defect rows.** Applied all 381 tracked `reference-defect` word rows across 33 test cases directly into `words.yaml` (preserving existing parse `rules:`, `gloss:`, and `exercises:`, adding 14 formerly `generated_no_parse` words, removing `blocked_by:` on 11 words that now parse, and lifting `exercises:` to word level on 21 words) and recorded HermitCrab's former output as `actual:` in `status.yaml` v2. Kept all 15 `pending-upstream` whole-case rows intact.
- **Updated `reference.commit`.** Advanced `reference.commit` to `04b310d0d337117c1e6f8ac4d94de63fb844dbc9`.
- **Linguistic decision tree (`docs/deciding.md`).** Replaced the HermitCrab-only checklist with a visible decision tree covering uncontested vs. contested words, neutral recorded decisions open to GitHub issue discussion, and tracked engine deviations.
- **SemVer policy ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)).** Defined pre-1.0 review status (`v0.9.0` toward `v1.0.0`), `MAJOR`/`MINOR`/`PATCH` bump criteria, and the rule that closing an engine deviation in `status.yaml` triggers no version bump.
