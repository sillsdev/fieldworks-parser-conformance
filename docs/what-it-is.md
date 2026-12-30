# What this suite is

This repository is an engine-agnostic conformance suite for morphological and phonological parsers: a set of grammars and words with pre-computed answers. The engines that consume it (sillsdev/machine's C# HermitCrab and PanGloss) keep their own coverage measurements outside this repository. For how FieldWorks and HermitCrab parse words, see [how-it-works.md](how-it-works.md).

The suite covers only grammars a real FieldWorks project can produce. Constructs FieldWorks cannot produce stay out of the suite; [what the XML can say but FieldWorks cannot, so we do not test it](fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it) lists them. [grammars.md](grammars.md) lists every test case with a line about what it exercises.

## Shape

```
languages/<name>/    grammar.xml + words.yaml   # typologically selected synthetic languages
edge-cases/<name>/   grammar.xml + words.yaml   # micro-grammars for things no shared grammar holds
stress/              timing and optimisation-parity grammars (not counted as conformance)
HermitCrabInput.dtd  the published grammar DTD (the authoritative copy)
schema/              JSON Schema for words.yaml and the manifest
generated/           the schema-versioned (untracked) JSON manifest a consumer imports, and a separate stress manifest
scripts/             the checks CI runs, and the manifest generator
PROTOCOL.md          the adapter contract: CLI shape, TSV format, signature algorithm
```

Today the conformance manifest lists 143 test cases (6 in `languages/`, 137 in `edge-cases/`) with 21284 words (sum of `caseCount`, excluding variant rows). That exceeds the 6607 `- word:` lines in the YAML because variant blocks repeat words and generated no-parse words have no YAML line. Generate the manifest with `python3 scripts/suite.py generate`; it is never committed.

## The test case contract: two authored files

Every test case has two authored files:

- `grammar.xml`: a `HermitCrabInput` XML document validated against `HermitCrabInput.dtd`. It is the authoritative grammar (parts of speech, phonological feature system, character definitions, strata, morphological and phonological rules) and the reference representation that the C# reference read to produce every case's ground truth. An engine that cannot consume XML directly names an alternate grammar representation (`PROTOCOL.md` section 6); `grammar.xml` remains the source of truth either way.
- `words.yaml`: the single canonical authored format for ground truth. Front matter (`language`, `inspired_by`, `sources`, `requires`, optionally `budget_ms` and `expect_crash`) is followed by a `words` list with one entry per case, validated against `schema/words.schema.json` (`hc-conformance-words/v1`).

The only generated artifact is `hc-conformance-manifest.v2.json` (`schema/conformance-manifest.schema.json`). It records provenance and integrity, not ground truth: each entry has `fixtureId`, `category`, `displayLanguage`, both files' paths and SHA-256 hashes, `caseCount`, and `expectedCrash`. Consumers discover test cases and verify integrity from the manifest, then read `grammar.xml` and `words.yaml` directly so YAML comments stay intact.

## What a case is

A case is one entry in `words.yaml`'s `words` list: a literal word string, a `note` explaining what it pins, and exactly one of three outcomes. The simplest case is a bare-root control with one parse:

```yaml
- word: ka
  note: Bare head root, number=sg, class=a.
  parses:
    - signature: "KA|ka"
      rules: []
```

A case exercising more machinery has a longer `rules:` chain and its own `gloss`:

```yaml
- word: menulik
  note: >-
    TULIK + mrNPfx: underlying "meN+tulik" -- the placeholder nasal assimilates to alveolar "n"
    ..., then the now-real "n" triggers prObstruentDeletion ... -- "mentulik" -> "menulik".
  parses:
    - signature: "NPFX+TULIK|menulik"
      rules: [mrNPfx, prNasalAssimAlveolar, prObstruentDeletion]
```

(`edge-cases/compounding-breadth/words.yaml`, `edge-cases/mpr-gated-exception/words.yaml`.)

A word with more than one distinct analysis lists multiple entries under `parses:`. The signature algorithm (`PROTOCOL.md` section 3) treats a word's full analysis set as a multiset of `<morpheme-chain>|<shape>` strings, so ambiguity appears directly as multiple list items.

Per-parse fields: `signature` and `rules` are required (`rules` is the traced list of rule ids the reference applied, checked against a live trace). `gloss` is optional prose; `exercises` optionally names which behaviours (`constructs.txt` vocabulary) this specific parse demonstrates, distinct from the word-level `exercises` naming what the word as a whole demonstrates; `guess` marks a parse only reachable via root guessing (see below).

Two more per-word fields:

- `neutralizes`: names a construct (an id from the grammar) whose deactivation this word observes. A word can observe a deactivation either by failing (paired with `blocked_by`) or by parsing differently once the construct is gone; the schema admits either outcome.
- `claims`: a word's declaration that it witnesses one specific cell of an obligation matrix kept by a consuming engine. The suite does not define the matrix; a consumer that keeps one checks the claim against its own ledger.

## `expect_fail`, `expect_skip`, and `expect_crash`

Three ways a word's expected outcome can be no parse:

| | means | reference status | schema constraint |
|---|---|---|---|
| `expect_fail: true` | well-formed input, the grammar legitimately produces zero analyses | `ok`, signature `-` | `parses` must be empty; if paired with `blocked_by`, names the rule(s) responsible |
| `expect_skip: true` | the word contains a character the grammar's character-definition table never declares | `SKIPPED` | `parses` must be empty; mutually exclusive with `expect_fail` |
| `expect_crash: true` (test-case level) | the reference itself did not complete (it crashed while loading or parsing) | no result row at all, only a `STARTED` sentinel | test case must declare exactly one case |

`expect_fail` and `expect_skip` are both legitimate outcomes for the harness, and the schema refuses a word marked as both: an engine returning `SKIPPED` where `ok`/`-` was expected (or vice versa) is a status mismatch. One `expect_skip` case is `edge-cases/loader-pattern-shapes/words.yaml`'s word `bit`: `"i"` is never declared in that grammar's character table, so the C# reference throws `InvalidShapeException`, and the test case pins `SKIPPED` to record that difference.

For an `expect_crash` test case, the engine under test must also crash (not necessarily with the same exception) to pass, reproducing the reference's crash. Crashing without `expect_crash` set is always a fail; returning a normal result when `expect_crash` is set is also a fail, even when the engine's behavior is cleaner than the reference's. `PROTOCOL.md` section 2 notes that this pins an implementation limit of the reference, not a linguistic fact. One test case uses it today (`edge-cases/simultaneous-epenthesis-cascade`, per the manifest's `expectedCrash` field), and it keeps its `words.yaml` to a single word because nothing after a crash is ever reached.

One more test-case-level field is `budget_ms`, present only on `edge-cases/deep-optional-affix-nesting/words.yaml` (`budget_ms: 15000`). It sets a wall-clock ceiling for a pathological word whose correct answer is a large but tractable analysis set (924 distinct analyses for one word). A test case with `budget_ms` is excluded from a default self-check run and exercised only with `--include-pathological`, because it is deliberately slow.

`status.yaml` tracks exceptions to reference output, including `reference-defect` rows with an `intended` answer consumers must match ([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)). Declined rule shapes ("won't fix for now") are listed in the committed derived files `declined-rules.tsv` and `declined-shapes.tsv`; any `status.yaml` row caused only by a declined shape has `Won't fix: <URL>` in `reason`, and consumers are not graded on `intended` for it ([ADR 0014](adr/0014-declined-rules.md)).

## The `guess` parse, and its adapter-mode gap

A parse marked `guess: true` is only reachable through `Morpher`'s root-guessing path (`LexicalGuess`), which the CLI's `batch` command has no flag to enable. A `guess: true` parse can therefore be checked only by the harness's in-process self-check mode, never by an external adapter driven through the documented `batch` contract. Adapter-mode materialization omits any word with a `guess: true` parse from the generated `words.txt`/`expected.tsv` entirely, so those words are asserted by self-check only (`languages/polysynthetic-stratal-derivation-chain/words.yaml` has a worked example: a guessed shape reachable at two different strata renders as the same signature listed twice, because a signature multiset does not dedupe).

## `languages/` versus `edge-cases/`

The corpus is split into two directories that answer different questions.

`languages/` holds 6 dense synthetic grammars, each simulating a distinct typological profile (invented lexemes and segment inventories, with no orthographic claim about any real language) where ordinary words exercise several constructs at once. See [grammars.md](grammars.md) for the full six-language table. Realistic grammars carry most of the suite's coverage weight, as measured by sillsdev/machine, and edge cases cover what realistic grammars cannot hold.

`edge-cases/` holds 137 micro-grammars for things no shared, realistic grammar can hold cleanly: loader/XML-semantics probes (`loader-pattern-shapes`), an `expect_crash` pin, a `budget_ms` pathological stress case, and allomorphy or rewrite pins whose exact rule shape would not occur in a naturalistic grammar (for example `mpr-gated-exception`'s isolated MPR-feature exclusion). Each is narrow, and most declare `requires: []` or a short purpose-built grammar, because its job is to pin one specific hazard.

Put constructs that can occur naturally into a `languages/` grammar, extended to interact with existing rules. Use `edge-cases/` only for shapes a naturalistic grammar cannot hold.
