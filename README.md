# The FieldWorks parser conformance suite

This repository provides one suite of grammars, words, and expected parses so every FieldWorks parser engine analyzes a linguist's project the same way. For how FieldWorks projects, HermitCrab parsing, and the suite boundaries fit together, see [docs/how-it-works.md](docs/how-it-works.md).

A morphological parser breaks words into roots and affixes so communities and linguists get consistent dictionary lookups, spellchecking, and interlinear glosses across apps. The examples here use invented words rather than real community data; if your language needs a declined rule pattern, tell us which language uses it via the [declined-rule request form](https://github.com/sillsdev/fieldworks-parser-conformance/issues/new?template=declined-rule.yml).

**143 conformance grammars** (6 languages, 137 edge cases) · **18 stress grammars** · **52 FieldWorks witnesses**

## Who uses it

| Project | Role |
|---|---|
| [FieldWorks](https://github.com/sillsdev/FieldWorks) | The linguists' app. It does not run the suite, though it bounds it: a grammar belongs here only if a FieldWorks project can produce it. |
| [machine](https://github.com/sillsdev/machine) (Hermit Crab, C#) | The reference engine. Its build, named in `reference.commit`, produced every expected parse, and this repository's CI runs the whole suite against it. Running the suite in machine's own CI is [sillsdev/machine#615](https://github.com/sillsdev/machine/pull/615), not yet merged. |
| [PanGloss](https://github.com/sillsdev/PanGloss) | A Rust parser ported from Hermit Crab. It runs the same test cases; intentional and temporary differences are listed in [PanGloss's divergences](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/README.md). |
| XAmple | FieldWorks's legacy item-and-arrangement parser. It does not run this suite; the 57 conformance and 6 stress grammars with no phonological features or rules are a descriptive subset only ([comparison](docs/how-it-works.md#how-xample-hermitcrab-and-pangloss-compare), [subset](docs/grammars.md#which-engines-run-which-grammars), [ADR 0004](docs/adr/0004-scope-fieldworks-producible-only.md)). |

An engine consumes the suite by pinning a commit in `conformance.commit` and cloning it into `conformance/` ([docs/consuming.md](docs/consuming.md)).

## The rules

Expected results come only from the reference engine, never from memory or another engine ([ADR 0002](docs/adr/0002-reference-is-the-only-source-of-expected-results.md)). A grammar belongs here only if a real FieldWorks project can produce it ([what FieldWorks cannot say](docs/fieldworks-cannot-say.md)). The suite tracks rule shapes declined for now ("won't fix") in `declined-rules.tsv` and `declined-shapes.tsv` ([ADR 0014](docs/adr/0014-declined-rules.md)).

When changing the suite, extend an existing grammar or add words before creating a new test case; a new test case needs a named reason it cannot merge ([AGENTS.md](AGENTS.md)).

## Where next

| Audience / goal | Go to |
|---|---|
| Linguists: ask whether the parser can handle a pattern for your language | [docs/features.md](docs/features.md) |
| Language communities: request support for a declined rule pattern | [declined-rule request form](https://github.com/sillsdev/fieldworks-parser-conformance/issues/new?template=declined-rule.yml) |
| AI agents and contributors: change the suite | [AGENTS.md](AGENTS.md), then [CONTRIBUTING.md](CONTRIBUTING.md) |
| Understand how FieldWorks parsing works | [docs/how-it-works.md](docs/how-it-works.md) |
| Learn the test case format | [docs/what-it-is.md](docs/what-it-is.md) |
| Browse the grammars and which engines run them | [docs/grammars.md](docs/grammars.md) |
| See rule shapes declined for now ("won't fix") | [docs/adr/0014-declined-rules.md](docs/adr/0014-declined-rules.md) |
| Explore rule-pair round-trip checks | [tools/pair-grid/README.md](tools/pair-grid/README.md) |
| Write an engine adapter | [PROTOCOL.md](PROTOCOL.md) |
| Time an engine | [stress/README.md](stress/README.md) |
| Look up a term | [GLOSSARY.md](GLOSSARY.md) |
| Find every document | [docs/README.md](docs/README.md) |

## Try it

```
git clone https://github.com/sillsdev/fieldworks-parser-conformance
cd fieldworks-parser-conformance
python -m pip install -r scripts/requirements.txt
python scripts/suite.py check
```

## License

MIT. See [LICENSE](LICENSE).
