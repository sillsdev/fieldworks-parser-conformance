# Exceptions live in one status.yaml

Status: accepted (owner, 2026-11-27); amends [ADR 0001](0001-aspirational-upstream-fixtures.md); amended by [ADR 0011](0011-consumers-implement-the-intended-answer.md)

## Context

Per-case `upstream` blocks and prose notes scattered departures across `words.yaml` and rehashed test cases on link updates.

## Decision

- All exceptions live in root `status.yaml` (`schema/status.schema.json`), keyed by case (plus word if per-word), with `ref`, `kind` (`reference-defect` or `pending-upstream`), and `reason`.
- Applies only to `languages/` and `edge-cases/`. Stress words match the reference; defects become edge cases.
- Consumer-only divergences stay in consumer repos.
- Amends [ADR 0001](0001-aspirational-upstream-fixtures.md): replaces `words.yaml`'s `upstream` field.

## Consequences

- One resolver (`scripts/exceptions.py`, `suite.py status`); re-pointing never rehashes cases.
- Closing deletes the row when the C# gate turns red ([ADR 0002](0002-reference-is-the-only-source-of-expected-results.md)).

## Sources

- <https://web-platform-tests.org/tools/wptrunner/docs/expectation.html>
- <https://chromium.googlesource.com/v8/v8.git/+/master/test/test262/test262.status>
- <https://github.com/apache/poi/blob/trunk/test-data/poi-integration-exceptions.csv>
