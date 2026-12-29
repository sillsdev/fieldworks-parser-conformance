# compound-nonhead-prod-restriction-stacked

A head-last N+V compound rule whose non-head side carries an exception feature (`nonHeadProdRestrictionsMprFeatures`, here mprC). Only a noun that carries mprC may be the first member: BEL does, KOT does not. Three verbal suffixes stack on the head in any order.

The answers are the ones the rule gives however an engine finds them: BEL+SUM and its suffixed forms parse (a suffix attaches to the compound or to the head, so two readings), and every word with KOT as first member has no parse.

It exists for sillsdev/PanGloss#890. Analysis meets the compound rule once for every partly stripped form of the word, and each of those offers the split `kot` + rest. An engine that reads the first member's exception feature only after it has walked the head spends more work on each added suffix (PanGloss measured 678 steps for kotsumtanelo against 310 once the walk reads the feature first; both counts were measured before the compound rule wrote the `+`), and the answers must not change.

Provenance: expected rows are C# HermitCrab's at `reference.commit`. The case pins answers only: it catches an engine that skips or mis-tests the non-head exception feature, not one that tests it late; PanGloss's own work-count test covers that.

## Cells

This test case holds 9 cells in one grammar; the two in the table came first, and the others have their own sections below. Cell `stacked` (the survivor, `edge-cases/compound-nonhead-prod-restriction-stacked`) keeps its letters, ids and rule ids. Cell `firstmember` was graduated from the unlanded branch `fix-437-split-skip` (`compound-first-member-prefix-search`, sillsdev/PanGloss#437, closed) and never had a test case id: it spells its segments with letters no other cell uses and carries `_firstmember` on its grammar, morpheme and rule ids, so a signature or a rule trace names its cell. Each word of `firstmember` has a note that starts with `[cell firstmember]`. The grammar has no feature system, so letters alone keep the cells apart.

| Cell | Source | What it pins | Letters (source to cell) |
|---|---|---|---|
| `stacked` | `edge-cases/compound-nonhead-prod-restriction-stacked` | a head-last N+V compound rule whose non-head needs an exception feature, with three suffixes stacked on the head. | unchanged |
| `firstmember` | graduated from `fix-437-split-skip` | a head-last N+N compound rule whose non-head needs an exception feature, over first-member candidates that share long prefixes with each other and with verb roots; a split whose first member is a verb root, or a noun without the feature, has no parse however many prefixes match. | `a`→`d`, `i`→`f`, `k`→`g`, `l`→`h`, `m`→`j`, `p`→`q`, `s`→`r`, `t`→`v`, `u`→`w` |

The `firstmember` words are a subset of the branch's 17: the six that pin the prefix-sharing split search (tamusipa, tamukasipalu, tamukasimu, kasimutamu, sipalumitamu, tamukalusipa). Its hiatus-deletion rule and words (kumitamu, tamukumi), adjective compound (tamulasipa) and the remaining words are not carried: hiatus deletion inside one member is already pinned by `deletion-cells-affix` and the compound deletion cases. It exists for sillsdev/PanGloss#437: an engine that skips a split by looking at the first member's leading letters alone must keep every row, including the two that fail.

### Mutation evidence for cell `firstmember`

Run on reference.commit with `hc-conformance --propose`, changing one thing in the grammar and reading which words move.

- Give the noun `kasimu` the first-member feature: `kasimutamu` flips from no parse to a parse; the other words do not move.
- Make the verbs `sipalumi` and `tamukalu` nouns with the first-member feature: `sipalumitamu` and `tamukalusipa` flip from no parse to a parse; the other words do not move.

The controls (`tamusipa`, `tamukasipalu`, `tamukasimu`) parse in the reference and stay parsed under both mutations. The branch's claim that an engine which skips a split by its first member's leading letters must keep every row is carried by these two no-parse pins; no PanGloss build with #437's optimisation was run here.

## Head cells: a required exception feature the head gets or holds indirectly (sillsdev/PanGloss#1812, sillsdev/machine#743)

Admission: rung 3. Six cells added to this grammar, each with its own compound rule (`headProdRestrictionsMprFeatures`), part of speech, exception feature and roots; the earlier words replay unchanged (`MaxRoots` is 3 for the three-root words). A parser may drop a compound split early when no root with the feature can start the head that is left. These words fail if it drops too much. They parse in the reference; the controls say which heads do not.

| Cell (rule) | Detecting word | Head that is left | Controls |
|---|---|---|---|
| compound head (`crCmp`, applies twice) | tobkulgis | kul+gis: KUL lacks the feature, GIS gives it | kulgis parses; kultob, kulgistob do not |
| prefix (`crPre`) | panamip | a+mip | panmip parses; panalep does not |
| truncation (`crCut`) | lukome | ome, from gom without its first sound | lukgom parses; lukate does not |
| suffix (`crSuf`) | lubdotum | DOT gets the feature from the suffix um | lubbis parses; lubdot does not |
| head first (`crLeft`, applies twice) | nablumsot | nab+lum: NAB has the feature and starts it, so only a parser that looks at the right edge drops it | nablum parses; lumnab does not |
| template slot (`crSlot`) | binopek | o+pek, the prefix from a non-final template | binpek parses; pekobin does not |

The head-first word is the other direction: a head-first compound keeps its root at the left edge, so a parser that drops splits must keep this one, and one that looks for the root at the right edge loses it.

The six cells share one stratum, so a parser that turns its shortcut off for the whole grammar when one of them applies can be missing the check for another without failing here; a parser with no checks at all fails tobkulgis, panamip, lukome, binopek and lubdotum. Phonology in an earlier stratum is in `edge-cases/compounding-non-recursive`.

A compound's output cannot add the feature: `LoadEndoCompoundingRule` and `LoadExoCompoundingRule` write only an inflection class to the output (docs/fieldworks-cannot-say.md row 10, verdict FieldWorks bug, LT-22793 and LT-22824), so no word covers it.

The template is non-final, so the compound needs another part of speech than its head, with or without the prefix (`outputPartOfSpeech`), or the template would apply again and the word would be refused.

Mutations (reference at f444ec0d, `--propose`): making the truncating affix copy the first sound too makes `lukome` fail; removing the suffix's output feature makes `lubdotum` fail. No other word moves in either.

## Cell `both orders`: a head exception feature beside head-last and head-first rules (sillsdev/PanGloss#1874)

Admission: rung 3. Two rules added, head-last `crMixLast` (applies twice; its first member needs `mprMixFirst`) and head-first `crMixFirst`, both requiring `mprMix` on the head, with their own part of speech and roots; the earlier words replay unchanged.

When a compound's head is itself a head-last compound, it starts with that compound's first member, which needs no head feature. So a parser that drops a split when no root with the feature can start the head loses `mofmofduf`, `bafmofduf` and one of the two readings of `mofdufkif` (in each the outer head is mof+duf) unless it also admits the roots a head-last first member may be. `mofduf` and `dufkif` are the controls that parse, `kifduf` the one that does not.

Mutations (reference at f444ec0d, `--propose`): giving MOF the head feature adds readings to `mofduf`, `mofmofduf` and `bafmofduf`; giving KIF the first-member feature makes `kifduf` parse. No other word moves in either.
