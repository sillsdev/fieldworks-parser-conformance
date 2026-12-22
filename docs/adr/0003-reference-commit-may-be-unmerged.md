# The reference commit may be an unmerged Machine commit

Status: accepted (owner, 2026-11-27)

## Context

The reference engine lives in sillsdev/machine. The fixes the suite depends on sit in open pull requests, so master alone cannot generate or verify the results. The current
reference commit, `ba6dfa106`, is the tip of machine #615, which is stacked on #500 and #556. Machine #506 showed analysis
order varies under parallelism and that #556 makes the multiset deterministic, so an older master would give unstable results.

## Decision

The reference commit may be an unmerged Machine commit, provided that:

- a tag in sillsdev/machine keeps it reachable, so force-pushes and branch deletion cannot orphan it;
- it is recorded in exactly one place in the suite, the `reference.commit` file;
- it is re-pointed to master within one wave of its PR merging.

## Consequences

- The suite is never blocked on Machine's review queue, and CI builds the engine at one commit (the `reference-engine` job).
- A single pin means a bump is one-line and reviewable; no result header names a different build.
- Risk: an unreachable commit invalidates every result at once, hence the tag requirement. A stale pin after merge
  is bounded to one wave by the re-point rule.
- At writing: `reference.commit` held `ba6dfa106` and CI builds it. It is the only recorded build: `PROVENANCE.md` and the per-test-case
  `# oracle-provenance:` headers are gone. The tag in sillsdev/machine and the "one wave" re-point are owner discipline, not
  checked by a script.

## Register of unmerged commits in the reference

| Reference | Tag | Carries | Moves back to master when |
|---|---|---|---|
| `f444ec0d40c3b9ffb457b1bbfaf2bc0461a0f59c` (2026-12-22) | `fpc-ref-f444ec0d` | master `2641af81`, plus what is still in open pull requests: the conformance runner (sillsdev/machine#615, #658, #659, #660), `hc-whynot allomorph-use` (#696) and one engine fix, a morpheme ID dropped when a zero-width rule wraps another (#500, an earlier version: its head since then also changes `SynthesisCompoundingRule.cs`, so taking all of it can move results). Also YamlDotNet 18.1.2 in place of 16.3.0, which has a security advisory that fails the build (fpc#243) | Machine merges those six and a master commit holds YamlDotNet 18.1.2 or later; re-point within one wave |

The tag reached this state in three steps: `fpc-ref-827990e3` (2026-12-15), `fpc-ref-14dbef92` (2026-12-21, which merged master `2641af81` and dropped one unused test assertion) and `fpc-ref-f444ec0d` (the YamlDotNet version only).

## Alternatives considered

- **Pin to master only.** Rejected: master lacks the fixes the suite depends on, and results would be unstable under parallelism.
- **Pin to a release.** Rejected: Machine releases lag the work and would hold the suite behind the same review queue.
- **Record the build per test case.** Rejected: several pins drift apart, and a re-point means editing many files and rehashing them.
