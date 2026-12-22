# template-pool-separators

Three cells in one grammar. Each has an affix template of three slots and one rule outside the template (a pool rule, listed on the stratum, not in a slot) that separates two runs of template affixes. They exist because a consumer that models a word as "template pass, pool rule, template pass" (the PanGloss screen template stage, PanGloss #1170) needs real words the reference accepts for each separator, and its own generator cannot make them. Forms are invented.

The cells are kept apart by disjoint alphabets and by part of speech (each template and each suffix rule requires its cell's part of speech). A word that mixes alphabets belongs to no cell and must not be added.

| Cell | Letters | Separator | Templates |
|---|---|---|---|
| A | roots `pata`, `tipa`; early suffixes `q z c`; final suffixes `k l r`; joins `-`, `=` | two compounding rules: `crAhf` (head first, non-head on the right, joined by `-`) and `crAhl` (head last, non-head on the left, joined by `=`) | non-final (slots `q z c`), final (slots `k l r`) |
| B | roots `bude`, `debu`; early suffixes `s ŋ ñ`; final suffixes `g h j` | `rdB`, a suffixing reduplication: copy the first consonant and vowel after the stem (`redupMorphType="suffix"`) | non-final, final |
| C | roots `mono`, `nomy`; slot suffixes `f v w`; enclitic `x` | `mrEncC`, an enclitic in the Clitics stratum, after the final template | final only |

All slots are optional. Every result is the reference's, from `hc-conformance --propose`.

What the reference does here, read from the rows:

- A compound takes a non-final template slot on its head (`pataq-tipa`, `tipa=pataq`) and a final slot on the whole compound (`pata-tipak`, `tipa=patakr`), and both together (`pataqz-tipak`). An affix on the non-head is refused on both sides (`pata-tipaq`, `tipaq=pata`), as in `compound-affixed-nonhead`. A final slot before the compound is refused (`patak-tipa`), as are final slots out of order (`pata-tipalk`).
- The reduplication takes a non-final slot inside its base (`budesbu`), a final slot after it (`budebug`) and both (`budesbug`). A final slot before the reduplication (`budegbu`) and a second copy (`budebubu`) have no parse.
- The enclitic follows no slot, any slots, or all three (`monox`, `monofx`, `monofvwx`); a slot after it (`monoxf`) and a second enclitic (`monoxx`) have no parse.

Mutation: renaming the `Clitics` stratum to `Late` removes the three enclitic words (`monox`, `monofx`, `monofvwx`: no parse) and leaves the controls (`mono`-based `monofvw`) as they were.

## The cell A joins are not what FieldWorks writes (open, fpc#244)

`crAhf` joins with `-` and `crAhl` with `=`, but FieldWorks joins every compound with one boundary `+` (`HCLoader.cs` 1956-1958), so no FieldWorks project can produce the cell A compound words. They are not respelled yet, because the visible joins are all that keeps the two head orders apart: both rules take category `A`, so with `+` in both, on a scratch copy of this grammar, `patatipa`, `tipapata`, `patatipakr`, `tipapatakr` and `patatipal` each get two parses, and the near misses `patatipaq` and `tipaqpata` parse (the other head order reads the affixed member as the head). Both rules are listed in `compound-joins-allowed.tsv` until cell A is redesigned.

Producibility, read from `HCLoader.cs` (not witnessed by a FieldWorks project): apart from the joins above, the compounding rules are what `LoadEndoCompoundingRule` writes, one per head order; the reduplication is an affix process with `redupMorphType` suffix (`fieldworks-writable-shapes.tsv`, `derivational-rule/output`, lines 1472-1483 and 1509-1522); the slots and their optional flag are `LoadAffixTemplate` (`slot`, lines 1735-1780); the enclitic is a rule in a stratum named Clitics (`clitic-rule`, lines 1079-1093). A non-final template is the `Final=false` template that `compound-affixed-nonhead` already uses.
