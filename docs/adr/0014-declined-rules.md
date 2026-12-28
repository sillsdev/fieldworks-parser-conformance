# Some rule shapes are declined, and a parser says so

Status: accepted (owner, 2026-12-24); amends [ADR 0009](0009-repo-commits-authored-files-only.md), [ADR 0011](0011-consumers-implement-the-intended-answer.md) and [ADR 0012](0012-rulings-for-reference-defect-rows.md); how a shape gets declined added (owner, 2026-12-28)

## Context

The reference cannot always undo a phonological rule that inserts two or more sounds at once: it generates the word and can give
no parse for it (sillsdev/machine#739). Splitting the rule into one-sound rules avoids the miss on most words. The owner ruled it
[won't fix for now](https://github.com/sillsdev/machine/issues/739#issuecomment-8035407438): "a known, intentional breaking
thing", to which a parser should answer "I can't represent these - do it like this instead".

## Decision

A **declined rule** is a phonological rule of a declined shape: one that parsers need not support. A new one is declined
only by a route under [How a shape gets declined](#how-a-shape-gets-declined). There are three shapes:

| Shape | The rule | Instead |
|---|---|---|
| `insert-many` | has an empty input and two or more sounds in an output | one insertion rule per sound: `0 > dd / # _` becomes `0 > d / # _`, then `0 > d / # _ d` |
| `change-many-overlap` | changes two or more sounds to two or more sounds that can overlap themselves (in the output, or in the input when simultaneous) | split into one rule per sound in order, each with context (for example, `bb > pp` becomes `b > p / _ b`, then `b > p / p _`) |
| `merge-overlap` | is `simultaneous`, changes two or more sounds to one, and its input can overlap itself (`aa > d`) | make it iterative (see below) |

- For `change-many-overlap`, self-overlap is read from the rule alone (owner decision, 2026-12-24:
  [sillsdev/machine#727](https://github.com/sillsdev/machine/issues/727#issuecomment-8039296275),
  [sillsdev/machine#691](https://github.com/sillsdev/machine/issues/691#issuecomment-8039296845)): for some shift `1 <= k < m`, every
  pair `o[i]` and `o[i+k]` in a subrule's output can match a common phoneme in the grammar's inventory (as in `bb > pp` or
  `ab > dd`), or the rule is `simultaneous` and the same holds for its input (`aa > db`).
- `merge-overlap` is read from the rule alone too (owner decision, 2026-12-28, won't fix for now:
  [sillsdev/machine#742](https://github.com/sillsdev/machine/issues/742#issuecomment-8150231698)): for some shift
  `1 <= k < m`, each input sound `i` can match the same phoneme as input sound `i+k`. Where two matches overlap, C# HermitCrab
  writes a wrong word and, at its default setting (`DeletionReapplications` 0), can give no parse for it. A census of 14
  FieldWorks projects on 2026-12-28 found no rule of this shape.
- A sound is a segment or a natural class, with or without an alpha variable. A boundary marker is not a sound. An input that
  holds only a boundary marker is not empty.
- Only an active rule that an active stratum names, with an active subrule, counts. HCLoader writes a rule's input and outputs as segments, natural classes
  and boundary markers (`HCLoader.LoadRewriteRule`), so optional and repeated groups do not arise there and are not counted.
- Not declined: a one-sound rule; one sound becoming two or more; a rule that changes two or more sounds without
  self-overlap (`ab > cd`, or iterative `aa > db`); two sounds merging into one, unless the rule is `simultaneous` and its
  input can overlap itself (`ai > e`, or iterative `aa > d`); deleting two sounds; metathesis; affixes of any length.
- A reference-defect row in `status.yaml` that exists only because of a declined shape says so in `reason` as the exact text
  `Won't fix: <URL of the decision comment>`, in the form and with the checks of ADR 0012's `Owner ruling:`. No key is added.
  The row and its word stay. A consumer is not graded on `intended` for such a row.
- `declined-rules.tsv` at the suite root lists every declined rule of every grammar: test case, rule id, shape.
  `declined-shapes.tsv` describes each shape: what the rule looks like, the reason, the alternative and the request URL.
  `suite.py fix` writes both and `suite.py check` fails when either is out of date.
- The owner's message has three parts: **This is not supported. Do this instead. If you need this feature, open an issue in
  fpc and say which rule is needed for which language.** The request URL is the issue form
  `.github/ISSUE_TEMPLATE/declined-rule.yml`. If there is no tested replacement, the message says that none is known and asks
  which language needs the rule.
- A consumer reports each listed rule with severity warning or error, naming the rule and the shape, with that message and
  the request URL in it, reports no other rule, and still loads the grammar and parses (PROTOCOL.md section 15).
- There will be no fix for the declined shapes for now.

## How a shape gets declined

There are two routes (owner, 2026-12-28). When in doubt, do not decline.

A feature combination may be declined, not only a single rule, but only if it is visible from the grammar alone. None is
declined yet, and every declined shape has a replacement. The first combination, or the first shape without a replacement,
also needs PROTOCOL.md section 15 and docs/consuming.md changed, and a combination needs `scripts/declined.py` changed,
and `scripts/compare_declined.py` if it is not reported under one rule id.

### Synthetic only

The shape has no use in the real projects we can check **and** no known real language needs it, so we are 99% sure that only
invented grammars have it. "No known real language" rests on a search of published grammars and surveys, with the sources
listed.

- The conformance lead decides, posts the evidence on the issue and tells the owner afterwards.
- Where HermitCrab is right, this route is allowed only if supporting the shape would slow real projects.
- The decision reopens when a real language is confirmed. The warning stays until the shape is handled.

### Real, with a replacement

A last resort, for a handful of edge cases. All of these must hold:

- a fix was tried or costed and is impractical;
- the replacement was tested on the project that uses the shape and lost no readings;
- the owner says yes to that case.

This route is not available where HermitCrab is right. The 2026-12-24 decision on `change-many-overlap`, a shape a North Sámi
grammar uses ([sillsdev/machine#727](https://github.com/sillsdev/machine/issues/727#issuecomment-8039296275)), was made before
these conditions were written and stands under this route.

### A right word with a declined shape

A word that HermitCrab gets right, in a grammar with a declined shape, gets no `status.yaml` row for a parser that differs.
The difference is a consumer divergence, recorded in that parser's own repo ([ADR 0007](0007-exceptions-live-in-status-yaml.md)).

## The alternative for `merge-overlap`

First write one rule per environment, in the same order (another order can write different words), and one rule per value
of the feature if the input uses an alpha variable. Then make
each rule iterative: left to right, or right to left if its right environment can match an input sound (if both sides of
the environment can, try both). Choose the direction for each rule separately. FieldWorks writes all of these
(`HCLoader.LoadRewriteRule`). The words change: simultaneous `aa > d` makes `d` from `aaa`, left to right makes `da`, right
to left makes `ad`.

Tested on 2026-12-28 with HermitCrab f444ec0d at `DeletionReapplications` 0, with environments of at most one sound a side:

- One rule with one environment and two or three input sounds (segments or natural classes): every generated word parsed
  back in at least one direction, and in the named direction when at most one side of the environment matches an input sound.
- An alpha variable left in the input lost readings in both directions. Split by value, it lost none in at least one direction.
- Two environments left in one rule (192 rules with input `aa`): 6 lost readings in both directions, for example
  `aa > d / a _` with `aa > d / _ a`, which makes `dda` or `add` from `aaaaa` and cannot parse it. Split into one rule per
  environment, with the direction chosen for each, all 192 lost none, in either rule order. Nor did 32 rules with two
  environments and an alpha variable, split both ways.

Longer environments, three or more environments in one rule, and a second rule other than these splits, are untested.

## What stays open

- A rule that changes two or more sounds and cannot overlap itself can still lose a reading
  when a later rule changes, deletes or inserts a sound in its output (`ab > dc`, then `c > b / d _`). It gets no warning and is not listed.
- What was measured (HermitCrab f444ec0d with deletion limit up to 4 and PanGloss 0.50.0, 2026-12-24; one `ab > xy` rule
  with one other one-sound rule or an affix; 4143 of 4368 grammars ran, the other 225 timed out or had an engine error):
  without overlap and with no later rule, neither engine lost a reading in 2121 grammars; with a later rule, HermitCrab lost
  one in 107 of 2022 and PanGloss in 50.
- Limits: only single sounds and rules of two sounds were tested. Natural classes, alpha variables and three sounds follow
  from the reasoning and are untested.

## Consequences

- C# HermitCrab gives no declined-rule message. That is its known state and no gate fails on it.
- `declined-rules.tsv` and `declined-shapes.tsv` are derived files that are committed, unlike those of ADR 0009: a consumer
  reads them from its pinned clone, and a change is reviewed. They are in neither manifest.
- A new shape is one more row in `scripts/declined.py`'s `SHAPES`, with its ADR change.

## Alternatives considered

- A key in `status.yaml` was rejected for the reason in ADR 0012: Machine's strict reader rejects unknown keys.
- A new test case for the message was rejected because existing grammars hold the shape, and every other rule of the suite is a
  negative control.
- Listing the rules by hand was rejected because a new grammar with the shape would be missed.
