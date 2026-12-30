# Documentation index

Consumers (`sillsdev/machine` and PanGloss) clone this repository at a pinned commit, so these documents travel with the test cases.

The suite holds only grammars a real FieldWorks project can produce ([what FieldWorks cannot say](fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it)).

## By reader

### New here

| Document | Status | What it covers |
|---|---|---|
| [../README.md](../README.md) | Active | front page: what the suite is, the four projects, audience routing, and a quick start |
| [deciding.md](deciding.md) | Active | what to do with a grammar, word, or parser difference |
| [how-it-works.md](how-it-works.md) | Active | how FieldWorks projects into HermitCrab, how parsing runs, real-project usage, and repo boundaries |
| [what-it-is.md](what-it-is.md) | Active | the suite, the test case contract, and the two-file format |
| [../GLOSSARY.md](../GLOSSARY.md) | Active | canonical terms used in the suite |
| [grammars.md](grammars.md) | Active (generated tier block & tags) | every grammar in the suite, one line each, grouped by area, and which engines run which |
| [features.md](features.md) | Generated | "can it do this for my language?": questions, each with a word, the rules that build it, and often a refused word |
| [behaviours.md](behaviours.md) | Generated | every behaviour label the suite tests, grouped by construct, with examples, reference defects, and declined shapes |

### Implementing an engine

Engine adapters follow `PROTOCOL.md` (which includes the declined-rule diagnostic contract from ADR 0014), together with the rule-order contract and ADRs 0014 and 0015 below: produce the same parses for each test case's `grammar.xml` and words and emit the required diagnostics.

| Document | Status | What it covers |
|---|---|---|
| [PROTOCOL.md](../PROTOCOL.md) | Active | the adapter contract an engine implements |
| [rule-order.md](rule-order.md) | Active | the rule-order contract, strata, and the engine cascade |
| [adr/0014-declined-rules.md](adr/0014-declined-rules.md) | Active | rule shapes parsers need not support ("won't fix") and the required diagnostic |
| [adr/0015-incremental-phonology-unset-features.md](adr/0015-incremental-phonology-unset-features.md) | Active | incremental phonology: phonemes without a feature do not fail rules naming it |

Measurements of how complete the test case set is (counterfactual census, interface inventory, severance sweep, interaction chains, data-flow obligations) come from running sillsdev/machine's HermitCrab engine (sillsdev/machine#480). Those measurements live outside this repository, and engines are not graded against them.

### Consuming the suite

| Document | Status | What it covers |
|---|---|---|
| [consuming.md](consuming.md) | Active | who uses the suite, how they pin it, what passing means, and the manifest and test case files |
| [grammars.md](grammars.md) | Active | the six-language table, every test case, and the XAmple subset |
| [../stress/README.md](../stress/README.md) | Active | the 18 stress grammars and what their expected output means |

### Contributing

Read [AGENTS.md](../AGENTS.md) first for the expected-results rule and extend-before-adding policy.

| Document | Status | What it covers |
|---|---|---|
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Active | growth policy and how to run the checks |
| [AGENTS.md](../AGENTS.md) | Active | extend first, how changes land, what to run before you push, and where each topic lives |
| [files-and-tools.md](files-and-tools.md) | Active | derived files, hand-edited allowlists and witness metadata TSVs, and tools outside the checks |
| [witnesses.md](witnesses.md) | Active | the `fieldworks/` witness rules |
| [feature-picks.tsv](feature-picks.tsv) | Active (data) | example-word picks feeding generated `features.md` and `behaviours.md` |
| [renames.tsv](renames.tsv) | Active (data) | log of renamed, merged, and deleted test case IDs |

### Auditing

| Document | Status | What it covers |
|---|---|---|
| [fieldworks-cannot-say.md](fieldworks-cannot-say.md) | Active | the producibility rule, the round-trip standard, the table of what FieldWorks cannot say, and a verdict on each row |
| [projecting-witnesses-on-linux.md](projecting-witnesses-on-linux.md) | Active | projecting a FieldWorks witness to HermitCrab XML on Linux (`tools/hc-project/`, `vendor/fieldworks/`) |
| [../tools/pair-grid/README.md](../tools/pair-grid/README.md) | Active | systematic pair-grid testing of two-step rule interactions |

`.fwdata` witnesses and XAMPLE comparison are produced and run by [PanGloss](https://github.com/sillsdev/PanGloss)'s `xample-projector` tool, which stays in PanGloss; this repo stores the witnesses and its checks never open them. An optional tool, `tools/hc-project/`, projects a witness to HermitCrab XML on Linux with a vendored copy of FieldWorks' `HCLoader` ([projecting-witnesses-on-linux.md](projecting-witnesses-on-linux.md)).

### Architecture decision records (`docs/adr/`)

| ADR | Title |
|---|---|
| [0001](adr/0001-aspirational-upstream-fixtures.md) | Test cases may be pending upstream for Machine and FieldWorks |
| [0002](adr/0002-reference-is-the-only-source-of-expected-results.md) | The reference is the only source of expected results |
| [0003](adr/0003-reference-commit-may-be-unmerged.md) | The reference commit may be an unmerged Machine commit |
| [0004](adr/0004-scope-fieldworks-producible-only.md) | Scope: only grammars FieldWorks can produce; XAmple is out |
| [0005](adr/0005-consumer-contract-and-test-case-identity.md) | The consumer contract and test case identity |
| [0006](adr/0006-comparison-semantics.md) | Comparison: a multiset of analyses keyed by signature |
| [0007](adr/0007-exceptions-live-in-status-yaml.md) | Exceptions live in one `status.yaml` |
| [0008](adr/0008-value-is-detection.md) | A test case is valued by what it detects |
| [0009](adr/0009-repo-commits-authored-files-only.md) | The repo commits authored files only; no-parse words may be generated |
| [0010](adr/0010-bad-data-cases.md) | Bad-data cases: the grammar as the project holds it |
| [0011](adr/0011-consumers-implement-the-intended-answer.md) | Consumers implement the intended answer, not the reference defect |
| [0012](adr/0012-rulings-for-reference-defect-rows.md) | A reference-defect row that chooses between defensible behaviours cites a ruling |
| [0013](adr/0013-every-unwritable-shape-has-a-verdict.md) | Every shape FieldWorks cannot write has a verdict |
| [0014](adr/0014-declined-rules.md) | Some rule shapes are declined, and a parser says so |
| [0015](adr/0015-incremental-phonology-unset-features.md) | Incremental phonology: phonemes without a feature do not fail rules naming it |

### Historical notes

These files are kept in place to preserve existing links. Merged or retired notes describe historical IDs or scratch names, not active directory paths.

| Document | Status | Note |
|---|---|---|
| [engine-only-fixture-retirement.md](engine-only-fixture-retirement.md) | Historical | decision record for the 29 test cases retired for needing a construct FieldWorks cannot produce (seven more were restored) |
| [final-template-partial-discriminators.md](final-template-partial-discriminators.md) | Active rationale | matches `edge-cases/final-template-partial-discriminators` |
| [template-category-sharing.md](template-category-sharing.md) | Active rationale | matches `edge-cases/template-category-sharing` |
| [parser-settings-variants.md](parser-settings-variants.md) | Reference note | overview table of named `variants` (no single directory) |
| [truncation-companions.md](truncation-companions.md) | Historical / group note | three truncation cells derived from one grammar |
| [final-template-partial-root.md](final-template-partial-root.md) | Merged | now cell `root` of `edge-cases/final-template-partial-reachability` |
| [shared-template-unconstrained-suffix.md](shared-template-unconstrained-suffix.md) | Merged | now cell `sharedsuffix` of `edge-cases/optional-template-composite` |
| [irregular-variant-overgeneration.md](irregular-variant-overgeneration.md) | Retired | scratch record, not an active test case |

## Directory map

```
languages/<name>/    grammar.xml + words.yaml   # 6 typologically selected synthetic languages
edge-cases/<name>/   grammar.xml + words.yaml   # 137 focused micro-grammars for things no shared grammar holds
stress/              18 timing and optimisation-parity grammars (not conformance; see stress/README.md)
                     docs/grammars.md and that README list each; the derived stress manifest hashes them
docs/grammars.md     one line for every test case above; scripts/check_grammars_md.py keeps it complete
docs/adr/            architecture decision records (0001-0015), indexed above
docs/feature-picks.tsv  curated example-word picks feeding generated docs/features.md and docs/behaviours.md
docs/renames.tsv     renamed, merged, and deleted test case IDs
status.yaml          central exception registry (reference-defect and pending-upstream rows; ADR 0007)
dead-rules-allowed.tsv  rules a test case declares on purpose that no word exercises, with the reason
unused-allowed.tsv   other grammar elements no word reaches (natural classes, segments, entries ...), with the reason
duplicate-boundaries-allowed.tsv  test cases that hold two boundaries with one representation on purpose, with the reason
compound-joins-allowed.tsv        compound rules that do not insert exactly one `+` between their parts, with the reason
double-listed-allowed.tsv         test cases that still list a rule on a stratum and in a slot, awaiting a ruling, with the reason
declined-rules.tsv   committed derived list of every declined rule by test case (ADR 0014)
declined-shapes.tsv  committed derived table of declined shapes, alternatives, and issue URL (ADR 0014)
constructs.txt       the top level of the behaviour-label vocabulary, which `exercises:` values are drawn from
labels.tsv           the child levels of that vocabulary, each with the labels it was checked against
fieldworks-writable-shapes.tsv  the census of which DTD members HCLoader.cs writes
fieldworks-witness-refusals.tsv  the test cases with no FieldWorks witness, each with the `author` refusal that explains it
fieldworks-witness-grammars.tsv  SHA-256 of the grammar.xml each witness was authored against
fieldworks-stale-witnesses.tsv   pre-existing witnesses awaiting regeneration into fieldworks-witness-grammars.tsv
fieldworks-witness-entities.tsv  minimum entity counts for witnesses authored with projector flags
fieldworks-witness-meta.tsv      tool sha, verify-parity flags, outcomes, and source for each witness
HermitCrabInput.dtd  the published grammar DTD (the authoritative copy)
schema/              Draft 2020-12 contracts for the authoring and product formats
generated/           untracked: the manifests, coverage.csv, rules.csv and core-tier.txt that `scripts/suite.py generate` writes
parity-check.py      the engine-free migration parity proof
scripts/             the checks CI runs
tools/               generation-truth, hc-project, and pair-grid (outside suite.py check)
PROTOCOL.md          the adapter contract
reference.commit     the one engine build the ground truth comes from
AGENTS.md            how to change the suite
CLAUDE.md            delegates directly to AGENTS.md
CONTRIBUTING.md      the growth policy and how to run the checks
LICENSE              MIT license
NOTICE               attribution notices
THIRD-PARTY-NOTICES.md  third-party license notices
```

The 18 timing grammars in `stress/` are listed in that directory's README and in `docs/grammars.md`. The conformance manifest omits them; the derived stress manifest hashes them in the same layout.
12 of the 18 stress grammars have a FieldWorks witness so far; [stress/README.md](../stress/README.md) lists which ones and explains the expected output.
