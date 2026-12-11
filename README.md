# The FieldWorks parser conformance suite

**One suite of grammars, words and expected parses, so every FieldWorks parser engine can prove it gives the same answers.**
A linguist's project should parse a word the same way whichever engine runs it. This suite checks that it does.

**141 conformance grammars** (6 languages, 135 edge cases) · **18 stress grammars** · **48 FieldWorks witnesses**

> **Provenance note.** The HermitCrab build behind every expected result is the one commit in `reference.commit`, the tip of
> unmerged machine PR #615 (`hermitcrab-conformance-runner`), stacked on #500 and #556. Once those PRs land, re-point that one file
> to the merge commit on master.

## The one rule

A grammar is here only if a real FieldWorks project can produce it. FieldWorks writes less than the grammar format can say,
so anything it cannot write stays out. [What FieldWorks cannot say](docs/fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it), construct by construct.

## The grammars

- **Hermit Crab**: rule-based and item-and-process. Morphological and phonological rules applied in order, with a C# engine in sillsdev/machine. This suite is written in its format (`grammar.xml`, `HermitCrabInput.dtd`). Its expected answers assume every letter of every form and word is a defined segment; a letter or class the project leaves undefined appears only as a [bad-data case](docs/adr/0010-bad-data-cases.md), where the expected answer is what the loader drops.
- **XAmple**: FieldWorks' other parser, in the AMPLE family, and a different algorithm (item-and-arrangement). It works on letters and ignores phonological features and rules, so any grammar with neither is in the XAmple subset.

A FieldWorks project switches between the two with one setting (`ActiveParser`).

### Which grammars each engine runs

| Engine | Phonology it needs | Grammars |
|---|---|---|
| XAmple | None: letters only; it ignores features and rules | 57 conformance + 6 stress, the [XAmple subset](docs/grammars.md#the-xample-subset) |
| Hermit Crab (machine) | Every letter defined as a segment; undefined letters only as bad-data cases | all 141 + 18 |
| PanGloss | None, incomplete or complete | all 141 + 18 |

The suite does not test provisional definitions for undefined letters: a bad-data case holds what the loader leaves after it drops the item ([ADR 0010](docs/adr/0010-bad-data-cases.md)), and a consumer that defines the letter instead keeps that as its own divergence. `edge-cases/underspecified-phoneme-cells-bundles` and `edge-cases/underspecified-phoneme-cells-featureless` cover a complete but underspecified phonology (shared or missing feature values, a multigraph).

## Three projects, one suite

| Project | What it is | What it gets from the suite |
|---|---|---|
| [FieldWorks](https://github.com/sillsdev/FieldWorks) ([software.sil.org/fieldworks](https://software.sil.org/fieldworks/)) | The linguists' desktop app. It stores the grammar and runs either parser. | It does not run the suite; it sets the boundary. Every test case must be something it can write, and witnesses are real `.fwdata` projects built from test cases. |
| [machine](https://github.com/sillsdev/machine) | The C# Hermit Crab engine, and the reference that produced the expected parses. | `hc-conformance` runs the whole suite in machine's CI. |
| [PanGloss](https://github.com/sillsdev/PanGloss) | A Rust parser ported from Hermit Crab. | It runs the same test cases through its own runner and must match. |

**And XAmple?** The suite has no XAmple expected answers, so it does not test XAmple. XAmple runs on the [subset](docs/grammars.md#the-xample-subset).
PanGloss's `xample-projector` turns a FieldWorks witness into both Hermit Crab and XAmple input and drives the real XAmple engine. That is how the two are compared today.

## Try it

```
git clone https://github.com/sillsdev/fieldworks-parser-conformance
cd fieldworks-parser-conformance
python -m pip install -r scripts/requirements.txt
python scripts/suite.py check
```

An engine consumes the suite by pinning a commit in `conformance.commit` and cloning it into an ignored `conformance/`.
Set `HC_CONFORMANCE_SUITE=<path>` to use a local copy. Details: [docs/consuming.md](docs/consuming.md).
An engine other than the reference is graded on a reference-defect word against its `intended` in `status.yaml`, not
against the reference result ([ADR 0011](docs/adr/0011-consumers-implement-the-intended-answer.md)).

`reference.commit` names the sillsdev/machine commit whose `hc-conformance` runner CI builds and runs against every
pull request (the `reference-engine` job in `.github/workflows/checks.yml`). It is `ba6dfa10`, the tip of the
unmerged sillsdev/machine#615: **re-point it at the merge commit when #615 merges**, and bump it with any change that
needs an engine fix, so CI never runs a commit that cannot be fetched.

## Where next

| If you want to | Go to |
|---|---|
| Learn the test case format | [docs/what-it-is.md](docs/what-it-is.md) |
| Browse the grammars | [docs/grammars.md](docs/grammars.md) |
| Write an engine adapter | [PROTOCOL.md](PROTOCOL.md) |
| Consume the suite | [docs/consuming.md](docs/consuming.md) |
| Contribute | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Time an engine | [stress/README.md](stress/README.md) |
| Look up a term | [GLOSSARY.md](GLOSSARY.md) |
| See what FieldWorks cannot say | [docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md) |
| Trace where results came from | `reference.commit` |
| Find every document | [docs/README.md](docs/README.md) |

## License

MIT. See [LICENSE](LICENSE).
