# Contract-first words.yaml and tracked engine deviations

Status: draft (v0.9.0 — prepared for SIL LangTech review); amends [ADR 0002](0002-reference-is-the-only-source-of-expected-results.md), [ADR 0007](0007-exceptions-live-in-status-yaml.md), [ADR 0011](0011-consumers-implement-the-intended-answer.md), and [ADR 0012](0012-rulings-for-reference-defect-rows.md)

## Context

Previously, `words.yaml` stored C# HermitCrab output while `status.yaml` carried `intended:` overrides for known defects. That inverted the contract: readers saw buggy engine output in the main word list, and HermitCrab appeared to be the sole oracle rather than one engine implementing FieldWorks parsing.

## Decision

- **One true list.** `words.yaml` always holds the contract answer: what a linguist and a FieldWorks parser should produce. Engines (HermitCrab, PanGloss, XAmple, and future parsers) are peers tested against `words.yaml`; HermitCrab is no longer the sole oracle.
- **Engine deviations.** HermitCrab's current departures from `words.yaml` live in `status.yaml` (`version: 2`, `kind: engine-deviation`, `engine: hermitcrab`, `actual:`), so CI still runs `hc-conformance` against HermitCrab's current behavior and flags `XPASS` when Machine fixes a bug. Other consumers (such as PanGloss) keep their own temporary deviations in their own repository (preserving [ADR 0007](0007-exceptions-live-in-status-yaml.md)).
- **Uncontested vs. contested words.** When HermitCrab and PanGloss agree on a new word, that agreed answer goes into `words.yaml`. Whenever they disagree, a recorded decision settles the contract answer in `words.yaml` and the disagreeing engine gets a tracked deviation.
- **Governance and review.** The suite is currently at `v0.9.0`, a pre-1.0 draft prepared for SIL LangTech review by linguists and computational linguists. Decisions are recorded in neutral/passive voice ("decided", "currently specified") and remain open to disagreement via GitHub issues. Upstream engine issues (such as in `sillsdev/machine`) are filed as defects inviting discussion, never as unilateral decisions.
- **Versioning (SemVer).** Starting at `v0.9.0` (pre-1.0 review draft) toward `v1.0.0`:
  - `MAJOR` (`2.0.0`): breaking change to `PROTOCOL.md`, the `words.yaml` or `status.yaml` schema, or parser scope (for example, cross-word parsing).
  - `MINOR` (`1.X.0`): new behavioral requirements, capabilities, performance bars, or contested corner cases decided differently.
  - `PATCH` (`1.X.Y`): clarifying edge-case or regression tests for existing rules, test-case bug fixes, docs, witnesses, or tooling.
  - Closing an engine deviation in `status.yaml` triggers **no** version bump, because the contract did not change.
  - Engines claim conformance to a `MINOR` line (for example, `1.0`, tested against the latest `1.0.x`).

## Consequences

- Each word in `words.yaml` states one authoritative answer, without requiring readers to reconcile `intended:` overrides in `status.yaml`.
- `hc-conformance` keeps passing on tracked HermitCrab deviations via `actual:` and flags `XPASS` when an upstream fix lands.
- Migration of `words.yaml`, `status.yaml`, and `scripts/` to `version: 2` and `kind: engine-deviation` was completed in commit `2ce1ab1` within this same release (`v0.9.0`).
