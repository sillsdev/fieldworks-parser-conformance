# fieldworks-default-compounding

Side A of the default-compounding pair (fpc#119). FieldWorks `HCLoader.cs` adds the two default compounding rules ("Default Left Head Compounding", "Default Right Head Compounding", `DefaultCompoundingRules`, line 1856) to the Morphology stratum only when the project has no compound rule and `NoDefaultCompounding` is not set (line 248). This grammar is what the loader writes then: two rules whose head and non-head are any segments, no part of speech on either, one writing head then non-head and one non-head then head. Any two stems compound, in either order, with either as the head.

Side B is `fieldworks-compound-rules`: the same two stems (`bago`, `kesu`) in a project with authored compound rules, where the defaults are gone. `HCLoader.cs` gives the same grammar whether the project sets `NoDefaultCompounding` or simply has a compound rule (the else branch at line 250), so that case is the other side of the switch.

| Word | Here | In `fieldworks-compound-rules` (rule `crE1`, head last, head B, non-head A) | What it shows |
|---|---|---|---|
| `bago`, `kesu` | one parse each | one parse each | bare stems, unchanged by the switch |
| `bagokesu` | two parses (head `BAGO`, head `KESU`) | one parse (the rule's own order) | still parses, one head choice fewer |
| `kesubago` | two parses | no parse | the head-first order only the defaults write |
| `kesukesu` | two parses | no parse | the same category twice; the defaults ask for no category |

Mutation (a scratch copy, never committed): this case's words replayed on the `fieldworks-compound-rules` grammar change `bagokesu` (2 parses to 1), `kesubago` and `kesukesu` (2 parses to none); the bare stems do not change, and the other direction flips the same words back.

The switch is in the FieldWorks loader, not in hc.dll, which only reads the `grammar.xml` the loader writes, so no engine can disagree with another on the switch itself. The pair pins the loader's projection (A's grammar carries the two default rules, B's does not) and the parse rows hc.dll gives each. A disabled rule still counts toward the count of compound rules, so a project whose only rule is disabled has no defaults and no rule, as `fieldworks-compound-rules` pins (`demubonu`, `bonudemu`). A project with `NoDefaultCompounding=true` and no rule has the same grammar (`fieldworks-compound-rules` relies on it).

No `fieldworks/` witness: the PanGloss `xample-projector` `author` command refuses `CompoundingRule` and always writes `NoDefaultCompounding=true`, so neither side can be authored today, and it runs only on Windows with FieldWorks. The claim is read from `HCLoader.cs`, as for `fieldworks-compound-rules`.

This grammar omits the `+` boundary that `DefaultCompoundingRules` inserts between the members (`InsertSegments`, `HCLoader.cs` lines 1857-1886), as `fieldworks-compound-rules` and the other compound cases omit it; it is a boundary, not a surface segment, so no word's surface changes.

The rows are the reference's (`hc-conformance --propose` at `reference.commit`, read against the rules above).
