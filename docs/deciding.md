# A grammar, word or parser difference: what do we do with it?

Ask these in order and stop at the first that settles it. The rules are in the linked pages, not here.

## 1. Can FieldWorks write it?

If not, it is not a test case ([ADR 0004](adr/0004-scope-fieldworks-producible-only.md); exceptions there and in
[ADR 0010](adr/0010-bad-data-cases.md)).
The shape needs a verdict ([ADR 0013](adr/0013-every-unwritable-shape-has-a-verdict.md), recorded in
[what FieldWorks cannot say](fieldworks-cannot-say.md#verdicts)).

## 2. Does it come from a declined shape?

If so, a parser warns, names the replacement or says that none is known, and still loads the grammar and parses
([ADR 0014](adr/0014-declined-rules.md)). If HermitCrab gets the word wrong only because of the shape, its row is marked `Won't fix:`; if HermitCrab gets it
right, see [a right word with a declined shape](adr/0014-declined-rules.md#a-right-word-with-a-declined-shape). A difference
that only happens to be in such a grammar goes on to question 3. To decline a new shape, see
[how a shape gets declined](adr/0014-declined-rules.md#how-a-shape-gets-declined).

## 3. Is it a repeated reading?

A repeated reading has the same analysis, morphs and surface form as another. Every copy counts in the suite, the engine and
batch output; an app may show it once ([ADR 0006](adr/0006-comparison-semantics.md)). A copy
that only a HermitCrab bug makes is an exception, so go on to question 4.

## 4. Is HermitCrab right?

If so, its result is the expected result ([ADR 0002](adr/0002-reference-is-the-only-source-of-expected-results.md)). A parser
that differs has its own bug, recorded in that parser's repo ([ADR 0007](adr/0007-exceptions-live-in-status-yaml.md)).

## 5. HermitCrab is wrong: is the right answer clear?

If so, add a reference-defect row with `intended` ([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md),
[ADR 0007](adr/0007-exceptions-live-in-status-yaml.md)). If not, the owner rules first
([ADR 0012](adr/0012-rulings-for-reference-defect-rows.md)). When a difference comes from a phoneme that omits a feature
named by a rule or environment, the owner ruled for incremental phonology
([ADR 0015](adr/0015-incremental-phonology-unset-features.md)).
