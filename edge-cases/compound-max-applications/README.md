# compound-max-applications

A recursive compound rule capped at two applications, with the root limit raised to four. This test case holds 2 cells in one grammar. Cell `cap` is described in the head of `grammar.xml` and `words.yaml`.

## Cell `both orders`: a head exception feature beside head-last and head-first rules (sillsdev/PanGloss#1874)

Admission: rung 3. Head-last `crMixLast` (applies twice; its first member needs `mprMixFirst`) and head-first `crMixFirst` require `mprMix` on the head, with their own part of speech and roots.

When a compound's head is itself a head-last compound, it starts with that compound's first member, which needs no head feature. So a parser that drops a split when no root with the feature can start the head loses `mofmofduf`, `bafmofduf` and one of the two readings of `mofdufkif` (in each the outer head is mof+duf) unless it also admits the roots a head-last first member may be. PanGloss's compound head check, changed to admit only roots with the head feature, loses exactly those here. `mofduf` and `dufkif` are the controls that parse, `kifduf` the one that does not.

The grammar must have no prefix and no truncating affix: either turns such a check off, and the cell then passes whatever the check admits.

Mutations (reference at f444ec0d, `--propose`): giving MOF the head feature adds readings to `mofduf`, `mofmofduf` and `bafmofduf`; giving KIF the first-member feature makes `kifduf` parse. No other word moves in either.
