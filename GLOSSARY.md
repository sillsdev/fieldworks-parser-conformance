# fieldworks-parser-conformance glossary

Canonical prose terms for this suite; file, script, and field names keep their existing spelling.

## Language

- **Test case**: A directory holding `grammar.xml` and `words.yaml`. _Avoid_: fixture (in prose).
- **Grammar**: The `grammar.xml` inside a test case. _Avoid_: fixture.
- **Word**: An input string with its expected result. _Avoid_: row.
- **Analysis**: One parse the reference returns for a word.
- **Signature**: Morph ids plus surface form; the comparison key for analyses.

## Reference and results

- **Reference**: The C# HermitCrab engine at `reference.commit`. _Avoid_: oracle.
- **Exception**: A tracked departure from the reference (`reference-defect` or `pending-upstream` in `status.yaml`). _Avoid_: known limitation, aspirational, unqualified divergence.
- **Consumer divergence**: A difference a consumer records in its own repo. _Avoid_: unqualified divergence.
- **Intended answer**: The answer the reference should give for a `reference-defect` word; consumers are graded against it. _Avoid_: expected result, fixed answer.
- **Why-not row**: An opt-in row naming why the reference rejects an analysis of a non-parsing word. It stays pending (no coverage credit) until a person or reviewer agent reads the reference's answer against the grammar. _Avoid_: diagnosis, explanation.
- **Declined rule**: A phonological rule, or grammar-visible feature combination, that parsers need not support and must report with its replacement (ADR 0014). _Avoid_: unsupported rule, known limitation, unwritable shape.
- **Synthetic only**: A shape absent from checkable real projects and known real languages (ADR 0014). _Avoid_: unused, theoretical.
- **Replacement**: What a linguist writes instead of a declined shape (ADR 0014). _Avoid_: workaround.
- **Ruling**: The owner's posted statement on the upstream issue selecting an intended answer among defensible behaviours (ADR 0012). _Avoid_: unqualified decision, verdict.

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
