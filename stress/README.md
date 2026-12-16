# Stress test cases

These 18 grammars are for timing and optimization work on the analysis pass. They are not conformance
test cases: they live under `stress/`, outside `edge-cases/` and `languages/`, so the conformance manifest,
the coverage files and a runner pointed at the suite root do not see them. Each `words.yaml` starts with
`# kind: stress`. [docs/grammars.md](../docs/grammars.md#stress-grammars) lists them too, and
`scripts/check_grammars_md.py` fails when either list loses one.

## The rule, and what "producible" means here

The stress test cases follow the one rule of the suite: only what a real FieldWorks project can produce (see the
[section on what the XML can say but FieldWorks cannot](../docs/fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it)).
"Producible" means a real FieldWorks project round-trips to the grammar: a project built in FieldWorks, put
through `HCLoader.cs`, yields the test case's `grammar.xml`.

All 18 test cases are claims read from the loader, except `affix-edge-environments`, `athabaskan-prefix-complex`, `bantu-extension-chain`, `bantu-extension-required-slot`, `derivation-chain-homophone-roots`, `early-lexicon-agglutinative`, `excluded-cooccurrence`, `prefix-class-density`, `required-template-slot`, `stem-edge-gating-austronesian-nasal-prefix`, `stem-edge-gating-bantu-concord` and `stem-edge-gating-zero-allomorphs`, which carry witnesses.
**12 of 18 stress test cases carry a FieldWorks witness** (a `fieldworks/` directory,
[PROTOCOL.md](../PROTOCOL.md) section 10), so those twelve are certified, except that `affix-edge-environments` is 49 of 50 words verified with 1 resource-limit (each witness was authored, projected back and checked by
`xample-projector verify-parity`); the other 6 are not. Issue [#1](https://github.com/sillsdev/fieldworks-parser-conformance/issues/1) tracks
generating witnesses for the rest. `scripts/check_grammars_md.py` recounts the witnesses on disk and fails if
this sentence disagrees; `scripts/check_fwdata.py` checks the shape of any stress witness that is added.

## What the expected output means

Expected output is a parity check, not a conformance claim. The original parses came from sillsdev/machine
`master` (three identical runs were required). The FLEx-style null-affix rows of five test cases
(`athabaskan-prefix-complex`, `excluded-cooccurrence` and the three `env-` test cases) were regenerated against
the engine of sillsdev/machine#480 and reviewed against the grammars. An optimization must return the same parses. The measure of a
change is the number of work steps, not wall-clock time; each `budget_ms` is only a guard against a hang.
The `master` commit and the #480 build were not recorded and could not be recovered, so the baseline is the one
named here: all 16 test cases pass at sillsdev/machine
`ba6dfa10`, in three identical runs, with no row changed. There were 18 test cases at the import; `mpr-bantu-concord`
and `mpr-inflection-classes` were removed (below), which left 16; `affix-edge-environments` and `inflection-class-allomorph-density` were added on 2026-12-09, with their rows taken from the reference at `reference.commit` (three identical runs).

## Running them

Run them only on request. This repository contains no engine, so nothing here runs them. A consumer that
clones the suite into `conformance/`, as sillsdev/machine does (see [docs/consuming.md](../docs/consuming.md)), reaches them at
`conformance/stress`. In such a checkout, with sillsdev/machine's `StressFixtureParityTests` present:

```
dotnet test tests/SIL.Machine.Morphology.HermitCrab.Tests --filter TestCategory=Stress
dotnet run --project src/SIL.Machine.Morphology.HermitCrab.Conformance -- --fixtures conformance/stress --include-pathological
```

These are machine's commands, not this repository's; the paths are the consumer's. The stress grammars sit beside
`edge-cases/`, not inside it, so that a consumer's coverage gate, ledgers and manifest code need not learn to skip
them. A consumer that scans the mount recursively for `grammar.xml` would still find them; it should enumerate
`languages/` and `edge-cases/`, or skip `stress/`. The test test case is
`[Explicit]` and `[Category("Stress")]`, so a plain `dotnet test` skips it. `generated/stress-manifest.v2.json`
records the path and SHA-256 of each test case's `grammar.xml` and `words.yaml`, so a consumer can detect a changed
stress test case the way it detects a changed conformance test case. It is separate from, and does not change, the
conformance manifest (`python3 scripts/suite.py generate`).

## The test cases

The numbers in the last column are sillsdev/machine issues and pull requests, which hold the optimization each
test case was built for. "No parse" counts the words whose expected result is `expect_fail`.

| Test case | What it exercises | Words (no parse) | Built for (sillsdev/machine) |
|---|---|---|---|
| `bantu-tam-templates` | 12 Bantu slot templates; the subject and TAM slots are required in each, the object, extension and final-vowel slots (and a plural slot in six templates) are optional | 60 (12) | #575, #576 (required-slot look-ahead) |
| `bantu-tam-templates-shared` | the same 60 words and templates, with the three trailing slots shared across templates | 60 (12) | #575, #576 (required-slot look-ahead) |
| `bantu-tam-fusion` | the same 12 templates, but each object and subject rule has a plain allomorph for a consonant-initial stem and an `fsub_*` allomorph (200 in all) for a vowel-initial stem, which writes the stem's first vowel on both sides of an inserted `i` (e.g. `saiarewab`): not real vowel fusion, but it copies an unbounded run the way Mbugwe's fusion allomorphs do (synthetic, not a real language) | 65 (31) | #579 (look-ahead through slots whose unmatched parts are unbounded runs), stacked on #576 |
| `truncating-slot-chain` | 5 slot templates (subject, TAM and extension required, three more optional) whose suffix slots each delete the vowel before them, so a required slot is always missing a segment a later slot restores (synthetic) | 60 (12) | #580 (supply-set look-ahead for slots that write back deleted segments), stacked on #579 |
| `early-lexicon-agglutinative` | 25 morphological rules and one vowel-harmony rule over 20 roots; each of the 19 words that parse starts with a root, and the other 40 words have no parse | 59 (40) | #572 (root-substring prune, closed), #574 (edge-segment prefilter) |
| `bantu-extension-chain` | seven optional suffix slots of five homophonous suffixes each, with 52 `exclude` co-occurrence rules between slots and for filler triples | 40 (0) | #602 (excluded co-occurrence check, parked) |
| `bantu-extension-required-slot` | five extension suffixes in any order in the stratum, then a verb template with a required TAM prefix and a noun template with a required class prefix, so extension-laden nominal forms die at the required slot | 50 (0) | #601 (template replay at lookup, E3, dropped on cost) |
| `required-template-slot` | a required TAM prefix and a required noun class prefix, with verb and noun roots that share shapes, so bare stems die at the required slot | 51 (4) | #601 (template replay at lookup, E3, dropped on cost) |
| `athabaskan-prefix-complex` | six optional prefix slots of four or five homophonous prefixes, 51 `exclude` rules between paired slots, and a zero-width prefix | 40 (0) | #602 (excluded co-occurrence check, parked) |
| `excluded-cooccurrence` | six optional prefix slots of four fillers, 12 `exclude` rules over pairs and triples, and a zero-width filler | 44 (5) | #602 (excluded co-occurrence check, parked) |
| `affix-edge-environments` | 4 prefix rules and 4 suffix rules in one template, five allomorphs each (40 in all), whose allomorphs differ only in their environment: each suffix allomorph requires a right environment on the first segment of the next suffix (or the word end), each prefix allomorph a left environment on the last segment of the previous prefix (or the word start), the two sides HCLoader keeps on a lone affix | 50 (6) | environment checking on affix allomorphs; no optimization targets it yet (#10) |
| `allomorph-list-density` | 5 suffix rules (30 allomorphs in all) whose allomorphs are gated by the stem's final context (last vowel, final vowel or consonant, final voicing), written in the input pattern | 46 (6) | #560 (allomorph-loop cutoff) |
| `inflection-class-allomorph-density` | 4 inflectional suffix slots with 6 allomorphs each (24 in all), each gated by a list of one to three of eight inflection classes (the `inflClasses` MPR group HCLoader builds, required MPR features on the input), over 16 roots of which four shapes are roots in two classes, so only the suffix chain picks the class | 51 (5) | class gating of the allomorph loop (#10); replaces the removed `mpr-inflection-classes` |
| `prefix-class-density` | 4 prefix rules (20 allomorphs in all) whose allomorphs are gated by the stem's first segment, written in the input pattern | 48 (3) | #560 (allomorph-loop cutoff) |
| `derivation-chain-homophone-roots` | seven derivational suffixes that apply in any order, over verb and noun roots that share shapes, so verb-root candidates for a nominal derivation die at the required tense slot | 48 (0) | #601 (template replay at lookup, E3, dropped on cost) |
| `stem-edge-gating-bantu-concord` | allomorphs gated by the stem's edge segments in the input pattern; no `RequiredEnvironments` | 40 (8) | allomorph gating; built as `env-bantu-concord` for the required-environment pre-check (#601, a dead end), which it no longer exercises |
| `stem-edge-gating-austronesian-nasal-prefix` | nasal-prefix allomorphs gated by the stem's first segment in the input pattern; no `RequiredEnvironments` | 40 (8) | allomorph gating; built as `env-austronesian-nasal-prefix` for the required-environment pre-check (#601, a dead end), which it no longer exercises |
| `stem-edge-gating-zero-allomorphs` | zero allomorphs gated by rare segment classes in the input pattern; two prefix subrules (`subP1z`, `subP2z`) keep a left `RequiredEnvironments` | 40 (1) | allomorph gating; built as `env-zero-allomorphs` for the required-environment pre-check (#601, a dead end), which it barely exercises |

State of those issues on 2026-11-02: #576 and #579 merged; #575, #574, #580 and #560 open; #572 and #490
closed; #601 and #602 are open records of a rejected and a parked optimization. The issues are the authority.

Five test cases (`allomorph-list-density`, `prefix-class-density`, `stem-edge-gating-bantu-concord`, `stem-edge-gating-austronesian-nasal-prefix`,
`stem-edge-gating-zero-allomorphs`) once wrote their stem-side context as a RequiredEnvironments on a lone prefix or suffix. HCLoader
never writes that, so the 68 subrules now carry the same context in the input pattern, as HCLoader does, and no expected
row changed. The three `stem-edge-gating-*` test cases were built as `env-*` for the environment input prefilter, which these grammars no longer
exercise; they are allomorph-gating workloads, and the 2026-12-09 rename (`wave-2026-12-09-3` in `docs/renames.tsv`) gave them names that say so.
sillsdev/machine discovers the stress test cases by directory (no name is hard-coded), so its pin bump picks up the rename. Only `stem-edge-gating-zero-allomorphs` has any
`RequiredEnvironments`, two left environments on a lone prefix.

**The near-side density test case** is `affix-edge-environments`. The only environments HCLoader can write on an affix are a right
environment on a lone suffix and a left environment on a lone prefix (`HCLoader.cs` 1626 and 1653), so the environment checks a FieldWorks
project can reach are suffix right environments (here, conditioned on the next suffix's initial segment or the word end) and prefix left
environments (conditioned on the preceding prefix's last segment or the word start). `affix-edge-environments` carries one such
environment on each of its 40 allomorphs and nothing else separates them; deleting every environment makes its six no-parse words parse.
Issue [#10](https://github.com/sillsdev/fieldworks-parser-conformance/issues/10) tracked it with the renames and with the inflection-class benchmark.

Its FieldWorks witness records the eight-slot word `patokomusolibasedino` as `resource-limit`, not as a verified parse: FieldWorks 9.3.10 exhausts memory on it (killed at 12 to 16 GB), while the Machine reference gives 1 parse in 646 ms. `xample-projector verify-parity` checks the other 49 words against `words.yaml` and checks that this one hits its budget (`--word-timeout-seconds 120 --max-memory-mb 8000`, `patokomusolibasedino=resource-limit`); the word's expected parse in `words.yaml` is the Machine reference answer and is unchanged.

`mpr-bantu-concord` and `mpr-inflection-classes` were removed: both used custom-named `MorphologicalPhonologicalRuleFeatureGroup`
elements with `outputType="append"`, and HCLoader builds only three fixed groups (`inflClasses`, `exceptionFeatures`,
`lexEntryInflTypes`) with the default overwrite output, so they could not be kept as grammars a real project can produce.
`inflection-class-allomorph-density` is the inflection-class benchmark rebuilt on the fixed `inflClasses` group, which a real project does produce; deleting its class lists makes 23 of its 51 words gain analyses.

Three expected parses of `bantu-tam-fusion` use a fusion allomorph: `kosaiarewabutani`, `waoarekum` and `somauarewab`. Each plain subrule takes only a stem whose first segment is not a vowel and each fusion subrule only a stem whose first segment is a vowel, so the two cannot shadow each other. Only the `tam_are` prefix produces a vowel-initial stem. Deleting all 200 `fsub_*` subrules makes those three words fail, and widening the plain subrules to any stem makes the three plain-form negatives (`kosiarewabutani`, `woarekum`, `somuarewab`) parse and the three fused words fail. The other 59 words use plain allomorphs only.

`early-lexicon-agglutinative` omits the word `polundanasak`: engines before sillsdev/machine#548 (synthesis
filtered by the allomorphs used) trace an extra phonological rule for it that master does not, so no single expectation passes on both.
`deep-derivation-trace` is not included: it measures trace memory and
its words have up to 864 parses each.

## Adding or changing a stress test case

How stress test cases differ from conformance test cases.

**What stays the same.** The one rule applies: only what FieldWorks can produce, with the same evidence
([docs/fieldworks-cannot-say.md](../docs/fieldworks-cannot-say.md)), and the same claim (read from the loader until a `fieldworks/` witness exists, [docs/witnesses.md](../docs/witnesses.md)). The witness count is stated at the top of this file.

**What differs.**

| | Conformance test case | Stress test case |
|---|---|---|
| Directory | `languages/<name>/` or `edge-cases/<name>/` | `stress/edge-cases/<name>/` |
| Expected output means | what the reference engine does, read against the rules; each word pins one behaviour | parity: an optimization must return the same parses; the words are a workload, and a changed row is the failure |
| Measure | pass or fail | work steps, never wall time; `budget_ms` only guards against a hang |
| `words.yaml` starts with | front matter | `# kind: stress (...)`, then `budget_ms` |
| `exercises`, derived coverage, `dead-rules-allowed.tsv` | yes | none; no ledger counts them |
| Test case `README.md` | optional | none; `stress/README.md` describes every test case in one table |
| Listed in | `docs/grammars.md` bullets, the derived conformance manifest | the `docs/grammars.md` "Stress grammars" bullets, the `stress/README.md` table and the derived stress manifest |
| Run by | the consumer's default runner | only on request, through the consumer's opt-in stress category |

**Adding or changing a stress test case.**

1. Check producibility as for any test case and name the `HCLoader.cs` function that writes each construct. Say in
   the pull request whether a witness exists (it will not).
2. Write `stress/edge-cases/<name>/grammar.xml` and `words.yaml`. Start `words.yaml` with
   `# kind: stress (timing and optimization parity fixture, not conformance; see stress/README.md)`, then
   `budget_ms`. In the header comment say what the grammar models and what it
   really exercises; do not name a script or a switch that is not in a repository.
3. Take the expected rows from an engine run, never from memory: three identical runs of the reference engine
   (sillsdev/machine `master` for the existing test cases). The build is `reference.commit`. Read each row against the
   grammar. A row you cannot explain is a finding to file, not a pin. A word an engine in the field renders
   differently from `master` is left out and named in `stress/README.md` (see `polundanasak`).
4. Change an existing row only when the correct behaviour of the reference engine changed, and say which change
   (for example FLEx-style null-affix boundaries) in the pull request. An optimization that moves a row has failed;
   it is not a reason to edit the row.
5. Add a row to the [table above](#the-test-cases): what the test case really exercises (checked
   against the words and the grammar, not copied from the commit that added it), the word count, the no-parse
   count, and the sillsdev/machine issue or pull request by number. Never cite a local file for a machine
   record; cite the issue. Update the witness sentence if a witness was added.
6. Add a bullet to the "Stress grammars" section of [docs/grammars.md](../docs/grammars.md) and keep its count sentence
   true. Update the counts in [docs/README.md](../docs/README.md) (`stress/ ... 16 timing` and "The 16 timing grammars") and the numbers line of the root README.
7. Run `python3 scripts/suite.py check`.
8. Delete a test case by removing its directory, its README row and its bullet. Rename one only
   with the consumers in step 9: sillsdev/machine discovers the test cases under `stress/` by directory, so a rename reaches it at its next pin bump.
9. Tell the consumers: each pins a commit in `conformance.commit`, and the order of the pull requests is in the [land-a-conformance-change](../.claude/skills/land-a-conformance-change/SKILL.md) skill. sillsdev/machine's stress test and runner discover the directory
   sillsdev/machine's stress test and runner discover the directory
   themselves; a rename or a changed row there is a bump of its pin.

This repository cannot run an engine, so CI proves only that the files are
well formed, listed, and hashed.

