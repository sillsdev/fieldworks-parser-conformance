# The FieldWorks parser conformance suite

One shared suite of grammars, words, and contract parses so every FieldWorks parser engine analyzes a project the same way. Live counts, tiers, witness status, and the XAmple subset live in [docs/grammars.md](docs/grammars.md).

**Status: v0.9.0 (pre-1.0 draft prepared for SIL LangTech review).** `words.yaml` is the single contract list; HermitCrab, PanGloss, and XAmple are peer engines tested against it ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)).

- **[How cases are decided — and how to contest one](docs/deciding.md)** (decision flowchart, review process, and how to open an issue if you disagree).
- Examples use invented words rather than real community data. If your language needs a declined rule pattern, use the [declined-rule request form](https://github.com/sillsdev/fieldworks-parser-conformance/issues/new?template=declined-rule.yml).

## Who uses it

| Project | Role |
|---|---|
| [FieldWorks](https://github.com/sillsdev/FieldWorks) | Linguists' app; bounds what belongs here (only grammars FieldWorks can produce). |
| [machine](https://github.com/sillsdev/machine) (HermitCrab, C#) | One engine tested against the contract; current departures are tracked in `status.yaml` ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)). |
| [PanGloss](https://github.com/sillsdev/PanGloss) | Rust engine tested against the same contract ([divergences](https://github.com/sillsdev/PanGloss/blob/main/docs/divergences/README.md)). |
| XAmple | Legacy item-and-arrangement parser; descriptive subset only ([comparison](docs/how-it-works.md#how-xample-hermitcrab-and-pangloss-compare), [subset](docs/grammars.md#which-engines-run-which-grammars)). |

Consumers pin a commit in `conformance.commit` and clone it into `conformance/` (or set `HC_CONFORMANCE_SUITE`).

## Core rules

- `words.yaml` holds the contract answer; HermitCrab and other engines are peers tested against it ([ADR 0016](docs/adr/0016-contract-first-and-engine-deviations.md)).
- Only grammars a real FieldWorks project can produce belong here ([fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md)).
- Declined rule shapes ("won't fix for now") are listed in `declined-rules.tsv` and `declined-shapes.tsv` ([ADR 0014](docs/adr/0014-declined-rules.md)).
- Extend an existing grammar or add words before adding a new test case ([AGENTS.md](AGENTS.md)).

## Where next

| Audience / goal | Go to |
|---|---|
| Linguists & reviewers: decision tree and contesting a case | [How cases are decided — and how to contest one](docs/deciding.md) |
| Language speakers: request support for a declined rule pattern | [declined-rule request form](https://github.com/sillsdev/fieldworks-parser-conformance/issues/new?template=declined-rule.yml) |
| Linguists: see what the parser can handle | [docs/features.md](docs/features.md), [docs/how-it-works.md](docs/how-it-works.md) |
| AI agents and contributors | [AGENTS.md](AGENTS.md), [docs/deciding.md](docs/deciding.md) |
| Parser developers: adapter contract and grammar index | [PROTOCOL.md](PROTOCOL.md), [docs/grammars.md](docs/grammars.md) |
| Terms, stress workloads, and full index | [GLOSSARY.md](GLOSSARY.md), [stress/README.md](stress/README.md), [docs/README.md](docs/README.md) |

## Try it

```
git clone https://github.com/sillsdev/fieldworks-parser-conformance
cd fieldworks-parser-conformance
python -m pip install -r scripts/requirements.txt
python scripts/suite.py check
```

## License

MIT. See [LICENSE](LICENSE).
