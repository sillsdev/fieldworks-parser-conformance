# fieldworks-default-compounding-first-rule

Side B of the default-compounding pair (fpc#119); side A is `fieldworks-default-compounding`, which says what the switch is and why neither side has a `fieldworks/` witness. The project here has one authored endocentric compound rule (head last, head category B, non-head category A) and does not set `NoDefaultCompounding`. `HCLoader.cs` line 248 adds the two default rules only while the project's compound-rule list is empty, so the first authored rule turns them off and the grammar holds only what `LoadEndoCompoundingRule` writes for it.

`bagokesu` (the rule's own order) still parses, once; `kesubago` (head first) and `kesukesu` (the same category twice) parsed under the defaults and have no parse here. Deleting the last rule turns the defaults back on (side A).

Mutation (a scratch copy, never committed): this side's `words.yaml` replayed on side A's `grammar.xml` gives `bagokesu` 2 parses, `kesubago` and `kesukesu` 2 parses each; the bare stems do not change.

The rows are the reference's (`hc-conformance --propose` at `reference.commit`).
