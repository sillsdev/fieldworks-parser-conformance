# fieldworks-parser-conformance glossary

Canonical prose terms for this suite; file, script, and field names keep their existing spelling.

## Language

- **Test case**: A directory holding `grammar.xml` and `words.yaml`. _Avoid_: fixture (in prose).
- **Grammar**: The `grammar.xml` inside a test case. _Avoid_: fixture.
- **Word**: An input string with its contract answer. _Avoid_: row.
- **Analysis**: One parse an engine returns for a word.
- **Signature**: Morph ids plus surface form; the comparison key for analyses.

## Contract and results

- **Contract**: The expected analyses recorded in `words.yaml` that conforming FieldWorks parser engines reproduce. _Avoid_: oracle, reference output.
- **Contract answer**: The expected result for a word in `words.yaml`. _Avoid_: reference output, fixed answer.
- **Engine deviation**: A tracked departure of a specific engine from the contract, recorded in `status.yaml` with `actual:`. _Avoid_: reference defect, known limitation, unqualified divergence.
- **Consumer divergence**: A temporary difference a consumer records in its own repo. _Avoid_: unqualified divergence.
- **Decision**: A recorded resolution of a contested case, open to reconsideration via GitHub issue (replaces "Ruling" / "Owner ruling"). _Avoid_: owner ruling, verdict.
- **HermitCrab**: The C# FieldWorks parser engine (`sillsdev/machine`), one engine tested against the contract. _Avoid_: oracle, the reference.
- **Why-not row**: An opt-in row naming why an engine rejects an analysis of a non-parsing word. It stays pending (no coverage credit) until a reviewer checks the engine's answer against the grammar. _Avoid_: diagnosis, explanation.
- **Declined rule**: A phonological rule, or grammar-visible feature combination, that parsers need not support and must report with its replacement (ADR 0014). _Avoid_: unsupported rule, known limitation, unwritable shape.
- **Synthetic only**: A shape absent from checkable real projects and known real languages (ADR 0014). _Avoid_: unused, theoretical.
- **Replacement**: What a linguist writes instead of a declined shape (ADR 0014). _Avoid_: workaround.

## Value and structure

- **Behaviour label**: A name from `constructs.txt` / `labels.tsv`. _Avoid_: construct, exercises tag.
- **Language profile**: A realistic grammar representing a language type.
- **Family**: Test cases differing in one parameter.

## Landing and supporting terms

- **Wave**: A batch of merges and retirements landed together with a tag.
- **Consumer**: A pinned user of the suite, such as PanGloss or Machine.
- **Witness**: A real FieldWorks project stored in `fieldworks/` proving FieldWorks can produce a grammar.
- **FieldWorks-producible**: Authorable in FieldWorks application editors and emitted by `HCLoader.cs`.
- **Adapter**: A program running an engine over a test case's words in the `PROTOCOL.md` format.
- **Capability profile**: The capabilities an engine declares; test cases needing others are skipped.
- **Stress test case**: A grammar kept for timing and optimisation-parity work, not conformance.
- **Ledger**: A consumer's own coverage record, kept in its repo.
- **XAmple subset**: Grammars with no phonological features or rules; descriptive label only.
