# The reference commit may be an unmerged Machine commit

Status: accepted (owner, 2026-11-27)

## Context

Required fixes sit in open `sillsdev/machine` PRs (earlier pin `ba6dfa106` sat on #615, #500, #556; #506 showed nondeterminism fixed by #556).

## Decision

`reference.commit` may name an unmerged Machine commit when:

- a `sillsdev/machine` tag keeps it reachable;
- `reference.commit` is the only file recording it;
- it re-points to `master` within one wave of merge.

## Consequences

- Avoids blocking on Machine's review queue; CI builds one pin (`reference-engine`). Tagging and re-pointing are owner discipline.

## Register of unmerged commits

| Reference | Tag | Carries | Moves back when |
|---|---|---|---|
| `f444ec0d40c3b9ffb457b1bbfaf2bc0461a0f59c` (2026-12-22) | `fpc-ref-f444ec0d` | master `2641af81` + runner (#615, #658, #659, #660), `hc-whynot allomorph-use` (#696), earlier #500 fix (head alters `SynthesisCompoundingRule.cs`), YamlDotNet 18.1.2 (replaces 16.3.0, fpc#243) | All six merge and master has YamlDotNet 18.1.2+ |

Progression: `fpc-ref-827990e3` (2026-12-15), `fpc-ref-14dbef92` (2026-12-21, merged `2641af81`), `fpc-ref-f444ec0d` (YamlDotNet only). `PROVENANCE.md` and per-case `# oracle-provenance:` headers are retired.
