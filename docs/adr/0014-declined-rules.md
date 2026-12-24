# Some rule shapes are declined, and a parser says so

Status: accepted (owner, 2026-12-24); amends [ADR 0009](0009-repo-commits-authored-files-only.md), [ADR 0011](0011-consumers-implement-the-intended-answer.md) and [ADR 0012](0012-rulings-for-reference-defect-rows.md)

## Context

The reference cannot always undo a phonological rule that inserts two or more sounds at once: it generates the word and can give
no parse for it (sillsdev/machine#739). Splitting the rule into one-sound rules avoids the miss on most words. The owner ruled it
[won't fix for now](https://github.com/sillsdev/machine/issues/739#issuecomment-8035407438): "a known, intentional breaking
thing", to which a parser should answer "I can't represent these - do it like this instead".

## Decision

A **declined rule** is a phonological rule of a shape the owner has decided parsers need not support. There are two shapes:

| Shape | The rule | Instead |
|---|---|---|
| `insert-many` | has an empty input and two or more sounds in an output | one insertion rule per sound: `0 > dd / # _` becomes `0 > d / # _`, then `0 > d / # _ d` |
| `change-many-overlap` | changes two or more sounds to two or more sounds that can overlap themselves (in the output, or in the input when simultaneous) | split into one rule per sound in order, each with context (for example, `bb > pp` becomes `b > p / _ b`, then `b > p / p _`) |

- For `change-many-overlap`, self-overlap is read from the rule alone (owner decision, 2026-12-24:
  [sillsdev/machine#727](https://github.com/sillsdev/machine/issues/727#issuecomment-8039296275),
  [sillsdev/machine#691](https://github.com/sillsdev/machine/issues/691#issuecomment-8039296845)): for some shift `1 <= k < m`, every
  pair `o[i]` and `o[i+k]` in a subrule's output can match a common phoneme in the grammar's inventory (as in `bb > pp` or
  `ab > dd`), or the rule is `simultaneous` and the same holds for its input (`aa > db`).
- A sound is a segment or a natural class, with or without an alpha variable. A boundary marker is not a sound. An input that
  holds only a boundary marker is not empty.
- Only an active rule that an active stratum names, with an active subrule, counts. HCLoader writes a rule's input and outputs as segments, natural classes
  and boundary markers (`HCLoader.LoadRewriteRule`), so optional and repeated groups do not arise there and are not counted.
- **Not declined:** a one-sound rule; one sound becoming two or more; a rule that changes two or more sounds without
  self-overlap (`ab > cd`, or iterative `aa > db`); two sounds merging into one (`ai > e`); deleting two sounds; metathesis;
  affixes of any length.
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
- There will be no fix for the declined shapes for now.

## What stays open

- **A known gap, with no warning.** A rule that changes two or more sounds and cannot overlap itself can still lose a reading
  when a later rule changes, deletes or inserts a sound in its output (`ab > dc`, then `c > b / d _`). It is **not listed**.
- **What was measured** (HermitCrab f444ec0d with deletion limit up to 4 and PanGloss 0.50.0, 2026-12-24; one `ab > xy` rule
  with one other one-sound rule or an affix; 4143 of 4368 grammars ran, the other 225 timed out or had an engine error):
  without overlap and with no later rule, neither engine lost a reading in 2121 grammars; with a later rule, HermitCrab lost
  one in 107 of 2022 and PanGloss in 50.
- **Limits.** Only single sounds and rules of two sounds were tested. Natural classes, alpha variables and three sounds follow
  from the reasoning and are untested.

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
