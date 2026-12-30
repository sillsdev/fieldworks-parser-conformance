# The conformance suite: documentation

These documents ship with the test cases because consumers (sillsdev/machine and PanGloss) clone this repository at a pinned commit and receive nothing outside it.

The suite holds only what a real FieldWorks project can produce. The rule and the omitted constructs are in [what FieldWorks cannot say](fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it).

## By reader

### New here

| | |
|---|---|
| [../README.md](../README.md) | front page: what the suite is, the three projects, and a quick start |
| [deciding.md](deciding.md) | what to do with a grammar, word or parser difference |
| [how-it-works.md](how-it-works.md) | how FieldWorks projects into HermitCrab, how parsing runs, real-project usage, and repo boundaries |
| [what-it-is.md](what-it-is.md) | the suite, the test case contract, and the two-file format |
| [../GLOSSARY.md](../GLOSSARY.md) | canonical terms used in the suite |
| [grammars.md](grammars.md) | every grammar in the suite, one line each, grouped by area, and which engines run which |
| [features.md](features.md) | "can it do this for my language?": questions, each with a word, the rules that build it and often a refused word |
| [behaviours.md](behaviours.md) | every behaviour label the suite tests, grouped by construct, with examples, reference defects, and declined shapes |

### Implementing an engine

Implementing an engine requires only `PROTOCOL.md` (which includes the declined-rule diagnostic contract from ADR 0014): your obligation is to produce the same parses for each test case's `grammar.xml` and words and emit the required diagnostics.

| | |
|---|---|
| [PROTOCOL.md](../PROTOCOL.md) | the adapter contract an engine implements |
| [rule-order.md](rule-order.md) | the rule-order contract, strata, and the engine cascade |
| [adr/0014-declined-rules.md](adr/0014-declined-rules.md) | rule shapes parsers need not support ("won't fix") and the required diagnostic |
| [adr/0015-incremental-phonology-unset-features.md](adr/0015-incremental-phonology-unset-features.md) | incremental phonology: phonemes without a feature do not fail rules naming it |

Measurements of how complete the test case set is (counterfactual census, interface inventory, severance sweep, interaction chains, data-flow obligations) were computed by running sillsdev/machine's HermitCrab engine (sillsdev/machine#480). They live outside this repository, and engines are never measured against them.

### Consuming the suite

| | |
|---|---|
| [consuming.md](consuming.md) | who uses the suite, how they pin it, what passing means, and the manifest and test case files |
| [grammars.md](grammars.md) | the six-language table, every test case, and the XAmple subset |
| [../stress/README.md](../stress/README.md) | the 18 stress grammars and what their expected output means |

### Contributing

Read [AGENTS.md](../AGENTS.md) first. It opens with the expected-results rule and "extend before adding".

| | |
|---|---|
| [CONTRIBUTING.md](../CONTRIBUTING.md) | growth policy and how to run the checks |
| [AGENTS.md](../AGENTS.md) | extend first, how changes land, what to run before you push, and where each topic lives |
| [files-and-tools.md](files-and-tools.md) | derived files, hand-edited allowlists, and tools outside the checks |
| [witnesses.md](witnesses.md) | the `fieldworks/` witness rules |
| [truncation-companions.md](truncation-companions.md) | the three truncation edge cases derived from one grammar |

Rationale documents for individual test case groups: [final-template-partial-discriminators.md](final-template-partial-discriminators.md), [final-template-partial-root.md](final-template-partial-root.md), [shared-template-unconstrained-suffix.md](shared-template-unconstrained-suffix.md), [template-category-sharing.md](template-category-sharing.md), [irregular-variant-overgeneration.md](irregular-variant-overgeneration.md), and [parser-settings-variants.md](parser-settings-variants.md).

### Auditing

| | |
|---|---|
| [fieldworks-cannot-say.md](fieldworks-cannot-say.md) | the producibility rule, the round-trip standard, the table of what FieldWorks cannot say, and a verdict on each row |
| [projecting-witnesses-on-linux.md](projecting-witnesses-on-linux.md) | projecting a FieldWorks witness to HermitCrab XML on Linux (`tools/hc-project/`, `vendor/fieldworks/`) |
| [engine-only-fixture-retirement.md](engine-only-fixture-retirement.md) | the 25 test cases still removed for needing a construct FieldWorks cannot produce (seven more were restored), and which construct |
| [../tools/pair-grid/README.md](../tools/pair-grid/README.md) | systematic pair-grid testing of two-step rule interactions |

`.fwdata` witnesses and XAMPLE comparison are produced and run by [PanGloss](https://github.com/sillsdev/PanGloss)'s `xample-projector` tool, which stays in PanGloss; this repo stores the witnesses and its checks never open them. An optional tool, `tools/hc-project/`, projects a witness to HermitCrab XML on Linux with a vendored copy of FieldWorks' `HCLoader` ([projecting-witnesses-on-linux.md](projecting-witnesses-on-linux.md)).

## Directory map

```
languages/<name>/    grammar.xml + words.yaml   # 6 typologically selected synthetic languages
edge-cases/<name>/   grammar.xml + words.yaml   # 140 focused micro-grammars for things no shared grammar hosts
stress/              18 timing and optimisation-parity grammars (not conformance; see stress/README.md)
                     docs/grammars.md and that README list each; the derived stress manifest hashes them
docs/grammars.md     one line for every fixture above; scripts/check_grammars_md.py keeps it complete
dead-rules-allowed.tsv  rules a fixture declares on purpose that no word exercises, with the reason
unused-allowed.tsv   other grammar elements no word reaches (natural classes, segments, entries ...), with the reason
duplicate-boundaries-allowed.tsv  test cases that hold two boundaries with one representation on purpose, with the reason
compound-joins-allowed.tsv        compound rules that do not insert exactly one `+` between their parts, with the reason
double-listed-allowed.tsv         test cases that still list a rule on a stratum and in a slot, awaiting a ruling, with the reason
declined-rules.tsv   committed derived list of every declined rule by test case (ADR 0014)
declined-shapes.tsv  committed derived table of declined shapes, alternatives, and issue URL (ADR 0014)
constructs.txt       the top level of the behaviour-label vocabulary, which `exercises:` values are drawn from
labels.tsv           the child levels of that vocabulary, each with the labels it was checked against
fieldworks-writable-shapes.tsv  the census of which DTD members HCLoader.cs writes (see below)
fieldworks-witness-refusals.tsv  the test cases with no FieldWorks witness, each with the `author` refusal that explains it
HermitCrabInput.dtd  the published grammar DTD (the authoritative copy)
schema/              Draft 2020-12 contracts for the authoring and product formats
generated/           untracked: the manifests, coverage.csv, rules.csv and core-tier.txt that `scripts/suite.py generate` writes
parity-check.py      the engine-free migration parity proof
scripts/             the checks CI runs
tools/               generation-truth, hc-project, and pair-grid (outside suite.py check)
PROTOCOL.md          the adapter contract
reference.commit     the one engine build the ground truth comes from
AGENTS.md            how to change the suite
CONTRIBUTING.md      the growth policy and how to run the checks
```

The 18 timing grammars in `stress/` are listed in that directory's README and in `docs/grammars.md`. The conformance manifest omits them; the derived stress manifest hashes them in the same layout.
Only `affix-edge-environments`, `athabaskan-prefix-complex`, `bantu-extension-chain`, `bantu-extension-required-slot`, `derivation-chain-homophone-roots`, `early-lexicon-agglutinative`, `excluded-cooccurrence`, `prefix-class-density`, `required-template-slot`, `stem-edge-gating-austronesian-nasal-prefix`, `stem-edge-gating-bantu-concord` and `stem-edge-gating-zero-allomorphs` of the 18 have a FieldWorks witness so far; the rule and expected-output meaning are in `stress/README.md`.
