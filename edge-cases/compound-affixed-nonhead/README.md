# compound-affixed-nonhead

A compound whose non-head member carries a class prefix has no parse in the reference build: `AnalysisCompoundingRule.Apply` keeps a split only if the non-head is a bare root (`AnalysisCompoundingRule.cs:66-70`). XAmple parses it, and FieldWorks LT-22721 proposes opt-in options on the compound rule. Forms are invented.

| Word | Shape | Result |
|---|---|---|
| mkal-mtum, mtum-mkal, mtum-mtum, mtum-nsop, nsop-mtum, nsop-nsop | head and non-head both prefixed | no parse |
| mtum, nsop | a bare prefixed member | parses |
| mkal-tum, nsop-tum | prefixed head, bare non-head | parses |

Rows are from `hc-conformance --propose` (the in-process C# engine); PanGloss agrees. The same grammar with the rule option on is a PanGloss-only fixture, `conformance-staging/edge-cases/compound-affixed-nonhead-inflect-before` in PanGloss, because the reference reads no such option.
