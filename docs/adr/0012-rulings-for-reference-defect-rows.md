# A reference-defect row that chooses between defensible behaviours cites a ruling

Status: accepted (owner, 2026-12-07); amends [ADR 0011](0011-consumers-implement-the-intended-answer.md); amended by [ADR 0014](0014-declined-rules.md) (`Won't fix:`) and [ADR 0015](0015-incremental-phonology-unset-features.md) (`NOT_PLANNED` owner-ruled rows stay open)

## Context

Under [ADR 0011](0011-consumers-implement-the-intended-answer.md), `intended` steers consumers. Choice rows between defensible behaviors (e.g., `sillsdev/machine#630`) needed visible owner provenance, unlike plain defects.

## Decision

- Choice rows require an owner comment posted on the upstream issue before landing; plain defect rows do not.
- Cite it in `reason` as `Owner ruling: <URL>` (`https://github.com/<owner>/<repo>/issues/<N>#issuecomment-<digits>`, matching `ref`). No new YAML key (`StatusYaml.cs` `RowKeys` rejects unknown keys).
- `suite.py check` checks format, `ref` match, and `kind: reference-defect` with `intended`. LAND review verifies choice rows carry rulings.
- If upstream maintainers reject a ruling, drop the row; remaining differences move to consumer repos ([ADR 0007](0007-exceptions-live-in-status-yaml.md)).
- All `sillsdev/machine#630` rows cite https://github.com/sillsdev/machine/issues/630#issuecomment-7413395603 (including the circumfix word of `infix-split-root-allomorph-environment`).

## Consequences

- Consumers can separate policy choices from plain bug fixes. Checks do not fetch comment existence or content.
