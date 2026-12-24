# Some rule shapes are declined, and a parser says so

Status: accepted (owner, 2026-12-24); amends [ADR 0009](0009-repo-commits-authored-files-only.md), [ADR 0011](0011-consumers-implement-the-intended-answer.md) and [ADR 0012](0012-rulings-for-reference-defect-rows.md)

## Context

The reference cannot undo a phonological rule that inserts two or more sounds at once: it generates the word and then gives no parse
(sillsdev/machine#739). Splitting the rule into one-sound rules avoids the miss on most words. The owner ruled it
[won't fix for now](https://github.com/sillsdev/machine/issues/739#issuecomment-8035407438): "a known, intentional breaking
thing", to which a parser should answer "I can't represent these - do it like this instead".

## Decision

A **declined rule** is a phonological rule of a shape the owner has decided parsers need not support. There is one shape:

| Shape | The rule | Instead |
|---|---|---|
| `insert-many` | has an empty input and two or more sounds in an output | one insertion rule per sound: `0 > dd / # _` becomes `0 > d / # _`, then `0 > d / # _ d` |

- A sound is a segment or a natural class, with or without an alpha variable. A boundary marker is not a sound. An input that
  holds only a boundary marker is not empty.
- Only an active rule with an active subrule counts. HCLoader writes a rule's input and outputs as segments, natural classes
  and boundary markers (`HCLoader.LoadRewriteRule`), so optional and repeated groups do not arise there and are not counted.
- **Not declined:** a one-sound rule; one sound becoming two or more; a rule that changes two or more sounds at once (on hold,
  below); two sounds merging into one (`ai > e`); deleting two sounds; metathesis; affixes of any length.
- A reference-defect row in `status.yaml` that exists only because of a declined shape says so in `reason` as the exact text
  `Won't fix: <URL of the decision comment>`, in the form and with the checks of ADR 0012's `Owner ruling:`. No key is added.
  The row and its word stay. A consumer is not graded on `intended` for such a row.
- `declined-rules.tsv` at the suite root lists every declined rule of every grammar: test case, rule id, shape.
  `declined-shapes.tsv` describes each shape: what the rule looks like, the reason, the alternative and the request URL.
  `suite.py fix` writes both and `suite.py check` fails when either is out of date.
- The owner's message has three parts: **This is not supported. Do this instead. If you need this feature, open an issue in
  fpc and say which rule is needed for which language.** The request URL is the issue form
  `.github/ISSUE_TEMPLATE/declined-rule.yml`.
- A consumer reports each listed rule with severity warning or error, naming the rule and the shape, with that message and
  the request URL in it, reports no other rule, and still loads the grammar and parses (PROTOCOL.md section 15).

## What stays open

The owner has decided there will be no fix. Rules that change two or more sounds at once (sillsdev/machine#727 and #691) may
join later with an exact boundary, under which a rule is listed only if a reading can really be lost. Until that boundary is
settled they are not listed.

## Consequences

- C# HermitCrab gives no declined-rule message. That is its known state and no gate fails on it.
- `declined-rules.tsv` and `declined-shapes.tsv` are derived files that are committed, unlike those of ADR 0009: a consumer
  reads them from its pinned clone, and a change is reviewed. They are in neither manifest.
- A second shape is one more row in `scripts/declined.py`'s `SHAPES`, with its ADR change.

## Alternatives considered

- **A key in `status.yaml`.** Rejected for the reason in ADR 0012: Machine's strict reader rejects unknown keys.
- **A new test case for the message.** Rejected: existing grammars hold the shape, and every other rule of the suite is a
  negative control.
- **List the rules by hand.** Rejected: a new grammar with the shape would be missed.
