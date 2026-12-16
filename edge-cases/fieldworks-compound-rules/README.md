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
| none | category mismatch (A+C) | bagomita |
| none | disabled rule (the loader skips it) | demubonu, bonudemu |

Producibility is read from `HCLoader.cs`, not witnessed by a project (see `words.yaml`). Rows come from the C#
HermitCrab at machine e63b8863 (`hc-conformance --propose`); PanGloss 0.27.0 returns the same 36 rows, including the
repeated signature for `bagokesure` (suffix on the head stem or on the compound) and the two analyses of the exocentric
words (one per head choice).

## Two compounding rules of one shape that differ only in output part of speech (PanGloss#1142)

The two cells list the rules in opposite orders in the stratum, so a reading that depends on the order would show in one cell. The suffix `sufT` is in a second stratum on purpose: with all rules in one stratum the C# generator keeps the word in both orders, with the suffix in a later stratum it loses it in the first order (sillsdev/machine, draft issue in the conformance lead's notes; `GenerateWords` seeds the compounding slot with a null rule and `Word.ValueEquals` leaves the output part of speech out, so the two compounds are one word). The suite checks parses only, and C# parses both orders alike, so the rows below are parse rows that guard a consumer that generates and re-parses. Mutation: removing `crE6` loses `zumiveponi`; swapping the order of the two rules in the stratum list changes no row.

Words in a three-root nesting do not belong here: the rules' head and non-head categories keep one compound from feeding another, and the three-root limit (`MaxRoots`, default 2) is pinned by `compound-max-applications`. The second stratum is the loader's (HCLoader.cs:240-420 writes one stratum per `Strata` parameter group); `spelling-coverage-compound-affix-feeds` (cell `st`) already has a compound in one stratum and a suffix in another.
