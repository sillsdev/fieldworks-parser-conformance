# The morphological parser conformance adapter protocol

This protocol specifies how any morphological or phonological parser runs against this suite and compares with its ground truth. The protocol is engine-agnostic: no test case depends on an engine's build, layout, or language.

The C# HermitCrab implementation in `sillsdev/machine` (`SIL.Machine.Morphology.HermitCrab`) is the **reference** that generated every test case's ground truth; its CLI `BatchCommand` introduced the TSV and signature formats. **The harness** (`hc-conformance` in `sillsdev/machine`, PanGloss's runner, or an equivalent) runs an engine and diffs its output according to this specification.

## 1. The canonical adapter contract

A conforming engine adapter exposes one command:

```
<engine-binary> batch <grammar> <words.txt> <output.tsv> [--start N]
```

- `<grammar>`: the engine's grammar input for the test case (`grammar.xml`, `HermitCrabInput` XML, by default; see §6 for alternates). When resolving a grammar's DOCTYPE, admit only `HermitCrabInput.dtd` (mapped to the manifest's `dtdPath`); refuse any other external entity, network fetch, or filesystem fallback.
- `<words.txt>`: one word per line, blank lines ignored, shared verbatim across all engines.
- `<output.tsv>`: output file in the 5-column TSV format of §2.
- `--start N` (optional): 0-based line index to resume from after a crash. Adapters without resumability may ignore it.

No checked-in `words.txt` or `expected.tsv` exists. Authored ground truth lives in `words.yaml` ([`schema/words.schema.json`](schema/words.schema.json)), including `generated_no_parse` (§13), `variants` (§8), and `guess: true` parses (§3). The harness materializes `<words.txt>` (and expected rows) per run. Key `words.yaml` fields not repeated in the TSV:

- `budget_ms` (front matter, positive integer): wall-clock ceiling for a deliberately slow but tractable test case (e.g., `edge-cases/deep-optional-affix-nesting`). Default self-check runs skip any test case with `budget_ms`; pass `--include-pathological` to run it.
- `expect_fail` (per word, boolean): well-formed input expected to yield zero analyses (`-` signature, `ok` status); may pair with `blocked_by` naming the grammar IDs responsible. Must carry no `parses`.
- `expect_skip` (per word, boolean): input expected to return `SKIPPED` (`-` signature, e.g., `InvalidShapeException`). Mutually exclusive with `expect_fail`; must carry no `parses`.
- `neutralizes` (per word, list of grammar IDs): names constructs whose deactivation this word observes. Unlike `blocked_by`, it is allowed on any outcome (a word may parse differently rather than fail once the construct is removed).

See §7 for the C# CLI wrapper and §8 for host defaults not stored in `grammar.xml`.

## 2. The output format: a 5-column TSV

Each line of `<output.tsv>` has 5 tab-separated columns:

```
idx    word    ms    status    signature
```

- `idx`: 0-based index of the word in `words.txt` (ignored during comparison).
- `word`: literal word echoed from `words.txt`.
- `ms`: elapsed wall-clock milliseconds (informational; ignored during comparison).
- `status`: `ok` (parse completed, including zero analyses) or `SKIPPED` (engine could not attempt the parse; in C#, `InvalidShapeException` for a character outside the grammar's character definition table).
- `signature`: ordinal-sorted, `;`-joined distinct-analysis signatures (§3), or literal `-` for zero analyses or `SKIPPED`.

### The `STARTED` sentinel line

C#'s `BatchCommand` emits a 3-column sentinel immediately before each word:

```
idx    word    STARTED
```

This is optional crash-recovery metadata. The harness ignores any line without the 5-column `ok`/`SKIPPED` shape (§4).

### The crash convention: `expect_crash`

A test case that pins a reference crash sets `expect_crash: true` in `words.yaml` front matter and should keep a single word (nothing after the crash runs).

- Engine crashes (any failure to complete) and `expect_crash` is set: **PASS**.
- Engine crashes and `expect_crash` is not set: **FAIL**.
- Engine completes normally and `expect_crash` is set: **FAIL** ("expected crash, engine produced output").
- Harness errors (bad `--adapter`, spawn failure, timeout, or exit 0 without an output file): always **FAIL**.

`edge-cases/simultaneous-epenthesis-cascade` pins a hardcoded `InfiniteLoopException` thrown at 256 nodes in `EpenthesisSynthesisRewriteSubruleSpec.ApplyRhs`, not a `Morpher` setting (§8). An engine that detects and terminates that cycle cleanly fails conformance on this test case because it returns normally.

## 3. The signature algorithm

Each analysis contributes one entry:

```
<morph1.MorphemeId>+<morph2.MorphemeId>+...|<shape-as-regex-string>
```

- Walk allomorphs in morph order (`Word.AllomorphsInMorphOrder`), join each owning morpheme's `Id` with `+`.
- Render surface shape with `Shape.ToRegexString(word.Stratum.CharacterDefinitionTable, true)` (boundary markers included).
- Sort entries ordinally (`StringComparer.Ordinal`) and join with `;`. **Do not dedupe**: duplicate signature entries are retained and compared as a multiset (§4).
- Zero analyses render as `-`.

**Morpheme IDs:** non-XML grammars (§6) must match `grammar.xml`'s morpheme `Id` values verbatim.

**Multi-character segments:** `ToRegexString` wraps every character-definition representation longer than one character in `(...)` unconditionally (e.g., digraph `"ch"` in `"panucho"` renders as `panu(ch)o`).

**Guess-stem rendering (`Guesser`/`LexicalGuess`):** a guessed root has no marker. `Morpher.LexicalGuess` creates a temporary `LexEntry` whose `Id` and `Gloss` equal the matched surface substring (e.g., `"foos"` with unknown root `"foo"` and suffix `PL="-s"` yields `foo+PL|foos;foos|foos`).

When `morpher.GuessRoots` is present (`true` or `false`), adapter materialization keeps every word row and passes the flag in `morpher.json` (§8). When it is absent, self-check enables guessing per word from `parses[].guess`, while legacy adapter mode omits words carrying a `guess: true` parse. A named variant with zero adapter-visible words fails rather than passing trivially.

## 4. Comparison semantics (what "pass" means)

The harness expands `generated_no_parse` (§13), runs each named variant separately (§8), and applies legacy `guess: true` omission (§3), then diffs `<output.tsv>` against expected rows:

1. Compare only `word`, `status`, and `signature`. Key rows by `word`; ignore `idx` and `ms`.
2. Ignore any line not matching the 5-column `ok`/`SKIPPED` shape (including `STARTED`).
3. Compare `;`-separated signature entries as a **multiset** (order ignored, multiplicity significant). Within each entry's shape, compare bracketed class members `[...]` and `[^...]` as a **set** (e.g., `|b[ae]t` equals `|b[ea]t`), because FieldWorks fills the character definition table from an unordered collection (`sillsdev/machine#573`).
4. Any `status` mismatch (`ok` vs `SKIPPED`) fails.
5. Any missing or extra `word` row fails.

## 5. Capability profiles

Engines declare supported capabilities via `--capabilities` (e.g., `--capabilities phonology`; `""` for morphotactics only). Self-check implies all capabilities.

Each test case's `words.yaml` declares `requires`:

- `phonology`: `grammar.xml` contains at least one `PhonologicalRule` or `MetathesisRule`.
- `morpher-settings`: `words.yaml` declares a default or variant `morpher:` block (§8).

An empty or absent `requires` runs on any engine. The harness re-derives `requires` mechanically from `grammar.xml` and `words.yaml` and fails as a metadata error if it drifts. If an engine's capability set is not a superset of `requires`, the test case is reported `SKIPPED` (distinct from `PASS` and `FAIL`). New capabilities must be mechanically derivable from test case files.

`why-not` (§11) is declared on the adapter only and never appears in `requires`.

## 6. Per-engine grammar representation

The first argument to `batch` is the engine's own grammar input, not necessarily `grammar.xml`. Every test case ships `grammar.xml` as the reference representation; engines that cannot read it register an alternate file or directory alongside it (for example, `grammar.xample/`). `words.yaml` (and the materialized word list and expected rows) is shared across all engines.

## 7. Aside: the reference's own command-line tool needs a wrapper to conform

The reference CLI (`hc.dll` in `sillsdev/machine`) takes `-i <grammar.xml>` globally and only 2 positional args on `batch`:

```
hc.dll -i grammar.xml -s script.txt
```

where `script.txt` contains `batch words.txt output.tsv`. Self-check avoids this by calling `Morpher` in-process via `XmlLanguageLoader`. Using `hc.dll` with `--adapter` requires a wrapper script (not in this repo; see `sillsdev/machine#480`) that writes `script.txt` and invokes `hc.dll -i <grammar> -s <script.txt>`.

## 8. Host configuration every test case was generated under

`grammar.xml` does not carry `Morpher` host properties. Every test case's ground truth uses constructor defaults (pinned by `Constructor_DefaultsMatchDocumentedProtocolDefaults` in `sillsdev/machine`) unless `words.yaml` declares a `morpher:` block:

- **`MaxStemCount` = `2`** (`AnalysisCompoundingRule.Apply`): caps non-head count during compounding unapplication; higher values admit longer compounds.
- **`DeletionReapplications` = `0`** (`AnalysisRewriteRule.Apply`): recovers one deletion per rule invocation plus up to `DeletionReapplications` consecutive extras; raising it changes the candidate set.
- **`MaxAlternatives` = `0` (unlimited)** (`AnalysisStratumRule.Apply`, `RuleCascade`, `RuleBatch`): guards check `value > 0 && count > value`; positive caps throw `MaxAlternativesExceededException` with no truncation path.
- **`MergeEquivalentAnalyses` = `false` (inert)**: `sillsdev/machine#678` replaced the merge with a `SearchRootAllomorphs` cache; nothing reads this property.
- **`guessRoot`**: per-call flag rather than a `Morpher` property (§3).
- **`LexEntrySelector` / `RuleSelector` = `entry => true` / `rule => true`**: every lexical entry and rule in `grammar.xml` participates.

`XmlLanguageLoader` does not read, set, or expose any of these properties.

### Overriding a default per test case: the `morpher:` block

Keys use FieldWorks `<ParserParameters><HC>` element names (`HCParser.LoadParser`):

```yaml
requires: [phonology, morpher-settings]
morpher:
  DelReapps: 1
```

| Key | `Morpher` property | Value | Default when absent |
|---|---|---|---|
| `DelReapps` | `DeletionReapplications` | integer >= 0 | `0` |
| `MaxRoots` | `MaxStemCount` | integer >= 1 | `2` |
| `MergeAnalyses` | `MergeEquivalentAnalyses` | `true` or `false` | `false` (inert) |
| `MakePartialsFinal` | `AlwaysEnforceFinalTemplates` | `true` or `false` | `false` |
| `GuessRoots` | per-call `ParseWord(..., guessRoot)` | `true` or `false` | per-word `parses[].guess` in self-check; else `false` |

Structural constraints are checked by `schema/words.schema.json`; `WordsYamlLoader` in `sillsdev/machine` enforces:

- **Defaults and emptiness:** absent means the defaults above; an empty `morpher:` block is an error.
- **Named variants:** optional top-level `variants` list. Each entry has a unique `name` (`[a-z0-9-]+`; `default` is reserved), a non-empty `morpher` block, and a complete `words` list with the exact same ordered `word` values as top-level `words`. Each run starts from constructor defaults and never inherits top-level `morpher`. Coverage metadata stays on the default list. The harness runs default and variants independently and labels diagnostics by variant name.
- **Closed vocabulary:** unknown keys are errors. `MaxAlternatives` (alters completion into an error) and `MergeMSAs` (needs FieldWorks loader support) are hard errors. `NotOnClitics`, `AcceptUnspecifiedGraphemes`, and `Strata` are already encoded in `grammar.xml`. `NoDefaultCompounding` is the exception: without it FieldWorks inserts default compounding rules, so a grammar with no `CompoundingRule` assumes it (`docs/fieldworks-cannot-say.md`).
- **Capability:** any default or variant `morpher:` block requires `morpher-settings` in `requires` (§5). Engines without it report `SKIPPED`.
- **Adapter transport:** each materialized run writes `morpher.json` beside `grammar.xml` (`{}` when no block is set) and substitutes its path for `{morpher}` in the `--adapter` command template. An adapter declaring `morpher-settings` must include `{morpher}` or the run fails.
- **Counterfactual gates:** `CounterfactualGate` (`sillsdev/machine#480`) evaluates every test case at constructor defaults.

`edge-cases/deletion-cells-affix` demonstrates `DelReapps` 1 to 3 as variants (`rea14`).

## 9. FieldWorks producibility

This suite includes only grammars a real FieldWorks project can round-trip through `HCLoader.cs` (`Src/LexText/ParserCore/HCLoader.cs`) ([ADR 0004](docs/adr/0004-scope-fieldworks-producible-only.md)). Loader-source reading is weaker than a FieldWorks witness (§10); only witnessed test cases are certified. There is no `fieldworks_producible` key in `words.yaml`. Optional `fieldworks_producible_notes` names the `HCLoader.cs` function and line.

A grammar needing an unwritable construct is rewritten to drop it (re-running the C# reference) or removed, unless an open upstream issue/PR is tracked in `status.yaml` (§12). See [docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md) for the full list of disallowed shapes, verdicts, and retired test cases.

**Evidence:** `fieldworks-writable-shapes.tsv` classifies every DTD attribute and element by rule/object kind as `writes`, `metadata`, `never`, `omitted`, or `inert`, citing `HCLoader.cs` lines. `FieldWorksProducibleShapeTests` in `sillsdev/machine` fails any grammar using a `never` or unlisted member, plus the usage-level checks below. Any new construct must be added to `fieldworks-writable-shapes.tsv` with its loader line before a test case may use it.

**Rule order (part of the contract).** A conforming engine runs analysis-by-synthesis in a fixed two-pass cascade:

| Pass | Direction | Per-stratum order |
|---|---|---|
| Analysis (`unapply`) | surface inward | phonological rules unapplied first, then affix templates and morphological rules |
| Lexical lookup | hinge | stripped forms looked up as real lexical entries (`Morpher.Synthesize` starts here) |
| Synthesis (`apply`) | stem outward | morphological rules and affix templates first (mutually recursive), then phonological rules last |

Strata run in declaration order building up and reversed tearing down. Within one stratum, phonology cannot feed morphology in synthesis (and bleeds/inverts symmetrically in analysis); across strata, stratum N's phonological output feeds stratum N+1's morphology. `Stratum/cyclicity` and `phonologicalRuleOrder` are inert because there is no branch point.

**Usage-level and mechanical checks** (enforced by `FieldWorksProducibleShapeTests`):

- **Slot-rule MPR output:** template-slot rules are inflectional (`LoadInflAffixProcessRule`), which never sets `OutMprFeatures`.
- **Uniform `requiredMPRFeatures` on non-inflectional rules:** derivational rules apply one per-MSA list (`FromProdRestrictRC`, `HCLoader.cs:1017`) to every subrule; unclassified/clitic rules add none. Inflectional rules (`IMoInflAffMsa`) also add per-allomorph inflection classes (`HCLoader.cs:1118,1145,1172`), so their subrules may differ.
- **Co-occurrence constraints:** `MorphemeCoOccurrenceRule` and `AllomorphCoOccurrenceRule` must use `type="exclude"` only.
- **`MorphologicalRuleOrder`:** `HCLoader` builds rule-bearing strata as `Unordered` (`HCLoader.cs:240,243,387`; empty `Surface` at `:246` stays `linear`). A `linear` stratum with no listed morphological rule and no active `AffixTemplate` is allowed; any stratum with either must declare `unordered`. (In synthesis, `unordered` feeds template output back through rules; `linear` applies templates once. Ground truth must not depend on `linear` order.)
- **`Environments`:** required-only (`ExcludedEnvironments` is never written), and only at: `RootAllomorph` (both sides, `LoadRootAllomorph`), circumfix (`InsertSegments`+`CopyFromInput`+`InsertSegments`, one environment from prefix left + suffix right, `LoadCircumfixAffixProcessAllomorph`), lone suffix (right side), and lone prefix (left side) (`LoadFormAffixProcessAllomorph`). Infixes, reduplications, and multi-action process rules (`LoadAffixProcessAllomorph`) carry no environments.
- **Plain attribute checks:** slot rules have no `outputPartOfSpeech`; partial stem entries have no POS (`HCLoader.cs:757,817`); partial rules sit in no slot (`:1031`) and have no `outputPartOfSpeech`; stem-name regions are non-empty; no subrule `RequiredHeadFeatures` on circumfix or affix-process rules; no cap on exocompounds; MPR features stay inside the three loader groups (`inflClasses`, `exceptionFeatures`, `lexEntryInflTypes`).

**`omitted` and `inert` values:** round-tripping cannot return them, so test cases drop them unless a word depends on the value as a negative control. Those exceptions are recorded under "XML-only controls" in `docs/fieldworks-cannot-say.md`.

Because the claim is authored, a checker can only falsify it (find a `never` member or banned shape), never certify it without a witness (§10).

## 10. FieldWorks source witnesses

A test case may carry a `fieldworks/` directory holding the LibLCM project backing its §9 claim. It holds *exactly* these 3 entries:

- `fieldworks/project.fwdata`: real FieldWorks project (never hand-edited; `.gitattributes` marks `*.fwdata` binary).
- `fieldworks/WritingSystemStore/*.ldml`: `WritingSystemStore/` holds only `.ldml` files, kept minimal (only top-level `identity`, `layout`, `characters`, `delimiters`, `collations`, `special`; ≤ 64 KiB; shared `generation` date so identical files stay byte-identical; strip CLDR locale data).
- `fieldworks/phonology-mutations.yaml`: `version: 1` manifest of scripted phoneme-inventory counterfactuals.

Suite checks never open `.fwdata` (optional `tools/hc-project/` projects witnesses with vendored `HCLoader`; see [tools/hc-project/README.md](tools/hc-project/README.md)). `scripts/check_fwdata.py` validates directory structure, hashes, and metadata; `scripts/privacy_lint.py` rejects usernames, emails, and local paths in tracked files (stage new files with `git add` before running `suite.py check`).

Consumers must verify `phonology-mutations.yaml`'s `base_sha256` against the SHA-256 of `fieldworks/project.fwdata` before trusting the manifest.

**Witness sidecar TSVs** (kept outside `phonology-mutations.yaml` to preserve its v1 key set):

- `fieldworks-witness-entities.tsv`: minimum counts of `LexEntryRef`, `MoStemMsa`, `MoInflAffMsa`, `PhEnvironment`, and `MoAlloAdhocProhib` in `project.fwdata` for witnesses whose README names `xample-projector author` flags (`--variant-of`, `--msa-copies`, `--env-copies`, `--enclitic-of`).
- `fieldworks-witness-grammars.tsv`: test case id and line-ending-normalised SHA-256 of the `grammar.xml` the witness was authored against. Witnesses predating this file sit in `fieldworks-stale-witnesses.tsv` until regenerated. Never update a hash to mask a grammar edit.
- `fieldworks-witness-meta.tsv`: one row per witness (missing, extra, or malformed rows fail `check_fwdata.py`):

| Column | Format |
|---|---|
| `tool_sha` | 7–40 lowercase hex PanGloss commit of `xample-projector` |
| `expect` | `--expect` passed to `verify-parity`: `every-row` and/or `word=outcome` items joined by `;` |
| `word_timeout_seconds` | positive integer (`--word-timeout-seconds`) |
| `max_memory_mb` | positive integer (`--max-memory-mb`) |
| `outcomes` | non-verified per-word results (`word=outcome` joined by `;`, or `-` for none); outcome is `skip`, `resource-limit`, or `infinite-loop`; every word must exist in `words.yaml` and cover every `word=outcome` in `expect` |
| `source` | provenance of the row |

Unrecoverable values are written `unrecorded` (never guessed), with `unrecoverable: <fields>` in `source` (comma-separated, no spaces, drawn from `tool_sha`, `flags`, `outcomes`). Regenerating a witness replaces its row.

**`phonology-mutations.yaml` v1 vocabulary:**

- Operations: `remove_phoneme` (`guid`, `assert_representations`, `require_unreferenced`), `remove_all_phonemes` (`require_unreferenced`).
- `expect.xample_projection` and `expect.hc_analyses`: literal `same_as_base` only (equal up to LibLCM per-session hvo renumbering, never byte-equality).
- `expect.inferred_segments`: phoneme representations expected to stop being producible.

Consumers must refuse keys or values outside this vocabulary.

## 11. Why-not rows

Why-not rows explain why an engine rejects one **intended analysis** (an ordered morph list) for a word. Separate from parse rows (§2), they use only `grammar.xml` IDs and reference `FailureReason` spellings.

### Where it lives: the `whynot.yaml` sidecar

Optional `whynot.yaml` sits beside `words.yaml` (not hashed by the manifest; validated by `schema/whynot.schema.json` and `scripts/check_words_schema.py`):

```yaml
rows:
  - word: tada
    status: pending                 # pending | asserted
    expect:                         # intended analysis, surface order
      - { morpheme: TA, allomorph: subTa }
      - { morpheme: DA, allomorph: aDa }
    result: rejected                # accepted | rejected
    failure:                        # or failure_any_of: [ ... ]
      kind: adhoc_prohibition
      hc_reason: AllomorphCoOccurrenceRules
      morphs: [ { morpheme: TA, allomorph: subTa }, { morpheme: DA, allomorph: aDa } ]
```

- **IDs:** every morph is `{morpheme, allomorph}` (`MorphemeId` and allomorph/subrule `id` in `grammar.xml`). Optional `entry_guid`/`msa_guid` are unchecked FieldWorks hints. In `failure.morphs`, the partner of `MorphemeCoOccurrenceRules` may omit `allomorph`; `expect` always includes it.
- **Kinds and `hc_reason`:** only the four `hc_reported` kinds are asserted:

| `kind` | Allowed `hc_reason` | Detail fields |
|---|---|---|
| `environment_unmet` | `Environments` | `environment: {allomorph_id, index?}` (tests omit `index`) |
| `adhoc_prohibition` | `AllomorphCoOccurrenceRules`, `MorphemeCoOccurrenceRules` | `morphs: [primary, partner]` |
| `stem_name` | `BoundRoot`, `RequiredStemName`, `ExcludedStemName` | `stem_name`, `morphs: [root]` |
| `feature_clash` | `RequiredSyntacticFeatureStruct`, `RequiredMprFeatures`, `ExcludedMprFeatures`, `ObligatorySyntacticFeatures` | `features: [{path, required, actual}]` |

- **Not asserted:** `context`, positions, prose, and engine-specific fields.
- **First failure only:** validity checks short-circuit, so `expect` must pin one derivation (`failure_any_of` lists accepted first failures for that same derivation).

### How a runner reports it

Adapters supporting why-not declare capability `why-not` (never in `requires`) and implement:

```
<engine-binary> why-not <grammar> <queries.jsonl> <output.jsonl>
```

Each query line is `{"word": ..., "expect": [{"morpheme": ..., "allomorph": ...}, ...]}`. Each output line (`schema/whynot-output.schema.json`, any order, keyed by `word` + `expect`) has:

- `word`, `expect`: echoed from the query (may be empty for a malformed query line).
- `result`: `rejected`, `accepted`, or `unknown`.
- `failure`: present iff `result` is `rejected` (any `kind` string allowed; the four test-case kinds require the detail fields above).
- `stop`: `{reason, note?}`, required iff `result` is `unknown` (work cap, timeout, unknown id, unparseable input).
- `notes`: optional free text. Extra fields (`plain`, `position`, `provenance`, `context`, `analysis`, `schema`, etc.) are allowed and ignored.

Native engine formats (e.g., PanGloss `report-v1`) stay out of scope; runners map to this contract.

### Comparison

- `pending` rows are never compared.
- `asserted` rows pass iff `result` matches and, for `rejected`, `failure.kind` and every stated field match as a deep subset (`hc_reason` equal; `morphs` ordered list; `environment`/`stem_name` values; `features` set). Omitted fields/sub-fields are skipped (`environment` without `index` checks `allomorph_id`; partner without `allomorph` checks `morpheme`). `failure_any_of` passes if any entry matches.
- `unknown` fails an `asserted` row, reported distinctly as an engine limitation.
- Extra output fields are ignored.
- Promote `pending` to `asserted` only after inspecting the reference engine's why-not output against the grammar; record the build in `whynot.yaml`'s header (not `words.yaml`).

## 12. Exceptions: `status.yaml`

`words.yaml` holds the contract answer ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md), amending [ADR 0002](docs/adr/0002-reference-is-the-only-source-of-expected-results.md) and [ADR 0011](docs/adr/0011-consumers-implement-the-intended-answer.md)). Tracked departures from the contract live in `status.yaml` at the suite root (`schema/status.schema.json`, [ADR 0007](docs/adr/0007-exceptions-live-in-status-yaml.md), amending [ADR 0001](docs/adr/0001-aspirational-upstream-fixtures.md)):

```yaml
version: 2
exceptions:
  - case: edge-cases/affix-multiple-application
    kind: pending-upstream             # pending-upstream (whole-case) | engine-deviation (word row)
    ref: sillsdev/FieldWorks#1263      # owner/repo#number | jira:KEY-123
    ref_type: pr                       # pr | issue
    head: 0ead571c65df55e88525fe19a1a20e1d1ffe0054   # PR only: full 40-hex commit
    affects: loader                    # engine | loader
    reason: one line
    shapes: [derivational-rule/subrule/RequiredEnvironments]  # optional, loader whole-case only
  - case: edge-cases/deletion-cells-affix
    word: pa
    variant: del-reapps-two            # optional, word row only
    kind: engine-deviation
    engine: hermitcrab                 # required on word rows
    ref: sillsdev/machine#679
    ref_type: issue
    affects: engine
    reason: one line
    actual: "PA|pa"                    # required on word rows: `no parse` or sorted "; "-joined signatures
```

- **Contract-first `words.yaml`** ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)): every word in `words.yaml` holds the contract answer directly. A HermitCrab `engine-deviation` word row records HermitCrab's current `actual` output beside `words.yaml` so `hc-conformance` keeps passing on known bugs and flags `XPASS` when a fix lands.
- **`kind` and `affects`:** `pending-upstream` (whole-case only) covers unmerged upstream dependencies (ADR 0001); `engine-deviation` (word row only) covers HermitCrab's current departures from `words.yaml`. Other consumers (such as PanGloss) track their own temporary deviations in their own repository (ADR 0007, ADR 0016). Whole-case `affects: engine` skips the test case unless the engine includes `head`. `affects: loader` runs normally on engines and exempts listed never-written shapes in the producibility gate while the `sillsdev/FieldWorks` row is open (offline counts as open). Word rows never skip.
- **`variant`:** word-row only; grades that named variant (§8) instead of the default run. `actual` must differ from that variant's contract answer in `words.yaml`. Default rows remain unkeyed.
- **`shapes`:** whole-case `affects: loader` only; each entry is a `fieldworks-writable-shapes.tsv` key `<kind>/<member>` or a named check (`check/language-foot-features`, `check/mpr-feature-groups`). Without `shapes`, all never-written shapes in the case are exempt. Enforced by `allows_never_shape(entries, shape)` in `scripts/upstream.py`.
- **States (`scripts/upstream.py`):** git ancestry first, then `gh` (or Jira when `JIRA_URL` + `JIRA_PAT_TOKEN`, or `JIRA_USERNAME` + `JIRA_API_TOKEN`, are set). States: `satisfied`, `pending` (includes unchecked Jira and closed `NOT_PLANNED` `affects: engine` `engine-deviation` issues carrying a valid `Owner ruling:`), `merged`, `closed-unmerged`, `issue-closed`, `rejected` (Jira Won't Fix/Won't Do).
- **Commands:** `python3 scripts/suite.py status [--strict]` (`--strict` fails on `merged`, `closed-unmerged`, `issue-closed`, `rejected`); `python3 scripts/suite.py check` validates schema, `actual` format/difference, `variant`, and `shapes`.
- **Consumer grading:** every engine is graded directly against `words.yaml` ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)), except `Won't fix:` rows below.
- **`Owner ruling: <URL>`** ([ADR 0012](docs/adr/0012-rulings-for-reference-defect-rows.md), amended by [ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)): required in `reason` when the contract answer in `words.yaml` chooses between defensible behaviours; URL must be `https://github.com/<owner>/<repo>/issues/<N>#issuecomment-<digits>` matching `ref`. Used for unset-feature rules ([ADR 0015](docs/adr/0015-incremental-phonology-unset-features.md), `sillsdev/machine#751`).
- **`Won't fix: <URL>`** ([ADR 0014](docs/adr/0014-declined-rules.md)): marks an `engine-deviation` row caused only by a declined rule shape (§15); validated like `Owner ruling:`. Consumers pass whether they return the contract answer or `actual`.

## 13. Generated no-parse words: `generated_no_parse`

Probes over all short strings in a small alphabet use `generated_no_parse` in `words.yaml` rather than enumerating failing words (`schema/words.schema.json`, [ADR 0009](docs/adr/0009-repo-commits-authored-files-only.md)):

```yaml
generated_no_parse:
  - alphabet: [a, p, t, s]
    max_length: 5            # min_length optional, default 1
    note: "C# e63b8863 returns no analysis."
    exercises: ["RewriteRule Iterative (epenthesis/deletion/feature/expansion/merge)"]
```

- **Meaning:** every string of length `min_length..max_length` over `alphabet` absent from `words` has `expect_fail: true`, the rule's `note`, and its `exercises`. It never generates `parses`, `expect_skip`, or `blocked_by` (ADR 0002).
- **Expansion (`expand_words` / `python3 scripts/suite.py expand <test case>`):** listed `words` in file order, then each rule in file order: lengths ascending, alphabet order with first symbol varying slowest; already-seen words are skipped. Symbols are distinct strings; quote YAML non-strings like `"1"`, `"yes"`, `"on"`, `"+"`. Strings are compared by exact UTF-8 code points (no normalisation, case folding, or trimming).
- **Limits:** max 100,000 words per rule before subtracting listed words; `min_length <= max_length`. Consumers that do not support `generated_no_parse` must refuse the test case.

## 14. Behaviour labels: `exercises`

Every word names the single behaviour it pins ([ADR 0008](docs/adr/0008-value-is-detection.md)) via `exercises`, a list of labels:

- **Vocabulary:** top-level labels from `constructs.txt`, or child labels `Parent > child` (chainable) from `labels.tsv`. Each `labels.tsv` line records the existing labels it was checked against and its meaning. Child labels credit their parent automatically.
- **Exactly one distinct label per word:** the union of a word's and its parses' labels has size 1. Failing/skipped words label the word. A `generated_no_parse` rule requires `exercises` with exactly 1 label (split rules if spanning multiple behaviours). Variants (`variants:`) are not labelled.
- **Checks and output:** `python3 scripts/suite.py check` rejects unknown labels, missing parents/checked labels, unused `labels.tsv` entries, and counts other than 1. `python3 scripts/suite.py labels [label]` reports counts or words; `generate` writes derived `labels.csv` (`label, test case, word, words, source`; generated rules emit one row with source `generated`), never committed (ADR 0009).

## 15. Declined rules: `declined-rules.tsv`

Declined rules are phonological rule shapes parsers need not support ([ADR 0014](docs/adr/0014-declined-rules.md)): `insert-many` (empty input, 2+ output sounds), `change-many-overlap` (2+ sounds to 2+ sounds that can self-overlap in output, or input if simultaneous), and `merge-overlap` (simultaneous 2+ sounds to 1 with self-overlapping input). Only active rules named by an active stratum with an active subrule are listed.

- `declined-rules.tsv`: header + TSV rows `case`, `rule` (`PhonologicalRule` `id`), `shape`.
- `declined-shapes.tsv`: `shape`, `looks_like`, `reason`, `alternative`, `request_url`.
- `python3 scripts/suite.py fix` writes both; `suite.py check` fails when stale.

A conforming consumer reports every listed rule (`warning` or `error`), reports no unlisted rule, and still loads and parses normally via:

```
<engine-binary> rule-diagnostics <grammar> <output.tsv>
```

`<output.tsv>` has one 4-column TSV line per declined rule (empty if none): `rule`, `severity` (`warning` or `error`), `shape`, `message`. `message` states that the shape is unsupported, gives an alternative, and contains the shape's `request_url` (only the URL is compared verbatim). Exit 0 when the grammar loads.

Run `python3 scripts/compare_declined.py [--capabilities LIST] [--timeout SECONDS] <engine-binary>` (default `--capabilities phonology`, `--timeout 60`; output must be UTF-8). The reference C# HermitCrab lacks `rule-diagnostics` and emits no diagnostic (known state, not a failing gate).
