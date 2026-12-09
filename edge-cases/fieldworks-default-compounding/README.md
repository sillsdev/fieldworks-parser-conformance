# fieldworks-default-compounding

Side A of the default-compounding pair (fpc#119). FieldWorks `HCLoader.cs` adds the two default compounding rules ("Default Left Head Compounding", "Default Right Head Compounding", `DefaultCompoundingRules`, line 1856) to the Morphology stratum only when the project has no compound rule and `NoDefaultCompounding` is not set (line 248). This grammar is what the loader writes then: two rules whose head and non-head are any segments, no part of speech on either, one writing head then non-head and one non-head then head. Any two stems compound, in either order, with either as the head.

Side B is `fieldworks-default-compounding-first-rule`: the same two stems in a project with one authored head-last rule, where the defaults are gone.

| Word | Here | In the sibling | What it shows |
|---|---|---|---|
| `bago`, `kesu` | one parse each | one parse each | bare stems, unchanged by the switch |
| `bagokesu` | two parses (head `BAGO`, head `KESU`) | one parse (the rule's own order) | still parses, one head choice fewer |
| `kesubago` | two parses | no parse | the head-first order only the defaults write |
| `kesukesu` | two parses | no parse | the same category twice; the defaults ask for no category |

Mutation (a scratch copy, never committed): each side's `words.yaml` replayed on the other side's `grammar.xml` changes `bagokesu` (2 parses to 1 and back), `kesubago` and `kesukesu` (no parse to 2 parses and back); the bare stems do not change.

The switch is in the FieldWorks loader, not in hc.dll, which only reads the `grammar.xml` the loader writes, so no engine can disagree with another on the switch itself. The pair pins the loader's projection (A's grammar carries the two default rules, B's does not) and the parse rows hc.dll gives each. A disabled rule still counts toward the count of compound rules, so a project whose only rule is disabled has no defaults and no rule: its grammar is the one `fieldworks-compound-rules` pins (`demubonu`, `bonudemu`). A project with `NoDefaultCompounding=true` and no rule has the same grammar (`fieldworks-compound-rules` relies on it).

No `fieldworks/` witness: the PanGloss `xample-projector` `author` command refuses `CompoundingRule` and always writes `NoDefaultCompounding=true`, so neither side can be authored today, and it runs only on Windows with FieldWorks. The claim is read from `HCLoader.cs`, as for `fieldworks-compound-rules`.

The rows are the reference's (`hc-conformance --propose` at `reference.commit`, read against the rules above).
