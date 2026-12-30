# The consumer contract and test case identity

Status: accepted (owner, 2026-11-27)

## Context

Consumers pin commits of this repo. Planned merges and retirements change IDs, requiring stable naming and rename tracking.

## Decision

- Consumers pin commits; no compatibility guarantees beyond this contract.
- ID = directory path: stable, encodes no tier/status/exception state, never reused after retirement (restoring the same case is allowed).
- Merges/removals append to `docs/renames.tsv` (chains allowed). Fixed leading columns: `old_id`, `new_id` (or `retired`), `covered_by`, then trailing columns (`wave`).
- Settled waves take tag `wave-YYYY-MM-DD` (suffixes `-2`, `-3`, ... same day).

## Consequences

- Consumers update records mechanically via `renames.tsv` (`scripts/check_renames.py`); wave tags give stable pins.
- Exceptions ([ADR 0007](0007-exceptions-live-in-status-yaml.md)) never force renames. Directory names are permanent.

## Sources

- <https://github.com/tc39/test262/blob/main/CONTRIBUTING.md>
- <https://github.com/json-schema-org/JSON-Schema-Test-Suite/blob/main/README.md>
- <https://github.com/toml-lang/toml-test/blob/master/README.md>
