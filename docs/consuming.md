# Consuming the suite from another repository

This repository contains no engine. It describes who uses the suite, how consumers pin it, what passing means, and which files a consumer reads.

## Who uses it and how it is pinned

sillsdev/machine (C# HermitCrab) and PanGloss each name a commit of `main` in a file called `conformance.commit` and clone this repository at that commit into an ignored `conformance/` directory. Neither uses a submodule, and `HC_CONFORMANCE_SUITE` names a local copy instead. Both run it through their own runners, and their gates, ledgers, and coverage measurements live in their own repositories. To change the suite, read [AGENTS.md](../AGENTS.md). Where a test case or document names a ledger, test, or source path of one of those repositories, that is a historical or cross-repository reference, not a file here. The single engine build behind every expected row is the commit in `reference.commit`; hashes cited in prose are history.

## What passing means today

An engine reproduces the reference implementation's observable parse behaviour (signature, status, and pinned crash) on every test case its declared capability profile admits. On a `reference-defect` word row of `status.yaml`, it gives that row's `intended` answer instead ([ADR 0011](adr/0011-consumers-implement-the-intended-answer.md)), except on a `Won't fix:` row, which passes with either ([ADR 0014](adr/0014-declined-rules.md)).

Consumers also check declined-rule diagnostics against `declined-rules.tsv` and `declined-shapes.tsv` using `scripts/compare_declined.py` ([PROTOCOL.md](../PROTOCOL.md) section 15, [ADR 0014](adr/0014-declined-rules.md)). Each listed rule is reported with severity `warning` or `error`, naming the rule, the shape, the alternative, and the request URL, while the grammar still loads and parses.

How complete the test case set is, measured per DTD surface, is tracked by the consuming engines.

## Reading the suite

`words.yaml` is the single canonical authored format where case data (inputs, parses, rejections, skips, `neutralizes`) lives. There is no generated JSON restatement of it: an earlier `hc-conformance-corpus/v1` product duplicated that ground truth into a 409KB file and carried less than the 383KB of authored `words.yaml`/`grammar.xml` sources behind it, because those sources hold 1,011 comment lines of reasoning (why a test case exists, what it pins) that JSON cannot express. Maintaining two copies of the ground truth also created a permanent drift gate, so it was deleted along with `schema/conformance-corpus.schema.json`.

The derived manifest `hc-conformance-manifest.v2.json` (`hc-conformance-manifest/v2`, `schema/conformance-manifest.schema.json`) keeps provenance only: one entry per test case carrying `fixtureId`, `category`, `displayLanguage`, `grammarPath`, `grammarSha256`, `wordsPath`, `wordsSha256`, `caseCount`, and `expectedCrash`, plus top-level `dtdPath`, `dtdSha256`, `sourceHash`, and the three format-version identifiers (`hc-conformance-manifest/v2`, `hc-conformance-words/v1`, `sil-machine-hermit-crab-input-xml/v1`). A consumer reads the manifest to discover test cases and verify integrity, then reads `grammar.xml` and `words.yaml` directly. Paths inside the manifest are relative to the root of this repository with no leading directory name (`edge-cases/<name>/grammar.xml`). A consumer that clones this repository into `conformance/` prepends that prefix itself; version 2 dropped the `conformance/` prefix that version 1 carried.

The manifest is never committed: `python3 scripts/suite.py generate` writes it, and a consumer generates its own copy. CI validates every grammar against the DTD and every `words.yaml` against `schema/words.schema.json`.

`HermitCrabInput.dtd` is the authoritative copy of the DTD; sillsdev/machine keeps an embedded copy that its own test holds byte-identical. When resolving a grammar's DOCTYPE, admit only the system identifier `HermitCrabInput.dtd` and map it to the published DTD path the manifest records. Refuse any other external entity, network fetch, or filesystem fallback.

Two files are required per test case: `grammar.xml` and `words.yaml`. An optional `README.md` preserves the test case's rationale and reference history; optional FieldWorks witnesses are described in the protocol. `words.yaml` has front matter (`language`, `inspired_by`, `sources`, `requires`) plus one entry per word, each carrying a `note` and either `parses` (`signature`/`gloss`/`rules`/`exercises`, one per distinct analysis), `expect_fail` + `blocked_by` (well-formed input, zero valid analyses), or `expect_skip` (the reference throws `InvalidShapeException`, such as an undeclared segment, with status `SKIPPED`). Optional fields include `provenance` (bug/PR reference), `guess` (a `LexicalGuess` parse), and `budget_ms`/`expect_crash` (edge cases only). A test case may also declare `generated_no_parse` rules (`PROTOCOL.md` section 13): its words are then the listed words plus the no-parse words those rules expand to, and `python3 scripts/suite.py expand <test case>` prints that list. Signature comparison treats the members of each bracketed class `[...]` as a set (`|b[ae]t` equals `|b[ea]t`; `PROTOCOL.md` section 4, sillsdev/machine#573). Signatures are authored and verified, never blindly regenerated: a consuming engine's self-check fails on a mismatch, and a proposed patch requires human acceptance. Full schema: `schema/words.schema.json`.

Test case and case totals are summed from the derived manifest, since hand-copied prose totals have drifted twice. The numbers line of the root README is checked against the disk by `scripts/check_grammars_md.py`, and `python3 scripts/suite.py check` derives the manifest's per-fixture `caseCount` fresh.
