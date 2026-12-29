# The FieldWorks parser conformance suite

One suite of grammars, words, and expected parses so every FieldWorks parser engine gives the same answers. A linguist's project should parse a word the same way whichever engine runs it. For how FieldWorks projects, HermitCrab parsing, and the suite boundaries fit together, start with [docs/how-it-works.md](docs/how-it-works.md).

**146 conformance grammars** (6 languages, 140 edge cases) · **18 stress grammars** · **52 FieldWorks witnesses**

## Who uses it

| Project | Role |
|---|---|
| [FieldWorks](https://github.com/sillsdev/FieldWorks) | The linguists' app. It does not run the suite, though it bounds it: a grammar belongs here only if a FieldWorks project can produce it. |
| [machine](https://github.com/sillsdev/machine) (Hermit Crab, C#) | The reference engine. Its build, named in `reference.commit`, produced every expected parse, and this repository's CI runs the whole suite against it. Running the suite in machine's own CI is [sillsdev/machine#615](https://github.com/sillsdev/machine/pull/615), not yet merged. |
| [PanGloss](https://github.com/sillsdev/PanGloss) | A Rust parser ported from Hermit Crab. It runs the same test cases; intentional and temporary differences are listed in [PanGloss's divergences](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/README.md). |
| XAmple | FieldWorks's legacy item-and-arrangement parser. It does not run this suite; the 58 conformance and 6 stress grammars with no phonological features or rules are a descriptive subset only ([comparison](docs/how-it-works.md#how-xample-hermitcrab-and-pangloss-compare), [subset](docs/grammars.md#which-engines-run-which-grammars), [ADR 0004](docs/adr/0004-scope-fieldworks-producible-only.md)). |

An engine consumes the suite by pinning a commit in `conformance.commit` and cloning it into `conformance/` ([docs/consuming.md](docs/consuming.md)).

## The rules

Expected results come only from the reference engine, never from memory or from another engine ([ADR 0002](docs/adr/0002-reference-is-the-only-source-of-expected-results.md)). A grammar belongs here only if a real FieldWorks project can produce it ([what FieldWorks cannot say](docs/fieldworks-cannot-say.md)). Rule shapes declined for now ("won't fix") are tracked in `declined-rules.tsv` and `declined-shapes.tsv` ([ADR 0014](docs/adr/0014-declined-rules.md)).

Extend before adding. If you want to add a test case, add words or extend an existing grammar instead; a new test case needs a named reason it cannot merge ([AGENTS.md](AGENTS.md)).

## Try it

```
git clone https://github.com/sillsdev/fieldworks-parser-conformance
cd fieldworks-parser-conformance
python -m pip install -r scripts/requirements.txt
python scripts/suite.py check
```

## Where next

| If you want to | Go to |
|---|---|
| Understand how FieldWorks parsing works | [docs/how-it-works.md](docs/how-it-works.md) |
| Change the suite (people and agents) | [AGENTS.md](AGENTS.md), then [CONTRIBUTING.md](CONTRIBUTING.md) |
| Learn the test case format | [docs/what-it-is.md](docs/what-it-is.md) |
| Ask whether the parser can do something for your language | [docs/features.md](docs/features.md) |
| Browse the grammars and which engines run them | [docs/grammars.md](docs/grammars.md) |
| See rule shapes declined for now ("won't fix") | [docs/adr/0014-declined-rules.md](docs/adr/0014-declined-rules.md) |
| Explore rule-pair round-trip checks | [tools/pair-grid/README.md](tools/pair-grid/README.md) |
| Write an engine adapter | [PROTOCOL.md](PROTOCOL.md) |
| Time an engine | [stress/README.md](stress/README.md) |
| Look up a term | [GLOSSARY.md](GLOSSARY.md) |
| Find every document | [docs/README.md](docs/README.md) |

## License

MIT. See [LICENSE](LICENSE).
