# Working on the conformance suite

This repository holds grammars, words and expected parses that every FieldWorks parser engine (sillsdev/machine's C#
HermitCrab, PanGloss) must reproduce. Engines consume it as a clone pinned by commit, in `conformance.commit`. Commands run
from the repository root; `python3` is the only tool the checks need. If this file disagrees with `.github/workflows/`,
`scripts/` or the files you are changing, trust the executable behaviour and say so.

## The one rule

Expected results come only from the reference engine, the build named in `reference.commit` (ADR 0002, ADR 0003). Never
write one from memory or copy one from a consumer. The suite also holds only what a real FieldWorks project can produce,
because FieldWorks builds every grammar through `HCLoader.cs`, which writes less than the XML can say
([docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md)). Vocabulary is in [GLOSSARY.md](GLOSSARY.md), the reasons
in [docs/adr/](docs/adr/).
A shape FieldWorks cannot write gets a verdict (bug, don't care, uncertain) before a case is turned away (ADR 0013).

## Extend first

You should be extending even when you are asked to add. If a request asks to add a test case, whatever its wording
("add a test case", "add a grammar", "pin this bug"), the admission ladder decides where it goes. Run the ladder in
[building-grammars section 2](.claude/skills/building-grammars/SKILL.md#2-admission-decide-where-it-goes) and take the first
rung that fits:

1. the need is already detected: add or update its `status.yaml` row if one is due, and stop;
2. add words to a test case whose grammar already produces the case;
3. extend a grammar, if every existing word still replays unchanged under `--propose`;
4. a new test case beside its family, only with a named cannot-merge reason (settings, grammar-wide, order, loader,
   interaction) in the commit body;
5. a new test case or language profile, only for a behaviour label or loader function nothing detects, or a named bug.

The commit body names the rung and its evidence. A family of related cases is one grammar with more words, not more
grammars. A test case earns its place by what it detects (ADR 0008), so the suite stays small.

## Landing

- Every change goes through a pull request. GitHub blocks direct pushes to `main`, and merges only a pull request that
  contains the current `main` and whose CI jobs pass. CI does not run again on `main`.
- Test case changes need a sonnet-reviewer LAND verdict before they merge.
- The conformance lead files and updates the Machine conformance tool pull requests (hc-conformance, hc-whynot) and never
  merges them; Machine maintainers do.
- Pull request order, what each `conformance.commit` pin names, and the PR checklist are in
  [land-a-conformance-change](.claude/skills/land-a-conformance-change/SKILL.md).

## Adding a test case, when the ladder says so

A test case is a directory under `languages/` or `edge-cases/` holding `grammar.xml` and `words.yaml`, and optionally a
`README.md` and a `fieldworks/` witness.

1. `python3 scripts/suite.py new edge-cases/<name>` creates the files and the `docs/grammars.md` stub, and runs `fix`.
   Fill in the grammar and the words. Take every expected row from a reference run (`--propose`), never from memory.
2. Add its bullet to `docs/grammars.md` in its group, then `python3 scripts/tiers.py --write`.
3. Run the checks below.

Nothing derived is committed ([ADR 0009](docs/adr/0009-repo-commits-authored-files-only.md)), except `docs/features.md` and `docs/behaviours.md`, and
`declined-rules.tsv` and `declined-shapes.tsv` ([ADR 0014](docs/adr/0014-declined-rules.md)), which
`suite.py fix` writes and `suite.py check` compares. A test case the reference gets wrong, or that waits on upstream, also gets a row
in `status.yaml` ([PROTOCOL.md](PROTOCOL.md) section 12). A construct needs its `HCLoader.cs` function named, and a row in
`fieldworks-writable-shapes.tsv`, before a test case may use it.

## Before you push

```
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt   # once; .venv/ is git-ignored
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/suite.py check
python3 parity-check.py
```

Use the venv's `python` if PyYAML or jsonschema is missing. `git add` new files first, because the privacy lint reads
tracked files only. `suite.py check` covers the schema, derived files, DTD, docs lists, witnesses, calibration families,
links and privacy; `parity-check.py` stays a separate script because Machine's manifest generator reads it. Before a
test case change lands, also run each consuming engine's self-check and Machine's conformance gate tests against your
branch; the commands are in [land-a-conformance-change section 4](.claude/skills/land-a-conformance-change/SKILL.md#4-checks-before-each-pr).

## Calibration grammars

CALIBRATION ONLY: never run in conformance or engine test runs. `calibration/` holds slow synthetic grammars for PanGloss
cost calibration. No test, adapter or CI job may enumerate it, and `scripts/check_calibration.py` fails if it reaches a
manifest. Rules for changing it are in [calibration/README.md](calibration/README.md).

## Where each topic lives

| Topic | Read |
|---|---|
| What to do with a grammar, word or parser difference | [docs/deciding.md](docs/deciding.md) |
| Whether and where to add a case, building it, exceptions, changed results | [building-grammars](.claude/skills/building-grammars/SKILL.md) |
| Merge, retire, rename, remove a word, periodic review, measuring what a case detects | [maintaining.md](.claude/skills/building-grammars/maintaining.md) |
| PR order, pins, reproducing a bug, checks per PR, releases | [land-a-conformance-change](.claude/skills/land-a-conformance-change/SKILL.md) |
| Producibility evidence and exceptions | [docs/fieldworks-cannot-say.md](docs/fieldworks-cannot-say.md) |
| Derived files, hand-edited allowlists, tools outside the checks | [docs/files-and-tools.md](docs/files-and-tools.md) |
| FieldWorks witnesses (`fieldworks/`) | [docs/witnesses.md](docs/witnesses.md) |
| Stress test cases | [stress/README.md](stress/README.md) |
| Calibration grammars | [calibration/README.md](calibration/README.md) |
| Word format, batch contract, `status.yaml` | [PROTOCOL.md](PROTOCOL.md) |
| Consuming the suite | [docs/consuming.md](docs/consuming.md) |
| Every document | [docs/README.md](docs/README.md) |
