---
name: land-a-conformance-change
description: >-
  Use when a change touches expected parses across the suite, sillsdev/machine and PanGloss. Triggers: fixing a
  parser bug that changes expected parses; adding or changing a test case or words; pinning a bug with a test case;
  bumping `conformance.commit` in machine or PanGloss; landing stacked PRs across the suite, machine and
  PanGloss; "which order do these PRs land in"; a consumer fails rows the suite expects; a design checkpoint for a
  fixture family or matrix; a `status.yaml` row, an owner ruling or an engine deviation.
---

# Land a conformance change

This skill says which PRs a change needs, in what order, and what each repository's pin names at each step.
Mechanics live elsewhere; follow the links and do not restate them:

- Overview, checks: [AGENTS.md](../../../AGENTS.md). Producibility: [fieldworks-cannot-say.md](../../../docs/fieldworks-cannot-say.md). Layout & tools: [docs/README.md](../../../docs/README.md).
- Growth policy / extend-first ladder: [AGENTS.md](../../../AGENTS.md#extend-first-admission-ladder).
- Row format, signatures, the `batch` contract: [PROTOCOL.md](../../../PROTOCOL.md).
- The engine build behind the rows: the one commit in `reference.commit` (ADR 0003).
- Consumer contract, pinning, and `batch` format: [PROTOCOL.md](../../../PROTOCOL.md) and [docs/README.md](../../../docs/README.md).

Three repositories take part. Each pins another by commit:

| Repository | Holds | Pin it keeps |
|---|---|---|
| Suite (`sillsdev/fieldworks-parser-conformance`) | grammars, expected rows, manifests | none today |
| Machine (`sillsdev/machine`) | the reference engine (C# HermitCrab) and the runner `hc-conformance` | `conformance.commit`: a suite commit |
| PanGloss | the Rust engine, a port under test | `conformance.commit`: a suite commit |

The reference engine is machine's C# HermitCrab. A row is correct when the reference engine produces it and the
rules in the grammar explain it. Rows are never written from memory.

## Rules

- Never force-push without the owner's approval.
- Land in the order this page gives. A later PR names the earlier one in its body.
- One PR per repository per step.
- Every PR body says which other PRs it depends on and the landing order, with links.
- A pin is the full 40-character SHA of a commit on the suite's `main`. Machine and PanGloss CI fail a pin that is
  not an ancestor of the suite's `origin/main`. Never pin a branch commit, and never pin a squashed-away SHA.
- Do not edit `conformance/` inside machine or PanGloss. A suite change is a suite PR.
- Do not push, open a PR or tag unless the owner asked.

## 1. Classify the change

| Class | Test | Suite PR | Machine PR | PanGloss PR |
|---|---|---|---|---|
| (a) Suite only | The reference engine already produces the new or changed rows. | yes | pin bump | pin bump |
| (b) Reference-engine fix | The reference engine is wrong, and the fix changes expected rows. | yes, rows from the fixed engine | the fix, then the pin bump | pin bump, then port the fix or record a divergence |
| (c) PanGloss only | PanGloss differs from the reference and the reference is right. | only if no test case pins it | none | the fix, or a divergence-ledger entry |
| (d) Docs or tooling | No test case, grammar or row changes. | yes | pin bump only if a consumer needs it | pin bump only if a consumer needs it |

If you cannot tell, reproduce on the reference engine first (section 3).

## 2. Order of PRs and what each pin names

### (a) Suite only

| Step | PR | Suite `main` | Machine pin | PanGloss pin |
|---|---|---|---|---|
| 1 | Suite: test case or words, rows taken from the reference engine | S0 -> S1 on merge | S0 | S0 |
| 2 | Machine: bump pin to S1, CI green, merge | S1 | S1 | S0 |
| 3 | PanGloss: bump pin to S1. Fix or record the rows it fails. | S1 | S1 | S1 |

Run machine's runner on the suite branch before step 1 merges (section 4). Suite CI runs only the reference engine, not the fixed build.

### (b) Reference-engine fix

Today's order. The machine fix PR is based on machine `master`, or stacked on other machine PRs.

| Step | PR | Suite `main` | Machine pin | PanGloss pin |
|---|---|---|---|---|
| 1 | Machine fix PR (F) opened. It does not touch the pin. | S0 | S0 | S0 |
| 2 | Suite PR: expected rows captured by running machine's runner built from F's head against the suite branch (`HC_CONFORMANCE_SUITE` or `--fixtures`). Record F's head SHA in `reference.commit` when it is the new reference. | S0 | S0 | S0 |
| 3 | Suite PR lands. | S1 | S0 | S0 |
| 4 | F bumps `conformance.commit` to S1. Its CI passes. | S1 | S1 on F | S0 |
| 5 | F lands on machine `master`. Stacked machine PRs land base-first. | S1 | S1 | S0 |
| 6 | PanGloss bumps its pin to S1 and ports the fix, or records a divergence (class (c) steps). | S1 | S1 | S1 |

Stacked machine PRs:

- Land the base PR first, then rebase the next onto `master`, then land it.
- A machine PR must not bump the pin past rows its base does not yet satisfy. If PR B is stacked on PR A and
  S1 holds rows only A's fix produces, bump the pin in A, not in B. A bump in B alone fails B's CI until A lands.
- Capture each suite row set from the head that carries the fix for it. If rows need two machine PRs together,
  name both heads in the provenance header and say so in the suite PR.
- Every machine PR in a stack states its base and the landing order in its body.

**Hazard.** Between step 3 and step 5 the suite's `main` holds rows that machine `master` fails. Any other
consumer that bumps its pin to S1 or later fails those rows. Before step 3, tell the other consumers' owners not to
bump. Keep steps 3 to 5 as short as review allows. If F is slow, hold the suite PR in draft until F is approved.

Step 4 is why the order is suite first: machine's CI needs S1 to exist on the suite's `main`.

#### What CI and `reference.commit` do now

`reference.commit` names the machine commit the rows come from (it may be an unmerged PR stack, ADR 0003). The
`reference-engine` job in `.github/workflows/checks.yml` builds `hc-conformance` at it and runs the self-check, the
stress self-check and `--check-manifest` against every suite PR, so a row the reference rejects cannot land. It
also runs Machine's gate tests (section 4). A word where HermitCrab departs from the contract in `words.yaml` or an unmerged fix is a `status.yaml` v2 row of
`kind: engine-deviation` (`engine: hermitcrab`, with `actual:`) or `pending-upstream` (ADR 0001, 0007, 0011, 0016); the runner reports a satisfied row.
When the upstream fix merges, a follow-up suite PR re-points `reference.commit` to a build that has it and retires the row
(the rows' `ref` shows `closed` in `python3 scripts/suite.py status` until then).

### (c) PanGloss-only difference

1. Reproduce on the reference engine (section 3). The reference is right.
2. If no test case pins the behaviour, add one by class (a) first. The test case is what shows PanGloss differs.
3. In PanGloss, fix the defect, or write a divergence-ledger entry (`docs/divergences/`) when the difference is
   planned to stay. Keep the waiver list in step with the ledger.
4. Open a machine issue only if the evidence also implicates the reference engine.

### (d) Docs or tooling

Suite PR only. Run the checks in section 4. Bump a consumer's pin only when it needs the change, for example a
fixed checker. A change that moves a manifest hash (anything in `generated/`) is not class (d).

## 3. A bug found by a consumer

1. Reproduce on the reference engine: run machine's runner or `batch` ([PROTOCOL.md](../../../PROTOCOL.md)) on the
   same grammar and words. Name the machine commit.
2. Decide who is wrong.

| Finding | Class | Action |
|---|---|---|
| Reference produces the suite's row; the consumer differs | (c), or a consumer-only bug | Fix the consumer. |
| Reference differs from the suite's row, and the reference is wrong | (b) | Machine fix PR, then the order in 2(b). |
| Reference differs from the suite's row, and the row is wrong | (a) | Suite PR with regenerated rows, citing the reference build. |
| Reference and suite agree, and both are wrong | (b) | Prove it by forward synthesis. Pin the right answer in a test case and open a machine issue. |

3. A reference that is wrong needs proof: a hand-traced forward synthesis that builds the surface form. Write the
   trace in the test case comment, say in the word `note` which rows are recorded and which are derived, and
   link the machine issue. Without a fix PR the test case is an unexplained failure.
4. Pin the bug with a test case whenever one is missing ([AGENTS.md](../../../AGENTS.md#extend-first-admission-ladder)): add a word first,
   then extend a grammar, then add an edge case. A test case that has never failed has proved nothing; show it failing
   on the unfixed engine.

## 4. Checks before each PR

Suite PR, from `<suite clone>`: run the commands in [AGENTS.md](../../../AGENTS.md) "Before you push" (the venv recipe, the
unit tests, `suite.py check`, `parity-check.py`). That section is the one source; this page does not copy the list.

Then run machine's runner against the suite branch, from `<machine clone>` with `<hc>` meaning
`dotnet run --project src/SIL.Machine.Morphology.HermitCrab.Conformance -c Release --`:

```
<hc> --fixtures <suite clone> --include-pathological
<hc> --fixtures <suite clone>/stress --include-pathological
<hc> --fixtures <suite clone> --check-manifest
HC_CONFORMANCE_SUITE=<suite clone> dotnet test tests/SIL.Machine.Morphology.HermitCrab.Tests -c Release --filter "FullyQualifiedName~Conformance|FullyQualifiedName~FieldWorksProducibleShape|FullyQualifiedName~StatusYaml"
```

- Build the runner and run the gate tests from the machine commit named in `reference.commit` (detached), the tree the
  `reference-engine` job builds (101 tests at the reference, all passing; do not land on a failure). CI runs 100: it leaves
  out `EveryConformanceFixturePassesSelfCheck`, which repeats the runner's own pass over the suite.
  Build each `reference.commit` once, in one checkout, and use it for every task and review (`HC_CONFORMANCE_SUITE` names
  the suite to check). CI caches its build the same way.
  Do not use a machine pull request head: they lag the loader changes the fixtures need. These tests check shape
  producibility, `exercises:` labels, `blocked_by` rule ids and rule attribution, none of which the scripts see, and the pin
  in `conformance.commit` hides a failure until someone bumps it. A failure that is the test's expectation going stale, not
  your data, is fixed in the machine pull request that owns the test, and you say so.
  Also run each consuming engine's self-check you can reach (for sillsdev/machine, `--fixtures` on this clone with
  `--include-pathological`, and on `stress/`; its `conformance/` is a clone at its own pinned commit, so it does not see
  your change). CI builds the engine at `reference.commit` and runs its self-check, the stress self-check and
  `--check-manifest` against your branch; a test case that waits on an unmerged engine fix gets a `pending-upstream` row in
  `status.yaml`. For a row from a fix PR, record that PR's
  head in `reference.commit` and name the stack (building-grammars section 4, "Which SHA a row records").
- `--propose` prints the `words.yaml` patch for each mismatch and writes nothing. Read every row against the rules.
- `HC_CONFORMANCE_SUITE` skips machine's pin check. That is intended for trying a suite branch. It also means a
  green local run says nothing about whether the pin is on the suite's `main`.
- The `reference-engine` job runs the runner and the gate tests. Run the gate tests locally too before a test case change
  lands.

Machine PR that bumps the pin ([machine runner README](https://github.com/sillsdev/machine/blob/master/src/SIL.Machine.Morphology.HermitCrab.Conformance/README.md)):

1. Put the 40-character SHA of the suite commit on the one line of `conformance.commit`.
2. Build once so `conformance/` moves to it. Check that `cat conformance.commit` and `git -C conformance rev-parse HEAD`
   match.
3. Run the commands in that README's "Before you push". CI also checks the pin is on the suite's `main`.
4. Commit with a message that says what is now true, such as "Run the conformance suite at `<short sha>`, which adds
   the `<name>` test case".

PanGloss pin bump: put the SHA in `conformance.commit`, run its conformance gate (`rust/tools/conformance.ps1`
fetches the suite at the pin; `rust/tools/run-conformance.sh` runs it), then act on each failing row: fix, or record a
divergence. A staged copy of a test case that is now in the suite is deleted in the same commit as the bump.

## 5. Releases

After a test case change lands on the suite's `main`:

1. Tag the next patch version (`v0.1.x`) on the merge commit. List tags first (`git tag`) and take the next number.
2. Write release notes: test cases added, changed or removed; the machine commit the rows were recorded on; which
   consumers must bump.
3. Consumers may pin a tag's commit. A pin is still the commit SHA, and it must be on `main`.
4. Do not tag a commit whose test cases machine's runner rejects. Run the section 4 commands on the tagged commit.

Tagging is a push. Do it only when the owner asks.

## 6. PR body checklist

- Class (a) to (d), and the PRs it depends on, in landing order, with links.
- Which engine and which commit produced each changed row; whether a FieldWorks witness backs the claim
  ([fieldworks-cannot-say.md](../../../docs/fieldworks-cannot-say.md)).
- Checks run, with the result of each. Name any check you skipped.
- No workflow lines in the body ("Next: sonnet-reviewer"), and `Closes #N` only when every item of #N is done.
- For class (b): the hazard window and who was told not to bump.
- The line "Do not merge before `<PR>`" when the order matters.

## Stop and ask the owner

- A pin would point at a commit that is not on the suite's `main`.
- A rebase or force-push of a PR that other PRs depend on.
- A row that the reference engine produces and you cannot explain.
- Two machine PRs in a stack disagree about which rows they satisfy.
