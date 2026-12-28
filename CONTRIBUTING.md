# Contributing

[AGENTS.md](AGENTS.md) holds the operating rules: extend before adding, how changes land, and what to run before you push. For how FieldWorks parsing and the suite boundaries fit together, see [docs/how-it-works.md](docs/how-it-works.md). This page holds the growth policy and the check commands.

## Growth policy: every bug fix lands with a conformance addition

Every bug fix in a conforming engine lands together with a conformance addition (a new word, an extended grammar, or a new edge case).

The preferred order:

1. Add a word: one `words.yaml` entry (word + `note` + `parses` + `provenance`) in the language whose grammar already covers the territory, with no grammar changes.
2. Extend a grammar when no existing language's grammar can express the trigger, provided the phenomenon is typologically plausible for one of the six (for example, a new evidential-chain interaction belongs in `suffixing-evidential-adjacency-chain`).
3. Add an edge case when the pin is too specific to embed naturalistically (an XML-loader quirk, a crash, or an unusual rule shape). It must still be a grammar FieldWorks can produce. A pin that needs a construct in [what FieldWorks cannot produce](docs/fieldworks-cannot-say.md#what-the-xml-can-say-but-fieldworks-cannot-so-we-do-not-test-it) belongs outside this suite after it gets a [verdict](docs/fieldworks-cannot-say.md#verdicts). A declined rule shape (`insert-many`, `change-many-overlap` or `merge-overlap`) follows [ADR 0014](docs/adr/0014-declined-rules.md).
4. Add a new `languages/` member only for new typological territory that none of the six covers.

Then follow [AGENTS.md](AGENTS.md).

## Run the checks

From the repository root, with `python -m pip install -r scripts/requirements.txt` done once:

```
python3 scripts/suite.py check
python3 parity-check.py
```

CI runs the same scripts (`.github/workflows/checks.yml`). Do not push on a partial run.
