# compound-nonhead-prod-restriction-stacked

A head-last N+V compound rule whose non-head side carries an exception feature (`nonHeadProdRestrictionsMprFeatures`, here mprC). Only a noun that carries mprC may be the first member: BEL does, KOT does not. Three verbal suffixes stack on the head in any order.

The answers are the ones the rule gives however an engine finds them: BEL+SUM and its suffixed forms parse (a suffix attaches to the compound or to the head, so two readings), and every word with KOT as first member has no parse.

It exists for sillsdev/PanGloss#890. Analysis meets the compound rule once for every partly stripped form of the word, and each of those offers the split `kot` + rest. An engine that reads the first member's exception feature only after it has walked the head spends more work on each added suffix (PanGloss measured 678 steps for kotsumtanelo against 310 once the walk reads the feature first), and the answers must not change.

Provenance: expected rows replayed on C# HermitCrab at reference.commit 002bef18 (213 of 213 fixtures pass). The case pins answers only: it catches an engine that skips or mis-tests the non-head exception feature, not one that tests it late; PanGloss's own work-count test covers that.
