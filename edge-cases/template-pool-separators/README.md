# template-pool-separators

Three cells in one grammar. Each has an affix template of three slots and one rule outside the template (a pool rule, listed on the stratum, not in a slot) that separates two runs of template affixes. They exist because a consumer that models a word as "template pass, pool rule, template pass" (the PanGloss screen template stage, PanGloss #1170) needs real words the reference accepts for each separator, and its own generator cannot make them. Forms are invented.

The cells are kept apart by disjoint alphabets and by part of speech (each template and each suffix rule requires its cell's part of speech). A word that mixes alphabets belongs to no cell and must not be added.

| Cell | Letters | Separator | Templates |
|---|---|---|---|
| A | roots `pata`, `tipa` (category `A`) and `pita`, `tapa` (category `D`); early suffixes `q z c`; final suffixes `k l r` | two compounding rules: `crAhf` on `A` (head first, non-head on the right) and `crAhl` on `D` (head last, non-head on the left) | non-final (slots `q z c`), final (slots `k l r`) |
| B | roots `bude`, `debu`; early suffixes `s ŋ ñ`; final suffixes `g h j` | `rdB`, a suffixing reduplication: copy the first consonant and vowel after the stem (`redupMorphType="suffix"`) | non-final, final |
| C | roots `mono`, `nomy`; slot suffixes `f v w`; enclitic `x` | `mrEncC`, an enclitic in the Clitics stratum, after the final template | final only |

All slots are optional. Every result is the reference's, from `hc-conformance --propose`.

What the reference does here, read from the rows:

- A compound takes a non-final template slot on its head (`pataqtipa`, `tapapitaq`) and a final slot on the whole compound (`patatipakr`, `tapapitakr`), and both together (`pataqztipak`). An affix on the non-head is refused on both sides (`patatipaq`, `tapaqpita`), as in `compound-affixed-nonhead`. A final slot before the compound is refused (`pataktipa`), as are final slots out of order (`patatipalk`).
- The reduplication takes a non-final slot inside its base (`budesbu`), a final slot after it (`budebug`) and both (`budesbug`). A final slot before the reduplication (`budegbu`) and a second copy (`budebubu`) have no parse.
- The enclitic follows no slot, any slots, or all three (`monox`, `monofx`, `monofvwx`); a slot after it (`monoxf`) and a second enclitic (`monoxx`) have no parse.

Mutation: renaming the `Clitics` stratum to `Late` removes the four enclitic words (`monox`, `monofx`, `monofvwx`, `nomyvx`: no parse) and leaves the controls (`mono`-based `monofvw`) as they were.

## Why cell A has two categories (fpc#244)

FieldWorks joins every compound with one boundary `+` (`HCLoader.cs` 1956-1958), so no visible mark says which part is the head. With both rules on one category, a two-root compound is read in both head orders (`patatipa` gets two parses), and an affixed non-head is read as an affixed head, so the near misses parse. Each head order therefore has its own category and roots (exception features on one category would also do it): `crAhf` compounds `A` roots, `crAhl` compounds `D` roots, and a compound never mixes them. `A` and `D` are subcategories of `P`, which owns cell A's templates and suffixes and has no roots; FieldWorks loads a template or an affix of a category for its subcategories too (`HCLoader.cs` 1732 for a template, 1036 for a slot affix, 2633-2641).

Producibility, read from `HCLoader.cs` (not witnessed by a FieldWorks project): the compounding rules are what `LoadEndoCompoundingRule` writes, one per head order; the reduplication is an affix process with `redupMorphType` suffix (`fieldworks-writable-shapes.tsv`, `derivational-rule/output`, lines 1472-1483 and 1509-1522); the slots and their optional flag are `LoadAffixTemplate` (`slot`, lines 1735-1780); the enclitic is a rule in a stratum named Clitics (`clitic-rule`, lines 1079-1093). A non-final template is the `Final=false` template that `compound-affixed-nonhead` already uses.
