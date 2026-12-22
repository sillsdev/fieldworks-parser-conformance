# compound-affixed-nonhead

A compound whose non-head member carries a class prefix has no parse in the reference build: `AnalysisCompoundingRule.Apply` keeps a split only if the non-head is a bare root (`AnalysisCompoundingRule.cs:66-70`). XAmple parses it, and FieldWorks LT-22721 and sillsdev/machine#676 propose opt-in options on the compound rule. Forms are invented.

| Word | Shape | Result |
|---|---|---|
| mkal-mtum, mtum-mkal, mtum-mtum, mtum-nsop, nsop-mtum, nsop-nsop | head and non-head both prefixed | no parse |
| mtum, nsop | a bare prefixed member | parses |
| mkal-tum, nsop-tum | prefixed head, bare non-head | parses |

## Cell bound (fpc#239)

A second compound rule `cr2` takes category `P`, which has no affix template, so a `P` root can stand alone. `pok` is a bound root (`isBound`, written by `HCLoader.cs` 884-889) and `sum` a free one.

| Word | Shape | Result |
|---|---|---|
| pok | bound root alone | no parse |
| sum | free root alone (control) | parses |
| pok-sum, sum-pok | compound, bound root as head or as non-head | parses once |

Mutations on the reference, run on a scratch copy of this grammar:

| Change | Words that move | Words that do not |
|---|---|---|
| drop `isBound="true"` from `apok` | `pok` parses as `POK\|pok` | `sum`, `pok-sum`, `sum-pok`, the class-prefix words |
| drop `cr2` from the stratum | `pok-sum`, `sum-pok` no parse | `pok`, `sum`, the class-prefix words |

A root of category `N` could not show this: the final template is obligatory, so no bare `N` root is a word, bound or not.

Rows are from `hc-conformance --propose` (the in-process C# engine).
