# class-deletion-reinsertion-strrep: provenance and regression rationale

Graduated from PanGloss staging into this suite.
The ordered words, statuses and complete analysis-signature multiplicities are preserved.
Grammar preparation adds missing external DTD declarations and, where needed, consistently
renames alpha-variable labels `a`/`b` to the DTD vocabulary `α`/`β`; variable IDs and references
are unchanged. Required word notes and explicit rule-trace annotations are supplied separately.

The original rationale below is historical. References to `STAGING.md` mean this preserved
rationale; claims that a then-current reference was unavailable or unfixed describe that earlier
revision, not current verification. PanGloss-specific assertions remain in PanGloss.

---

# class-deletion-reinsertion-strrep

**Classification: PARITY GUARD for a search-only change (HC-Rust parses were already correct)**

## What it tests

A deletion rule whose target is a segment natural class, `[p b] -> 0 / m _`, in a grammar with no
phonological feature system. Analysis re-inserts an optional node after every `m`. In C# that node
carries the class's feature structure, the union of its members' (`SegmentNaturalClass.cs`), and a
featureless segment's structure is its StrRep alone (`CharacterDefinitionTable.cs`), so root lookup
(`RootAllomorphTrie`, unification) can take `p` or `b` there, or skip it, and nothing else.

`amili`, `uma`, `amuma` and `umuma` need the node to stay optional, to admit both members, and
(`amuma`, `umuma`) to do so at two sites in one shape. `kili` and `umka` put `k` where the deleted
labial would sit. `ampili` and `amkuma` are negative controls.

## Results (hc-conformance self-check, 2026-10-21)

C# reference, the integrate-conformance-framework branch of sillsdev/machine: 1 passed, 0 failed, every signature
in words.yaml as recorded.

HC-Rust before divergence entry 103 already produced the same signatures: its re-inserted node had
no identity, so lookup also found `kili` and `umka`, which synthesis then rejected. The test case is
therefore green on both sides of that change. What it guards is the change itself: an identity
narrower than the class (one member, or a mandatory node) loses `AM+BILI`, `AM+PILI`, `UMPA`,
`AM+PUMA`, `AM+UMPA` or `UMBUMPA`. The extra lookups the old behaviour made are pinned by
`pg-parse` `a_reinserted_class_node_looks_up_only_class_members_on_a_featureless_grammar`, which
names this test case.

## Provenance

Reference of record: C# reference, `hc-conformance.dll --fixtures <root>` self-check (in-process
Morpher, memoization on) built from the integrate-conformance-framework branch, one run,
2026-10-21. Synthetic data only.

## PanGloss staging

PanGloss conformance replays status and complete parse-signature multisets; it does not compare the
optional rules annotations (recorded from the reference's trace).

Promotion status: upstream_candidate.
Upstream test case PR: not opened; candidate destination is machine/conformance/edge-cases/class-deletion-reinsertion-strrep/.

## Cells for sillsdev/machine#749

Each has its own segments, part of speech and ids; its insertion rules name only its own segments.

### Cell optional-stem

What it pins: HermitCrab drops a stem that is not a duplicate after it takes an affix off. The circumfix d- -d and the simultaneous insertion rule 0 > d / # _ de generate `ddeddd` from root `edd`. Two more simultaneous insertion rules (0 > e / d _ ddd #; 0 > d / edd _ #) do not apply in that derivation; analysis still undoes them, and without either one `ddeddd` parses. Undoing the rules leaves optional segments, and two ways of taking the circumfix off keep the same required ones. `RemoveDuplicates` compares only those, so it keeps one stem and loses `edd`. `ddeddd` is a reference-defect row in `status.yaml`.

Controls: `eddd` (the bare root), and root `edf`, bare (`edf`) and circumfixed (`ddedfd`).

Mutations, run on the reference (f444ec0d):

| Change | Words that move |
|---|---|
| remove `prInitial_optional-stem` | `ddedfd` loses its parse; an added probe `deddd` parses as CIRC+ROOT |
| remove `prMiddle_optional-stem` | `ddeddd` gets `intended` |
| remove `prFinal_optional-stem` | `ddeddd` gets `intended`; `eddd` loses its parse |
| scratch build with only the duplicate test changed | `ddeddd` gets `intended`; no other word |

### Cell required-segment

`ghgggg` (prefix g- on root `gg`, three insertion rules) parses on the reference (f444ec0d). It guards against a duplicate test that lets a required segment of the longer stem match an optional segment of the shorter: in a scratch build of f444ec0d with such a test, `ghgggg` has no parse (and `ddeddd` gets `intended`). `ghgg` is the bare root.

Admission: rung 3. The host is one stratum with no template, already needs `phonology`, and its deletion rule inserts only after its own `m`.

Producibility: `HCLoader.LoadCircumfixAffixProcessAllomorph` writes the circumfix (no environment: one stem part, then `d+`, the copy, `+d`), `HCLoader.LoadFormAffixProcessAllomorph` the prefix, and `HCLoader.LoadRewriteRule` each simultaneous insertion rule with its word-boundary context.
