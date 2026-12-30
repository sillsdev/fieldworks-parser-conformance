# Stress test cases

These grammars are for timing and optimisation-parity work on the analysis pass. They are not conformance test cases: they live under `stress/edge-cases/` (outside `languages/` and `edge-cases/`), so the conformance manifest, coverage files, and default runner do not see them. Each `words.yaml` starts with `# kind: stress`. Live counts and witness status are generated in [docs/grammars.md](../docs/grammars.md#stress-grammars); `scripts/check_grammars_md.py` ensures this table lists every directory on disk.

All stress grammars follow the suite's FieldWorks-producibility rule ([docs/fieldworks-cannot-say.md](../docs/fieldworks-cannot-say.md), [PROTOCOL.md](../PROTOCOL.md) §10). Witnessed status is a parity check, not conformance coverage; `affix-edge-environments` records `patokomusolibasedino` as `resource-limit` (49 of 50 words verified under FieldWorks 9.3.10).

## Expected output and running them

Expected parses are parity baselines: an optimisation must return the exact same parses, measured in work steps rather than wall-clock time (`budget_ms` only guards against hangs). Original rows came from `sillsdev/machine` `master` (re-checked at `ba6dfa10`, plus `affix-edge-environments` and `inflection-class-allomorph-density` added 2026-12-09 from `reference.commit`).

Run them only on request. From a `sillsdev/machine` checkout that clones this suite into `conformance/`:

```
dotnet test tests/SIL.Machine.Morphology.HermitCrab.Tests --filter TestCategory=Stress
dotnet run --project src/SIL.Machine.Morphology.HermitCrab.Conformance -- --fixtures conformance/stress --include-pathological
```

The test case is `[Explicit]` and `[Category("Stress")]`, so plain `dotnet test` skips it. Consumers should enumerate `languages/` and `edge-cases/` (or skip `stress/`). `generated/stress-manifest.v2.json` hashes every stress `grammar.xml` and `words.yaml` separately from the conformance manifest (`python3 scripts/suite.py generate`).

## The test cases

"No parse" counts `expect_fail` words. Issue/PR numbers are in `sillsdev/machine` unless noted (`#10` is in this repo).

| Test case | What it exercises | Words (no parse) | Built for (sillsdev/machine) |
|---|---|---|---|
| `bantu-tam-templates` | 12 Bantu slot templates; required subject and TAM slots, optional object/extension/final-vowel (and plural in six) | 60 (12) | #575, #576 |
| `bantu-tam-templates-shared` | same 60 words and templates, three trailing slots shared across templates | 60 (12) | #575, #576 |
| `bantu-tam-fusion` | same 12 templates; 200 `fsub_*` vowel-initial fusion allomorphs copying the stem's first vowel around `i` | 65 (31) | #579 (on #576) |
| `truncating-slot-chain` | 5 slot templates whose suffix slots each delete the preceding vowel | 60 (12) | #580 (on #579) |
| `early-lexicon-agglutinative` | 25 morph rules, 1 vowel-harmony rule, 20 roots (omits `polundanasak`, which differed before #548) | 59 (40) | #572, #574 |
| `bantu-extension-chain` | 7 optional suffix slots of 5 homophonous suffixes, 52 `exclude` rules | 40 (0) | #602 |
| `bantu-extension-required-slot` | 5 unordered extension suffixes, verb/noun templates with required TAM/class prefixes | 50 (0) | #601 |
| `required-template-slot` | required TAM and noun-class prefixes over homophonous verb/noun roots | 51 (4) | #601 |
| `athabaskan-prefix-complex` | 6 optional prefix slots of 4-5 homophonous prefixes, 51 `exclude` rules, zero-width prefix | 40 (0) | #602 |
| `excluded-cooccurrence` | 6 optional prefix slots of 4 fillers, 12 `exclude` rules, zero-width filler | 44 (5) | #602 |
| `affix-edge-environments` | 4 prefix + 4 suffix rules (5 allomorphs each, 40 total) gated by near-side `RequiredEnvironments` | 50 (6) | #10 (fpc) |
| `allomorph-list-density` | 5 suffix rules (30 allomorphs) gated by stem-final context in the input pattern | 46 (6) | #560 |
| `inflection-class-allomorph-density` | 4 inflectional suffix slots (6 allomorphs each) gated by `inflClasses` over 16 roots (4 shared-class) | 51 (5) | #10 (fpc) |
| `prefix-class-density` | 4 prefix rules (20 allomorphs) gated by stem-initial segment in the input pattern | 48 (3) | #560 |
| `derivation-chain-homophone-roots` | 7 derivational suffixes over homophonous verb/noun roots before a required tense slot | 48 (0) | #601 |
| `stem-edge-gating-bantu-concord` | allomorphs gated by stem-edge segments in input pattern; no `RequiredEnvironments` | 40 (8) | allomorph gating |
| `stem-edge-gating-austronesian-nasal-prefix` | nasal-prefix allomorphs gated by stem-initial segment in input pattern; no `RequiredEnvironments` | 40 (8) | allomorph gating |
| `stem-edge-gating-zero-allomorphs` | zero allomorphs gated by rare segment classes; 2 prefix subrules (`subP1z`, `subP2z`) keep left `RequiredEnvironments` | 40 (1) | allomorph gating |

Issue history (2026-11-02): #576 and #579 merged; #575, #574, #580 and #560 open; #572 and #490 closed; #601 and #602 rejected/parked. Three `stem-edge-gating-*` cases were renamed from `env-*` (`wave-2026-12-09-3` in `docs/renames.tsv`). Former `mpr-bantu-concord` and `mpr-inflection-classes` were removed for using custom `append`-mode MPR groups `HCLoader` never emits (`inflection-class-allomorph-density` replaced the latter). `deep-derivation-trace` is excluded (measures trace memory, up to 864 parses per word).

## Adding or changing a stress test case

1. Confirm FieldWorks producibility (`HCLoader.cs` function per construct) and note whether a witness exists ([docs/fieldworks-cannot-say.md](../docs/fieldworks-cannot-say.md)).
2. Create `stress/edge-cases/<name>/grammar.xml` and `words.yaml` starting with `# kind: stress (timing and optimization parity fixture, not conformance; see stress/README.md)` and `budget_ms`. Stress cases take no `exercises`, `dead-rules-allowed.tsv`, or per-case `README.md`.
3. Take expected rows from three identical runs of the reference at `reference.commit`; never edit rows to accommodate an optimisation.
4. Add or update the row in the table above (word count, no-parse count, issue/PR number).
5. Run `python3 scripts/suite.py fix` (regenerates `docs/grammars.md`) and `python3 scripts/suite.py check`.
6. Notify consumers to bump `conformance.commit` ([land-a-conformance-change](../.claude/skills/land-a-conformance-change/SKILL.md)); `sillsdev/machine` discovers `stress/` directories automatically.
