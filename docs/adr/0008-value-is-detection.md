# A test case is valued by what it detects

Status: accepted (owner, 2026-11-27)

## Context

Merging across 263 cases needs a uniqueness rule; coverage-only culling drops bug detectors sharing a code path.

## Decision

A case earns its keep by:

1. **Bugs** (open/fixed): never remove a bug's last detector.
2. **Behaviour labels** (31 constructs in `constructs.txt`; children in `labels.tsv`): never remove a label's last word; add labels only for new behaviour.
3. **Language profiles** (`languages/*`): retire only by owner decision.
4. **Unique C# code paths**: nominate only; removal needs a written incidental-path reason.

Multi-behaviour grammars are allowed if every word carries `exercises` labels; merges keep all labels.

## Consequences

- Removal candidates must have all bugs and labels covered elsewhere (respecting items 3-4).
- `suite.py check` validates `exercises` labels; `suite.py labels` prints coverage (`PROTOCOL.md` section 14).

## Sources

- <https://lcamtuf.coredump.cx/afl/technical_details.txt>
- <https://llvm.org/docs/LibFuzzer.html>
- <https://www.cse.chalmers.se/~feldt/advice/yoo_2010_regression_testing_survey.pdf>
