# Derived files, hand-edited files, and tools

Reference for the files around the test cases. Routes and checks are in [AGENTS.md](../AGENTS.md).

## Ruling a construct out or deleting a test case

- If you rule a construct out, add a row to the table in [fieldworks-cannot-say.md](fieldworks-cannot-say.md), give it a [verdict](fieldworks-cannot-say.md#verdicts), and update `fieldworks-writable-shapes.tsv` when the loader verdict changes. Cite the `HCLoader.cs` function and line and the FieldWorks commit you read. If you delete a test case for this reason, add its row to the table in [engine-only-fixture-retirement.md](engine-only-fixture-retirement.md).
- Delete a test case by removing its directory and its line in `docs/grammars.md`. Remove any `dead-rules-allowed.tsv` line that names it, and append its entry to `docs/renames.tsv` (columns and rules in [building-grammars](../.claude/skills/building-grammars/maintaining.md#rename-and-telling-the-consumers)).

## Derived files

Nothing derived is committed (ADR 0009), except the feature showcase `docs/features.md` and behaviour inventory `docs/behaviours.md`, which `suite.py fix` writes from `docs/feature-picks.tsv`, `constructs.txt`, `labels.tsv`, `status.yaml`, and the declined files and `suite.py check` compares ([what the parser can do](features.md), [behaviours](behaviours.md)), and except `declined-rules.tsv` (every declined rule, by test case) and `declined-shapes.tsv` (each declined shape, its reason, alternative, and issue URL), which `suite.py fix` writes and `suite.py check` compares ([ADR 0014](adr/0014-declined-rules.md)). `python3 scripts/suite.py generate` writes the others into the untracked `generated/` directory (`--out DIR` writes elsewhere); `python3 scripts/suite.py check` proves they generate and hold their invariants.

| File | Holds |
|---|---|
| `hc-conformance-manifest.v2.json` | one entry per test case, with hashes of `grammar.xml` and `words.yaml`, the DTD, `constructs.txt`, `parity-check.py`, and the schemas; what consumers pin |
| `stress-manifest.v2.json` | the same for `stress/edge-cases/*`, kept apart so a stress change moves only it |
| `coverage.csv`, `rules.csv` | language x word x construct, and language x grammar rule x exercising words, re-derived from `words.yaml`, `grammar.xml`, and `constructs.txt` |
| `core-tier.txt` | the core tier, one test case id per line: what a consumer runs on every pull request. The tier of every test case is also committed in `docs/grammars.md` (`scripts/tiers.py`, rules in its docstring); a tier is computed, never authored or part of an id. |

Editing a test case `README.md`, a file under `docs/`, or `AGENTS.md` changes nothing derived. A consumer generates its own copy; none of these files is read from a checkout of this repository.

## Hand-edited files with no generator

| File | Change it when |
|---|---|
| `dead-rules-allowed.tsv` | a test case declares a rule on purpose that no word exercises (add a row with the reason), or a word now exercises an allowed rule (delete the row). |
| `unused-allowed.tsv` | a grammar element no word reaches stays on purpose (add a row with the reason; kinds and tests in `scripts/check_unused.py`), or a word now reaches it or it is gone (delete the row). A `LEFTOVER` row is a to-do item, not a defence. |
| `duplicate-boundaries-allowed.tsv` | a test case pins the loader's skip of a repeated boundary representation on purpose (add a row with the reason; `scripts/check_boundaries.py`), or it no longer holds one (delete the row). Otherwise a repeat fails the check: FieldWorks cannot load one (LT-22937). |
| `compound-joins-allowed.tsv` | a compound rule inserts nothing, or something other than one `+` between its two parts, on purpose or pending a redesign (add a row with the reason; `scripts/check_boundaries.py`, fpc#244), or it no longer does (delete the row). FieldWorks writes one `+` (`HCLoader.cs` 1956-1958). |
| `double-listed-allowed.tsv` | a test case still lists a rule on its stratum and in a template slot because slot-only would make its FieldWorks witness stale until the witness is regenerated (add a row with the reason and the issue; `scripts/check_double_listed.py`, fpc#205, fpc#207), or it no longer does (delete the row). FieldWorks writes slot-only for a slotted inflectional affix. |
| `constructs.txt`, `labels.tsv` | a word needs a behaviour no existing label names: add a child line to `labels.tsv` (with the labels you checked it against), or a construct to `constructs.txt` only when no parent fits. Every word must carry a label. |
| `fieldworks-writable-shapes.tsv` | the loader census changes (see [fieldworks-cannot-say.md](fieldworks-cannot-say.md)). |
| `fieldworks-witness-refusals.tsv` | a test case has no FieldWorks witness: add a row with the `author` refusal; a case gains a witness: delete its row (`scripts/check_fwdata.py`). |
| `fieldworks-witness-grammars.tsv` | a witness is authored or regenerated against `grammar.xml`: record the grammar's SHA-256 hash (`scripts/check_fwdata.py`). |
| `fieldworks-stale-witnesses.tsv` | a pre-existing witness has no row in `fieldworks-witness-grammars.tsv` yet: remove its row once regenerated (`scripts/check_fwdata.py`). |
| `fieldworks-witness-entities.tsv` | a witness README uses `xample-projector author` flags (`--variant-of`, `--msa-copies`, `--env-copies`, `--enclitic-of`): record minimum entity counts (`scripts/check_fwdata.py`). |
| `fieldworks-witness-meta.tsv` | a witness is authored or regenerated: record `tool_sha`, `expect`, limits, `outcomes`, and `source` ([PROTOCOL.md](../PROTOCOL.md) section 10, `scripts/check_fwdata.py`). |
| `docs/feature-picks.tsv` | choosing or updating which example word illustrates each question in [features.md](features.md) (`scripts/features.py`). |
| `docs/renames.tsv` | a test case is renamed, merged, or deleted (columns and rules in [building-grammars](../.claude/skills/building-grammars/maintaining.md#rename-and-telling-the-consumers)). |
| `reference.commit` | the reference engine build changes (ADR 0003). |

## Tools outside the checks

`tools/generation-truth/` is a C# tool that prints every reading a grammar generates, the source of `intended` answers for reference-defect rows (building-grammars skill, section 4). `suite.py check` skips it, and CI runs it against a machine checkout (`MACHINE_DIR=... python3 tools/generation-truth/test.py`). Delete its `obj` and `bin` before committing.

`scripts/compare_declined.py` grades an engine's declined-rule reports against `declined-rules.tsv` and `declined-shapes.tsv` ([PROTOCOL.md](../PROTOCOL.md) section 15, [ADR 0014](adr/0014-declined-rules.md)). `suite.py check` skips it.

`tools/hc-project/` projects a FieldWorks witness to HermitCrab XML on Linux with the vendored HCLoader (README there, [projecting-witnesses-on-linux.md](projecting-witnesses-on-linux.md)). The checks never build or run it; its `obj` and `bin` are ignored and the privacy lint reads tracked files only.

`tools/pair-grid/` systematically pairs rule steps in tiny generated grammars to find words an engine generates and fails to parse back (README there, [../tools/pair-grid/README.md](../tools/pair-grid/README.md)). It runs outside `suite.py check`; its unit test (`scripts/test_pair_grid.py`) runs with the Python test suite.
