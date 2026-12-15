# Updating the conformance suite

This file says how to change the suite and what to run before the change leaves your machine. It applies to
this repository, which engines (sillsdev/machine's C# HermitCrab and PanGloss) consume as a clone pinned by
commit, not as a submodule. Nothing here assumes any engine's build, layout or language. Commands run from the root of this
repository; `python3` is the only tool the checks need.

If this file disagrees with `.github/workflows/`, the scripts in `scripts/`, or the files you are changing,
prefer the executable behaviour and say so.

Vocabulary is in [GLOSSARY.md](GLOSSARY.md), and the reasons behind the suite's design are in [docs/adr/](docs/adr/); read both before
proposing a change to either.

## Landing

- Adding or extending test cases goes straight to `main` after the checks in section 4 pass.
- Merges, retirements, renames and changes to the file format or to PROTOCOL.md go through a pull request that has a
  sonnet-reviewer LAND verdict before it merges.
- The conformance lead owns the Machine conformance tools (hc-conformance, hc-whynot): it files and updates their
  pull requests and never merges them; Machine maintainers merge.

## 1. The rule

The suite covers only grammars a real FieldWorks project can produce. FieldWorks builds every grammar
through `HCLoader.cs` (`Src/LexText/ParserCore/HCLoader.cs` in the FieldWorks repository), and that loader
reaches less than the HermitCrab XML can say. A grammar that needs a construct the loader never writes does
not belong here, however expressible it is in the XML and however well an engine handles it.

- Before you author, change or keep a test case, check each construct it uses against the table in
  [docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it), against the census
  `fieldworks-writable-shapes.tsv` (every DTD member, with the `HCLoader.cs` line that writes it, only labels
  it, or never writes it), and against [PROTOCOL.md](PROTOCOL.md) section 9.
- The standard is the round trip: a real FieldWorks project, put through the loader, yields the grammar. Reading
  the loader source is weaker evidence. A test case's producibility is a claim read from the loader until it has a
  FieldWorks witness (section 3), and only the 52 test cases that carry one are certified today (twelve of them, `affix-edge-environments`, `athabaskan-prefix-complex`, `bantu-extension-chain`, `bantu-extension-required-slot`, `derivation-chain-homophone-roots`, `early-lexicon-agglutinative`, `excluded-cooccurrence`, `prefix-class-density`, `required-template-slot`, `stem-edge-gating-austronesian-nasal-prefix`, `stem-edge-gating-bantu-concord` and `stem-edge-gating-zero-allomorphs`, are stress test cases; the other 6 stress test cases have none). Say which of the two you are relying on in the pull request.
- If the grammar needs a construct in that table, stop. Rewrite the grammar without it or do not add it.
  There is no flag to set: `fieldworks_producible` is not a `words.yaml` key, and the consuming engines' gates fail
  a grammar that uses a shape the loader never writes.
- A new construct goes into `fieldworks-writable-shapes.tsv`, with its loader line, before a test case may use it.
- Exception: a construct FieldWorks cannot write today may be used once an issue or PR exists upstream to make it
  writable, and the test case cites it. See [ADR 0001](docs/adr/0001-aspirational-upstream-fixtures.md).
- Exception: a bad-data test case states the project data before HCLoader drops an item it cannot load (a repeated
  spelling, a class or environment naming it), when HCLoader drops that item with a warning. See
  [ADR 0010](docs/adr/0010-bad-data-cases.md).
- Consumers: an engine other than the reference is graded on a `reference-defect` word row against its `intended`,
  never against the reference's defect ([ADR 0011](docs/adr/0011-consumers-implement-the-intended-answer.md)). When
  you add such a row, write `intended` as `no parse` or sorted signatures joined by `; `, and say in `reason` where
  the value comes from. A row that chooses between defensible behaviours cites the owner's ruling in `reason` as
  `Owner ruling: <URL>` ([ADR 0012](docs/adr/0012-rulings-for-reference-defect-rows.md)).

## 2. Adding, changing or deleting a test case

**Any new grammar need goes through [building-grammars](.claude/skills/building-grammars/SKILL.md) first**: a reference
bug or pending upstream change to record, a staged PanGloss case, a behaviour no test case detects, a generator
finding, a changed expected result, and any merge, retirement or rename. It decides whether a test case is added and
where, and which route in "Landing" applies; the steps below are the mechanics.

A test case is a directory under `languages/` or `edge-cases/` holding `grammar.xml` and `words.yaml`, and
optionally a `README.md` and a `fieldworks/` witness. [docs/what-it-is.md](docs/what-it-is.md) and
[docs/consuming.md](docs/consuming.md) ("Consuming the suite from another repository") describe the files; `schema/words.schema.json` and
`HermitCrabInput.dtd` validate them.

**To add a test case, three steps:**

1. Run `python3 scripts/suite.py new edge-cases/<name>`: it creates `grammar.xml` and `words.yaml` with the header, the `docs/grammars.md` bullet stub and the label line, and runs `fix`. Then fill in the grammar and the words, the expected results taken from the reference run (step 3 below). `suite.py check` fails on the scaffold until it has a word and no `TODO` is left.
2. Add one bullet for it to `docs/grammars.md`, then run `python3 scripts/tiers.py --write` to refresh its tier table.
3. Run `python3 scripts/suite.py check`.

Nothing else is committed: there is no manifest, coverage file or provenance header to update. A test case the reference
gets wrong, or that waits on an upstream change, also gets one row in `status.yaml`
([PROTOCOL.md](PROTOCOL.md) section 12). The detail behind each step:

1. Check producibility (section 1). Name the `HCLoader.cs` function that writes each construct you rely on.
2. Write `grammar.xml` and `words.yaml`.
   Give each word a `note` that says what it pins.
3. Take the expected rows from an engine run, never from memory. Run the consuming engine's self-check or
   adapter with a `--propose`-style option if it has one (sillsdev/machine's runner does), or run an engine
   through the `batch` contract in [PROTOCOL.md](PROTOCOL.md) and read its TSV. Read every row against the
   rules before you accept it. A row the engine produces and you cannot explain is a finding, not a pin.
   The build the rows came from is `reference.commit`; do not record it per test case (ADR 0003).
4. Update [docs/grammars.md](docs/grammars.md): one bullet per test case, in the group it belongs to, in the
   form `` - `edge-cases/name`: one short line. `` `scripts/check_grammars_md.py` fails if a test case is
   missing, listed twice or gone.
5. If you ruled a construct out, add a row to the table in [docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md) named in section 1 and, when the loader
   verdict changed, update `fieldworks-writable-shapes.tsv`. Cite the `HCLoader.cs` function and line, and
   the FieldWorks commit you read. If you delete a test case for this reason, add its row to the table in
   [docs/engine-only-fixture-retirement.md](docs/engine-only-fixture-retirement.md).
6. Run `python3 scripts/suite.py check` (step 3 of the short path above).
7. Delete a test case by removing its directory and its line in `docs/grammars.md`. Remove a
   `dead-rules-allowed.tsv` line that names it, and append its entry to `docs/renames.tsv` (columns and rules in
   [building-grammars](.claude/skills/building-grammars/maintaining.md#rename-and-telling-the-consumers)).
8. Tell the consuming engines. sillsdev/machine and PanGloss each pin a commit of `main` in `conformance.commit`,
   so a change reaches an engine when it bumps that pin. Their own self-check is regenerated on their side, not
   here. The order of the pull requests, and what each pin names at each step, is in
   [.claude/skills/land-a-conformance-change/SKILL.md](.claude/skills/land-a-conformance-change/SKILL.md).

### 2a. Derived files

Nothing derived is committed (ADR 0009). `python3 scripts/suite.py generate` writes them into the untracked
`generated/` directory (`--out DIR` writes elsewhere); `python3 scripts/suite.py check` proves they generate and hold
their invariants.

| File | Holds |
|---|---|
| `hc-conformance-manifest.v2.json` | one entry per test case, with hashes of `grammar.xml` and `words.yaml`, the DTD, `constructs.txt`, `parity-check.py` and the schemas; what consumers pin |
| `stress-manifest.v2.json` | the same for `stress/edge-cases/*`, kept apart so a stress change moves only it |
| `coverage.csv`, `rules.csv` | language x word x construct, and language x grammar rule x exercising words, re-derived from `words.yaml`, `grammar.xml` and `constructs.txt` |
| `core-tier.txt` | the core tier, one test case id per line: what a consumer runs on every pull request. The tier of every test case is also committed in `docs/grammars.md` (`scripts/tiers.py`, rules in its docstring); a tier is computed, never authored or part of an id. |

Editing a test case `README.md`, a file under `docs/`, or this file changes nothing derived. A consumer generates its
own copy; none of these files is read from a checkout of this repository.

### 2b. Hand-edited files with no generator

| File | Change it when |
|---|---|
| `dead-rules-allowed.tsv` | a test case declares a rule on purpose that no word exercises (add a row with the reason), or a word now exercises an allowed rule (delete the row). |
| `unused-allowed.tsv` | a grammar element no word reaches stays on purpose (add a row with the reason; kinds and tests in `scripts/check_unused.py`), or a word now reaches it or it is gone (delete the row). A `LEFTOVER` row is a to-do, not a defence. |
| `duplicate-boundaries-allowed.tsv` | a test case pins the loader's skip of a repeated boundary representation on purpose (add a row with the reason; `scripts/check_boundaries.py`), or it no longer holds one (delete the row). Otherwise a repeat fails the check: FieldWorks cannot load one (LT-22937). |
| `double-listed-allowed.tsv` | a test case still lists a rule on its stratum and in a template slot because slot-only would make its FieldWorks witness stale until the witness is regenerated (add a row with the reason and the issue; `scripts/check_double_listed.py`, fpc#205, fpc#207), or it no longer does (delete the row). FieldWorks writes slot-only for a slotted inflectional affix. |
| `constructs.txt`, `labels.tsv` | a word needs a behaviour no existing label names: add a child line to `labels.tsv` (with the labels you checked it against), or a construct to `constructs.txt` only when no parent fits. Every word must carry a label. |
| `fieldworks-writable-shapes.tsv` | the loader census changes (section 1). |
| `fieldworks-witness-refusals.tsv` | a test case has no FieldWorks witness: add a row with the `author` refusal; a case gains a witness: delete its row (`scripts/check_fwdata.py`). |
| `reference.commit` | the reference engine build changes (ADR 0003). |

### 2d. Tools outside the checks

`tools/generation-truth/` is a C# tool that prints every reading a grammar generates, the source of `intended` answers
for reference-defect rows (building-grammars skill, section 4). `suite.py check` does not run it: it needs a machine
checkout (`MACHINE_DIR=... python3 tools/generation-truth/test.py`). Delete its `obj` and `bin` before committing.

`tools/hc-project/` projects a FieldWorks witness to HermitCrab XML on Linux with the vendored HCLoader (README there,
[docs/projecting-witnesses-on-linux.md](docs/projecting-witnesses-on-linux.md)). The checks never build or run it; its
`obj` and `bin` are ignored and the privacy lint reads tracked files only.

### 2c. Measuring what a test case detects

Before a merge or retirement, `scripts/fixture_value.py` says which bugs a test case detects and which engine code only
it reaches (ADR 0008). `bugs` lists every cited bug and the test cases citing it; `detection` replays the suite on a bug
build and the reference and names the words that differ; `coverage` runs one instrumented reference run per test case
(about 30 minutes, needs `dotnet-coverage`). Run `detection` and `coverage` through
`stile run --class background -- <command>`, which waits for the machine to have room.
The reports are derived: attach them to the issue that uses them, never
commit them. They inform the decision and never make it: coverage only nominates, and the last detector of a bug stays.
`python3 scripts/fixture_value.py --help` has the builds-file format.

## 3. Optional FieldWorks witnesses

A test case may carry a `fieldworks/` directory with a real FieldWorks project.
[PROTOCOL.md](PROTOCOL.md) section 10 defines it. This repository stores witnesses and checks their shape;
its checks never open one (the optional `tools/hc-project/` projects one; see
[docs/projecting-witnesses-on-linux.md](docs/projecting-witnesses-on-linux.md)). The PanGloss `xample-projector` tool produces and reads them; it stays in PanGloss.

- Add one only when a real project backs the claim. Do not hand-edit `project.fwdata`.
- The directory holds exactly `project.fwdata`, `phonology-mutations.yaml` and `WritingSystemStore/`, and
  `WritingSystemStore/` holds only `.ldml` files.
- Keep each `.ldml` minimal: only the elements that define the writing system (`identity`, `layout`,
  `characters`, `delimiters`, `collations`, `special`). Remove the CLDR locale data LibLCM copies in
  (dates, numbers, units, display names); nothing reads it. Keep the `generation` date at the value the
  other witnesses use, so identical writing systems stay byte-identical.
- `phonology-mutations.yaml` carries `version: 1` and a `base_sha256` equal to the SHA-256 of
  `project.fwdata`. Recompute it whenever the project changes. `scripts/check_fwdata.py` checks it.
- `fieldworks-witness-entities.tsv` records, for each witness whose README names `xample-projector author` flags
  (`--variant-of`, `--msa-copies`, `--env-copies`, `--enclitic-of`), the minimum count of LexEntryRef, MoStemMsa,
  MoInflAffMsa, PhEnvironment and MoAlloAdhocProhib in `project.fwdata`; `check_fwdata.py` fails when a plain `author`
  run lost them. Add a row when a README gains author flags.
- `fieldworks-witness-grammars.tsv` records the SHA-256 of the `grammar.xml` each witness was authored against
  (line endings normalised, as the manifest hashes it). Add a row only when the witness was authored or regenerated
  against that grammar; never update a hash to make the check pass after editing `grammar.xml`. A grammar edit that
  makes a witness stale is a failure until the witness is regenerated. Witnesses that predate the file are listed in
  `fieldworks-stale-witnesses.tsv` until then. (The hash is not in `phonology-mutations.yaml`: its key vocabulary is
  v1 and sillsdev/machine's gate rejects other keys.)
- `fieldworks-witness-meta.tsv` records, for each witness, the PanGloss sha of the tool that made it, the `verify-parity`
  flags (`--expect`, `--word-timeout-seconds`, `--max-memory-mb`) and the per-word outcomes that were not a verified parse
  (`skip`, `resource-limit`, `infinite-loop`); [PROTOCOL.md](PROTOCOL.md) section 10 gives the columns. Add or replace the row
  whenever you author or regenerate a witness. A value you cannot recover is `unrecorded` with an `unrecoverable:` note in
  `source`, never a guess. `check_fwdata.py` fails on a missing, extra or malformed row.
- `.gitattributes` marks `*.fwdata` binary: its exact bytes are hashed, so do not let an editor or a checkout
  change its line endings.
- No file may carry a username, email address, or local path. `scripts/privacy_lint.py` fails on them. It lints tracked files, so `git add` a new file before `suite.py check` will see it; it fails (not falls back) if `git ls-files` fails or scans 0 files.

## 4. Before you push

Run each command from the repository root and read the output. Do not push on a partial run.

On a machine without PyYAML and jsonschema, make a virtual environment once and use its `python` for every command below
(`.venv/` is git-ignored):

```
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt
. .venv/bin/activate   # or call .venv/bin/python in place of python3
```

```
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/suite.py check
python3 parity-check.py   # the engine-free migration proof; kept apart from suite.py check
```

`parity-check.py` stays a separate script on purpose: sillsdev/machine's manifest generator and its gate tests read it as a manifest source file (`ConformanceManifestGenerator`), so folding it into `suite.py check` and deleting it needs a Machine change first. Its check D (every construct is carried by a word) is the only one still live; A to C proved the deleted v1 tree.

`suite.py check` runs the `status.yaml` check, the words schema, the derived files, the DTD, the docs lists (both
test case lists and the stress README table), the FieldWorks witnesses (stress ones too), the calibration families,
the links and the privacy lint.

- `check_words_schema.py` needs PyYAML and jsonschema, and `check_dtd.py` needs lxml or `xmllint`; CI
  installs them (`pip install -r scripts/requirements.txt`). The other scripts use the standard library only.
- `python3 scripts/check_calibration.py` checks the calibration families (section 6); CI runs it.
- Then run the self-check of each consuming engine you can reach (for sillsdev/machine,
  `--fixtures <path to this clone> --include-pathological`, and `--fixtures <path to this clone>/stress` for the
  stress test cases; its `conformance/` is a clone at its own pinned commit, so it does not see your change, and its
  tests read this clone when `HC_CONFORMANCE_SUITE=<path to this clone>` is set).
  This repository cannot run an engine; CI here proves the files are well formed, not that an engine agrees
  with them.
- Before you land, run Machine's conformance gate tests against your branch. They check shape
  producibility, `exercises:` labels, `blocked_by` rule ids and rule attribution, none of which the scripts above
  see, and the pin in `conformance.commit` hides a failure until someone bumps it. Check out the machine commit
  named in this repository's `reference.commit` (detached), the tree the `reference-engine` job builds. Do not use
  a machine pull request head: they lag the loader changes the fixtures need. With
  `HC_CONFORMANCE_SUITE=<path to this clone>`, run
  `dotnet test tests/SIL.Machine.Morphology.HermitCrab.Tests -c Release --filter "FullyQualifiedName~Conformance|FullyQualifiedName~FieldWorksProducibleShape|FullyQualifiedName~StatusYaml"`
  (101 tests at the reference, all passing) and do not land on a failure. A failure that is the
  test's expectation going stale, not your data, is fixed in the machine pull request that owns the test, and you
  say so.
- CI builds the engine at `reference.commit` (the `reference-engine` job) and runs its self-check, the stress
  self-check and `--check-manifest` against your branch. A change that needs an engine fix bumps `reference.commit`
  to the machine commit that has it. A test case that waits on an unmerged engine fix gets a `pending-upstream` row in `status.yaml`.

## 5. Stress test cases

The grammars under `stress/edge-cases/` measure the cost of an engine's analysis pass. They are not
conformance test cases, and this section says how they differ from sections 1 to 4.

**What stays the same.** The one rule applies: only what FieldWorks can produce, with the same evidence
(section 1), and the same claim (read from the loader until a `fieldworks/` witness exists, section 3). Only
`affix-edge-environments`, `athabaskan-prefix-complex`, `bantu-extension-chain`, `bantu-extension-required-slot`, `derivation-chain-homophone-roots`, `early-lexicon-agglutinative`, `excluded-cooccurrence`, `prefix-class-density`, `required-template-slot`, `stem-edge-gating-austronesian-nasal-prefix`, `stem-edge-gating-bantu-concord` and `stem-edge-gating-zero-allomorphs` have a witness (12 of 18), and `stress/README.md` states the count.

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

1. Check producibility as in section 1 and name the `HCLoader.cs` function that writes each construct. Say in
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
5. Add a row to the table in [stress/README.md](stress/README.md): what the test case really exercises (checked
   against the words and the grammar, not copied from the commit that added it), the word count, the no-parse
   count, and the sillsdev/machine issue or pull request by number. Never cite a local file for a machine
   record; cite the issue. Update the witness sentence if a witness was added.
6. Add a bullet to the "Stress grammars" section of [docs/grammars.md](docs/grammars.md) and keep its count sentence
   true. Update the counts in [docs/README.md](docs/README.md) (`stress/ ... 16 timing` and "The 16 timing grammars") and the numbers line of the root README.
7. Run `python3 scripts/suite.py check`.
8. Delete a test case by removing its directory, its README row and its bullet. Rename one only
   with the consumers in step 9: sillsdev/machine discovers the test cases under `stress/` by directory, so a rename reaches it at its next pin bump.
9. Tell the consumers (section 2, step 8). sillsdev/machine's stress test and runner discover the directory
   themselves; a rename or a changed row there is a bump of its pin.

`stress/README.md` shows how a consumer runs the test cases; this repository cannot, so CI proves only that the files are
well formed, listed, and hashed.

## 6. Calibration grammars

**Calibration only: never run in conformance or engine test runs.** No test, adapter or CI job may enumerate or
parse `calibration/`; the words are slow by design. `scripts/check_calibration.py` fails if a calibration path appears in
either manifest or in a category the consumers enumerate (`languages/`, `edge-cases/`, `stress/edge-cases/`).

`calibration/` holds synthetic grammars that calibrate PanGloss parser-work cost weights. They are not conformance
test cases: they are outside `languages/`, `edge-cases/` and `stress/`, outside both manifests, and not listed in
`docs/grammars.md`. The rule in section 1 still applies (only what FieldWorks can produce). `calibration/README.md`
describes the families, their measured cost ladders and how to run them.

- Every `cal-*` family is generated: batch A (scale) by `python3 scripts/calib_a_gen.py grammars ...`, batch B
  (structure) by `python3 scripts/calib_b_gen.py grammar <family> <dir>`. `scripts/check_calibration.py` regenerates each
  grammar from both generators and fails on a difference. Change the generator, not the XML.
- `words.txt`, `words.yaml` and `ladder.tsv` are measurement records (engine and reference builds are named in the README
  and in each header); regenerate them with the `select` and `yaml` stages of batch A's generator, or with batch B's `pick_words.py` and
  `finalize.py` (scripts/), never by hand. Batch B words.yaml analyses come from the C# reference's trace.
- A work-cap word list carries its cap in its file name. Never run it without that cap.
- `scripts/check_calibration.py` needs the same requirements as the other checks and runs in CI.
