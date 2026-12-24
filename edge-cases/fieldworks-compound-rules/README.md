# fieldworks-compound-rules

Pins the compound rules a FieldWorks project can write, for Motif's compose-author-compound-rule composer
(sillsdev/motif #248). A project with NoDefaultCompounding=true has no compound rule unless it lists one, so a
compound of two stems has no analysis until the rule exists.
`edge-cases/fieldworks-default-compounding` is the other side of that switch: no authored rule, so the loader adds
its default compounding rules (fpc#119).

| Rule | Shape | Words |
|---|---|---|
| crE1 | endocentric, HeadLast=true, OverridingMsa without a part of speech | bagokesu, bagokesure, bagokesupa |
| crE2 | endocentric, HeadLast=false, OverridingMsa without a part of speech | mitalonu, mitalonuvi, mitalonuzo |
| crE3 | endocentric, HeadLast=true, OverridingMsa with part of speech R | tabedisi, tabedisifu, tabedisizu |
| crE4 | endocentric, HeadLast=false, OverridingMsa with part of speech R | nukagelo, nukagelofu, nukagelowa |
| crX1, crX2 | exocentric, ToMsa part of speech S (the loader emits one rule per head choice) | solutamo, solutamohu |
| crE5, crE6 (roots zumi, vepo) | two same-shape endocentric HeadLast=true rules, OverridingMsa part of speech differs (sameShapeU, sameShapeT); sufT (needs sameShapeT) sits in a second stratum `Late`; A listed before B | zumiveponi, zumivepo |
| crE8, crE7 (roots wisu, hado) | the same pair on its own roots, B listed before A | wisuhadoni, wisuhado |
| crZ | endocentric, HeadLast=false, head R (the output of crE3 and crE4), non-head A, OverridingMsa part of speech S | tabedisibago, nukagelobago (see below) |
| none | category mismatch (A+C) | bagomita |
| none | disabled rule (the loader skips it) | demubonu, bonudemu |

Producibility is read from `HCLoader.cs`, not witnessed by a project (see `words.yaml`). Rows come from the C#
HermitCrab at machine e63b8863 (`hc-conformance --propose`); PanGloss 0.27.0 returns the same 36 rows of that time, including the
repeated signature for `bagokesure` (suffix on the head stem or on the compound) and the two analyses of the exocentric
words (one per head choice).

## Two compounding rules of one shape that differ only in output part of speech (PanGloss#1142)

The two cells list the rules in opposite orders in the stratum, so a reading that depends on the order would show in one cell. The suffix `sufT` is in a second stratum on purpose: with all rules in one stratum the C# generator keeps the word in both orders, with the suffix in a later stratum it loses it in the first order (sillsdev/machine#700; `GenerateWords` seeds the compounding slot with a null rule and `Word.ValueEquals` leaves the output part of speech out, so the two compounds are one word). The suite checks parses only, and C# parses both orders alike, so the rows below are parse rows that guard a consumer that generates and re-parses. Mutation: removing `crE6` loses `zumiveponi`; swapping the order of the two rules in the stratum list changes no row.

The second stratum is the loader's (HCLoader.cs:372-423 (`CreateStrata`) writes one stratum per `Strata` parameter group); `spelling-coverage-compound-affix-feeds` (cell `st`) already has a compound in one stratum and a suffix in another.

## A compound's output part of speech licenses the next compound

A screen that knows the stem limit and the parts of speech must not reject a word that has a reading. `crZ` takes as head
a finished compound of category R. The default run (`MaxRoots` 2) reads no three-root word; the variant `three-roots`
(`MaxRoots` 3, a `ParserParameters` setting, HCParser.cs) repeats every word. `crZ` is what
`LoadEndoCompoundingRule` (HCLoader.cs:1892) writes.

| Three-root variant | Words |
|---|---|
| one reading (detecting) | tabedisibago, nukagelobago, tabedisibagohu, tabedisifubago, tabedisifubagohu, tabedisizubago |
| no reading (controls) | tabedisibagofu, tabedisibagopa, tabedisikesu, bagotabedisi, disitabebago, mitalonubago, solutamobago, bagokesubago, tabebago, tabedisibagobago |

The two-root control `tabedisi` reads once in both runs.

Rung 1: no case with `MaxRoots` above 2 had a compound rule whose output part of speech differs from its head's
(`compound-max-applications`, `recursive-endocentric-compounding`, `deletion-cells-compound-three-roots` give one
category to head, non-head and output; the `spelling-coverage-compound-depth*` rules name none;
`compound-member-stated-plural` has no override).

Mutations, each run with the reference at f444ec0d:

| Change | Words that change | Do not change |
|---|---|---|
| `crZ` head R to category K, which no rule names | the six detecting words | tabedisi |
| `crE3` output R to K | tabedisifu, and the five detecting words built on `crE3` | tabedisi, nukagelobago |

The rows of this section are from the reference at f444ec0d. `tools/generation-truth` (`--max-roots 3 --max-affixes 2`, a
copy of the grammar cut to the stems and rules of the three words) generates `tabedisibago` and `tabedisibagohu`. It never
places an affix between two joins, so it cannot check `tabedisifubago`; the other three-root words were not run.

## A compound rule in a later stratum than its roots (fpc#299, sillsdev/machine#738)

Admission: rung 3. `crLate` is in stratum `Late`; its non-head `fobe` (category LN) and head `ruda` (category LH) are entries of the first stratum (`HCLoader.LoadEndoCompoundingRule`, `CreateStrata`).

| Word | Role | Reference, both runs | `intended` |
|---|---|---|---|
| `ruda` | control: the head root alone | `LATEH` | |
| `foberuda` | detector | no parse | `LATEN+LATEH` |

Mutation, run in the reference (hc-conformance at f444ec0d), words.yaml cut to the detector, while the word was placed: moving `crLate` to the first stratum makes `foberuda` parse. PanGloss 0.50.0, on the same change, keeps the parse of `ruda`.
