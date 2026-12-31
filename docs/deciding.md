# A grammar, word or parser difference: what do we do with it?

This suite is currently at **v0.9.0**, a pre-1.0 draft prepared for SIL LangTech review. Every word in `words.yaml` carries one contract answer; HermitCrab, PanGloss, and XAmple are peer engines tested against it ([ADR 0016](adr/0016-contract-first-and-engine-deviations.md)).

## What a linguist would expect

```mermaid
flowchart TD
    start["Grammar, word, or parser difference"] --> fw{"Can FieldWorks write it?"}
    fw -->|No| unwritable["Not a test case; record a verdict (ADR 0004, ADR 0010, ADR 0013)"]
    fw -->|Yes| declined{"Does it come from a declined shape?"}
    declined -->|Yes| warn["Warn, name replacement, still load and parse (ADR 0014)"]
    declined -->|No| agree{"Do HermitCrab and PanGloss agree?"}
    agree -->|Yes| agreed["Record agreed answer in words.yaml (ADR 0016)"]
    agree -->|No| repeat{"Only a repeated reading?"}
    repeat -->|Yes| copies["Keep every copy in suite and engine output (ADR 0006)"]
    repeat -->|No| expect{"What would a linguist expect? (XAmple, FieldWorks design, linguistic intent)"}
    expect -->|"Clear answer"| contract["Record contract answer in words.yaml + engine deviation in status.yaml"]
    expect -->|"Contested"| decision["Record decision with rationale (open to issue); write contract in words.yaml + engine deviation in status.yaml"]
```

## Disagree with a case?

**v0.9.0 is a pre-1.0 draft prepared for SIL LangTech review.** Every contract answer and recorded decision is open to reconsideration.

If you are a linguist or computational linguist and disagree with a test case, a contract answer, or a recorded decision, please [open a GitHub issue](https://github.com/sillsdev/fieldworks-parser-conformance/issues/new) explaining the grammar, the word, and the analysis you would expect. Upstream engine issues (such as in `sillsdev/machine`) are filed as defects inviting discussion, never as unilateral decisions.

## Step-by-step checklist

Ask these in order and stop at the first that settles it. The binding rules are in the linked ADRs.

### 1. Can FieldWorks write it?

If not, it is not a test case ([ADR 0004](adr/0004-scope-fieldworks-producible-only.md); exceptions there and in [ADR 0010](adr/0010-bad-data-cases.md)). The shape needs a verdict ([ADR 0013](adr/0013-every-unwritable-shape-has-a-verdict.md), recorded in [what FieldWorks cannot say](fieldworks-cannot-say.md#verdicts)).

### 2. Does it come from a declined shape?

If so, a parser warns, names the replacement or says that none is known, and still loads the grammar and parses ([ADR 0014](adr/0014-declined-rules.md)). If an engine gets the word wrong only because of the shape, its row is marked `Won't fix:`; if it gets the word right, see [a right word with a declined shape](adr/0014-declined-rules.md#a-right-word-with-a-declined-shape). A difference that only happens to occur in such a grammar continues to question 3. To decline a new shape, see [how a shape gets declined](adr/0014-declined-rules.md#how-a-shape-gets-declined).

### 3. Do HermitCrab and PanGloss agree?

If both engines agree on a new word, that agreed answer is recorded as the contract answer in `words.yaml` ([ADR 0016](adr/0016-contract-first-and-engine-deviations.md)). Whenever they disagree, continue to question 4.

### 4. Is it a repeated reading?

A repeated reading has the same analysis, morphs, and surface form as another. Every copy counts in the suite, the engine, and batch output; an app may display it once ([ADR 0006](adr/0006-comparison-semantics.md)). If a copy appears only because of an engine bug, continue to question 5.

### 5. What would a linguist expect?

Evaluate the grammar against linguistic intent, FieldWorks design, and XAmple behavior (where applicable).

- **Clear answer:** Record the contract answer in `words.yaml` and record the disagreeing engine's current output as an engine deviation in `status.yaml` (for HermitCrab) or in that consumer's own repository (for other engines such as PanGloss) ([ADR 0007](adr/0007-exceptions-live-in-status-yaml.md), [ADR 0016](adr/0016-contract-first-and-engine-deviations.md)).
- **Contested corner case:** A decision is recorded in neutral terms with its rationale and posted on the relevant issue for discussion ([ADR 0012](adr/0012-rulings-for-reference-defect-rows.md), amended by [ADR 0016](adr/0016-contract-first-and-engine-deviations.md)). The decided answer goes in `words.yaml`, and the disagreeing engine receives a tracked deviation. For a phoneme that omits a feature named by a rule or environment, incremental phonology is currently specified ([ADR 0015](adr/0015-incremental-phonology-unset-features.md)).
